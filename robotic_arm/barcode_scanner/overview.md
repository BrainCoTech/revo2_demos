# 2ndHandDemo 项目概览

> 一句话概括：基于睿尔曼（RealMan）RM65 六轴机械臂 + 六自由度灵巧手的 Python 示教/演示项目，通过 Modbus 寄存器直接控制手指，通过位姿表驱动机械臂完成手势、抓纸、扫描、倒水、LED 指示等动作场景。

---

## 1. 项目定位

| 项目 | 说明 |
| --- | --- |
| 类型 | 硬件在环（Hardware-in-the-Loop）的机械臂动作脚本集合 |
| 形态 | 纯 Python 脚本 + 第三方机械臂 SDK，无服务端、无前端、无数据库 |
| 运行方式 | 在 PC 上执行脚本，通过以太网直连机械臂控制器 |
| 交互方式 | 控制台 `input()` 逐步确认 + `threading` 并发双臂 |
| 典型用途 | 线下展演 / 演示动作录制与调参 / 位姿示教后的流程固化 |

> 目录名 `2ndHandDemo`（二手交易 Demo）与内容不符，实际内容是机械臂演示代码。

---

## 2. 目录结构

```
d:\text\2ndHandDemo\
├── 2ndHandDemo.zip              # 项目打包副本
├── overview.md                  # 本文档
└── 2ndHandDemo\                 # 实际代码根目录
    ├── motion.py                # 【核心】ArmHand 封装：位姿/手指控制（416 行）
    ├── settings.yaml            # 【核心】位姿与速度配置表（198 行 / 42 个键）
    ├── settings.yaml.bak        # 裁剪前备份（旧 369 行 / 55 个键）
    ├── gesture.py               # 场景：12 种手势演示（左右臂自动识别）
    ├── paper.py                 # 场景：抓取纸巾/A4 纸四步流程（固定右臂）
    ├── scan_barcode.py               # 场景：扫描循环动作（含双臂线程并发）
    ├── water.py                 # 场景：倒水流程（仅实现右臂）
    ├── led.py                   # 场景：LED 指示动作序列
    ├── write.py                 # 场景：臂带手写字（握笔 → 横竖撇捺点 → 收笔）
    ├── wrist_rotate.py          # 实验：末端关节 ±90° 旋转（独立配置，配置缺失）
    ├── robotic_arm_package/     # 睿尔曼官方 Python SDK（6188 行，勿改）
    │   ├── robotic_arm.py       # Arm 类：全部 RM_API2 指令封装
    │   ├── log_setting.py       # 控制台日志工具
    │   ├── __init__.py          # 空文件
    │   └── libs/                # 原生动态库：win_32 / win_64 / linux_x86 / linux_arm
    ├── __pycache__/             # 字节码缓存（可忽略）
    └── .idea/                   # PyCharm 工程配置（SDK: Python 3.10）
```

当前共 **6 个可运行场景脚本 + 2 个核心文件（`motion.py` / `settings.yaml`）**；`main.py`、`hand.py`、`vibration.py` 三个早期的实验/单臂脚本已删除。

无 `requirements.txt`、无 `README`、无单元测试、无 Git 版本控制。

---

## 3. 技术栈与运行环境

| 类别 | 内容 |
| --- | --- |
| 语言 | Python 3.10（`.idea/misc.xml` 的 `project-jdk-name`；`__pycache__` 中同时存在 310/311 两套字节码，说明 3.11 也运行过） |
| 机械臂 SDK | 睿尔曼 RM_API2 Python 版（`robotic_arm_package`），底层通过 `ctypes` 加载 `RM_Base.dll` / `libRM_Base.so` |
| 第三方依赖 | `pyyaml`（配置解析）、`requests`（臂在线检测） |
| 硬件 | RM65 六轴机械臂 ×2（左臂 `192.168.1.18`、右臂 `192.168.1.19`）+ 六自由度灵巧手（末端 RS485，波特率 460800） |
| 通信 | 以太网（机械臂控制）+ Modbus RTU over 末端接口板 RS485（灵巧手） |
| 平台适配 | SDK 自动按 `platform.machine()` / `sys.maxsize` 选择 `libs/` 下的动态库 |

依赖安装：

```bash
pip install pyyaml requests
```

---

## 4. 整体架构

