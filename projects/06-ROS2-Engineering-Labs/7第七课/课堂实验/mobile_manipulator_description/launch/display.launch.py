"""Display the mobile manipulator and publish its joint transforms."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
import xacro


def launch_nodes(context):
    share = Path(get_package_share_directory('mobile_manipulator_description'))
    mappings = {
        name: value for name in ('mount_xyz', 'mount_rpy')
        if (value := LaunchConfiguration(name).perform(context))
    }
    description = xacro.process_file(
        str(share / 'urdf' / 'mobile_manipulator.urdf.xacro'), mappings=mappings,
    ).documentElement.toxml()
    joint_gui = LaunchConfiguration('joint_gui')

    return [
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='mobile_manipulator_state_publisher',
            parameters=[{'robot_description': ParameterValue(description, value_type=str)}],
            output='screen',
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            name='mobile_manipulator_joint_slider',
            condition=IfCondition(joint_gui),
            output='screen',
        ),
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            name='mobile_manipulator_zero_joint_publisher',
            condition=UnlessCondition(joint_gui),
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            name='mobile_manipulator_rviz',
            arguments=['-d', str(share / 'config' / 'display.rviz')],
            condition=IfCondition(LaunchConfiguration('rviz')),
            output='screen',
        ),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('rviz', default_value='true', choices=['true', 'false']),
        DeclareLaunchArgument('joint_gui', default_value='true', choices=['true', 'false']),
        DeclareLaunchArgument('mount_xyz', default_value='', description='Mount offset in meters.'),
        DeclareLaunchArgument('mount_rpy', default_value='', description='Mount angles in radians.'),
        OpaqueFunction(function=launch_nodes),
    ])
