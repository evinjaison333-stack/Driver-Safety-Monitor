"""Drowsiness detection via Eye Aspect Ratio (EAR)."""
import numpy as np
from config import EAR_THRESHOLD, EAR_CONSEC_FRAMES


def calculate_ear(eye_points: np.ndarray) -> float:
    """
    Calculates the Eye Aspect Ratio.
    Formula:
    $$EAR = \frac{|p2-p6| + |p3-p5|}{2 \cdot |p1-p4|}$$
    """
    # Vertical distances
    v1 = np.linalg.norm(eye_points[1] - eye_points[5])
    v2 = np.linalg.norm(eye_points[2] - eye_points[4])
    # Horizontal distance
    h = np.linalg.norm(eye_points[0] - eye_points[3])

    if h == 0.0:
        return 0.0
    return (v1 + v2) / (2.0 * h)


class DrowsinessDetector:
    """Stateful detector for drowsiness conditions."""

    def __init__(self):
        self.frame_counter = 0
        self.is_alert = False

    def process(self, left_eye: np.ndarray, right_eye: np.ndarray) -> tuple[float, bool]:
        """Processes eye coordinates and updates alert state."""
        left_ear = calculate_ear(left_eye)
        right_ear = calculate_ear(right_eye)
        avg_ear = (left_ear + right_ear) / 2.0

        if avg_ear < EAR_THRESHOLD:
            self.frame_counter += 1
            if self.frame_counter >= EAR_CONSEC_FRAMES:
                self.is_alert = True
        else:
            self.frame_counter = 0
            self.is_alert = False

        return avg_ear, self.is_alert


if __name__ == "__main__":
    # Independent module test
    detector = DrowsinessDetector()
    dummy_eye = np.array([[0, 0], [1, 2], [2, 2], [3, 0], [2, -2], [1, -2]])
    print(f"Test EAR: {calculate_ear(dummy_eye):.2f}")
