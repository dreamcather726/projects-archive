# 移动底盘 + MX611PIV 机械臂

独立的 ROS 2 Humble 描述包。复制整个 `mobile_manipulator_description` 文件夹即可：`urdf/` 包含机器人和传感器描述，`launch/` 包含启动文件，`meshes/`、`config/` 和 `worlds/` 包含全部配套资源。不依赖原始导出目录，也不修改第六课的包。

需要在 Gazebo 中驱动底盘和机械臂时，参见同级包的 [动态仿真启动说明](../mobile_manipulator_sim/README.md)。

底盘原 `base_link.STL` 内含一套合并成固定网格的机械臂。本包的 `meshes/chassis/base_link.STL` 只保留底板、上层板和六根支柱，供可视化和碰撞共用，避免保留旧臂的隐藏碰撞体。底盘质量、质心和惯性由清理后的网格重算；没有实物测量数据，暂参照原导出车轮和底盘附件约 `1000 kg/m³` 的等效密度估算。显示的机械臂来自独立导出。

## RViz2 启动

在已安装 ROS 2 Humble 的 Ubuntu 22.04 或 WSL2 Ubuntu 中，从本文件夹的上一级目录运行：

```bash
source /opt/ros/humble/setup.bash
sudo apt install python3-colcon-common-extensions ros-humble-ament-cmake \
  ros-humble-rviz2 ros-humble-robot-state-publisher \
  ros-humble-joint-state-publisher ros-humble-joint-state-publisher-gui ros-humble-xacro
cd mobile_manipulator_description
colcon build
source install/setup.bash
ros2 launch mobile_manipulator_description display.launch.py
```

单独构建时不必创建 `src/`，生成的普通 URDF 位于 `install/mobile_manipulator_description/share/mobile_manipulator_description/urdf/mobile_manipulator.urdf`。它是默认位姿的展开结果；需要修改参数时编辑 Xacro。若已有 ROS 2 工作区，也可以把整个包放入其 `src/` 后从工作区构建。

RViz2 固定坐标系为 `base_link`。关节窗口有六个独立滑块：

| 功能 | 关节名 |
| --- | --- |
| 底座水平转动 | `arm_base_yaw_joint` |
| 肩部俯仰 | `arm_shoulder_pitch_joint` |
| 肘部俯仰 | `arm_elbow_pitch_joint` |
| 腕部俯仰 | `arm_wrist_pitch_joint` |
| 夹爪整体滚转 | `gripper_roll_joint` |
| 双侧夹指联动开合 | `gripper_open_joint` |

车轮用 `front_left_wheel_joint` 等方位名，按实物车头方向（`base_link` 的 `-X`）判定前后左右，仍保留零限位。旧脚本如果使用 `arm_link_00*_joint` 或 `wheel1` 等名称，需要更新；ROS 话题名称未改。仅验证 TF 时可加 `rviz:=false joint_gui:=false`；滑块不向实体机器人发送命令。

夹爪网格按齿轮、夹指和连杆拆分，零位保留 CAD 装配位置。旋转范围 `[-1.57, 1.57] rad` 和开合范围 `[0, 0.40] rad` 是展示用限位，`0` 对应导出姿态，正值张开。开合用 URDF 的 `mimic` 近似闭环连杆运动，不代表实物行程或控制标定。

默认安装姿态下，`arm_base_yaw_joint` 的局部 `Z` 轴与底盘的 `+Z` 轴对齐，因此该关节仍绕底盘竖直轴转动。

机械臂与底座支架作为整体翻转，支架开口朝底盘的 `+Z`，底面中心仍约为 `(-0.070, 0, 0.1085) m`。零位时机械臂向底盘的 `-X`（车头方向）伸出。安装位按网格估算，不等于实物孔位标定。两个 launch 都支持覆盖安装关节的位姿，例如：

```bash
ros2 launch mobile_manipulator_description display.launch.py \
  mount_xyz:="-0.10957 0.01975 0.19256" mount_rpy:="1.57079632679 0 3.14159265359"
```

## 传感器位置与 TF

