"""
Main translation pipeline orchestrator
"""
import threading
import time
import logging
import queue
import numpy as np
from .rtmp_handler import RTMPInputStream, RTMPOutputStream
from .transcription import TranscriptionService
from .translation import TranslationService
from .tts_service import PiperTTSService
from .word_replacement import WordReplacementService
from .config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TranslationPipeline:
    """Orchestrates the real-time translation pipeline"""

    def __init__(self):
        self.config = Config()
        self.is_running = False

        # Initialize services
        self.rtmp_input = None
        self.rtmp_output = None
        self.transcription_service = None
        self.translation_service = None
        self.tts_service = None
        self.word_replacement_service = None

        # Pipeline settings
        self.target_language = Config.DEFAULT_TARGET_LANGUAGE
        self.voice_gender = 'female'
        self.source_language = 'en'

        # Output audio queue for continuous streaming
        self.output_queue = queue.Queue()

    def initialize(self):
        """Initialize all services"""
        try:
            logger.info("Initializing translation pipeline...")

            # Initialize RTMP streams
            self.rtmp_input = RTMPInputStream(
                self.config.RTMP_INPUT_URL,
                sample_rate=self.config.SAMPLE_RATE,
                chunk_duration=self.config.AUDIO_CHUNK_DURATION
            )

            self.rtmp_output = RTMPOutputStream(
                self.config.RTMP_OUTPUT_URL,
                sample_rate=self.config.SAMPLE_RATE
            )

            # Initialize AI services
            logger.info("Loading Whisper model (this may take a moment)...")
            self.transcription_service = TranscriptionService(
                model_size=self.config.WHISPER_MODEL,
                device=self.config.WHISPER_DEVICE,
                compute_type=self.config.WHISPER_COMPUTE_TYPE
            )

            self.translation_service = TranslationService()

            self.tts_service = PiperTTSService(
                model_path=self.config.PIPER_MODEL_PATH,
                sample_rate=self.config.SAMPLE_RATE
            )

            # Initialize word replacement service
            self.word_replacement_service = WordReplacementService()

            logger.info("Pipeline initialized successfully")

        except Exception as e:
            logger.error(f"Error initializing pipeline: {e}")
            raise

    def set_target_language(self, language_code):
        """Set the target translation language"""
        self.target_language = language_code
        logger.info(f"Target language set to: {language_code}")

    def set_voice_gender(self, gender):
        """Set the TTS voice gender"""
        if gender in ['male', 'female']:
            self.voice_gender = gender
            logger.info(f"Voice gender set to: {gender}")

    def set_source_language(self, language_code):
        """Set the source language"""
        self.source_language = language_code
        logger.info(f"Source language set to: {language_code}")

    def start(self):
        """Start the translation pipeline"""
        if self.is_running:
            logger.warning("Pipeline is already running")
            return

        try:
            logger.info("Starting translation pipeline...")

            # Start RTMP streams
            self.rtmp_input.start()
            self.rtmp_output.start()

            self.is_running = True

            # Start processing thread
            self.processing_thread = threading.Thread(target=self._process_stream)
            self.processing_thread.daemon = True
            self.processing_thread.start()

            # Start output thread for continuous streaming
            self.output_thread = threading.Thread(target=self._output_stream)
            self.output_thread.daemon = True
            self.output_thread.start()

            logger.info("Pipeline started successfully")

        except Exception as e:
            logger.error(f"Error starting pipeline: {e}")
            self.stop()
            raise

    def _process_stream(self):
        """Main processing loop"""
        logger.info("Processing stream started")

        while self.is_running:
            try:
                # Get audio chunk from input stream
                audio_chunk = self.rtmp_input.get_audio_chunk(timeout=1)

                if audio_chunk is None:
                    continue

                # Step 1: Transcribe audio to text
                transcribed_text = self.transcription_service.transcribe(
                    audio_chunk,
                    language=self.source_language
                )

                if not transcribed_text:
                    continue

                logger.info(f"Transcribed: {transcribed_text}")

                # Step 2: Apply word replacements (after Whisper, before translation)
                corrected_text = self.word_replacement_service.apply_replacements(transcribed_text)

                if corrected_text != transcribed_text:
                    logger.info(f"After replacements: {corrected_text}")

                # Step 3: Translate text
                translated_text = self.translation_service.translate(
                    corrected_text,
                    source_lang=self.source_language,
                    target_lang=self.target_language
                )

                logger.info(f"Translated: {translated_text}")

                # Step 4: Synthesize translated text to speech
                synthesized_audio = self.tts_service.synthesize(
                    translated_text,
                    language=self.target_language,
                    gender=self.voice_gender
                )

                if len(synthesized_audio) == 0:
                    continue

                # Step 5: Add to output queue
                self.output_queue.put(synthesized_audio)

            except Exception as e:
                logger.error(f"Error in processing loop: {e}")
                time.sleep(0.1)

        logger.info("Processing stream stopped")

    def _output_stream(self):
        """Continuous output streaming thread"""
        logger.info("Output stream started")

        # Chunk size for continuous streaming (0.1 second chunks)
        chunk_samples = int(self.config.SAMPLE_RATE * 0.1)
        silence_chunk = np.zeros(chunk_samples, dtype=np.float32)

        while self.is_running:
            try:
                # Try to get audio from queue
                try:
                    audio_data = self.output_queue.get(timeout=0.1)
                    # Write the translated audio
                    self.rtmp_output.write_audio(audio_data)
                    logger.info(f"Wrote {len(audio_data)} audio samples to output")
                except queue.Empty:
                    # No translated audio available, send silence to keep stream alive
                    self.rtmp_output.write_audio(silence_chunk)

            except Exception as e:
                logger.error(f"Error in output loop: {e}")
                time.sleep(0.1)

        logger.info("Output stream stopped")

    def stop(self):
        """Stop the translation pipeline"""
        logger.info("Stopping translation pipeline...")

        self.is_running = False

        # Stop RTMP streams
        if self.rtmp_input:
            self.rtmp_input.stop()

        if self.rtmp_output:
            self.rtmp_output.stop()

        logger.info("Pipeline stopped")

    def get_status(self):
        """Get pipeline status"""
        return {
            'is_running': self.is_running,
            'target_language': self.target_language,
            'source_language': self.source_language,
            'voice_gender': self.voice_gender,
            'input_url': self.config.RTMP_INPUT_URL,
            'output_url': self.config.RTMP_OUTPUT_URL
        }
