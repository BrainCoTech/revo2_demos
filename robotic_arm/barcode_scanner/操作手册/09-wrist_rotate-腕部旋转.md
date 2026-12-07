# 09 - wrist_rotate.py 腕部旋转实验脚本

## 1. 这个脚本干什么

`wrist_rotate.py` 是一个最小实验脚本：让机械臂第 6 关节（末端腕部）先正转 90 度、停 1 秒，再反转 90 度、停 1 秒，用来验证手腕能不能动、转动方向对不对、限位有没有问题。

文件位置：

```text
d:\text\2ndHandDemo\2ndHandDemo\wrist_rotate.py
```

全文只有 22 行，只有一个函数 `arm_control()`，是仓库里最短的脚本。

## 2. 先说结论：现在跑不通

**直接运行会失败**，原因不是代码写错，而是它依赖的配置文件根本不存在。

代码第 7 行：

```python
with open('wrist_rotate\settings1.yaml', 'r') as f:
```

实测在仓库里搜索，`settings1.yaml` 不存在；连 `wrist_rotate` 这个子目录本身都不存在。所以一运行就会抛：

```text
FileNotFoundError: [Errno 2] No such file or directory: 'wrist_rotate\\settings1.yaml'
```

要跑通必须自己补两样东西：一个目录、一个两行的配置文件。第 3、4 节给出做法。

## 3. 它需要什么样的 `settings1.yaml`

脚本只读两个键：

| 键名 | 类型 | 含义 | 说明 |
| --- | --- | --- | --- |
| `ArmIP` | 字符串 | 机械臂 IP | 单臂测试，填你要动的那台，例如 `192.168.1.18` |
| `ArmVelocity` | 整数 1～100 | 速度百分比 | 第一次试建议 10～20 |

文件路径必须是：

```text
d:\text\2ndHandDemo\2ndHandDemo\wrist_rotate\settings1.yaml
```

文件内容只需要两行：

```yaml
ArmIP: 192.168.1.18
ArmVelocity: 20
```

格式要求：

1. 英文冒号加一个空格（`ArmIP: 192...`），不要用全角冒号。
2. 键名大小写必须一模一样：`ArmIP`、`ArmVelocity`。写成 `Armip` 会报 `KeyError`。
3. IP 不要加引号，写成裸字符串即可。
4. 这一份配置是**独立**的，和 `settings.yaml` 没有关系，`motion.py` 也不会读它。

## 4. 怎么创建

### 4.1 用 PowerShell 一次建好目录和文件

```powershell
$content = @'
ArmIP: 192.168.1.18
ArmVelocity: 20
'@
New-Item -ItemType Directory -Force -Path "d:\text\2ndHandDemo\2ndHandDemo\wrist_rotate" | Out-Null
Set-Content -Path "d:\text\2ndHandDemo\2ndHandDemo\wrist_rotate\settings1.yaml" -Value $content -Encoding ASCII
Get-Content "d:\text\2ndHandDemo\2ndHandDemo\wrist_rotate\settings1.yaml"
```

说明：

- 最后一行应该打印出两行配置，内容对不上就是没写进去。
- 用 ASCII 编码是因为内容只有英文、数字和点，这样最不容易出编码问题（脚本 `open()` 没指定编码，用的是系统默认编码）。
- 上面是 here-string 写法，结束符 `'@` 必须顶格单独占一行，前面不能有空格。

### 4.2 确认文件能被解析

```powershell
cd d:\text\2ndHandDemo\2ndHandDemo
python -c "import yaml; d=yaml.safe_load(open('wrist_rotate/settings1.yaml')); print(d)"
```

期望输出：

```text
{'ArmIP': '192.168.1.18', 'ArmVelocity': 20}
```

看到 `ArmIP` 和 `ArmVelocity` 两个键都在，就可以进入下一步。

## 5. 怎么运行验证

