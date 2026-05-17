"""Yawn detection via Mouth Aspect Ratio (MAR)."""
import numpy as np
from config import MAR_THRESHOLD, MAR_CONSEC_FRAMES


def calculate_mar(mouth_points: np.ndarray) -> float:
    """
    Calculates the Mouth Aspect Ratio.
    Points order: Left(0), Top(1), Right(2), Bottom(3)
    """
    vertical_dist = np.linalg.norm(mouth_points[1] - mouth_points[3])
    horizontal_dist = np.linalg.norm(mouth_points[0] - mouth_points[2])

    if horizontal_dist == 0.0:
        return 0.0
    return vertical_dist / horizontal_dist


class YawnDetector:
    """Stateful detector for yawning conditions."""

    def __init__(self):
        self.frame_counter = 0
        self.is_alert = False

    def process(self, mouth_points: np.ndarray) -> tuple[float, bool]:
        """Processes mouth coordinates and updates alert state."""
        mar = calculate_mar(mouth_points)

        if mar > MAR_THRESHOLD:
            self.frame_counter += 1
            if self.frame_counter >= MAR_CONSEC_FRAMES:
                self.is_alert = True
        else:
            self.frame_counter = 0
            self.is_alert = False

        return mar, self.is_alert


if __name__ == "__main__":
    detector = YawnDetector()
    dummy_mouth = np.array([[0, 0], [2, 2], [4, 0], [2, -2]])
    print(f"Test MAR: {calculate_mar(dummy_mouth):.2f}")
