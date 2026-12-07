# paper.py 操作手册

> 让右臂用三根手指捏住纸巾并抬起来的四步演示脚本，全程固定使用右臂，不做左右臂自动识别。适合已经用 `gesture.py` 验证过连线的同学，跑通大约 10 分钟。

## 1. 这个脚本能做什么

- 只控制**右臂**（`settings.yaml` 里的 `RoboticRightArmIP`，默认 `192.168.1.19`），不会去连左臂。
- 一共 6 个动作：松手 → 移到纸巾上方 → 下压贴住纸巾 → 三指合拢夹住 → 横向收手 → 垂直抬起。
- 中间停 2 次，等你按回车确认。
- 跑完一次脚本就结束，不会循环。
- 脚本没有加载配置、没有检测机械臂的逻辑，配置由 `motion.py` 在被 import 时读取。

## 2. 运行前准备

### 2.1 硬件准备

1. 右臂上电并处于已使能状态（示教器上不显示红色报错）。
2. 电脑与右臂同网段，`ping 192.168.1.19` 能通。
3. 灵巧手线插在右臂末端 RS485 接口，插紧。
4. **在机械臂工作空间内摆好纸巾**：纸巾要放在 `paper1Right` / `paper2Right` 两个位姿对应的实际位置上，否则手指会抓空或撞到桌面。
5. 桌面保持整平，纸巾不要压在别的物体上。

### 2.2 软件准备

1. Python 3.10。
2. 安装依赖（`paper.py` 本身只用 `yaml`，由 `motion.py` 间接使用；装上这两个库最省事）：

```powershell
python -m pip install pyyaml requests
```

3. 确认网络：

```powershell
ping 192.168.1.19
```

### 2.3 文件准备

