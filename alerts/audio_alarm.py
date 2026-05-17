"""Audio alarm handling using pygame."""
import os
import pygame
from config import ALARM_SOUND_PATH


class AudioAlarm:
    """Manages playing and stopping the audio alarm asynchronously."""

    def __init__(self):
        self.is_playing = False
        try:
            pygame.mixer.init()
            if os.path.exists(ALARM_SOUND_PATH):
                self.sound = pygame.mixer.Sound(ALARM_SOUND_PATH)
            else:
                print(f"[WARNING] Alarm file not found at {ALARM_SOUND_PATH}")
                self.sound = None
        except Exception as e:
            print(f"[ERROR] Could not initialize Pygame mixer: {e}")
            self.sound = None

    def start(self):
        """Starts the alarm loop if not already playing."""
        if not self.is_playing and self.sound:
            try:
                self.sound.play(-1)  # Loop indefinitely
                self.is_playing = True
            except Exception as e:
                print(f"[ERROR] Failed to play alarm: {e}")

    def stop(self):
        """Stops the alarm."""
        if self.is_playing and self.sound:
            self.sound.stop()
            self.is_playing = False
