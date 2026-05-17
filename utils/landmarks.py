"""Helper functions for extracting MediaPipe face landmarks."""
import numpy as np
from typing import List, Tuple, Any

# MediaPipe face mesh indices
RIGHT_EYE = [33, 160, 158, 133, 153, 144]
LEFT_EYE = [362, 385, 387, 263, 373, 380]
INNER_LIPS = [78, 13, 308, 14]  # Left, Top, Right, Bottom


def extract_coordinates(landmarks: Any, indices: List[int], img_w: int, img_h: int) -> np.ndarray:
    """
    Extracts (x, y) coordinates for specific landmark indices.

    Args:
        landmarks: MediaPipe normalized landmark list.
        indices: List of integer indices to extract.
        img_w: Image width.
        img_h: Image height.

    Returns:
        NumPy array of shape (N, 2) containing pixel coordinates.
    """
    coords = []
    for idx in indices:
        pt = landmarks.landmark[idx]
        coords.append([int(pt.x * img_w), int(pt.y * img_h)])
    return np.array(coords, dtype=np.float64)


def get_face_3d_2d(landmarks: Any, img_w: int, img_h: int) -> Tuple[np.ndarray, np.ndarray]:
    """
    Extracts 2D and 3D coordinates for head pose estimation.
    Uses nose tip, chin, eye corners, and mouth corners.
    """
    face_indices = [1, 152, 226, 446, 57, 287]  # Nose, Chin, L_eye, R_eye, L_mouth, R_mouth
    face_2d = []
    face_3d = []

    for idx in face_indices:
        pt = landmarks.landmark[idx]
        x, y = int(pt.x * img_w), int(pt.y * img_h)
        face_2d.append([x, y])
        face_3d.append([x, y, pt.z])

    return np.array(face_2d, dtype=np.float64), np.array(face_3d, dtype=np.float64)
