"""
VisuLearn AI - Application Settings
Centralizes all configurable parameters for the platform.
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Global application settings loaded from environment variables with sensible defaults."""

    # ── LLM Configuration ──────────────────────────────────────────
    LLM_MODEL: str = os.getenv("LLM_MODEL", "llama3")
    LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.3"))
    OLLAMA_HOST: str = os.getenv("OLLAMA_HOST", "http://localhost:11434")

    # ── Processing Limits ──────────────────────────────────────────
    MAX_FILE_SIZE_MB: int = 10
    MAX_PAGES_PER_UPLOAD: int = 50
    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 50

    # ── Reading Level ──────────────────────────────────────────────
    TARGET_READING_LEVEL: int = int(os.getenv("TARGET_READING_LEVEL", "6"))
    MAX_READING_LEVEL: int = 9

    # ── Audio Settings ─────────────────────────────────────────────
    SUPPORTED_LANGUAGES: dict = {
        "en": "English",
        "hi": "Hindi",
        "es": "Spanish",
        "bn": "Bengali",
        "ta": "Tamil",
        "te": "Telugu",
        "mr": "Marathi",
    }
    DEFAULT_LANGUAGE: str = os.getenv("DEFAULT_LANGUAGE", "en")
    TTS_ENGINE: str = os.getenv("TTS_ENGINE", "gtts")
    AUDIO_BITRATE: str = "64k"

    # ── Diagram Settings ───────────────────────────────────────────
    MAX_DIAGRAM_NODES: int = 12
    DIAGRAM_TIMEOUT_SECONDS: int = 10

    # ── Cache Settings ─────────────────────────────────────────────
    ENABLE_CACHE: bool = os.getenv("ENABLE_CACHE", "true").lower() == "true"
    CACHE_TTL_HOURS: int = 24

    # ── Paths ──────────────────────────────────────────────────────
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    UPLOAD_DIR: str = os.path.join(BASE_DIR, "uploads")
    CACHE_DIR: str = os.path.join(BASE_DIR, "cache")
    OUTPUT_DIR: str = os.path.join(BASE_DIR, "outputs")

    @classmethod
    def ensure_dirs(cls):
        """Create required directories if they do not exist."""
        for directory in [cls.UPLOAD_DIR, cls.CACHE_DIR, cls.OUTPUT_DIR]:
            os.makedirs(directory, exist_ok=True)


settings = Settings()
settings.ensure_dirs()
