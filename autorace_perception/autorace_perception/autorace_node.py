"""AutoRace driving node.

Default behaviour is lane following. Mission detectors override it:
  red / yellow light   -> stop until green
  level crossing bar   -> stop until the bar is up
  intersection sign    -> bias the lane offset towards the arrow for a few seconds
  obstacle ahead       -> construction-zone overtaking manoeuvre
  tunnel               -> no lane lines and walls close on both sides: hand over to Nav2
                          (publishes on /autorace/tunnel so a navigation launch can take over)

Subscribes: /camera/image_raw (Image), /scan (LaserScan)
Publishes:  /cmd_vel (Twist), /autorace/tunnel (Bool)
"""
import math

import rclpy
from cv_bridge import CvBridge
from geometry_msgs.msg import Twist
from rclpy.node import Node
from sensor_msgs.msg import Image, LaserScan
from std_msgs.msg import Bool

from .construction import ConstructionAvoider
from .lane import LanePD, lane_center_offset
from .signs import crossing_bar_down, intersection_direction
from .traffic_light import detect_light


def sector_min(scan, center_deg, width_deg=20):
    best = float("inf")
    for i, r in enumerate(scan.ranges):
        a = math.degrees(scan.angle_min + i * scan.angle_increment)
        if abs((a - center_deg + 180) % 360 - 180) <= width_deg / 2 and math.isfinite(r) and r > 0:
            best = min(best, r)
    return best


class AutoRaceNode(Node):
    def __init__(self):
        super().__init__("autorace")
        self.bridge = CvBridge()
        self.lane_pd = LanePD()
        self.avoider = ConstructionAvoider()
        self.offset, self.light, self.bar_down, self.turn_bias, self.bias_time = None, None, False, 0.0, 0.0
        self.scan = None
        self.dt = 0.1
        self.create_subscription(Image, "/camera/image_raw", self.on_image, 5)
        self.create_subscription(LaserScan, "/scan", self.on_scan, 10)
        self.cmd_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        self.tunnel_pub = self.create_publisher(Bool, "/autorace/tunnel", 1)
        self.create_timer(self.dt, self.step)

    def on_image(self, msg):
        img = self.bridge.imgmsg_to_cv2(msg, "bgr8")
        h, w = img.shape[:2]
        self.offset = lane_center_offset(img)
        self.light = detect_light(img, roi=(w // 2, 0, w // 2, h // 2))  # lights stand top right
        self.bar_down = crossing_bar_down(img[: h // 2])
        direction = intersection_direction(img)
        if direction and self.bias_time <= 0:
            self.turn_bias = -0.4 if direction == "left" else 0.4
            self.bias_time = 3.0
            self.get_logger().info(f"Intersection: turning {direction}")

    def on_scan(self, msg):
        self.scan = msg

    def step(self):
        lin, ang = 0.0, 0.0
        front = sector_min(self.scan, 0) if self.scan else float("inf")
        in_tunnel = (self.offset is None and self.scan is not None
                     and sector_min(self.scan, 90) < 0.4 and sector_min(self.scan, -90) < 0.4)
        self.tunnel_pub.publish(Bool(data=in_tunnel))

        if self.light in ("red", "yellow") or self.bar_down or in_tunnel:
            pass  # stop and wait (tunnel: navigation stack drives)
        else:
            override = self.avoider.update(front, self.dt)
            if override is not None:
                lin, ang = override
            elif self.offset is not None:
                offset = self.offset
                if self.bias_time > 0:
                    offset += self.turn_bias
                    self.bias_time -= self.dt
                lin, ang = self.lane_pd.compute(offset, self.dt)
        cmd = Twist()
        cmd.linear.x, cmd.angular.z = float(lin), float(ang)
        self.cmd_pub.publish(cmd)


def main():
    rclpy.init()
    node = AutoRaceNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.cmd_pub.publish(Twist())
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
