"""External notification handling (Telegram, Email, Desktop)."""
import time
import threading
import smtplib
from email.message import EmailMessage
import requests
from plyer import notification
import config


class Notifier:
    """Sends notifications with a built-in cooldown mechanism."""

    def __init__(self):
        self.method = config.NOTIFICATION_METHOD
        self.last_alert_time = 0.0

    def send_alert(self, alert_type: str):
        """Checks cooldown and triggers the appropriate notification method."""
        current_time = time.time()
        if current_time - self.last_alert_time < config.ALERT_COOLDOWN_SECONDS:
            return

        self.last_alert_time = current_time
        msg = f"⚠️ Driver Alert: {alert_type} detected!"

        if self.method == "telegram":
            threading.Thread(target=self._send_telegram, args=(msg,)).start()
        elif self.method == "email":
            threading.Thread(target=self._send_email, args=(msg, alert_type)).start()
        elif self.method == "desktop":
            self._send_desktop(msg)

    def _send_telegram(self, text: str):
        """Sends a sync HTTP request to Telegram Bot API."""
        if not config.TELEGRAM_BOT_TOKEN:
            return
        url = f"https://api.telegram.org/bot{config.TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {"chat_id": config.TELEGRAM_CHAT_ID, "text": text}
        try:
            requests.post(url, json=payload, timeout=5)
            print("[NOTIFY] Telegram alert sent.")
        except Exception as e:
            print(f"[ERROR] Telegram failed: {e}")

    def _send_email(self, text: str, subject: str):
        """Sends an email via Gmail SMTP."""
        if not config.EMAIL_SENDER:
            return
        msg = EmailMessage()
        msg.set_content(text)
        msg['Subject'] = f"Alert: {subject}"
        msg['From'] = config.EMAIL_SENDER
        msg['To'] = config.EMAIL_RECEIVER

        try:
            server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
            server.login(config.EMAIL_SENDER, config.EMAIL_PASSWORD)
            server.send_message(msg)
            server.quit()
            print("[NOTIFY] Email alert sent.")
        except Exception as e:
            print(f"[ERROR] Email failed: {e}")

    def _send_desktop(self, text: str):
        """Triggers an OS-level desktop notification."""
        try:
            notification.notify(
                title="Driver Safety Monitor",
                message=text,
                app_name="SafetyApp",
                timeout=5
            )
            print("[NOTIFY] Desktop alert sent.")
        except Exception as e:
            print(f"[ERROR] Desktop notification failed: {e}")
