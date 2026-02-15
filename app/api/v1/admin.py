"""
Administration endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.database import get_db
from app.db.models import User, UserRole, Submission, SubmissionStatus, TrainingData, TrainingCycle
from app.schemas.user import UserResponse, UserUpdate, UserCreate
from app.schemas.submission import SubmissionResponse
from app.api.dependencies import require_admin
from app.core.security import get_password_hash

router = APIRouter()


@router.get("/users", response_model=List[UserResponse])
async def get_all_users(
    skip: int = 0,
    limit: int = 100,
    role: UserRole = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get all users (with optional role filter)"""
    query = db.query(User)
    
    if role:
        query = query.filter(User.role == role)
    
    users = query.offset(skip).limit(limit).all()
    return users


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Create a new user (admin only)"""
    # Check if user exists
    if db.query(User).filter(User.email == user_data.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    if db.query(User).filter(User.username == user_data.username).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already taken"
        )
    
    # Create user
    hashed_password = get_password_hash(user_data.password)
    db_user = User(
        email=user_data.email,
        username=user_data.username,
        full_name=user_data.full_name,
        hashed_password=hashed_password,
        role=user_data.role
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user


@router.put("/users/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Update a user"""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Update fields
    update_data = user_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    db.commit()
    db.refresh(user)
    
    return user


@router.get("/stats")
async def get_system_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get system statistics"""
    stats = {
        "total_users": db.query(User).count(),
        "total_teachers": db.query(User).filter(User.role == UserRole.TEACHER).count(),
        "total_moderators": db.query(User).filter(User.role == UserRole.MODERATOR).count(),
        "total_submissions": db.query(Submission).count(),
        "pending_submissions": db.query(Submission).filter(Submission.status == SubmissionStatus.PENDING).count(),
        "approved_submissions": db.query(Submission).filter(Submission.status == SubmissionStatus.APPROVED).count(),
        "rejected_submissions": db.query(Submission).filter(Submission.status == SubmissionStatus.REJECTED).count(),
        "training_data_count": db.query(TrainingData).count(),
        "training_cycles": db.query(TrainingCycle).count()
    }
    
    return stats


@router.get("/submissions", response_model=List[SubmissionResponse])
async def get_all_submissions(
    skip: int = 0,
    limit: int = 100,
    status: SubmissionStatus = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get all submissions (admin view)"""
    query = db.query(Submission)
    
    if status:
        query = query.filter(Submission.status == status)
    
    submissions = query.offset(skip).limit(limit).all()
    return submissions

