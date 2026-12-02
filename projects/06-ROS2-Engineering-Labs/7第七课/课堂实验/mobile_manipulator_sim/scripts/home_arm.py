#!/usr/bin/env python3
"""Move the simulated arm to the Xacro zero pose before enabling the base."""

from action_msgs.msg import GoalStatus
from control_msgs.action import FollowJointTrajectory
from control_msgs.msg import JointTolerance
from rcl_interfaces.srv import GetParameters
import rclpy
from rclpy.action import ActionClient
from trajectory_msgs.msg import JointTrajectoryPoint


def await_reply(node, future, timeout, operation):
    rclpy.spin_until_future_complete(node, future, timeout_sec=timeout)
    if not future.done():
        raise RuntimeError(f'Timed out waiting for {operation}.')
    return future.result()


def home_arm(node):
    parameters = node.create_client(GetParameters, '/arm_controller/get_parameters')
    if not parameters.wait_for_service(timeout_sec=10.0):
        raise RuntimeError('Arm controller parameter service is unavailable.')
    reply = await_reply(
        node, parameters.call_async(GetParameters.Request(names=['joints'])), 5.0,
        'the arm joint list',
    )
    joints = list(reply.values[0].string_array_value)
    if not joints:
        raise RuntimeError('The arm controller has no configured joints.')

    action = ActionClient(node, FollowJointTrajectory, '/arm_controller/follow_joint_trajectory')
    if not action.wait_for_server(timeout_sec=10.0):
        raise RuntimeError('Arm trajectory action is unavailable.')
    goal = FollowJointTrajectory.Goal()
    goal.trajectory.joint_names = joints
    point = JointTrajectoryPoint(positions=[0.0] * len(joints))
    point.time_from_start.sec = 2
    goal.trajectory.points = [point]
    goal.goal_tolerance = [JointTolerance(name=joint, position=0.02) for joint in joints]
    handle = await_reply(node, action.send_goal_async(goal), 5.0, 'arm goal acceptance')
    if not handle.accepted:
        raise RuntimeError('Arm controller rejected the initial trajectory.')
    reply = await_reply(node, handle.get_result_async(), 30.0, 'the arm trajectory result')
    if reply.status != GoalStatus.STATUS_SUCCEEDED:
        raise RuntimeError(f'Initial trajectory failed with code {reply.result.error_code}.')


def main():
    rclpy.init()
    node = rclpy.create_node('set_simulated_arm_home')
    try:
        home_arm(node)
        node.get_logger().info('Simulated arm reached its zero pose.')
        return 0
    except RuntimeError as error:
        node.get_logger().error(str(error))
        return 1
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    raise SystemExit(main())
