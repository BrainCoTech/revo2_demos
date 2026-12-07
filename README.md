# Revo 2 机械臂示例

从各示例目录启动脚本，以便读取对应的 `settings.yaml` 和模型。连接实机前，先按实际工位核对机械臂地址、左右臂、速度、初始姿态和动作点位。脚本会直接驱动设备。

| 示例 | 目录 | 脚本 |
|---|---|---|
| 基础版使用扫描枪 | [barcode_scanner](robotic_arm/barcode_scanner/) | `saomiao.py` 包含左右臂协同动作，需要按双臂工位检查配置 |
| 触觉版抓取水果 | [tactile_fruit_grasp](robotic_arm/tactile_fruit_grasp/) | `revo2_adaptive_grasp.py` 包含触觉控制与机械臂动作。`grapes.py` 单独调用右臂预设动作 |

两个示例均随附用于 Linux 和 Windows 的 RM_Base 原生库。触觉示例还依赖手部 SDK、模型文件和 Python 推理依赖。本次整理仅做源码静态检查，具体依赖版本和实机运行情况待复核。

## 来源

基础版采用 2026-12-07 收到的更新包，包含写字示例、视觉集成和操作手册。触觉版来自官网 ZIP，另附的 `revo2_demo_0922/` 可从原包获取。

| 原包 | SHA-256 |
|---|---|
| 2ndHandDemo.zip（更新包） | `c9767ee50270b34ab3f749e7a1ae4ec1d589d418e1156943d0f284219a567414` |
| [2ndHandTouchDemo.zip](https://brainco-common-public.oss-cn-hangzhou.aliyuncs.com/web-config/docs-sdk/2ndHandTouchDemo.zip) | `aa5153aadddb51a35535d512bc7dcb26ff71bcefbdeb8c2879e4751b12995e71` |
