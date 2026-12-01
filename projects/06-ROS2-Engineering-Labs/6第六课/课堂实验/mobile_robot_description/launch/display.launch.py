"""Display the exported robot in RViz2 with published joint transforms."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    share = Path(get_package_share_directory('mobile_robot_description'))
    # Locate the exported URDF model.
    models = sorted((share / 'urdf').glob('*.urdf'))
    if len(models) != 1:
        raise RuntimeError('Expected exactly one exported .urdf file in the package')
    robot_description = models[0].read_text(encoding='utf-8')
    rviz = LaunchConfiguration('rviz')

    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='true', choices=['true', 'false']),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description}],
            output='screen',
        ),
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', str(share / 'config' / 'display.rviz')],
            condition=IfCondition(rviz),
            output='screen',
        ),
    ])
