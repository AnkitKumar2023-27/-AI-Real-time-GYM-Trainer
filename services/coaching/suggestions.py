"""
Exercise suggestions spoken by the coach.

IMPORTANT: this does NOT call Groq / the TTS API directly. It sends a new
event ("exercise_suggestion") through your existing VoicePipeline, exactly
like "workout_started" or "set_completed" are sent. The pipeline's LLMCoach
should handle that event name (see the note at the bottom of this file).
If the pipeline returns nothing, a plain-text suggestion is shown instead,
so the feature never breaks.
"""
from datetime import date, timedelta

import streamlit as st

from services.config.exercise_catalog import get_exercise_options, get_info
from services.persistence.exercise_repository import get_users_exercises

# Rough "what pairs well after what" map, used only as a hint for the LLM.
COMPLEMENTS = {
    "Squats": ["Lunges", "High Knees"],
    "Lunges": ["Squats", "Jumping Jacks"],
    "Push-ups": ["Shoulder Press", "Lateral Raises"],
    "Shoulder Press": ["Lateral Raises", "Biceps Curls (Dumbbell)"],
    "Lateral Raises": ["Shoulder Press", "Push-ups"],
    "Biceps Curls (Dumbbell)": ["Shoulder Press", "Push-ups"],
    "Jumping Jacks": ["High Knees", "Squats"],
    "High Knees": ["Jumping Jacks", "Lunges"],
}


def _recent_summary(user_id, days=7):
    """{exercise: total_reps} for the last `days` days."""
    if not isinstance(user_id, int):
        return {}

    cutoff = date.today() - timedelta(days=days)
    totals = {}

    for row in get_users_exercises(user_id):
        try:
            day = date.fromisoformat(str(row["created_at"])[:10])
        except ValueError:
            continue
        if day >= cutoff:
            totals[row["exercise_name"]] = totals.get(row["exercise_name"], 0) + row["reps"]

    return totals


def pick_candidates(current_exercise, recent, limit=3):
    """Least-trained exercises first, complements of the current one preferred."""
    options = [e for e in get_exercise_options() if e != current_exercise]
    preferred = [e for e in COMPLEMENTS.get(current_exercise, []) if e in options]

    ranked = sorted(options, key=lambda e: (recent.get(e, 0), e not in preferred))
    ordered = preferred + [e for e in ranked if e not in preferred]
    ordered.sort(key=lambda e: recent.get(e, 0))  # stable: keeps preferred first on ties

    return ordered[:limit]


def request_suggestion(current_exercise, reason="manual"):
    """Ask the voice pipeline to speak a suggestion. Returns the suggestion text or None."""
    recent = _recent_summary(st.session_state.get("user_id", 0))
    candidates = pick_candidates(current_exercise, recent)

    if not candidates:
        return None

    metrics = {
        "reason": reason,
        "recent_reps_last_7_days": recent,
        "candidate_exercises": candidates,
        "available_exercises": get_exercise_options(),
        "instruction": (
            "Suggest ONE exercise from candidate_exercises to do next, in one or two "
            "short spoken sentences. Mention why (least trained recently or pairs well)."
        ),
    }

    pipeline = st.session_state.get("voice_pipeline")
    result = None

    if pipeline:
        try:
            result = pipeline.process_event(
                event="exercise_suggestion",
                exercise=current_exercise,
                metrics=metrics,
            )
        except Exception:
            result = None

    if result:
        st.session_state.audio_to_play, st.session_state.coach_feedback = result
        return st.session_state.coach_feedback

    # Fallback: text only, no audio
    top = candidates[0]
    info = get_info(top)
    text = f"Next up, try {top} {info['icon']} - it trains {info['muscles'].lower() or 'a different muscle group'}."
    st.session_state.coach_feedback = text
    st.session_state.audio_to_play = None
    return text


# NOTE for services/coaching/llm.py:
# add a branch for event == "exercise_suggestion" that builds a prompt from
# metrics["candidate_exercises"], metrics["recent_reps_last_7_days"] and
# metrics["instruction"], and returns the short sentence. Send me llm.py and
# voice_pipeline.py and I will wire that part exactly.
