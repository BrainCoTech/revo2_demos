# 08 - settings.yaml 配置说明

## 1. 这个文件是什么

`settings.yaml` 是纯数据文件，不是代码。里面存的是“机械臂该去哪、走多快、连哪个 IP”这类参数，`motion.py` 一启动就把它整份读进内存。

文件位置：

```text
robotic_arm/barcode_scanner\settings.yaml
```

实测规模：246 行，37 个顶层键。其中 5 个是环境/网络/速度设置，32 个是位姿。37 个键里有 36 个已填值，只有 `write8` 是空值。

给“只会改数据、不会改代码”的人的一句话原则：**只改数字，不动键名，不动缩进**。

## 2. 它和代码怎么对应

`motion.py` 开头的读取方式：

```python
SETTINGS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'settings.yaml')
with open(SETTINGS_PATH, 'r', encoding='utf-8') as f:
    settings_config = yaml.load(f, Loader=yaml.FullLoader)
```

三个关键点：

1. 路径跟着 `motion.py` 走，不管从哪个目录运行都能读到。
2. 用的是 `yaml.load(..., Loader=yaml.FullLoader)`，缩进错、tab、格式不对会直接抛 `yaml` 解析异常，程序起不来。
3. 之后是一排 `settings_config['键名']`，**键名少一个就是 `KeyError`**，`import motion` 当场失败。所以删键比改值危险得多。

数据流向：

```text
settings.yaml → motion.py 顶部全局变量 → ArmHand 的各个方法 → Movel_Cmd / Write_Registers
```

## 3. 全部 37 个键

### 3.1 环境与网络（4 个）

| 键名 | 格式 | 当前值 | 被谁读取 | 说明 |
| --- | --- | --- | --- | --- |
| `LeftHandSide` | 字符串 | `Left` | `ArmHand.__init__` 判断分支 | 左臂标识，必须与调用时的 `ArmHand('Left')` 完全一致 |
| `RightHandSide` | 字符串 | `Right` | `ArmHand.__init__` 判断分支 | 右臂标识，必须与 `ArmHand('Right')` 一致 |
| `RoboticLeftArmIP` | 字符串 | `192.168.1.18` | 左臂 `Arm` 构造 | 左臂 IP，写错就连不上 |
| `RoboticRightArmIP` | 字符串 | `192.168.1.19` | 右臂 `Arm` 构造 | 右臂 IP |

注意：`LeftHandSide` 这类值不要加引号也不要改大小写。改成 `left` 后，`ArmHand('Left')` 会走进不存在的分支，构造成功但后面所有动作静默失效。

### 3.2 速度（1 个）

| 键名 | 格式 | 当前值 | 被谁读取 | 说明 |
| --- | --- | --- | --- | --- |
| `ArmVelocity` | 整数 1～100 | `40` | `move_paper1`～`move_paper4`、`write`～`write8` | 速度百分比，不是米/秒 |

改小更安全（先试 10～20），改大有撞机风险。其他动作（扫描、接水、LED、手势）的速度是写死在 `motion.py` 里的，改这个键对它们无效。

### 3.3 位姿（32 个）

全部是“6 个数的短横线列表”，单位：位置米、姿态弧度。

| 键名 | motion.py 里的变量 | 被谁读取 | 当前是否有值 |
| --- | --- | --- | --- |
| `MiddlePoseLeft` | `MiddlePoseLeft` | `move_paper1`～`move_paper4`（左臂） | 有 |
| `paper1Right` | `paper1Right` | `move_paper1`（右臂） | 有 |
| `paper2Right` | `paper2Right` | `move_paper2`（右臂） | 有 |
| `paper3Right` | `paper3Right` | `move_paper3`（右臂） | 有 |
| `paper4Right` | `paper4Right` | `move_paper4`（右臂） | 有 |
| `scan_barcode2` | `scan_barcodeLeft2` | `scan_barcode2`（左臂） | 有 |
| `scan_barcode3` | `scan_barcodeLeft3` | `scan_barcode3`（左臂） | 有 |
| `scan_barcode4` | `scan_barcodeLeft4` | `scan_barcode4`（左臂） | 有 |
| `scan_barcodeR2` | `scan_barcodeRight2` | `scan_barcode2`（右臂） | 有 |
| `scan_barcodeR3` | `scan_barcodeRight3` | `scan_barcode3`（右臂） | 有 |
| `scan_barcodeR4` | `scan_barcodeRight4` | `scan_barcode4`（右臂） | 有 |
| `gesture1` | `gesture1` | `gesture1`（仅右臂） | 有 |
| `gesture2` | `gesture2` | `gesture2`（仅右臂） | 有 |
| `water` | `water` | `water`（左右都读） | 有 |
| `water1` | `water1` | `water1` | 有 |
| `water2` | `water2` | `water2` | 有 |
| `water3` | `water3` | `water3` | 有 |
| `led` | `led` | `led`（左右都读） | 有 |
| `led0` | `led0` | `led0` | 有 |
| `led2` | `led2` | `led2` | 有 |
| `led3` | `led3` | `led3` | 有 |
| `led4` | `led4` | `led4` | 有 |
| `led5` | `led5` | `led5` | 有 |
| `write` | `write` | `write`（仅左臂） | 有 |
| `write1` | `write1` | `write1` | 有 |
| `write2` | `write2` | `write2` | 有 |
| `write3` | `write3` | `write3` | 有 |
| `write4` | `write4` | `write4` | 有 |
| `write5` | `write5` | `write5` | 有 |
| `write6` | `write6` | `write6` | 有 |
| `write7` | `write7` | `write7` | 有 |
| `write8` | `write8` | `write8` | **无（空值）** |

