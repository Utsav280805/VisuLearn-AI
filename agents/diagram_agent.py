"""
VisuLearn AI - Diagram Generation Agent
Classifies text content and generates Mermaid.js diagrams.
Falls back to spatial text descriptions for blind users when rendering fails.
"""

import re
import logging
from config.prompts import (
    DIAGRAM_CLASSIFIER_PROMPT,
    MERMAID_FLOWCHART_PROMPT,
    MERMAID_HIERARCHY_PROMPT,
    MERMAID_CYCLE_PROMPT,
    DIAGRAM_DESCRIPTION_PROMPT,
)
from config.settings import settings

logger = logging.getLogger(__name__)

# ── Demo diagrams for offline / demo mode ─────────────────────────

DEMO_DIAGRAMS = {
    "FLOWCHART": """graph TD
    A[📥 Upload Content] --> B[🤖 AI Processing]
    B --> C[📝 Simplified Notes]
    B --> D[📊 Diagrams]
    B --> E[🔊 Audio Narration]
    C --> F[🎯 Quiz]
    D --> F
    E --> F
    F --> G[🏆 Achievement!]""",

    "HIERARCHY": """graph TD
    A[🌍 Living Things] --> B[🌱 Plants]
    A --> C[🐾 Animals]
    B --> D[🌳 Trees]
    B --> E[🌿 Herbs]
    C --> F[🐟 Fish]
    C --> G[🐦 Birds]
    C --> H[🦁 Mammals]""",

    "CYCLE": """graph LR
    A[🌊 Ocean] -->|Evaporation| B[☁️ Clouds]
    B -->|Condensation| C[🌧️ Rain]
    C -->|Collection| D[🏔️ Rivers]
    D -->|Flow| A""",
}


class DiagramAgent:
    """
    Generates visual diagrams from text content.

    Pipeline:
      1. Classify diagram type (flowchart / hierarchy / cycle / none)
      2. Generate Mermaid.js syntax via LLM
      3. Validate the syntax
      4. Produce a spatial text description for blind users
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
                temperature=0.2,
                base_url=settings.OLLAMA_HOST,
            )
            self.llm.invoke("Hi")
            logger.info("DiagramAgent LLM connected")
        except Exception as e:
            logger.warning(f"DiagramAgent LLM unavailable ({e}). Using demo mode.")
            self.llm = None

    # ── Public API ─────────────────────────────────────────────────

    def generate(self, text: str) -> dict:
        """
        Analyze text and generate an appropriate diagram.

        Returns:
            {
                "diagram": str | None,          # Mermaid code
                "diagram_type": str,
                "description": str,             # spatial text for blind users
                "error": str | None,
            }
        """
        diagram_type = self._classify(text)

        if diagram_type == "NONE":
            return {
                "diagram": None,
                "diagram_type": "NONE",
                "description": "This content does not require a visual diagram.",
                "error": None,
            }

        # Generate Mermaid code
        mermaid_code = self._generate_mermaid(text, diagram_type)
        is_valid, error = self._validate_mermaid(mermaid_code)

        if not is_valid:
            logger.warning(f"Invalid Mermaid ({error}) – using demo diagram")
            mermaid_code = DEMO_DIAGRAMS.get(diagram_type, DEMO_DIAGRAMS["FLOWCHART"])

        description = self._generate_description(text)

        return {
            "diagram": mermaid_code,
            "diagram_type": diagram_type,
            "description": description,
            "error": None,
        }

    # ── Classification ─────────────────────────────────────────────

    def _classify(self, text: str) -> str:
        """Use LLM to decide which diagram type fits best."""
        if self.llm is None:
            return "FLOWCHART"

        try:
            prompt = DIAGRAM_CLASSIFIER_PROMPT.format(text=text[:500])
            result = self.llm.invoke(prompt).strip().upper()

            valid_types = {"FLOWCHART", "HIERARCHY", "CYCLE", "COMPARISON", "TIMELINE", "RELATIONSHIP", "NONE"}
            for vt in valid_types:
                if vt in result:
                    return vt
            return "FLOWCHART"
        except Exception:
            return "FLOWCHART"

    # ── Mermaid Generation ─────────────────────────────────────────

    def _generate_mermaid(self, text: str, diagram_type: str) -> str:
        if self.llm is None:
            return DEMO_DIAGRAMS.get(diagram_type, DEMO_DIAGRAMS["FLOWCHART"])

        prompt_map = {
            "FLOWCHART": MERMAID_FLOWCHART_PROMPT,
            "HIERARCHY": MERMAID_HIERARCHY_PROMPT,
            "CYCLE": MERMAID_CYCLE_PROMPT,
        }
        prompt_template = prompt_map.get(diagram_type, MERMAID_FLOWCHART_PROMPT)

        try:
            raw = self.llm.invoke(prompt_template.format(text=text[:600]))
            return self._extract_mermaid(raw)
        except Exception as e:
            logger.error(f"Mermaid generation failed: {e}")
            return DEMO_DIAGRAMS.get(diagram_type, DEMO_DIAGRAMS["FLOWCHART"])

    @staticmethod
    def _extract_mermaid(llm_output: str) -> str:
        """Extract valid Mermaid code from LLM response."""
        # Try code block first
        match = re.search(r"```(?:mermaid)?\n(.*?)```", llm_output, re.DOTALL)
        if match:
            return match.group(1).strip()

        # Try raw graph/flowchart declaration
        match = re.search(
            r"(graph|flowchart|sequenceDiagram|classDiagram|stateDiagram|pie).*",
            llm_output, re.DOTALL,
        )
        if match:
            return match.group(0).strip()

        return llm_output.strip()

    # ── Validation ─────────────────────────────────────────────────

    @staticmethod
    def _validate_mermaid(code: str) -> tuple[bool, str | None]:
        """Validate Mermaid syntax superficially."""
        if not code or len(code) < 10:
            return False, "Code too short"

        if not re.match(
            r"^(graph|flowchart|sequenceDiagram|classDiagram|stateDiagram|pie|gitGraph)",
            code,
        ):
            return False, "Invalid diagram type"

        node_count = len(re.findall(r"\[.*?\]|\(.*?\)|\{.*?\}", code))
        if node_count > settings.MAX_DIAGRAM_NODES:
            return False, f"Too many nodes ({node_count} > {settings.MAX_DIAGRAM_NODES})"

        if code.count("[") != code.count("]"):
            return False, "Unmatched brackets"

        return True, None

    # ── Description for blind users ────────────────────────────────

    def _generate_description(self, text: str) -> str:
        if self.llm is None:
            return (
                "This diagram shows a step-by-step process. "
                "It starts at the top and flows downward through several connected stages, "
                "ending with the final result at the bottom."
            )
        try:
            prompt = DIAGRAM_DESCRIPTION_PROMPT.format(text=text[:500])
            return self.llm.invoke(prompt).strip()
        except Exception:
            return "A diagram illustrating the concepts described in the text."
