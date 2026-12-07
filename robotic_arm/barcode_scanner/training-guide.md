# 机械臂仓库代码培训文档

## 0. 怎么用这份文档

章节顺序就是"从下往上"的阅读顺序：先看数据（settings.yaml），再看控制层（motion.py），最后看场景脚本。场景脚本几乎没有逻辑，难度全压在控制层和配置上。

**3 小时速成路线（只求能改一个数、跑通一个脚本）**

| 顺序 | 章节 | 时间 | 目的 |
| --- | --- | --- | --- |
| 1 | 第 1 章 | 15 min | 知道哪个文件是什么角色 |
| 2 | 第 2 章 | 25 min | 看懂 6 个数字、两种运动、手指寄存器 |
| 3 | §3.1~§3.3 | 40 min | 能读懂 motion.py 骨架 |
| 4 | 第 4 章 | 25 min | 知道改 yaml 要重启进程 |
| 5 | §5.2 paper.py + §5.4 led.py | 40 min | 跑通最短的两个脚本 |
| 6 | §9.2、§9.3 | 35 min | 动手加一个方法 |

**完整 3 天路线（要能独立改造）**：第 1 天读 1~4 章并做练习 1；第 2 天读 5、6 章，六个脚本各跑一遍并在 `Movel_Cmd` 处打断点看调用顺序，做练习 2、3；第 3 天读 7、8、10、11 章，理解视觉链路与标定数学，做练习 4、5。

**动手前的三条纪律**：① 跑任何脚本前先看 `ArmHand.__init__`（motion.py:56-70），它会给灵巧手上电写寄存器；② 手放在急停上——全仓库没有自动急停代码（第 11 章），唯一保护是人；③ 改 yaml 必须重启进程，这不是习惯问题，是模块级读取决定的（§4.1）。

## 1. 仓库全景

### 1.1 分层架构（文字版）

```text
应用层（谁会动）
  paper.py / scan_barcode.py / water.py / led.py / write.py / gesture.py / wrist_rotate.py
        │  只调用语义化方法名，如 hand.move_paper1()
        ▼
控制层（怎么动）
  motion.py → class ArmHand（项目自写封装，60 个 def）
        │  翻译成 self.arm.Movel_Cmd(...) / self.arm.Write_Registers(...)
        ▼
官方 SDK（发给谁）
  robotic_arm_package/robotic_arm.py → class Arm（6188 行），由 20 多个 mixin 拼成
        │  ctypes 加载 libs/win_64/RM_Base.dll（:28-36），TCP socket 8080（:6091）
        ▼
硬件（真实世界）
  RM65 ×2（192.168.1.18 / 192.168.1.19） + 灵巧手（末端接口板 RS485）
```

`Arm` 的类声明在 robotic_arm.py:6061，是多继承：

```python
class Arm(Set_Joint, Get_Joint, Tcp_Config, Tool_Frame, Work_Frame, Arm_State, Initial_Pose, Move_Plan, Teaching,
          Set_controller, Set_IO, Set_Tool_IO, Set_Gripper, Drag_Teach, Six_Force, Set_Hand, one_force,
          ModbusRTU, Set_Lift, Force_Position, Algo, Online_programming, Expand, UDP, Program_list, ...):
    pDll = ctypes.cdll.LoadLibrary(dllPath)
```

**要点**：`pDll` 写在类体里（:6065），DLL 在**类被导入时**就加载。import 这个包本身即副作用操作，Windows 下 DLL 缺失会直接 ImportError，连一行日志都打不出来。

### 1.2 一个数字怎么变成一次运动（数据流图）

以 `paper1Right` 的 x = `-0.471`（settings.yaml:15）为例：

```text
settings.yaml:14  paper1Right:                      ← 你改的那一行
   │ yaml.load（motion.py:9-10，import 时执行一次）
   ▼
motion.py:19  paper1Right = settings_config['paper1Right']   ← 模块级常量，进程内只读一次
   │ move_paper1() 读这个常量（motion.py:116）
   ▼
motion.py:116 self.arm.Movel_Cmd(pose=paper1Right, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
   ▼
robotic_arm.py:2215-2217  po1.position = Pos(*pose[:3]); po1.euler = Euler(*pose[3:])
   ▼ :2222-2223 pDll.Movel_Cmd(...) → RM_Base.dll → TCP 8080 → 规划直线，block 返回即到位
```

这条链路里有两处"只执行一次"，是新手最容易踩的：yaml 读取（§4.1）和 DLL 加载（上面）。

### 1.3 两套独立入口、两份 SDK 副本

