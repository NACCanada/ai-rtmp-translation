"""
Simple TTS service using macOS 'say' command for testing
This is a temporary solution until Piper TTS is properly installed
"""
import subprocess
import numpy as np
import tempfile
import wave
import os
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SimpleTTSService:
    """Simple TTS using macOS say command"""

    def __init__(self, sample_rate=22050):
        self.sample_rate = sample_rate
        self.voices = {
            'en': {'male': 'Alex', 'female': 'Samantha'},
            'fr': {'male': 'Thomas', 'female': 'Amelie'},
            'es': {'male': 'Jorge', 'female': 'Monica'},
            'de': {'male': 'Yannick', 'female': 'Anna'},
            'it': {'male': 'Luca', 'female': 'Alice'},
        }

    def synthesize(self, text, language='fr', gender='female'):
        """
        Convert text to speech using macOS say command

        Args:
            text: Text to convert
            language: Target language
            gender: Voice gender

        Returns:
            Audio array
        """
        if not text or not text.strip():
            return np.array([], dtype=np.float32)

        try:
            # Get voice for language/gender
            voice = self.voices.get(language, {}).get(gender, 'Samantha')

            # Create temp file
            with tempfile.NamedTemporaryFile(suffix='.aiff', delete=False) as temp_aiff:
                temp_aiff_path = temp_aiff.name

            with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_wav:
                temp_wav_path = temp_wav.name

            try:
                # Use macOS say command
                subprocess.run([
                    'say', '-v', voice, '-o', temp_aiff_path, text
                ], check=True, capture_output=True)

                # Convert to WAV using ffmpeg
                subprocess.run([
                    'ffmpeg', '-i', temp_aiff_path,
                    '-ar', str(self.sample_rate),
                    '-ac', '1',
                    '-y',
                    temp_wav_path
                ], check=True, capture_output=True)

                # Read WAV file
                with wave.open(temp_wav_path, 'rb') as wav_file:
                    audio_data = wav_file.readframes(wav_file.getnframes())
                    audio_array = np.frombuffer(audio_data, dtype=np.int16)
                    audio_array = audio_array.astype(np.float32) / 32768.0

                logger.info(f"Synthesized audio with voice {voice}: {text[:50]}...")
                return audio_array

            finally:
                # Clean up temp files
                if os.path.exists(temp_aiff_path):
                    os.unlink(temp_aiff_path)
                if os.path.exists(temp_wav_path):
                    os.unlink(temp_wav_path)

        except Exception as e:
            logger.error(f"Error synthesizing speech: {e}")
            return np.array([], dtype=np.float32)
