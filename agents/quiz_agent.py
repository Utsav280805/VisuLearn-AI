"""
VisuLearn AI - Quiz Generation Agent
Creates accessible multiple-choice quizzes from simplified content.
"""

import json
import re
import logging
from config.prompts import QUIZ_KEY_FACTS_PROMPT, QUIZ_MCQ_PROMPT
from config.settings import settings

logger = logging.getLogger(__name__)

# ── Demo quiz for offline mode ─────────────────────────────────────

DEMO_QUIZ = {
    "questions": [
        {
            "question": "What do plants need to make food?",
            "options": [
                {"text": "Sunlight", "emoji": "☀️", "correct": True},
                {"text": "Darkness", "emoji": "🌙", "correct": False},
                {"text": "Ice", "emoji": "🧊", "correct": False},
                {"text": "Sand", "emoji": "🏖️", "correct": False},
            ],
            "explanation": "Plants use sunlight for photosynthesis to make their own food.",
        },
        {
            "question": "What gas do plants release?",
            "options": [
                {"text": "Carbon Dioxide", "emoji": "💨", "correct": False},
                {"text": "Oxygen", "emoji": "🌬️", "correct": True},
                {"text": "Nitrogen", "emoji": "🔵", "correct": False},
                {"text": "Hydrogen", "emoji": "💧", "correct": False},
            ],
            "explanation": "During photosynthesis, plants release oxygen into the air.",
        },
        {
            "question": "Where do plants get water from?",
            "options": [
                {"text": "Leaves", "emoji": "🍃", "correct": False},
                {"text": "Flowers", "emoji": "🌸", "correct": False},
                {"text": "Roots", "emoji": "🌱", "correct": True},
                {"text": "Stem", "emoji": "🌿", "correct": False},
            ],
            "explanation": "Plants absorb water from the soil through their roots.",
        },
    ],
    "total": 3,
}


class QuizAgent:
    """
    Generates accessible multiple-choice quizzes from content.

    Features:
      - Auto-extract key facts
      - Generate simple MCQs with emojis
      - Positive-only feedback (no punishment)
    """

    def __init__(self, llm=None):
        self.llm = llm
        self._init_llm()

    def _init_llm(self):
        if self.llm is not None:
            return
        try:
            from langchain_community.llms import Ollama

            self.llm = Ollama(
                model=settings.LLM_MODEL,
                temperature=0.7,
                base_url=settings.OLLAMA_HOST,
            )
            self.llm.invoke("Hi")
            logger.info("QuizAgent LLM connected")
        except Exception as e:
            logger.warning(f"QuizAgent LLM unavailable ({e}). Using demo mode.")
            self.llm = None

    # ── Public API ─────────────────────────────────────────────────

    def create(self, text: str, num_questions: int = 3) -> dict:
        """
        Generate a quiz from simplified text.

        Returns:
            {"questions": [...], "total": int}
        """
        if self.llm is None:
            return DEMO_QUIZ

        try:
            facts = self._extract_facts(text)
            questions = []
            for fact in facts[:num_questions]:
                q = self._generate_mcq(fact, text)
                if q:
                    questions.append(q)

            if not questions:
                return DEMO_QUIZ

            return {"questions": questions, "total": len(questions)}
        except Exception as e:
            logger.error(f"Quiz generation failed: {e}")
            return DEMO_QUIZ

    # ── Private helpers ────────────────────────────────────────────

    def _extract_facts(self, text: str) -> list[str]:
        try:
            prompt = QUIZ_KEY_FACTS_PROMPT.format(text=text[:800])
            response = self.llm.invoke(prompt)
            facts = re.findall(r"FACT:\s*(.*?)(?:\n|$)", response)
            return [f.strip() for f in facts if f.strip()]
        except Exception:
            return []

    def _generate_mcq(self, fact: str, context: str) -> dict | None:
        try:
            prompt = QUIZ_MCQ_PROMPT.format(fact=fact, context=context[:500])
            response = self.llm.invoke(prompt)

            # Try to extract JSON from response
            json_match = re.search(r"\{.*\}", response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return None
        except (json.JSONDecodeError, Exception):
            return None