| | 主项目 | 视觉子项目 |
| --- | --- | --- |
| 根目录 | `2ndHandDemo\2ndHandDemo\` | `...\vision\` |
| 入口 | 6 个平级脚本，各有 `__main__` | `main.py`，一个无限循环 |
| 控制层 | `motion.py`（ArmHand，双分支，60 个 def） | `motion.py`（ArmHand，单臂，10 个方法） |
| 配置 | `settings.yaml`（37 键，246 行） | `settings.yaml`（含标定矩阵与抓取偏置） |
| SDK | `2ndHandDemo\robotic_arm_package\` | 子项目内同名目录 |
| 视觉 | 无 | `vision.py` + `coco.yaml` + `model\yolo\yolo26l-seg.pt` |

两份 `robotic_arm.py` **逐字节相同**（SHA256 均为 `18A27034...CE14FC`，各 6188 行），`libs\` 下的 dll 也是两份。给 SDK 打补丁要改两次，很容易只改一处。两套代码互不 import，唯一共享的是"寄存器 1070 写手指"这条协议。

## 2. 必须先建立的三个概念

### 2.1 位姿：6 个数字代表什么

**类比**：寄快递要写"地址 + 收件人朝向"。位姿也是两段——"手在哪"和"手腕朝哪"。
**定义**（SDK 文档字符串 robotic_arm.py:2206）：`pose` 是长度 6 的列表，前 3 个是位置，单位**米**；后 3 个是欧拉角，单位**弧度**。

```yaml
# settings.yaml:14-20
paper1Right:
- -0.471      # x，米
- 0.143       # y，米
- 0.126       # z，米
- -1.85       # rx，弧度（绕 x）
- -0.328      # ry
- 2.5         # rz
```

三个数字感觉：位置在 `0.05~0.6` 米量级，`-0.471` 就是基座左侧 47 cm；姿态是弧度，`3.14≈180°`，settings.yaml:146 的 `led2` 里 `-3.077`/`-3.088` 说明手腕接近翻转 180°；yaml 普遍保留 3 位小数（`-0.483`），因为 1 mm 在实机上肉眼可见。代码里唯一拆开 6 个数字的地方是 SDK 内部（robotic_arm.py:2215-2217），业务代码永远整体传参。

### 2.2 两种运动：直线 Movel 与关节 Movej

| | `Movel_Cmd` 笛卡尔直线 | `Movej_Cmd` 关节空间 | `Movej_P_Cmd` 关节到点位姿 |
| --- | --- | --- | --- |
| 定义 | robotic_arm.py:2202 | :2176 | :2262 |
| 入参 | `pose`（6 个数字） | `joint`（6 个关节角） | `pose`（6 个数字） |
| 末端轨迹 | 严格直线 | 不确定，各轴同时插值 | 不确定，但终点位姿精确 |
| 类比 | 让手沿尺子平移 | 让每个关节各自转到目标角 | 说"手放到这"，由它反解关节 |

**为什么大多数用 Movel**：抓纸、倒水对中途路径敏感，直线接近才不会蹭桌沿。`paper/scan_barcode/water/led/write` 全部只用 `Movel_Cmd`，40 余处，一律 `r=0, trajectory_connect=0, block=True`。
**什么时候用关节类**：`wrist_rotate.py:15` 用 `Joint_Step_Cmd(num=6, step=90, ...)`（robotic_arm.py:2613）单独转 6 号关节 ±90°，因为是关节增量动作，没有对应末端位姿可写；子项目 `motion.py:118` 用 `Movej_P_Cmd` 回观察位姿（大跨度，不在乎路径），`motion.py:134` 抓取前一小段才换回 `Movel_Cmd`。示范：**大范围移动用 Movej_P，精细接近用 Movel**。

### 2.3 灵巧手寄存器协议

**类比**：机械臂不"知道"有只手，它只是往某个 Modbus 地址写字节。手指像一排开关，写 0 张开，写 100 闭合。

```python
self.arm.Close_Modbus_Mode(port=1, block=True)                                        # motion.py:61
self.arm.Set_Modbus_Mode(port=1, baudrate=460800, timeout=20, block=True)             # motion.py:62
self.arm.Write_Single_Register(port=1, address=901, data=1, device=self.device, ...) # motion.py:63
self.arm.Write_Registers(port=1, address=1070, num=3, single_data=adjusted_data, ...) # motion.py:93
```

- `port=1`：末端接口板 RS485 口（robotic_arm.py:4267 注释"1-末端接口板RS485接口为RTU从站"）。手接在末端，所以走这个口。
- `baudrate=460800`：手只认 460800/115200/9600 三档中的高速档；`timeout=20` 单位是**百毫秒**（robotic_arm.py:4269），即 2 秒。
- `address=901, data=1`：给手使能，写一次即可，缺这步手一动不动。
- `address=1070, num=3`：真正的手指位置寄存器。

**为什么 3 个寄存器、6 个字节**：看 SDK 实现（robotic_arm.py:4504-4512）：

```python
single_data_num = int(num * 2)                     # 3 * 2 = 6
self.pDll.Write_Registers.argtypes = (..., ctypes.c_byte * single_data_num, ...)
single_data = (ctypes.c_byte * single_data_num)(*single_data)
```

`num=3` 被换算成 6 个 `c_byte`，所以列表**必须正好 6 个元素**，每个元素一个字节，正好覆盖 0~100。motion.py:78 的 `if len(finger_data) != 6: raise ValueError` 不是风格检查，是 ctypes 数组长度必须对齐。

**0 与 100**：0=全张，100=全握。motion.py:374 的 `finger_reset` 是 `[0]*6`，motion.py:288 的 `finger_close` 是 `[100]*6`，中间值是半握，用来夹不同厚度物体。

**为什么 `[1,0,3,2,5,4]` 要两两重排**（motion.py:81-88）：

```python
adjusted_data = [
    finger_data[1],  # 槽0 收到"拇指尖"的值
    finger_data[0],  # 槽1 收到"拇指根"的值
    finger_data[3],  # 槽2 收到"中指"
    finger_data[2],  # 槽3 收到"食指"
    finger_data[5],  # 槽4 收到"小指"
    finger_data[4]   # 槽5 收到"无名指"
]
```

文档字符串（motion.py:75）声明入参顺序是 `[拇指根, 拇指尖, 食指, 中指, 无名指, 小指]`，而手内部寄存器物理顺序是"拇指尖在前、拇指根在后"，中间三指也是"中指/食指、小指/无名指"成对颠倒。重排只做一件事：**把每一对相邻手指的值交换**，让调用者能用"符合人手直觉"的顺序写参数。效果是所有 `finger_gesture*` 的数值都按人手直觉写（motion.py:293 单指点 `[40,0,0,100,100,100]`），不重排就会做出"拇指根动、食指不动"这种鬼样子。**代价**是调手势时若发现两根手指反了，要先怀疑自己搞错入参顺序，而不是怀疑硬件。

## 3. 控制层精读：motion.py

### 3.1 类结构总览

motion.py 只有三块：模块级配置（1-53）、`class ArmHand`（54-420）、没有 `__main__`。60 个 `def` 里：`__init__` 1 个、手指控制 1 个、位姿动作 38 个、手指预设 20 个。**没有任何异常捕获、没有任何日志、没有任何返回值**——所有方法返回 `None`，成功与否只能靠机械臂有没有动来判断。

### 3.2 `__init__` 初始化时序（motion.py:56-70）

这是全项目唯一有时序要求的地方，五步不能换序：

| 步 | 代码 | 为什么必须在这个位置 |
| --- | --- | --- |
| 1 | `self.device = 127`（57、66 行） | 后面写寄存器都要带这个从站地址 |
| 2 | `self.arm = Arm(RM65, ip)`（60、67 行） | 先建 TCP 8080 连接，后面所有指令才有 socket |
| 3 | `Close_Modbus_Mode(port=1)`（61、68 行） | 先关再开，避免上次进程异常退出留下半开状态 |
| 4 | `Set_Modbus_Mode(port=1, 460800, 20)`（62、69 行） | 配置末端 RS485 波特率与超时 |
| 5 | `Write_Single_Register(address=901, data=1)`（63、70 行） | 给手上电使能 |

两个必须点出来的事实：① **两个分支代码完全一样，只有 IP 不同**（60 行 vs 67 行），`self.device` 两侧都写 `127`（57、66 行），而子项目 `utils.py:1-4` 的映射表明确写着 `Left: 126, Right: 127`，主项目等于把左手从站地址硬编码成了右手地址；② 没有任何连接校验，`Arm.__init__` 连接失败只打日志（robotic_arm.py:6095-6099）不抛异常，所以网线没插时 `ArmHand('Right')` 照样"构造成功"，直到第一次 `Movel_Cmd` 才静默失败。

### 3.3 方法分组总表

| 分组 | 方法 | 行号 | 速度 | 特点 |
| --- | --- | --- | --- | --- |
| 手指 | `finger_control`、`loose_ball` | 72-109 | - | 唯一写寄存器的入口 |
| 抓纸 | `move_paper1~4` | 112-134 | `ArmVelocity`=40 | 左臂分支全部指向 `MiddlePoseLeft` |
| 扫描 | `scan_barcode2~4` | 136-152 | 左 25 / 右 30 | 左右位姿完全不同 |
| 倒水 | `water`、`water1~3` | 154-176 | 左 25 / 右 20 | 位姿共用，只差速度 |
| LED | `led0`、`led2~5`、`led` | 178-212 | 25/30/20/10 | 各点速度不统一 |
| 手势位姿 | `gesture1`、`gesture2` | 214-220 | 60 | **只有右臂分支** |
| 写字 | `write`、`write1~8` | 223-274 | `ArmVelocity` | 只有左臂分支，含重复定义 |
| 手指预设 | `finger_*`（20 个） | 276-420 | - | 与左右臂无关，双臂通用 |

### 3.4 五个关键方法逐行讲

#### 3.4.1 `finger_control`：数值打包与重排（motion.py:72-101）

顺序是"校验长度 → 重排 → 校验范围 → 写寄存器 → 睡 0.1 秒"：

```python
if len(finger_data) != 6:
    raise ValueError("finger_data 必须包含6个值")
adjusted_data = [finger_data[1], finger_data[0], ...]   # 81-88 行，两两交换
for i, percent in enumerate(finger_data):               # 89 行，注意遍历的是原列表
    if percent < 0 or percent > 100:
        raise ValueError(...)
