# ROS2 基础作业：控制乌龟画 8 字形

## 作业完成思路

### 8 字形的数学原理

乌龟在恒定线速度 `v` 和角速度 `ω` 下做圆周运动，半径 `R = v/ω`。
一个完整圆的时间 `T = 2π/|ω|`，之后乌龟回到原位置和原朝向。

因此只需要：
1. **Phase 0**：以 `+ω` 逆时针画一个圆 → 回到起点
2. **Phase 1**：以 `-ω` 顺时针画一个圆 → 回到起点

两个圆分别在起点的两侧（逆时针圆心在左侧，顺时针圆心在右侧），相切于起点，
共同构成 ∞ 字形。每完成一对正反圆，就是一个完整的 8 字。

### 参数说明

| 参数 | 默认值 | 含义 |
|------|--------|------|
| `linear_velocity` | 2.0 | 线速度 (m/s)，与角速度共同决定圆半径 |
| `angular_velocity` | 1.5 | 角速度 (rad/s)，正负方向由程序自动切换 |
| `loop_count` | 3 | 画几个 8 字，0 = 无限 |

## 工作空间结构

```
ros2_homework_basic_ws/
├── src/
│   └── ros2_homework_basic_package/
│       ├── config/
│       │   └── figure8_params.yaml    # 固定参数（YAML）
│       ├── launch/
│       │   └── figure8.launch.py      # 启动文件
│       ├── ros2_homework_basic_package/
│       │   ├── __init__.py
│       │   └── figure8_node.py        # 8字形控制节点
│       ├── resource/
│       │   └── ros2_homework_basic_package  # ament 标记文件
│       ├── result/                    # 截图和视频
│       ├── setup.py                   # Python 包安装配置
│       └── package.xml                # ROS2 包清单
└── README.md                          # 本文件
```

## 构建与运行

### 1. 环境准备

```bash
source /opt/ros/<your-distro>/setup.bash   # 例如 humble、jazzy
```

### 2. 编译

```bash
cd ros2_homework_basic_ws
colcon build --packages-select ros2_homework_basic_package
source install/setup.bash
```

### 3. 运行（Launch 一键启动）

```bash
ros2 launch ros2_homework_basic_package figure8.launch.py
```

这会同时启动 `turtlesim_node` 和 `figure8_node`，并自动加载 YAML 参数。

### 4. 单独运行节点（可选）

先启动 turtlesim：
```bash
ros2 run turtlesim turtlesim_node
```

再运行控制节点（带参数文件）：
```bash
ros2 run ros2_homework_basic_package figure8_node \
  --ros-args --params-file src/ros2_homework_basic_package/config/figure8_params.yaml
```

### 5. 修改参数

编辑 `src/ros2_homework_basic_package/config/figure8_params.yaml`，修改参数后重新运行即可，无需重新编译。

## ROS 学习笔记

### 核心概念

| 概念 | 说明 |
|------|------|
| **Node** | ROS2 的基本计算单元，一个进程 |
| **Topic** | 节点间异步通信的通道，发布/订阅模型 |
| **Message** | 话题上传输的数据结构，如 `geometry_msgs/msg/Twist` |
| **Parameter** | 节点的配置值，可通过 YAML/launch/命令行设置 |
| **Launch** | 一键启动多个节点并配置参数 |
| **Publisher** | 向话题发送消息 |
| **Timer** | 按固定频率触发回调，替代 ROS1 的 `ros::Rate` |

### 本作业涉及的消息类型

- `geometry_msgs/msg/Twist`：速度指令
  - `linear.x`：线速度 (m/s)
  - `angular.z`：角速度 (rad/s)

### 参数加载方式

ROS2 支持多种参数来源，优先级从高到低：
1. 命令行 `--ros-args -p key:=value`
2. YAML 文件 `--ros-args --params-file path.yaml`
3. Launch 文件中的 `parameters=[...]`
4. 代码中的 `declare_parameter` 默认值

本作业使用 YAML 文件 + Launch 文件加载。

## 遇到的困难及解决办法

1. **如何保证两个圆相切？**
   - 利用圆周运动特性：一个完整圆后乌龟回到原位，自动形成相切。不需要额外计算偏移。

2. **参数不生效？**
   - 检查 YAML 文件中的节点名 `figure8_node` 必须与代码中 `Node('figure8_node')` 一致。
   - 检查缩进：`ros__parameters` 有两个下划线。

3. **turtlesim 窗口一闪而过？**
   - Launch 文件中要确保 `turtlesim_node` 也在 `LaunchDescription` 中，否则需要手动启动。

## AI 使用情况

- Claude Code 协助生成代码框架和文档结构
- 8 字形运动原理由人工推导，AI 辅助实现
- YAML 参数设计和 Launch 文件由 AI 根据 ROS2 模板生成
