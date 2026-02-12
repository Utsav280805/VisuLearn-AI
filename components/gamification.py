"""
VisuLearn AI - Gamification UI Components
Renders progress bars, achievement badges, quiz cards, and celebratory feedback.
"""

import streamlit as st


# ═══════════════════════════════════════════════════════════════════
# PROGRESS BAR
# ═══════════════════════════════════════════════════════════════════

def render_progress_bar(percentage: int, label: str = ""):
    """Render a glowing progress bar."""
    st.markdown(
        f"""
        <div style="margin:0.75rem 0;">
            {f'<div style="color:#9CA3AF;font-size:0.85rem;margin-bottom:4px;">{label}</div>' if label else ''}
            <div class="vl-progress">
                <div class="vl-progress-fill" style="width:{min(percentage, 100)}%;"></div>
            </div>
            <div style="text-align:right;color:#81C784;font-weight:700;font-size:0.9rem;">
                {percentage}%
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ═══════════════════════════════════════════════════════════════════
# STAT BADGES
# ═══════════════════════════════════════════════════════════════════

def render_stat_badges(stats: dict):
    """Display a row of stat badges."""
    badges_html = '<div style="display:flex;flex-wrap:wrap;gap:0.5rem;margin:1rem 0;">'
    for icon, value in stats.items():
        badges_html += f'<span class="stat-badge">{icon} {value}</span>'
    badges_html += "</div>"
    st.markdown(badges_html, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════
# ACHIEVEMENT BANNER
# ═══════════════════════════════════════════════════════════════════

BADGE_TIERS = [
    {"icon": "🌱", "title": "First Steps", "requirement": 1, "desc": "Completed first chapter"},
    {"icon": "📚", "title": "Curious Learner", "requirement": 3, "desc": "Completed 3 chapters"},
    {"icon": "🎓", "title": "Rising Scholar", "requirement": 5, "desc": "Completed 5 chapters"},
    {"icon": "👑", "title": "Knowledge Champion", "requirement": 10, "desc": "Completed 10 chapters"},
]


def render_achievement(badge_icon: str, title: str, desc: str):
    """Show an animated achievement banner."""
    st.markdown(
        f"""
        <div class="achievement-banner">
            <span class="badge-icon">{badge_icon}</span>
            <div>
                <div class="badge-text">🎉 {title}</div>
                <div class="badge-desc">{desc}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def check_and_show_achievements(session_state):
    """Check if the user earned a new badge and display it."""
    chapters = session_state.get("chapters_completed", 0)
    shown = session_state.get("shown_badges", set())

    for badge in BADGE_TIERS:
        if chapters >= badge["requirement"] and badge["title"] not in shown:
            render_achievement(badge["icon"], badge["title"], badge["desc"])
            shown.add(badge["title"])
            st.balloons()

    session_state["shown_badges"] = shown


# ═══════════════════════════════════════════════════════════════════
# FEATURE CARDS (Home Page)
# ═══════════════════════════════════════════════════════════════════

def render_feature_card(icon: str, title: str, desc: str):
    """Render a single feature card."""
    st.markdown(
        f"""
        <div class="feature-card">
            <span class="icon">{icon}</span>
            <div class="title">{title}</div>
            <div class="desc">{desc}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ═══════════════════════════════════════════════════════════════════
# QUIZ DISPLAY
# ═══════════════════════════════════════════════════════════════════

def render_quiz(quiz_data: dict, session_state: dict):
    """
    Render an interactive, gamified quiz interface.
    Uses Streamlit radio buttons styled with emojis.
    """
    questions = quiz_data.get("questions", [])
    total = len(questions)

    if total == 0:
        st.info("📝 No quiz questions available for this content.")
        return

    # Initialize quiz state
    if "quiz_score" not in session_state:
        session_state["quiz_score"] = 0
    if "quiz_answers" not in session_state:
        session_state["quiz_answers"] = {}
    if "quiz_submitted" not in session_state:
        session_state["quiz_submitted"] = False

    st.markdown(f"### 🎯 Knowledge Check  ·  {total} Questions")
    render_progress_bar(
        int(len(session_state.get("quiz_answers", {})) / max(total, 1) * 100),
        "Quiz Progress"
    )

    for i, q in enumerate(questions):
        st.markdown(f"---")
        st.markdown(f"**Question {i + 1}:** {q.get('question', '')}")

        options = q.get("options", [])
        option_labels = [
            f"{opt.get('emoji', '🔹')}  {opt.get('text', '')}"
            for opt in options
        ]

        answer = st.radio(
            "Choose your answer:",
            options=option_labels,
            key=f"quiz_q_{i}",
            label_visibility="collapsed",
        )

        if st.button(f"✅ Submit Answer", key=f"quiz_submit_{i}"):
            selected_idx = option_labels.index(answer)
            is_correct = options[selected_idx].get("correct", False)
            session_state["quiz_answers"][i] = is_correct

            if is_correct:
                st.success("🎉 Correct! Great job!")
                session_state["quiz_score"] = session_state.get("quiz_score", 0) + 1
            else:
                correct_opt = next((o for o in options if o.get("correct")), None)
                st.warning(
                    f"💪 Good try! The correct answer is: "
                    f"{correct_opt.get('emoji', '')} {correct_opt.get('text', '')}"
                )

            explanation = q.get("explanation", "")
            if explanation:
                st.info(f"💡 **Explanation:** {explanation}")

    # Summary
    answered = len(session_state.get("quiz_answers", {}))
    if answered == total and total > 0:
        score_pct = int(session_state.get("quiz_score", 0) / total * 100)
        st.markdown("---")
        st.markdown(f"### 🏆 Quiz Complete!  Score: **{score_pct}%**")
        render_progress_bar(score_pct, "Final Score")

        if score_pct == 100:
            render_achievement("🏆", "Perfect Score!", "You got every question right!")
        elif score_pct >= 60:
            render_achievement("⭐", "Well Done!", "You passed the quiz. Keep learning!")
