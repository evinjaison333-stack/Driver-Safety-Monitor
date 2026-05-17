"""Main execution loop for the Driver Safety Monitoring System."""
import os

# Helps OpenCV Qt backend handle window close (X) on Linux/Wayland.
os.environ.setdefault("QT_QPA_PLATFORM", "xcb")

import atexit
import cv2
import fcntl
import os
import sys
import time
from pathlib import Path

import mediapipe as mp

from config import (
    CAMERA_HEIGHT,
    CAMERA_WIDTH,
    DISPLAY_HEIGHT,
    DISPLAY_WIDTH,
    EAR_CONSEC_FRAMES,
    HEAD_CONSEC_FRAMES,
    MAR_CONSEC_FRAMES,
    WINDOW_DEFAULT_HEIGHT,
    WINDOW_DEFAULT_WIDTH,
    WINDOW_NAME,
)
from detectors.drowsiness import DrowsinessDetector
from detectors.yawn import YawnDetector
from detectors.distraction import DistractionDetector, estimate_head_pose
from utils.landmarks import RIGHT_EYE, LEFT_EYE, INNER_LIPS, extract_coordinates, get_face_3d_2d
from utils.drawing import draw_hud
from utils.logger import init_logger, log_event, should_log_event
from alerts.audio_alarm import AudioAlarm
from alerts.notifier import Notifier

_LOCK_FILE = Path(__file__).resolve().parent / ".run.lock"
_lock_handle = None


def _acquire_single_instance():
    """Prevent multiple monitor processes (each opens its own OpenCV window)."""
    global _lock_handle
    _lock_handle = open(_LOCK_FILE, "w")
    try:
        fcntl.flock(_lock_handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("[ERROR] Driver Safety Monitor is already running.")
        print("        Close the existing window, or stop stray processes:")
        print("        pkill -f 'python.*main.py'")
        sys.exit(1)
    _lock_handle.write(str(os.getpid()))
    _lock_handle.flush()
    atexit.register(_release_single_instance)


def _release_single_instance():
    global _lock_handle
    if _lock_handle is None:
        return
    try:
        fcntl.flock(_lock_handle.fileno(), fcntl.LOCK_UN)
        _lock_handle.close()
    except OSError:
        pass
    _lock_handle = None
    try:
        _LOCK_FILE.unlink(missing_ok=True)
    except OSError:
        pass


def _setup_display_window():
    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, WINDOW_DEFAULT_WIDTH, WINDOW_DEFAULT_HEIGHT)
    cv2.startWindowThread()


def _configure_camera(cap: cv2.VideoCapture) -> None:
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, CAMERA_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, CAMERA_HEIGHT)


def _normalize_frame(frame):
    """Resize camera frame so HUD layout always fits on screen."""
    h, w = frame.shape[:2]
    if w == DISPLAY_WIDTH and h == DISPLAY_HEIGHT:
        return frame
    return cv2.resize(frame, (DISPLAY_WIDTH, DISPLAY_HEIGHT), interpolation=cv2.INTER_LINEAR)


def _display_window_open():
    """Return False when the user closes the window (X button)."""
    try:
        return cv2.getWindowProperty(WINDOW_NAME, cv2.WND_PROP_VISIBLE) >= 1
    except cv2.error:
        return False


def _teardown_display_window():
    try:
        cv2.destroyWindow(WINDOW_NAME)
    except cv2.error:
        pass
    cv2.waitKey(1)


def main():
    """Initializes components and runs the primary webcam frame loop."""
    _acquire_single_instance()
    print("[INFO] Initializing System...")
    init_logger()

    # Initialize MediaPipe
    mp_face_mesh = mp.solutions.face_mesh
    face_mesh = mp_face_mesh.FaceMesh(
        max_num_faces=1,
        refine_landmarks=True,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    )

    # Initialize Modules
    drowsiness_det = DrowsinessDetector()
    yawn_det = YawnDetector()
    distraction_det = DistractionDetector()
    alarm = AudioAlarm()
    notifier = Notifier()

    cap = cv2.VideoCapture(0)
    _configure_camera(cap)
    print(f"[INFO] Camera opened. Notifier mode: {notifier.method}")

    _setup_display_window()
    prev_time = time.time()
    frame_count = 0

    try:
        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                break

            frame = cv2.flip(frame, 1)
            frame = _normalize_frame(frame)
            h, w, _ = frame.shape
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = face_mesh.process(rgb_frame)

            # FPS Calculation
            curr_time = time.time()
            fps = 1 / (curr_time - prev_time) if (curr_time - prev_time) > 0 else 0
            prev_time = curr_time

            # Defaults
            ear, mar, yaw, pitch = 0.0, 0.0, 0.0, 0.0
            alerts = {"Drowsy": False, "Yawn": False, "Distracted": False}
            counters = {"Drowsy": 0, "Yawn": 0, "Distracted": 0}

            if results.multi_face_landmarks:
                landmarks = results.multi_face_landmarks[0]

                # Extract points
                left_eye = extract_coordinates(landmarks, LEFT_EYE, w, h)
                right_eye = extract_coordinates(landmarks, RIGHT_EYE, w, h)
                lips = extract_coordinates(landmarks, INNER_LIPS, w, h)
                face_2d, face_3d = get_face_3d_2d(landmarks, w, h)

                # Process Detectors
                ear, alerts["Drowsy"] = drowsiness_det.process(left_eye, right_eye)
                mar, alerts["Yawn"] = yawn_det.process(lips)
                yaw, pitch, _ = estimate_head_pose(face_2d, face_3d, w, h)
                alerts["Distracted"] = distraction_det.process(yaw, pitch)

                # Update Counters for HUD
                counters["Drowsy"] = drowsiness_det.frame_counter
                counters["Yawn"] = yawn_det.frame_counter
                counters["Distracted"] = distraction_det.frame_counter

                # Handle Alerts
                if any(alerts.values()):
                    alarm.start()
                    active_alert = [k for k, v in alerts.items() if v][0]
                    notifier.send_alert(active_alert)
                    # Log only on the exact trigger frame to avoid spam
                    if any(should_log_event(c, threshold) for c, threshold in zip(
                        counters.values(), [EAR_CONSEC_FRAMES, MAR_CONSEC_FRAMES, HEAD_CONSEC_FRAMES])):
                        log_event(active_alert, ear, mar, yaw, pitch)
                else:
                    alarm.stop()

            # Render Overlay
            draw_hud(frame, ear, mar, yaw, pitch, alerts, counters, fps, frame_count)
            frame_count += 1

            cv2.imshow(WINDOW_NAME, frame)
            key = cv2.waitKey(1) & 0xFF

            if not _display_window_open():
                print("[INFO] Window closed.")
                break
            if key in (ord('q'), 27):  # q or Esc
                break
            if key == ord('r'):
                drowsiness_det.frame_counter = 0
                yawn_det.frame_counter = 0
                distraction_det.frame_counter = 0
    finally:
        cap.release()
        _teardown_display_window()
        alarm.stop()
        print("[INFO] System shutdown cleanly.")


if __name__ == "__main__":
    main()
