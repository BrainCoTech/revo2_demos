# water.py 操作手册

> `water.py` 让机械臂带着灵巧手完成一套「松指 → 到倒水位 → 握紧 → 倾倒 → 停 3 秒 → 复位」的倒水演示动作。适合第一次接触本项目的新手，按本文走一遍大约 10 分钟能跑通（不含接线与网络排查）。

## 1. 这个脚本能做什么

- 自动识别当前接的是左臂还是右臂（左臂 `192.168.1.18`，右臂 `192.168.1.19`）。
- 连着灵巧手做一次完整的倒水流程：先松手、移动到倒水起点、抓握、倾倒再复位。
- 全流程只有 2 个「停一下等你按回车」的检查点，其余动作连续执行。
- 一共用到 `settings.yaml` 里的 4 个位姿键：`water`、`water1`、`water2`、`water3`。

这个脚本不会自动急停，也不会循环播放：跑完最后一步就结束。

## 2. 运行前准备

### 2.1 硬件准备

1. 睿尔曼 RM65 六轴机械臂（左臂或右臂，至少一台）上电，示教器或控制柜已启动。
2. 六自由度灵巧手已装在机械臂末端法兰上，手部通讯线（末端 RS485）插好。
3. 网线直连：电脑 IP 与机械臂同网段（`192.168.1.x`），电脑能 ping 通机械臂。
4. 桌面清空，只放要倒的水杯/瓶子；确认 `water`、`water1`、`water2`、`water3` 四个位姿之间机械臂不会撞到任何东西。
5. 手边留出断电开关或示教器急停按钮的位置。

### 2.2 软件准备

1. 安装 Python 3.10，确认版本：

```powershell
python --version
```

2. 安装依赖（只需一次）：

```powershell
pip install pyyaml requests
```

3. 检查依赖是否装好（不报错就是好了）：

```powershell
python -c "import yaml, requests; print('ok')"
```

### 2.3 文件准备

下面 4 项必须同时存在，缺一不可：

