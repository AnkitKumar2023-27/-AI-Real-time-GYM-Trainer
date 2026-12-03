import streamlit as st
import os
import time
import pandas as pd
from services.auth.login_wall import render_login_wall
from services.state.session_defaults import initial_session_defaults
from services.config.exercise_catalog import get_exercise_options, get_info, find_demo
from services.ui.style_loader import load_css, inject_local_font, inject_webrtc_styles
from services.ui.theme import (inject_main_styles, inject_login_styles, login_features,
                               history_cards_html, card, demo_placeholder)
from services.persistence.exercise_repository import init_db
from streamlit_webrtc import webrtc_streamer, WebRtcMode
from services.vision.exercise_video_processor import VideoProcessorClass
from services.tracking.metrics import sync_metrics_update
from services.persistence.exercise_repository import get_users_exercises
from groq import Groq
from services.coaching.llm import LLMCoach
from services.coaching.tts import TextToSpeech
from services.coaching.voice_pipeline import VoicePipeline, autoplay_audio
from services.coaching.suggestions import request_suggestion


def render_demo(exercise):
    """Show the demo (gif / video / image) of an exercise, for any user."""
    path, kind = find_demo(exercise)

    if not path:
        demo_placeholder(get_info(exercise)["slug"])
        return

    if kind in ("gif", "png", "jpg"):
        st.image(path, width="stretch")
    else:
        try:
            st.video(path, loop=True, autoplay=True, muted=True)
        except TypeError:  # older Streamlit without these options
            st.video(path)


def render_live_metrics(exercise):
    """Progress + exercise metrics from the catalog (works for every exercise)."""
    total_reps = st.session_state.get("reps", 0)
    current_set_reps = st.session_state.get("current_set_reps", 0)
    reps_per_set = st.session_state.get("reps_per_set", 0)
    sets_completed = st.session_state.get("sets_completed", 0)
    target_sets = st.session_state.get("target_sets", 0)

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Reps", f"{total_reps}")
    c2.metric("Current Set", f"{current_set_reps} / {reps_per_set}")
    c3.metric("Sets Done", f"{sets_completed} / {target_sets}")

    metrics = get_info(exercise).get("metrics", [])

    if metrics:
        cols = st.columns(len(metrics))
        for col, (label, key, suffix) in zip(cols, metrics):
            value = st.session_state.get(key, "-")
            col.metric(label, f"{value}{suffix}" if suffix and value != "-" else f"{value}")


def render_history():
    """Compact, scrollable workout history for the side panel."""
    st.markdown("#### 📊 Workout History")

    user_id = st.session_state.get("user_id", 0)

    if not isinstance(user_id, int):
        st.info("No workout history found.")
        return

    rows = get_users_exercises(user_id)

    df = pd.DataFrame([
        {
            "Exercise": r["exercise_name"],
            "Reps": r["reps"],
            "Sets": r["sets"],
            "Time (sec)": r["time"],
            "Date": r["created_at"],
        }
        for r in rows
    ])

    if df.empty:
        st.info("No workout history found.")
        return

    df["Date"] = pd.to_datetime(df["Date"]).dt.date
    agg = (
        df.groupby(["Exercise", "Date"])
        .agg({"Reps": "sum", "Sets": "sum", "Time (sec)": "sum"})
        .reset_index()
        .sort_values("Date", ascending=False)
    )

    c1, c2 = st.columns(2)
    c1.metric("Total Reps", int(agg["Reps"].sum()))
    c2.metric("Sessions", len(agg))

    with st.container(height=460, border=False):
        st.markdown(history_cards_html(agg.to_dict("records")), unsafe_allow_html=True)


