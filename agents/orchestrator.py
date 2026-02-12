"""
VisuLearn AI - Orchestrator Agent
Routes tasks to specialized agents and aggregates results into a unified response.
"""

import logging
from agents.content_agent import ContentAgent
from agents.diagram_agent import DiagramAgent
from agents.audio_agent import AudioAgent
from agents.quiz_agent import QuizAgent
from utils.text_processing import (
    extract_text_from_pdf,
    extract_text_from_image,
    detect_file_type,
    clean_text,
)

logger = logging.getLogger(__name__)


class Orchestrator:
    """
    Main entry-point for document processing.

    Takes a raw uploaded file and user preferences, then coordinates:
      1. ContentAgent  → simplified notes
      2. DiagramAgent  → Mermaid diagram + text description
      3. AudioAgent    → MP3 narration
      4. QuizAgent     → accessible MCQ quiz
    """

    def __init__(self):
        self.content_agent = ContentAgent()
        self.diagram_agent = DiagramAgent()
        self.audio_agent = AudioAgent()
        self.quiz_agent = QuizAgent()
        logger.info("Orchestrator initialized with all agents")

    def process_document(self, uploaded_file, user_preferences: dict | None = None) -> dict:
        """
        End-to-end document processing pipeline.

        Args:
            uploaded_file: Streamlit UploadedFile object.
            user_preferences: dict with keys like audio_enabled, language, font_size.

        Returns:
            {
                "raw_text": str,
                "notes": str,
                "reading_level": float,
                "diagram": str | None,
                "diagram_type": str,
                "diagram_description": str,
                "audio_file": str | None,
                "quiz": dict,
            }
        """
        prefs = user_preferences or {}
        language = prefs.get("language", "en")
        audio_enabled = prefs.get("audio_enabled", True)

        # ── Step 1: Extract raw text ───────────────────────────────
        raw_text = self._extract_text(uploaded_file)
        raw_text = clean_text(raw_text)

        if not raw_text or len(raw_text) < 20:
            return self._empty_result("Could not extract enough text from the file.")

        # ── Step 2: Simplify content ───────────────────────────────
        content_result = self.content_agent.simplify(raw_text)
        simplified_text = content_result["simplified_text"]

        # ── Step 3: Generate diagram ───────────────────────────────
        diagram_result = self.diagram_agent.generate(simplified_text)

        # ── Step 4: Audio narration ────────────────────────────────
        audio_file = None
        if audio_enabled:
            audio_result = self.audio_agent.narrate(simplified_text, language=language)
            audio_file = audio_result.get("audio_file")

        # ── Step 5: Quiz generation ────────────────────────────────
        quiz = self.quiz_agent.create(simplified_text)

        return {
            "raw_text": raw_text,
            "notes": simplified_text,
            "reading_level": content_result.get("reading_level", 0),
            "word_count": content_result.get("word_count", 0),
            "original_word_count": content_result.get("original_word_count", 0),
            "diagram": diagram_result.get("diagram"),
            "diagram_type": diagram_result.get("diagram_type", "NONE"),
            "diagram_description": diagram_result.get("description", ""),
            "audio_file": audio_file,
            "quiz": quiz,
        }

    # ── Text extraction ────────────────────────────────────────────

    @staticmethod
    def _extract_text(uploaded_file) -> str:
        """Extract text based on file type."""
        filename = getattr(uploaded_file, "name", "unknown.txt")
        file_bytes = uploaded_file.read()
        file_type = detect_file_type(filename)

        if file_type == "pdf":
            return extract_text_from_pdf(file_bytes)
        elif file_type == "image":
            return extract_text_from_image(file_bytes)
        elif file_type == "text":
            return file_bytes.decode("utf-8", errors="ignore")
        else:
            return file_bytes.decode("utf-8", errors="ignore")

    @staticmethod
    def _empty_result(message: str) -> dict:
        return {
            "raw_text": "",
            "notes": f"⚠️ {message}",
            "reading_level": 0,
            "word_count": 0,
            "original_word_count": 0,
            "diagram": None,
            "diagram_type": "NONE",
            "diagram_description": "",
            "audio_file": None,
            "quiz": {"questions": [], "total": 0},
        }
