#!/usr/bin/env python3
"""
8字形乌龟控制 — Launch 文件

启动内容：
  1. turtlesim 仿真器节点
  2. figure8_node 控制节点（加载 YAML 参数）
"""

from launch import LaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """生成 LaunchDescription，启动所有需要的节点。"""

    # ---- YAML 参数文件路径 ----
    config_path = PathJoinSubstitution([
        FindPackageShare('ros2_homework_basic_package'),
        'config',
        'figure8_params.yaml',
    ])

    # ---- turtlesim 仿真器 ----
    turtlesim_node = Node(
        package='turtlesim',
        executable='turtlesim_node',
        name='turtlesim',
        output='screen',
    )

    # ---- 8字形控制节点 ----
    figure8_node = Node(
        package='ros2_homework_basic_package',
        executable='figure8_node',
        name='figure8_node',
        output='screen',
        parameters=[config_path],  # 加载 YAML 参数
    )

    return LaunchDescription([
        turtlesim_node,
        figure8_node,
    ])
