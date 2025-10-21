"""
RTMP Stream Handler for receiving and sending audio streams
"""
import subprocess
import threading
import queue
import time
import numpy as np
from pydub import AudioSegment
import io
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RTMPInputStream:
    """Handles incoming RTMP stream and extracts audio"""

    def __init__(self, rtmp_url, sample_rate=22050, chunk_duration=3):
        self.rtmp_url = rtmp_url
        self.sample_rate = sample_rate
        self.chunk_duration = chunk_duration
        self.chunk_size = sample_rate * chunk_duration
        self.audio_queue = queue.Queue()
        self.is_running = False
        self.process = None

    def start(self):
        """Start receiving RTMP stream"""
        self.is_running = True
        self.thread = threading.Thread(target=self._receive_stream)
        self.thread.daemon = True
        self.thread.start()
        logger.info(f"Started RTMP input stream from {self.rtmp_url}")

    def _receive_stream(self):
        """Receive and process RTMP stream using FFmpeg with auto-reconnect"""
        while self.is_running:
            try:
                # FFmpeg command to receive RTMP and output PCM audio
                command = [
                    'ffmpeg',
                    '-fflags', 'nobuffer',  # Reduce buffering
                    '-flags', 'low_delay',  # Low latency mode
                    '-rtmp_live', 'live',  # Optimize for live streaming
                    '-i', self.rtmp_url,
                    '-vn',  # Drop video
                    '-acodec', 'pcm_s16le',  # PCM 16-bit little-endian
                    '-ar', str(self.sample_rate),  # Sample rate
                    '-ac', '1',  # Mono
                    '-f', 's16le',  # Output format
                    '-'  # Output to stdout
                ]

                logger.info(f"Connecting to RTMP stream: {self.rtmp_url}")
                self.process = subprocess.Popen(
                    command,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    bufsize=10**8
                )

                bytes_per_sample = 2  # 16-bit = 2 bytes
                chunk_bytes = self.chunk_size * bytes_per_sample

                while self.is_running:
                    # Read audio chunk
                    audio_data = self.process.stdout.read(chunk_bytes)

                    if not audio_data:
                        logger.warning("Stream ended, will reconnect in 2 seconds...")
                        break

                    # Only process full chunks to avoid issues
                    if len(audio_data) == chunk_bytes:
                        # Convert bytes to numpy array
                        audio_array = np.frombuffer(audio_data, dtype=np.int16)

                        # Normalize to float32 [-1.0, 1.0]
                        audio_array = audio_array.astype(np.float32) / 32768.0

                        # Add to queue
                        self.audio_queue.put(audio_array)

                # Stream ended, wait before reconnecting
                if self.is_running:
                    logger.info("Reconnecting to RTMP stream...")
                    time.sleep(2)

            except Exception as e:
                logger.error(f"Error receiving RTMP stream: {e}")
                if self.is_running:
                    logger.info("Retrying connection in 2 seconds...")
                    time.sleep(2)
            finally:
                if self.process:
                    try:
                        self.process.terminate()
                        self.process.wait(timeout=2)
                    except:
                        self.process.kill()

        logger.info("RTMP input stream stopped")

    def get_audio_chunk(self, timeout=1):
        """Get next audio chunk from queue"""
        try:
            return self.audio_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def stop(self):
        """Stop receiving stream"""
        self.is_running = False
        if self.process:
            self.process.terminate()
        logger.info("Stopped RTMP input stream")


class RTMPOutputStream:
    """Handles outgoing RTMP stream for translated audio"""

    def __init__(self, rtmp_url, sample_rate=22050):
        self.rtmp_url = rtmp_url
        self.sample_rate = sample_rate
        self.is_running = False
        self.process = None

    def start(self):
        """Start RTMP output stream"""
        try:
            # FFmpeg command to send audio to RTMP
            command = [
                'ffmpeg',
                '-f', 's16le',  # Input format
                '-ar', str(self.sample_rate),  # Sample rate
                '-ac', '1',  # Mono
                '-i', '-',  # Input from stdin
                '-acodec', 'aac',  # AAC codec for RTMP
                '-b:a', '128k',  # Audio bitrate
                '-ar', '44100',  # Output sample rate (RTMP standard)
                '-f', 'flv',  # FLV format for RTMP
                '-flvflags', 'no_duration_filesize',  # FLV flags for streaming
                self.rtmp_url
            ]

            logger.info(f"Starting RTMP output to {self.rtmp_url}")
            self.process = subprocess.Popen(
                command,
                stdin=subprocess.PIPE,
                stderr=subprocess.PIPE,
                stdout=subprocess.PIPE
            )

            self.is_running = True
            logger.info(f"Started RTMP output stream to {self.rtmp_url}")

        except Exception as e:
            logger.error(f"Error starting RTMP output stream: {e}")

    def write_audio(self, audio_array):
        """Write audio data to RTMP stream"""
        if not self.is_running or not self.process:
            return

        try:
            # Check if process is still alive
            if self.process.poll() is not None:
                logger.error(f"RTMP output process died. Return code: {self.process.returncode}")
                # Read stderr for error details
                stderr = self.process.stderr.read()
                if stderr:
                    logger.error(f"FFmpeg error: {stderr.decode('utf-8', errors='ignore')}")
                self.is_running = False
                return

            # Convert float32 [-1.0, 1.0] to int16
            audio_int16 = (audio_array * 32768).astype(np.int16)

            # Write to FFmpeg stdin
            self.process.stdin.write(audio_int16.tobytes())
            self.process.stdin.flush()

        except BrokenPipeError:
            logger.error("Broken pipe - RTMP output stream disconnected")
            self.is_running = False
        except Exception as e:
            logger.error(f"Error writing to RTMP stream: {e}")

    def stop(self):
        """Stop RTMP output stream"""
        self.is_running = False
        if self.process:
            try:
                self.process.stdin.close()
                self.process.terminate()
                self.process.wait(timeout=5)
            except:
                self.process.kill()
        logger.info("Stopped RTMP output stream")