| 传感器 | TF | Gazebo 话题 |
| --- | --- | --- |
| 腕部深度相机 | `arm_wrist_link → depth_camera_bracket_link → depth_camera_link → depth_camera_optical_frame` | `/camera/image_raw`、`/camera/camera_info`、`/camera/depth/image_raw`、`/camera/depth/camera_info`、`/camera/points` |
| 二维激光雷达 | `base_link → lidar_housing_link → laser_frame` | `/scan` |
| MPU6050 | `base_link → imu_mount_link → imu_link` | `/imu/data` |

支架使用提供的 STEP 转出的 STL，原网格单位为毫米。相机横装在腕部上方，随机械臂抬升和摆动，不随夹爪旋转或开合。默认零位的外壳长轴沿底盘横向；Gazebo 中将相机和支架作为独立固定连杆保留，便于检查。外壳尺寸、镜头偏移和视场仍是近似值，光学帧采用 Z 向前、X 向右、Y 向下。雷达、IMU 复用原 CAD 的 `tool1`、`tool2` 安装点；扫描面暂取雷达壳体坐标系上方 15 mm，IMU 暂按水平且 X 轴朝车头布置。各偏移和轴向集中在 `urdf/sensors.xacro`；这不是实物标定，也没有接入真实硬件驱动。

RViz2 从 `package://` 读取包内网格；Gazebo 使用 `model://` 和包的模型搜索路径。源码和导出模型都不依赖 CAD 原文件所在的盘符或机器目录。

## Gazebo Classic 11

与第七课环境一致；无需为 RViz2 单独安装 Gazebo。仿真入口使用 `gazebo_ros` 和 `gazebo_plugins`，不是新版 `gz sim`：

```bash
sudo apt install ros-humble-gazebo-ros ros-humble-gazebo-plugins
source install/setup.bash
ros2 launch mobile_manipulator_description gazebo.launch.py
```

`gui:=false` 可只启动 Gazebo 服务端；`sensors:=false` 可关闭传感器插件但保留 TF。默认场景的地面和光源都在包内定义，不需下载模型。Gazebo 中机械臂保持静态并发布零位关节 TF，传感器仍提供仿真数据。没有底盘驱动或关节控制器，RViz2 滑块不会驱动 Gazebo。如果要同时运行两个 launch，使用不同的 `ROS_DOMAIN_ID`，避免两套 TF 冲突。导出可迁移的 SDF：

```bash
share="$(ros2 pkg prefix --share mobile_manipulator_description)"
xacro "$share/urdf/mobile_manipulator.urdf.xacro" gazebo_static:=true gazebo_sensors:=true \
  mesh_root:=model://mobile_manipulator_description/meshes > mobile_manipulator.urdf
gz sdf -p mobile_manipulator.urdf > mobile_manipulator.sdf
```

用独立 Gazebo 加载该 SDF 时，将包的上一级目录加入 `GAZEBO_MODEL_PATH`；用本包的 launch 启动时自动查找。机械臂源报告中的 16 个未分配零件不在导出 URDF 中。

### 加装相机前的惯性与碰撞记录

- 清理后的 `base_link` 碰撞网格体积约 **138.52 cm³**。模型中的底盘质量从 `0.35978 kg` 更新为约 `0.13852 kg`，质心约为 `(0.00331, 0.00027, 0.05959) m`，三个主惯量约为 `(5.23e-4, 8.08e-4, 9.03e-4) kg·m²`。整机模型质量约 `1.138 kg`，均非实测质量。
- URDF 的 19 个连杆、SDF 合并固定关节后的 16 个连杆，质量均为正，惯性矩阵均为正定，主惯量满足三角不等式。111 个碰撞网格的有向体积均为正；逐网格体积相加约 **1091.53 cm³**，包含零件重叠，不是实体并集体积。
- Gazebo 11.10.2 / ODE 临时动力学工况：在关节锁定的零位从离地 2 mm 落下，仿真 3 s 后仍由四轮着地，底盘没有翻倒，X/Y 平面约漂移 3.4 mm。解锁且无控制器时，重力会让夹爪落到地面。正式启动保持静态，不会自动控制关节。
- 对 13 组姿态做网格检查：零位末端最低点离地约 42 mm；腕部旋转与开合采样未造成触地。其余关节为零时，肩部俯仰 `+0.314 rad` 的运动学姿态低于地面约 28 mm，底座水平转动 `+0.314 rad` 则出现底座与上臂网格相交。这不是全行程避碰验证，不能直接按所有单关节限位组合运行。