```
┌──────────────────────────────────────────────────────────┐
│  场景层（入口脚本）                                        │
│  gesture / paper / scan_barcode / water / led / wrist_rotate   │
│  职责：串联动作顺序、等待人工确认、循环调度                  │
└───────────────────────┬──────────────────────────────────┘
                        │ 调用 self.xxx_arm_hand.方法()
┌───────────────────────▼──────────────────────────────────┐
│  控制层  motion.py : class ArmHand                        │
│  · 位姿动作：move_paperN / scan_barcodeN / waterN / ledN …     │
│  · 手势动作：gesture1 / gesture2                          │
│  · 手指动作：finger_control / finger_gestureN / finger_xx │
└───────────────────────┬──────────────────────────────────┘
                        │ Arm(RM65, ip) + Modbus 寄存器读写
┌───────────────────────▼──────────────────────────────────┐
│  驱动层  robotic_arm_package : class Arm                  │
│  6188 行官方 SDK：Movej/Movel/Joint_Step/Pos_Step/        │
│  Write_Single_Register/Write_Registers/Set_Hand_Angle …   │
└───────────────────────┬──────────────────────────────────┘
                        │ ctypes
┌───────────────────────▼──────────────────────────────────┐
│  原生库  RM_Base.dll / libRM_Base.so  →  RM65 控制器       │
└──────────────────────────────────────────────────────────┘

           settings.yaml  ──►  motion.py（导入时一次性加载）
```

---

## 5. 核心模块详解

### 5.1 `motion.py` — `ArmHand` 控制层（665 行，项目心脏）

**职责**：把「某个位姿名」翻译成一次 `Movel_Cmd`，把「6 个手指百分比」翻译成一次 Modbus 寄存器写入。上层脚本只面对语义化方法名。

**构造与初始化**（`ArmHand(hand_side)`）

| 步骤 | 内容 |
| --- | --- |
| 1 | `Arm(RM65, ip)` 建立以太网连接，IP 由 `hand_side` 从 `settings.yaml` 取值 |
| 2 | `Close_Modbus_Mode(port=1)` 先关闭再 `Set_Modbus_Mode(port=1, baudrate=460800, timeout=20)` |
| 3 | 写寄存器 `901 = 1`（灵巧手上电/使能），设备地址：左臂 `126`、右臂 `127` |

**关键方法**

| 方法 | 说明 |
| --- | --- |
| `finger_control(finger_data)` | 核心手指控制。入参为 6 个 0–100 的百分比，对应 `[拇指根, 拇指尖, 食指, 中指, 无名指, 小指]`；先把拇指/食指/无名指与相邻指对调，再写入寄存器 `1070` 起的 3 个寄存器（6 字节），随后 `sleep(0.1)` |
| `move_paper1~4` | A4 纸/纸巾抓取四点位姿 |
| `scan_barcode2~4` | 扫描动作路径点 |
| `water / water1~3` | 倒水动作位姿 |
| `led / led0 / led2~led5` | LED 指示动作位姿 |
| `gesture1 / gesture2` | 右臂两种手势抬手位姿 |
| `finger_gesture1~12` | 12 种手势手指姿态：单指点、内收、两指夹/捏、鼠标、兔子头、三指捏、托夹、食指弹、中指弹、弯钩、666 |
| `finger_reset / finger_close / finger_ball / loose_ball` | 全张开 / 全闭合 / 抓球 / 松手 |
| `finger_scan_barcode / finger_scan_barcode1` | 扫描时的捏合与张开 |
| `finger_led1~3`、`finger_paper` | 各场景配套的手指姿态预设 |
| `finger_pen()` | 握笔手指姿态（拇指与食指夹笔杆、中指托住），写字全程保持 |
| `write_to_start / write_lift / write_to_end` | 写字位姿：落笔到 `writeStart`、抬笔到 `writeLift`、收笔到 `writeEnd` |
| `write_stroke(start, end, ...)` | 写一笔的通用流程：抬笔 → 起笔点 → 收笔点 → 抬笔 |
| `write_heng / shu / pie / na / dian` | 五种笔画，各自串联一次 `write_stroke` |
| `_write_move(pose, key)` | 写字专用移动；对应配置为空时抛出带键名的 `ValueError`，提示先标定 |

**设计模式**：几乎所有方法都是 `if hand_side == Left / elif hand_side == Right` 的二分支，左臂或右臂各自取不同位姿与速度。这种写法直观但重复度极高（40+ 处）。