两个容易误会的点：

- `scan_barcode2` / `scan_barcodeR2` 这一组的键名带 `R` 表示右臂，但代码里的变量名是 `scan_barcodeLeft2` / `scan_barcodeRight2`。改 yaml 时认键名，不要认变量名。
- 文件里**没有** `led1` 键，`motion.py` 也没有 `led1` 方法（`led1` 只存在于旧备份里）。写代码时不要引用。

## 4. 位姿 6 个数是什么意思

顺序固定为 `[x, y, z, rx, ry, rz]`：

| 序号 | 名称 | 含义 | 单位 |
| --- | --- | --- | --- |
| 1 | x | 末端在基座坐标系里的前后位置 | 米 |
| 2 | y | 左右位置 | 米 |
| 3 | z | 高度 | 米 |
| 4 | rx | 绕 X 轴姿态（欧拉角） | 弧度 |
| 5 | ry | 绕 Y 轴姿态 | 弧度 |
| 6 | rz | 绕 Z 轴姿态 | 弧度 |

读数示例（`paper1Right`）：

```yaml
paper1Right:
- -0.471
- 0.143
- 0.126
- -1.85
- -0.328
- 2.5
```

翻译成人话：末端在基座坐标 x = -0.471 米、y = 0.143 米、z = 0.126 米（离基座很近、偏低），姿态 rx = -1.85 弧度（约 -106°）、ry = -0.328 弧度（约 -19°）、rz = 2.5 弧度（约 143°）。三轴都是弧度，不是角度——把角度直接填进去会得到完全错误的姿态。

姿态换算小公式：`弧度 = 角度 × 3.14159 ÷ 180`。

## 5. 怎么修改一个位姿

### 5.1 三步操作

1. 先复制一份备份（避免改坏无法回退）：

```powershell
Copy-Item "robotic_arm/barcode_scanner\settings.yaml" "robotic_arm/barcode_scanner\settings.yaml.mybak"
```

2. 用文本编辑器（VS Code、Notepad++ 都行，不要用 Word）打开 `settings.yaml`，找到目标键。
3. 只改 6 个数字，键名和缩进原样保留，保存为 UTF-8。

### 5.2 格式要求

```yaml
water2:
- -0.548
- 0.058
- 0.383
- 1.556
- 0.111
- -1.691
```

硬性规则：

| 规则 | 说明 |
| --- | --- |
| 键名顶格 | `water2:` 前面不能有空格 |
| 冒号是英文冒号 | `water2：` 全角冒号会让整行变成一个怪字符串 |
| 短横线列表 | 每一项以 `- ` 开头（短横线 + 一个空格） |
| 恰好 6 项 | 多一项少一项都不会报错，但机械臂行为会错乱 |
| 不要用 Tab | 用空格缩进，Tab 会触发 yaml 解析错误 |
| 数字不加引号 | `-0.548` 是对的，`"-0.548"` 是字符串，传给 SDK 会报类型错误 |
| 小数点用点 | 不能写成 `-0,548` |

### 5.3 新增一个位姿键

比如要给写字加第 9 个点：

```yaml
write8:
- -0.470
- 0.010
- 0.079
- -1.337
- 1.489
- 2.041
```

注意：

1. 新键要**加在文件里 `motion.py` 会读到的位置不重要**，但必须拼写完全一致，因为 `motion.py` 是按名字取的。
2. 光在 yaml 里加键不会自动生效——`motion.py` 顶部还得有一行 `write8 = settings_config['write8']`，并且有对应的方法。这部分属于改代码，需要开发确认。
3. 新增键以后，`settings.yaml` 的键数会变，文档里的“37 个”就不再准确，属正常。

## 6. 改完怎么自检

### 6.1 一条命令验证 yaml 能被正确解析

