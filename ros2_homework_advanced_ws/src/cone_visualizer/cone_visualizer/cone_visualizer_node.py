#!/usr/bin/env python3
"""锥桶地图可视化节点 — 订阅 /estimation/slam/map，发布 RViz MarkerArray。

从 Map.msg 中提取三组锥桶（red / blue / unknown），
为每组生成一个 SPHERE_LIST 类型的 Marker，以不同颜色区分。
"""

import rclpy
from rclpy.node import Node
from fsd_common_msgs.msg import Map
from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import Point


class ConeVisualizer(Node):
    """订阅地图话题，将锥桶发布为 RViz MarkerArray。"""

    def __init__(self):
        super().__init__('cone_visualizer')

        # ---- 声明参数 ----
        self.declare_parameter('marker_scale', 0.3)     # 球体直径 (m)
        self.declare_parameter('marker_alpha', 0.8)      # 透明度
        self.declare_parameter('marker_lifetime', 0.0)   # 0 = 永久

        # ---- 读取参数 ----
        self.scale = self.get_parameter('marker_scale').value
        self.alpha = self.get_parameter('marker_alpha').value
        self.lifetime_sec = self.get_parameter('marker_lifetime').value

        # ---- 订阅 /estimation/slam/map ----
        self.sub = self.create_subscription(
            Map,
            '/estimation/slam/map',
            self.map_callback,
            10,
        )

        # ---- 发布 MarkerArray ----
        self.pub = self.create_publisher(MarkerArray, '/cone_markers', 10)

        self.get_logger().info(
            '锥桶可视化节点已启动 | 订阅 /estimation/slam/map → 发布 /cone_markers'
        )

    def map_callback(self, msg: Map):
        """接收 Map 消息，生成 MarkerArray 并发布。"""
        # 使用消息头中的坐标系，默认为 map
        frame_id = msg.header.frame_id if msg.header.frame_id else 'map'
        stamp = self.get_clock().now().to_msg()

        marker_array = MarkerArray()

        # 三种锥桶：(数组, [R,G,B], 命名空间)
        groups = [
            (msg.cone_red,    [1.0, 0.0, 0.0], 'red_cones'),
            (msg.cone_blue,   [0.0, 0.0, 1.0], 'blue_cones'),
            (msg.cone_unknown,[0.5, 0.5, 0.5], 'unknown_cones'),
        ]

        for idx, (cones, rgb, ns) in enumerate(groups):
            if not cones:
                continue

            marker = Marker()
            marker.header.frame_id = frame_id
            marker.header.stamp = stamp
            marker.ns = ns
            marker.id = idx
            marker.type = Marker.SPHERE_LIST
            marker.action = Marker.ADD
            marker.scale.x = self.scale
            marker.scale.y = self.scale
            marker.scale.z = self.scale
            marker.color.r = rgb[0]
            marker.color.g = rgb[1]
            marker.color.b = rgb[2]
            marker.color.a = self.alpha
            marker.lifetime = rclpy.duration.Duration(
                seconds=self.lifetime_sec
            ).to_msg()

            for cone in cones:
                p = Point()
                p.x = cone.position.x
                p.y = cone.position.y
                p.z = cone.position.z if cone.position.z else 0.2  # 略高于地面
                marker.points.append(p)

            marker_array.markers.append(marker)

        self.pub.publish(marker_array)

        total = sum(len(g[0]) for g in groups)
        self.get_logger().debug(
            f'发布 {len(marker_array.markers)} 组 Marker，共 {total} 个锥桶'
        )


def main(args=None):
    rclpy.init(args=args)
    node = ConeVisualizer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
