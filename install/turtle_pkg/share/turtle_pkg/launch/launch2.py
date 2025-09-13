from turtle_pkg.launch.launch2 import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(package='turtlesim', executable='turtlesim_node', name='sim'),
        Node(package='turtle_pkg', executable='spawn', name='spawner'),
        Node(package='turtle_pkg', executable='catch', name='catcher'),
    ])