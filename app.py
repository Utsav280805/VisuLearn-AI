"""
🎓 VisuLearn AI — Accessible Education Platform
Main Streamlit Application

An AI-powered platform that transforms complex educational materials into
simplified notes, diagrams, audio narrations, and gamified quizzes — designed
for visually impaired, dyslexic, and illiterate learners in rural areas.
"""

import streamlit as st
import logging
import sys
import os

# ── Path setup ─────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from agents.orchestrator import Orchestrator
from components.styles import inject_custom_css, inject_accessibility_css
from components.mermaid_renderer import render_mermaid
from components.gamification import (
    render_progress_bar,
    render_stat_badges,
    render_feature_card,
    render_quiz,
    check_and_show_achievements,
)

# ── Logging ────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger("visulearn")

# ═══════════════════════════════════════════════════════════════════
# PAGE CONFIG
# ═══════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="VisuLearn AI — Learn Anything, Your Way",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ═══════════════════════════════════════════════════════════════════
# INITIALIZE
# ═══════════════════════════════════════════════════════════════════


@st.cache_resource(show_spinner=False)
def load_orchestrator():
    """Load the AI orchestrator once (cached across reruns)."""
    return Orchestrator()


orchestrator = load_orchestrator()

# ── Session State Defaults ─────────────────────────────────────────
_defaults = {
    "page": "home",
    "processed": None,
    "chapters_completed": 0,
    "quiz_score": 0,
    "quiz_answers": {},
    "quiz_submitted": False,
    "shown_badges": set(),
    "total_uploads": 0,
}
for key, val in _defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ═══════════════════════════════════════════════════════════════════
# INJECT STYLES
# ═══════════════════════════════════════════════════════════════════
inject_custom_css()

# ═══════════════════════════════════════════════════════════════════
# SIDEBAR — Accessibility Settings
# ═══════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## ♿ Accessibility")
    st.markdown("---")

    audio_mode = st.toggle("🔊 Audio-First Mode", value=False, help="Auto-play audio narration")
    font_size = st.select_slider(
        "📏 Text Size",
        options=["Small", "Medium", "Large", "XL"],
        value="Medium",
    )
    high_contrast = st.toggle("🌗 High Contrast", value=False)
    dyslexia_font = st.toggle("🔤 Dyslexia-Friendly Font", value=False)

    language_map = {"English": "en", "Hindi": "hi", "Spanish": "es", "Bengali": "bn", "Tamil": "ta"}
    language_label = st.selectbox("🌍 Language", list(language_map.keys()), index=0)
    language = language_map[language_label]

    st.markdown("---")
    st.markdown("## 📊 Your Stats")
    render_stat_badges({
        "📚": f"{st.session_state.total_uploads} uploads",
        "🎓": f"{st.session_state.chapters_completed} chapters",
        "🏆": f"{st.session_state.quiz_score} pts",
    })

    st.markdown("---")
    st.markdown(
        '<div style="text-align:center;color:#9CA3AF;font-size:0.75rem;">'
        "Made with ❤️ for accessible education<br/>VisuLearn AI © 2026"
        "</div>",
        unsafe_allow_html=True,
    )

# Apply dynamic accessibility CSS
inject_accessibility_css(font_size, high_contrast, dyslexia_font)

# ═══════════════════════════════════════════════════════════════════
# KEYBOARD SHORTCUTS  (injected as invisible JS)
# ═══════════════════════════════════════════════════════════════════
st.components.v1.html(
    """
    <script>
    document.addEventListener('keydown', (e) => {
        if (e.key === '?' && !e.ctrlKey) {
            // Open sidebar on ? key
            const sidebar = parent.document.querySelector('[data-testid="stSidebar"]');
            if (sidebar) sidebar.click();
        }
    });
    </script>
    """,
    height=0,
)