### 5.2 `settings.yaml` — 位姿配置中心（198 行，42 个键）

配置文件是项目的「动作数据源」，只存数据不存逻辑，改动作不需要改代码。除写字场景待标定（键值为空）外，其余均为 `motion.py` 实际读取的键。

| 配置分组 | 键 | 含义 |
| --- | --- | --- |
| 环境 | `LeftHandSide` / `RightHandSide` | 字符串常量 `Left` / `Right`，用于 `ArmHand` 分支判断 |
| 网络 | `RoboticLeftArmIP` / `RoboticRightArmIP` | 左右臂 IP，默认 `192.168.1.18` / `192.168.1.19` |
| 速度 | `ArmVelocity` | 常规运动速度 20（百分比） |
| 中间位姿 | `MiddlePoseLeft` | 左臂公共过渡位姿（抓纸/扫描/倒水/LED 的左臂分支共用） |
| 抓纸 | `paper1Right` ~ `paper4Right` | 抓取四点位姿 |
| 扫描 | `scan_barcode2~4`、`scan_barcodeR2~R4` | 左右臂扫描路径点 |
| 倒水 | `water`、`water1~3` | 倒水位姿 |
| LED | `led`、`led0`、`led2~led5` | LED 指示位姿 |
| 手势 | `gesture1`、`gesture2` | 右臂手势抬手位姿 |
| 写字 | `writeVelocity`、`writeStart`、`writeLift`、`writeEnd`、`writeHeng/Shu/Pie/Na/Dian` + `Start/End` | 写字速度、起笔/抬笔/收笔位与五种笔画的首尾点（**当前全部留空，待标定**） |

位姿数组含义为 `[x, y, z, rx, ry, rz]`，单位米 / 弧度（笛卡尔位姿，直接传给 `Movel_Cmd`）。

> 新增动作的标准流程：在 `settings.yaml` 追加键 → 在 `motion.py` 顶部读取该键 → 新增一个 `self.arm.Movel_Cmd(pose=该键, v=速度, ...)` 方法。

### 5.3 场景层脚本

五个脚本（`gesture.py` / `led.py` / `scan_barcode.py` / `water.py` / `write.py`）共享同一段约 100 行的样板代码：

- `load_settings()`：按 `2ndHandDemo/2ndHandDemo/settings.yaml` → `./settings.yaml` → `../settings.yaml` → `settings.yaml` 顺序探测配置文件；
- `test_arm_connection(ip)`：`requests.get("http://{ip}/", timeout=2)`，状态码 200 判定在线；
- `detect_arm_type()`：先探测左臂 IP，再探测右臂 IP，返回 `'left'` / `'right'`；
- `robot_init()`：按探测结果只实例化对应一侧的 `ArmHand`；
- 业务方法 `xxx()` 再分发到 `xxx_left()` / `xxx_right()`。

**入口脚本一览**

| 文件 | 行数 | 臂选择 | 行为 |
| --- | --- | --- | --- |
| `gesture.py` | 213 | 自动检测 | 主循环反复执行 12 种手势，每步 `input()` 确认；`gesture1()` 为「位姿 + 手指」交替组合的连播版 |
| `paper.py` | 26 | 固定右臂 | 松手 → `paper1` → 回车 → `paper2` → `finger_paper()` → `paper3` → `paper4` |
| `scan_barcode.py` | 159 | 自动检测 | 左/右扫描循环（`scan_barcode2/3/4` + 手指开合 + 3 秒停留） |
| `water.py` | 124 | 自动适配 | 松手 → `water` → 抓握 → `water1/2` → 3 秒 → `water3` → 回车 → 松指 → 回 `water` |
| `led.py` | 130 | 自动适配 | LED 动作 + 手指姿态交替，配合 `sleep` 形成节奏 |
| `write.py` | 210 | 自动适配 | 握笔 → 起笔位 → 横/竖/撇/捺/点 → 收笔 → 松笔；每笔之间自动抬笔，任一位姿未标定时抛出键名提示 |
| `wrist_rotate.py` | 22 | 单臂 | 末端关节 `Joint_Step_Cmd(num=6, step=±90)` 往复；依赖 `wrist_rotate/settings1.yaml`（仓库中不存在） |

---

## 6. 一次动作的执行链路（示例：抓纸）

