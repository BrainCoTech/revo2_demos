# brainco_bci_rmrevo2 操作手册（脑机接口 + 视觉引导）

## 1. 这个子项目能做什么

入口是 `main.py`。它的执行链路（按代码顺序，可以对照第 6 章读）：

1. `python main.py` → 执行 `__main__` 里的 `robot = Robot()`。
2. `Robot.__init__()` 先调 `self.robot_init()`：
   - `ArmHand()`（`motion.py`）连上机械臂，并打开末端 RS485（Modbus RTU）通道。
   - 立刻执行 `move_destination_obj_recognize()`：机械臂**主动运动**到 `RecognizeObjPose` 这个"看东西的位姿"，然后张开手指（`finger_reset()`）。
3. 再调 `self.vision_init()` → `Eye()`（`vision.py`）：
   - 打开 RealSense 的深度流 + 彩色流（1280×720@30），对齐到彩色图；
   - 加载 `model\yolo\yolo26l-seg.pt`（已验证是 80 类 COCO 分割模型，63.7 MB）；
   - 起一个后台线程 `image_stream()`，持续刷新名为 `detection` 的 OpenCV 窗口。
4. 主线程进入 `while True`，每一轮做三件事：
   - `robot.calculate_obj_hand()`：清空旧坐标 → 把 `eye.obj_detect` 置 True（后台线程开始做 YOLO 推理）→ 死等，直到 `DetectClasses` 里**每一个**类都拿到稳定的相机坐标平均值（`obj_coordinate_camera_avg`）→ 调用 `arm_hand.calculate_obj_coordinate_hand()` 用当前末端位姿做手眼变换，得到机械臂底座坐标 → `obj_detect` 置 False（停止推理，省 CPU）→ 打印坐标。
   - `robot.arm_hand.pour_water()`：开手 → 移到瓶子上方的接近点 → 直线进到抓取点 → 合手 → 把瓶子移到杯子上方 → 腕关节 6 步进 -100° 倾倒、停 4 秒 → 回正、停 3 秒 → 放回抓取点 → 松手 → 退到接近点 → 回 `RecognizeObjPose` → 复位手指。
   - `time.sleep(10)`：等 10 秒再开始下一轮。
5. 这个循环**没有退出条件**，只能 `Ctrl+C` 或关窗口结束。

一句话：它是个"看一次 → 算一次坐标 → 倒一次水 → 歇 10 秒"的无限循环演示程序。

## 2. 目录结构逐个文件说明

