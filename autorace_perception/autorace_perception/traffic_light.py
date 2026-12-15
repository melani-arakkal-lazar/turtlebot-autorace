"""Traffic light detection.

1. Filter the image into red, yellow and green colour masks.
2. In the region of interest, look for a filled circle in each mask
   (contour area vs. enclosing-circle area = circularity check).
3. Report the colour whose circle is found, checked in the order red, yellow, green.
"""
import cv2
import numpy as np

from .color import mask


def find_circle(m, min_radius=4, min_circularity=0.7):
    contours, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    for c in contours:
        (x, y), r = cv2.minEnclosingCircle(c)
        if r >= min_radius and cv2.contourArea(c) / (np.pi * r * r) >= min_circularity:
            return int(x), int(y), int(r)
    return None


def detect_light(bgr, roi=None):
    """Return 'red', 'yellow', 'green' or None. roi = (x, y, w, h) where the light is expected."""
    if roi is not None:
        x, y, w, h = roi
        bgr = bgr[y:y + h, x:x + w]
    for color in ("red", "yellow", "green"):
        if find_circle(mask(bgr, color)):
            return color
    return None
