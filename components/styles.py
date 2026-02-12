"""
VisuLearn AI - Custom Styles
Injects accessibility-first CSS into the Streamlit app.
"""

import streamlit as st


def inject_custom_css():
    """Inject the VisuLearn AI design system CSS."""
    st.markdown(_GLOBAL_CSS, unsafe_allow_html=True)


def inject_accessibility_css(font_size: str = "Medium", high_contrast: bool = False, dyslexia_font: bool = False):
    """Inject user-preference-based accessibility overrides."""
    size_map = {"Small": "14px", "Medium": "17px", "Large": "20px", "XL": "24px"}
    fs = size_map.get(font_size, "17px")

    css = f"""
    <style>
        /* ── Dynamic Font Size ──────────────────────────────── */
        .main .block-container p,
        .main .block-container li,
        .main .block-container span {{
            font-size: {fs} !important;
            line-height: 1.7 !important;
        }}
    """

    if high_contrast:
        css += """
        /* ── High Contrast Override ─────────────────────────── */
        .main .block-container {
            background-color: #000000 !important;
            color: #FFFFFF !important;
        }
        .stMarkdown, .stMarkdown p, .stMarkdown li {
            color: #FFFFFF !important;
        }
        """

    if dyslexia_font:
        css += """
        /* ── Dyslexia-Friendly Font ─────────────────────────── */
        @import url('https://fonts.cdnfonts.com/css/opendyslexic');
        * {
            font-family: 'OpenDyslexic', sans-serif !important;
            letter-spacing: 0.05em !important;
            word-spacing: 0.15em !important;
        }
        """

    css += "</style>"
    st.markdown(css, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# GLOBAL CSS
# ═══════════════════════════════════════════════════════════════════

_GLOBAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ── Root Variables ──────────────────────────────────────────── */
:root {
    --vl-primary: #4CAF50;
    --vl-primary-dark: #388E3C;
    --vl-primary-light: #81C784;
    --vl-accent: #FF9800;
    --vl-accent-dark: #F57C00;
    --vl-bg-dark: #0E1117;
    --vl-bg-card: #1A1F2E;
    --vl-bg-card-hover: #222840;
    --vl-text: #FAFAFA;
    --vl-text-muted: #9CA3AF;
    --vl-success: #4CAF50;
    --vl-warning: #FF9800;
    --vl-error: #F44336;
    --vl-purple: #7C4DFF;
    --vl-blue: #42A5F5;
    --vl-radius: 16px;
    --vl-radius-sm: 10px;
    --vl-shadow: 0 8px 32px rgba(0,0,0,0.3);
    --vl-transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

/* ── Global Typography ──────────────────────────────────────── */
html, body, [class*="st-"] {
    font-family: 'Inter', -apple-system, sans-serif !important;
}

/* ── Animated Header ────────────────────────────────────────── */
.visulearn-header {
    text-align: center;
    padding: 2rem 1rem 1rem;
    background: linear-gradient(135deg, #1a1f2e 0%, #0e1117 100%);
    border-radius: var(--vl-radius);
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
}
.visulearn-header::before {
    content: "";
    position: absolute;
    top: -50%;
    left: -50%;
    width: 200%;
    height: 200%;
    background: conic-gradient(from 0deg, transparent, rgba(76,175,80,0.08), transparent, rgba(255,152,0,0.06), transparent);
    animation: headerGlow 8s linear infinite;
}
@keyframes headerGlow {
    100% { transform: rotate(360deg); }
}
.visulearn-header h1 {
    font-size: 2.4rem;
    font-weight: 800;
    background: linear-gradient(135deg, var(--vl-primary-light), var(--vl-accent));
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.25rem;
    position: relative;
}
.visulearn-header p {
    color: var(--vl-text-muted);
    font-size: 1.05rem;
    position: relative;
}

/* ── Feature Cards ──────────────────────────────────────────── */
.feature-card {
    background: var(--vl-bg-card);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: var(--vl-radius);
    padding: 1.75rem;
    text-align: center;
    transition: var(--vl-transition);
    cursor: pointer;
    position: relative;
    overflow: hidden;
}
.feature-card:hover {
    background: var(--vl-bg-card-hover);
    transform: translateY(-4px);
    box-shadow: var(--vl-shadow);
    border-color: var(--vl-primary);
}
.feature-card .icon {
    font-size: 2.8rem;
    margin-bottom: 0.75rem;
    display: block;
}
.feature-card .title {
    font-weight: 700;
    font-size: 1.1rem;
    color: var(--vl-text);
    margin-bottom: 0.3rem;
}
.feature-card .desc {
    color: var(--vl-text-muted);
    font-size: 0.85rem;
}

/* ── Stat Badge ─────────────────────────────────────────────── */
.stat-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    background: rgba(76,175,80,0.12);
    border: 1px solid rgba(76,175,80,0.25);
    border-radius: 999px;
    padding: 0.4rem 1rem;
    font-size: 0.85rem;
    color: var(--vl-primary-light);
    font-weight: 600;
}

/* ── Progress Bar with Glow ─────────────────────────────────── */
.vl-progress {
    width: 100%;
    height: 12px;
    background: rgba(255,255,255,0.08);
    border-radius: 999px;
    overflow: hidden;
    margin: 0.5rem 0;
}
.vl-progress-fill {
    height: 100%;
    border-radius: 999px;
    background: linear-gradient(90deg, var(--vl-primary), var(--vl-primary-light));
    transition: width 0.8s ease;
    box-shadow: 0 0 12px rgba(76,175,80,0.5);
}

/* ── Quiz Option Cards ──────────────────────────────────────── */
.quiz-option {
    background: var(--vl-bg-card);
    border: 2px solid rgba(255,255,255,0.08);
    border-radius: var(--vl-radius-sm);
    padding: 1rem 1.25rem;
    margin: 0.5rem 0;
    cursor: pointer;
    transition: var(--vl-transition);
    display: flex;
    align-items: center;
    gap: 0.75rem;
    font-size: 1rem;
    min-height: 52px;
}
.quiz-option:hover {
    border-color: var(--vl-primary);
    background: var(--vl-bg-card-hover);
    transform: scale(1.02);
}
.quiz-option.correct {
    border-color: var(--vl-success) !important;
    background: rgba(76,175,80,0.15) !important;
}
.quiz-option.wrong {
    border-color: var(--vl-error) !important;
    background: rgba(244,67,54,0.1) !important;
}
.quiz-option .emoji {
    font-size: 1.6rem;
}

/* ── Buttons ────────────────────────────────────────────────── */
.stButton > button {
    min-height: 48px !important;
    min-width: 48px !important;
    border-radius: var(--vl-radius-sm) !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    transition: var(--vl-transition) !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 4px 20px rgba(76,175,80,0.3) !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--vl-primary), var(--vl-primary-dark)) !important;
}