```

两个细节：89 行范围校验遍历的是**原始** `finger_data` 而非 `adjusted_data`，因为重排只是交换、集合不变所以等价，若将来改成非排列变换这里就漏了；101 行 `sleep(0.1)` 是给手指的机械响应时间，写完立刻发下一条会"指令堆积"，视觉上表现为"抽搐一下才到位"。**这里没有左右分支**，因为寄存器协议对两只手一样、`self.device` 在构造时已定好——所以 20 个 `finger_*` 天然双臂通用，是整个文件里唯一写对的抽象。

#### 3.4.2 `Movel_Cmd` 的四个参数（以 motion.py:114 为代表）

```python
self.arm.Movel_Cmd(pose=MiddlePoseLeft, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
```

- `pose`：目标位姿，见 §2.1。
- `v`：速度百分比 1~100（robotic_arm.py:2207）。全项目速度是**散落字面量**：`ArmVelocity`(40)、25、30、20、10、60，没有集中定义。
- `r`：交融半径 0~100，全项目**一律 0**（不做圆滑过渡、到点急停）。点位动作这样写是对的，但要画连续曲线必须改它。
- `trajectory_connect`：0=立即规划执行，1=与下一条一起规划（robotic_arm.py:2209），全项目一律 0。
- `block=True`：全项目 100% 阻塞，所以脚本能写成"一行一个动作"的流水账、不需要状态机——这也让 `block=True` 的到位语义可靠。

#### 3.4.3 左右分支 `if self.hand_side == LeftHandSide` 的写法与代价

模板固定为（motion.py:136-140）：

```python
def scan_barcode2(self):
    if self.hand_side == LeftHandSide:
        self.arm.Movel_Cmd(pose=scan_barcodeLeft2, v=25, r=0, trajectory_connect=0, block=True)
    elif self.hand_side == RightHandSide:
        self.arm.Movel_Cmd(pose=scan_barcodeRight2, v=30, r=0, trajectory_connect=0, block=True)
```

三个问题：① **`LeftHandSide` 是 yaml 里的字符串**（settings.yaml:1 `LeftHandSide: Left`），不是枚举，写错大小写整个分支永远不进入且不报错，方法静默返回 `None`；② **没有 `else`**，传入任何非 `Left`/`Right` 的值时 `__init__` 两个分支都不进，`self.arm` 根本不存在，后续调用抛 `AttributeError: 'ArmHand' object has no attribute 'arm'`，这是全项目最常见的报错；③ **重复度极高**，38 个位姿动作里 30 个是同一模板，只有 `pose=` 和 `v=` 两个实参不同，真正的差异只有两列（左位姿、右位姿）却被摊成 5 行 × 30 份。

代价很具体：新增一个点位要复制 5 行、改 2 处；漏写 `elif` 时另一侧表现为"调了没反应"。`write*` 全家（223-274）和 `gesture1/2`（214-220）就是漏写的现场。

#### 3.4.4 `write*` 点位方法族与重复定义（223-274）

**病一：重复定义。** 同名方法被 def 多次，后者覆盖前者，前一份是纯死代码：

| 方法名 | 所有 def 行号 | 生效的是 |
| --- | --- | --- |
| `write2` | 231、260 | 260 行 |
| `write3` | 235、264 | 264 行 |
| `write4` | 239、268、272 | 272 行（定义了三遍） |

231-274 这 44 行里有 4 个 `def` 完全无效。危害不只是难看：有人改 231 行的 `v=ArmVelocity` 想调速度，改完发现"没生效"，会浪费半天。

**病二：只有左臂分支。**

```python
def write(self):
    if self.hand_side == LeftHandSide:
        self.arm.Movel_Cmd(pose=write, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
```

右臂实例调用 `write()` 时不进分支、不报错、不动作；而 `write.py:81-99` 的 `robot_init` 是"检测到哪只臂就用哪只"，于是**右臂场景下写字脚本安静地什么都不做**，只有 `input()` 提示在正常停等。这是第 10 章"右臂不动作"的头号原因。

**病三：`write8` 配置为空。** settings.yaml:244-245 的 `write8:` 后面什么都没有，加载后值是 `None`，motion.py:53 在 import 时按"取键"取值不会报错，爆炸点在 257 行：

```python
self.arm.Movel_Cmd(pose=write8, ...)   # → TypeError: 'NoneType' object is not subscriptable
```

线上没炸，是因为 `write.py:146` 把 `hand.move_to_writing_waypoint(8)` 注释掉了。这是埋着的雷。

#### 3.4.5 预设数值从哪来（276-420）

`finger_*` 的 20 个方法是现场试出来的经验值，没有理论推导，三种典型模式：**单帧**（`finger_reset` 374 行 `[0]*6`、`finger_close` 288 行 `[100]*6`、`finger_paper` 419 行 `[100,100,100,0,0,0]` 前三指并拢夹纸）；**两帧**（`finger_gesture4` 306-312 先 `[0,90,0,0,0,0]`，`sleep(0.5)` 后 `[60,90,60,0,0,0]`，先捏住再收拢）；**四帧动画**（`finger_gesture9` 334-346 食指弹、`finger_gesture10` 348-360 中指弹，用 `sleep(1)`/`sleep(0.5)` 控节奏，是文件里唯一有"动画感"的代码）。

**注意**：这些方法的中文注释几乎全是复制粘贴的"重置手指位置(完全张开)"，与真实语义不符（392 行 `finger_led1` 实际是 `[0,90,0,0,0,0]` 食指伸出）。读代码时**只信数字，不信注释**。

## 4. 数据的源头：settings.yaml

### 4.1 模块级读取：改 yaml 必须重启

```python
SETTINGS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'settings.yaml')  # 7 行
with open(SETTINGS_PATH, 'r', encoding='utf-8') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)                                # 9-10 行
ArmVelocity = settings_config['ArmVelocity']                                              # 11 行
```

三个后果：① **只在第一次 import 时读一次**，`motion.py` 进入 `sys.modules` 后，无论 import 多少次、跑多少层循环都不会重新读文件；② **改 yaml 后必须结束进程重跑**，这与第 5 章那些 `while True` 脚本（led/scan_barcode/gesture）叠加时特别容易出事——脚本在无限循环里，你会以为"改完就生效"，实际要等下次启动；③ **路径用 `__file__` 算绝对路径**（第 7 行），从任何工作目录 import 都读同目录 yaml，而场景脚本的 `load_settings` 走"相对当前工作目录探测 4 个候选路径"，两者可能读到不同文件（§5.1）。

**键与方法的对应关系**是一对一直译的，例如 `scan_barcodeLeft2 = settings_config['scan_barcode2']`（37 行）——**变量名比键名多了 Left**，因为 yaml 里左臂键无后缀、右臂键有 R 后缀（`scan_barcodeR2`），`scan_barcodeLeft3/4` 同理（38-39 行）。这是历史包袱，别当成拼写错误。

### 4.2 当前 37 个键的分组

`yaml.safe_load` 数出来是 37 个键、246 行：

| 分组 | 键 | 消耗者 |
| --- | --- | --- |
| 环境常量 | `LeftHandSide`、`RightHandSide` | motion.py:57、64 的分支判断 |
| 网络 | `RoboticLeftArmIP`、`RoboticRightArmIP` | motion.py:60、67 |
| 全局速度 | `ArmVelocity`=40 | 抓纸与写字 |
| 左臂公共位姿 | `MiddlePoseLeft` | `move_paper1~4` 左臂分支（112-134） |
| 抓纸 | `paper1Right`~`paper4Right` | `move_paper1~4` |
| 扫描 | `scan_barcode2~4`、`scan_barcodeR2~R4` | `scan_barcode2~4` |
| 手势位姿 | `gesture1`、`gesture2` | `gesture1/2`（仅右臂） |
| 倒水 | `water`、`water1~3` | `water`、`water1~3` |
| LED | `led`、`led0`、`led2~led5` | `led`、`led0`、`led2~led5` |
| 写字 | `write`、`write1~write8` | `write`、`write1~write8`（`write8` 为空） |

### 4.3 `write8` 为空值会在什么时候炸

- **import 时**：不炸。`settings_config['write8']` 取到 `None`，赋值成功（motion.py:53）。
- **如果直接删掉这一行**：炸在 import，`KeyError: 'write8'`，motion.py 整个不可用，所有脚本都起不来。所以"清理无用配置"在这里不能随手做。
- **调用 `move_to_writing_waypoint(8)` 时**：炸在 `Movel_Cmd` 内部 `pose[:3]`（robotic_arm.py:2216），`TypeError: 'NoneType' object is not subscriptable`。

当前唯一调用点 `write.py:146` 被注释，因此是"代码可达、路径不可达"的休眠缺陷。

### 4.4 `settings.yaml.bak` 的来历

`settings.yaml.bak` 是 369 行、55 键的**旧版本快照**，比现在大得多：`ArmVelocity: 20`（现为 40）、`ArmVelocityFire`、`InitialPoseLeft`、`ENDPoseLeft`、`MiddlePoseRight`/`NextPoseRight`/`ThenPoseRight`/`Then1PoseRight`/`Then2PoseRight`/`EndPoseRight`（整套连续动作序列）、`dumbbell1~3Right`、`grapes1~5`/`grapes55`、`xuan`、`led1`/`led6`、`scan_barcode1/5/6`、`scan_barcode35`/`scan_barcodeR35`。

它能反推三件事：项目曾有"举哑铃""拿葡萄""连续序列"场景，脚本删了配置留了备份；现在的 37 键是减法结果，`MiddlePoseRight` 等键已消失，抄旧代码会立刻 `KeyError`；备份靠**手工另存**维护，内容与 git 历史无关，不可依赖。

## 5. 场景脚本是怎么跑起来的

### 5.1 公共骨架（五份逐字重复）

`scan_barcode/water/led/write/gesture` 共用同一段约 100 行样板（scan_barcode.py:17-98、water.py:17-99、led.py:17-99、write.py:17-99、gesture.py:17-98）：

```text
Robot.__init__
  ├─ load_settings()          按 4 个候选路径探测 yaml，返回 dict
  ├─ test_arm_connection(ip)  requests.get(f"http://{ip}/", timeout=2)，200 即在线
  ├─ detect_arm_type()        先试左臂 IP，再试右臂 IP，返回 'left' / 'right' / None
  └─ robot_init()             arm_type=='left' → ArmHand('Left')，否则 → ArmHand('Right')
