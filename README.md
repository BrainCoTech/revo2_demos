# Revo 2 机械臂示例

本仓库提供 Revo 2 灵巧手与睿尔曼 RM65 的机械臂联动示例。

| 示例 | 运行指南 | 入口脚本 |
| --- | --- | --- |
| 基础动作与条码扫描 | [基础版机械臂示例](robotic_arm/barcode_scanner/README.md) | `scan_barcode.py` |
| RealSense 视觉倒水 | [视觉倒水示例](robotic_arm/barcode_scanner/vision/README.md) | `main.py` |
| 触觉水果抓取 | [触觉水果抓取示例](robotic_arm/tactile_fruit_grasp/README.md) | `revo2_adaptive_grasp.py` |

请下载完整仓库，保留示例目录与[共用机械臂驱动](robotic_arm/robotic_arm_package/)的相对位置。驱动目录包含 Linux 和 Windows 的 RM_Base 原生库。

脚本会直接驱动设备。请按各示例指南安装依赖，并在运行前核对工位的机械臂地址、手侧、速度、初始姿态和动作点位。
