import math
from core.base_exercise import BaseExercise


class LateralRaisesDetector(BaseExercise):
    """Rep = arms raised to ~shoulder height and lowered again."""

    UP_ANGLE = 80          # arm-to-torso angle counted as "raised"
    DOWN_ANGLE = 30        # arm-to-torso angle counted as "lowered"
    TOO_HIGH_ANGLE = 110
    ELBOW_BEND_LIMIT = 140
    SWING_THRESHOLD = 12
    MIN_VISIBILITY = 0.5

    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12
    LEFT_ELBOW = 13
    RIGHT_ELBOW = 14
    LEFT_WRIST = 15
    RIGHT_WRIST = 16
    LEFT_HIP = 23
    RIGHT_HIP = 24

    def reset(self) -> None:
        self.reps = 0
        self.stage = None

    def process(self, landmarks) -> dict:
        lm = landmarks

        left_angle = self.calculate_angle(
            self.get_point(lm, self.LEFT_HIP),
            self.get_point(lm, self.LEFT_SHOULDER),
            self.get_point(lm, self.LEFT_WRIST),
        )
        right_angle = self.calculate_angle(
            self.get_point(lm, self.RIGHT_HIP),
            self.get_point(lm, self.RIGHT_SHOULDER),
            self.get_point(lm, self.RIGHT_WRIST),
        )
        arm_angle = (left_angle + right_angle) / 2

        left_elbow = self.calculate_angle(
            self.get_point(lm, self.LEFT_SHOULDER),
            self.get_point(lm, self.LEFT_ELBOW),
            self.get_point(lm, self.LEFT_WRIST),
        )
        right_elbow = self.calculate_angle(
            self.get_point(lm, self.RIGHT_SHOULDER),
            self.get_point(lm, self.RIGHT_ELBOW),
            self.get_point(lm, self.RIGHT_WRIST),
        )
        elbow_angle = min(left_elbow, right_elbow)

        visible = all(
            lm[i].visibility > self.MIN_VISIBILITY
            for i in (self.LEFT_SHOULDER, self.RIGHT_SHOULDER, self.LEFT_WRIST,
                      self.RIGHT_WRIST, self.LEFT_HIP, self.RIGHT_HIP)
        )

        if visible:
            if arm_angle >= self.UP_ANGLE:
                self.stage = "up"
            elif arm_angle <= self.DOWN_ANGLE and self.stage == "up":
                self.stage = "down"
                self.reps += 1

        if arm_angle > self.TOO_HIGH_ANGLE:
            raise_status = "TOO HIGH"
        elif arm_angle >= self.UP_ANGLE:
            raise_status = "GOOD HEIGHT"
        elif arm_angle <= self.DOWN_ANGLE:
            raise_status = "LOWERED"
        else:
            raise_status = "RAISE HIGHER" if self.stage != "up" else "LOWER SLOWLY"

        elbow_status = "BENT ARMS" if elbow_angle < self.ELBOW_BEND_LIMIT and arm_angle > 40 else "STRAIGHT"

        sh_x = (lm[self.LEFT_SHOULDER].x + lm[self.RIGHT_SHOULDER].x) / 2
        sh_y = (lm[self.LEFT_SHOULDER].y + lm[self.RIGHT_SHOULDER].y) / 2
        hip_x = (lm[self.LEFT_HIP].x + lm[self.RIGHT_HIP].x) / 2
        hip_y = (lm[self.LEFT_HIP].y + lm[self.RIGHT_HIP].y) / 2
        dy = abs(sh_y - hip_y)
        lean = math.degrees(math.atan2(abs(sh_x - hip_x), dy)) if dy else 0.0
        swing_status = "NO SWING" if lean <= self.SWING_THRESHOLD else "SWINGING"

        return {
            "reps": self.reps,
            "arm_angle": int(arm_angle),
            "raise_status": raise_status,
            "elbow_status": elbow_status,
            "swing_status": swing_status,
        }
