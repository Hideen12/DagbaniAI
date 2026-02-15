"""
Database Models
"""

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.database import Base
import enum


class UserRole(str, enum.Enum):
    """User roles in the system"""
    TEACHER = "teacher"
    MODERATOR = "moderator"
    ADMIN = "admin"


class SubmissionStatus(str, enum.Enum):
    """Status of data submissions"""
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class User(Base):
    """User model"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    role = Column(Enum(UserRole), default=UserRole.TEACHER, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    submissions = relationship("Submission", back_populates="submitter")
    moderations = relationship("Moderation", back_populates="moderator")


class Submission(Base):
    """Data submission model - for teachers to submit text and audio"""
    __tablename__ = "submissions"
    
    id = Column(Integer, primary_key=True, index=True)
    submitter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Content
    dagbani_text = Column(Text, nullable=False)
    english_translation = Column(Text, nullable=True)
    audio_file_path = Column(String, nullable=True)
    pronunciation_notes = Column(Text, nullable=True)
    grammar_notes = Column(Text, nullable=True)
    
    # Status
    status = Column(Enum(SubmissionStatus), default=SubmissionStatus.PENDING, nullable=False)
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    submitter = relationship("User", back_populates="submissions")
    moderations = relationship("Moderation", back_populates="submission")
    training_data = relationship("TrainingData", back_populates="submission")


class Moderation(Base):
    """Moderation record - tracks moderator reviews"""
    __tablename__ = "moderations"
    
    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), nullable=False)
    moderator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Review
    status = Column(Enum(SubmissionStatus), nullable=False)
    review_notes = Column(Text, nullable=True)
    
    # Metadata
    reviewed_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    submission = relationship("Submission", back_populates="moderations")
    moderator = relationship("User", back_populates="moderations")


class TrainingData(Base):
    """Approved training data for AI models"""
    __tablename__ = "training_data"
    
    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), nullable=False)
    
    # Data
    dagbani_text = Column(Text, nullable=False)
    english_translation = Column(Text, nullable=True)
    audio_file_path = Column(String, nullable=True)
    
    # Processing
    transcribed_text = Column(Text, nullable=True)  # STT output
    audio_duration = Column(Integer, nullable=True)  # seconds
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    used_in_training = Column(Boolean, default=False, nullable=False)
    
    # Relationships
    submission = relationship("Submission", back_populates="training_data")


class TrainingCycle(Base):
    """AI model training cycle tracking"""
    __tablename__ = "training_cycles"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Training info
    cycle_name = Column(String, nullable=False)
    model_type = Column(String, nullable=False)  # "stt" or "tts"
    training_data_count = Column(Integer, default=0)
    
    # Status
    status = Column(String, default="pending")  # pending, training, completed, failed
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Results
    model_path = Column(String, nullable=True)
    accuracy_metrics = Column(Text, nullable=True)  # JSON string
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())


