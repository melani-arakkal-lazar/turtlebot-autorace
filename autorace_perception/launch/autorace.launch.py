from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package="autorace_perception", executable="autorace_node", output="screen",
             parameters=[{"use_sim_time": True}]),
    ])
