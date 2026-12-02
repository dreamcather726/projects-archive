"""Start the dynamic mobile manipulator in Gazebo Classic."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction, RegisterEventHandler,
    Shutdown,
)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
import xacro


def launch_simulation(context):
    description_share = Path(get_package_share_directory('mobile_manipulator_description'))
    sim_share = Path(get_package_share_directory('mobile_manipulator_sim'))
    gazebo_share = Path(get_package_share_directory('gazebo_ros'))
    model = xacro.process_file(
        str(sim_share / 'urdf' / 'control.urdf.xacro'),
        mappings={
            'dynamic_sim': 'true',
            'gazebo_static': 'false',
            'gazebo_sensors': LaunchConfiguration('sensors').perform(context),
        },
    ).documentElement.toxml()

    spawn = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_dynamic_mobile_manipulator',
        arguments=[
            '-topic', '/robot_description', '-package_to_model',
            '-entity', 'mobile_manipulator', '-z', '0.0315', '-Y', '3.14159265359',
        ],
        output='screen',
    )
    arm_controllers = Node(
        package='controller_manager',
        executable='spawner',
        arguments=[
            'arm_controller', 'joint_state_broadcaster',
            '--controller-manager', '/controller_manager', '--controller-manager-timeout', '40',
        ],
        output='screen',
    )
    home_arm = Node(
        package='mobile_manipulator_sim',
        executable='home_arm.py',
        output='screen',
    )
    base_controller = Node(
        package='controller_manager',
        executable='spawner',
        arguments=[
            'base_controller',
            '--controller-manager', '/controller_manager', '--controller-manager-timeout', '40',
        ],
        output='screen',
    )

    def after_exit(process, failure, next_process=None):
        def on_exit(event, _context):
            if event.returncode != 0:
                return [Shutdown(reason=failure)]
            return [next_process] if next_process is not None else []

        return RegisterEventHandler(OnProcessExit(target_action=process, on_exit=on_exit))

    return [
        after_exit(spawn, 'Gazebo could not spawn the mobile manipulator.', arm_controllers),
        after_exit(arm_controllers, 'Arm controllers failed to start.', home_arm),
        after_exit(home_arm, 'The simulated arm did not reach its initial pose.', base_controller),
        after_exit(base_controller, 'Base controller failed to start.'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(str(gazebo_share / 'launch' / 'gazebo.launch.py')),
            launch_arguments={
                'gui': LaunchConfiguration('gui'),
                'world': str(description_share / 'worlds' / 'sensors.world'),
            }.items(),
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='mobile_manipulator_sim_state_publisher',
            parameters=[{
                'robot_description': ParameterValue(model, value_type=str),
                'use_sim_time': True,
            }],
            output='screen',
        ),
        spawn,
        Node(
            package='rviz2',
            executable='rviz2',
            name='mobile_manipulator_sim_rviz',
            arguments=['-d', str(description_share / 'config' / 'display.rviz'), '-f', 'odom'],
            parameters=[{'use_sim_time': True}],
            condition=IfCondition(LaunchConfiguration('rviz')),
            output='screen',
        ),
    ]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('gui', default_value='true', choices=['true', 'false']),
        DeclareLaunchArgument('rviz', default_value='false', choices=['true', 'false']),
        DeclareLaunchArgument('sensors', default_value='true', choices=['true', 'false']),
        OpaqueFunction(function=launch_simulation),
    ])
