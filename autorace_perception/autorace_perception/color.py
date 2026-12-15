"""Shared HSV colour ranges (OpenCV: H 0-179, S and V 0-255). Tune them on the real track."""
import cv2
import numpy as np

RANGES = {
    "red": [((0, 100, 100), (10, 255, 255)), ((160, 100, 100), (179, 255, 255))],  # red wraps around H=0
    "yellow": [((20, 100, 100), (35, 255, 255))],
    "green": [((45, 100, 100), (85, 255, 255))],
    "white": [((0, 0, 200), (179, 40, 255))],
}


def mask(bgr, color):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    out = np.zeros(hsv.shape[:2], np.uint8)
    for lo, hi in RANGES[color]:
        out |= cv2.inRange(hsv, np.array(lo), np.array(hi))
    return cv2.morphologyEx(out, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
