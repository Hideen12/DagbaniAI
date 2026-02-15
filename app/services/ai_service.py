"""
AI Service for Speech-to-Text and Text-to-Speech
"""

import os
import whisper
from app.core.config import settings
import torch
import whisper


# TTS is optional (requires Python <=3.12)
try:
    from TTS.api import TTS
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

class AIService:
    """Service for AI model operations"""
    
    def __init__(self):
        """Initialize AI models"""
        self.whisper_model = None
        self.tts_model = None
        self._load_models()
    
    def _load_models(self):
        """Lazy load models when needed"""
        # Models will be loaded on first use
        pass
    
    def transcribe_audio(self, audio_file_path: str) -> str:
        """
        Transcribe audio file to text using Whisper
        
        Args:
            audio_file_path: Path to audio file
            
        Returns:
            Transcribed text
        """
        if not os.path.exists(audio_file_path):
            raise FileNotFoundError(f"Audio file not found: {audio_file_path}")
        
        # Load Whisper model if not loaded
        if self.whisper_model is None:
            self.whisper_model = whisper.load_model(settings.WHISPER_MODEL)
        
        # Transcribe
        result = self.whisper_model.transcribe(audio_file_path)
        return result["text"].strip()
    
    def text_to_speech(self, text: str, output_path: str) -> str:
        """
        Convert text to speech using Coqui TTS
        
        Args:
            text: Dagbani text to convert
            output_path: Path to save audio file
            
        Returns:
            Path to generated audio file
            
        Raises:
            ImportError: If TTS is not installed (requires Python <=3.12)
        """
        if not TTS_AVAILABLE:
            raise ImportError(
                "TTS (Coqui TTS) is not available. "
                "It requires Python <=3.12. "
                "Install it separately: pip install TTS"
            )
        
        # Load TTS model if not loaded
        if self.tts_model is None:
            # Initialize TTS model
            # Note: You'll need to train or use a pre-trained Dagbani TTS model
            # For now, using a generic multilingual model
            self.tts_model = TTS(model_name="tts_models/multilingual/multi-dataset/xtts_v2")
        
        # Generate speech
        self.tts_model.tts_to_file(
            text=text,
            file_path=output_path,
            speaker_wav=None,  # For voice cloning, provide a reference audio
            language="en"  # Update with Dagbani language code when available
        )
        
        return output_path
    
    def verify_pronunciation(self, reference_audio: str, user_audio: str) -> dict:
        """
        Verify user pronunciation against reference
        
        Args:
            reference_audio: Path to reference audio
            user_audio: Path to user's audio
            
        Returns:
            Dictionary with similarity score and feedback
        """
        # Transcribe both audios
        reference_text = self.transcribe_audio(reference_audio)
        user_text = self.transcribe_audio(user_audio)
        
        # Simple comparison (can be enhanced with phonetic analysis)
        is_correct = reference_text.lower() == user_text.lower()
        
        return {
            "is_correct": is_correct,
            "reference_text": reference_text,
            "user_text": user_text,
            "similarity": 1.0 if is_correct else 0.0
        }

