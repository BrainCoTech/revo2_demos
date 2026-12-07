# Revo 2 机械臂示例

从各示例目录启动脚本，以便读取对应的 `settings.yaml` 和模型。连接实机前，先按实际工位核对机械臂地址、左右臂、速度、初始姿态和动作点位。脚本会直接驱动设备。

| 示例 | 目录 | 脚本 |
|---|---|---|
| 基础版使用扫描枪 | [barcode_scanner](robotic_arm/barcode_scanner/) | `scan_barcode.py` 优先选择能响应探测的左臂，其次选择右臂，两侧均无响应时退出 |
| 视觉倒水 | [视觉子项目](robotic_arm/barcode_scanner/vision/) | `main.py` 使用 RealSense 定位目标并循环执行倒水 |
| 触觉版抓取水果 | [tactile_fruit_grasp](robotic_arm/tactile_fruit_grasp/) | `revo2_adaptive_grasp.py` 包含触觉控制与机械臂动作。`move_right_arm_to_fruit_waypoint.py` 单独调用右臂预设动作 |

各示例共用 [机械臂驱动](robotic_arm/robotic_arm_package/)，其中包含 Linux 和 Windows 的 RM_Base 原生库。请下载完整仓库，保留各示例与驱动的相对目录结构。

## 其他脚本

- 基础版目录还提供抓纸（`paper.py`）、手势（`gesture.py`）、预设点位倒水（`water.py`）、写字（`write.py`）、指示动作（`indicator_gestures.py`）和腕部旋转（`wrist_rotate.py`）。[操作手册](robotic_arm/barcode_scanner/operator-guide/)
- 触觉目录的 `stop_fingers.py` 会调用右手停止指令，`move_right_arm_to_fruit_waypoint.py` 只执行一个右臂预设点位。完整水果演示运行 `revo2_adaptive_grasp.py`，共 10 轮。后台任务提前退出时，程序取消后续演示并关闭 Modbus 连接。

- 触觉目录的 `oscillate_left_arm.py` 演示左臂往返摆动。`revo2_finger_control_via_rm65.py` 经 RM65 的 Modbus 端口 1，从地址 1010 连写 6 个寄存器。常规动作示例的手姿接口从地址 1070 写 3 个寄存器，两者的数据编码不同。

## 安装依赖

进入上表对应的示例目录，在所用 Python 环境中执行：

```bash
python -m pip install -r requirements.txt
```

触觉自适应抓取还需要按 [Revo 2 Python SDK 安装说明](https://www.brainco-hz.com/docs/revolimb-hand/revo2/python_sdk.html) 安装与平台匹配的 `bc_stark_sdk` wheel。触觉入口加载 `hardness_detect_model_front.pth` 和 `slip_detection_model.pkl`。当前滑移判定使用触觉数据的方差阈值。模型目录里的 `rf_regressor.joblib` 和 `metrics.json` 未被当前入口引用，来源和用途待确认。连接设备前检查 `revo2_adaptive_grasp.py` 中的设备配置：当前入口会校准触觉传感器，硬度和滑移计算的目标电流仅供观察。

## 触觉水果演示的启动与排错

在 `robotic_arm/tactile_fruit_grasp/` 安装依赖和匹配的手部 SDK，核对右臂 IP 与水果点位后运行 `python revo2_adaptive_grasp.py`。

1. 程序通过 Modbus 打开手部设备并检查是否为 Revo 2 触觉版。若提示设备型号不符，检查连接的手及串口。
2. 重置并校准五个触觉传感器，读取首帧。此时若读取失败，先检查手部通信和传感器状态；程序会关闭连接，机械臂尚未初始化。
3. 首帧成功后，右臂移动到初始点位，随后启动采集、算法和控制任务。每轮按葡萄、橘子、苹果的顺序执行，共 10 轮。
4. 若出现 `Fruit waypoint motion failed with status …`，记录驱动返回码，核对右臂连接、使能状态和对应工位点位。程序取消后续演示并清理连接；重新运行前先确认机械臂及手中物体的实际状态。

## 视觉模型

运行视觉倒水示例前，在仓库根目录执行以下命令。脚本将权重下载到视觉项目的 `model/yolo/`，校验 SHA-256，并复用已校验的本地文件。

```bash
python robotic_arm/barcode_scanner/vision/download_model.py
```

进入视觉项目 `robotic_arm/barcode_scanner/vision` 后，先安装该目录的依赖并运行 `python download_model.py`。在 `settings.yaml` 核对机械臂地址、手侧、点位、抓取偏移和手眼标定矩阵。`Model` 指定 `model/yolo/` 中的权重文件，`DetectClasses` 选择目标，`coco.yaml` 提供 COCO 类别编号。默认倒水流程需要同时识别 bottle（39）和 cup（41）。工位和标定确认后运行 `python main.py`，脚本先移动到识别位，等待目标最多 30 秒，再按识别结果倒水。

旧版 `saomiao.py` 对应同目录的 `scan_barcode.py`，触觉版 `zhendong.py` 对应 `vibration.py`。使用旧工位配置时，请将原有标定值迁移到现有字段，扫码点位前缀由 `saomiao` 改为 `scan_barcode`；写字点位见[左臂写字手册](robotic_arm/barcode_scanner/operator-guide/06-writing.md)。
