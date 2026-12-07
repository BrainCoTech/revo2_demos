# 07 - motion.py 核心库说明

## 1. 这个文件是什么

`motion.py` 是整个项目的“控制层”。它把官方 SDK 的机械臂对象和灵巧手的 Modbus 指令打包成一个类 `ArmHand`，其他脚本只要 `from motion import ArmHand`，就能一句代码让机械臂动、让手指开合。

文件位置：

```text
robotic_arm/barcode_scanner\motion.py
```

实测规模：420 行，类 `ArmHand` 内共 60 个 `def`，去掉重名后是 56 个方法（`write2` 定义了 2 次、`write3` 定义了 2 次、`write4` 定义了 3 次，后面的定义覆盖前面的）。

## 2. 被谁使用

| 调用者 | 用法 |
| --- | --- |
| `paper.py` | `self.right_arm_hand = ArmHand('Right')` |
| `scan_barcode.py` | 左右各建一个：`ArmHand('Left')`、`ArmHand('Right')` |
| `water.py` | 同上，左右各一个 |
| `indicator_gestures.py` | 同上，左右各一个 |
| `gesture.py` | 同上，左右各一个 |

也就是说：`motion.py` 只要改错一个字符，上面 5 个脚本全部起不来。改它之前先备份。

## 3. 模块导入时发生了什么

`motion.py` 在最外层（还没进类之前）就把配置读完了：

```python
SETTINGS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'settings.yaml')
with open(SETTINGS_PATH, 'r', encoding='utf-8') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)
```

- 路径以 `motion.py` 自身位置为基准，所以在任意目录运行都能找到 `settings.yaml`。
- 之后一排 `settings_config['xxx']` 把 yaml 键读成全局变量。**只要有一个键不存在，`import motion` 当场抛 `KeyError`**，程序连机械臂都连不上。
- 文件里用了 `time.sleep()` 却没写 `import time`，是 `from robotic_arm_package.robotic_arm import *` 把 SDK 的 `time` 一起带进来了，能跑，不要误删。

键名与变量名的对应：

| yaml 键 | Python 变量 | 说明 |
| --- | --- | --- |
| `LeftHandSide` | `LeftHandSide` | 当前值 `Left` |
| `RightHandSide` | `RightHandSide` | 当前值 `Right` |
| `RoboticLeftArmIP` | `RoboticLeftArmIP` | 左臂 IP |
| `RoboticRightArmIP` | `RoboticRightArmIP` | 右臂 IP |
| `ArmVelocity` | `ArmVelocity` | 当前值 40 |
| `scan_barcode2`、`scan_barcode3`、`scan_barcode4` | `scan_barcodeLeft2`、`scan_barcodeLeft3`、`scan_barcodeLeft4` | 键名和变量名不一样，注意 |
| `scan_barcodeR2`、`scan_barcodeR3`、`scan_barcodeR4` | `scan_barcodeRight2`、`scan_barcodeRight3`、`scan_barcodeRight4` | 键名带 `R`，变量名是 `Right` |

其余位姿键（`paper1Right`、`water`、`led`、`write1` 等）键名与变量名完全一致。

## 4. 初始化流程：`ArmHand(hand_side)`

参数只有一个，就是 `'Left'` 或 `'Right'`（字符串，必须与 yaml 里的 `LeftHandSide` / `RightHandSide` 完全一致，大小写不能错）。

| 步骤 | 代码 | 作用 |
| --- | --- | --- |
| 1 | `self.arm = Arm(RM65, RoboticLeftArmIP)` | 调用官方 SDK，做 API 初始化并通过 8080 端口连接机械臂（`RM65 = 65`） |
| 2 | `self.arm.Close_Modbus_Mode(port=1, block=True)` | 先关闭末端 RS485 口已有的 Modbus 模式，避免上电残留状态导致配置失败 |
| 3 | `self.arm.Set_Modbus_Mode(port=1, baudrate=460800, timeout=20, block=True)` | 把末端接口板 RS485 口配成 Modbus RTU 从站，波特率 460800，超时 20（单位是百毫秒，即 2 秒） |
| 4 | `self.arm.Write_Single_Register(port=1, address=901, data=1, device=127, block=True)` | 向手部（设备地址 127）的 901 号寄存器写 1，让手部进入可控状态。沿用厂商示例，不要随意改地址 |

