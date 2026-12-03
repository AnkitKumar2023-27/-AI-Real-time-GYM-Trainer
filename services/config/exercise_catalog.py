"""
Single place that describes every exercise: slug (for demo files), tips,
sidebar/live metrics, and the text drawn on the camera overlay.

Importing this module also registers the NEW exercises into the existing
EXERCISE_OPTIONS and METRICS_FIELDS from workout_config, so you do not have
to edit workout_config.py.

DEMO FILES: drop a file named <slug>.gif (or .mp4 / .webm / .png) into
static/demos/ and it shows up beside the exercise automatically.
"""
import os

from services.config import workout_config

DEMO_DIR = os.path.join(os.getcwd(), "static", "demos")
DEMO_EXTENSIONS = ("mp4", "webm", "gif", "png", "jpg")

# label, session_state key, suffix
EXERCISE_INFO = {
    "Squats": {
        "slug": "squats",
        "icon": "🦵",
        "muscles": "Quads, glutes, hamstrings",
        "tips": [
            "Stand side-on or at 45° to the camera",
            "Keep your chest up and back straight",
            "Go down until thighs are parallel to the floor",
        ],
        "metrics": [("Knee Angle", "knee_angle", "°"), ("Back Angle", "back_angle", "°"),
                    ("Depth", "depth_status", "")],
        "overlay": [("DEPTH", "depth_status")],
    },
    "Push-ups": {
        "slug": "pushups",
        "icon": "💪",
        "muscles": "Chest, triceps, shoulders, core",
        "tips": [
            "Camera on your side so the full body is visible",
            "Keep body in a straight line, hips not sagging",
            "Lower until elbows reach about 90°",
        ],
        "metrics": [("Elbow Angle", "elbow_angle", "°"), ("Body Alignment", "body_alignment", ""),
                    ("Hip Position", "hip_status", "")],
        "overlay": [("BODY", "body_alignment"), ("HIP", "hip_status")],
    },
    "Biceps Curls (Dumbbell)": {
        "slug": "biceps_curls",
        "icon": "🏋️",
        "muscles": "Biceps, forearms",
        "tips": [
            "Keep elbows pinned to your sides",
            "Do not swing your torso",
            "Fully extend the arm at the bottom",
        ],
        "metrics": [("Elbow Angle", "elbow_angle", "°"), ("Shoulder", "shoulder_status", ""),
                    ("Swing", "swing_status", "")],
        "overlay": [("SWING", "swing_status")],
    },
    "Shoulder Press": {
        "slug": "shoulder_press",
        "icon": "🙌",
        "muscles": "Shoulders, triceps, upper chest",
        "tips": [
            "Face the camera with both arms visible",
            "Press straight up until arms are fully extended",
            "Do not arch your lower back",
        ],
        "metrics": [("Elbow Angle", "elbow_angle", "°"), ("Arm Extension", "extension_status", ""),
                    ("Back Arch", "back_arch_status", "")],
        "overlay": [("EXT", "extension_status"), ("BACK", "back_arch_status")],
    },
    "Lunges": {
        "slug": "lunges",
        "icon": "🚶",
        "muscles": "Quads, glutes, hamstrings, balance",
        "tips": [
            "Stand side-on so both legs are visible",
            "Keep your torso upright",
            "Front knee stays above the ankle",
        ],
        "metrics": [("Front Knee", "front_knee_angle", "°"), ("Torso Angle", "torso_angle", "°"),
                    ("Balance", "balance_status", "")],
        "overlay": [("BALANCE", "balance_status")],
    },
    # ------------------------- NEW EXERCISES -------------------------
    "Jumping Jacks": {
        "slug": "jumping_jacks",
        "icon": "🤸",
        "muscles": "Full body, cardio",
        "tips": [
            "Face the camera, step back so your full body fits",
            "Arms go fully overhead as legs spread wide",
            "Land softly and return to a closed stance",
        ],
        "metrics": [("Arms", "arm_status", ""), ("Legs", "leg_status", ""),
                    ("Form", "form_status", "")],
        "overlay": [("ARMS", "arm_status"), ("LEGS", "leg_status"), ("FORM", "form_status")],
        "fields": {"arm_status": "-", "leg_status": "-", "form_status": "-"},
    },
    "Lateral Raises": {
        "slug": "lateral_raises",
        "icon": "🕊️",
        "muscles": "Side delts, upper traps",
        "tips": [
            "Face the camera with both arms visible",
            "Raise arms out to the side up to shoulder height",
            "Slight elbow bend, no swinging your body",
        ],
        "metrics": [("Arm Angle", "arm_angle", "°"), ("Height", "raise_status", ""),
                    ("Elbows", "elbow_status", ""), ("Swing", "swing_status", "")],
        "overlay": [("HEIGHT", "raise_status"), ("SWING", "swing_status")],
        "fields": {"arm_angle": 0, "raise_status": "-", "elbow_status": "-", "swing_status": "-"},
    },
    "High Knees": {
        "slug": "high_knees",
        "icon": "🏃",
        "muscles": "Hip flexors, core, cardio",
        "tips": [
            "Face the camera, full body in frame",
            "Drive each knee up to about hip height",
            "Stay tall, do not lean back",
        ],
        "metrics": [("Knee", "knee_status", ""), ("Last Leg", "last_leg", ""),
                    ("Torso", "torso_status", "")],
        "overlay": [("KNEE", "knee_status"), ("TORSO", "torso_status")],
        "fields": {"knee_status": "-", "last_leg": "-", "torso_status": "-"},
    },
}

NEW_EXERCISES = ["Jumping Jacks", "Lateral Raises", "High Knees"]


def register_new_exercises():
    """Mutate workout_config in place so the rest of the app sees the new exercises."""
    options = workout_config.EXERCISE_OPTIONS
    for name in NEW_EXERCISES:
        if name not in options:
            try:
                options.append(name)
            except AttributeError:  # tuple
                workout_config.EXERCISE_OPTIONS = list(options) + [name]
                options = workout_config.EXERCISE_OPTIONS

    fields = workout_config.METRICS_FIELDS
    for name in NEW_EXERCISES:
        fields.setdefault(name, dict(EXERCISE_INFO[name]["fields"]))


register_new_exercises()


def get_exercise_options():
    return list(workout_config.EXERCISE_OPTIONS)


def get_info(exercise):
    return EXERCISE_INFO.get(exercise, {
        "slug": (exercise or "").lower().replace(" ", "_"),
        "icon": "🏋️", "muscles": "", "tips": [], "metrics": [], "overlay": [],
    })


def find_demo(exercise):
    """Return (path, kind) for the demo file of an exercise, or (None, None)."""
    slug = get_info(exercise)["slug"]
    for ext in DEMO_EXTENSIONS:
        path = os.path.join(DEMO_DIR, f"{slug}.{ext}")
        if os.path.exists(path):
            return path, ext
    return None, None