| 文件 | 作用 |
| --- | --- |
| `paper.py` | 本手册的入口脚本 |
| `motion.py` | 提供 `ArmHand` 类与 `loose_ball` / `move_paper1~4` / `finger_paper` 方法 |
| `settings.yaml` | 必须存在，且要有 `paper1Right`~`paper4Right`、`ArmVelocity`、`RoboticRightArmIP` 这些键 |
| `robotic_arm_package\` | 官方 SDK 目录，不要改动 |

四个位姿键在 `settings.yaml` 中的行号：`paper1Right` 第 14 行、`paper2Right` 第 21 行、`paper3Right` 第 28 行、`paper4Right` 第 35 行。

## 3. 运行步骤

1. 进入代码目录：

```powershell
cd d:\text\2ndHandDemo\2ndHandDemo
```

2. 启动脚本：

```powershell
python paper.py
```

3. 你会看到什么：**控制台不会有「成功加载配置文件」「检测到右臂」这类输出**（这是 `paper.py` 与其他脚本最大的区别，因为它不写这些打印）。正常情况下，启动后机械臂会先张开手、随即开始移动到纸巾上方，然后控制台出现提示：

```
按回车键右手开始抓纸巾
```

4. 确认机械臂已经停稳、位置合适后，按回车。机械臂会继续下压到抓取位。

5. 控制台再次出现同样的提示：

```
按回车键右手开始抓纸巾
```

6. 再次按回车。此后三指合拢、横向收手、垂直抬起三个动作会**连续自动完成**，中途不再等待。

7. 三个动作做完，脚本结束，回到 PowerShell 提示符。机械臂停在抬起位，手指保持夹紧。

> 想再跑一次，直接重新执行 `python paper.py`。注意脚本结束时不会自动松手，重跑前请先手动确认纸巾已被取下。

## 4. 运行中如何交互

- 只有两个等待点，都是同一句提示 `按回车键右手开始抓纸巾`。
- 等待时直接按回车（不需要输入数字或字母），回车后立即执行下一个动作。
- 第一次回车前：机械臂**已经**完成「松手 + 移动到纸巾上方」，此时它停在纸巾上方不动。
- 第二次回车前：机械臂**已经**完成「下压到抓取位」，此时手指还没合拢。
- 同一句提示出现第二次不是出错，是代码里写了两次相同的 `input()` 文字。
- `Ctrl+C` 可以中断，但机械臂会停在当前位置，手指保持当时姿态，不会自动张开或回位。

## 5. 动作流程拆解

| 顺序 | 动作含义 | 调用函数 | 针对右臂的位姿键 | 速度 | 是否等待回车 |
| --- | --- | --- | --- | --- | --- |
| 1 | 初始化右臂：连网、开 Modbus、写寄存器 901=1 使能灵巧手 | `ArmHand('Right')` | — | — | 否 |
| 2 | 松手，只让拇指梢张开（`[1,100,1,1,1,1]`） | `loose_ball()` | — | — | 否 |
| 3 | 移到纸巾上方 | `move_paper1()` | `paper1Right` | `ArmVelocity` = 40 | 否 |
| 4 | 停等 | — | — | — | 是，提示 `按回车键右手开始抓纸巾` |
| 5 | 下压贴近纸巾 | `move_paper2()` | `paper2Right` | `ArmVelocity` = 40 | 否 |
| 6 | 停等 | — | — | — | 是，提示 `按回车键右手开始抓纸巾` |
| 7 | 三指合拢夹住纸巾（`[100,100,100,0,0,0]`） | `finger_paper()` | — | — | 否 |
| 8 | 横向收手 | `move_paper3()` | `paper3Right` | `ArmVelocity` = 40 | 否 |
| 9 | 垂直抬起 | `move_paper4()` | `paper4Right` | `ArmVelocity` = 40 | 否 |

位姿数值（`[x, y, z, rx, ry, rz]`，米 / 弧度）：

| 位姿键 | x | y | z | rx | ry | rz |
| --- | --- | --- | --- | --- | --- | --- |
| `paper1Right` | -0.471 | 0.143 | 0.126 | -1.85 | -0.328 | 2.5 |
| `paper2Right` | -0.484 | 0.055 | 0.085 | -2.002 | -0.628 | 2.817 |
| `paper3Right` | -0.483 | 0.051 | 0.090 | -1.957 | -0.554 | 2.782 |
| `paper4Right` | -0.483 | 0.051 | 0.247 | -1.957 | -0.554 | 2.782 |

可以看出来：`paper1 → paper2` 是下压（z 从 0.126 降到 0.085），`paper3` 与 `paper2` 高度基本相同（z 0.090），`paper4` 是抬起（z 0.247）。

## 6. 函数逐个说明

### 6.1 `paper.py` 里的 `Robot` 类

| 函数名 | 作用 | 参数 | 新手注意点 |
| --- | --- | --- | --- |
| `__init__` | 建对象后立刻调用 `robot_init()` | 无 | 只要运行脚本就会连机械臂，没有「先问你先连哪只手」的步骤 |
| `robot_init` | 直接创建 `ArmHand('Right')` | 无 | 固定右臂，**没有** `detect_arm_type`，也没有 try/except；连不上会直接抛异常退出 |
| `dual_arm_pinch_paper` | 抓纸巾主流程，6 个动作 + 2 次等待 | 无 | 名字里有 `dual_arm`（双臂）但实际只驱动右臂；方法名与代码行为不一致，不要被名字误导 |

### 6.2 用到的 `motion.py` 方法（`ArmHand`）

| 函数名 | 作用 | 参数 | 新手注意点 |
| --- | --- | --- | --- |
| `__init__(hand_side)` | 连接机械臂、配置 Modbus、写寄存器 901=1 | `'Right'` | 传 `'Left'` 会用左臂 IP，但 `paper.py` 不会传 |
| `loose_ball()` | 松手姿态 `[1,100,1,1,1,1]` | 无 | 只有拇指梢闭合，其余手指基本张开 |
| `move_paper1()` | 移动到 `paper1Right` | 无 | 左臂分支走 `MiddlePoseLeft`，实际用不到 |
| `move_paper2()` | 移动到 `paper2Right` | 无 | 位姿里 y、z 都变小，是往纸巾上压 |
| `move_paper3()` | 移动到 `paper3Right` | 无 | 夹住之后的小幅移动，不要在这里松手 |
| `move_paper4()` | 移动到 `paper4Right` | 无 | z 抬到 0.247，是抬起动作 |
| `finger_paper()` | 三指夹持 `[100,100,100,0,0,0]` | 无 | 拇指根、拇指尖、食指闭合，中指/无名指/小指张开 |
| `finger_control(finger_data)` | 底层手指写入，寄存器 1070 起 3 个寄存器 | 6 个 0–100 整数 | 值越界或不是 6 个会抛 `ValueError` |

## 7. 想改动作/调参数怎么办

- 抓取位置偏了：改 `settings.yaml` 第 14–41 行的四个键。格式固定为 6 个浮点数，例如：

```yaml
paper1Right:
- -0.471
- 0.143
- 0.126
- -1.85
- -0.328
- 2.5
```

顺序必须是 `[x, y, z, rx, ry, rz]`，前三个单位**米**，后三个单位**弧度**。新手建议只微调前三个（平移），一次改 0.005~0.01 米，改完跑一次看结果。
- 想改速度：改 `settings.yaml` 第 5 行 `ArmVelocity: 40`（单位是百分比，数值越大越快）。调试阶段建议不超过 20，确认位姿正确后再调高。
- 想改右臂 IP：改 `settings.yaml` 第 4 行 `RoboticRightArmIP`。
- 想改交互提示文字或增删等待点：改 `paper.py` 第 16 行和第 18 行的 `input("按回车键右手开始抓纸巾")`。
- 想改动作顺序：改 `paper.py` 第 13–21 行的 `dual_arm_pinch_paper()`，一行一个动作，照抄一行就能插入一个动作。
- 想改夹持力度（手指合拢程度）：改 `motion.py` 第 417–420 行 `finger_paper()` 里的 `finger_data = [100, 100, 100, 0, 0, 0]`，数值越小夹得越松。
- 具体到代码里看哪一行：`move_paper1` 在 `motion.py` 第 112 行、`move_paper2` 第 118 行、`move_paper3` 第 124 行、`move_paper4` 第 130 行，这四个方法里的 `Movel_Cmd(pose=..., v=ArmVelocity, ...)` 就是真正发运动指令的地方。

## 8. 常见报错与解决

| 报错信息 | 原因 | 解决办法 |
| --- | --- | --- |
| 启动后卡住不动、几秒后抛连接相关异常（`connect` / `timeout` 字样） | 右臂不在线：网线没插、IP 不对、机械臂没上电 | `ping 192.168.1.19`；不通就检查网线和 `settings.yaml` 第 4 行 IP |
| `FileNotFoundError: ... settings.yaml` | `motion.py` 按自身所在目录找 `settings.yaml`，文件缺失或改名 | 恢复 `d:\text\2ndHandDemo\2ndHandDemo\settings.yaml`（同目录有 `settings.yaml.bak` 可参考） |
| `KeyError: 'paper1Right'` | `settings.yaml` 里少了某个位姿键，或被改成了中文/拼错 | 对比 `motion.py` 第 19–22 行读取的 4 个键名，补回对应键 |
| `AttributeError: 'NoneType' object has no attribute 'move_paper1'` | 代码被改成调用左臂（`self.left_arm_hand.xxx`），但 `paper.py` 只初始化了 `right_arm_hand`，左边一直是 `None` | 改回 `self.right_arm_hand.xxx`；确实要用左臂就改成 `ArmHand('Left')` |
| `TypeError: 'NoneType' object is not subscriptable` | 某个位姿键在 `settings.yaml` 里留空（例如只写了 `paper4Right:` 后面没数值） | 给该键补上 6 个数字 |
| `ValueError: finger_data 必须包含6个值` | 手改了 `finger_paper()` 里的列表，个数不是 6 | 恢复成 6 个 0–100 的整数 |
| `ValueError: 手指 3 的百分比值超出范围 (0-100): 120` | 手改数值超过了 100 | 把数值改回 0–100 |
| `ModuleNotFoundError: No module named 'yaml'` | 没装 pyyaml | `python -m pip install pyyaml` |
| 有输出、也不报错，但**机械臂完全不动** | 未使能、没有运动权限、或者手指卡住导致 `block=True` 一直等 | 看示教器是否有报错；确认已上电使能；确认手指没被卡住；把 `ArmVelocity` 临时调大一点 |
| 机械臂到了位但**抓不到纸巾** | 纸巾位置与 `paper1Right`/`paper2Right` 不对应 | 手动把机械臂移到正确位置，读出位姿后更新这两个键 |

## 9. 安全提示

1. 本项目**没有自动急停**，`Ctrl+C` 中断后机械臂不会主动停止或回位，只是不再发新指令。
2. 这个脚本会真实移动机械臂，比 `gesture.py` 风险更高。第一次运行请把手放在总电源开关旁边。
3. 运行前确认纸巾位置与 `paper1Right`/`paper2Right` 位姿匹配，否则可能出现末端撞桌面的情况。
4. 调试位姿时先把 `ArmVelocity` 降到 10 左右，慢慢试，确认无误再提速。
5. 不要让手伸到末端执行器和桌面之间，`paper2Right` 的 z 只有 0.085 米，接近桌面。
6. 脚本结束不自动松手，取纸巾前先确认机械臂已完全停稳。

> 返回目录：[README.md](README.md)