四个步骤全部是 `block=True`，即阻塞等待控制器返回结果。任何一步返回错误码，代码本身不会抛异常也不会打印提示，只是继续往下走，后面动手指时才会觉得“没反应”，所以第一次上手要留意终端里 SDK 打的 `logger_` 日志。构造函数里**没有**显式清错动作；如果机械臂上电带着历史报警，需要先在官方工具或自行调用 SDK 的 `Clear_System_Err(block=True)` 处理（本项目未调用）。

`self.device` 固定为 127，`self.hand_side` 记下自己是左臂还是右臂，后面所有分支判断都靠它。

## 5. 完整方法清单

### 5.1 位姿动作（调用 `arm.Movel_Cmd`，笛卡尔直线运动）

| 方法 | 用途 | 读取的 settings 键 | 速度 v |
| --- | --- | --- | --- |
| `move_paper1` | 去抓第 1 张纸的位置 | 左臂 `MiddlePoseLeft`；右臂 `paper1Right` | `ArmVelocity`（40） |
| `move_paper2` | 去抓第 2 张纸的位置 | 左臂 `MiddlePoseLeft`；右臂 `paper2Right` | `ArmVelocity`（40） |
| `move_paper3` | 去抓第 3 张纸的位置 | 左臂 `MiddlePoseLeft`；右臂 `paper3Right` | `ArmVelocity`（40） |
| `move_paper4` | 去抓第 4 张纸的位置 | 左臂 `MiddlePoseLeft`；右臂 `paper4Right` | `ArmVelocity`（40） |
| `scan_barcode2` | 扫描工位第 2 点 | 左臂 `scan_barcode2`；右臂 `scan_barcodeR2` | 左 25 / 右 30 |
| `scan_barcode3` | 扫描工位第 3 点 | 左臂 `scan_barcode3`；右臂 `scan_barcodeR3` | 左 25 / 右 30 |
| `scan_barcode4` | 扫描工位第 4 点 | 左臂 `scan_barcode4`；右臂 `scan_barcodeR4` | 左 25 / 右 30 |
| `water` | 接水第 1 点 | `water`（左右同一个键） | 左 25 / 右 20 |
| `water1` | 接水第 2 点 | `water1` | 左 25 / 右 20 |
| `water2` | 接水第 3 点 | `water2` | 左 25 / 右 20 |
| `water3` | 接水第 4 点 | `water3` | 左 25 / 右 20 |
| `led0` | LED 工序起始点 | `led0` | 左 25 / 右 30 |
| `led` | LED 工序主位置 | `led` | 左 25 / 右 10 |
| `led2` | LED 第 2 点 | `led2` | 左 25 / 右 20 |
| `led3` | LED 第 3 点 | `led3` | 左 25 / 右 20 |
| `led4` | LED 第 4 点 | `led4` | 左 25 / 右 20 |
| `led5` | LED 第 5 点 | `led5` | 左 25 / 右 20 |
| `gesture1` | 手势动作位姿 1 | `gesture1` | 60 |
| `gesture2` | 手势动作位姿 2 | `gesture2` | 60 |

注意事项：

- 左臂调用 `move_paper1`～`move_paper4` 时，4 个方法动作完全一样，都是回到 `MiddlePoseLeft`。左臂实际上不参与抓纸，别以为代码错了。
- `gesture1`、`gesture2` 里只有 `if self.hand_side == RightHandSide` 一个分支，**左臂调用不会有任何动作，也不会报错**，属于静默返回；`Movel_Cmd` 的 `r=0`、`trajectory_connect=0`、`block=True` 全部固定，意思是：不交融、立即规划、等走到位再返回。

### 5.2 写字动作（调用 `arm.Movel_Cmd`，只对左臂生效）

