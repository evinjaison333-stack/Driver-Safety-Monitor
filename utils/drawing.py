"""OpenCV drawing and HUD overlay utilities."""
import cv2
import numpy as np

from config import (
    HUD_BANNER_COLOR_A,
    HUD_BANNER_COLOR_B,
    HUD_BANNER_TEXT_A,
    HUD_BANNER_TEXT_B,
    HUD_CARD_GAP,
    HUD_CARD_HEIGHT,
    HUD_COLOR_ACCENT,
    HUD_COLOR_ALERT,
    HUD_COLOR_BAR_BG,
    HUD_COLOR_DOT_BORDER,
    HUD_COLOR_PANEL,
    HUD_COLOR_SAFE,
    HUD_COLOR_TEXT,
    HUD_COLOR_TEXT_DIM,
    HUD_COLOR_WARNING,
    HUD_DETECTOR_LABELS,
    HUD_DETECTOR_THRESHOLDS,
    HUD_FLASH_INTERVAL,
    HUD_FONT,
    HUD_FONT_SCALE_BADGE,
    HUD_FONT_SCALE_BANNER,
    HUD_FONT_SCALE_LABEL,
    HUD_FONT_SCALE_TITLE,
    HUD_FONT_SCALE_VALUE,
    HUD_METRIC_SPECS,
    HUD_PANEL_ALPHA,
    HUD_PROGRESS_HEIGHT,
    HUD_SECTION_GAP,
    HUD_SIDE_PANEL_PAD,
    HUD_SIDE_PANEL_WIDTH,
    HUD_TOP_BAR_HEIGHT,
    HUD_WARNING_RATIO,
)


def _layout_scale(frame_h: int) -> float:
    """Shrink HUD cards when the frame is shorter than the designed layout."""
    content_h = (
        HUD_SIDE_PANEL_PAD * 2
        + 22
        + len(HUD_METRIC_SPECS) * (HUD_CARD_HEIGHT + HUD_CARD_GAP)
        + HUD_SECTION_GAP - HUD_CARD_GAP
        + 22
        + 3 * (HUD_CARD_HEIGHT + 14 + HUD_CARD_GAP)
    )
    avail = frame_h - HUD_TOP_BAR_HEIGHT
    if avail >= content_h:
        return 1.0
    return max(0.58, avail / content_h)


def _status_color(is_alert: bool, counter: int, threshold: int) -> tuple:
    if is_alert:
        return HUD_COLOR_ALERT
    if threshold > 0 and counter > threshold * HUD_WARNING_RATIO:
        return HUD_COLOR_WARNING
    return HUD_COLOR_SAFE


def _blend_rect(img: np.ndarray, x1: int, y1: int, x2: int, y2: int,
                color: tuple, alpha: float) -> None:
    x1, y1 = max(0, x1), max(0, y1)
    x2, y2 = min(img.shape[1], x2), min(img.shape[0], y2)
    if x2 <= x1 or y2 <= y1:
        return
    roi = img[y1:y2, x1:x2]
    overlay = roi.copy()
    cv2.rectangle(overlay, (0, 0), (x2 - x1, y2 - y1), color, -1)
    cv2.addWeighted(overlay, alpha, roi, 1.0 - alpha, 0, roi)


def _text_size(text: str, scale: float, thickness: int = 1) -> tuple:
    (tw, th), baseline = cv2.getTextSize(text, HUD_FONT, scale, thickness)
    return tw, th + baseline


def draw_text(img: np.ndarray, text: str, pos: tuple, color: tuple = HUD_COLOR_TEXT,
              scale: float = 0.7, thickness: int = 1):
    """Draws formatted text with a dark outline for readability."""
    cv2.putText(img, text, pos, HUD_FONT, scale, (0, 0, 0), thickness + 2, cv2.LINE_AA)
    cv2.putText(img, text, pos, HUD_FONT, scale, color, thickness, cv2.LINE_AA)


def _draw_status_dot(img: np.ndarray, center: tuple, color: tuple, radius: int = 6) -> None:
    cv2.circle(img, center, radius + 1, HUD_COLOR_DOT_BORDER, -1, cv2.LINE_AA)
    cv2.circle(img, center, radius, color, -1, cv2.LINE_AA)


def _draw_progress_bar(img: np.ndarray, x: int, y: int, width: int, height: int,
                       ratio: float, fill_color: tuple) -> None:
    ratio = max(0.0, min(1.0, ratio))
    cv2.rectangle(img, (x, y), (x + width, y + height), HUD_COLOR_BAR_BG, -1, cv2.LINE_AA)
    fill_w = int(width * ratio)
    if fill_w > 0:
        cv2.rectangle(img, (x, y), (x + fill_w, y + height), fill_color, -1, cv2.LINE_AA)
    cv2.rectangle(img, (x, y), (x + width, y + height), HUD_COLOR_DOT_BORDER, 1, cv2.LINE_AA)