```
paper.py  dual_arm_pinch_paper()
   │
   ├─ ArmHand('Right')                      # 建立连接 + Modbus 初始化 + 寄存器 901 使能
   ├─ loose_ball()          → finger_control([1,100,1,1,1,1])   # 仅拇指张开
   ├─ move_paper1()         → Movel_Cmd(paper1Right, v=20, r=0, block=True)
   ├─ input("...")                           # 人工确认到达预抓取位
   ├─ move_paper2()         → Movel_Cmd(paper2Right, v=20)
   ├─ finger_paper()        → finger_control([100,100,100,0,0,0])  # 三指并拢夹持
   ├─ move_paper3()         → Movel_Cmd(paper3Right, v=20)
   └─ move_paper4()         → Movel_Cmd(paper4Right, v=20)
```

同步阻塞语义：所有 `Movel_Cmd` / `Joint_Step_Cmd` 均带 `block=True`，即指令返回时运动已完成，脚本可按顺序线性编排。

---

## 7. 如何运行

1. **接线与网络**：PC 与两台机械臂同网段（`192.168.1.x`），灵巧手接末端 RS485 接口板；确认 `settings.yaml` 中 IP 与实际一致。
2. **安装依赖**：`pip install pyyaml requests`。
3. **直接运行**：`motion.py` 按自身文件位置定位 `settings.yaml`（`os.path.dirname(__file__)`），因此任意工作目录均可运行。

   ```powershell
   cd robotic_arm/barcode_scanner
   python gesture.py
   ```
4. **交互**：按控制台提示回车推进（`input(...)` 等），无其他输入方式。
5. **安全**：运行前确认机械臂工作空间内无遮挡物，手边可随时断电。全部脚本均无自动急停逻辑，`Ctrl+C` 或异常退出不会主动停止机械臂。

---

## 8. 已知问题与风险

| 级别 | 位置 | 问题 |
| --- | --- | --- |
| 高 | `wrist_rotate.py` 第 5 行 | 依赖的 `wrist_rotate\settings1.yaml` 不在仓库中，脚本不可直接运行 |
| 中 | `motion.py` `finger_control()` | 先把入参两两对调生成 `adjusted_data` 再写入，但 0–100 越界校验仍针对原始 `finger_data`；且 `num=3`（3 个寄存器 / 6 字节）承载 6 个手指值的打包约定没有任何注释，日后调整手指顺序或数量极易错位 |
| 中 | `gesture.py` / `led.py` / `scan_barcode.py` / `water.py` | `detect_arm_type()` 在两侧 IP 均不可达时返回 `None`，`robot_init()` 静默落入 `else` 分支去初始化右臂，错误被掩盖 |
| 低 | 多处 | `time.sleep` 魔法数字（1/3/4 秒）、寄存器地址魔法数字（901 / 1070）、设备地址（126 / 127）散落在代码中，未集中定义 |
| 低 | 命名 | `led0`–`led5`、`scan_barcode2`–`scan_barcode4` 等命名不可自解释；`paper.py` 方法名为 `dual_arm_pinch_paper` 但实际只驱动右臂 |
| 低 | 工程化 | 无 `requirements.txt`、无 `README`、无测试、无 Git、无错误码统一处理 |

---

## 9. 改进建议（按收益排序）

1. **统一配置加载**：把 `gesture.py` 里的四路径探测逻辑抽成 `config.py`，`motion.py`、`wrist_rotate.py` 全部复用，消除硬编码路径。
2. **位姿表驱动**：将 `motion.py` 中 30 余处 `if 左/右` 分支改为数据驱动，例如 `POSES = {'scan_barcode2': {'Left': (..., 25), 'Right': (..., 30)}}`，配合一个通用的 `move_to(name)`。
3. **动作脚本状态机化**：把「位姿 + 手指 + 等待」序列描述为 YAML/JSON 剧本（step 列表），脚本只负责解释执行，新增动作无需改 Python。
4. **补 `requirements.txt` 与运行说明**，并把 `settings.yaml` 拆分出 `settings.example.yaml` 作为模板。
5. **安全兜底**：所有入口脚本注册 `try/finally`，异常与 `Ctrl+C` 时调用 `Emergency_Stop()`；为 `detect_arm_type()` 返回 `None` 增加显式报错。
6. **修正 §8 剩余缺陷**：统一配置加载路径、为 `detect_arm_type()` 返回 `None` 增加显式报错。
7. **补位姿标定工具**：一个交互式脚本，拖动示教后读取当前位姿并直接追加到 `settings.yaml`，替代手工敲 6 个浮点数。

