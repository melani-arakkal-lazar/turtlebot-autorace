# Autonomous Driving: TurtleBot AutoRace (ROS)

A TurtleBot that drives autonomously through the five missions of the ROBOTIS AutoRace track, using camera-based perception and ROS navigation.

## Goal
Complete all AutoRace missions autonomously: traffic lights, intersection, construction zone, level crossing and tunnel.

## Methods
- **Traffic lights:** HSV colour masks for red, yellow and green, then circle detection in a region of interest to recognise the light state.
- **Intersection:** camera-based detection of intersections and the available directions (left, right, straight).
- **Construction zone:** lane following with obstacle detection; the robot swerves into the opposite lane and returns after passing.
- **Level crossing:** detection of the stop sign and crossing bar; the robot waits until the gate opens.
- **Tunnel:** map-based navigation through an obstacle area without lane markings.

## Tools
ROS · TurtleBot3 · OpenCV · Python · Gazebo

*M.Sc. Intelligent Robotics, Deggendorf Institute of Technology (Campus Cham)*
