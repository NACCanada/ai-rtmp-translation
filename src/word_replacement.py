"""
Word replacement service for correcting transcription errors
"""
import re
import json
import csv
import io
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WordReplacementService:
    """Handles word/phrase replacements after transcription"""

    def __init__(self, replacements_file="./word_replacements.json"):
        """
        Initialize word replacement service

        Args:
            replacements_file: Path to JSON file containing replacements
        """
        self.replacements_file = Path(replacements_file)
        self.replacements = {}
        self.case_sensitive = {}
        self._load_replacements()

    def _load_replacements(self):
        """Load replacements from file"""
        if self.replacements_file.exists():
            try:
                with open(self.replacements_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.replacements = data.get('replacements', {})
                    self.case_sensitive = data.get('case_sensitive', {})
                logger.info(f"Loaded {len(self.replacements)} word replacements")
            except Exception as e:
                logger.error(f"Error loading replacements: {e}")
                self.replacements = {}
                self.case_sensitive = {}
        else:
            logger.info("No replacement file found, starting with empty replacements")
            self.replacements = {}
            self.case_sensitive = {}

    def _save_replacements(self):
        """Save replacements to file"""
        try:
            data = {
                'replacements': self.replacements,
                'case_sensitive': self.case_sensitive
            }
            with open(self.replacements_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info("Replacements saved successfully")
        except Exception as e:
            logger.error(f"Error saving replacements: {e}")

    def add_replacement(self, original, replacement, case_sensitive=False):
        """
        Add a word/phrase replacement

        Args:
            original: Word/phrase to replace
            replacement: Replacement word/phrase
            case_sensitive: Whether replacement is case-sensitive
        """
        original = original.strip()
        replacement = replacement.strip()

        if not original:
            return False

        self.replacements[original] = replacement
        self.case_sensitive[original] = case_sensitive

        self._save_replacements()
        logger.info(f"Added replacement: '{original}' -> '{replacement}' (case_sensitive={case_sensitive})")
        return True

    def remove_replacement(self, original):
        """
        Remove a word/phrase replacement

        Args:
            original: Word/phrase to remove from replacements
        """
        if original in self.replacements:
            del self.replacements[original]
            if original in self.case_sensitive:
                del self.case_sensitive[original]
            self._save_replacements()
            logger.info(f"Removed replacement: '{original}'")
            return True
        return False

    def apply_replacements(self, text):
        """
        Apply all replacements to text

        Args:
            text: Input text from transcription

        Returns:
            Text with replacements applied
        """
        if not text or not self.replacements:
            return text

        result = text

        # Sort replacements by length (longest first) to handle overlapping matches
        sorted_replacements = sorted(
            self.replacements.items(),
            key=lambda x: len(x[0]),
            reverse=True
        )

        for original, replacement in sorted_replacements:
            case_sensitive = self.case_sensitive.get(original, False)

            if case_sensitive:
                # Case-sensitive replacement using word boundaries
                pattern = r'\b' + re.escape(original) + r'\b'
                result = re.sub(pattern, replacement, result)
            else:
                # Case-insensitive replacement using word boundaries
                pattern = r'\b' + re.escape(original) + r'\b'
                result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)

        if result != text:
            logger.info(f"Replacements applied: '{text}' -> '{result}'")

        return result

    def get_all_replacements(self):
        """
        Get all configured replacements

        Returns:
            List of replacement dictionaries
        """
        replacements_list = []
        for original, replacement in self.replacements.items():
            replacements_list.append({
                'original': original,
                'replacement': replacement,
                'case_sensitive': self.case_sensitive.get(original, False)
            })
        return replacements_list

    def clear_all_replacements(self):
        """Clear all replacements"""
        self.replacements = {}
        self.case_sensitive = {}
        self._save_replacements()
        logger.info("All replacements cleared")

    def import_replacements(self, replacements_list):
        """
        Import multiple replacements at once

        Args:
            replacements_list: List of dicts with 'original', 'replacement', 'case_sensitive'
        """
        for item in replacements_list:
            original = item.get('original', '').strip()
            replacement = item.get('replacement', '').strip()
            case_sensitive = item.get('case_sensitive', False)

            if original:
                self.replacements[original] = replacement
                self.case_sensitive[original] = case_sensitive

        self._save_replacements()
        logger.info(f"Imported {len(replacements_list)} replacements")

    def export_replacements(self):
        """
        Export replacements as JSON string

        Returns:
            JSON string of all replacements
        """
        data = {
            'replacements': self.replacements,
            'case_sensitive': self.case_sensitive
        }
        return json.dumps(data, indent=2, ensure_ascii=False)

    def export_to_csv(self):
        """
        Export replacements to CSV format

        Returns:
            CSV string
        """
        output = io.StringIO()
        writer = csv.writer(output)

        # Write header
        writer.writerow(['Original', 'Replacement', 'Case Sensitive'])

        # Write data
        for original, replacement in self.replacements.items():
            case_sensitive = self.case_sensitive.get(original, False)
            writer.writerow([original, replacement, 'yes' if case_sensitive else 'no'])

        return output.getvalue()

    def import_from_csv(self, csv_content):
        """
        Import replacements from CSV content

        Args:
            csv_content: CSV string or file content

        Returns:
            Number of replacements imported
        """
        try:
            # Parse CSV
            reader = csv.DictReader(io.StringIO(csv_content))

            count = 0
            for row in reader:
                original = row.get('Original', '').strip()
                replacement = row.get('Replacement', '').strip()
                case_sensitive_str = row.get('Case Sensitive', 'no').strip().lower()

                # Parse case sensitive field
                case_sensitive = case_sensitive_str in ['yes', 'true', '1', 'y']

                if original and replacement:
                    self.replacements[original] = replacement
                    self.case_sensitive[original] = case_sensitive
                    count += 1

            if count > 0:
                self._save_replacements()
                logger.info(f"Imported {count} replacements from CSV")

            return count

        except Exception as e:
            logger.error(f"Error importing CSV: {e}")
            raise


def load_default_liturgical_replacements():
    """
    Returns a list of common liturgical term replacements
    These can be imported as defaults
    """
    return [
        # Common liturgical terms
        {'original': 'eucharist', 'replacement': 'Eucharist', 'case_sensitive': False},
        {'original': 'mass', 'replacement': 'Mass', 'case_sensitive': False},
        {'original': 'holy spirit', 'replacement': 'Holy Spirit', 'case_sensitive': False},
        {'original': 'father son', 'replacement': 'Father, Son', 'case_sensitive': False},

        # Common transcription errors
        {'original': 'our father', 'replacement': 'Our Father', 'case_sensitive': False},
        {'original': 'hail mary', 'replacement': 'Hail Mary', 'case_sensitive': False},
        {'original': 'glory be', 'replacement': 'Glory Be', 'case_sensitive': False},

        # Biblical names (examples)
        {'original': 'jesus christ', 'replacement': 'Jesus Christ', 'case_sensitive': False},
        {'original': 'virgin mary', 'replacement': 'Virgin Mary', 'case_sensitive': False},
        {'original': 'st joseph', 'replacement': 'St. Joseph', 'case_sensitive': False},
        {'original': 'saint joseph', 'replacement': 'St. Joseph', 'case_sensitive': False},
    ]