---

## 10. 关键常量速查

| 项 | 值 | 出处 |
| --- | --- | --- |
| 机械臂型号 | `RM65`（6 自由度） | `motion.py` `Arm(RM65, ip)` |
| 左臂 / 右臂 IP | `192.168.1.18` / `192.168.1.19` | `settings.yaml` |
| 常规 / 高速 | `20` / `100` | `settings.yaml` `ArmVelocity` / `ArmVelocityFire` |
| 灵巧手设备地址 | 左 `126` / 右 `127` | `motion.py` |
| Modbus 端口 | `port=1`（末端接口板 RS485） | `motion.py` |
| 波特率 / 超时 | `460800` / `20` | `motion.py` |
| 使能寄存器 | `901 = 1` | `motion.py` |
| Turbo 寄存器 | `1065 = 1`（原 `enable_turbo_mode()` 已移除） | `motion.py` |
| 手指位置寄存器 | `1070` 起 3 个寄存器（6 字节） | `motion.py` `finger_control` |
| 灵巧手角度范围 | `0–1000`（`-1` 表示该指不动） | SDK `Set_Hand_Angle` |
| 手指百分比范围 | `0–100` | `motion.py` `finger_control` |

---

## 11. 文档变更记录

| 版本 | 日期 | 变更 |
| --- | --- | --- |
| v1.5 | 2026-11-30 | 新增写字场景：`write.py`（握笔 → 起笔位 → 横竖撇捺点 → 收笔 → 松笔，支持单独调用某一笔）；`motion.py` 增加 10 个写字相关方法（`finger_pen`、`write_to_start/lift/to_end`、`write_stroke`、`write_heng/shu/pie/na/dian`、`_write_move`）；`settings.yaml` 新增 14 个写字键（`writeVelocity`、`writeStart/Lift/End`、五笔的 `Start/End`），**值全部留空待标定** |
| v1.4 | 2026-11-30 | 裁剪 `settings.yaml`：按 `motion.py` 实际读取的键从 55 个精简到 28 个（369 → 179 行），删除 `NextPoseRight`/`Then*PoseRight`/`EndPoseRight`/`InitialPoseLeft`/`ENDPoseLeft`/`MiddlePoseRight`/`ArmVelocityFire`/`dumbbell*`/`grapes*`/`scan_barcode1/5/6`/`scan_barcode35`/`scan_barcodeR1`/`scan_barcodeR35`/`xuan`/`led1`/`led6`；保留键的值与顺序经脚本校验完全一致，原文件备份为 `settings.yaml.bak` |
| v1.3 | 2026-11-30 | 修复 `motion.py` 配置加载：改用 `__file__` 定位 `settings.yaml` 并显式 UTF-8 打开，任意工作目录均可运行（原硬编码相对路径在 `2ndHandDemo\2ndHandDemo` 目录下直接运行会 `FileNotFoundError`）；同步更新 §7 运行说明与 §8 风险清单 |
| v1.2 | 2026-11-30 | 代码瘦身：`motion.py` 665 → 343 行，`ArmHand` 由 76 个方法精简到 44 个（删除 32 个无调用方法与 21 个无效配置读取：`NextPoseRight`、`Then*PoseRight`、`EndPoseRight`、`InitialPoseLeft`、`ENDPoseLeft`、`MiddlePoseRight`、`dumbbell*`、`scan_barcode1/5/6`、`xuan`、`led1/6` 等），另清理 90 行注释死代码；`led.py` / `water.py` 合并左右臂重复分支并修复左臂引用错误；4 个场景脚本清理无用 import 与注释；同步更新本文档的方法表、行数与风险清单 |
| v1.1 | 2026-11-30 | 项目删除 `main.py`、`hand.py`、`vibration.py`：移除三者的目录条目与入口脚本行、移除 `keyboard` 依赖与键盘交互说明、新增死代码清单（§8）、安全提示改为「全部脚本无自动急停」；同时修正 v1.0 中「`adjusted_data` 未被使用」的错误结论 |
| v1.0 | 2026-11-30 | 初版：目录结构、技术栈、四层架构、核心模块、执行链路、运行方式、风险与改进建议 |
