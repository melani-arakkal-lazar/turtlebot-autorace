"""Intersection direction and level-crossing bar detection."""
import cv2
import numpy as np

from .color import mask


def intersection_direction(bgr, blue_lower=(100, 150, 70), blue_upper=(130, 255, 255)):
    """Read a blue direction sign with a white arrow.

    The arrow's white pixels inside the sign lean towards the side the arrow
    points to, so comparing the white centroid with the sign centre gives
    'left' or 'right'. Returns None when no sign is visible.
    """
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    blue = cv2.inRange(hsv, np.array(blue_lower), np.array(blue_upper))
    contours, _ = cv2.findContours(blue, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return None
    x, y, w, h = cv2.boundingRect(max(contours, key=cv2.contourArea))
    if w * h < 400:
        return None
    white = mask(bgr[y:y + h, x:x + w], "white")
    cols = np.nonzero(white)[1]
    if cols.size < 20:
        return None
    return "left" if cols.mean() < w / 2 else "right"


def crossing_bar_down(bgr, min_aspect=3.0, min_area=800):
    """True if a wide, flat red/white bar crosses the road (gate closed)."""
    red = mask(bgr, "red")
    red = cv2.dilate(red, np.ones((5, 25), np.uint8))  # join the red stripes into one bar
    contours, _ = cv2.findContours(red, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in contours:
        x, y, w, h = cv2.boundingRect(c)
        if w * h >= min_area and w / max(h, 1) >= min_aspect:
            return True
    return False
