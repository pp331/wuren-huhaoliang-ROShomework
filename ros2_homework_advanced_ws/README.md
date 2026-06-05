锥桶地图可视化作业完成思路
理解数据
bag文件在/estimation/slam/map话题上发布fsd_common_msgs/msg/Map消息。

Map.msg 包含四组锥桶：
cone_red[] 红色锥桶
cone_blue[] 蓝色锥桶
cone_yellow[] 黄色锥桶
cone_unknown[] 未知颜色锥桶
每个Cone包含position (geometry_msgs/Point)、color (string)、pose_confidence和color_confidence。
可视化方案

采用MarkerArray+SPHERE_LIST方案（参考publish_marker_tamplate.md模板）：
header.frame_id从Map.header.frame_id动态获取实际为world
ns id 按颜色分组命名空间：red_cones blue_cones
type SPHERE_LIST（批量球体，高效渲染） 
action ADD 
scale 从YAML参数加载（默认0.3m直径） 
color alpha 红/蓝/黄/灰，透明度可配 
lifetime 0（永久显示，因为 bag 循环回放会自动刷新） 

与模板的差异：模板用定时器主动发布单个 Marker，本作业改为
订阅回调驱动发布 MarkerArray——收到 Map 消息时才发布，更适合
处理动态变化的锥桶数据。
坐标系问题

问题
如何获取地图的坐标系？若与RViz默认的map不符怎么办？
Map消息的header.frame_id字段记录了坐标系名称
本bag的实际坐标系是world（不是map）
解决方案有两种：
改RViz Fixed Frame：将Global Options→Fixed Frame设为world
本作业采用此方案，已在 cone_viz.rviz中预设
发布TF变换：编写一个static_transform_publisher发布
map→world的坐标变换，这样RViz可以保持map为 Fixed Frame

代码实现：
```python
frame_id = msg.header.frame_id if msg.header.frame_id else 'map'
marker.header.frame_id = frame_id
```
工作空间结构
ros2_homework_advanced_ws/
├── map_to_visualize_0.db3          # bag 数据
├── metadata.yaml
├── README.md                        # 本文件
└── src/
    ├── fsd_common_msgs/             # 消息定义（复用）
    │   ├── msg/Map.msg
    │   ├── msg/Cone.msg
    │   └── ...
    └── cone_visualizer/             # 可视化节点
        ├── config/
        │   ├── cone_viz_params.yaml # 参数文件
        │   └── cone_viz.rviz        # RViz 预设配置
        ├── launch/
        │   └── cone_visualizer.launch.py
        ├── cone_visualizer/
        │   ├── __init__.py
        │   └── cone_visualizer_node.py
        ├── scripts/
        │   └── cone_visualizer_node
        ├── result/                  # ！！！！！！！截图
        ├── CMakeLists.txt
        └── package.xml
数据流
ros2 bag play --loop
    │
    │  /estimation/slam/map  (fsd_common_msgs/msg/Map)
    ▼
cone_visualizer 节点
    │
    │  /cone_markers  (visualization_msgs/msg/MarkerArray)
    ▼
RViz  (Fixed Frame: world)
    ├── SPHERE_LIST: red_cones    🔴
    ├── SPHERE_LIST: blue_cones   🔵
    └── SPHERE_LIST: unknown_cones ⚪
构建与运行
环境准备
```bash
source /opt/ros/humble/setup.bash
```
编译
```bash
cd ros2_homework_advanced_ws
colcon build
source install/setup.bash
```
运行
```bash
ros2 launch cone_visualizer cone_visualizer.launch.py
```
运行（带 RViz）
```bash
ros2 launch cone_visualizer cone_visualizer.launch.py start_rviz:=true
```
修改参数

编辑 src/cone_visualizer/config/cone_viz_params.yaml`后重新运行即可：
marker_scale 0.3  锥桶球体直径 (m) 
marker_alpha 0.8  透明度 
marker_lifetime 0.0  生命周期（0=永久） 
ROS学习笔记
概念
rosbag2 ROS2 数据记录/回放工具，.db3 格式 
MarkerArray  批量 Marker 消息，一次发布多个 Marker 
SPHERE_LIST  Marker 类型，用点列表批量渲染球体 
frame_id  坐标系标识，决定 Marker 在 RViz 中相对于哪个坐标系渲染 
ExecuteProcess Launch 文件中执行外部命令（如 ros2 bag play） 
TimerAction  Launch 文件中延时启动某个 Action 

消息类型
fsd_common_msgs/msg/Map 锥桶地图（四组 Cone 数组） 
fsd_common_msgs/msg/Cone 单个锥桶（position + color + confidence） 
visualization_msgs/msg/MarkerArray 多个 Marker 的容器 
visualization_msgs/msg/Marker 单个可视化标记 
遇到的困难及解决办法

fsd_common_msgs编译失败——缺少can_msgs/nav_msgs依赖
原因：CanFrames.msg 依赖 can_msgs，SkidpadGlobalCenterLine.msg依赖nav_msgs，
这两个系统包未安装且无 sudo 权限
解决：删除不需要的 .msg 文件，清理 CMakeLists.txt 和 package.xml 中的依赖
（Map.msg 和 Cone.msg 不依赖这两个包）
坐标系不匹配——RViz 中看不到 Marker
原因：Map 消息的 frame_id 是 world，而 RViz 默认 Fixed Frame 是map
解决：在 RViz 配置中将 Fixed Frame 设为 world，匹配消息中的坐标系
bag 路径在 launch 中解析错误
原因：使用相对路径os.path.dirname(__file__)时解析到了 install 目录
解决使用工作空间中的绝对路径作为默认值，同时保留bag_path:=launch 参数
     供手动覆盖
conda Python 3.13 与 ROS2 Humble (Python 3.10) 冲突**
使用env -i清理 conda 环境变量后运行

