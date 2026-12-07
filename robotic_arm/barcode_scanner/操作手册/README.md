# 机械臂演示项目 · 新手上手总目录

> 这是一套睿尔曼 RM65 六轴机械臂 + 六自由度灵巧手的演示脚本集合。每条机械臂动作由「位姿数据（`settings.yaml`）+ 控制方法（`motion.py`）+ 场景流程（各场景 `.py`）」三部分组成。
> 如果你是第一次接触，**按本文第 2 节的顺序做一遍**，再去读具体脚本的手册。

---

## 1. 项目由哪些部分组成

| 层次 | 文件 | 你要不要改 |
| --- | --- | --- |
| 数据层 | `settings.yaml` | 要改。动作位置、速度都从这里调 |
| 控制层 | `motion.py` | 少改。里面是 `ArmHand` 类，封装了所有动作 |
| 场景层 | `gesture.py` / `paper.py` / `saomiao.py` / `water.py` / `led.py` / `write.py` | 要改。决定动作顺序和交互 |
| 实验脚本 | `wrist_rotate.py` | 按需。目前缺配置文件，跑不通 |
| 官方 SDK | `robotic_arm_package\` | **不要改**。睿尔曼官方库 |
| 独立子项目 | `brainco_bci_rmrevo2\` | 单独的入口与配置，见 [10 号文档](10-brainco_bci-脑机视觉控制.md) |
| 备份 | `settings.yaml.bak` | 不要改。裁剪配置前的旧数据 |

---

## 2. 五分钟上手

### 第 1 步：确认软件环境

```powershell
cd d:\text\2ndHandDemo\2ndHandDemo
python --version
pip install pyyaml requests
```

### 第 2 步：确认硬件连通

机械臂上电 → 插好网线 → 在 PowerShell 里 ping：

```powershell
ping 192.168.1.18    # 左臂
ping 192.168.1.19    # 右臂
```

哪个能通，脚本就会自动连哪一侧（`paper.py` 例外，它固定用右臂）。

### 第 3 步：只验证配置，不动机械臂

```powershell
python -c "import motion; print('配置键数:', len(motion.settings_config)); print('速度:', motion.ArmVelocity)"
```

看到键数和速度就说明文件、依赖、yaml 都正常。**这一步断开机械臂电源也能跑。**

### 第 4 步：跑第一个场景（建议从手势开始）

```powershell
python gesture.py
```

按提示按回车，观察手臂动作。跑通这一条，其它脚本的运行方式完全一致。

### 第 5 步：按需读手册

先读 `08-settings-配置说明.md`（改位置全靠它），再读你要用的那个场景手册。

---

## 3. 文档索引

| 序号 | 文档 | 讲什么 | 建议什么时候读 |
| --- | --- | --- | --- |
| 01 | [gesture.py 手势演示](01-gesture-手势演示.md) | 12 种手势姿态循环播放 | 第一次跑通时 |
| 02 | [paper.py 抓纸](02-paper-抓纸.md) | 纸巾/A4 纸四步抓取，固定右臂 | 要复现抓取动作时 |
| 03 | [saomiao.py 扫描](03-saomiao-扫描.md) | 左右扫描循环 + 手指开合 | 做巡检类动作时 |
| 04 | [water.py 倒水](04-water-倒水.md) | 倒水全流程，含两次人工确认 | 做倒水/倾倒类动作时 |
| 05 | [led.py 指示动作](05-led-指示动作.md) | LED 指示动作与手指姿态交替 | 做展示类动作时 |
| 06 | [write.py 写字](06-write-写字.md) | 臂带手按点位写字轨迹 | 做书写演示时（先看第 10 节限制） |
| 07 | [motion.py 核心库说明](07-motion-核心库说明.md) | `ArmHand` 全部方法、手指寄存器原理 | 想加新动作时 |
| 08 | [settings.yaml 配置说明](08-settings-配置说明.md) | 37 个键逐个解释、位姿格式、改法 | **改位置之前必读** |
| 09 | [wrist_rotate.py 腕部旋转](09-wrist_rotate-腕部旋转.md) | 末端关节 ±90° 往复，含缺失配置的创建方法 | 要单独转腕时 |
| 10 | [brainco_bci_rmrevo2 脑机视觉控制](10-brainco_bci-脑机视觉控制.md) | 独立子项目：RealSense + YOLO 分割 + 手眼标定 + 自动倒水 | 要做视觉引导抓取时 |

另有面向开发者/培训的两份文档：

- [代码培训文档.md](../代码培训文档.md)：代码级培训教材，讲架构、概念、逐模块精读、可复制模板与练习题
- [项目概览.md](../项目概览.md)：架构、执行链路、风险清单速查
- [RM65-6FB-V技术资料.md](../RM65-6FB-V技术资料.md)：硬件参数、MDH 模型、工作空间、奇异点、负载曲线

---

## 4. 脚本速查表

| 脚本 | 臂的选择 | 是否循环 | 动作数量 | 备注 |
| --- | --- | --- | --- | --- |
| `gesture.py` | 自动识别 | 是（无限循环） | 12 种手势 | 右臂只做"张开/抓球/张开"，其余 12 种在左臂分支 |
| `paper.py` | **固定右臂** | 否 | 7 个动作 | 2 次回车确认，最后一个动作后结束 |
| `saomiao.py` | 自动识别 | 是 | 扫描 3 点位往复 | 速度硬编码，左 25 / 右 30 |
| `water.py` | 自动适配 | 否 | 8 个动作 | 有两次 `input("111")` 人工确认 |
| `led.py` | 自动适配 | 是 | 10 个动作 | 带 1~4 秒停顿 |
| `write.py` | 自动识别 | 否 | 3 个手指姿态 + 10 个点位 | 共 11 次回车；`write*` 仅左臂生效 |
| `wrist_rotate.py` | 单臂 | 否 | 2 步 | 缺 `wrist_rotate\settings1.yaml`，需先创建 |
| `brainco_bci_rmrevo2\` | **独立子项目** | 是 | 视觉闭环 | RealSense + YOLO 分割 + 手眼标定，自带入口 `main.py`，与上表脚本互不影响 |

---

## 5. 所有脚本通用的运行流程

1. 上电、插网线、`ping` 通。
2. `cd d:\text\2ndHandDemo\2ndHandDemo`。
3. `python 脚本名.py`。
4. 看到 `成功加载配置文件` + `检测到左臂/右臂` + `XX臂初始化完成` 才算真正连上。
5. 之后按屏幕提示反复按**回车**推进，每条动作之间都会停住等你。
6. 脚本正常结束会回到命令行；中途退出按 `Ctrl+C`。

> 提示：脚本现在按自身文件位置读取 `settings.yaml`，所以在任何目录运行都能找到配置；但仍建议固定用上面这个目录，避免多个副本改混。

---

## 6. 通用排错速查

| 现象 | 先查什么 |
| --- | --- |
| `ModuleNotFoundError: No module named 'yaml'` | `pip install pyyaml requests` |
| `FileNotFoundError: settings.yaml` | 当前目录里有没有这个文件 |
| 打印"无法连接到 192.168.1.x" | 网线、IP、机械臂是否上电；`ping` 一下 |
| `最终确定的机械臂类型: None` | 两侧都 ping 不通，脚本会误当右臂继续，必须先修网络 |
| 回车后机械臂**完全不动也不报错** | 1) 是不是连了右臂而该方法只有左臂分支（`write*`）；2) 位姿值是否为 `None` |
| `TypeError: 'NoneType' object is not subscriptable` | 调用了空值位姿（目前只有 `write8` 是空的） |
| `AttributeError: 'NoneType' object has no attribute ...` | 手臂初始化失败，`left_arm_hand`/`right_arm_hand` 为 `None` |
| yaml 报 `ScannerError` / `ParserError` | 缩进用了 Tab、短横线后没空格、少了数字 |
| 手臂动作和预期差很多 | 改的是不是**重复定义的方法**（见 07 文档第 5.2 节说明） |

---

## 7. 安全须知（务必先读）

1. **本项目没有任何自动急停逻辑**，`Ctrl+C` 只停 Python 进程，机械臂会继续执行最后一条指令直到走完。
2. 真正的急停只有两个：**示教器急停按钮**、**直接断电**。
3. 第一次跑任何脚本，先把 `settings.yaml` 里的 `ArmVelocity` 改小（如 `10`），空场地低速验证轨迹。
4. 手不要放在机械臂活动范围内；长发、衣物远离关节。
5. 相邻点位姿态（`rx, ry, rz`）差异大时，机械臂会大角度翻转，务必先低速试。

---

## 8. 当前已知限制（2026-11 状态）

| 限制 | 影响 | 详见 |
| --- | --- | --- |
| `motion.py` 中 `write`~`write8` 只有左臂分支 | 接右臂时写字动作静默不执行 | 06 文档 10.1 |
| `motion.py` 中 `write2`/`write3`/`write4` 重复定义 | 改前面的定义无效，只有最后一处生效 | 06 文档 10.2、07 文档 5.2 |
| `settings.yaml` 中 `write8` 为空值 | 一旦调用就 `TypeError`，目前未被调用 | 06 文档、08 文档 |
| `write.py` 的握笔手指姿态写死在 `motion.py` | 想调松紧只能改代码，yaml 里调不了 | 06 文档 10.4 |
| `wrist_rotate.py` 缺 `wrist_rotate\settings1.yaml` | 脚本无法运行 | 09 文档 |
| `detect_arm_type()` 两侧都不通时返回 `None` | 不报错，直接当右臂初始化，问题被掩盖 | 07 文档第 8 节、01~06 文档排错表 |
| `paper.py` 的 `move_paper*` 左臂分支只是回 `MiddlePoseLeft` | 左臂不参与抓纸，属设计现状 | 07 文档 5.1 |
| `brainco_bci_rmrevo2` 子项目**没有任何脑机接口代码**，`bci` 只出现在目录名 | 实际能力是"视觉引导抓取"，不要按脑机接口预期使用 | 10 文档第 1、9 节 |
| `brainco_bci_rmrevo2` 子项目标定脚本会先清空 `images\` | 重复标定会丢失历史标定图，务必先备份 | 10 文档第 7 节 |

---

> 文档随代码更新；如果代码有改动而文档对不上，以代码为准，并请同步更新对应手册。
