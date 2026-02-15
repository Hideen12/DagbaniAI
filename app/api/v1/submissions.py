"""
Submission endpoints for teachers
"""

from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional
from app.db.database import get_db
from app.db.models import User, Submission, SubmissionStatus
from app.schemas.submission import SubmissionCreate, SubmissionResponse, SubmissionUpdate
from app.api.dependencies import require_teacher
import os
import shutil
from datetime import datetime
from app.core.config import settings

router = APIRouter()

# Ensure upload directories exist
os.makedirs(settings.AUDIO_DIR, exist_ok=True)


@router.post("/", response_model=SubmissionResponse, status_code=status.HTTP_201_CREATED)
async def create_submission(
    dagbani_text: str = Form(...),
    english_translation: Optional[str] = Form(None),
    pronunciation_notes: Optional[str] = Form(None),
    grammar_notes: Optional[str] = Form(None),
    audio_file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):
    """Submit new Dagbani text and optional audio"""
    
    audio_file_path = None
    
    # Save audio file if provided
    if audio_file:
        # Validate file type
        if not audio_file.content_type or not audio_file.content_type.startswith("audio/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="File must be an audio file"
            )
        
        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_extension = os.path.splitext(audio_file.filename)[1] if audio_file.filename else ".wav"
        filename = f"{current_user.id}_{timestamp}{file_extension}"
        file_path = os.path.join(settings.AUDIO_DIR, filename)
        
        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(audio_file.file, buffer)
        # Store URL path for frontend (same origin: /uploads/audio/...)
        audio_file_path = f"uploads/audio/{filename}"
    
    # Create submission
    db_submission = Submission(
        submitter_id=current_user.id,
        dagbani_text=dagbani_text,
        english_translation=english_translation,
        pronunciation_notes=pronunciation_notes,
        grammar_notes=grammar_notes,
        audio_file_path=audio_file_path,
        status=SubmissionStatus.PENDING
    )
    
    db.add(db_submission)
    db.commit()
    db.refresh(db_submission)
    
    return db_submission


@router.get("/", response_model=list[SubmissionResponse])
async def get_my_submissions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):
    """Get all submissions by current user"""
    submissions = db.query(Submission).filter(
        Submission.submitter_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return submissions


@router.get("/{submission_id}", response_model=SubmissionResponse)
async def get_submission(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):
    """Get a specific submission"""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    
    # Users can only view their own submissions (unless moderator/admin)
    if submission.submitter_id != current_user.id and current_user.role.value not in ["moderator", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this submission"
        )
    
    return submission


@router.put("/{submission_id}", response_model=SubmissionResponse)
async def update_submission(
    submission_id: int,
    submission_update: SubmissionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_teacher)
):
    """Update a submission (only if pending)"""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    
    # Only submitter can update, and only if pending
    if submission.submitter_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this submission"
        )
    
    if submission.status != SubmissionStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only update pending submissions"
        )
    
    # Update fields
    update_data = submission_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(submission, field, value)
    
    db.commit()
    db.refresh(submission)
    
    return submission

