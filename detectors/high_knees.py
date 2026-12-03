import math
from core.base_exercise import BaseExercise


class HighKneesDetector(BaseExercise):
    """Each knee lifted to about hip height counts as one rep."""

    LIFT_MARGIN = 0.04     # knee may be this far below the hip line and still count
    RESET_MARGIN = 0.12    # knee must drop this far below the hip before it can count again
    LEAN_THRESHOLD = 20
    MIN_VISIBILITY = 0.5

    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12
    LEFT_HIP = 23
    RIGHT_HIP = 24
    LEFT_KNEE = 25
    RIGHT_KNEE = 26

    def __init__(self):
        super().__init__()
        self._left_up = False
        self._right_up = False
        self.last_leg = "-"

    def reset(self) -> None:
        self.reps = 0
        self.stage = None
        self._left_up = False
        self._right_up = False
        self.last_leg = "-"

    def process(self, landmarks) -> dict:
        lm = landmarks

        left_rise = lm[self.LEFT_HIP].y - lm[self.LEFT_KNEE].y     # > 0 means knee above hip
        right_rise = lm[self.RIGHT_HIP].y - lm[self.RIGHT_KNEE].y

        if lm[self.LEFT_KNEE].visibility > self.MIN_VISIBILITY:
            if left_rise >= -self.LIFT_MARGIN and not self._left_up:
                self._left_up = True
                self.reps += 1
                self.last_leg = "LEFT"
                self.stage = "left"
            elif left_rise < -self.RESET_MARGIN:
                self._left_up = False

        if lm[self.RIGHT_KNEE].visibility > self.MIN_VISIBILITY:
            if right_rise >= -self.LIFT_MARGIN and not self._right_up:
                self._right_up = True
                self.reps += 1
                self.last_leg = "RIGHT"
                self.stage = "right"
            elif right_rise < -self.RESET_MARGIN:
                self._right_up = False

        best_rise = max(left_rise, right_rise)
        if best_rise >= -self.LIFT_MARGIN:
            knee_status = "HIGH"
        elif best_rise >= -self.RESET_MARGIN:
            knee_status = "LIFT HIGHER"
        else:
            knee_status = "DOWN"

        sh_x = (lm[self.LEFT_SHOULDER].x + lm[self.RIGHT_SHOULDER].x) / 2
        sh_y = (lm[self.LEFT_SHOULDER].y + lm[self.RIGHT_SHOULDER].y) / 2
        hip_x = (lm[self.LEFT_HIP].x + lm[self.RIGHT_HIP].x) / 2
        hip_y = (lm[self.LEFT_HIP].y + lm[self.RIGHT_HIP].y) / 2
        dy = abs(sh_y - hip_y)
        lean = math.degrees(math.atan2(abs(sh_x - hip_x), dy)) if dy else 0.0
        torso_status = "UPRIGHT" if lean <= self.LEAN_THRESHOLD else "LEANING"

        return {
            "reps": self.reps,
            "knee_status": knee_status,
            "last_leg": self.last_leg,
            "torso_status": torso_status,
        }
