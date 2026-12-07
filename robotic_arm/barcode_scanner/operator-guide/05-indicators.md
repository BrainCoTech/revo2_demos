# indicator_gestures.py 操作手册

> `indicator_gestures.py` 让机械臂带灵巧手循环播放一组「指示/点按」动作：手指姿势和手臂位置交替变化，用 `time.sleep` 控制节奏。适合新手第一次验证「臂 + 手」能不能一起动，接线正常的话 5 分钟能跑起来。

## 1. 这个脚本能做什么

- 自动识别左臂（`192.168.1.18`）或右臂（`192.168.1.19`）。
- 循环执行 15 个步骤：手指摆姿势 → 手臂移到指示位 → 再摆手指 → 停留 → 换位 → 停留 …… 最后回到起始位姿。
- **死循环播放**：`while True` 里不断重复，只有 `Ctrl+C` 或关掉窗口才会停。
- 用到 `settings.yaml` 里的 5 个位姿键：`led2`、`led3`、`led4`、`led5`、`led0`。

## 2. 运行前准备

### 2.1 硬件准备

1. RM65 机械臂上电，控制柜/示教器已启动。
2. 灵巧手装在末端法兰上，末端 RS485 线插好，手部供电正常。
3. 网线直连，电脑与机械臂同网段（`192.168.1.x`），能 ping 通。
4. 机械臂前方留出足够空间：`led2`、`led3`、`led4`、`led5`、`led0` 五个位姿来回跑，路径上不能有障碍物。
5. 手边能随手断电，或示教器急停按钮在手边。

### 2.2 软件准备

1. 确认 Python 版本：

```powershell
python --version
```

2. 安装依赖（只需一次）：

```powershell
python -m pip install -r requirements.txt
```

### 2.3 文件准备

必须同时存在：

