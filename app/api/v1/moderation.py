"""
Moderation endpoints for moderators
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.db.models import User, Submission, Moderation, SubmissionStatus, TrainingData
from app.schemas.moderation import ModerationCreate, ModerationResponse
from app.schemas.submission import SubmissionResponse
from app.api.dependencies import require_moderator
from datetime import datetime

router = APIRouter()


@router.get("/pending", response_model=List[SubmissionResponse])
async def get_pending_submissions(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_moderator)
):
    """Get all pending submissions for review"""
    submissions = db.query(Submission).filter(
        Submission.status == SubmissionStatus.PENDING
    ).offset(skip).limit(limit).all()
    
    return submissions


@router.post("/review", response_model=ModerationResponse, status_code=status.HTTP_201_CREATED)
async def review_submission(
    moderation_data: ModerationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_moderator)
):
    """Review and approve/reject a submission"""
    # Get submission
    submission = db.query(Submission).filter(
        Submission.id == moderation_data.submission_id
    ).first()
    
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    
    if submission.status != SubmissionStatus.PENDING:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Submission is not pending review"
        )
    
    # Create moderation record
    moderation = Moderation(
        submission_id=submission.id,
        moderator_id=current_user.id,
        status=moderation_data.status,
        review_notes=moderation_data.review_notes
    )
    
    # Update submission status
    submission.status = moderation_data.status
    
    # If approved, create training data entry
    if moderation_data.status == SubmissionStatus.APPROVED:
        training_data = TrainingData(
            submission_id=submission.id,
            dagbani_text=submission.dagbani_text,
            english_translation=submission.english_translation,
            audio_file_path=submission.audio_file_path
        )
        db.add(training_data)
    
    db.add(moderation)
    db.commit()
    db.refresh(moderation)
    
    return moderation


@router.get("/history", response_model=List[ModerationResponse])
async def get_moderation_history(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_moderator)
):
    """Get moderation history"""
    moderations = db.query(Moderation).filter(
        Moderation.moderator_id == current_user.id
    ).offset(skip).limit(limit).all()
    
    return moderations


@router.get("/submission/{submission_id}", response_model=SubmissionResponse)
async def get_submission_for_review(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_moderator)
):
    """Get a specific submission for review"""
    submission = db.query(Submission).filter(Submission.id == submission_id).first()
    
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    
    return submission

