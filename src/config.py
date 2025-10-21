"""
Configuration management for AI RTMP Translation
"""
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # RTMP Configuration
    RTMP_INPUT_URL = os.getenv('RTMP_INPUT_URL', 'rtmp://localhost:1935/live/input')
    RTMP_OUTPUT_URL = os.getenv('RTMP_OUTPUT_URL', 'rtmp://localhost:1935/live/output')

    # Whisper Configuration
    WHISPER_MODEL = os.getenv('WHISPER_MODEL', 'large-v3')
    WHISPER_DEVICE = os.getenv('WHISPER_DEVICE', 'cpu')
    WHISPER_COMPUTE_TYPE = os.getenv('WHISPER_COMPUTE_TYPE', 'int8')

    # Translation Configuration
    DEFAULT_TARGET_LANGUAGE = os.getenv('DEFAULT_TARGET_LANGUAGE', 'fr')

    # Audio Configuration
    SAMPLE_RATE = int(os.getenv('SAMPLE_RATE', '22050'))
    AUDIO_CHUNK_DURATION = int(os.getenv('AUDIO_CHUNK_DURATION', '3'))
    BUFFER_SIZE = int(os.getenv('BUFFER_SIZE', '4096'))

    # Piper TTS Configuration
    PIPER_MODEL_PATH = os.getenv('PIPER_MODEL_PATH', './models/piper')
    DEFAULT_VOICE_MALE = os.getenv('DEFAULT_VOICE_MALE', 'en_US-joe-medium')
    DEFAULT_VOICE_FEMALE = os.getenv('DEFAULT_VOICE_FEMALE', 'en_US-lessac-medium')

    # Flask Configuration
    FLASK_HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    FLASK_PORT = int(os.getenv('FLASK_PORT', '5000'))
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'

    # Supported Languages
    SUPPORTED_LANGUAGES = {
        'fr': 'French',
        'es': 'Spanish',
        'de': 'German',
        'it': 'Italian',
        'pt': 'Portuguese',
        'ru': 'Russian',
        'ja': 'Japanese',
        'ko': 'Korean',
        'zh-cn': 'Chinese',
        'ar': 'Arabic',
        'hi': 'Hindi',
        'pl': 'Polish',
        'nl': 'Dutch',
        'tr': 'Turkish'
    }

    # Piper Voice Models by Language
    PIPER_VOICES = {
        'en': {
            'male': ['en_US-joe-medium', 'en_GB-alan-medium'],
            'female': ['en_US-lessac-medium', 'en_GB-alba-medium']
        },
        'fr': {
            'male': ['fr_FR-siwis-medium'],
            'female': ['fr_FR-mls-medium']
        },
        'es': {
            'male': ['es_ES-davefx-medium'],
            'female': ['es_MX-ald-medium']
        },
        'de': {
            'male': ['de_DE-karlsson-low'],
            'female': ['de_DE-thorsten-medium']
        },
        'it': {
            'male': ['it_IT-riccardo-medium'],
            'female': ['it_IT-paola-medium']
        },
        'pt': {
            'male': [],
            'female': ['pt_BR-faber-medium']
        },
        'ru': {
            'male': ['ru_RU-dmitri-medium'],
            'female': ['ru_RU-irina-medium']
        },
        'pl': {
            'male': ['pl_PL-darkman-medium'],
            'female': ['pl_PL-gosia-medium']
        },
        'nl': {
            'male': ['nl_NL-nathalie-medium'],
            'female': ['nl_BE-rdh-medium']
        },
        'zh': {
            'male': [],
            'female': ['zh_CN-huayan-medium']
        }
    }