1. `robotic_arm/barcode_scanner\indicator_gestures.py`
2. `robotic_arm/barcode_scanner\motion.py`
3. `robotic_arm/barcode_scanner\settings.yaml`（要有 `led2`、`led3`、`led4`、`led5`、`led0` 五个键）
4. `robotic_arm/barcode_scanner\robotic_arm_package\` 目录（SDK，不要改）

注意：`settings.yaml` 里还有一个 `led` 键，本脚本并不使用它（只在 `motion.py` 里有 `led()` 方法）；真正被调用的是 `led0` 和 `led2`~`led5`。

## 3. 运行步骤

1. 进入代码目录：

```powershell
cd robotic_arm/barcode_scanner
```

2. 先探一下机械臂是否在线（可选）：

```powershell
ping 192.168.1.18
```

3. 运行：

```powershell
python indicator_gestures.py
```

4. 正常情况下控制台会打印：

```
成功加载配置文件: ./settings.yaml
尝试检测机械臂类型...
左臂IP: 192.168.1.18
右臂IP: 192.168.1.19
成功连接到机械臂: 192.168.1.18
检测到左臂
最终确定的机械臂类型: left
左臂初始化完成
执行left臂LED控制
```

（`执行left臂LED控制` 里的 `left` 是小写英文，属于正常输出。）

5. 之后每跑完一轮会隔 1 秒自动再来一轮，一直重复。想停就按 `Ctrl+C`（注意第 9 节的说明）。

## 4. 运行中如何交互

| 交互点 | 说明 |
| --- | --- |
| 无 `input()` | 这个脚本**全程不需要按键**，不像 `water.py` 有等待确认的检查点 |
| `Ctrl+C` | 中断循环并退出脚本；机械臂停在当前位置、手指保持当前姿势，不会自动复位 |
| 关闭窗口 | 效果同上，但可能来不及看到报错信息 |

因为不需要人工确认，第一次跑时请务必先把手放在断电开关上，别只看屏幕。

## 5. 动作流程拆解

`led()` 一轮的完整顺序（讲的就是 `indicator_gestures.py` 第 109~123 行）：

| 步 | 代码 | 机械臂/手实际做什么 | 位姿键 / 速度 |
| --- | --- | --- | --- |
| 1 | `hand.finger_led1()` | 手指 `[0, 90, 0, 0, 0, 0]`，只有食指压下（像用食指去指点） | 无位姿 |
| 2 | `hand.led2()` | 移到 `led2` 位姿 | `led2`，左 v=25 / 右 v=20 |
| 3 | `hand.finger_led2()` | 手指 `[40, 80, 40, 40, 40, 30]`，半握 | 无位姿 |
| 4 | `time.sleep(1)` | 停 1 秒 | — |
| 5 | `hand.led3()` | 移到 `led3` 位姿 | `led3`，v=25 / 20 |
| 6 | `hand.finger_led3()` | 手指 `[80, 80, 90, 90, 90, 90]`，接近全握 | 无位姿 |
| 7 | `time.sleep(1)` | 停 1 秒 | — |
| 8 | `hand.led4()` | 移到 `led4` 位姿 | `led4`，v=25 / 20 |
| 9 | `time.sleep(4)` | 停 4 秒（最长的一次停留） | — |
| 10 | `hand.led3()` | 回到 `led3` 位姿 | `led3`，v=25 / 20 |
| 11 | `hand.finger_led1()` | 手指回到 `[0, 90, 0, 0, 0, 0]`（食指指点） | 无位姿 |
| 12 | `time.sleep(1)` | 停 1 秒 | — |
| 13 | `hand.led5()` | 移到 `led5` 位姿 | `led5`，v=25 / 20 |
| 14 | `hand.led0()` | 移到 `led0` 位姿，一轮结束 | `led0`，左 v=25 / 右 **v=30** |
| 15 | `time.sleep(4)` | 停 4 秒 | — |

一轮结束后 `indicator_gestures.py` 的入口处还有 `time.sleep(1)`，然后 `while True` 重新从第 1 步开始。

补充说明：

- 位姿键 `led`（坐标为 `[-0.294, -0.003, 0.049, 2.405, 1.455, 0.709]`）在 `motion.py` 里虽然有对应方法 `led()`，但 `indicator_gestures.py` **没有调用**它，改这个键不会影响视觉效果。
- 全部 5 个位姿的左右臂用的是同一套坐标，**只有速度不同**：左臂 25（`led0` 也是 25），右臂 20（`led0` 是 30）。

## 6. 函数逐个说明

### 6.1 `indicator_gestures.py` 中 `Robot` 类的方法

| 函数名 | 作用 | 参数 | 新手注意点 |
| --- | --- | --- | --- |
| `__init__` | 建对象时加载配置 + 初始化机械臂 | 无 | 一运行就尝试连臂 |
| `load_settings` | 按脚本位置读取同目录的 `settings.yaml` | 无 | 读取失败时检查文件是否存在、YAML 是否有效 |
| `test_arm_connection` | `requests.get("http://{ip}/", timeout=2)`，状态码 200 判定在线 | `ip_address` | 超时 2 秒，网络慢会误判 |
| `detect_arm_type` | 先左后右探测，返回 `'left'` / `'right'` | 无 | 都不通时返回 `None`，程序会静默按右臂走 |
| `robot_init` | 按检测结果创建对应的 `ArmHand` | 无 | 初始化失败会报告错误，不中止 |
| `led` | 组织一轮 15 步动作（见第 5 节） | 无 | 里面 3 个 `time.sleep` 是节奏的来源，删了动作会连着快跑 |

### 6.2 `motion.py` 中被本脚本调用的 `ArmHand` 方法

| 函数名 | 作用 | 参数 | 新手注意点 |
| --- | --- | --- | --- |
| `ArmHand('Left')` / `ArmHand('Right')` | 连臂 + 打开 Modbus（端口 1、波特率 460800）+ 寄存器 901 使能手 | `hand_side` | 左右臂的 Modbus 设备地址在代码里都是 127 |
| `finger_led1` | 手指 `[0, 90, 0, 0, 0, 0]` | 无 | 食指压下、其余张开，用于「指点」造型 |
| `finger_led2` | 手指 `[40, 80, 40, 40, 40, 30]` | 无 | 半握，手指只动一半，注意别卡到东西 |
| `finger_led3` | 手指 `[80, 80, 90, 90, 90, 90]` | 无 | 接近全握，最后一步最紧 |
| `led2` / `led3` / `led4` / `led5` | 分别到 `led2` / `led3` / `led4` / `led5` 位姿 | 无 | 速度写死在方法内，要改速度得改 `motion.py` |
| `led0` | 到 `led0` 位姿 | 无 | 唯一一个右臂速度（30）和左臂不同（25）的方法 |
| `finger_control` | 上面三个 `finger_led*` 最终都调它，一次写 6 个手指百分比 | `finger_data`：6 个 0~100 | 长度不是 6 会抛 `ValueError("finger_data 必须包含6个值")` |

## 7. 想改动作/调参数怎么办

1. **改停留节奏**：改 `indicator_gestures.py` 里的 `time.sleep(1)`、`time.sleep(4)`。三个 1 秒 + 两个 4 秒 = 一轮 11 秒（不含运动时间）。想让演示更慢就把数字调大。
2. **改一轮结束的间隔**：`indicator_gestures.py` 末尾入口处的 `time.sleep(1)` 控制两轮之间的间隔。
3. **只跑一轮**：把 `indicator_gestures.py` 里 `while True:` 改成 `for _ in range(1):`，或直接把 `while True:` 和下面的 `time.sleep(1)` 去掉。
4. **改位姿（手臂到哪）**：改 `settings.yaml` 里 `led2`、`led3`、`led4`、`led5`、`led0` 下面的 6 个数，顺序 `[x, y, z, rx, ry, rz]`，位置单位米、姿态单位弧度。
5. **改速度**：只能改 `motion.py` 中 `def led2` / `led3` / `led4` / `led5` / `led0` 里的 `v=25` 或 `v=20`（1~100，越小越慢）。
6. **改手指姿势**：改 `motion.py` 中 `finger_led1` / `finger_led2` / `finger_led3` 里的 6 个数，0=张开、100=闭合。
7. **调整顺序或增删步骤**：直接改 `indicator_gestures.py` 的 `led()` 里的调用顺序，注意每个动作之间加上需要的 `time.sleep`。

## 8. 常见报错与解决

| 报错 / 现象 | 原因 | 解决 |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'yaml'` / `'requests'` | 依赖没装 | `python -m pip install -r requirements.txt` |
| `ModuleNotFoundError: No module named 'robotic_arm_package'` | 不在代码目录运行 | `cd robotic_arm/barcode_scanner` 后再运行 |
| `KeyError: 'led5'` 或 `'led0'` | `settings.yaml` 缺键 | 补上键名和 6 个数字 |
| `TypeError: 'NoneType' object is not subscriptable` | 某个 `led*` 键的值是空的 | 补齐 6 个数字 |
| `yaml.scanner.ScannerError` | yaml 缩进/冒号写错 | 两个空格缩进，`- ` 后有空格 |
| 打印「无法连接到 192.168.1.19」 | 网络不通或 IP 与 `settings.yaml` 不一致 | `ping` 确认，必要时改 yaml 里的 IP |
| 打印「最终确定的机械臂类型: None」 | 两台臂都不通，但程序仍按右臂初始化 | 先修网络，别在这种状态操作 |
| 动作一直重复停不下来 | 设计如此（`while True`） | `Ctrl+C` 退出 |
| 手完全不动，臂在动 | Modbus/灵巧手供电问题 | 查末端 RS485 线和手部电源 |
| 臂不动，日志里 `Movel_Cmd:` 后面是非 0 数字 | 位姿不可达或超出工作空间 | 检查该位姿坐标，或先手动把臂摆近一点 |

## 9. 安全提示

1. **没有自动急停**：`Ctrl+C` 只是让脚本退出，机械臂会停在当前位置，手指保持当前闭合状态，不会松手、不会回原点。
2. 脚本是死循环且不需要按键确认，**一旦跑起来就会一直动**，不要让它无人看管。
3. 五个 LED 位姿来回路过同一片空间，跑之前把这片空间彻底清空。
4. 手指从半握到接近全握（步 3 → 步 6）会夹紧，末端附近不要放东西，也不要伸手。
5. 第一次运行时站在侧面而不是正面，与机械臂保持一臂以上距离，手边能立即断电。
6. 发现动作方向、幅度不对，先按急停/断电，再回来查 `settings.yaml` 里的坐标。
7. 长时间演示时注意机械臂电机温度，必要时停机休息。

> 返回目录：[README.md](README.md)
