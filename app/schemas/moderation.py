"""
Moderation-related Pydantic schemas
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.db.models import SubmissionStatus


class ModerationCreate(BaseModel):
    """Schema for creating a moderation review"""
    submission_id: int
    status: SubmissionStatus
    review_notes: Optional[str] = None


class ModerationResponse(BaseModel):
    """Schema for moderation response"""
    id: int
    submission_id: int
    moderator_id: int
    status: SubmissionStatus
    review_notes: Optional[str] = None
    reviewed_at: datetime
    
    class Config:
        from_attributes = True