1. `d:\text\2ndHandDemo\2ndHandDemo\water.py`
2. `d:\text\2ndHandDemo\2ndHandDemo\motion.py`
3. `d:\text\2ndHandDemo\2ndHandDemo\settings.yaml`（有 `water`、`water1`、`water2`、`water3` 四个键）
4. `d:\text\2ndHandDemo\2ndHandDemo\robotic_arm_package\` 目录（官方 SDK，含 `libs\` 动态库，不要改）

小提示：`motion.py` 会按「自己所在目录」去找 `settings.yaml`，所以这两个文件必须放在同一个目录里。

## 3. 运行步骤

1. 打开 PowerShell，进入代码目录：

```powershell
cd d:\text\2ndHandDemo\2ndHandDemo
```

2. 确认机械臂在线（可选，看能不能通）：

```powershell
ping 192.168.1.18
```

3. 运行脚本：

```powershell
python water.py
```

4. 控制台正常会依次出现下面这些内容：

```
成功加载配置文件: ./settings.yaml
尝试检测机械臂类型...
左臂IP: 192.168.1.18
右臂IP: 192.168.1.19
成功连接到机械臂: 192.168.1.18
检测到左臂
最终确定的机械臂类型: left
左臂初始化完成
执行left臂倒水动作
```

（注释：`arm_type` 是英文小写，所以打印出来是 `执行left臂倒水动作`，看到 `left` 是正常现象。）

5. 看到 `111` 提示符时，按回车继续；整个流程会在第二个 `111` 之后跑完，脚本自动退出。

## 4. 运行中如何交互

| 出现的内容 | 什么时候出现 | 你要做什么 |
| --- | --- | --- |
| `111` | 第 1 次：到达 `water` 位姿、手指全闭合之后 | 先看一眼机械臂是否夹稳了杯子，再按回车 |
| `111` | 第 2 次：倾倒完成、停在 `water3` 位姿之后 | 确认姿势没问题，按回车让机械臂复位 |

- 这 9 个字符的提示只是 `input("111")` 的提示文字，不是让你输入 `111`，直接按回车即可。
- 程序在等你按回车时会停住不动。想退出就 `Ctrl+C`，但机械臂会停在原地不会主动回位（详见第 9 节）。

## 5. 动作流程拆解

| 步 | `water.py` 里的代码 | 机械臂/手实际做什么 | 用到的位姿键 / 速度 |
| --- | --- | --- | --- |
| 1 | `hand.loose_ball()` | 手指变成「只压拇指尖」的张开姿态 `[1, 100, 1, 1, 1, 1]` | 无位姿，只写手指寄存器 |
| 2 | `hand.water()` | 移动到倒水起始位 | `water`，左臂 v=25 / 右臂 v=20 |
| 3 | `hand.finger_water()` | 六指全部闭合 `[100, 100, 100, 100, 100, 100]`，表现为握紧 | 无位姿 |
| 4 | `input("111")` | 停住等你按回车 | — |
| 5 | `hand.water1()` | 移到 `water1`（y 从 -0.048 变为 -0.178，横向推进） | `water1`，v=25 / 20 |
| 6 | `hand.water2()` | 移到 `water2`（z 升到 0.383，抬起来倾杯） | `water2`，v=25 / 20 |
| 7 | `time.sleep(3)` | 停在 `water2` 保持 3 秒，模拟倒水 | — |
| 8 | `hand.water3()` | 移到 `water3`（z 降到 0.040，放低） | `water3`，v=25 / 20 |
| 9 | `input("111")` | 停住等你按回车 | — |
| 10 | `hand.finger_water2()` | 手指变成 `[0, 100, 0, 0, 0, 0]`，只留拇指尖压住 | 无位姿 |
| 11 | `hand.water()` | 回到 `water` 位姿，流程结束 | `water`，v=25 / 20 |

注意：4 个 water 位姿左、右臂共用同一组坐标（`settings.yaml` 里没有左右臂两套），**只有速度不同**（左 25、右 20）。

## 6. 函数逐个说明

### 6.1 `water.py` 中 `Robot` 类的方法

| 函数名 | 作用 | 参数 | 新手注意点 |
| --- | --- | --- | --- |
| `__init__` | 建对象时自动加载配置并初始化机械臂 | 无 | 一运行就会尝试连臂，接错网络会在这里就失败 |
| `load_settings` | 依次探测 4 个路径找 `settings.yaml`，找到就返回内容 | 无 | 找不到只打印「未找到配置文件，使用默认设置」但仍继续跑，后面会出错 |
| `test_arm_connection` | 用 `requests.get("http://{ip}/", timeout=2)` 探测机械臂是否在线，状态码 200 算在线 | `ip_address`：字符串 IP | 只是 HTTP 探测，探不到不代表一定没接臂，也可能是网页服务没开 |
| `detect_arm_type` | 先探左臂再探右臂，返回 `'left'` 或 `'right'` | 无 | 两台都不通时什么都不返回（`None`），程序会误当成右臂继续跑 |
| `robot_init` | 按检测结果只创建一侧的 `ArmHand`，并打印初始化结果 | 无 | 初始化失败只打印「左臂初始化失败: …」，不会中止程序 |
| `water` | 组织整个倒水动作顺序（第 5 节那张表） | 无 | `hand` 为 `None` 时打印「…臂未初始化!」并直接返回 |

### 6.2 `motion.py` 中被本脚本调用的 `ArmHand` 方法

| 函数名 | 作用 | 参数 | 新手注意点 |
| --- | --- | --- | --- |
| `ArmHand('Left')` / `ArmHand('Right')` | 连臂 + 打开 Modbus（端口 1，波特率 460800）+ 写寄存器 901=1 使能手 | `hand_side`：`Left` 或 `Right` | 构造成功才算手可用；寄存器 901 这一步写失败，手就不会动 |
| `finger_control` | 一次写入 6 个手指百分比 | `finger_data`：6 个 0~100 的数 | 内部会两两对调再写寄存器；长度不是 6 会抛 `ValueError("finger_data 必须包含6个值")` |
| `loose_ball` | 松手姿态 `[1, 100, 1, 1, 1, 1]` | 无 | 左右臂代码完全一样 |
| `water` | 回/到 `water` 位姿 | 无 | 左臂 25、右臂 20 速度 |
| `water1` / `water2` / `water3` | 分别到 `water1` / `water2` / `water3` 位姿 | 无 | 速度同上，不能在这个方法里改速度，要改 `motion.py` |
| `finger_water` | 六指全闭合 `[100]*6` | 无 | 用来「抓住」杯子，抓太紧可能顶到 |
| `finger_water2` | `[0, 100, 0, 0, 0, 0]` | 无 | 只留拇指尖，用于松开 |

## 7. 想改动作/调参数怎么办

1. **改速度**：打开 `d:\text\2ndHandDemo\2ndHandDemo\motion.py`，找 `def water`、`def water1`、`def water2`、`def water3`，改里面的 `v=25`（左臂）或 `v=20`（右臂）。数值范围 1~100，越小越慢。
2. **改位姿（手臂到哪）**：打开 `d:\text\2ndHandDemo\2ndHandDemo\settings.yaml`，改 `water`、`water1`、`water2`、`water3` 下面的 6 个数，顺序是 `[x, y, z, rx, ry, rz]`，位置单位米、姿态单位弧度。改完必须保持 6 行数字、缩进是两个空格加 `- `。
3. **改倒水停留时间**：在 `water.py` 里把 `time.sleep(3)` 的 `3` 改成想要的秒数。
4. **删掉某个停等点**：把 `water.py` 里对应的 `input("111")` 整行删掉（或前面加 `#` 注释），流程就会一口气跑完。
5. **加一个中间点**：先在 `settings.yaml` 加键（如 `water4`），再在 `motion.py` 顶部加 `water4 = settings_config['water4']`，再照抄一个 `def water4(self)` 方法，最后在 `water.py` 的 `water()` 里插入调用。
6. 改完先用手扶住机械臂、单独跑一次确认方向，再放真水杯。

