"""Load the same robot as a static model in Gazebo Classic 11."""

from pathlib import Path

from ament_index_python.packages import PackageNotFoundError, get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
import xacro


def launch_simulation(context):
    sensors = LaunchConfiguration('sensors').perform(context)
    try:
        gazebo_share = Path(get_package_share_directory('gazebo_ros'))
        if sensors == 'true':
            get_package_share_directory('gazebo_plugins')
    except PackageNotFoundError as error:
        raise RuntimeError(
            'Install ros-humble-gazebo-ros and ros-humble-gazebo-plugins, '
            'or use sensors:=false if only the sensor plugins are missing.',
        ) from error

    share = Path(get_package_share_directory('mobile_manipulator_description'))
    mappings = {
        name: value for name in ('mount_xyz', 'mount_rpy')
        if (value := LaunchConfiguration(name).perform(context))
    }
    mappings.update(
        mesh_root='model://mobile_manipulator_description/meshes',
        gazebo_static='true',
        gazebo_sensors=sensors,
    )
    description = xacro.process_file(
        str(share / 'urdf' / 'mobile_manipulator.urdf.xacro'), mappings=mappings,
    ).documentElement.toxml()

    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(gazebo_share / 'launch' / 'gazebo.launch.py')),
            launch_arguments={
                'gui': LaunchConfiguration('gui'),
                'world': str(share / 'worlds' / 'sensors.world'),
            }.items(),
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            namespace='mobile_manipulator_gazebo',
            name='robot_state_publisher',
            parameters=[{
                'robot_description': ParameterValue(description, value_type=str),
                'use_sim_time': True,
            }],
            output='screen',
        ),
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
            namespace='mobile_manipulator_gazebo',
            name='zero_joint_state_publisher',
            parameters=[{'use_sim_time': True}],
            output='screen',
        ),
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            name='spawn_mobile_manipulator',
            arguments=[
                '-topic', '/mobile_manipulator_gazebo/robot_description',
                '-entity', 'mobile_manipulator',
                '-z', LaunchConfiguration('spawn_z'),
            ],
            output='screen',
        ),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true', choices=['true', 'false']),
        DeclareLaunchArgument('sensors', default_value='true', choices=['true', 'false']),
        DeclareLaunchArgument('spawn_z', default_value='0.0295', description='Base height in meters.'),
        DeclareLaunchArgument('mount_xyz', default_value='', description='Mount offset in meters.'),
        DeclareLaunchArgument('mount_rpy', default_value='', description='Mount angles in radians.'),
        OpaqueFunction(function=launch_simulation),
    ])
