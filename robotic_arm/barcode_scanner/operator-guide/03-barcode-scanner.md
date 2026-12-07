# scan_barcode.py 操作手册

> 让机械臂在三个点位之间来回移动、配合手指开合做「扫描/擦拭」循环演示。左右臂都能用，脚本会自动识别在线的是哪一侧。跑通大约 15 分钟。

## 1. 这个脚本能做什么

- 自动判断现在连的是左臂（`192.168.1.18`）还是右臂（`192.168.1.19`）。
- 松手 → 手指做一个「捏住」的初始姿态 → 在两个提示点各按一次回车。
- 之后进入**无限循环**：`scan_barcode2 → scan_barcode3 → scan_barcode4` 三个点位来回走，每到一个点手指开合一次，每个点停留 3 秒。
- 左臂和右臂用的是两套不同的点位（`scan_barcode2/3/4` 给左臂，`scan_barcodeR2/R3/R4` 给右臂），速度也不同（左臂 25、右臂 30）。
- 循环不会自己结束，只能按 `Ctrl+C`。

## 2. 运行前准备

### 2.1 硬件准备

1. 机械臂上电并已使能，示教器无红色报错。
2. 电脑与机械臂同网段，`ping` 通目标 IP。
3. 灵巧手线插在机械臂末端 RS485 接口，插紧。
4. **清空机械臂在三个点位之间扫过的整个区域**。这个脚本会让机械臂在较大范围内往复移动，比手势演示危险得多。
5. 如果扫描的是真实物体（纸面、屏幕），先确认物体固定牢靠，不会被手指带跑。

### 2.2 软件准备

1. Python 3.10。
2. 安装依赖：

```powershell
python -m pip install pyyaml requests
```

3. 确认网络（下面按右臂举例，左臂把 IP 换成 `192.168.1.18`）：

```powershell
ping 192.168.1.19
```

### 2.3 文件准备