### 5.1 必须在 `2ndHandDemo` 目录下运行

`wrist_rotate.py` 用的是**相对路径** `'wrist_rotate\settings1.yaml'`，也就是说它认为“当前工作目录”就是 `2ndHandDemo`。在别的目录启动一定找不到文件。

```powershell
cd d:\text\2ndHandDemo\2ndHandDemo
```

### 5.2 先断电裸跑一次（不接机械臂也能验证前半段）

如果只是想确认配置读得到、代码没错，可以直接运行看它是否卡在连机械臂：

```powershell
cd d:\text\2ndHandDemo\2ndHandDemo
python wrist_rotate.py
```

- 如果报 `FileNotFoundError`，说明第 4 节的配置文件没建好。
- 如果报 `KeyError`，说明 yaml 里键名写错了。
- 如果不再报这两种错误，而是开始连机械臂或没反应，说明**配置这一关已经通过**，后面的失败只可能是网络或机械臂本身的问题。

### 5.3 上机验证的完整流程

1. 确认机械臂正常上电、示教器无报警。
2. 用 ping 确认网络通：

```powershell
ping 192.168.1.18
```

3. 把 `ArmVelocity` 先设成 10～20，别用大速度试新动作。
4. 手放在急停按钮上，运行：

```powershell
cd d:\text\2ndHandDemo\2ndHandDemo
python wrist_rotate.py
```

5. 观察动作：腕部应当先朝一个方向转约 90 度，停 1 秒，再转回来。
6. 如果方向或角度不对，先不要在代码里改 `step`，而是确认第 6 关节当前是不是已经在接近限位的位置。

## 6. 函数说明：`arm_control()`

```python
def arm_control():
    arm.Joint_Step_Cmd(num=6, step=90, v=ArmVelocity, block=True)
    time.sleep(1)
    arm.Joint_Step_Cmd(num=6, step=-90, v=ArmVelocity, block=True)
    time.sleep(1)
```

逐行解释：

| 代码 | 含义 |
| --- | --- |
| `Joint_Step_Cmd(num=6, step=90, ...)` | 关节步进指令。`num` 是关节序号，1～7，这里 6 表示第 6 关节（腕部）；`step` 是**相对**当前角度转多少度，正 90 表示往正方向转 90 度 |
| `v=ArmVelocity` | 速度百分比，来自 `settings1.yaml`，取值 1～100 |
| `block=True` | 阻塞模式：等这一条运动执行完才返回，不会立刻发下一条 |
| `time.sleep(1)` | 停 1 秒，给机械臂稳定时间，也方便人观察 |
| `step=-90` | 反方向转回来，形成 ±90 度往复 |

三个容易踩的细节：

1. `step` 是**增量**不是绝对角度。连续运行两次脚本，腕部会先转 90、回 90，看起来回到原点；但如果中途失败，实际位置可能已经偏了。
2. 函数名 `arm_control` 里的 `arm` 是**模块级全局变量**（第 11 行创建），不是在函数里新建的。所以这个脚本只能控制一台机械臂，想换臂必须改 yaml 里的 `ArmIP` 后重新运行。
3. 脚本入口是 `if __name__ == "__main__": arm_control()`，也就是说 `import wrist_rotate` **不会**触发动作，但会因为模块顶层要读 yaml、要连机械臂而失败——所以它只适合当独立脚本跑。

## 7. 它和 `motion.py` 是什么关系

答案是：**没有关系**。

