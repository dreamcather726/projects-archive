# 移动机械臂动态仿真

适用 ROS 2 Humble 和 Gazebo Classic 11。把本包与 `mobile_manipulator_description` 一起放进工作区的 `src/`。

## 启动

在 Ubuntu 或 WSL 的工作区根目录运行。

```bash
source /opt/ros/humble/setup.bash
sudo apt install ros-humble-gazebo-ros ros-humble-gazebo-plugins ros-humble-gazebo-ros2-control \
  ros-humble-diff-drive-controller ros-humble-joint-trajectory-controller ros-humble-joint-state-broadcaster
colcon build --packages-select mobile_manipulator_description mobile_manipulator_sim
source install/setup.bash
export ROS_DOMAIN_ID=108 ROS_LOCALHOST_ONLY=1
export GAZEBO_MASTER_URI=http://127.0.0.1:11608
ros2 launch mobile_manipulator_sim bringup.launch.py rviz:=true
```

`rviz:=true` 显示 Gazebo 的关节反馈。无桌面时用 `gui:=false rviz:=false`。

## 试运行

在第二个终端进入同一工作区，待三个控制器为 `active` 后试运行。

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
export ROS_DOMAIN_ID=108 ROS_LOCALHOST_ONLY=1
export GAZEBO_MASTER_URI=http://127.0.0.1:11608

ros2 service call /controller_manager/list_controllers controller_manager_msgs/srv/ListControllers '{}'
ros2 topic pub --rate 10 --times 15 /cmd_vel geometry_msgs/msg/Twist '{linear: {x: 0.08}}'
ros2 topic pub --rate 10 --times 15 /cmd_vel geometry_msgs/msg/Twist '{angular: {z: 0.4}}'
ros2 action send_goal /arm_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory \
  '{trajectory: {joint_names: [arm_base_yaw_joint, arm_shoulder_pitch_joint, arm_elbow_pitch_joint, arm_wrist_pitch_joint, gripper_roll_joint, gripper_open_joint], points: [{positions: [0.04, 0, 0, 0, 0, 0], time_from_start: {sec: 2}}]}}'
ros2 topic echo /camera/depth/image_raw --field header --qos-reliability reliable --once
```

底盘用四轮差速近似，可前进、倒车和转向。停发速度后，控制器在 0.5 秒仿真时间内开始停车。机械臂只验证了小幅动作，传感器参数为仿真值。
