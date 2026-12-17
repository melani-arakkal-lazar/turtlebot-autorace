<p align="center"><img src="assets/banner.svg" alt="TurtleBot AutoRace" width="100%"></p>

> A TurtleBot that drives autonomously through the five missions of the ROBOTIS AutoRace track, using camera-based perception and ROS navigation.

## 🎯 Goal
Complete all AutoRace missions autonomously: traffic lights, intersection, construction zone, level crossing and tunnel.

## 🏁 Mission board
| Mission | How the robot solves it |
|---|---|
| 🚦 **Traffic lights** | HSV colour masks for red, yellow and green, then circle detection in a region of interest to recognise the light state. |
| 🔀 **Intersection** | camera-based detection of intersections and the available directions (left, right, straight). |
| 🚧 **Construction zone** | lane following with obstacle detection; the robot swerves into the opposite lane and returns after passing. |
| 🚂 **Level crossing** | detection of the stop sign and crossing bar; the robot waits until the gate opens. |
| 🚇 **Tunnel** | map-based navigation through an obstacle area without lane markings. |

## 🧰 Stack
ROS 2 · TurtleBot3 · OpenCV · Python · Gazebo

## 💻 Code
A clean reimplementation (2026) of the mission logic as a ROS 2 Python package, written with AI assistance. It is not the originally submitted code.

```
autorace_perception/autorace_perception/color.py          HSV colour masks
autorace_perception/autorace_perception/traffic_light.py  red / yellow / green light detection
autorace_perception/autorace_perception/lane.py           yellow + white line lane centre, PD steering
autorace_perception/autorace_perception/signs.py          intersection arrow, level-crossing bar
autorace_perception/autorace_perception/construction.py   obstacle overtaking state machine
autorace_perception/autorace_perception/autorace_node.py  ROS 2 node combining all missions
autorace_perception/test/                                 tests on synthetic camera images
```

### How it works
- **Lane following** is the default: the lower image is masked for the yellow left and white right lines, their centre gives a steering error, and a PD controller turns it into `/cmd_vel`.
- **Traffic lights:** colour masks plus a circularity check; red or yellow stops the robot until green.
- **Intersection:** the white arrow on the blue sign leans to the side it points to, so the lane offset is biased that way for a few seconds.
- **Construction:** when LiDAR sees an obstacle ahead, a small state machine swerves into the other lane, passes, and returns.
- **Level crossing:** a wide, flat red/white shape across the road means the gate is down, so the robot waits.
- **Tunnel:** no lane lines and walls close on both sides; the node stops and signals `/autorace/tunnel` so the Nav2 navigation stack can drive through on the map.

### Run (ROS 2 Humble)
```bash
cd ~/ros2_ws/src && git clone https://github.com/melani-arakkal-lazar/turtlebot-autorace
cd ~/ros2_ws && colcon build --packages-select autorace_perception && source install/setup.bash
ros2 launch autorace_perception autorace.launch.py
```
Tests (no ROS needed): `cd autorace_perception && python -m pytest test`

*M.Sc. Intelligent Robotics, Deggendorf Institute of Technology (Campus Cham)*