# ═══════════════════════════════════════════════════════════════════
# HEADER
# ═══════════════════════════════════════════════════════════════════
st.markdown(
    """
    <div class="visulearn-header" role="banner">
        <h1>🎓 VisuLearn AI</h1>
        <p>AI-powered learning — simplified, visual, and accessible for everyone</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ═══════════════════════════════════════════════════════════════════
# MAIN CONTENT
# ═══════════════════════════════════════════════════════════════════

# ── Check for achievements ─────────────────────────────────────────
check_and_show_achievements(st.session_state)


# ───────────────────────────────────────────────────────────────────
# HOME / UPLOAD SECTION
# ───────────────────────────────────────────────────────────────────

if st.session_state.processed is None:
    # Feature cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_feature_card("📝", "Smart Notes", "AI simplifies complex text to easy language")
    with c2:
        render_feature_card("📊", "Auto Diagrams", "Visual flowcharts & mind maps generated")
    with c3:
        render_feature_card("🔊", "Audio Learning", "Listen to your lessons, hands-free")
    with c4:
        render_feature_card("🎯", "Fun Quizzes", "Gamified practice with achievements")

    st.markdown("<br>", unsafe_allow_html=True)

    # Upload area
    st.markdown(
        """
        <div class="upload-area" role="region" aria-label="Upload your textbook">
            <span class="upload-icon">📚</span>
            <div style="font-size:1.2rem;font-weight:700;color:#FAFAFA;">Upload Your Textbook</div>
            <div style="color:#9CA3AF;margin-top:0.3rem;">PDF, Images, or Text files — Max 10 MB</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    uploaded_file = st.file_uploader(
        "Upload your educational content",
        type=["pdf", "txt", "png", "jpg", "jpeg"],
        label_visibility="collapsed",
        help="Supported: PDF textbooks, photographs of pages, or plain text files.",
    )

    # Or paste text manually
    with st.expander("✏️ Or paste text manually"):
        manual_text = st.text_area(
            "Paste your educational content here",
            height=200,
            placeholder="Paste a paragraph from your textbook...",
        )
        manual_submit = st.button("🚀 Process Text", type="primary", use_container_width=True)

    # ── Process Upload ─────────────────────────────────────────────
    if uploaded_file is not None:
        with st.spinner("🤖 AI is reading and simplifying your content..."):
            result = orchestrator.process_document(
                uploaded_file,
                user_preferences={
                    "audio_enabled": audio_mode,
                    "language": language,
                    "font_size": font_size,
                },
            )
        st.session_state.processed = result
        st.session_state.total_uploads += 1
        st.session_state.chapters_completed += 1
        # Reset quiz state
        st.session_state.quiz_score = 0
        st.session_state.quiz_answers = {}
        st.session_state.quiz_submitted = False
        st.rerun()

    elif manual_submit and manual_text.strip():
        # Wrap text in a file-like object
        import io
        pseudo_file = io.BytesIO(manual_text.encode("utf-8"))
        pseudo_file.name = "pasted_text.txt"

        with st.spinner("🤖 AI is reading and simplifying your content..."):
            result = orchestrator.process_document(
                pseudo_file,
                user_preferences={
                    "audio_enabled": audio_mode,
                    "language": language,
                    "font_size": font_size,
                },
            )
        st.session_state.processed = result
        st.session_state.total_uploads += 1
        st.session_state.chapters_completed += 1
        st.session_state.quiz_score = 0
        st.session_state.quiz_answers = {}
        st.session_state.quiz_submitted = False
        st.rerun()


# ───────────────────────────────────────────────────────────────────
# RESULTS VIEW (after processing)
# ───────────────────────────────────────────────────────────────────

else:
    result = st.session_state.processed

    # ── Top Bar ────────────────────────────────────────────────────
    top_cols = st.columns([1, 3, 1])
    with top_cols[0]:
        if st.button("🏠 New Upload", use_container_width=True):
            st.session_state.processed = None
            st.session_state.quiz_score = 0
            st.session_state.quiz_answers = {}
            st.session_state.quiz_submitted = False
            st.rerun()
    with top_cols[1]:
        render_stat_badges({
            "📖": f"{result.get('original_word_count', 0)} → {result.get('word_count', 0)} words",
            "📊": f"Grade {result.get('reading_level', '?')} reading level",
        })
    with top_cols[2]:
        if st.button("🔊 Read Aloud", use_container_width=True):
            audio_file = result.get("audio_file")
            if audio_file and os.path.exists(audio_file):
                st.audio(audio_file, autoplay=True)

    st.markdown("---")

    # ── Tabbed Content ─────────────────────────────────────────────
    tab_notes, tab_diagram, tab_audio, tab_quiz = st.tabs(
        ["📝 Simplified Notes", "📊 Diagram", "🔊 Audio", "🎯 Quiz"]
    )

    # ────────────── TAB 1: NOTES ──────────────────────────────────
    with tab_notes:
        st.markdown("### 📝 Simplified Notes")
        notes = result.get("notes", "")
        if notes:
            st.markdown(notes)
        else:
            st.info("No notes were generated.")

        # Download
        if notes:
            st.download_button(
                "⬇️ Download Notes",
                data=notes,
                file_name="visulearn_notes.md",
                mime="text/markdown",
                use_container_width=True,
            )

    # ────────────── TAB 2: DIAGRAM ────────────────────────────────
    with tab_diagram:
        diagram_code = result.get("diagram")
        diagram_desc = result.get("diagram_description", "")

        if diagram_code:
            st.markdown(
                f"### 📊 Visual Diagram  ·  Type: `{result.get('diagram_type', 'AUTO')}`"
            )

            # Render Mermaid
            render_mermaid(diagram_code, height=450)

            # Accessibility: Audio description
            if diagram_desc:
                with st.expander("🔊 Hear Diagram Description (for screen readers)"):
                    st.markdown(diagram_desc)
        else:
            st.info("📊 No diagram was generated for this content.")

    # ────────────── TAB 3: AUDIO ──────────────────────────────────
    with tab_audio:
        st.markdown("### 🔊 Audio Narration")
        audio_file = result.get("audio_file")

        if audio_file and os.path.exists(audio_file):
            st.audio(audio_file, format="audio/mp3")

            # ── Audio Controls ─────────────────────────────────────
            cols_audio = st.columns(3)
            with cols_audio[0]:
                st.download_button(
                    "⬇️ Download Audio",
                    data=open(audio_file, "rb"),
                    file_name="visulearn_lesson.mp3",
                    mime="audio/mpeg",
                    use_container_width=True,
                )
            with cols_audio[1]:
                st.markdown(
                    '<span class="stat-badge">🎧 Auto-generated narration</span>',
                    unsafe_allow_html=True,
                )
            with cols_audio[2]:
                st.markdown(
                    f'<span class="stat-badge">🌍 {language_label}</span>',
                    unsafe_allow_html=True,
                )
        else:
            st.warning(
                "🔇 Audio generation is unavailable. "
                "Make sure gTTS is installed (`pip install gTTS`) and you have internet access."
            )

    # ────────────── TAB 4: QUIZ ───────────────────────────────────
    with tab_quiz:
        quiz_data = result.get("quiz", {})
        render_quiz(quiz_data, st.session_state)

# ═══════════════════════════════════════════════════════════════════
# FOOTER — ARIA landmark
# ═══════════════════════════════════════════════════════════════════
st.markdown("---")
st.markdown(
    """
    <footer role="contentinfo" style="text-align:center;padding:1rem 0;">
        <div style="color:#9CA3AF;font-size:0.85rem;">
            🎓 <strong>VisuLearn AI</strong> — Making education accessible for <em>everyone</em><br/>
            <span style="font-size:0.75rem;">
                Built with Streamlit · LangChain · Llama 3 · gTTS · Mermaid.js
            </span>
        </div>
    </footer>
    """,
    unsafe_allow_html=True,
)
