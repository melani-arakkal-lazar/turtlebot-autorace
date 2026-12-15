"""Lane following: yellow left line, white right line.

The lower part of the image is converted to colour masks. For each mask the
column centroid of the line pixels is taken; the lane centre is between the
two lines (or at a fixed lane width from a single visible line). The
normalised offset of that centre from the image centre is the steering error
for a PD controller.
"""
import numpy as np

from .color import mask


def line_x(m):
    cols = np.nonzero(m)[1]
    return float(cols.mean()) if cols.size > 50 else None


def lane_center_offset(bgr, lane_width_ratio=0.55, roi_top=0.6):
    """Return offset in [-1, 1] (negative = lane centre left of image centre), or None if no lines."""
    h, w = bgr.shape[:2]
    roi = bgr[int(h * roi_top):, :]
    left, right = line_x(mask(roi, "yellow")), line_x(mask(roi, "white"))
    half_lane = lane_width_ratio * w / 2
    if left is not None and right is not None:
        center = (left + right) / 2
    elif left is not None:
        center = left + half_lane
    elif right is not None:
        center = right - half_lane
    else:
        return None
    return float(np.clip((center - w / 2) / (w / 2), -1.0, 1.0))


class LanePD:
    def __init__(self, kp=1.2, kd=0.3, speed=0.12):
        self.kp, self.kd, self.speed, self.prev = kp, kd, speed, 0.0

    def compute(self, offset, dt):
        """Steer towards the lane centre; slow down on large errors."""
        d = (offset - self.prev) / dt if dt > 0 else 0.0
        self.prev = offset
        angular = -(self.kp * offset + self.kd * d)
        return self.speed * (1 - 0.5 * min(abs(offset), 1.0)), angular