| 方法 | 用途 | 读取的 settings 键 | 速度 v |
| --- | --- | --- | --- |
| `write` | 写字基准点 | `write` | `ArmVelocity`（40） |
| `write1` | 写字点 1 | `write1` | `ArmVelocity`（40） |
| `write2` | 写字点 2 | `write2` | `ArmVelocity`（40） |
| `write3` | 写字点 3 | `write3` | `ArmVelocity`（40） |
| `write4` | 写字点 4 | `write4` | `ArmVelocity`（40） |
| `write5` | 写字点 5 | `write5` | `ArmVelocity`（40） |
| `write6` | 写字点 6 | `write6` | `ArmVelocity`（40） |
| `write7` | 写字点 7 | `write7` | `ArmVelocity`（40） |
| `write8` | 写字点 8 | `write8` | `ArmVelocity`（40） |

注意事项：

- 9 个写字方法都只写了左臂分支，右臂调用等于什么也没做。
- `write8` 在 `settings.yaml` 里目前是**空值**（后面没有 6 个数），读出来是 `None`。这时调用 `move_to_writing_waypoint(8)` 会在 SDK 内部执行 `pose[:3]` 时抛 `TypeError: 'NoneType' object is not subscriptable`。要写得先按第 08 篇的说明把位姿补上。
- 写字轨迹靠一串相邻位姿点连成，点位密度决定笔迹平滑度，速度统一 40。

### 5.3 手指动作（内部都调用 `finger_control`）

| 方法 | 含义 | 写入的 6 个百分比（调用时传入的顺序） |
| --- | --- | --- |
| `set_release_pose` | 松球（左右臂同一套值） | `[1, 100, 1, 1, 1, 1]` |
| `finger_scan_barcode` | 扫描姿态 | `[60, 80, 10, 90, 90, 90]` |
| `finger_scan_barcode1` | 扫描姿态（食指收起） | `[60, 80, 80, 90, 90, 90]` |
| `finger_close` | 全部闭合 | `[100, 100, 100, 100, 100, 100]` |
| `finger_reset` | 全部张开 | `[0, 0, 0, 0, 0, 0]` |
| `finger_ball` | 握球 | `[100, 100, 100, 100, 100, 100]` |
| `finger_water` | 接水握杯 | `[100, 100, 100, 100, 100, 100]` |
| `finger_water2` | 单指压 | `[0, 100, 0, 0, 0, 0]` |
| `finger_led1` | 单指 | `[0, 90, 0, 0, 0, 0]` |
| `finger_led2` | 三指微曲 | `[40, 80, 40, 40, 40, 30]` |
| `finger_led3` | 四指弯曲 | `[80, 80, 90, 90, 90, 90]` |
| `finger_paper` | 捏纸 | `[100, 100, 100, 0, 0, 0]` |
| `finger_pen` | 握笔 | `[0, 90, 100, 100, 100, 100]` |
| `finger_pen1` | 握笔（拇指内收） | `[100, 90, 100, 100, 100, 100]` |
| `finger_gesture1` | 单指点 | `[40, 0, 0, 100, 100, 100]` |
| `finger_gesture2` | 内收式 | `[100, 0, 0, 0, 100, 100]` |
| `finger_gesture3` | 两指夹 | `[0, 50, 0, 0, 100, 100]` |
| `finger_gesture4` | 两指捏（两段：先 `[0,90,0,0,0,0]`，停 0.5 秒，再 `[60,90,60,0,0,0]`） | 见左 |
| `finger_gesture5` | 鼠标手势 | `[0, 45, 20, 0, 20, 100]` |
| `finger_gesture6` | 兔子头 | `[100, 80, 0, 100, 100, 0]` |
| `finger_gesture7` | 三指捏 | `[63, 100, 56, 68, 0, 0]` |
| `finger_gesture8` | 托夹式 | `[100, 100, 0, 0, 0, 0]` |
| `finger_gesture9` | 食指弹（四段，间隔 1/1/0.5 秒） | `[0,100,100,0,0,0]` → `[100,100,100,0,0,0]` → `[100,100,0,0,0,0]` → `[0,100,0,0,0,0]` |
| `finger_gesture10` | 中指弹（四段，间隔 1/1/0.5 秒） | `[0,100,0,100,0,0]` → `[100,100,0,100,0,0]` → `[100,100,0,0,0,0]` → `[0,100,0,0,0,0]` |
| `finger_gesture11` | 弯钩 9 | `[80, 0, 50, 100, 100, 100]` |
| `finger_gesture12` | 数字 666 | `[20, 0, 100, 100, 100, 0]` |