代码根目录：`D:\text\2ndHandDemo\2ndHandDemo\brainco_bci_rmrevo2\brainco_bci_rmrevo2\brainco_bci_rmrevo2\`（下面简称"代码目录"）。

| 文件 / 目录 | 作用 | 要不要改 |
| --- | --- | --- |
| `main.py` | 唯一程序入口，串起视觉与动作，含无限倒水循环 | 想换动作顺序时改 |
| `motion.py` | 机械臂 + 灵巧手动作库，含眼在手上的坐标变换函数 `convert_eyeinhand` | 改动作逻辑/加动作时改 |
| `vision.py` | 相机采集 + YOLO 分割 + 深度反投影 + 多帧平均去抖 | 换模型/换推理设备时改 |
| `utils.py` | 灵巧手左右侧到 Modbus 设备号的映射（Left=126，Right=127） | 一般不用改 |
| `settings.yaml` | 全部可调参数：IP、速度、类别、抓取位姿偏移、手眼矩阵 | **必须按现场调**，见 3.3 |
| `coco.yaml` | 标准 ultralytics COCO 数据集描述文件，代码只取其中的 `names` | 不用改 |
| `requirements.txt` | 7 个 Python 依赖，无版本号 | 不用改 |
| `model\yolo\yolo26l-seg.pt` | YOLO 分割权重（63,700,037 字节，80 类） | 换模型时替换 |
| `robotic_arm_package\` | 睿尔曼官方 Python SDK 副本（`robotic_arm.py` 244,200 字节 + `libs\win_64\RM_Base.dll`） | 不要改 |
| `hand_eye_auto_calibration\auto_calibration.py` | 自动手眼标定主脚本：机械臂随机走 20 个位姿，边拍边记位姿 | 改采集张数时改 |
| `hand_eye_auto_calibration\compute_matrix.py` | 棋盘格内参标定 + `cv2.calibrateHandEye` 求手眼矩阵，被 `auto_calibration.py` 调用 | 改标定板参数时改 |
| `hand_eye_auto_calibration\save_poses.py` | 把 `poses.txt` 里的位姿转成 4×4 齐次矩阵，写成 `RobotToolPose.csv` | 不用改 |
| `hand_eye_auto_calibration\RobotToolPose.csv` | 已算好的 20 个末端齐次矩阵（4 行 × 80 列，列按 4×4 拼接） | 由脚本自动覆盖 |
| `hand_eye_auto_calibration\images\` | 20 张标定图 `1.jpg`…`20.jpg`，外加 `poses.txt`（20 行，每行 `x,y,z,rx,ry,rz`） | 采集脚本会**清空**该目录后重写 |
| `__pycache__\cognition.cpython-310.pyc` | 编译缓存，但源码 `cognition.py` 已不存在 | 无需处理，见第 9 节 |

## 3. 运行前准备

### 3.1 硬件准备

1. 睿尔曼 RM65 六轴机械臂一台，上电、示教器正常，默认 IP `192.168.1.18`。
2. 电脑与机械臂直连或同交换机，电脑 IP 设为 `192.168.1.x` 同网段。
3. Intel RealSense 深度相机（代码用 `pyrealsense2`，深度格式 `z16`、彩色 `bgr8`），**装机后固定安装在腕部/末端**（`auto_calibration.py` 第一行注释写明"眼在手上"）。只接**一台**相机，代码取 `devices[0]`。
4. BrainCo Revo2 灵巧手装在末端法兰上，末端 RS485 通讯线接好（`Write_Registers` 走 port=1）。
5. 桌面上放一个瓶子和一个杯子（`DetectClasses` 是 `['bottle','cup']`），背景和相机视野里尽量不要有别的瓶/杯。
6. 手边留出急停按钮的位置，桌面清空障碍物。

### 3.2 软件与依赖

Python 版本：**3.10**（`__pycache__` 里的 `.cpython-310.pyc` 可佐证）。`requirements.txt` 原文只有 7 行，逐条解释：

```text
numpy
opencv-python
scipy
PyYAML
pyrealsense2
ultralytics
requests
```

| 包 | 用在代码哪里 | 干什么 |
| --- | --- | --- |
| `numpy` | `motion.py`、`vision.py`、标定脚本 | 矩阵运算、均值/标准差去抖、齐次坐标 |
| `opencv-python` | `vision.py`（`cv2.namedWindow`/`imshow`/`circle`）、`compute_matrix.py`（`findChessboardCorners`、`calibrateCamera`） | 图像显示、画点、棋盘格角点检测与相机内参标定 |
| `scipy` | `motion.py` 的 `Rotation.as_matrix()`、`compute_matrix.py` | 欧拉角与旋转矩阵互转、四元数打印 |
| `PyYAML` | `motion.py`、`vision.py`、`auto_calibration.py` | 读写 `settings.yaml`、读 `coco.yaml` |
| `pyrealsense2` | `vision.py`、`auto_calibration.py` | 驱动 RealSense，取深度帧、彩色帧、内参、反投影 |
| `ultralytics` | `vision.py` | 加载 `yolo26l-seg.pt` 做实例分割推理 |
| `requests` | **代码里未引用**（三个 `.py` 与 SDK 都没有 `import requests`） | 疑似历史遗留，装上不影响 |

本机实测环境（可直接参考）：`torch 2.7.0+cu128`、`ultralytics 8.4.42`、`opencv 4.6.0`、`numpy 1.26.4`，该模型能被正常加载并列出 80 类。

安装命令（只需一次）：

```powershell
cd D:\text\2ndHandDemo\2ndHandDemo\brainco_bci_rmrevo2\brainco_bci_rmrevo2\brainco_bci_rmrevo2
pip install -r requirements.txt
```

模型文件位置：必须放在代码同级的 `model\yolo\` 下，即
`D:\text\2ndHandDemo\2ndHandDemo\brainco_bci_rmrevo2\brainco_bci_rmrevo2\brainco_bci_rmrevo2\model\yolo\yolo26l-seg.pt`。
代码用「`vision.py` 所在目录 + `model\yolo`」拼路径，与启动时的工作目录无关。
注意外层还有一个同名空目录 `...\brainco_bci_rmrevo2\brainco_bci_rmrevo2\model\yolo\`，放模型别放错层。

### 3.3 配置文件准备

`settings.yaml` 共 21 个顶层键，全部键名与当前值如下（`motion.py` 在 import 时就会读，缺任何一个键直接 `KeyError` 起不来）：

| 键 | 当前值 | 含义 / 怎么调 |
| --- | --- | --- |
| `HandSide` | `Right` | 灵巧手装在哪只手，只允许 `Left`/`Right`，`utils.py` 映射到设备号 126/127。填错会抛 `ValueError` |
| `RoboticArmIP` | `192.168.1.18` | 机械臂 IP，SDK 内部连 8080 端口 |
| `Model` | `YOLO-Seg` | **代码中未被任何文件读取**，纯标记，改了无效 |
| `ArmVelocity` | `10` | 运动速度百分比（SDK 规定 1~100），所有 `Movej/Movel` 都用它 |
| `DetectClasses` | `['bottle', 'cup']` | 要识别的类名，必须是 `coco.yaml` 里存在的名字；`main.py` 要求**全部**类都拿到坐标才会往下走 |
| `GrabBottleArmOrientation` | `[0.997, 1.507, -1.037]` | 抓瓶子时的末端姿态（rx,ry,rz，单位弧度），拼在位置后面组成 6 维位姿 |
| `GrabCupArmOrientation` | `[0.997, 1.507, -1.037]` | 抓杯子姿态（当前与瓶子相同） |
| `GrabAppleArmOrientation` | `[2.096, 1.455, 0.104]` | 抓苹果姿态，仅 `eat_apple()` 用，而 `main.py` 不调用它 |
| `BottleApproachPositionBias` | `[0.02, 0.20, 0.072]` | 加到瓶坐标上的接近点偏移（米） |
| `BottleGrabPositionBias` | `[0.02, 0.12, 0.072]` | 抓取点偏移（米） |
| `BottlePourPositionBias` | `[-0.07, 0.16, 0.18]` | 瓶口移到杯子上方的偏移（米） |
| `BottleGrabFingerData` | `[10, 100, 50, 50, 40, 30]` | 抓瓶时 6 个手指寄存器值（0~100） |
| `CupApproachPositionBias` | `[0.02, 0.21, 0.04]` | 杯子接近点偏移 |
| `CupGrabPositionBias` | `[0.02, 0.12, 0.04]` | 杯子抓取点偏移 |
| `CupMouthPositionBias` | `[0.02, -0.1, 0.25]` | 杯子送到"嘴边"的偏移，仅 `drink_water()` 用 |
| `CupGrabFingerData` | `[10, 100, 25, 40, 30, 20]` | 抓杯手指值 |
| `AppleApproachPositionBias` / `AppleGrabPositionBias` / `AppleUpPositionBias` / `AppleMouthPositionBias` / `AppleGrabFingerData` | 见文件 | 苹果相关偏移与手指值，`main.py` 不调用 |
| `InitialJoint` | `[0, 0, 70, 0, 100, 0]` | 标定用的初始关节角，**只有** `auto_calibration.py` 读 |
| `RecognizeObjPose` | `[-0.267, 0.205, 0.206, -3.09, 1.059, 1.554]` | 识别位姿（x,y,z 米 + rx,ry,rz 弧度），启动即运动到这里 |
| `ZeroJoint` | 全 0 | 零位关节角，标定脚本先回零再到位 |
| `eye_hand_rotation_matrix` | 3×3 嵌套列表 | 相机相对末端的旋转矩阵，由标定脚本写入 |
| `eye_hand_translation_vector` | `[[-0.08994, 0.04528, 0.01718]]` | 相机相对末端的平移（米），注：目前是 1×3 嵌套写法，`numpy` 赋值可自动压平，实测可用 |

`coco.yaml`：标准 ultralytics COCO 配置（80 类 + `path/train/val/test/download`）。代码只读 `names` 这一段，用来把类名换算成类别 id（`bottle`=39、`cup`=41、`apple`=47），**不会触发 20GB 数据集下载**，`path/train/val` 这些键实际未使用。

## 4. 运行步骤

### 4.1 先单独验证视觉（推荐，不动机械臂）

`vision.py` 自带 `__main__`，可以不接机械臂先看相机和检测效果：

```powershell
cd D:\text\2ndHandDemo\2ndHandDemo\brainco_bci_rmrevo2\brainco_bci_rmrevo2\brainco_bci_rmrevo2
python vision.py
```

预期：弹出 `detection` 窗口显示实时画面，命令行每 1/30 秒打印一个坐标字典（没有识别结果时是 `{}`）。按 `q` 或 `Esc` 关闭窗口退出。

### 4.2 再单独验证机械臂（会动，注意周围）

`motion.py` 的 `__main__` 只建连接和开 Modbus，然后空转，**不会运动**：

```powershell
cd D:\text\2ndHandDemo\2ndHandDemo\brainco_bci_rmrevo2\brainco_bci_rmrevo2\brainco_bci_rmrevo2
python motion.py
```

预期：打印 SDK 的 API 初始化日志，然后一直挂着不动，`Ctrl+C` 结束。

### 4.3 正式运行（视觉 + 倒水）

```powershell
cd D:\text\2ndHandDemo\2ndHandDemo\brainco_bci_rmrevo2\brainco_bci_rmrevo2\brainco_bci_rmrevo2
python main.py
```

**关于工作目录**：`motion.py` 与 `vision.py` 现在用 `os.path.dirname(os.path.abspath(__file__))` 定位 `settings.yaml`、`coco.yaml` 和 `model\yolo\*.pt`，因此**在任意目录启动都能正确加载配置**。上面统一 `cd` 到代码目录只是为了路径短、命令好记。

预期输出（数值为示意）：

```text
2026-11-30 10:00:01,101 - robotic_arm - INFO - 开始进行机械臂API初始化完毕
2026-11-30 10:00:02,330 - __main__ - INFO - Model yolo26l-seg Loaded
2026-11-30 10:00:02,331 - __main__ - INFO - Eye Initialization Success
{'bottle': [-0.12, 0.33, 0.05], 'cup': [0.02, 0.31, 0.06]}
```

第一行出现后机械臂就开始运动到 `RecognizeObjPose`（不是等检测完才动）。之后每轮打印一次坐标字典，再走一遍倒水动作，停 10 秒，再打印。

## 5. 运行中如何交互

1. **没有任何 `input()` 等待**，三个脚本都不需要敲键盘确认。
2. 有 **1 个图形窗口** `detection`（`cv2.namedWindow('detection', WINDOW_NORMAL)`），由后台线程刷新，可以拖动缩放。
3. 视觉线程是**非阻塞**的：主程序通过轮询 `obj_coordinate_camera_avg` 判断"坐标齐了没有"，每 1/30 秒查一次，没有锁，靠共享字典通信。
4. 视觉识别**会阻塞主流程**：`calculate_obj_hand()` 里的 `while True` 只有在 `DetectClasses` 中每个类都攒够稳定样本后才跳出。物体被挡住、贴边、太远时程序就停在这一步不动（机械臂保持识别位姿），这是最常见"卡住"现象。
5. 倒水动作期间 `obj_detect` 被置 False，视觉推理暂停，窗口仍显示画面。
6. **退出方式**：`Ctrl+C`（推荐）。在窗口里按 `q` 会停掉相机并关窗，但主循环不会退出，反而会因为坐标永远刷不出来而**永久卡死**在等待循环里，需要再 `Ctrl+C`。

## 6. 各模块详解

### 6.1 main.py

职责：组装。共 3 个方法，无独立函数。

| 函数名 | 作用 | 参数 | 返回 |
| --- | --- | --- | --- |
| `Robot.__init__` | 依次执行 `robot_init()`、`vision_init()` | 无 | 无 |
| `Robot.robot_init` | 建 `ArmHand()`，并立刻运动到识别位姿、复位手指 | 无 | 无 |
| `Robot.vision_init` | 建 `Eye()`（开相机、载模型、起线程） | 无 | 无 |
| `Robot.calculate_obj_hand` | 清空旧坐标 → 开检测 → 等到所有类都有坐标 → 相机坐标转机械臂坐标 → 关检测 → 打印 | 无 | 无 |

### 6.2 motion.py

职责：机械臂与灵巧手的所有动作，以及眼在手上的坐标变换。模块顶层在 import 时读 `settings.yaml` 并取出 21 个变量。

| 函数名 | 作用 | 参数 | 返回 |
| --- | --- | --- | --- |
| `convert_eyeinhand` | 把相机坐标系下的物体点转换到机械臂基坐标系：用 `eye_hand_rotation_matrix`/`eye_hand_translation_vector` 拼出"相机→末端"齐次矩阵，再乘"末端→基座"齐次矩阵 | `eye_coordinate`：相机坐标 [x,y,z]；`end_effector_pose`：末端 6 维位姿 | 基坐标系下的 `[x, y, z]` 列表 |
| `ArmHand.__init__` | 取设备号、`Arm(RM65, IP)` 连机械臂、关再开末端 Modbus（`baudrate=460800, timeout=20`）、读速度 | 无 | 无 |
| `calculate_obj_coordinate_hand` | 读当前末端位姿，对每个物体调用 `convert_eyeinhand`，存到 `obj_coordinate_hand_avg` | `obj_coordinate_camera_avg`：{类名: 相机坐标} | 无（写属性） |
| `finger_control` | 把 6 个手指值**两两交换**后写入 Modbus 寄存器 `address=1070, num=3`，然后 sleep 0.5 秒 | `finger_data`：6 个 0~100 的整数列表 | 无 |
| `finger_reset` | 手指复位，固定值 `[30,100,100,100,100,100]` | 无 | 无 |
| `move_destination_obj_recognize` | `Movej_P_Cmd` 到 `RecognizeObjPose`，再复位手指 | 无 | 无 |
| `pour_water` | 倒水全流程（开手 → 接近瓶 → 直线抓瓶 → 合手 → 移到杯上方 → 腕关节 -100° 倾倒停 4 秒 → 回正停 3 秒 → 原路退回 → 回识别位姿） | 无（坐标取自 `obj_coordinate_hand_avg['bottle']` 和 `['cup']`） | 无 |
| `drink_water` | 杯子拿起送到"嘴边"停 5 秒再放回，**main.py 未调用** | 无 | 无 |
| `eat_apple` | 苹果拿起送嘴边停 5 秒再放回，**main.py 未调用** | 无 | 无 |

### 6.3 vision.py

职责：取图、检测、反投影、去抖。模块顶层读 `settings.yaml` 的 `DetectClasses` 和 `coco.yaml` 的 `names`，算出 `classes_id`（`bottle`→39，`cup`→41）。

| 函数名 | 作用 | 参数 | 返回 |
| --- | --- | --- | --- |
| `cross_` | 对 `np.cross` 的薄封装，**当前未被使用** | 两个 ndarray | 叉积 |
| `Eye.__init__` | 配 RealSense（`devices[0]` 序列号、深度 z16 + 彩色 bgr8、1280×720@30）、`rs.align` 对齐彩色、取深度内参、加载 YOLO、起 `image_stream` 线程 | 无 | 无 |
| `get_images` | `wait_for_frames` → 对齐 → 保存 `depth_frame`/`color_image`/`depth_intrin` | 无 | 无 |
| `image_stream` | 后台线程主循环：取图 → 若 `obj_detect` 就检测 → `imshow` → 按 `q`/`Esc` 退出并 `pipeline.stop()` | 无 | 无 |
| `close_to_border` | 判断框的 4 个角点是否贴近画面边缘（边距为宽高的 1%） | `obj_border_points`：4 个点 | `True/False` |
| `initialize_obj_coordinate` | 清空指定类别的所有缓存（坐标、边框、均值），实现"每轮重新测" | `item_list`：类名列表 | 无 |
| `yolo_object_detection` | `predict(classes=classes_id, conf=0.6, device='cpu', agnostic_nms=True, retina_masks=True)`；用 mask **下边缘**的中点做像素点，`rs2_deproject_pixel_to_point` 得相机坐标；边缘目标丢弃 | 无 | 无（更新 `obj_property` 等） |
| `update_obj_border` | 边框缓冲（长度 3）补充与均值；与"稳定框"差 >1 像素判为移动并清缓存；标准差 ≤1 且坐标已有初值则判为稳定 | 无 | 无 |
| `update_obj_coordinate_camera_avg` | 坐标缓冲（长度 5）追加并求均值，结果写入 `obj_coordinate_camera_avg` | `obj_name`：类名 | 无 |

去抖机制要理解：一个目标要连续多帧（约 4 帧出均值、约 6 帧后均值才被主程序认为可用）才稳定，CPU 推理慢时一轮可能要好几秒。

### 6.4 utils.py

职责：灵巧手左右侧的设备号映射。

| 函数名 | 作用 | 参数 | 返回 |
| --- | --- | --- | --- |
| `get_device_id` | 查 `HAND_DEVICE_MAP`（`Left`=126，`Right`=127），非法值抛 `ValueError` | `hand_side`：`'Left'` 或 `'Right'` | `int` 设备号 |

### 6.5 settings.yaml 与 coco.yaml

`settings.yaml` 的 21 个键见 3.3 表格，要点复述：几何类参数（位姿、偏移、姿态）单位**米和弧度**；速度是**百分比 1~100**；手指值是 **0~100**；`Model` 是死键；`GrabApple*`/`Apple*`/`CupMouthPositionBias`/`drink_water` 这一整套在当前入口下是死配置（`main.py` 不调用）。

`coco.yaml` 只贡献 `names`，`path/train/val/test/download` 均为 ultralytics 训练用，本子项目不训练、不下载。

## 7. 手眼标定流程（hand_eye_auto_calibration）

先明确结论（代码注释与矩阵方向都指向）：**眼在手上（eye-in-hand）**，相机装在机械臂末端，标定结果是"相机坐标系相对于机械臂末端坐标系"的旋转矩阵 R 与平移 t，最终写进 `settings.yaml` 的 `eye_hand_rotation_matrix` / `eye_hand_translation_vector`。

### 7.1 前置条件

1. 一块 **8×5 内角点**、单格 **0.01925 米** 的棋盘格（`compute_matrix.py` 里 `XX=8, YY=5, L=0.01925` 写死，物理板不符合就直接标定失败）。
2. 棋盘格**固定**在桌面/支架上，标定全程不许移动。
3. 相机装在末端，且机械臂在 `InitialJoint` 附近随机走动时，相机始终能看到整块棋盘格。
4. 机械臂与灵巧手接线正常（脚本会先复位手指）。

### 7.2 一条命令跑完（step1 采图 + step2 求解 + 写回配置）

```powershell
cd D:\text\2ndHandDemo\2ndHandDemo\brainco_bci_rmrevo2\brainco_bci_rmrevo2
python brainco_bci_rmrevo2\hand_eye_auto_calibration\auto_calibration.py
```

与 `main.py` 不同，这个脚本内部全部用 `os.path.dirname(__file__)` 拼绝对路径（`sys.path.append` 也加到代码目录），所以从哪一层目录启动都行，但上面的写法最不容易出错。

脚本内部步骤（对照代码）：

1. `arm_hand_initialization()`：开 Modbus → 手指复位 `[30,100,100,100,100,100]` → `Movej_Cmd(ZeroJoint)` → `Movej_Cmd(InitialJoint)`。
2. 起线程 1 `auto_take_photos()`：只开彩色流 1280×720@30，循环取帧交给 `callback`。
3. 主线程 `create_folder(images)`：**先清空** `images\` 里所有文件（旧的 `1.jpg`…`20.jpg` 与 `poses.txt` 都会被删）。
4. 起线程 2 `move_robot()`：
   - 记下当前位置为基准，`save_photo=True`；
   - 循环 19 次：对 6 个分量各加 `move_range = [0.015, 0.015, 0.015, 0.15, 0.15, 0.15]` 内的**随机**偏移（前三位米、后三位弧度），`Movel_Cmd` 直线运动过去，停 0.2 秒，置 `save_photo=True`，再停 0.2 秒；
   - 最后 `Movej_Cmd(InitialJoint)` 回初始关节。
5. `callback` 里只要 `save_photo` 为真，就做两件事：`arm.Get_Current_Arm_State()[2]` 取当前末端位姿，以逗号拼接**追加**到 `images\poses.txt`；`cv2.imwrite` 存图为 `images\{image_count}.jpg`。因此一共产生 **20 张图（1.jpg…20.jpg）+ 20 行位姿**。
6. 线程 2 `join()` 结束后置 `calibration_end=True`，线程 1 停相机、关窗、退出。
7. 调用 `compute(images目录)` 完成求解，再把结果写回 `../settings.yaml`：
   - `eye_hand_rotation_matrix = rotation_matrix.tolist()`（3×3）；
   - `eye_hand_translation_vector = translation_vector.T.tolist()`（1×3 嵌套）；
   - 用 `yaml.dump` **整份覆盖** `settings.yaml`。

### 7.3 step2 单独看：compute_matrix.py 做了什么

`func(cam_path)` 的流程：

1. 遍历 `{cam_path}\{0..49}.jpg`，存在就读，转灰度，`cv2.findChessboardCorners(gray,(8,5))` 找 8×5 内角点，成功则 `cornerSubPix` 做亚像素精化，同时把物点 `objp`（单位：米，`L=0.01925`）压入 `obj_points`。
2. `N = len(img_points)`；`N==0` 时抛 `RuntimeError: 未在 ... 中找到有效的棋盘格图片，无法进行标定`。
3. `cv2.calibrateCamera` 得到内参 `mtx`、畸变 `dist`、每张图的 `rvecs/tvecs`（标定板在相机坐标系下的位姿），并打印内参与畸变。
4. 调 `save_poses.poses_main(poses.txt)`：读每行 6 个数 → `pose_to_homogeneous_matrix` 转 4×4 → 写 `RobotToolPose.csv`（**会覆盖已有 CSV**）。
5. `np.loadtxt(RobotToolPose.csv)` 后按 `4*i` 切块取 `R_tool`（3×3）与 `t_tool`（3×1），取前 `N` 组。
6. `cv2.calibrateHandEye(R_tool, t_tool, rvecs, tvecs, cv2.CALIB_HAND_EYE_TSAI)` → 返回 R、t，并打印（注意它打印的文案写的是"相机到基座标系的旋转矩阵"，但按 Tsai 方法与调用参数，实际求解的是**相机相对末端**的变换，与 `motion.py` 的用法一致，以代码用法为准）。
7. `compute()` 额外把 R 转成四元数并打印 `qw/qx/qy/qz/x/y/z`，方便肉眼核对。

`compute_matrix.py` **没有 `__main__`**，不能直接运行；`RobotToolPose.csv` 已经存在（4 行 × 80 列 = 20 个矩阵），说明这套数据是标定过的。想只重算不重拍，可以这样临时调用（不改任何文件）：

```powershell
cd D:\text\2ndHandDemo\2ndHandDemo\brainco_bci_rmrevo2\brainco_bci_rmrevo2\brainco_bci_rmrevo2\hand_eye_auto_calibration
python -c "from compute_matrix import compute; compute(r'D:\text\2ndHandDemo\2ndHandDemo\brainco_bci_rmrevo2\brainco_bci_rmrevo2\brainco_bci_rmrevo2\hand_eye_auto_calibration\images')"
```

### 7.4 标定结果填到哪里

自动写入 `D:\text\2ndHandDemo\2ndHandDemo\brainco_bci_rmrevo2\brainco_bci_rmrevo2\brainco_bci_rmrevo2\settings.yaml` 的 `eye_hand_rotation_matrix`（3×3）与 `eye_hand_translation_vector`。之后 `motion.convert_eyeinhand` 直接把这两个值当作"相机→末端"的变换使用。

### 7.5 验证与常见坑

1. 标定完成后先跑 4.1 的 `vision.py` 看坐标，再跑 4.3 的 `main.py`，把机械臂运动速度保持在 10，观察抓取点是否明显偏。
2. `compute_matrix.py` 里 `rvecs/tvecs` 只包含**成功找到棋盘格**的图片，而 `R_tool/t_tool` 是从 CSV 里**按顺序取前 N 个**。若某张图没找到角点，两组数据就会错位，标定结果会悄悄变差而**不报错**。做完标定一定要回头确认"20 张图全都找到了棋盘格"（可以看打印出的 `N` 是否等于 20）。
3. `auto_calibration.py` 的随机位姿是"围绕初始位姿随机偏移"，可能生成直线运动不可达的姿态；`Movel_Cmd` 的返回值全被忽略，失败了也不会有提示，只会少一张图或位姿异常。
4. `create_folder` 会清空 `images\`，历史标定数据不做备份就没了。

## 8. 想改参数 / 换模型 / 换目标怎么办

1. **只改抓取效果**：只动 `settings.yaml` 的 `*PositionBias`（米级微调，一次改 0.005~0.01）、`*ArmOrientation`（弧度）和 `*FingerData`。改完重跑 `main.py`，不要动代码。
2. **改速度**：`ArmVelocity`（1~100，新手建议 5~10）。注意 `pour_water` 里倾倒用 `Joint_Step_Cmd(..., v=20)`、标定脚本里 `move_velocity = 10` 都是**写死在代码里**的，改配置不影响它们。
3. **换识别目标**：改 `DetectClasses`，但值必须是 `coco.yaml` 里的类名（如 `apple`、`bowl`、`wine glass`）。而且 `main.py` 的动作只处理 `bottle` 和 `cup`，把它们从列表里去掉会在 `pour_water` 里抛 `KeyError`；想换成"拿苹果"必须改 `main.py` 的最后两行去调用 `robot.arm_hand.eat_apple()`。
4. **换模型**：路径 `model_name = 'yolo26l-seg'` 写死在 `vision.py` 第 73 行，模型名和目录都不可配置。要么把新权重命名成 `yolo26l-seg.pt` 覆盖旧文件，要么改这一行代码。新模型**类别下标必须与 `coco.yaml` 一致**，否则 `classes_id`（39/41）会指到别的类。
5. **改用 GPU 推理**：`yolo_object_detection` 里 `device='cpu'` 写死，改 `'cuda:0'` 或 `0` 可显著提速（本机 torch 是 cu128 版本，具备条件）。
6. **改置信度**：`conf=0.6` 写在 `vision.py` 的 `predict` 调用里，不是配置项。
7. **改标定张数**：`auto_calibration.py` 里 `range(20 - 1)` 与 `move_range` 是硬编码；`compute_matrix.py` 里 `range(0, 50)` 是图片搜索上限，改张数要同时看这两处。

## 9. 常见报错与解决

| 报错 | 原因 | 解决 |
| --- | --- | --- |
| `FileNotFoundError: ... 'brainco_bci_rmrevo2\settings.yaml'` | 跑的是**旧版本代码**（旧版硬编码了相对路径）；当前版本已改为按 `__file__` 定位 | 确认 `vision.py` 第 15 行是 `os.path.join(BASE_DIR, 'settings.yaml')`；若是旧代码，更新后再跑 |
| `FileNotFoundError` 指向 `...model\yolo\yolo26l-seg.pt` | 模型缺失或放错层（中间层也有个空的 `model\yolo`） | 放到代码目录的 `model\yolo\` 下，大小约 63.7 MB |
| `ModuleNotFoundError: No module named 'pyrealsense2'` | 依赖未装 | `pip install -r requirements.txt`；RealSense 还需要 USB3 口 |
| `RuntimeError: No device connected` / `IndexError: list index out of range`（`rs.context().devices[0]`） | 相机没插、被别的程序占用、或接了多台 | 只接一台相机，关掉 RealSense Viewer 等占用程序，换 USB3 口 |
| `ValueError: Invalid HandSide: xxx ...` | `settings.yaml` 的 `HandSide` 不是 `Left`/`Right` | 改成 `Right` 或 `Left` |
| 机械臂连不上：SDK 打印连接失败、`nSocket` 无效、之后所有指令超时 | IP 不对 / 网段不对 / 防火墙 | `ping 192.168.1.18` 先确认通；核对 `RoboticArmIP`；机械臂默认端口 8080 |
| 程序长时间停在"识别"不动，窗口有画面 | 某类物体一直拿不到稳定坐标（贴边被 `close_to_border` 丢弃、太远、被遮挡、桌子太反光） | 把物体放画面中间、距离 0.3~0.6 米；确认 `DetectClasses` 与场景一致；必要时降低 `conf` |
| 窗口按了 `q` 后程序不再往下走 | `q` 会 `pipeline.stop()`，但主循环仍在等坐标 | 直接 `Ctrl+C` 结束，重新运行；正常退出请用 `Ctrl+C` |
| `RuntimeError: 未在 ...\images 中找到有效的棋盘格图片，无法进行标定` | 棋盘格内角点数不是 8×5、图案不通视、光线太暗 | 换符合 `XX=8, YY=5, L=0.01925` 的板子，保证 20 张图都能完整拍到 |
| `cv2.error: (-215:Assertion failed) ... calibrateHandEye` | 有效图片少于 2 组（`N` 太小） | 重新采集；确认 `N` 接近 20 |
| `ValueError: could not convert string to float: ''`（`save_poses.poses_main`） | `poses.txt` 有空行、行尾逗号或中文标点 | 删掉空行；`poses.txt` 每行必须是 6 个英文逗号分隔的数字 |
| `KeyError: 'xxx'` 出现在 `motion.py` import 阶段 | `settings.yaml` 缺少被读取的键 | 对照 3.3 表格补齐 21 个键 |
| `KeyError: 'bottle'` / `'cup'` 出现在 `pour_water` | `DetectClasses` 里少了动作需要的类 | 保留 `bottle` 和 `cup`，或改 `main.py` 调用对应动作 |
| 旧版 ultralytics 加载模型时报 `KeyError`/`UnpicklingError`/`AttributeError` | `yolo26l-seg.pt` 是新版权重，老 ultralytics 不认识 | 升级：`pip install -U ultralytics`；本机 8.4.42 + torch 2.7.0 已验证可加载 |
| `ModuleNotFoundError: No module named 'cognition'` | 目录里有 `__pycache__\cognition.cpython-310.pyc` 但源码已不存在（当前 `main.py` 不 import 它） | 现有代码不受影响；如需该模块，向作者索取 `cognition.py` |
| 完全没有 BCI / 脑机接口相关代码 | 全项目搜索 `eeg`、`bci`、`brainco` 只命中文件夹名和相对路径；没有任何脑电设备 SDK、串口或数据解析代码 | 脑机部分**代码中未体现，需要向作者确认**（目录名 `brainco_bci` 目前只对应 BrainCo 灵巧手的 `HandSide` 设备号） |

## 10. 安全提示

视觉自动抓取比手动示教**风险更高**：机械臂的目标点由检测结果实时决定，识别错一次就可能撞桌子、撞杯子或空抓。

1. **先把速度降到最低**：`ArmVelocity` 用 5~10。SDK 里 1 是 1% 速度，别用默认的大值试新场景。
2. **先空跑**：第一次一定先只跑 4.1 的 `vision.py` 验证坐标，再跑 4.3；桌面上先只放一个瓶子，不放杯子，观察接近点是否正确。
3. **手不离急停**：全程手放在示教器急停或断电开关上，出现异常立即按。程序本身**没有任何急停逻辑**，只有 `Ctrl+C`。
4. **人不要待在视野和臂活动区**：开机一瞬间机械臂就会运动到 `RecognizeObjPose`（`main.py` 里 `robot_init()`），启动前先确认周围无人、无障碍。
5. **倾倒动作幅度大**：`pour_water` 把腕关节 6 一次步进 -100°，并停留 4 秒；第一次试请把杯子换成空杯或干脆取下，避免热水/重物泼溅。
6. **标定时要盯住**：`auto_calibration.py` 会让机械臂随机走动 19 次（姿态分量最大 ±0.15 弧度），且不检查每条指令是否成功，可能走到不可达或贴障碍的位置。第一次标定建议把速度降到 5 并清空周围。
7. **改代码前备份 `settings.yaml`**：标定脚本用 `yaml.dump` 覆盖整份文件，键顺序和注释都会变；跑完请打开文件核对关键键是否还在。

> 返回目录：[README.md](README.md)
