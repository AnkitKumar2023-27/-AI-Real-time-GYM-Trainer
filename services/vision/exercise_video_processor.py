import os
import time
import cv2
import av
import numpy as np
import mediapipe as mp
import threading
from streamlit_webrtc import VideoProcessorBase
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from detectors.squat import SquatDetector
from detectors.pushup import PushUpDetector
from detectors.biceps_curl import BicepsCurlDetector
from detectors.shoulder_press import ShoulderPressDetector
from detectors.lunges import LungesDetector
from detectors.jumping_jacks import JumpingJacksDetector
from detectors.lateral_raises import LateralRaisesDetector
from detectors.high_knees import HighKneesDetector
from services.config.workout_config import POSE_CONNECTIONS
from services.config.exercise_catalog import get_info

GREEN = (0, 255, 0)
BLUE_BGR = (255, 120, 0)


class VideoProcessorClass(VideoProcessorBase):
    def __init__(self):
        self._lock = threading.Lock()
        self._latest_metrics = None
        self._exercise_type = "Squats"

        model_path = os.path.join(os.getcwd(), "ml_models", "pose_landmarker_full.task")
        base_option = python.BaseOptions(model_asset_path=model_path)

        options = vision.PoseLandmarkerOptions(
            base_options=base_option,
            running_mode=vision.RunningMode.VIDEO,
            min_pose_detection_confidence=0.7,
            min_pose_presence_confidence=0.7,
            min_tracking_confidence=0.7,
            output_segmentation_masks=False
        )

        self._landmarker = vision.PoseLandmarker.create_from_options(options)

        self._detectors = {
            "Squats": SquatDetector(),
            "Push-ups": PushUpDetector(),
            "Biceps Curls (Dumbbell)": BicepsCurlDetector(),
            "Shoulder Press": ShoulderPressDetector(),
            "Lunges": LungesDetector(),
            "Jumping Jacks": JumpingJacksDetector(),
            "Lateral Raises": LateralRaisesDetector(),
            "High Knees": HighKneesDetector(),
        }

        self._last_ts_ms = 0

    # ---------------- thread-safe accessors ----------------
    def set_latest_metrics(self, metrics):
        with self._lock:
            self._latest_metrics = metrics.copy()

    def get_latest_metrics(self):
        with self._lock:
            return None if self._latest_metrics is None else self._latest_metrics.copy()

    def set_exercise(self, exercise_type):
        with self._lock:
            self._exercise_type = exercise_type

    def get_exercise(self):
        with self._lock:
            return self._exercise_type

    # ---------------- drawing ----------------
    def _draw_skeleton(self, img, landmarks):
        h, w = img.shape[:2]

        for start_idx, end_idx in POSE_CONNECTIONS:
            p1 = landmarks[start_idx]
            p2 = landmarks[end_idx]

            if p1.visibility > 0.7 and p2.visibility > 0.7:
                cv2.line(
                    img,
                    (int(p1.x * w), int(p1.y * h)),
                    (int(p2.x * w), int(p2.y * h)),
                    GREEN,
                    6,
                )

        for lm in landmarks:
            if lm.visibility > 0.7:
                cv2.circle(img, (int(lm.x * w), int(lm.y * h)), 7, BLUE_BGR, -1)

    def _draw_banner(self, img, text, y_from_bottom=20):
        """Text on a dark translucent strip so it stays readable on any background."""
        h, w = img.shape[:2]
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.9, 2)
        y = h - y_from_bottom
        overlay = img.copy()
        cv2.rectangle(overlay, (10, y - th - 12), (min(w - 10, 30 + tw), y + 10), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.55, img, 0.45, 0, img)
        cv2.putText(img, text, (20, y), cv2.FONT_HERSHEY_SIMPLEX, 0.9, GREEN, 2, cv2.LINE_AA)

    def _draw_no_pose_warnings(self, img):
        for i, text in enumerate(("NO POSE DETECTED", "PLEASE STEP INTO THE FRAME")):
            cv2.putText(img, text, (30, 50 + i * 50), cv2.FONT_HERSHEY_SIMPLEX,
                        1, GREEN, 2, cv2.LINE_AA)

    def _draw_overlays(self, img, metrics, ex_type):
        parts = []
        for label, key in get_info(ex_type).get("overlay", []):
            if key in metrics:
                parts.append(f"{label}: {metrics[key]}")
        if parts:
            self._draw_banner(img, " | ".join(parts))

    # ---------------- frame loop ----------------
    def _next_timestamp_ms(self):
        ts = int(time.monotonic() * 1000)
        if ts <= self._last_ts_ms:
            ts = self._last_ts_ms + 1
        self._last_ts_ms = ts
        return ts

    def recv(self, frame):
        image = np.ascontiguousarray(cv2.flip(frame.to_ndarray(format="bgr24"), 1), dtype=np.uint8)

        # image is BGR (OpenCV), MediaPipe wants RGB
        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=cv2.cvtColor(image, cv2.COLOR_BGR2RGB),
        )

        result = self._landmarker.detect_for_video(mp_image, self._next_timestamp_ms())

        if result.pose_landmarks:
            landmarks = result.pose_landmarks[0]
            self._draw_skeleton(image, landmarks)

            ex_type = self.get_exercise()
            detector = self._detectors.get(ex_type)

            if detector:
                metrics = detector.process(landmarks)
                metrics["pose_detected"] = True
                self._draw_overlays(image, metrics, ex_type)
                self.set_latest_metrics(metrics)
        else:
            self._draw_no_pose_warnings(image)

            with self._lock:
                if self._latest_metrics is not None:
                    self._latest_metrics["pose_detected"] = False
                else:
                    self._latest_metrics = {"pose_detected": False}

        return av.VideoFrame.from_ndarray(image, format="bgr24")