def main():
    st.set_page_config(
        page_icon="🏋️‍♀️",
        page_title="AI Real-time GYM Coach",
        initial_sidebar_state="expanded",
        layout="wide"
    )

    load_css(os.path.join(os.getcwd(), "static", "style.css"))
    inject_local_font(os.path.join(os.getcwd(), "static", "AdobeClean.otf"), "AdobeClean")

    init_db()

    inject_main_styles()

    if not st.session_state.get("username"):
        inject_login_styles()

    if not render_login_wall():
        login_features()
        return

    initial_session_defaults()

    if "voice_pipeline" not in st.session_state:
        try:
            api_key = os.environ.get("GROQ_API_KEY", "")

            if not api_key and hasattr(st, "secrets") and "GROQ_API_KEY" in st.secrets:
                api_key = st.secrets["GROQ_API_KEY"]

            groq_client = Groq(api_key=api_key)
            llm_coach = LLMCoach(groq_client)
            tts = TextToSpeech()
            st.session_state.voice_pipeline = VoicePipeline(llm_coach, tts)
        except Exception:
            st.session_state.voice_pipeline = None

    workout_started = st.session_state.get("workout_started", False)
    options = get_exercise_options()

    # ------------------------------ SIDEBAR ------------------------------
    with st.sidebar:
        st.title("🏋️‍♂️ Apna AI Coach")

        if st.session_state.get("username"):
            st.caption(f"👤 Login as {st.session_state.username}")

        st.divider()
        st.subheader("Workout Plan")

        if not workout_started:
            plan_exercise = st.selectbox("Exercise", options=options, key="plan_exercise")

            info = get_info(plan_exercise)
            st.caption(f"{info['icon']} {info['muscles']}")

            plan_sets = st.number_input("Sets", min_value=0, max_value=50, key="plan_sets", step=1)
            plan_reps = st.number_input("Reps per Set", min_value=0, max_value=50, key="plan_reps", step=1)

            st.markdown("")

            start_session_button = st.button("Start Workout", width="stretch", key="start_session_button")

            if start_session_button:
                st.session_state.exercise_type = plan_exercise
                st.session_state.target_sets = int(plan_sets)
                st.session_state.reps_per_set = int(plan_reps)
                st.session_state.reps = 0
                st.session_state.workout_started = True
                st.session_state.set_cycle_started_at = time.time()
                st.session_state.last_saved_sets_completed = 0

                if st.session_state.voice_pipeline:
                    result = st.session_state.voice_pipeline.process_event(
                        event="workout_started",
                        exercise=plan_exercise,
                        metrics={}
                    )

                    if result:
                        st.session_state.audio_to_play, st.session_state.coach_feedback = result

                st.session_state.last_notified_sets_completed = 0
                st.session_state.last_notified_workout_complete = False
                st.rerun()
        else:
            exercise = st.session_state.get("exercise_type")
            sets = st.session_state.get("target_sets")
            reps = st.session_state.get("reps_per_set")

            st.info(f"**{exercise}** -- {sets} Sets / {reps} Reps")

            end_session_button = st.button("End Workout", key="end_session_button", width="stretch")

            if end_session_button:
                st.session_state.workout_started = False

                if st.session_state.voice_pipeline:
                    result = st.session_state.voice_pipeline.process_event(
                        event="workout_completed",
                        exercise=exercise,
                        metrics={}
                    )
                    if result:
                        st.session_state.audio_to_play, st.session_state.coach_feedback = result

                st.rerun()

    # ------------------------------ MAIN ------------------------------
    st.title("AI Real-time GYM Coach")
    st.markdown("#### Real-time pose detection with proactive AI voice coaching")

    if st.session_state.get("audio_to_play"):
        autoplay_audio(st.session_state.audio_to_play)

    if st.session_state.get("coach_feedback"):
        st.success(f"🤖 **Coach:** {st.session_state.coach_feedback}")

    main_col, hist_col = st.columns([3, 1], gap="large")
    context = None

    with main_col:
        if not workout_started:
            st.markdown(
                """
                <div class="hero">
                    <h2>👈 Set your workout plan</h2>
                    <p>
                        Choose your exercise, sets and reps in the sidebar,<br>
                        then click <strong>Start Workout</strong> to activate the camera and AI coach.
                    </p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            # Only the exercise currently selected in the sidebar is shown here
            selected = st.session_state.get("plan_exercise") or options[0]
            sel_info = get_info(selected)

            st.markdown(f"### {sel_info['icon']} {selected}")

            demo_col, tips_col = st.columns([1, 1.4], gap="large")

            with demo_col:
                render_demo(selected)

            with tips_col:
                card("How to do it", sel_info["tips"], chip=sel_info["muscles"] or None)
        else:
            exercise = st.session_state.get("exercise_type")
            info = get_info(exercise)

            cam_col, side_col = st.columns([2, 1], gap="medium")

            with cam_col:
                context = webrtc_streamer(
                    key="exercise-analysis",
                    mode=WebRtcMode.SENDRECV,
                    video_processor_factory=VideoProcessorClass,
                    rtc_configuration={"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]},
                    media_stream_constraints={
                        "video": True,
                        "audio": False
                    },
                    async_processing=True
                )

                sync_metrics_update(context)

                render_live_metrics(exercise)

            with side_col:
                st.markdown("##### 🎬 How it's done")
                render_demo(exercise)
                card(f"{info['icon']} {exercise}", info["tips"], chip=info["muscles"] or None)
                st.markdown("")

                if st.button("🎙️ Suggest my next exercise", key="suggest_button", width="stretch"):
                    request_suggestion(exercise, reason="manual")
                    st.rerun()

    with hist_col:
        render_history()

    if context is not None and context.state.playing:
        time.sleep(0.25)
        st.rerun()

    if workout_started:
        inject_webrtc_styles()


if __name__ == "__main__":
    main()
