cmake_minimum_required(VERSION 3.8)
project(cone_visualizer)

# ---- 依赖 ----
find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

# ---- 安装 Python 包 ----
ament_python_install_package(${PROJECT_NAME}
  PACKAGE_DIR ${CMAKE_CURRENT_SOURCE_DIR}/cone_visualizer)

# ---- 安装可执行脚本 ----
install(PROGRAMS
  scripts/cone_visualizer_node
  DESTINATION lib/${PROJECT_NAME}
)

# ---- 安装 launch 和 config 到 share ----
install(DIRECTORY
  config
  launch
  DESTINATION share/${PROJECT_NAME}
)

# ---- 测试 ----
if(BUILD_TESTING)
  find_package(ament_lint_auto REQUIRED)
  ament_lint_auto_find_test_dependencies()
endif()

# ---- 注册包 ----
ament_package()