```powershell
cd robotic_arm/barcode_scanner
python -c "import yaml; d=yaml.safe_load(open('settings.yaml',encoding='utf-8')); print('键数量=',len(d)); print('空值键=',[k for k,v in d.items() if v is None]); print('项数不是6的键=',[k for k,v in d.items() if isinstance(v,list) and len(v)!=6])"
```

合格的输出应该类似：

```text
键数量= 37
空值键= ['write8']
项数不是6的键= []
```

看到 `Traceback` 说明缩进/格式坏了；`空值键` 里出现别的东西说明有人把某行删空了；`项数不是6` 非空说明某组数字少写或多写了。

### 6.2 再确认代码能读到全部键

```powershell
cd robotic_arm/barcode_scanner
python -c "import motion; print('配置读取正常，ArmVelocity =', motion.ArmVelocity)"
```

能打印出 `ArmVelocity` 就说明 37 个键全被 `motion.py` 认到了。这一步只会读配置，不会连机械臂，断电也能跑（前提是 SDK 的 DLL 都在 `robotic_arm_package` 目录里）。

## 7. `settings.yaml.bak` 是什么

同目录下的备份文件：

```text
robotic_arm/barcode_scanner\settings.yaml.bak
```

实测：369 行、55 个键。它是配置被裁剪之前的旧版本。

与现在的 `settings.yaml` 相比：

| 对比项 | 情况 |
| --- | --- |
| 备份里有、现在没有 | 27 个：`ArmVelocityFire`、`InitialPoseLeft`、`ENDPoseLeft`、`MiddlePoseRight`、`NextPoseRight`、`ThenPoseRight`、`Then1PoseRight`、`Then2PoseRight`、`EndPoseRight`、`dumbbell1Right`～`dumbbell3Right`、`scan_barcode1`、`scan_barcode5`、`scan_barcode6`、`scan_barcodeR1`、`scan_barcode35`、`scan_barcodeR35`、`xuan`、`led1`、`led6`、`grapes1`～`grapes5`、`grapes55` |
| 现在有、备份里没有 | 9 个：`write`、`write1`～`write8` |
| 共同保留 | 28 个基础与常用位姿键 |

这 27 个旧键当前的 `motion.py` 一个都不读，删掉它们不影响程序运行——这也是配置从 55 键裁到 37 键的原因。

什么时候可以删：

1. 确认 `settings.yaml` 已能通过第 6 节的两条自检。
2. 确认 `paper.py`、`scan_barcode.py`、`water.py`、`indicator_gestures.py`、`gesture.py` 五个脚本都能正常启动并完成动作。
3. 确认以后不再需要从旧配置里捞那些扫描/哑铃/葡萄的老点位。

三条都满足后，`settings.yaml.bak` 可以删。只要有一条不确定，就先留着——它只有 3.5 KB，不占地方。

## 8. 常见错误对照表

| 现象 | 原因 | 怎么修 |
| --- | --- | --- |
| 启动就报 `yaml.scanner.ScannerError` 一类 | 缩进错、用了 Tab、列表项少了空格 | 用第 6 节的命令定位，把 6 行改成统一的 `- 数字` |
| 启动报 `KeyError: 'xxx'` | 键名拼错或被删了 | 对照第 3 节的表，逐字核对拼写（含大小写） |
| 动作时报 `TypeError: 'NoneType' object is not subscriptable` | 某个位姿键是空值（目前就是 `write8`） | 给该键补满 6 个数字 |
| 动作时报类型错误或位置离谱 | 数字被写成字符串（带引号） | 去掉引号，`"-0.548"` 改成 `-0.548` |
| 右臂动作去了奇怪的位置 | 键名大小写或 `R` 位置写错，如 `scan_barcode2` 写成 `scan_barcodeR2` | 左臂用 `scan_barcode2`，右臂用 `scan_barcodeR2` |
| 改了速度但动作还是原来的快慢 | 该动作的速度在 `motion.py` 里写死，不读 `ArmVelocity` | 只有 `move_paper*` 和 `write*` 受 `ArmVelocity` 影响 |
| 左臂完全没反应 | `LeftHandSide` 的值被改过，或调用时传了 `'left'` | 保持 `Left`，调用用 `ArmHand('Left')` |
| 程序能跑但机械臂不动 | IP 不对或网络不通 | 用 `ping 192.168.1.18` 逐台确认 |

## 9. 改配置的安全顺序

1. 先备份：`Copy-Item settings.yaml settings.yaml.mybak`。
2. 只改数字，一次只改一个位姿。
3. 跑第 6 节的两条自检命令。
4. 上机测试时把速度调到 10 左右，确认路径安全后再调回 40。
5. 项目没有自动急停，测试全程有人守在急停按钮旁边。
6. 确认没问题再删临时备份 `settings.yaml.mybak`。

> 返回目录：[README.md](README.md)