## 8. 常见报错与解决

| 报错 / 现象 | 原因 | 解决 |
| --- | --- | --- |
| `ModuleNotFoundError: No module named 'yaml'` | 没装依赖 | `pip install pyyaml requests` |
| `ModuleNotFoundError: No module named 'requests'` | 同上 | 同上 |
| `ModuleNotFoundError: No module named 'robotic_arm_package'` | 不在代码目录里运行 | 先 `cd d:\text\2ndHandDemo\2ndHandDemo` 再运行 |
| `KeyError: 'water'` | `settings.yaml` 少了这个键 | 补上键与 6 个数字 |
| `yaml.scanner.ScannerError` / 解析失败 | yaml 缩进或冒号写错 | 用两个空格缩进，`- ` 后面留空格 |
| `FileNotFoundError: settings.yaml` | `motion.py` 旁边没有配置文件 | 把 `settings.yaml` 放到 `motion.py` 同目录 |
| `TypeError: 'NoneType' object is not subscriptable` | 某个位姿键的值是空的（写了键名没写数字） | 补齐 6 个数字 |
| 打印「无法连接到 192.168.1.18」 | 网线/网段/IP 不对 | `ping` 一遍，确认电脑 IP 与臂同网段 |
| 打印「最终确定的机械臂类型: None」 | 两个 IP 都不通，但程序仍去初始化右臂 | 先解决网络，不要在这种状态下继续操作 |
| 机械臂不动也没有报错 | `Movel_Cmd` 失败（目标位姿超出工作空间或不可达），SDK 只在日志里打印错误码 | 检查该位姿坐标是否离谱，或先手动把臂摆到附近再跑 |
| 手完全不动 | Modbus 没连上，或灵巧手没上电 | 检查末端 RS485 线、手部供电；确认波特率 460800 |

## 9. 安全提示

1. **本项目没有自动急停**。`Ctrl+C` 只会让 Python 脚本退出，机械臂会停在上一条指令的位置，不会主动回原点或松手。
2. 运行前把 `water`、`water1`、`water2`、`water3` 四个位姿之间的空间清空，尤其是杯子附近和桌面。
3. 第一次跑请用手扶住机械臂末端，或先不装水、用空杯试。
4. 用真水时垫防水布，水别洒到控制柜和线缆上。
5. 有人靠近、或发现动作方向不对，直接按示教器急停或断电，不要等脚本跑完。
6. 手指闭合（步 3、步 10）时不要把手伸进灵巧手。
7. 站位不要正对机械臂的运动方向，保持一臂距离。

> 返回目录：[README.md](README.md)
