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

## 5. 动作与点位

`move_paper1()` 至 `move_paper4()` 根据选定手侧使用对应点位。写字统一调用 `move_to_writing_waypoint(index)`，仅支持左臂。入口的运动顺序见[写字手册](06-writing.md)，配置字段见[工位配置](08-settings.md)。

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

## 8. 运行前核对

保留完整仓库，原生库位于仓库根目录下的 `robotic_arm/robotic_arm_package/libs/`。在动作脚本目录安装 `requirements.txt`，根据工位复核所选手侧的地址、速度和位姿，再运行相应入口。
