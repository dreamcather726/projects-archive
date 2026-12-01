cmake_minimum_required(VERSION 3.8)

project(mobile_robot_description)

find_package(ament_cmake REQUIRED)

install(DIRECTORY config meshes urdf
  DESTINATION share/${PROJECT_NAME}
)

install(FILES launch/display.launch.py
  DESTINATION share/${PROJECT_NAME}/launch
)

ament_package()
