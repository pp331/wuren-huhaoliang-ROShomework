#!/usr/bin/env python3
"""
ROS2 8字形 (Figure-8) 乌龟控制节点

通过交替正反方向画圆，两个圆相切于起点，形成 ∞ 字形轨迹。

原理：
  - 恒定线速度 v 和角速度 ω 使乌龟画圆，半径 R = v/ω
  - 一个完整圆所需时间 T = 2π/|ω|，之后乌龟回到原位
  - Phase 0: ω > 0（逆时针）→ 上半圆
  - Phase 1: ω < 0（顺时针）→ 下半圆
  - 两圆相切于起点，共同构成 8 字形
"""

import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist


class Figure8Node(Node):
    """控制 turtlesim 乌龟画 8 字形。"""

    def __init__(self):
        super().__init__('figure8_node')

        # ---- 声明参数（默认值） ----
        self.declare_parameter('linear_velocity', 1.0)
        self.declare_parameter('angular_velocity', 1.0)
        self.declare_parameter('loop_count', 0)  # 0 表示无限循环

        # ---- 读取参数 ----
        self.linear_vel = self.get_parameter('linear_velocity').value
        self.angular_vel = self.get_parameter('angular_velocity').value
        self.loop_count = self.get_parameter('loop_count').value

        # ---- 发布者：控制乌龟速度 ----
        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)

        # ---- 状态变量 ----
        self.phase = 0  # 0 = 逆时针, 1 = 顺时针
        self.loops_done = 0
        self.phase_start = self.get_clock().now()

        # 每个半圈（一个圆）的持续时间
        if abs(self.angular_vel) < 1e-6:
            self.get_logger().error('angular_velocity 不能为 0！')
            raise ValueError('angular_velocity must be non-zero')
        self.half_period = 2.0 * math.pi / abs(self.angular_vel)

        # ---- 定时器：10Hz 控制循环 ----
        self.timer = self.create_timer(0.1, self.timer_callback)

        self.get_logger().info(
            f'8字形节点启动 | '
            f'线速度={self.linear_vel:.2f} m/s | '
            f'角速度={self.angular_vel:.2f} rad/s | '
            f'半周期={self.half_period:.2f} s | '
            f'循环次数={self.loop_count if self.loop_count > 0 else "无限"}'
        )

    def timer_callback(self):
        """定时回调：检测阶段切换并发布速度指令。"""
        # 检查是否完成所有循环
        if self.loop_count > 0 and self.loops_done >= self.loop_count:
            self._stop_turtle()
            return

        # 检查是否需要切换方向
        elapsed = (self.get_clock().now() - self.phase_start).nanoseconds / 1e9
        if elapsed >= self.half_period:
            self.phase = 1 - self.phase  # 0↔1 切换
            self.phase_start = self.get_clock().now()

            if self.phase == 0:  # 完成一个完整的 8 字
                self.loops_done += 1
                self.get_logger().info(
                    f'✅ 第 {self.loops_done} 个 8 字完成'
                )

        # 发布速度指令
        msg = Twist()
        msg.linear.x = self.linear_vel
        msg.angular.z = (
            self.angular_vel if self.phase == 0 else -self.angular_vel
        )
        self.publisher.publish(msg)

    def _stop_turtle(self):
        """停止乌龟并取消定时器。"""
        msg = Twist()  # 所有字段默认为 0
        self.publisher.publish(msg)
        self.timer.cancel()
        self.get_logger().info('🏁 全部 8 字完成，乌龟已停止。')


def main(args=None):
    rclpy.init(args=args)
    node = Figure8Node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
