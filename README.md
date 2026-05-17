# Smart Driver Safety Monitoring System

A real-time Python application utilizing OpenCV and MediaPipe to detect driver drowsiness, yawning, and distraction. The system operates entirely offline for detection and features configurable alerts via Audio, Telegram, Email, or Desktop Notifications.

## 1. Overview
The system tracks facial landmarks to calculate:
* **Eye Aspect Ratio (EAR):** Detects drowsiness/sleeping.
* **Mouth Aspect Ratio (MAR):** Detects yawning.
* **Head Pose Estimation (Yaw/Pitch):** Detects distraction (looking away from the road).

## 2. Installation
Ensure you have Python 3.9+ installed.
```bash
git clone <your-repo>
cd driver_safety_monitor
pip install -r requirements.txt
```

## 3. Setup Configuration

Edit `config.py` to adjust thresholds and choose your `NOTIFICATION_METHOD` (`"telegram"`, `"email"`, `"desktop"`, or `"none"`).

### 4. Telegram Setup Guide (Option A)

1. Message `@BotFather` on Telegram and send `/newbot` to create a bot.
2. Copy the HTTP API Token into `TELEGRAM_BOT_TOKEN` in `config.py`.
3. Message `@userinfobot` to get your Chat ID.
4. Paste the Chat ID into `TELEGRAM_CHAT_ID`.

### 5. Gmail Setup Guide (Option B)

1. Go to your Google Account Security settings.
2. Enable 2-Step Verification.
3. Search for "App Passwords" and generate a new password for "Mail".
4. Paste the 16-character password into `EMAIL_PASSWORD` in `config.py`.

## 6. Running the System

Place a valid `.wav` file in `assets/alarm.wav`, then run:

```bash
python main.py
```

## 7. Key Controls

* `q` - Quit the application safely.
* `r` - Reset all warning frame counters.

## 8. Troubleshooting

* **No Camera Found:** Check if `cv2.VideoCapture(0)` matches your webcam index (try `1` or `2` for external cameras).
* **ALSA/Audio Errors (Linux):** Ensure Pygame audio dependencies are installed: `sudo apt-get install libsdl2-mixer-2.0-0`.
