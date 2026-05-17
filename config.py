"""Configuration settings and thresholds for the Driver Safety Monitor."""

# Drowsiness (EAR) Thresholds
EAR_THRESHOLD = 0.25
EAR_CONSEC_FRAMES = 20

# Yawn (MAR) Thresholds
MAR_THRESHOLD = 0.60
MAR_CONSEC_FRAMES = 15

# Distraction (Head Pose) Thresholds
YAW_THRESHOLD = 30       # degrees
PITCH_THRESHOLD = 20     # degrees
HEAD_CONSEC_FRAMES = 15

# Alerts
ALERT_COOLDOWN_SECONDS = 60
ALARM_SOUND_PATH = "assets/alarm.wav"

# Notification method: "telegram", "email", "desktop", or "none"
NOTIFICATION_METHOD = "desktop"

# Telegram settings
TELEGRAM_BOT_TOKEN = ""
TELEGRAM_CHAT_ID = ""

# Email settings
EMAIL_SENDER = ""
EMAIL_PASSWORD = ""
EMAIL_RECEIVER = ""

# ---------------------------------------------------------------------------
# HUD / UI constants (BGR)
# ---------------------------------------------------------------------------
HUD_PANEL_ALPHA = 0.62
HUD_COLOR_PANEL = (18, 18, 22)
HUD_COLOR_TEXT = (235, 235, 235)
HUD_COLOR_TEXT_DIM = (140, 145, 155)
HUD_COLOR_ACCENT = (200, 180, 80)
HUD_COLOR_SAFE = (72, 210, 95)
HUD_COLOR_WARNING = (0, 210, 255)
HUD_COLOR_ALERT = (55, 55, 240)
HUD_COLOR_BAR_BG = (45, 48, 58)
HUD_COLOR_BAR_FILL = (55, 55, 240)
HUD_COLOR_DOT_BORDER = (80, 85, 95)
HUD_TOP_BAR_HEIGHT = 50
HUD_SIDE_PANEL_WIDTH = 290
HUD_SIDE_PANEL_PAD = 12
HUD_CARD_HEIGHT = 54
HUD_CARD_GAP = 8
HUD_PROGRESS_HEIGHT = 10
HUD_PROGRESS_RADIUS = 2
HUD_SECTION_GAP = 14
HUD_FONT = 0  # cv2.FONT_HERSHEY_SIMPLEX
HUD_FONT_SCALE_TITLE = 0.62
HUD_FONT_SCALE_LABEL = 0.48
HUD_FONT_SCALE_VALUE = 0.58
HUD_FONT_SCALE_BADGE = 0.44
HUD_FONT_SCALE_BANNER = 1.05
HUD_FLASH_INTERVAL = 15
HUD_BANNER_COLOR_A = (45, 45, 210)
HUD_BANNER_COLOR_B = (25, 25, 140)
HUD_BANNER_TEXT_A = (255, 255, 255)
HUD_BANNER_TEXT_B = (220, 220, 255)
HUD_WARNING_RATIO = 0.30

HUD_DETECTOR_THRESHOLDS = {
    "Drowsy": EAR_CONSEC_FRAMES,
    "Yawn": MAR_CONSEC_FRAMES,
    "Distracted": HEAD_CONSEC_FRAMES,
}

HUD_DETECTOR_LABELS = {
    "Drowsy": "DROWSINESS",
    "Yawn": "YAWN",
    "Distracted": "DISTRACTION",
}

HUD_METRIC_SPECS = [
    ("EAR", "Drowsy", lambda e, m, y, p: f"{e:.2f}"),
    ("MAR", "Yawn", lambda e, m, y, p: f"{m:.2f}"),
    ("YAW", "Distracted", lambda e, m, y, p: f"{y:+.0f} deg"),
    ("PITCH", "Distracted", lambda e, m, y, p: f"{p:+.0f} deg"),
]

# Application window / display frame (HUD is laid out for this size)
WINDOW_NAME = "Smart Driver Safety Monitor"
DISPLAY_WIDTH = 1280
DISPLAY_HEIGHT = 720
WINDOW_DEFAULT_WIDTH = DISPLAY_WIDTH
WINDOW_DEFAULT_HEIGHT = DISPLAY_HEIGHT
CAMERA_WIDTH = DISPLAY_WIDTH
CAMERA_HEIGHT = DISPLAY_HEIGHT