/* ── Tab Styling ────────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem;
}
.stTabs [data-baseweb="tab"] {
    border-radius: var(--vl-radius-sm) !important;
    padding: 0.6rem 1.5rem !important;
    font-weight: 600 !important;
}

/* ── Mermaid Container ──────────────────────────────────────── */
.mermaid-container {
    background: var(--vl-bg-card);
    border-radius: var(--vl-radius);
    padding: 2rem;
    border: 1px solid rgba(255,255,255,0.06);
    text-align: center;
    margin: 1rem 0;
}

/* ── Achievement Banner ─────────────────────────────────────── */
.achievement-banner {
    background: linear-gradient(135deg, rgba(255,152,0,0.15), rgba(124,77,255,0.15));
    border: 1px solid rgba(255,152,0,0.25);
    border-radius: var(--vl-radius);
    padding: 1.25rem 1.5rem;
    display: flex;
    align-items: center;
    gap: 1rem;
    margin: 1rem 0;
    animation: achievePulse 2s ease-in-out;
}
@keyframes achievePulse {
    0% { transform: scale(0.95); opacity: 0; }
    50% { transform: scale(1.02); }
    100% { transform: scale(1); opacity: 1; }
}
.achievement-banner .badge-icon {
    font-size: 2.5rem;
}
.achievement-banner .badge-text {
    font-weight: 700;
    font-size: 1.05rem;
    color: var(--vl-accent);
}
.achievement-banner .badge-desc {
    color: var(--vl-text-muted);
    font-size: 0.85rem;
    margin-top: 0.2rem;
}

/* ── Focus Accessibility ────────────────────────────────────── */
*:focus-visible {
    outline: 3px solid var(--vl-primary) !important;
    outline-offset: 2px !important;
}

/* ── Sidebar Refinements ────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #141824, #0e1117) !important;
}
section[data-testid="stSidebar"] .stMarkdown h2 {
    color: var(--vl-primary-light) !important;
    font-size: 1.1rem !important;
}

/* ── Pulsing Upload Area ────────────────────────────────────── */
.upload-area {
    border: 3px dashed rgba(76,175,80,0.35);
    border-radius: var(--vl-radius);
    padding: 3rem 2rem;
    text-align: center;
    transition: var(--vl-transition);
    background: rgba(76,175,80,0.04);
    animation: uploadPulse 3s ease-in-out infinite;
}
.upload-area:hover {
    border-color: var(--vl-primary);
    background: rgba(76,175,80,0.08);
}
@keyframes uploadPulse {
    0%, 100% { border-color: rgba(76,175,80,0.25); }
    50% { border-color: rgba(76,175,80,0.55); }
}
.upload-icon {
    font-size: 4rem;
    display: block;
    margin-bottom: 0.75rem;
    animation: gentleBounce 2.5s ease-in-out infinite;
}
@keyframes gentleBounce {
    0%, 100% { transform: translateY(0); }
    50% { transform: translateY(-8px); }
}

/* ── Hide Streamlit Branding ────────────────────────────────── */
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }
header { visibility: hidden; }
</style>
"""