def _draw_metric_card(img: np.ndarray, x: int, y: int, width: int, height: int,
                      label: str, value: str, status_color: tuple) -> None:
    _blend_rect(img, x, y, x + width, y + height, (28, 30, 38), 0.45)
    cv2.rectangle(img, (x, y), (x + width, y + height), HUD_COLOR_DOT_BORDER, 1, cv2.LINE_AA)
    dot_x = x + width - 16
    dot_y = y + height // 2
    _draw_status_dot(img, (dot_x, dot_y), status_color)
    draw_text(img, label, (x + 10, y + 18), HUD_COLOR_TEXT_DIM, HUD_FONT_SCALE_LABEL)
    draw_text(img, value, (x + 10, y + 40), HUD_COLOR_TEXT, HUD_FONT_SCALE_VALUE)


def _draw_detector_card(img: np.ndarray, x: int, y: int, width: int, height: int,
                        label: str, counter: int, threshold: int,
                        is_alert: bool, status_color: tuple) -> None:
    _blend_rect(img, x, y, x + width, y + height, (28, 30, 38), 0.45)
    cv2.rectangle(img, (x, y), (x + width, y + height), HUD_COLOR_DOT_BORDER, 1, cv2.LINE_AA)
    dot_x = x + width - 16
    dot_y = y + 20
    _draw_status_dot(img, (dot_x, dot_y), status_color)
    draw_text(img, label, (x + 10, y + 18), HUD_COLOR_TEXT_DIM, HUD_FONT_SCALE_LABEL)
    status_word = "ALERT" if is_alert else ("WARN" if counter > threshold * HUD_WARNING_RATIO else "OK")
    draw_text(img, status_word, (x + 10, y + 38), status_color, HUD_FONT_SCALE_LABEL)
    bar_x = x + 10
    bar_y = y + height - HUD_PROGRESS_HEIGHT - 8
    bar_w = width - 20
    ratio = counter / threshold if threshold > 0 else 0.0
    _draw_progress_bar(img, bar_x, bar_y, bar_w, HUD_PROGRESS_HEIGHT, ratio, status_color)
    pct = int(ratio * 100)
    draw_text(img, f"{counter}/{threshold}  {pct:3d}%",
              (bar_x + bar_w - 95, bar_y - 4), HUD_COLOR_TEXT_DIM, 0.38)


def _draw_top_bar(img: np.ndarray, fps: float, scale: float = 1.0) -> None:
    w = img.shape[1]
    bar_h = max(36, int(HUD_TOP_BAR_HEIGHT * scale))
    title_scale = HUD_FONT_SCALE_TITLE * scale
    badge_scale = HUD_FONT_SCALE_BADGE * scale
    title = "DRIVER SAFETY" if w < 900 else "DRIVER SAFETY MONITOR"
    badge = "ACTIVE" if w < 760 else "MONITORING ACTIVE"

    _blend_rect(img, 0, 0, w, bar_h, HUD_COLOR_PANEL, HUD_PANEL_ALPHA)
    cv2.line(img, (0, bar_h), (w, bar_h), HUD_COLOR_DOT_BORDER, 1, cv2.LINE_AA)
    draw_text(img, title, (12, bar_h - 16), HUD_COLOR_ACCENT, title_scale)

    btw, _ = _text_size(badge, badge_scale)
    fps_text = f"FPS {fps:.0f}"
    ftw, _ = _text_size(fps_text, badge_scale)
    right_pad = 10
    badge_x = max(12, w - right_pad - btw)
    fps_x = max(12, badge_x - ftw - 14)
    text_y = bar_h - 16
    draw_text(img, fps_text, (fps_x, text_y), HUD_COLOR_TEXT_DIM, badge_scale)
    bx1 = badge_x - 6
    by1 = 8
    bx2 = min(w - 4, badge_x + btw + 6)
    by2 = bar_h - 8
    _blend_rect(img, bx1, by1, bx2, by2, HUD_COLOR_SAFE, 0.35)
    cv2.rectangle(img, (bx1, by1), (bx2, by2), HUD_COLOR_SAFE, 1, cv2.LINE_AA)
    draw_text(img, badge, (badge_x, text_y), HUD_COLOR_SAFE, badge_scale)


