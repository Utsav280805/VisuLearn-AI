"""
VisuLearn AI - Audio Utilities
Handles text-to-speech, audio caching, and speed adjustment.
"""

import os
import hashlib
import tempfile
import logging
import re

from config.settings import settings

logger = logging.getLogger(__name__)


def text_to_speech(text: str, language: str = "en", output_dir: str | None = None) -> str | None:
    """
    Convert text to an MP3 audio file using gTTS.

    Returns the path to the generated audio file, or None on failure.
    """
    if not text or not text.strip():
        return None

    output_dir = output_dir or settings.OUTPUT_DIR
    os.makedirs(output_dir, exist_ok=True)

    # Cache key based on content + language
    cache_key = hashlib.md5(f"{text}_{language}".encode()).hexdigest()
    cached_path = os.path.join(settings.CACHE_DIR, f"audio_{cache_key}.mp3")

    if settings.ENABLE_CACHE and os.path.exists(cached_path):
        logger.info("Audio cache hit")
        return cached_path

    try:
        from gtts import gTTS

        # Preprocess text for better narration
        clean = _preprocess_for_tts(text)

        tts = gTTS(text=clean, lang=language, slow=False)
        out_path = cached_path if settings.ENABLE_CACHE else os.path.join(
            output_dir, f"audio_{cache_key}.mp3"
        )
        tts.save(out_path)
        logger.info(f"Audio generated: {out_path}")
        return out_path

    except Exception as e:
        logger.error(f"TTS generation failed: {e}")
        return None


def _preprocess_for_tts(text: str) -> str:
    """Clean markdown and add natural pauses for narration."""
    # Remove markdown formatting
    clean = re.sub(r"#{1,6}\s*", "", text)  # headings
    clean = re.sub(r"\*\*(.*?)\*\*", r"\1", clean)  # bold
    clean = re.sub(r"\*(.*?)\*", r"\1", clean)  # italic
    clean = re.sub(r"`(.*?)`", r"\1", clean)  # inline code

    # Convert bullet points to speech-friendly format
    clean = re.sub(r"^\s*[-•]\s*", "... ", clean, flags=re.MULTILINE)

    # Expand abbreviations
    abbreviations = {
        "e.g.": "for example",
        "i.e.": "that is",
        "etc.": "and so on",
        "vs.": "versus",
    }
    for abbr, full in abbreviations.items():
        clean = clean.replace(abbr, full)

    return clean.strip()


def get_audio_duration(file_path: str) -> float:
    """Return the duration of an audio file in seconds."""
    try:
        from pydub import AudioSegment
        audio = AudioSegment.from_file(file_path)
        return len(audio) / 1000.0
    except Exception:
        return 0.0