```

**三个隐蔽缺陷**：① **两套配置读取并存**，`load_settings` 读"当前工作目录下的 settings.yaml"（scan_barcode.py:20-25 的候选列表），`motion.py:7` 读"motion.py 同目录下的 settings.yaml"，只要有人拷一份 yaml 出来调试，就会"检测用新地址、运动用旧位姿"；② **探测端口与 SDK 端口不同**，`test_arm_connection` 打 HTTP 80（scan_barcode.py:47），SDK 连 TCP 8080（robotic_arm.py:6091），Web 服务没起但 API 通则 `detect_arm_type` 返回 `None`；③ **`None` 落到右臂**，`robot_init` 是 `if self.arm_type == 'left': ... else: ...`（scan_barcode.py:87-98），检测失败时去初始化右臂而 `self.arm_type` 仍是 `None`，water/led 里 `hand = left if arm_type=='left' else right`（water.py:103）能取到右臂，但日志打印 `执行None臂倒水动作`——这种"能跑但日志诡异"的状态最难排查。

### 5.2 paper.py：固定右臂，最短链路

```text
__main__(24-26)
 └─ Robot() → robot_init() → ArmHand('Right')          # 硬编码，不检测
     └─ dual_arm_pinch_paper()(13-21)
          loose_ball()    → finger_control([1,100,1,1,1,1])
          move_paper1()   → Movel_Cmd(paper1Right, v=40)
          input("按回车键右手开始抓纸巾")
          move_paper2()   → Movel_Cmd(paper2Right, v=40)
          input("按回车键右手开始抓纸巾")     # 文案与上一条完全相同
          finger_paper()  → finger_control([100,100,100,0,0,0])
          move_paper3()   → Movel_Cmd(paper3Right, v=40)
          move_paper4()   → Movel_Cmd(paper4Right, v=40)
```

特有写法：唯一**不检测臂型**的脚本（paper.py:10-11 只有一行）；`self.left_arm_hand = None`（paper.py:6）声明了从未使用，是为对称写的占位；两个 `input()` 文案一样（16、18 行），实际含义是"到预抓取位按回车"和"抓到了按回车"，靠上下文区分；`loose_ball` 左右分支数值完全一样（motion.py:105、108 都是 `[1,100,1,1,1,1]`），是"为分支而分支"的最小样本。

### 5.3 scan_barcode.py：没有线程，只有无限循环 + 节拍

代码里**没有任何 threading**，两个方法都是纯 `while True` 死循环加 `sleep`：

```python
while True:
    self.left_arm_hand.scan_barcode2(); self.left_arm_hand.finger_scan_barcode1()
    time.sleep(3)                      # 在点位 2 停留 3 秒
    self.left_arm_hand.finger_scan_barcode()
    time.sleep(1)                      # 捏一下再松开
    self.left_arm_hand.scan_barcode3()      # 走到点位 3
```

```text
__main__(157-159) → Robot() → detect_arm_type() → robot_init()
  └─ scan_barcode()(100-106) 按 arm_type 分发
       ├─ scan_barcode_left()(108-130)   loose_ball → input → finger_scan_barcode → input → 循环
       └─ scan_barcode_right()(132-154)  与左臂逐行相同，只是对象换成 right
```

特有写法：两个 `scan_barcode_*` 方法体 22 行里 22 行重复（108-130 与 132-154），只差 `left_arm_hand`/`right_arm_hand`；节奏靠 `sleep(3)`（停留）+ `sleep(1)`（手指开合）硬编码，改节奏必须改代码；没有退出条件，`Ctrl+C` 是唯一出口，中途退出时手指可能停在"捏住"状态，所以下次启动第一件事是 `loose_ball()`（109、133 行）——这是作者有意的复位设计。

### 5.4 water.py / led.py：把节奏写在调用顺序里

`water()`（101-119）用"位姿 + 手指"交替形成语义，一次跑完：

```text
loose_ball → water → finger_water        # 松手、到杯子上方、张开手指
input(...)                             # 人工确认对准
water1 → water2 → sleep(3)               # 下降、倾倒并保持 3 秒
water3 → input(...) → finger_water2     # 抬起、确认、换出水手势
water → (结束)                           # 回到起点
```

`led()`（101-123）是唯一有"展示节奏"的脚本：`finger_led1 → led2 → finger_led2 → sleep(1) → led3 → finger_led3 → sleep(1) → led4 → sleep(4) → led3 → finger_led1 → sleep(1) → led5 → led0 → sleep(4)`。`sleep(4)` 是"保持显示"给观众看的业务语义，不是等机械臂。

两个脚本的共同优点：都用 `hand = ... if self.arm_type=='left' else ...`（water.py:103、led.py:103）拿当前臂，并加一句 `if hand is None: print(...); return` 兜底——这是全项目**唯一有防御性检查**的地方。生命周期不同：`led.py:126-130` 是 `while True: robot.led(); time.sleep(1)`，`water.py:122-124` 只跑一次。

### 5.5 write.py：11 个 input 停等与点位串联

主流程共 **11 处 `input()`**（110、113、116、121、123、126、129、131、134、137、139 行），另有三处被注释（143、145、147）。这正是示教式流程的特征：每个关键姿态都要人眼看一眼再放行。

```text
finger_led1 → input(...)            # 松开手指准备
finger_pen → input("222")             # 调整握笔
finger_pen1 → input("333")            # 握笔收紧
write → write1 → input → write2 → input → write    # 第一笔后回基准点
write3 → input → write4 → input → write            # 第二笔
write5 → input → write6 → input → write            # 第三笔
（以下三笔被注释：write5 / write7 / write8）
```

特有写法：**"回原位"重复调用**——`hand.write()` 出现在 118、125、133、140 行共 4 次，每次写完一两笔就回 `write` 基准点，用最朴素的方式消除累积误差，不做插补；**九点位全是单点直线**，笔画形状完全由 6 个点之间的直线段拼出，想写曲线当前架构做不到；**input 文案只有 111/222/333 三种**，与人眼观察的语义无法对应，读代码只能按顺序数；若检测到右臂，`hand.write()` 等全是空操作（§3.4.4），脚本会安静地只做三次手指动作然后结束。

### 5.6 gesture.py：左右臂不对称分支

```text
gesture()(100-104) 按臂型分发
├─ gesture_right()(106-111)   3 行有效调用 + 2 个 input
│    finger_reset → input → finger_ball → input → finger_reset
└─ gesture_left()(113-166)    14 个手势 + 25 个 input
     finger_reset → input("恢复") → finger_close → input → finger_reset
     → input("单指点") → finger_gesture1 → ...（共 12 种：单指点/内收式/两指夹/
       两指捏/鼠标/兔子头/三指捏/托夹式/食指弹/中指弹/弯钩9/666）