def _draw_side_panel(img: np.ndarray, ear: float, mar: float, yaw: float, pitch: float,
                     alerts: dict, counters: dict, scale: float = 1.0) -> int:
    h, w = img.shape[:2]
    bar_h = max(36, int(HUD_TOP_BAR_HEIGHT * scale))
    panel_w = min(int(HUD_SIDE_PANEL_WIDTH * scale), int(w * 0.38))
    panel_w = max(200, panel_w)
    pad = max(8, int(HUD_SIDE_PANEL_PAD * scale))
    card_h = max(40, int(HUD_CARD_HEIGHT * scale))
    det_card_h = max(52, int((HUD_CARD_HEIGHT + 14) * scale))
    gap = max(4, int(HUD_CARD_GAP * scale))
    label_scale = HUD_FONT_SCALE_LABEL * scale
    value_scale = HUD_FONT_SCALE_VALUE * scale

    _blend_rect(img, 0, bar_h, panel_w, h, HUD_COLOR_PANEL, HUD_PANEL_ALPHA)
    cv2.line(img, (panel_w, bar_h), (panel_w, h), HUD_COLOR_DOT_BORDER, 1, cv2.LINE_AA)

    card_w = panel_w - pad * 2
    y = bar_h + pad

    draw_text(img, "METRICS", (pad + 4, y + 14), HUD_COLOR_TEXT_DIM, label_scale)
    y += max(18, int(22 * scale))

    for label, detector_key, fmt in HUD_METRIC_SPECS:
        counter = counters.get(detector_key, 0)
        threshold = HUD_DETECTOR_THRESHOLDS.get(detector_key, 1)
        color = _status_color(alerts.get(detector_key, False), counter, threshold)
        value = fmt(ear, mar, yaw, pitch)
        _draw_metric_card(img, pad, y, card_w, card_h, label, value, color)
        y += card_h + gap
        if y + card_h > h:
            break

    y += max(6, int((HUD_SECTION_GAP - HUD_CARD_GAP) * scale))
    if y + det_card_h <= h:
        draw_text(img, "DETECTORS", (pad + 4, y + 14), HUD_COLOR_TEXT_DIM, label_scale)
        y += max(18, int(22 * scale))

        for name in ("Drowsy", "Yawn", "Distracted"):
            if y + det_card_h > h:
                break
            counter = counters.get(name, 0)
            threshold = HUD_DETECTOR_THRESHOLDS[name]
            is_alert = alerts.get(name, False)
            color = _status_color(is_alert, counter, threshold)
            det_label = HUD_DETECTOR_LABELS[name]
            _draw_detector_card(img, pad, y, card_w, det_card_h,
                                det_label, counter, threshold, is_alert, color)
            y += det_card_h + gap

    return y


def _draw_alert_banner(img: np.ndarray, alerts: dict, frame_count: int) -> None:
    active = [HUD_DETECTOR_LABELS[k] for k, v in alerts.items() if v]
    if not active:
        return

    h, w = img.shape[:2]
    flash_on = (frame_count // HUD_FLASH_INTERVAL) % 2 == 0
    bg = HUD_BANNER_COLOR_A if flash_on else HUD_BANNER_COLOR_B
    fg = HUD_BANNER_TEXT_A if flash_on else HUD_BANNER_TEXT_B

    if len(active) == 1:
        msg = f"!!  {active[0]} ALERT  !!"
    else:
        msg = f"!!  {' + '.join(active)} ALERT  !!"

    scale = HUD_FONT_SCALE_BANNER
    tw, th = _text_size(msg, scale, 2)
    pad_x, pad_y = 28, 16
    box_w = tw + pad_x * 2
    box_h = th + pad_y * 2
    x1 = (w - box_w) // 2
    y1 = (h - box_h) // 2
    x2 = x1 + box_w
    y2 = y1 + box_h

    _blend_rect(img, x1, y1, x2, y2, bg, 0.78)
    cv2.rectangle(img, (x1, y1), (x2, y2), fg, 2, cv2.LINE_AA)
    text_x = x1 + pad_x
    text_y = y1 + pad_y + th - 4
    cv2.putText(img, msg, (text_x, text_y), HUD_FONT, scale, (0, 0, 0), 4, cv2.LINE_AA)
    cv2.putText(img, msg, (text_x, text_y), HUD_FONT, scale, fg, 2, cv2.LINE_AA)


def draw_hud(img: np.ndarray, ear: float, mar: float, yaw: float, pitch: float,
             alerts: dict, counters: dict, fps: float, frame_count: int = 0):
    """Overlays the Heads Up Display with stats, progress bars, and alert badges."""
    scale = _layout_scale(img.shape[0])
    _draw_top_bar(img, fps, scale)
    _draw_side_panel(img, ear, mar, yaw, pitch, alerts, counters, scale)
    if any(alerts.values()):
        _draw_alert_banner(img, alerts, frame_count)