26 个手指方法都不读 `settings.yaml`，数值直接写死在代码里。想改手势只能改代码或按第 08 篇新增键再改代码引用。

### 5.4 内部工具

`__init__(hand_side)`：选择左右臂、连接、配 Modbus、给手部写 901，见第 4 节。
`finger_control(finger_data)`：唯一真正下发手指指令的函数，见第 6 节。

## 6. `finger_control` 的寄存器打包原理

### 6.1 为什么 6 个值只写 3 个寄存器

手部控制板按 Modbus 寄存器寻址，**1 个寄存器 = 2 个字节**。6 个手指百分比，每指只用 1 个字节（0～100 够用），总共 6 字节，正好塞进 3 个寄存器：

```text
寄存器 1070  →  字节 0（拇指根） | 字节 1（拇指尖）
寄存器 1071  →  字节 2（食指）   | 字节 3（中指）
寄存器 1072  →  字节 4（无名指） | 字节 5（小指）
```

所以代码是 `address=1070`、`num=3`、`single_data=adjusted_data`（6 个元素的列表）。SDK 内部会算 `num * 2 = 6` 个字节，长度能对上；如果只给 3 个数，反而会越界报错。

### 6.2 先做顺序重排

传进来的 6 个数和真正写下去的顺序不一样，代码里先重排一次：

| 写入位置 | 实际字节含义 | 取自入参下标 |
| --- | --- | --- |
| `adjusted_data[0]` | 拇指根 | `finger_data[1]` |
| `adjusted_data[1]` | 拇指尖 | `finger_data[0]` |
| `adjusted_data[2]` | 食指 | `finger_data[3]` |
| `adjusted_data[3]` | 中指 | `finger_data[2]` |
| `adjusted_data[4]` | 无名指 | `finger_data[5]` |
| `adjusted_data[5]` | 小指 | `finger_data[4]` |

这个“两两互换”是硬件接线与文档顺序不一致导致的历史遗留。**你看到的入参顺序仍然是文档注释里的顺序**：`[拇指根, 拇指尖, 食指, 中指, 无名指, 小指]`。

### 6.3 数值换算示例

调用 `finger_led1()`，内部是 `finger_data = [0, 90, 0, 0, 0, 0]`：

1. 校验通过（6 个元素、都在 0～100 之间），重排成 `adjusted_data = [90, 0, 0, 0, 0, 0]`。
2. 打包写寄存器：

| 寄存器 | 两个字节 | 含义 |
| --- | --- | --- |
| 1070 | 90、0 | 拇指根 = 90（接近闭合） |
| 1071 | 0、0 | 拇指尖 = 0，食指 = 0（张开） |
| 1072 | 0、0 | 中指、无名指 = 0（张开） |

4. `time.sleep(0.1)` 等手指动作执行完。

语义约定：**0 = 完全张开，100 = 完全闭合**。`finger_close()` 全 100，`finger_reset()` 全 0，可以拿来做方向自检。

### 6.4 两道校验

`finger_control` 开头会检查：元素不是 6 个，抛 `ValueError("finger_data 必须包含6个值")`；任一值不在 0～100，抛 `ValueError(f"手指 {i} 的百分比值超出范围 (0-100): {percent}")`。不通过就直接返回，不会下发指令，自己写新手势时先过这一关。

## 7. 左右臂分支怎么写

`motion.py` 里几乎每个方法都是同一个套路：

```python
def water(self):
    if self.hand_side == LeftHandSide:
        self.arm.Movel_Cmd(pose=water, v=25, r=0, trajectory_connect=0, block=True)
    elif self.hand_side == RightHandSide:
        self.arm.Movel_Cmd(pose=water, v=20, r=0, trajectory_connect=0, block=True)
```

