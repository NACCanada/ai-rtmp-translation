"""
Audio transcription using Whisper AI
"""
from faster_whisper import WhisperModel
import numpy as np
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TranscriptionService:
    """Handles audio transcription using Whisper"""

    def __init__(self, model_size="large-v3", device="cpu", compute_type="int8"):
        """
        Initialize Whisper model

        Args:
            model_size: Whisper model size (tiny, base, small, medium, large-v2, large-v3)
            device: Device to run on (cpu, cuda)
            compute_type: Computation type (float16, int8)
        """
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.model = None
        self._load_model()

    def _load_model(self):
        """Load Whisper model"""
        try:
            logger.info(f"Loading Whisper model: {self.model_size}")
            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type
            )
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Error loading Whisper model: {e}")
            raise

    def transcribe(self, audio_array, language="en"):
        """
        Transcribe audio to text

        Args:
            audio_array: Audio data as numpy array (float32, [-1.0, 1.0])
            language: Source language code (default: en for English)

        Returns:
            Transcribed text
        """
        try:
            # Ensure audio is in correct format
            if audio_array.dtype != np.float32:
                audio_array = audio_array.astype(np.float32)

            # Transcribe
            segments, info = self.model.transcribe(
                audio_array,
                language=language,
                beam_size=5,
                vad_filter=True,  # Voice Activity Detection
                vad_parameters=dict(min_silence_duration_ms=500)
            )

            # Combine all segments
            text = " ".join([segment.text for segment in segments])

            logger.info(f"Transcribed: {text}")
            return text.strip()

        except Exception as e:
            logger.error(f"Error transcribing audio: {e}")
            return ""

    def transcribe_with_timestamps(self, audio_array, language="en"):
        """
        Transcribe audio with timestamps

        Args:
            audio_array: Audio data as numpy array
            language: Source language code

        Returns:
            List of segments with timestamps and text
        """
        try:
            if audio_array.dtype != np.float32:
                audio_array = audio_array.astype(np.float32)

            segments, info = self.model.transcribe(
                audio_array,
                language=language,
                beam_size=5,
                vad_filter=True,
                vad_parameters=dict(min_silence_duration_ms=500)
            )

            results = []
            for segment in segments:
                results.append({
                    'start': segment.start,
                    'end': segment.end,
                    'text': segment.text
                })

            return results

        except Exception as e:
            logger.error(f"Error transcribing audio with timestamps: {e}")
            return []
