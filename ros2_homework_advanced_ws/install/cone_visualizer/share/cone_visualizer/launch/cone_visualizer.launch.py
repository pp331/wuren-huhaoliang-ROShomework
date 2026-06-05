#!/usr/bin/env python3
"""
锥桶地图可视化 — Launch 文件

启动内容：
  1. 回放 bag 文件（/estimation/slam/map 话题）
  2. cone_visualizer 节点（订阅 Map → 发布 MarkerArray）
  3. RViz（可选，加载预配置）

使用方式：
  ros2 launch cone_visualizer cone_visualizer.launch.py
  ros2 launch cone_visualizer cone_visualizer.launch.py bag_path:=/path/to/bag.db3
  ros2 launch cone_visualizer cone_visualizer.launch.py start_rviz:=true
"""

import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, TimerAction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch.conditions import IfCondition
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    """生成 LaunchDescription。"""

    # ---- 声明 launch 参数 ----
    bag_path_arg = DeclareLaunchArgument(
        'bag_path',
        default_value='/home/hhl/Desktop/ros2/ros2_homework_advanced_ws/map_to_visualize_0.db3',
        description='bag 文件路径',
    )

    start_rviz_arg = DeclareLaunchArgument(
        'start_rviz',
        default_value='false',
        description='是否同时启动 RViz',
    )

    # ---- YAML 参数文件路径 ----
    config_path = PathJoinSubstitution([
        FindPackageShare('cone_visualizer'),
        'config',
        'cone_viz_params.yaml',
    ])

    # ---- 1. 回放 bag 文件（循环播放） ----
    bag_play = ExecuteProcess(
        cmd=['ros2', 'bag', 'play', LaunchConfiguration('bag_path'), '--loop'],
        output='screen',
    )

    # ---- 2. 锥桶可视化节点 ----
    viz_node = Node(
        package='cone_visualizer',
        executable='cone_visualizer_node',
        name='cone_visualizer',
        output='screen',
        parameters=[config_path],
    )

    # ---- 3. RViz（可选） ----
    rviz_config = PathJoinSubstitution([
        FindPackageShare('cone_visualizer'),
        'config',
        'cone_viz.rviz',
    ])

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config],
        condition=IfCondition(LaunchConfiguration('start_rviz')),
    )

    return LaunchDescription([
        bag_path_arg,
        start_rviz_arg,
        bag_play,
        # 等 bag 开始播放后再启动可视化节点
        TimerAction(period=1.0, actions=[viz_node]),
        rviz_node,
    ])
