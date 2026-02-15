"""
Submission-related Pydantic schemas
"""

from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from app.db.models import SubmissionStatus


class SubmissionBase(BaseModel):
    """Base submission schema"""
    dagbani_text: str
    english_translation: Optional[str] = None
    pronunciation_notes: Optional[str] = None
    grammar_notes: Optional[str] = None


class SubmissionCreate(SubmissionBase):
    """Schema for creating a submission"""
    pass


class SubmissionUpdate(BaseModel):
    """Schema for updating a submission"""
    dagbani_text: Optional[str] = None
    english_translation: Optional[str] = None
    pronunciation_notes: Optional[str] = None
    grammar_notes: Optional[str] = None
    status: Optional[SubmissionStatus] = None


class SubmissionResponse(SubmissionBase):
    """Schema for submission response"""
    id: int
    submitter_id: int
    audio_file_path: Optional[str] = None
    status: SubmissionStatus
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class SubmissionWithModeration(SubmissionResponse):
    """Submission with moderation details"""
    moderations: list = []

