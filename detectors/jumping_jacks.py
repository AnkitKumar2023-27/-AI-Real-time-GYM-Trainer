from core.base_exercise import BaseExercise


class JumpingJacksDetector(BaseExercise):
    """Counts a rep each time the body goes open (arms up + legs wide) -> closed."""

    MIN_VISIBILITY = 0.5
    WIDE_RATIO = 1.5      # ankle distance / shoulder width when legs are apart
    CLOSED_RATIO = 1.1    # ankle distance / shoulder width when legs are together

    NOSE = 0
    LEFT_SHOULDER = 11
    RIGHT_SHOULDER = 12
    LEFT_WRIST = 15
    RIGHT_WRIST = 16
    LEFT_HIP = 23
    RIGHT_HIP = 24
    LEFT_ANKLE = 27
    RIGHT_ANKLE = 28

    def reset(self) -> None:
        self.reps = 0
        self.stage = None

    def process(self, landmarks) -> dict:
        lm = landmarks
        shoulder_w = abs(lm[self.LEFT_SHOULDER].x - lm[self.RIGHT_SHOULDER].x) or 1e-6
        ankle_w = abs(lm[self.LEFT_ANKLE].x - lm[self.RIGHT_ANKLE].x)
        leg_ratio = ankle_w / shoulder_w

        arms_up = (
            lm[self.LEFT_WRIST].y < lm[self.LEFT_SHOULDER].y
            and lm[self.RIGHT_WRIST].y < lm[self.RIGHT_SHOULDER].y
        )
        arms_down = (
            lm[self.LEFT_WRIST].y > lm[self.LEFT_HIP].y - 0.15
            and lm[self.RIGHT_WRIST].y > lm[self.RIGHT_HIP].y - 0.15
        )
        legs_wide = leg_ratio >= self.WIDE_RATIO
        legs_closed = leg_ratio <= self.CLOSED_RATIO

        visible = all(
            lm[i].visibility > self.MIN_VISIBILITY
            for i in (self.LEFT_SHOULDER, self.RIGHT_SHOULDER, self.LEFT_WRIST,
                      self.RIGHT_WRIST, self.LEFT_ANKLE, self.RIGHT_ANKLE)
        )

        if visible:
            if arms_up and legs_wide:
                self.stage = "open"
            elif arms_down and legs_closed and self.stage == "open":
                self.stage = "closed"
                self.reps += 1

        arm_status = "ARMS UP" if arms_up else ("ARMS DOWN" if arms_down else "PARTIAL")
        leg_status = "WIDE" if legs_wide else ("TOGETHER" if legs_closed else "PARTIAL")

        if self.stage == "open" and arms_up and not legs_wide:
            form_status = "JUMP WIDER"
        elif self.stage == "open" and legs_wide and not arms_up:
            form_status = "RAISE ARMS HIGHER"
        else:
            form_status = "GOOD"

        return {
            "reps": self.reps,
            "arm_status": arm_status,
            "leg_status": leg_status,
            "form_status": form_status,
        }