含义：

1. `self.hand_side` 是构造时记下的字符串（`'Left'` 或 `'Right'`）。
2. 两个分支可以读**不同的 settings 键**（例如 `move_paper1` 左臂读 `MiddlePoseLeft`、右臂读 `paper1Right`），也可以读**同一个键但用不同速度**（例如 `water`）。
3. 分支不是 `else` 而是 `elif`：如果 `hand_side` 既不是 `Left` 也不是 `Right`（比如传了 `'left'` 小写），整个方法什么也不做，也不报错。这是排查“调用没反应”时最容易忽略的一条。加新动作时**两个分支都要写**，漏一个就会出现“一边能动、一边不动”。

## 8. 新手最常踩的 3 个坑

### 坑 1：位姿是 `None`，一动就崩

现象：调用 `move_to_writing_waypoint(8)` 时报 `TypeError: 'NoneType' object is not subscriptable`，报错栈落在 `robotic_arm.py` 的 `Movel_Cmd` 里（`po1.position = Pos(*pose[:3])`）。

原因：`settings.yaml` 里 `write8:` 后面是空的，读出来是 `None`，SDK 拿 `None` 去切片就崩了。

处理：

1. 打开 `robotic_arm/barcode_scanner\settings.yaml`，给 `write8` 补 6 个数（格式见第 08 篇），补完先跑第 08 篇的自检命令确认 `None` 消失。
2. 如果某个键整行被删了，报的会是 `KeyError`，发生在 `import motion` 那一刻——这类错误和“位姿为空”是两回事。

### 坑 2：连接失败，程序卡住或动作全无

现象：程序能跑，但机械臂不动；或者构造 `ArmHand` 时长时间没反应。

排查顺序：

1. 网线是否插好，电脑网段是否和机械臂同段（当前配置 `192.168.1.18` / `192.168.1.19`）。
2. 用 ping 确认通不通：

```powershell
ping 192.168.1.18
```

3. 检查 IP 有没有写错位置：左臂必须是 `RoboticLeftArmIP`，右臂必须是 `RoboticRightArmIP`；SDK 连接用的是 8080 端口，防火墙或 VPN 抢占网卡会导致连不上，先关掉 VPN 再试。
4. 如果只有手指不动、机械臂能动，问题在 Modbus 这一段：确认末端接口板已上电、手部设备地址确实为 127、波特率 460800 与手部一致。
5. 报错码不会自动打印给人看，看终端里 SDK 的 `logger_` 输出（`Set_Modbus_Mode`、`Write_Registers` 后面跟的数字，0 才是成功）。

### 坑 3：手指方向反了

现象：想让它张开，它反而闭合；或者某个手指的动作和预期相反。

处理顺序：

1. 先跑自检：`finger_reset()` 应该全张开，`finger_close()` 应该全闭合。如果这两个都反了，说明 0/100 的定义与当前手部固件相反。
2. 只想临时改一个手势：把该手指的数值改成 `100 - 原值`。例如 `finger_led1` 里 `90` 改成 `10`。
3. 想全局反过来：改 `finger_control` 里的 `adjusted_data` 映射只能换顺序（换的是哪根手指，不是方向），要反方向必须对数值取补，别把这两件事搞混；改之前先备份 `motion.py`，改完只测 `finger_reset()` / `finger_close()`，确认无误再测复杂手势。

## 9. 最小上手流程

```powershell
cd robotic_arm/barcode_scanner
python -c "from motion import ArmHand; h = ArmHand('Right'); h.finger_reset(); h.finger_close()"
```

执行顺序建议：

1. 先只构造对象，不动作，确认没有异常。
2. 再测 `finger_reset()` / `finger_close()`，确认手指方向和幅度。
3. 最后测位姿动作，速度先用 10 左右，确认路径上没人、没障碍；项目没有自动急停，任何动作测试都要有人守在急停按钮旁边。

> 返回目录：[README.md](README.md)
