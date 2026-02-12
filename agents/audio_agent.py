"""
VisuLearn AI - Audio Narration Agent
Converts simplified text to section-wise audio narration with caching.
"""

import logging
from utils.audio_utils import text_to_speech
from config.settings import settings

logger = logging.getLogger(__name__)


class AudioAgent:
    """
    Converts structured notes into audio narration.

    Features:
      - Section-wise audio generation
      - Multilingual support via gTTS
      - Cache-aware (skips re-generation)
    """

    def __init__(self):
        self.default_language = settings.DEFAULT_LANGUAGE

    def narrate(self, text: str, language: str | None = None) -> dict:
        """
        Generate audio from text.

        Returns:
            {
                "audio_file": str | None,
                "language": str,
                "success": bool,
            }
        """
        language = language or self.default_language

        audio_path = text_to_speech(text, language=language)

        if audio_path:
            return {
                "audio_file": audio_path,
                "language": language,
                "success": True,
            }

        logger.warning("Audio generation failed")
        return {
            "audio_file": None,
            "language": language,
            "success": False,
        }

    def narrate_sections(self, sections: list[str], language: str | None = None) -> list[dict]:
        """Generate audio for each section individually."""
        return [self.narrate(section, language) for section in sections]
