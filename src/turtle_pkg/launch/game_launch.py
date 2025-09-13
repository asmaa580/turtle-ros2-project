from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import TimerAction

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='turtlesim',
            executable='turtlesim_node',
            name='sim'
        ),
        TimerAction(
            period=1.0,  
            actions=[Node(
                package='turtlesim',
                executable='turtle_teleop_key',
                name='teleop',
                output='screen',
                prefix='xterm -e'  
            )]
        ),

        Node(
            package='turtle_pkg',
            executable='spawn',
            name='spawner'
        ),
        Node(
            package='turtle_pkg',
            executable='catch',
            name='catcher'
        ),
        Node(
            package='turtle_pkg',
            executable='move',  
            name='turtle_mover'
        )
    ])