```

特有写法：**右臂只能做 2 种动作，左臂能演 12 种**，是硬件能力差异还是遗留 bug，代码里没有说明，需要向硬件同事确认；`gesture1()`（168-208）是"位姿 + 手指"连播版，`gesture1()`/`gesture2()` 与 `finger_gesture1~11` 交替组成表演序列，但它**无条件使用 `self.left_arm_hand`**（169 行起），右臂场景下是 `None` → `AttributeError`；该方法没被 `__main__` 调用（211-214 只调 `gesture()`），是**死代码 + 崩溃点**双重身份；主循环 `while True: robot.gesture()` 无 sleep，靠 `input()` 天然阻塞形成节拍。

## 6. 六个脚本横向对比

| 脚本 | 行数 | 臂选择 | 是否循环 | 速度来源 | 人工交互 | 独有写法 | 可作模板 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| paper.py | 26 | 硬编码 `ArmHand('Right')` | 否 | `ArmVelocity`=40 | 2 个 input | 最短链路、无检测 | 单臂单流程 |
| scan_barcode.py | 159 | HTTP 探测 + 分发 | 是（内嵌节拍） | 左 25 / 右 30 | 2 个 input | 左右方法体全重复 | 循环巡检 |
| water.py | 124 | HTTP 探测 + 分发 | 否 | 左 25 / 右 20 | 2 个 input | `hand is None` 防御检查 | 有状态动作 |
| led.py | 130 | HTTP 探测 + 分发 | 是（主循环 + sleep） | 25/30/20/10 | 0 | 用 sleep 表达展示节奏 | 周期演示 |
| write.py | 152 | HTTP 探测 + 分发 | 否 | `ArmVelocity`=40 | 11 个 input | 多点位串联 + 回基准点 | 示教点位 |
| gesture.py | 214 | HTTP 探测 + 分发 | 是（无 sleep） | 位姿 60 | 27 个 input | 左右严重不对称 + 死代码 | 手势表演 |

补充一行（不在"六个"里但必须知道）：`wrist_rotate.py`（22 行）不检测臂型，`Arm(RM65, ArmIP)` 直连，用 `Joint_Step_Cmd(num=6, step=±90)` 往复。`wrist_rotate.py:7` 读的是 `'wrist_rotate\settings1.yaml'`，而**仓库里没有 `wrist_rotate` 目录**（只有同名 py 文件），直接运行必然 `FileNotFoundError`——这是快照不全，不是环境问题。**选模板的结论**：快速验证机器抄 paper.py，加循环任务抄 led.py，写需要人工确认的示教流程抄 write.py。

## 7. 视觉子项目精读

### 7.1 Eye 类：相机初始化与对齐（vision.py:29-80）

```text
30-44  状态字典：obj_property / *_buffer / *_avg / *_avg_stable（多帧缓存用）
43-44  self.classes = DetectClasses；self.classes_id = 反查 coco.yaml 得到类别 id
47-53  rs.pipeline()；device_index = 0 → 取 0 号相机序列号并 enable
56-58  1280×720@30，depth=z16，color=bgr8
61-63  pipeline.start；rs.align(rs.stream.color)  ← 把深度图对齐到彩色图
66-70  取 depth_scale 与深度内参（这两行取到的值后面未使用）
73-75  YOLO('vision\model\yolo\yolo26l-seg.pt')，模型名硬编码
79-80  threading.Thread(target=image_stream).start()
```

三个教学重点：① **`rs.align(rs.stream.color)`（62-63 行）决定了后面能按彩色像素直接取深度**，没有这一步，用彩色图上的 u,v 去 `deproject_pixel_to_point` 会错位、坐标整体漂移；② **顺序是"相机 → 模型 → 线程"**，任何一步失败直接抛异常、没有 try，所以 `Eye()` 失败时 main.py 会在 `vision_init`（19-20 行）断掉；③ **`get_images`（82-99）每次重新取内参**，`self.depth_intrin` 在 91 行被覆盖，66-70 行取的那份完全没用，这是重复劳动但保证跨设备切换时内参是新的。

### 7.2 后台线程 `image_stream`（vision.py:101-122）

```python
while True:
    self.get_images()
    if self.obj_detect:            # 开关由 main.py 控制
        self.yolo_object_detection()
    cv2.imshow('detection', self.color_image)
    if cv2.waitKey(1) & 0xFF in (ord('q'), 27):
        break
```

检测是**开关驱动**的：`self.obj_detect` 默认 `False`（35 行），`main.py:26` 置 `True`，`main.py:41` 置回 `False`，只在需要时算 YOLO，避免机械臂运动时白占 CPU。线程只负责采图、显示、检测，决策在主线程轮询共享字典——"生产者/消费者用共享字典传递"的简化实现。`finally: pipeline.stop()`（121-122 行）是子项目里唯一正确的资源清理。

### 7.3 `DetectClasses` 的结果缓存与稳定判定

本质是"**用多帧一致性过滤抖动**"，两层全在 `update_obj_border`（216-256）：

```python
if len(self.obj_border_buffer[obj_name]) > 3:          # 227 行，攒够 3 帧
    self.obj_border_buffer[obj_name] = self.obj_border_buffer[obj_name][1:]   # 滑动窗口
    self.obj_border_avg[obj_name] = list(np.average(..., axis=0))             # 平均框
    if np.min(np.abs(avg - obj_border_avg_stable)) > 1:   # 238 行，>1 像素判"动了"
        ... 清空该物体所有缓存 ...
    elif np.max(np.std(buffer, axis=0)) <= 1:             # 249 行，标准差 ≤1 判"稳了"
        ...
```

两个阈值都是**像素**：>1 视为运动并清缓存，≤1 视为稳定；帧数阈值 3。第二层是坐标平均（`update_obj_coordinate_camera_avg`，257-274）：`if len(buffer) > 5`（270 行）才写 `obj_coordinate_camera_avg`，这就是 main.py 最终读到的那份坐标。

**取哪个像素算深度**（`yolo_object_detection`，177-186）不取框中心，而取**分割掩膜最下沿向上第 10 个点**的 y 与下沿 x 的中点：

```python
bottom_point_ymax = mask_list[i][np.argsort(mask_list[i][:, 1])[-1]][1]   # 最下沿 y
bottom_point_ymin = mask_list[i][np.argsort(mask_list[i][:, 1])[-10]][1]  # 倒数第 10 个 y
ux = int((bottom_point_xmax + bottom_point_xmin) / 2)                      # 下沿 x 中点
uy = int((bottom_point_ymax + bottom_point_ymin) / 2)
```

意图能读出来：瓶子杯子的"可抓位置"在**底部**，取框中心容易取到瓶身中部甚至空气；掩膜下沿贴着物体与桌面交界，往上 10 像素能避开桌面反光——这是用 mask 而不用 bbox 的真正原因，也是全项目最"聪明"的一处。另有 `close_to_border`（124-133）用图像 1% 边距（1280×0.01=12.8 像素）剔除半个物体出画面的框；`conf=0.6`、`device='cpu'`、`agnostic_nms=True`、`retina_masks=True`（147-148 行）全部硬编码。

### 7.4 `convert_eyeinhand` 的坐标变换（子项目 motion.py:45-80）

**类比**：你在自己的坐标系里看东西（相机），但要告诉别人"东西在房间里哪"（基座）。需要知道"你的位置朝向"（末端位姿）和"你和手的安装关系"（标定矩阵）。

```python
T_camera_to_end_effector[:3, :3] = rotation_matrix       # 59-61 行，标定得到的 3×3
T_camera_to_end_effector[:3, 3]  = translation_vector    # 61 行，标定得到的 3×1
T_base_to_end_effector[:3, :3] = R.from_euler('xyz', end_effector_pose[3:]).as_matrix()  # 64 行
obj_end_effector_coordinates_homo = T_camera_to_end_effector.dot([x, y, z, 1])            # 71 行
obj_base_coordinates_homo = T_base_to_end_effector.dot(obj_end_effector_coordinates_homo) # 72 行
```

78-79 行算了姿态欧拉角又用 `obj_base_pose[3:] = rx, ry, rz` 覆盖成"当前末端姿态"，80 行**只返回位置**。这是设计决策：抓取时手朝哪不能由视觉决定（视觉只知道物体在哪，不知道该怎么抓），所以朝向直接用 yaml 里标好的 `GrabBottleArmOrientation`（子项目 motion.py:21、settings.yaml:8-11）。于是 74-79 行所有姿态计算都是**无效代码**，唯一有效输出是 3 个位置数字——这也解释了 `motion.py:128` 为什么能写 `approach_pose = approach_position + GrabBottleArmOrientation`：位置来自视觉，姿态来自配置。另外 70 行的 `np.linalg.inv(...)` 被注释、71 行改成正向乘法，这行注释是理解标定矩阵方向的钥匙（§8.2）。

### 7.5 main 主循环时序（main.py:45-55）

```text
Robot() → robot_init()(14-17) ArmHand() → move_destination_obj_recognize() → finger_reset()
        → vision_init()(19-20) Eye()   ← 相机线程在这里启动