| 对比项 | `wrist_rotate.py` | `motion.py` 的 `ArmHand` |
| --- | --- | --- |
| 使用的对象 | 官方 SDK 的 `Arm` 直接调用 | 在 `Arm` 外面包了一层 |
| 配置文件 | `wrist_rotate\settings1.yaml`（目前不存在） | `settings.yaml`（246 行、37 键） |
| 读取的键 | 只有 `ArmIP`、`ArmVelocity` | 37 个键全读 |
| 是否打开 Modbus | 否 | 是（`Set_Modbus_Mode(port=1, baudrate=460800, ...)`） |
| 是否控制手指 | 否 | 是（写 1070 起 3 个寄存器） |
| 动作类型 | `Joint_Step_Cmd` 关节增量步进 | `Movel_Cmd` 笛卡尔直线运动 |
| 依赖其他脚本 | 无 | 被 `paper.py`、`saomiao.py`、`water.py`、`led.py`、`gesture.py` 引用 |

好处是：它和主线业务完全隔离，改坏了也不会影响抓纸、接水那些流程；坏处是它没有走 `ArmHand` 那套初始化，**不配置 Modbus、不控制手部**，所以不能拿它来测手指。

如果以后要把它并入主线，正确做法是改成用 `ArmHand` 并复用 `settings.yaml`，但那次改动属于重构，不在本文档范围内。

## 8. 安全提示

腕部（第 6 关节）是六轴里行程最容易撞限位的一轴，务必注意：

1. **先确认当前姿态**。腕部如果已经朝正方向转了很多，再执行 `step=90` 可能直接顶到限位。测试前让机械臂回到一个居中的姿态。
2. **第一次一定用小速度**。`ArmVelocity: 20` 或更低，别一上手就 60 以上。速度越快，越靠近限位时的冲击越大。
3. **不要从 ±90 往上加**。这个脚本的本意是验证，不是极限测试。想测更大角度，一次加 10 度，逐次观察。
4. **不要连续快速运行**。`block=True` 只保证单条指令到位，中间没有回零逻辑，反复运行前先确认姿态没漂。
5. **项目没有自动急停**。所有测试都必须有人在机械臂旁边，手能立刻按到急停按钮。
6. 旋转前确认腕部周围 30 厘米内没有线缆、工件、人的手。腕部旋转时末端手爪会画出一个圆弧，容易被忽略。

## 9. 常见错误对照表

| 报错或现象 | 原因 | 解决 |
| --- | --- | --- |
| `FileNotFoundError: ... 'wrist_rotate\\settings1.yaml'` | 配置文件或目录不存在 | 按第 4 节创建 |
| `KeyError: 'ArmIP'` 或 `KeyError: 'ArmVelocity'` | 键名拼错、大小写不对 | 改成 `ArmIP`、`ArmVelocity` |
| `yaml.scanner.ScannerError` | 冒号用了全角、缩进用了 Tab | 改成英文冒号 + 一个空格 |
| 在别的目录运行报找不到文件 | 脚本用相对路径 | 先 `cd d:\text\2ndHandDemo\2ndHandDemo` |
| 程序卡住不返回 | 机械臂 IP 不通或没上电 | 先 ping，再查网线和 IP |
| 报 `SyntaxWarning: invalid escape sequence '\s'` | 字符串里写了 `'wrist_rotate\settings1.yaml'`，`\s` 不是合法转义 | 不影响 3.10 运行，可忽略；想消除可改成 `r'wrist_rotate\settings1.yaml'` 或 `/` 分隔 |
| 只转一下就不动了 | 第二句指令返回错误码，SDK 不抛异常 | 看终端里 `Joint_Step_Cmd:` 后面的数字，0 才是成功 |
| 转动方向相反 | `step` 符号取反即可 | 把 90 改 -90、-90 改 90，改前先备份 |

## 10. 小结

1. 这个脚本目前**不可直接运行**，缺 `d:\text\2ndHandDemo\2ndHandDemo\wrist_rotate\settings1.yaml`。
2. 补上两行配置（`ArmIP`、`ArmVelocity`）就能跑。
3. 它走的是官方 SDK 原始接口，不经过 `ArmHand`，不碰手部 Modbus。
4. 腕部是全臂最容易撞限位的一轴，小速度、有人值守、先看姿态再动手。

> 返回目录：[README.md](README.md)
