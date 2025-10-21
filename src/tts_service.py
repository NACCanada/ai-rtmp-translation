"""
Text-to-Speech service using Google TTS
"""
import io
import numpy as np
import logging
from gtts import gTTS
from pydub import AudioSegment

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class PiperTTSService:
    """Handles text-to-speech conversion using Google TTS"""

    def __init__(self, model_path="./models/piper", sample_rate=22050):
        """
        Initialize Google TTS service

        Args:
            model_path: Not used (kept for compatibility)
            sample_rate: Audio sample rate
        """
        self.sample_rate = sample_rate
        logger.info("Google TTS service initialized")

    def _get_language_code(self, language):
        """Convert language code to gTTS format"""
        # Map custom codes to gTTS language codes
        language_map = {
            'en': 'en',
            'fr': 'fr',
            'es': 'es',
            'de': 'de',
            'it': 'it',
            'pt': 'pt',
            'ru': 'ru',
            'pl': 'pl',
            'nl': 'nl',
            'zh-cn': 'zh-CN',
            'ja': 'ja',
            'ko': 'ko',
            'ar': 'ar',
            'hi': 'hi',
            'tr': 'tr'
        }
        return language_map.get(language, 'en')

    def synthesize(self, text, language='fr', gender='female'):
        """
        Convert text to speech using Google TTS

        Args:
            text: Text to convert to speech
            language: Target language code
            gender: Voice gender (not used by gTTS, kept for compatibility)

        Returns:
            Audio data as numpy array (float32, [-1.0, 1.0])
        """
        if not text or not text.strip():
            return np.array([], dtype=np.float32)

        try:
            # Get language code for gTTS
            lang_code = self._get_language_code(language)

            logger.info(f"Synthesizing ({lang_code}): {text[:50]}...")

            # Create gTTS object
            tts = gTTS(text=text, lang=lang_code, slow=False)

            # Save to BytesIO buffer
            audio_buffer = io.BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)

            # Load audio with pydub
            audio_segment = AudioSegment.from_mp3(audio_buffer)

            # Convert to target sample rate and mono
            audio_segment = audio_segment.set_frame_rate(self.sample_rate).set_channels(1)

            # Convert to numpy array
            samples = np.array(audio_segment.get_array_of_samples(), dtype=np.int16)

            # Normalize to float32 [-1.0, 1.0]
            audio_array = samples.astype(np.float32) / 32768.0

            logger.info(f"Synthesized {len(audio_array)} samples ({len(audio_array)/self.sample_rate:.2f}s)")
            return audio_array

        except Exception as e:
            logger.error(f"Error synthesizing speech: {e}")
            # Return silence on error
            return np.zeros(self.sample_rate, dtype=np.float32)

    def get_available_voices(self):
        """Get list of available voice models (placeholder for compatibility)"""
        return {}
