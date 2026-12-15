import cv2
import numpy as np

from autorace_perception.construction import ConstructionAvoider
from autorace_perception.lane import LanePD, lane_center_offset
from autorace_perception.signs import crossing_bar_down, intersection_direction
from autorace_perception.traffic_light import detect_light

W, H = 320, 240


def blank():
    return np.full((H, W, 3), 60, np.uint8)  # grey road


def test_traffic_light_colours():
    for name, bgr in {"red": (0, 0, 255), "yellow": (0, 255, 255), "green": (0, 255, 0)}.items():
        img = blank()
        cv2.circle(img, (160, 60), 15, bgr, -1)
        assert detect_light(img) == name
    assert detect_light(blank()) is None


def test_lane_centered_and_shifted():
    img = blank()
    cv2.line(img, (70, H), (70, 150), (0, 255, 255), 8)    # yellow left
    cv2.line(img, (250, H), (250, 150), (255, 255, 255), 8)  # white right
    assert abs(lane_center_offset(img)) < 0.05
    img = blank()
    cv2.line(img, (200, H), (200, 150), (0, 255, 255), 8)  # only yellow, far right
    assert lane_center_offset(img) > 0.5


def test_lane_pd_steers_towards_centre():
    _, ang = LanePD().compute(0.5, 0.1)
    assert ang < 0  # centre is right -> turn right (negative z)


def test_crossing_bar():
    img = blank()
    for x in range(40, 280, 40):
        cv2.rectangle(img, (x, 50), (x + 20, 65), (0, 0, 255), -1)
        cv2.rectangle(img, (x + 20, 50), (x + 40, 65), (255, 255, 255), -1)
    assert crossing_bar_down(img)
    assert not crossing_bar_down(blank())


def test_intersection_arrow():
    for side, tip in (("left", 125), ("right", 195)):
        img = blank()
        cv2.circle(img, (160, 120), 50, (255, 0, 0), -1)  # blue sign
        cv2.arrowedLine(img, (320 - tip, 120), (tip, 120), (255, 255, 255), 10, tipLength=0.6)
        assert intersection_direction(img) == side


def test_construction_sequence():
    av = ConstructionAvoider(swerve_time=0.2, pass_time=0.2)
    assert av.update(2.0, 0.1) is None
    assert av.update(0.2, 0.1)[1] > 0      # swerve out to the left
    states = [av.update(2.0, 0.1) and av.state for _ in range(8)]
    assert "PASS" in states and "SWERVE_BACK" in states
    assert av.state == "FOLLOW"
