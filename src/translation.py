"""
Translation service for converting text between languages
"""
from deep_translator import GoogleTranslator
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TranslationService:
    """Handles text translation"""

    def __init__(self):
        self.translator_cache = {}

    def _get_translator(self, source_lang, target_lang):
        """Get or create translator for language pair"""
        key = f"{source_lang}_{target_lang}"

        if key not in self.translator_cache:
            self.translator_cache[key] = GoogleTranslator(
                source=source_lang,
                target=target_lang
            )

        return self.translator_cache[key]

    def translate(self, text, source_lang="en", target_lang="fr"):
        """
        Translate text from source to target language

        Args:
            text: Text to translate
            source_lang: Source language code (default: en)
            target_lang: Target language code (default: fr)

        Returns:
            Translated text
        """
        if not text or not text.strip():
            return ""

        try:
            # Handle language code variations
            target_lang = self._normalize_language_code(target_lang)
            source_lang = self._normalize_language_code(source_lang)

            translator = self._get_translator(source_lang, target_lang)
            translated = translator.translate(text)

            logger.info(f"Translated '{text}' to '{translated}'")
            return translated

        except Exception as e:
            logger.error(f"Error translating text: {e}")
            return text  # Return original text if translation fails

    def _normalize_language_code(self, lang_code):
        """Normalize language codes for translator"""
        # Map common variations to supported codes
        lang_map = {
            'zh-cn': 'zh-CN',
            'zh': 'zh-CN',
            'pt': 'pt',
            'en': 'en',
            'fr': 'fr',
            'es': 'es',
            'de': 'de',
            'it': 'it',
            'ru': 'ru',
            'ja': 'ja',
            'ko': 'ko',
            'ar': 'ar',
            'hi': 'hi',
            'pl': 'pl',
            'nl': 'nl',
            'tr': 'tr'
        }

        return lang_map.get(lang_code.lower(), lang_code)

    def get_supported_languages(self):
        """Get list of supported languages"""
        return {
            'en': 'English',
            'fr': 'French',
            'es': 'Spanish',
            'de': 'German',
            'it': 'Italian',
            'pt': 'Portuguese',
            'ru': 'Russian',
            'ja': 'Japanese',
            'ko': 'Korean',
            'zh-cn': 'Chinese (Simplified)',
            'ar': 'Arabic',
            'hi': 'Hindi',
            'pl': 'Polish',
            'nl': 'Dutch',
            'tr': 'Turkish'
        }
