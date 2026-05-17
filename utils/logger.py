"""Event logging to CSV file."""
import os
import csv
from datetime import datetime

LOG_FILE = "logs/events.csv"


def init_logger():
    """Ensures log directory and file with headers exist."""
    os.makedirs("logs", exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, mode='w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "alert_type", "ear_value", "mar_value", "yaw", "pitch"])


def log_event(alert_type: str, ear: float, mar: float, yaw: float, pitch: float):
    """Appends an alert event to the CSV log."""
    try:
        with open(LOG_FILE, mode='a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                alert_type,
                round(ear, 3),
                round(mar, 3),
                round(yaw, 1),
                round(pitch, 1)
            ])
        print(f"[LOG] Event logged: {alert_type}")
    except Exception as e:
        print(f"[ERROR] Failed to write log: {e}")


def should_log_event(counter: int, threshold: int) -> bool:
    """Returns True when an alert counter has reached or exceeded its threshold."""
    return counter >= threshold
