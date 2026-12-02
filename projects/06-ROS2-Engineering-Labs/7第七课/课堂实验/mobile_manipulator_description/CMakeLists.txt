cmake_minimum_required(VERSION 3.8)
project(mobile_manipulator_description LANGUAGES NONE)

find_package(ament_cmake REQUIRED)
find_package(xacro REQUIRED)

set(robot_urdf "${CMAKE_CURRENT_BINARY_DIR}/mobile_manipulator.urdf")
add_custom_command(
  OUTPUT "${robot_urdf}"
  COMMAND xacro -o "${robot_urdf}" urdf/mobile_manipulator.urdf.xacro
  DEPENDS urdf/mobile_manipulator.urdf.xacro urdf/sensors.xacro
  WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
  VERBATIM
)
add_custom_target(generate_robot_urdf ALL DEPENDS "${robot_urdf}")

install(DIRECTORY config launch meshes urdf worlds DESTINATION share/${PROJECT_NAME})
install(FILES "${robot_urdf}" DESTINATION share/${PROJECT_NAME}/urdf)

ament_package()
