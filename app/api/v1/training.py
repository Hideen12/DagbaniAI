"""
AI Training endpoints
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.db.database import get_db
from app.db.models import User, TrainingData, TrainingCycle
from app.api.dependencies import require_admin
from app.services.ai_service import AIService

router = APIRouter()


@router.get("/data", response_model=List[dict])
async def get_training_data(
    skip: int = 0,
    limit: int = 100,
    used_in_training: bool = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get approved training data"""
    query = db.query(TrainingData)
    
    if used_in_training is not None:
        query = query.filter(TrainingData.used_in_training == used_in_training)
    
    training_data = query.offset(skip).limit(limit).all()
    
    return [
        {
            "id": td.id,
            "dagbani_text": td.dagbani_text,
            "english_translation": td.english_translation,
            "audio_file_path": td.audio_file_path,
            "transcribed_text": td.transcribed_text,
            "created_at": td.created_at.isoformat() if td.created_at else None
        }
        for td in training_data
    ]


@router.get("/cycles", response_model=List[dict])
async def get_training_cycles(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Get all training cycles"""
    cycles = db.query(TrainingCycle).offset(skip).limit(limit).all()
    
    return [
        {
            "id": cycle.id,
            "cycle_name": cycle.cycle_name,
            "model_type": cycle.model_type,
            "training_data_count": cycle.training_data_count,
            "status": cycle.status,
            "started_at": cycle.started_at.isoformat() if cycle.started_at else None,
            "completed_at": cycle.completed_at.isoformat() if cycle.completed_at else None,
            "model_path": cycle.model_path
        }
        for cycle in cycles
    ]


@router.post("/process-stt")
async def process_speech_to_text(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Process audio files for speech-to-text transcription"""
    # Get training data with audio but no transcription
    training_data = db.query(TrainingData).filter(
        TrainingData.audio_file_path.isnot(None),
        TrainingData.transcribed_text.is_(None)
    ).all()
    
    if not training_data:
        return {"message": "No audio files to process", "processed": 0}
    
    ai_service = AIService()
    processed = 0
    
    for td in training_data:
        try:
            transcribed = ai_service.transcribe_audio(td.audio_file_path)
            if transcribed:
                td.transcribed_text = transcribed
                processed += 1
        except Exception as e:
            # Log error but continue processing
            print(f"Error processing {td.id}: {str(e)}")
    
    db.commit()
    
    return {"message": f"Processed {processed} audio files", "processed": processed}


@router.post("/start-training-cycle")
async def start_training_cycle(
    model_type: str,  # "stt" or "tts"
    cycle_name: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    """Start a new AI training cycle"""
    if model_type not in ["stt", "tts"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="model_type must be 'stt' or 'tts'"
        )
    
    # Get unused training data
    training_data_count = db.query(TrainingData).filter(
        TrainingData.used_in_training == False
    ).count()
    
    if training_data_count == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No new training data available"
        )
    
    # Create training cycle
    cycle = TrainingCycle(
        cycle_name=cycle_name or f"{model_type}_cycle_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        model_type=model_type,
        training_data_count=training_data_count,
        status="pending"
    )
    
    db.add(cycle)
    db.commit()
    db.refresh(cycle)
    
    # Note: Actual training would be triggered here (async job, queue, etc.)
    # For now, we just create the cycle record
    
    return {
        "message": "Training cycle created",
        "cycle_id": cycle.id,
        "cycle_name": cycle.cycle_name,
        "training_data_count": training_data_count
    }

