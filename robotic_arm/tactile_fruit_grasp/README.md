# Revo 2 触觉水果抓取示例

`revo2_adaptive_grasp.py` 使用 Revo 2 触觉版和右臂演示水果抓取。每轮按葡萄、橘子、苹果的顺序执行，共 10 轮。

## 安装与启动

在本目录运行 `python -m pip install -r requirements.txt`，并按 [Revo 2 Python SDK 安装说明](https://www.brainco-hz.com/docs/revolimb-hand/revo2/python_sdk.html)安装与平台匹配的 `bc_stark_sdk` wheel。

脚本会校准触觉传感器并驱动设备。运行前核对手部串口，以及 [settings.yaml](settings.yaml) 中的右臂 IP 和水果点位，再在本目录启动：

```bash
python revo2_adaptive_grasp.py
```

程序通过 Modbus 检查手部型号，重置并校准五个触觉传感器。读到首帧后，右臂移动到初始点位，随后启动采集、算法和控制任务。

## 排错

| 现象 | 检查项 |
| --- | --- |
| 设备型号不符 | 检查连接的是否为 Revo 2 触觉版，并核对串口。 |
| 校准后读不到首帧 | 检查手部通信和传感器。此时程序会关闭连接，机械臂尚未初始化。 |
| `Fruit waypoint motion failed with status …` | 记录驱动返回码，核对右臂连接、使能状态和对应工位点位。程序取消后续演示并清理连接。重启前确认机械臂及手中物体的实际状态。 |

后台任务提前退出时，程序取消后续演示并关闭手部 Modbus 连接。

## 模型与辅助脚本

入口加载 [硬度模型](models/hardness_detect_model_front.pth)和[滑移模型](models/slip_detection_model.pkl)。当前滑移判定使用触觉数据的方差阈值，硬度和滑移计算出的目标电流供观察。`rf_regressor.joblib` 和 `metrics.json` 尚未被当前入口引用，来源和用途待确认。

- `stop_fingers.py` 下发右手停止指令。
- `move_right_arm_to_fruit_waypoint.py` 只执行一个右臂预设点位。`oscillate_left_arm.py` 演示左臂往返摆动。按 Ctrl+C 退出；键盘振动脚本也可按 Esc 退出。两者会等待当前阻塞步进返回，再向驱动发送停止命令。
- `revo2_finger_control_via_rm65.py` 经 RM65 的 Modbus 端口 1 从地址 1010 连写 6 个寄存器。常规动作示例的手姿接口从地址 1070 写 3 个寄存器，使用不同的数据编码。

旧版触觉脚本 `zhendong.py` 对应本目录的 `vibration.py`。
