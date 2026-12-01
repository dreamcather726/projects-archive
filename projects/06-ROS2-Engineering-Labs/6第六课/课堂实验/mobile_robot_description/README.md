# 第六课实验 · 在 RViz2 中显示移动机器人

本实验在 RViz2 中加载 `robot_without_arm_v2.urdf`，查看底盘、四个车轮和各部件的坐标变换。以下命令在 **WSL Ubuntu 22.04 + ROS 2 Humble** 的终端里执行。显示 RViz2 窗口需要 WSLg 或其他可用的图形环境。

## 1. 构建并启动

如果项目放在其他位置，把 `lesson` 改为 WSL 中实际的第六课目录。

```bash
source /opt/ros/humble/setup.bash
lesson="/mnt/d/Desktop/ros2课程讲义/projects-archive/projects/06-ROS2-Engineering-Labs/6第六课"
ws="$HOME/ros2_lesson6_ws"

mkdir -p "$ws/src" &&
cp -r "$lesson/课堂实验/mobile_robot_description" "$ws/src/" &&
cd "$ws" &&
colcon build --packages-select mobile_robot_description --symlink-install &&
source install/setup.bash &&
ros2 launch mobile_robot_description display.launch.py
```

启动后，RViz2 会用 `base_link` 作为 **Fixed Frame**，通过 `/robot_description` 加载模型。预期能看到网格上的底盘和四个车轮。默认发布的四个轮关节角度都是 `0`，模型保持静止。可在 **Displays → Add → TF** 添加坐标轴显示。按 `Ctrl+C` 停止实验。

再次启动时，可直接加载已有工作空间：

```bash
source /opt/ros/humble/setup.bash
source "$HOME/ros2_lesson6_ws/install/setup.bash"
ros2 launch mobile_robot_description display.launch.py
```

## 2. 检查模型和 TF

保持 Launch 正在运行，打开另一个 WSL 终端：

```bash
source /opt/ros/humble/setup.bash
source "$HOME/ros2_lesson6_ws/install/setup.bash"
ros2 topic echo /joint_states --once
ros2 run tf2_ros tf2_echo base_link Empty_Link1
```

第一条 ROS 命令应显示 `wheel1` 到 `wheel4` 的角度。第二条持续输出 `base_link` 到一个车轮部件的变换，观察后按 `Ctrl+C` 结束。

| 现象 | 检查方法 |
| --- | --- |
| 找不到 `mobile_robot_description` | 确认 `colcon build` 成功，并在当前终端加载工作空间的 `install/setup.bash`。 |
| 找不到 `joint_state_publisher` | 在已配置 ROS 2 软件源的 Ubuntu 中执行 `sudo apt install ros-humble-joint-state-publisher`，再启动 Launch。 |
| RViz2 窗口打不开 | 检查 WSL 图形环境。也可以执行 `ros2 launch mobile_robot_description display.launch.py rviz:=false`，只启动模型与关节状态发布节点。 |
| RViz2 已打开但没有模型 | 在 **Displays** 检查 **Fixed Frame** 是否为 `base_link`，以及 **RobotModel → Description Topic** 是否为 `/robot_description`。再执行上面的命令检查关节状态和 TF。 |
| 终端出现 `base_link` 惯量的 KDL 警告 | 本机验证时出现了这条警告，模型加载链路和 TF 发布继续运行。 |