| 文件 | 作用 |
| --- | --- |
| `scan_barcode.py` | 本手册的入口脚本 |
| `motion.py` | 提供 `ArmHand` 与 `scan_barcode2/3/4`、`finger_scan_barcode`、`finger_scan_barcode1` 等方法 |
| `settings.yaml` | 必须包含 `scan_barcode2`、`scan_barcode3`、`scan_barcode4`、`scan_barcodeR2`、`scan_barcodeR3`、`scan_barcodeR4` 六个位姿键 |
| `robotic_arm_package\` | 官方 SDK 目录，不要改动 |

六个位姿键在 `settings.yaml` 中的行号：`scan_barcode2` 第 42 行、`scan_barcode3` 第 49 行、`scan_barcode4` 第 56 行、`scan_barcodeR2` 第 64 行、`scan_barcodeR3` 第 71 行、`scan_barcodeR4` 第 78 行。

## 3. 运行步骤

1. 进入代码目录：

```powershell
cd robotic_arm/barcode_scanner
```

2. 启动脚本：

```powershell
python scan_barcode.py
```

3. 你会看到的第一段输出：

```
成功加载配置文件: ./settings.yaml
尝试检测机械臂类型...
左臂IP: 192.168.1.18
右臂IP: 192.168.1.19
无法连接到 192.168.1.18: HTTPConnectionPool(host='192.168.1.18', port=80): Max retries exceeded ...
成功连接到机械臂: 192.168.1.19
检测到右臂
最终确定的机械臂类型: right
右臂初始化完成
执行right臂扫描动作
```

> 「无法连接到 192.168.1.18」这条是正常的：脚本总是先探测左臂。两条 IP 都连不上才是故障（见第 8 节）。

4. 随后机械臂会先松手（`set_release_pose()`），控制台出现提示：

```
Confirm the workspace is clear and press Enter to continue:
```

5. 按回车，手指捏合到扫描姿态（`finger_scan_barcode()`），控制台再次出现提示：

```
Confirm the workspace is clear and press Enter to continue:
```

6. 再按一次回车，机械臂先移动到扫描起点，然后开始自动循环，不需要再按任何键。

7. 想停止，按 `Ctrl+C`。

## 4. 运行中如何交互

- 只有两个等待点，提示文字都是 `Confirm the workspace is clear and press Enter to continue:`（代码里就是 `input(...)`，不是编号也不是指令）。
- 等待时直接按回车即可，输入任何内容都会被忽略，输入什么都不会改变动作。
- 第一次回车前的状态：手指已松手，机械臂还没移动。
- 第二次回车前的状态：手指已捏合，机械臂还没移动。
- 第二次回车之后**再也没有交互点**，机械臂会一直循环，只能 `Ctrl+C` 或断电。
- `Ctrl+C` 只是停止 Python 发指令，机械臂不会主动停止、不会回位，可能停在任意点位。

## 5. 动作流程拆解

### 5.1 起步阶段（左右臂共用）

| 顺序 | 做什么 | 代码位置 |
| --- | --- | --- |
| 1 | 读 `settings.yaml` | `scan_barcode.py` 第 17 行 `load_settings()` |
| 2 | 探测左臂再探测右臂 | 第 57 行 `detect_arm_type()` |
| 3 | 按结果创建 `ArmHand('Left')` 或 `ArmHand('Right')`，开 Modbus、写寄存器 901=1 | 第 80 行 `robot_init()` |
| 4 | 打印 `执行{arm_type}臂扫描动作` 并分发到 `scan_barcode_left()` / `scan_barcode_right()` | 第 100 行 `scan_barcode()` |

### 5.2 起始动作（左右一致）

| 顺序 | 动作 | 调用函数 | 手指/位姿 | 是否等待 |
| --- | --- | --- | --- | --- |
| 1 | 松手 | `set_release_pose()` | 手指 `[1,100,1,1,1,1]` | 否 |
| 2 | 停等 | — | — | 是，提示 `Confirm the workspace is clear and press Enter to continue:` |
| 3 | 手指捏合 | `finger_scan_barcode()` | 手指 `[60,80,10,90,90,90]` | 否 |
| 4 | 停等 | — | — | 是，提示 `Confirm the workspace is clear and press Enter to continue:` |
| 5 | 移到扫描点 2 | `scan_barcode2()` | 左臂 `scan_barcode2` / 右臂 `scan_barcodeR2` | 否 |
| 6 | 手指张开一点 | `finger_scan_barcode1()` | 手指 `[60,80,80,90,90,90]` | 否 |

### 5.3 循环体（每轮 12 秒 + 运动耗时，无限重复）

| 顺序 | 动作 | 调用函数 | 位姿键（左 / 右） | 速度（左 / 右） | 停留 |
| --- | --- | --- | --- | --- | --- |
| 1 | 移到扫描点 2 | `scan_barcode2()` | `scan_barcode2` / `scan_barcodeR2` | 25 / 30 | — |
| 2 | 手指张开一点 | `finger_scan_barcode1()` | — | — | — |
| 3 | 等待 | — | — | — | `time.sleep(3)` |
| 4 | 手指捏合 | `finger_scan_barcode()` | — | — | — |
| 5 | 等待 | — | — | — | `time.sleep(1)` |
| 6 | 移到扫描点 3 | `scan_barcode3()` | `scan_barcode3` / `scan_barcodeR3` | 25 / 30 | — |
| 7 | 手指张开一点 | `finger_scan_barcode1()` | — | — | — |
| 8 | 等待 | — | — | — | `time.sleep(3)` |
| 9 | 手指捏合 | `finger_scan_barcode()` | — | — | — |
| 10 | 等待 | — | — | — | `time.sleep(1)` |
| 11 | 移到扫描点 4 | `scan_barcode4()` | `scan_barcode4` / `scan_barcodeR4` | 25 / 30 | — |
| 12 | 手指张开一点 | `finger_scan_barcode1()` | — | — | — |
| 13 | 等待 | — | — | — | `time.sleep(3)` |
| 14 | 手指捏合 | `finger_scan_barcode()` | — | — | — |
| 15 | 等待 | — | — | — | `time.sleep(1)` |
| 16 | 回到第 1 步 | — | — | — | — |

> 注意：`scan_barcode_left()` / `scan_barcode_right()` 在进入 `while True` 之前已经调用过一次 `scan_barcode2()`，进入循环第一件事又是 `scan_barcode2()`，所以看起来是「在点 2 停了两次」。

### 5.4 位姿数值（`[x, y, z, rx, ry, rz]`，米 / 弧度）

| 位姿键 | x | y | z | rx | ry | rz |
| --- | --- | --- | --- | --- | --- | --- |
| `scan_barcode2`（左） | -0.334 | 0.051 | 0.067 | -1.583 | 0.206 | 0.841 |
| `scan_barcode3`（左） | -0.251 | -0.044 | 0.066 | -1.697 | 0.383 | 0.984 |
| `scan_barcode4`（左） | -0.230 | 0.096 | 0.180 | -2.582 | 0.079 | -0.35 |
| `scan_barcodeR2`（右） | -0.259 | -0.283 | 0.187 | 2.637 | 0.184 | 0.007 |
| `scan_barcodeR3`（右） | -0.259 | -0.007 | 0.187 | 2.637 | 0.184 | 0.007 |
| `scan_barcodeR4`（右） | -0.259 | 0.200 | 0.187 | 2.637 | 0.184 | 0.007 |

右臂三个点只有 y 在变（-0.283 → -0.007 → 0.200），是横向扫描；左臂三个点的 x、y、z、姿态都在变，是斜向扫描。

## 6. 函数逐个说明

### 6.1 `scan_barcode.py` 里的 `Robot` 类

| 函数名 | 作用 | 参数 | 新手注意点 |
| --- | --- | --- | --- |
| `__init__` | 建对象、加载配置、初始化机械臂 | 无 | 一创建就联网并开始检测 |
| `load_settings` | 依次尝试 `2ndHandDemo/2ndHandDemo/settings.yaml`、`./settings.yaml`、`../settings.yaml`、`settings.yaml` | 无 | 成功打印 `成功加载配置文件: 路径`，都失败打印 `未找到配置文件，使用默认设置` |
| `test_arm_connection` | `requests.get("http://IP/", timeout=2)`，状态码 200 算在线 | `ip_address` | 只探测 Web 端口，通不代表一定能运动 |
| `detect_arm_type` | 先左后右探测，返回 `'left'` / `'right'` | 无 | 两条都不通时返回 `None`，不会报错 |
| `robot_init` | 按检测结果只初始化一侧 `ArmHand` | 无 | 初始化失败只打印 `左臂初始化失败: ...` / `右臂初始化失败: ...`，脚本继续往下跑 |
| `scan_barcode` | 打印 `执行{arm_type}臂扫描动作` 并分发 | 无 | `arm_type` 为 `None` 时走右臂分支 |
| `scan_barcode_left` | 左臂扫描：起始 2 次等待 + 无限循环 | 无 | 死循环写在这个方法里，方法不会返回 |
| `scan_barcode_right` | 右臂扫描：逻辑与左臂完全相同，只是点位不同 | 无 | 复制粘贴式实现，改左臂时记得同步改右臂 |

### 6.2 用到的 `motion.py` 方法（`ArmHand`）

| 函数名 | 作用 | 参数 | 新手注意点 |
| --- | --- | --- | --- |
| `__init__(hand_side)` | 连机械臂、开 Modbus、写寄存器 901=1 使能灵巧手 | `'Left'` / `'Right'` | 波特率 460800，设备地址 127 |
| `set_release_pose()` | 松手 `[1,100,1,1,1,1]` | 无 | 左右臂取值相同 |
| `finger_scan_barcode()` | 扫描「捏合」姿态 `[60,80,10,90,90,90]` | 无 | 食指收到 10，其余保持弯曲 |
| `finger_scan_barcode1()` | 扫描「张开一点」姿态 `[60,80,80,90,90,90]` | 无 | 与上一个只差食指（10 → 80） |
| `scan_barcode2()` | 移到点 2 | 无 | 左臂 25%、右臂 30% 速度，硬编码在方法里 |
| `scan_barcode3()` | 移到点 3 | 无 | 同上 |
| `scan_barcode4()` | 移到点 4 | 无 | 左臂会明显抬到 z=0.180 |
| `finger_control(finger_data)` | 底层手指写入，寄存器 1070 起 3 个寄存器 | 6 个 0–100 整数 | 顺序 `[拇指根, 拇指尖, 食指, 中指, 无名指, 小指]`，0 张开 100 闭合 |

## 7. 想改动作/调参数怎么办

- 改右臂扫描范围（最常用）：改 `settings.yaml` 第 64–84 行的 `scan_barcodeR2` / `scan_barcodeR3` / `scan_barcodeR4`。格式固定为 6 个浮点数：

```yaml
scan_barcodeR2:
- -0.259
- -0.283
- 0.187
- 2.637
- 0.184
- 0.007
```

顺序是 `[x, y, z, rx, ry, rz]`，前三个单位**米**，后三个单位**弧度**。新手只改 y 或 x 就能改变扫描宽度，一次改 0.01~0.02 米。
- 改左臂扫描范围：改 `settings.yaml` 第 42–62 行的 `scan_barcode2` / `scan_barcode3` / `scan_barcode4`。
- 改停留时间：改 `scan_barcode.py` 第 118–130 行左臂、第 142–154 行右臂里的 `time.sleep(3)` 和 `time.sleep(1)`，单位是秒。
- 改运动速度：`settings.yaml` 里的 `ArmVelocity` **对这个脚本无效**。速度硬编码在 `motion.py` 第 136–152 行的 `scan_barcode2/scan_barcode3/scan_barcode4` 方法里，`v=25` 是左臂、`v=30` 是右臂。想让手臂慢一点，把这两个数字改小。
- 改手指开合程度：改 `motion.py` 第 276–284 行 `finger_scan_barcode()` / `finger_scan_barcode1()` 里的 `finger_data`，两个列表只差第三个数字（食指）。
- 想加一个扫描点：先按上面格式在 `settings.yaml` 加键（例如 `scan_barcodeR5`），再在 `motion.py` 顶部读取该键、仿照第 148 行写一个 `scan_barcode5()`，最后在 `scan_barcode.py` 循环里插入调用。
- 想改交互提示：改 `scan_barcode.py` 第 110/112 行（左臂）与第 134/136 行（右臂）的 `input(...)`。
- 想改 IP：改 `settings.yaml` 第 3 行 `RoboticLeftArmIP`、第 4 行 `RoboticRightArmIP`。

## 8. 常见报错与解决

| 报错信息 | 原因 | 解决办法 |
| --- | --- | --- |
| `无法连接到 192.168.1.18: ...` 之后又 `无法连接到 192.168.1.19: ...` | 两条 IP 都不通 | `ping` 两端确认网络；核对 `settings.yaml` 第 3、4 行 IP |
| `最终确定的机械臂类型: None` | 检测失败返回 `None`，随后会走右臂分支并初始化失败 | 网络恢复后重跑；出现这行不要再继续按回车 |
| `AttributeError: 'NoneType' object has no attribute 'set_release_pose'` | 初始化失败，`left_arm_hand` / `right_arm_hand` 仍是 `None` | 检查网线、IP、机械臂电源，重启脚本 |
| `左臂初始化失败: ...` / `右臂初始化失败: ...` | 网络通但 SDK 建连失败（控制器忙、端口占用、未使能） | 关闭其他演示脚本；重启机械臂后重试 |
| `未找到配置文件，使用默认设置` | 当前目录找不到 `settings.yaml`，后续 `motion.py` 会直接抛错 | `cd robotic_arm/barcode_scanner` 后运行 |
| `FileNotFoundError: ... settings.yaml` | `settings.yaml` 被删或改名 | 恢复该文件（同目录有 `settings.yaml.bak`） |
| `KeyError: 'scan_barcodeR2'` | `settings.yaml` 缺键或被改名 | 按 `motion.py` 第 41–43 行的键名补回 |
| `ModuleNotFoundError: No module named 'yaml'` | 没装 pyyaml | `python -m pip install pyyaml` |
| `ModuleNotFoundError: No module named 'requests'` | 没装 requests | `python -m pip install requests` |
| `KeyboardInterrupt` | 你自己按了 `Ctrl+C` | 正常退出方式；注意机械臂会停在原地不回位 |
| 提示 `Confirm the workspace is clear and press Enter to continue:` 之后按回车，**机械臂不动** | 未使能、速度太低、点位与前一个点几乎相同 | 看示教器报错；确认点位之间坐标有差异（可对比第 5.4 节表格） |
| 机械臂在动但**手指不动** | RS485 未通、灵巧手未使能、寄存器 901 未写入 | 检查末端连线；重启脚本让初始化重做一次 |

## 9. 安全提示

1. 本项目**没有自动急停**，`Ctrl+C` 不会让机械臂主动停止或回位。
2. 这个脚本是**无限循环 + 大范围运动**，是整个项目里风险较高的一个，必须有人全程盯着。
3. 运行前把三个点位之间扫过的区域完全清空，尤其注意桌面上的杯子、线缆、工具。
4. 手边保留能立刻断电的开关。第一次运行把速度调到 10 左右先试一段。
5. 手指在循环中会反复开合，不要去摸手指，也不要把纸巾等软物塞进手指之间。
6. 长时间无人值守时不要让它自己循环运行。

> 返回目录：[README.md](README.md)