while True(49-55):
  calculate_obj_hand()(22-42)：initialize_obj_coordinate 清空缓存 → obj_detect = True
    → while True 轮询直到每个类别都有非空坐标才 break（34-36 行）
    → calculate_obj_coordinate_hand() 读当前末端位姿 → sleep(1) → obj_detect = False
  pour_water()(53) → sleep(10)(55)
```

要点：**34 行 `get_obj_coordinate == len(self.eye.classes)` 是硬门槛**，配置里两个类别（`bottle`、`cup`，settings.yaml:6）就必须两个都识别到才继续，桌上只有杯子没有瓶子时脚本永久卡在这个 `while` 里每 1/30 秒空转——这是现场最常见的"程序假死"。**姿态在 `robot_init` 阶段就固定**：`move_destination_obj_recognize`（子项目 motion.py:116-119）先用 `Movej_P_Cmd` 到 `RecognizeObjPose` 再 `finger_reset`；整轮循环末端位姿变化不大，所以 `calculate_obj_coordinate_hand` 只在第 98 行取一次 `Get_Current_Arm_State()[2]`，**所有物体共用同一个末端位姿**——代码靠"检测阶段机械臂静止"这个前提成立来保证正确性。

### 7.6 子项目 motion.py 与主项目 motion.py 的差异

| 维度 | 主项目（420 行） | 子项目（224 行） |
| --- | --- | --- |
| 构造 | `ArmHand(hand_side)` 双分支，`device` 两侧都 127 | `ArmHand()` 无参，`device_id = get_device_id(HandSide)`（88 行，Left=126/Right=127） |
| 901 使能 | 有（63、70 行） | **没有**（91-92 行只配 Modbus） |
| 位姿来源 | 全部来自 yaml 常量 | 视觉位置 + yaml 偏置（127-129 行） |
| 运动指令 | 100% `Movel_Cmd` | `Movej_P_Cmd`（118、129、152）与 `Movel_Cmd`（134）混用 |
| 速度 | 散落字面量 + `ArmVelocity`(40) | 统一 `self.velocity`（94 行，yaml 里是 10） |
| 手指控制 | 校验长度/范围，`sleep(0.1)` | 不校验，`sleep(0.5)`（109 行），打日志 |
| 方法数 | 60 个 def（56 个唯一名） | 10 个方法 |
| 配置路径 | `os.path.dirname(os.path.abspath(__file__))` 绝对定位（7 行） | 原为硬编码 `'vision\\settings.yaml'`，已改为同样的 `BASE_DIR` 绝对定位 |
| 额外依赖 | 仅 yaml + SDK | numpy、scipy、`utils.get_device_id` |

**结论**：两份 motion.py 只有"写 1070 寄存器"这件事共通，其余全是两套逻辑，别互相搬代码。

## 8. 手眼标定三件套

```text
auto_calibration.py  采图 + 记录位姿 → images/*.jpg + images/poses.txt → 调 compute()
      ▼
compute_matrix.py    func(): 棋盘格内参 → calibrateHandEye(TSAI)；compute(): 打印四元数
                     save_poses.py: poses.txt → RobotToolPose.csv（4×4 齐次矩阵按列拼接）
      ▼
auto_calibration.py:167-171  写回 ../settings.yaml 两个键 → 下次启动 motion.py 生效
```

### 8.1 采集阶段（auto_calibration.py）

```text
__main__(147-171)
 ├─ arm_hand_initialization(45-56)  配 Modbus → 写 1070 手指复位 → Movej 到 ZeroJoint → InitialJoint
 ├─ thread_1 = 相机线程 auto_take_photos(106-121)      # 151-152 行
 ├─ create_folder(cam_path)(59-74)                     # 154 行，清空 images 目录
 ├─ image_count = 1; save_photo = False                # 156-157 行
 ├─ thread_2 = move_robot(124-144)                     # 159 行
 │    记一次初始位姿（128-130）→ 19 次随机 Movel（133-141）→ 回 InitialJoint
 ├─ thread_2.join() → calibration_end = True（161、163 行，相机线程退出）
 └─ compute(cam_path) → 写回 yaml（165-171 行）
```

随机扰动幅度在 31 行：`move_range = [0.015, 0.015, 0.015, 0.15, 0.15, 0.15]`，前三项位置（±15 mm）、后三项姿态（±0.15 rad ≈ ±8.6°）。设计有讲究：位置动得少（怕撞），姿态动得多（姿态变化才是标定方程组的主要信息来源）。落盘在 `callback`（77-103）：位姿追加到 `images/poses.txt`，图片存成 `images/{image_count}.jpg`，两者在同一个 `if save_photo:` 块里成对产生（88-99 行），"第 i 张图对应第 i 行位姿"靠这段代码的原子性保证。

### 8.2 求解阶段（compute_matrix.py）

```python
XX, YY, L = 8, 5, 0.01925                       # 21-24 行：内角点 8×5，格子边长 19.25 mm
objp = L * objp                                  # 32 行：角点从"格"换算成"米"
ret, corners = cv2.findChessboardCorners(gray, (XX, YY), None)   # 47 行
ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(obj_points, img_points, size, None, None)  # 60 行
R_tool = [tool_pose[0:3, 4*i:4*i+3] for i in range(N)]           # 71 行
R_cam_to_base, t_cam_to_base = cv2.calibrateHandEye(R_tool, t_tool, rvecs, tvecs, cv2.CALIB_HAND_EYE_TSAI)  # 75 行
```

数学流程（眼在手上 eye-in-hand）：① 每张标定板图用 `calibrateCamera` 解出**标定板相对相机**的位姿 `(rvecs[i], tvecs[i])`，顺带解出内参 `mtx` 与畸变 `dist`（63-64 行打印）；② `poses_main`（save_poses.py:64-80）把 `poses.txt` 每 6 个数转成 4×4 齐次矩阵，`save_matrices_to_csv`（50-61）把 N 个矩阵**按列拼成 4 行 4N 列**写进 `RobotToolPose.csv`；③ 71-72 行按 `4*i` 取第 i 个矩阵拆成旋转与平移，得到**末端相对基座**的位姿序列；④ `calibrateHandEye` 签名是 `(R_gripper2base, t_gripper2base, R_target2cam, t_target2cam)`，返回 `R_cam2gripper, t_cam2gripper`，TSAI 解的是 `A X = X B` 形式方程组。

**命名陷阱（必须记住）**：75 行返回变量名叫 `R_cam_to_base`、78 行注释也写"相机到基座标系"，但按 OpenCV 定义它其实是**相机到末端（gripper）**。方向以 OpenCV 语义为准：它正是 §7.4 里 `T_camera_to_end_effector` 需要的东西，所以**行为是对的、名字是错的**。谁按名字去用（比如又乘一次基座位姿），就会得到双倍变换的结果。

### 8.3 结果写回 yaml（auto_calibration.py:167-171）

```python
settings_config['eye_hand_rotation_matrix'] = rotation_matrix.tolist()
settings_config['eye_hand_translation_vector'] = translation_vector.T.tolist()
with open(os.path.join(os.path.dirname(__file__), '../settings.yaml'), 'w') as file:
    yaml.dump(settings_config, file)
```

三个后果：`yaml.dump` 是**整体重写**，注释全丢、格式重排、键按 dict 顺序，标定一次 diff 会非常大；`translation_vector` 是 3×1，`.T` 后变 1×3，`tolist()` 得到 `[[x,y,z]]`（当前 settings.yaml:98-101 就是这个嵌套形状），`convert_eyeinhand` 里 `T[:3,3] = translation_vector` 时 numpy 把 `(1,3)` 广播进 `(3,)`，**能跑通但形状不规范**；写回是就地覆盖，无备份无版本号，标定失败也会覆盖上一次的好结果。

### 8.4 `rvecs` 与 `poses.txt` 错位风险

`calibrateHandEye` 要求 `R_tool` 与 `rvecs` 严格一一对应，代码里有四处可能打破它：

| 风险 | 位置 | 机理 | 后果 |
| --- | --- | --- | --- |
| 角点检测失败 | compute_matrix.py:47-52 | `if ret:` 不成立的图不进 `img_points`，`N` 变小 | 71 行仍按 `range(N)` 取**前 N 个**位姿，整体错配，解出错误矩阵且不报错 |
| 图片编号从 1 开始 | compute_matrix.py:38 vs auto_calibration.py:96 | 循环 `range(0,50)` 从 `0.jpg` 起，实际文件是 `1..20` | 目录里有残留 `0.jpg` 或人工塞图，`i` 与位姿行就不对齐 |
| 位姿采集有竞态 | auto_calibration.py:151-157 | `thread_1` 在 151 行启动，`save_photo`/`image_count` 到 156-157 行才定义 | 极端情况 callback 先执行会 `NameError: name 'save_photo' is not defined` |
| 目录被清空 | auto_calibration.py:154 | `create_folder` 在线程启动后执行，删目录内所有文件 | 清掉上轮 `poses.txt` 是预期行为，但与写入交叠时可能丢图 |

后两条本质是"线程启动早于全局变量初始化/目录初始化"。实机上因为 `save_photo` 初值即 `False`、相机首帧要等几百毫秒，大概率不触发，但这是"运气正确"而非"逻辑正确"。

**验证手段（标定后必看）**：`images` 里 jpg 数应等于 `poses.txt` 行数（当前快照 20/20），`RobotToolPose.csv` 列数应是 `4×N`（当前 80 列 = 20 个矩阵）。三个数对不上就重标。

## 9. 可复制的代码模板

### 9.1 模板① 新增一个场景脚本

适用于"顺序执行几个已有点位动作"的需求。新建 `demo.py`：

```python
import os, time, requests, yaml
from motion import ArmHand

class Robot:
    def __init__(self):
        self.left_arm_hand = None
        self.right_arm_hand = None
        self.arm_type = None
        self.settings = self.load_settings()
        self.robot_init()
```

`load_settings`/`test_arm_connection`/`detect_arm_type`/`robot_init` 四个方法直接照抄 water.py:17-99。主流程照 water.py:101-119 的形态写：先 `hand = ... if self.arm_type == 'left' else ...`，再 `if hand is None: return`，然后一行一个动作，需要人确认就插 `input()`。**验收**：左右臂两种接线都能跑完，日志里的臂型与实际一致。

### 9.2 模板② 在 motion.py 新增一个位姿动作方法

```yaml
# 第 1 步：settings.yaml 末尾加键（6 个数，位置米 + 姿态弧度）
demoPoint:
- -0.350
- 0.020
- 0.150
- -1.900
- 0.500
- 2.700
```

```python
# 第 2 步：motion.py 顶部（53 行附近）读取
demoPoint = settings_config['demoPoint']

# 第 3 步：motion.py 里加方法（放在 274 行之后、finger_* 之前）
def demo_point(self):
    if self.hand_side == LeftHandSide:
        self.arm.Movel_Cmd(pose=demoPoint, v=25, r=0, trajectory_connect=0, block=True)
    elif self.hand_side == RightHandSide:
        self.arm.Movel_Cmd(pose=demoPoint, v=25, r=0, trajectory_connect=0, block=True)
```

第 2 步的键名必须与 yaml 完全一致，否则 import 阶段就 `KeyError`（不是运行到才报）。第 3 步两个分支都要写，哪怕位姿相同。**验收**：`python -c "import motion; print(motion.demoPoint)"` 打印 6 个数；`ArmHand('Left').demo_point()` 到位且不动手指。

### 9.3 模板③ 新增一个手指姿态预设

先写清"哪根手指要弯"。入参顺序 `[拇指根, 拇指尖, 食指, 中指, 无名指, 小指]`，0 张开、100 闭合（motion.py:75）：

```python
def finger_demo(self):
    """演示用：食指点出，其余握起（按人手直觉填数，无需关心重排）"""
    finger_data = [100, 0, 0, 100, 100, 100]
    self.finger_control(finger_data)
```

多帧动作照 `finger_gesture4`（306-312）：一次 `finger_control` + 一个 `sleep` + 再来一次。**三个不要**：不要自己调 `Write_Registers`（重排逻辑只应存在于 `finger_control` 一处）；不要传长度非 6 的列表（78-79 行立刻 `ValueError`）；不要传负数或 >100 的值（89-91 行会拦）。**验收**：手指动作符合预期，且 `finger_reset()` 能复位张开。

## 10. 调试方法论

命令均为 PowerShell，工作目录假定 `robotic_arm/barcode_scanner`。

| 现象 | 先查哪一层 | 验证命令 / 动作 |
| --- | --- | --- |
| 启动即 `ImportError` / `OSError: [WinError 126]` | DLL 层 | `dir robotic_arm_package\libs\win_64\RM_Base.dll`；`python -c "import sys;print(sys.maxsize>2**32)"` 必须是 True |
| 脚本无报错但机械臂不动 | 网络层 | `Test-NetConnection 192.168.1.18 -Port 8080`；8080 通才说明 SDK 能连（robotic_arm.py:6091） |
| `detect_arm_type` 打印 `None` 却没崩 | 探测层 | `curl.exe -s -o NUL -w "%{http_code}" http://192.168.1.18/`；非 200 说明 Web 80 口不通，而 SDK 走 8080，两者可不一致（§5.1） |
| `ArmHand('Left')` 正常但左手没反应 | 协议层 | 打印 `self.device`，主项目恒为 127（motion.py:57），而 utils.py 规定 Left=126 |
| 调用正常但不动 | SDK 返回码 | SDK 每个方法都返回 `tag`（0 成功），motion.py 全部丢弃。临时 `print(self.arm.Movel_Cmd(...))` 看错误码 |
| yaml 改了没生效 | 配置层 | 确认进程重启；新进程 `python -c "import motion; print(motion.ArmVelocity)"` |
| `KeyError: 'xxx'` | 配置层 | 键名拼写；注意左臂键无后缀、右臂键带 R（`scan_barcode2` vs `scan_barcodeR2`） |
| 位姿为 `None` | 配置层 | `python -c "import yaml;d=yaml.safe_load(open('settings.yaml',encoding='utf-8'));print([k for k,v in d.items() if v is None])"`，当前应输出 `['write8']` |
| 右臂调了动作但不动 | 分支层 | 看该方法有没有 `elif self.hand_side == RightHandSide`；`write*`、`gesture1/2` 没有 |
| 视觉一直卡住不出结果 | 视觉层 | 看 main.py:34 的类别门槛：`DetectClasses`（settings.yaml:6）有几个类别就要识别到几个 |
| 视觉坐标明显偏移 | 标定层 | jpg 数 == poses.txt 行数 == RobotToolPose.csv 列数/4；不等则重标（§8.4） |
| 标定矩阵异常（数值巨大/行列式≠1） | 标定层 | 打印 `np.linalg.det(R)` 应≈1、`R.T@R` 应≈I；TSAI 出怪值通常是位姿与图像错配，不是算法问题 |
| 相机打不开 `RuntimeError: No device connected` | 视觉层 | 拔插 USB3 线；vision.py:51 固定取 `devices[0]`，多相机时序号可能变 |

**通用顺序（记住这个金字塔）**：先看"有没有动"（网络/返回码）→ 再看"动的对不对"（位姿数值/分支）→ 最后看"为什么这么动"（配置/视觉/标定）。九成的"机械臂坏了"都停在第一层。

## 11. 代码质量与改造清单

P0 = 会导致静默错误或安全事故，P1 = 已存在缺陷，P2 = 可维护性。

| # | 问题 | 位置 | 后果 | 建议改法 | 优先级 |
| --- | --- | --- | --- | --- | --- |
| 1 | 无自动急停/碰撞保护 | 全部 `Movel_Cmd` 调用点 | 一条错误位姿直接撞台面，软件无兜底 | 封装 `safe_movel()`：下发前 `Get_Current_Arm_State` 校验 z 下限与关节范围 | P0 |
| 2 | `write*` 缺右臂分支 | motion.py:223-274 | 右臂场景静默不动作，最难排查 | 补 `elif`，或抽 `_movel_single(pose)` 统一处理 | P0 |
| 3 | `self.device` 硬编码 127 | motion.py:57、66 | 左臂灵巧手从站地址应为 126（utils.py:1-4） | 按 `hand_side` 查表 | P0 |
| 4 | `write8` 配置为空 | settings.yaml:244-245 | 调用 `move_to_writing_waypoint(8)` 立即 `TypeError` | 删键同时删方法，或补真实位姿，两者必须同步 | P0 |
| 5 | 无异常处理 | 全部场景脚本 | 机械臂报错后脚本继续 `input()`，人以为已到位 | 检查 `Movel_Cmd` 返回值，非 0 打印并中止 | P1 |
| 6 | `write2/3/4` 重复定义 | motion.py:231 与 260；235 与 264；239 与 268 与 272 | 改前一份不生效 | 删除 231-242、268-270 重复块 | P1 |
| 7 | 两份 SDK 副本 | `2ndHandDemo\robotic_arm_package` 与子项目同名目录 | 升级只改一处则行为分裂 | 合并为一份，用 `sys.path` 或做成可安装包 | P1 |
| 8 | 子项目配置路径曾写死 | 子项目 motion.py、vision.py | 已修复：统一改为 `os.path.dirname(os.path.abspath(__file__))` 定位，任意工作目录可运行 | 保持该写法 | 已修复 |
| 9 | 标定清空历史图片 | auto_calibration.py:59-74、154 | 每次标定删光 images，失败一次无旧数据可比 | 改为带时间戳的新目录，保留最近 N 次 | P1 |
| 10 | 标定线程早于全局初始化 | auto_calibration.py:151-157 | 极端情况 `NameError`；`create_folder` 与写图竞态 | 把 `create_folder`、`image_count`、`save_photo` 移到起线程之前 | P1 |
| 11 | 标定结果命名与语义不符 | compute_matrix.py:75、78 | 名字说"相机到基座"，实为"相机到末端" | 改名 `R_cam2gripper` 并补注释 | P1 |
| 12 | 配置读取两套逻辑 | motion.py:7 与五个脚本的 `load_settings` | 可能读到不同文件 | 场景脚本删掉 `load_settings`，统一复用 motion | P2 |
| 13 | 40 余处左右分支模板 | motion.py 全文 | 新增点位成本高、易漏分支 | 抽 `self._pose_map = {'Left': {...}, 'Right': {...}}` 查表 | P2 |
| 14 | 死代码 `gesture1()` | gesture.py:168-208 | 无条件用 `left_arm_hand`，右臂时 `AttributeError`，且无人调用 | 删除或补臂型判断 | P2 |
| 15 | 死配置/语义混乱 | settings.yaml:86-100、6-12 | 左臂抓纸四点全指向同一 `MiddlePoseLeft` | 为左臂补独立位姿或明确注释"左臂仅单一过渡点" | P2 |
| 16 | 速度值散落 | motion.py 全文（40/25/30/20/10/60） | 改整体速度要改十几处 | 收进 yaml 分组，如 `Velocity: {paper: 40, scan: 25}` | P2 |
| 17 | `settings.yaml.bak` 混在仓库 | `2ndHandDemo\settings.yaml.bak` | 新人误当有效配置，抄旧代码即 `KeyError` | 移出仓库或改名 `.example` | P2 |
| 18 | `wrist_rotate.py` 依赖不存在的配置 | wrist_rotate.py:7 | 运行必然 `FileNotFoundError` | 补 `wrist_rotate\settings1.yaml`（只需 `ArmIP`、`ArmVelocity`） | P2 |
| 19 | 视觉类别与能力不匹配 | 子项目 settings.yaml:6 只有 `bottle/cup`，motion.py 却有 `eat_apple()` | 苹果偏置与逻辑全是死配置 | 加 `apple` 类别，或删 `eat_apple` 与 5 个 Apple 偏置 | P2 |
| 20 | 残留 pyc 无源码 | 子项目 `__pycache__\cognition.cpython-310.pyc` | 无法确认是否有被删模块 | 清理 `__pycache__` 并核对 | P2 |

## 12. 培训练习题

### 练习 1（易）改一个位姿并验证

**目标**：把 `paper1Right` 的 z 抬高 3 cm，并证明"改 yaml 必须重启进程"。**提示**：settings.yaml:17 第三个数是 z；改完先在不重启的进程里对比调用结果，注意 motion.py:19 是 import 时读一次。
**验收**：预抓取高度肉眼可见变高；`python -c "import motion;print(motion.paper1Right)"` 输出新值；能解释为什么原进程里循环再多次都不生效。

### 练习 2（中）新增一个点位动作

**目标**：按 §9.2 三模板新增 `demo_point()` 与 yaml 键，让左右臂都能调用。**提示**：先把机械臂拖到目标位置，再用 `Get_Current_Arm_State()[2]` 读位姿（返回 5 元组，第 3 项才是位姿），别忘了两个分支。
**验收**：`ArmHand('Right')` 与 `ArmHand('Left')` 都能到位；能复现"只写左分支导致右臂不动"并解释原因。

### 练习 3（中偏难）新增一个左右臂都支持的场景脚本

**目标**：写 `wave.py`：检测臂型 → 到 `gesture1` → 手指握放 3 次 → 回 `gesture2`，左右臂都能跑。
**提示**：抄 water.py:17-99 的骨架；`gesture1/gesture2` 在 motion.py 只有右臂分支（214-220），必须先补左臂分支。
**验收**：两臂分别在只有一侧在线时都能跑完；日志臂型与实际一致；代码里有 `hand is None` 兜底。

### 练习 4（难）给 write.py 加抬笔逻辑

**目标**：两笔之间插入"抬笔 → 平移 → 落笔"，抬笔高度可配置。
**提示**：现有 `write*` 全是绝对位姿，没有抬笔概念。最小改法是新增 `writeLift` 键（z 抬高 0.03）+ `write_lift()` 方法，再在 write.py 笔次之间插入；抬笔后要能精确回位，需实测重复回位 20 次的累积误差。
**验收**：抬笔高度改 yaml 生效；连续 10 轮后回 `write` 点偏差 < 2 mm；右臂场景不再静默不动作（补分支或显式报错退出）。

### 练习 5（难）改视觉检测类别并重新标定

**目标**：让子项目识别 `apple` 并按 `AppleGrabFingerData` 抓取，跑通整条链路。
**提示**：三处同时改——settings.yaml:6 的 `DetectClasses` 加 `'apple'`；main.py:53 把 `pour_water()` 换成 `eat_apple()`；确认 coco.yaml:47 的 `apple` 能被 vision.py:44 的 `classes_id` 反查命中。标定前先确认 jpg 数、poses.txt 行数、RobotToolPose.csv 列数三者一致（§8.4）。
**验收**：稳定识别苹果并输出基座坐标；`calculate_obj_hand` 的类别门槛可过；标定前后矩阵变化可解释；能说清"改类别后是否必须重新标定及原因"。

> 配套文档：操作手册见 [operator-guide/README.md](operator-guide/README.md)，架构概览见 [overview.md](overview.md)。
