"""
VisuLearn AI - Content Simplification Agent
Transforms academic text into accessible, Grade 6-8 reading level content.
Uses LangChain with Ollama (Llama 3) for local inference.
"""

import logging
from config.prompts import CONTENT_SIMPLIFICATION_PROMPT, FURTHER_SIMPLIFICATION_PROMPT
from config.settings import settings
from utils.text_processing import assess_reading_level, chunk_text

logger = logging.getLogger(__name__)


class ContentAgent:
    """
    Simplifies educational content for rural and disabled students.

    Pipeline:
      1. Chunk the input text
      2. Simplify each chunk via LLM
      3. Validate reading level
      4. Re-simplify if too complex
    """

    def __init__(self, llm=None):
        self.llm = llm
        self._init_llm()

    def _init_llm(self):
        """Initialize the LLM – falls back to a mock if Ollama is unavailable."""
        if self.llm is not None:
            return

        try:
            from langchain_community.llms import Ollama

            self.llm = Ollama(
                model=settings.LLM_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                base_url=settings.OLLAMA_HOST,
            )
            # Quick connectivity check
            self.llm.invoke("Hi")
            logger.info(f"Connected to Ollama ({settings.LLM_MODEL})")
        except Exception as e:
            logger.warning(f"Ollama unavailable ({e}). Using demo mode.")
            self.llm = None

    # ── Public API ─────────────────────────────────────────────────

    def simplify(self, text: str, target_level: int | None = None) -> dict:
        """
        Simplify a block of text.

        Returns:
            {
                "simplified_text": str,
                "reading_level": float,
                "word_count": int,
                "original_word_count": int,
                "sections": list[str],
            }
        """
        target_level = target_level or settings.TARGET_READING_LEVEL

        # Chunk long documents
        chunks = chunk_text(text, chunk_size=settings.CHUNK_SIZE, overlap=settings.CHUNK_OVERLAP)

        simplified_chunks: list[str] = []
        for chunk in chunks:
            simplified = self._simplify_chunk(chunk, target_level)
            simplified_chunks.append(simplified)

        full_simplified = "\n\n".join(simplified_chunks)
        level = assess_reading_level(full_simplified)

        return {
            "simplified_text": full_simplified,
            "reading_level": level,
            "word_count": len(full_simplified.split()),
            "original_word_count": len(text.split()),
            "sections": simplified_chunks,
        }

    # ── Private helpers ────────────────────────────────────────────

    def _simplify_chunk(self, chunk: str, target_level: int) -> str:
        """Simplify a single text chunk using the LLM."""
        if self.llm is None:
            return self._demo_simplify(chunk)

        try:
            prompt = CONTENT_SIMPLIFICATION_PROMPT.format(text=chunk)
            result = self.llm.invoke(prompt)

            # Validate reading level; re-simplify if too complex
            level = assess_reading_level(result)
            if level > target_level + 2:
                result = self._further_simplify(result, target_level)

            return result.strip()
        except Exception as e:
            logger.error(f"Simplification failed: {e}")
            return self._demo_simplify(chunk)

    def _further_simplify(self, text: str, target_level: int) -> str:
        """Second pass for text that's still too complex."""
        try:
            prompt = FURTHER_SIMPLIFICATION_PROMPT.format(text=text, level=target_level)
            return self.llm.invoke(prompt).strip()
        except Exception:
            return text

    @staticmethod
    def _demo_simplify(text: str) -> str:
        """
        Fallback simplification when LLM is unavailable.
        Provides a reasonable demo output so the UI can still function.
        """
        sentences = text.replace("\n", " ").split(". ")
        simplified_lines: list[str] = []

        for s in sentences[:8]:
            s = s.strip()
            if not s:
                continue
            # Truncate long sentences
            words = s.split()
            if len(words) > 15:
                s = " ".join(words[:15]) + "..."
            simplified_lines.append(f"• {s}")

        header = "## 📝 Simplified Notes\n\n"
        body = "\n".join(simplified_lines)
        footer = "\n\n> *These notes were simplified for easy reading.*"
        return header + body + footer
