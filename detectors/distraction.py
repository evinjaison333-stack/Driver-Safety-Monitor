"""Distraction detection via Head Pose Estimation."""
import cv2
import numpy as np
from config import YAW_THRESHOLD, PITCH_THRESHOLD, HEAD_CONSEC_FRAMES


def estimate_head_pose(face_2d: np.ndarray, face_3d: np.ndarray, img_w: int, img_h: int) -> tuple[float, float, float]:
    """Calculates head yaw, pitch, and roll in degrees using PnP."""
    focal_length = 1 * img_w
    cam_matrix = np.array([
        [focal_length, 0, img_w / 2],
        [0, focal_length, img_h / 2],
        [0, 0, 1]
    ], dtype=np.float64)
    dist_matrix = np.zeros((4, 1), dtype=np.float64)

    success, rot_vec, trans_vec = cv2.solvePnP(face_3d, face_2d, cam_matrix, dist_matrix)
    if not success:
        return 0.0, 0.0, 0.0

    rmat, _ = cv2.Rodrigues(rot_vec)
    angles, _, _, _, _, _ = cv2.RQDecomp3x3(rmat)

    pitch = angles[0] * 360
    yaw = angles[1] * 360
    roll = angles[2] * 360

    return yaw, pitch, roll


class DistractionDetector:
    """Stateful detector for head-based distraction."""

    def __init__(self):
        self.frame_counter = 0
        self.is_alert = False

    def process(self, yaw: float, pitch: float) -> bool:
        """Processes head angles and updates alert state."""
        if abs(yaw) > YAW_THRESHOLD or abs(pitch) > PITCH_THRESHOLD:
            self.frame_counter += 1
            if self.frame_counter >= HEAD_CONSEC_FRAMES:
                self.is_alert = True
        else:
            self.frame_counter = 0
            self.is_alert = False

        return self.is_alert
