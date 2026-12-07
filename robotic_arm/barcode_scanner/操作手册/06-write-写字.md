# write.py 操作手册（臂带手写字）

> 用一条机械臂带着灵巧手，按预设点位在纸面上依次移动，做出"写字"的连贯轨迹演示。适合刚上手的人做单臂轨迹演示，跑通大约 20 分钟（不含接线调试）。

---

## 1. 这个脚本能做什么

`write.py` 是一个**臂带手写字演示**脚本：先做 3 个手指姿态（指示灯→握笔→另一种握笔），再让机械臂在 `settings.yaml` 的 `write`、`write1` … `write6` 这 7 个点位间移动，其中 `write` 反复作为"回位点"，共 10 次直线运动。

- 每个动作之间会停下来等你按回车，共 11 次，方便逐段观察。
- 手臂运动速度统一取 `settings.yaml` 里的 `ArmVelocity`（当前为 `40`）。
- 手指（灵巧手）只在前 3 步动作，之后的点位移动过程中保持当前的握笔姿态不动。
- `write7`、`write8` 两个点位有配置但调用被注释，`.py` 第 142~148 行，当前不使用。

一句话记住：**这个脚本只动臂，不动手；点是死的，顺序是写死的。**

---

## 2. 运行前准备

### 2.1 硬件准备

| 项目 | 要求 | 怎么确认 |
| --- | --- | --- |
| 机械臂 | 睿尔曼 RM65 六轴 | 机械臂铭牌 |
| 灵巧手 | 六自由度灵巧手，已装到末端 | 观察末端法兰 |
| 网线 | 电脑与机械臂在同一网段 | `ping 192.168.1.18` 能通 |
| 电源 | 机械臂已上电、已使能 | 示教器/指示灯正常 |
| 场地 | 手臂活动范围内无障碍物，桌上放好纸和笔 | 手动拖动一圈确认不撞 |

### 2.2 软件准备

```powershell
python --version
pip install pyyaml requests
```

必须是 Python 3.10 左右版本；`pyyaml` 用来读配置，`requests` 用来探测哪一侧机械臂在线。

### 2.3 文件准备

确保下面这些文件在同一个目录 `d:\text\2ndHandDemo\2ndHandDemo`：

| 文件 | 作用 |
| --- | --- |
| `write.py` | 本脚本（入口） |
| `motion.py` | 控制层，提供 `ArmHand` 类与 `write()`~`write8()` 点位动作 |
| `settings.yaml` | 保存 7 个写字点位与速度 |
| `robotic_arm_package\` | 官方 SDK 目录，不要改动 |

---

## 3. 运行步骤

1. 给机械臂上电，等待启动完成（约 30 秒），确认网线已插好。

2. 打开 PowerShell，进入代码目录：

   ```powershell
   cd d:\text\2ndHandDemo\2ndHandDemo
   ```

3. 先确认电脑能连上机械臂（把 IP 换成你实际使用的）：

   ```powershell
   ping 192.168.1.18
   ```

   能看到"来自 192.168.1.18 的回复"才继续；全部超时就先查网线和 IP。

4. 运行脚本：

   ```powershell
   python write.py
   ```

5. 你会依次看到这些输出：

   ```
   成功加载配置文件: ./settings.yaml
   尝试检测机械臂类型...
   左臂IP: 192.168.1.18
   右臂IP: 192.168.1.19
   成功连接到机械臂: 192.168.1.18
   检测到左臂
   最终确定的机械臂类型: left
   左臂初始化完成
   执行left写字动作
   ```

   最后一行打印出来后，脚本立刻执行第一个手指动作（指示灯姿态），然后停在 `111` 等你按回车。此时**手臂还没有移动**。

6. 之后每按一次回车执行一个动作，共 11 次回车，最后一个点位走完后脚本自动结束。

---

## 4. 运行中如何交互

脚本用 `input()` 卡住流程，**必须按回车才会继续**。提示文字只有 `111 / 222 / 333` 三种，重复出现，看不出走到了哪一步，所以按下面的顺序数：

| 次序 | 动作 | 动作完成后停在哪 |
| --- | --- | --- |
| 1 | `finger_led1()` 手指姿态一 | `111` |
| 2 | `finger_pen()` 握笔姿态 | `222` |
| 3 | `finger_pen1()` 握笔姿态二 | `333` |
| 4 | `write()` 到起点/回位点 | 无停顿，直接接下一步 |
| 4′ | `write1()` 到第一个点 | `222` |
| 5 | `write2()` | `333` |
| 6 | `write()` 回位 | `333` |
| 7 | `write3()` | `333` |
| 8 | `write4()` | `333` |
| 9 | `write()` 回位 | `333` |
| 10 | `write5()` | `333` |
| 11 | `write6()` | 最后停在 `333` |
| 12 | `write()` 收尾回位 | 脚本结束 |

注意：

- 第 4 步没有停顿：按下第 3 个 `333` 后，手臂会**连续走 `write` 和 `write1` 两个点位**才停下，这是代码写法决定的（`write()` 与 `write1()` 之间没有 `input`）。
- 提示文字无法区分进度，建议一边数一边看手臂位置。
- 任何时候按 `Ctrl+C` 只会中断 Python 程序，**机械臂不会主动停下**，见第 9 节。

---

## 5. 动作流程拆解

坐标单位为米/弧度，格式 `[x, y, z, rx, ry, rz]`，速度统一 `v=ArmVelocity=40`。

| 步骤 | 调用 | 使用的配置键 | 位姿（x, y, z） | 说明 |
| --- | --- | --- | --- | --- |
| 手 1 | `hand.finger_led1()` | 无（硬编码） | — | 手指姿态一，可作为"指示灯/预备"姿态 |
| 手 2 | `hand.finger_pen()` | 无（硬编码） | — | 握笔姿态一 |
| 手 3 | `hand.finger_pen1()` | 无（硬编码） | — | 握笔姿态二，可与前者对比选更稳的 |
| 1 | `hand.write()` | `write` | -0.495, 0.069, 0.095 | 起点/回位点 |
| 2 | `hand.write1()` | `write1` | -0.475, 0.005, 0.081 | 第一个书写点 |
| 3 | `hand.write2()` | `write2` | -0.495, 0.069, 0.077 | 比起点略低 18mm |
| 4 | `hand.write()` | `write` | 同步骤 1 | 回位 |
| 5 | `hand.write3()` | `write3` | -0.428, -0.016, 0.080 | 姿态与其它点差异较大（rx -2.711） |
| 6 | `hand.write4()` | `write4` | -0.459, 0.110, 0.080 | |
| 7 | `hand.write()` | `write` | 同步骤 1 | 回位 |
| 8 | `hand.write5()` | `write5` | -0.488, 0.037, 0.080 | |
| 9 | `hand.write6()` | `write6` | -0.369, 0.072, 0.079 | |
| 10 | `hand.write()` | `write` | 同步骤 1 | 收尾回位 |

手指姿态的数值直接写死在 `motion.py` 的 `finger_led1()`、`finger_pen()`、`finger_pen1()` 里，改这三个方法才能调整握笔松紧。

---

## 6. 函数逐个说明

### 6.1 `write.py` 中的方法

| 函数 | 作用 | 参数 | 新手注意点 |
| --- | --- | --- | --- |
| `__init__()` | 加载配置 → 探测臂类型 → 初始化 `ArmHand` | 无 | 初始化失败会打印"初始化失败"，但脚本继续往下走 |
| `load_settings()` | 依次在 4 个候选路径找 `settings.yaml` | 无 | 打印"未找到配置文件"说明路径不对 |
| `test_arm_connection(ip)` | 用 HTTP 请求测试某 IP 是否可连 | `ip_address` | 2 秒超时，连不上就返回 False |
| `detect_arm_type()` | 先探左臂，再探右臂，返回 `'left'`/`'right'` | 无 | 两侧都连不上时返回 `None`，程序会误当作右臂继续 |
| `robot_init()` | 按探测结果只初始化一侧的 `ArmHand` | 无 | 只初始化一侧，另一侧保持 `None` |
| `write()` | 主流程：11 次点位移动 + 10 次回车等待 | 无 | 见第 5 节 |

### 6.2 `motion.py` 中配套的方法

| 函数 | 作用 | 注意点 |
| --- | --- | --- |
| `write()` ~ `write8()` | 各走一个 `settings.yaml` 里的同名点位 | **全部只有左臂分支**：`if self.hand_side == LeftHandSide`，右臂调用时**什么都不做，也不报错** |
| `finger_pen()` / `finger_pen1()` | 两种握笔手指姿态预设 | 已在 `write.py` 前 3 步启用，数值写死在 `motion.py` 里 |
| `finger_led1()` / `finger_reset()` | 指示灯姿态 / 手指完全张开 | `finger_led1()` 是第 1 步；`finger_reset()` 本脚本未使用 |

---

## 7. 想改动作 / 调参数怎么办

### 7.1 只改位置的走法（推荐，不用碰代码）

打开 `d:\text\2ndHandDemo\2ndHandDemo\settings.yaml`，找到 `write` 到 `write8`，每个键下面就是 6 个数字：

```yaml
write1:
- -0.475
- 0.005
- 0.081
- -1.337
- 1.489
- 2.041
```

- 前三个数是位置 `x, y, z`（米），后三个是姿态 `rx, ry, rz`（弧度）。
- **缩进不能变**：`- ` 顶格写，不能加空格缩进，也不能用 Tab。
- 想加一个新点位：先在 yaml 末尾加 `write9:` 和 6 个数值，再在 `motion.py` 里加一个同名方法，最后在 `write.py` 里调用它。

### 7.2 改速度

```yaml
ArmVelocity: 40
```

这个值同时影响所有场景（扫纸、倒水、LED 等）。写字建议 10~20，太快笔尖会打滑。改完保存即可，下次运行生效。

### 7.3 调整点位顺序或停顿

打开 `write.py` 第 118~141 行，这十几行就是全部流程：

```python
hand.write()
input("111")

hand.write1()
input("222")
```

- 想删掉某一步：把 `hand.writeX()` 那行连同 `input(...)` 一起注释掉（行首加 `#`）。
- 想调整顺序：直接调换这几行的先后。
- 想取消停顿、连续执行：把 `input(...)` 行注释掉。

### 7.4 改完怎么自检

```powershell
python -c "import yaml; c=yaml.safe_load(open('settings.yaml',encoding='utf-8')); print(len(c), '个键'); print(c['write1'])"
```

能打印出 `6 个元素的列表` 就说明格式正确；报 `ScannerError` 就是缩进或短横线写错了。

---

## 8. 常见报错与解决

| 报错 / 现象 | 原因 | 解决办法 |
| --- | --- | --- |
| 一直打印"无法连接到 192.168.1.18/19"，最后 `最终确定的机械臂类型: None` | 网线没插、IP 不对、机械臂没启动 | `ping` 两个 IP；改用实际 IP 修改 `settings.yaml` 的 `RoboticLeftArmIP`/`RoboticRightArmIP` |
| `FileNotFoundError: settings.yaml` | 当前目录没有配置文件 | `cd d:\text\2ndHandDemo\2ndHandDemo` 后再运行 |
| `ModuleNotFoundError: No module named 'yaml'` | 没装依赖 | `pip install pyyaml requests` |
| 回车后手臂**完全不动，但也不报错** | 当前连的是**右臂**，而 `write*` 方法只有左臂分支 | 换左臂连接，或按第 10.1 节给 `motion.py` 补右臂分支 |
| `TypeError: 'NoneType' object is not subscriptable` | 调用了值为空的点位（`write8` 目前是空的） | 给 `write8` 填 6 个数值，或不要调用 `write8()` |
| 改了 `write2` 的数值却没生效 | `motion.py` 里 `write2`/`write3`/`write4` 被**重复定义了多次**，Python 只认最后一个 | 见第 10.2 节，改最后一处定义 |
| 手臂走到一半撞到桌子/笔 | 点位 `z` 太低或姿态差太大 | 立刻断电；把对应键的 `z` 抬高 2~3 cm 再试 |
| `AttributeError: 'NoneType' object has no attribute 'write'` | 手臂初始化失败，`left_arm_hand`/`right_arm_hand` 都是 `None` | 按第一条排查连接，确认"左臂初始化完成"字样 |

---

## 9. 安全提示

1. **首次运行把速度降到 10 以下**，并把手指移开纸张上方，先空跑一遍看轨迹。
2. 手不要放在机械臂运动路径上；急停请直接**断电或按示教器急停**，`Ctrl+C` 不会让机械臂停止。
3. 相邻点位姿态（`rx, ry, rz`）差异很大时（例如 `write` 与 `write3`），机械臂会做较大幅度翻转，先在空场地下低速验证。
4. 长时间运行后检查网线是否被手臂带倒、桌面是否被笔划伤。

---

## 10. 已知问题与改造建议

### 10.1 写字动作目前只对左臂生效

`motion.py` 第 223~274 行里，每个 `writeX()` 都只有：

```python
def write(self):
    if self.hand_side == LeftHandSide:
        self.arm.Movel_Cmd(pose=write, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
```

而 `write.py` 会自动探测臂类型，接右臂时 `hand.write()` 会**静默跳过**，表现就是"程序在跑、手臂不动"。

修法：照其它方法的写法补一个分支即可：

```python
    def write(self):
        if self.hand_side == LeftHandSide:
            self.arm.Movel_Cmd(pose=write, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
        elif self.hand_side == RightHandSide:
            self.arm.Movel_Cmd(pose=write, v=ArmVelocity, r=0, trajectory_connect=0, block=True)
```

### 10.2 `write2` / `write3` / `write4` 被重复定义

`motion.py` 中 `write2` 出现 2 次、`write3` 出现 2 次、`write4` 出现 3 次（第 231~274 行）。Python 的规则是**后定义的覆盖先定义的**，所以实际生效的是最后一个。

- 改点位数值不受影响（数值在 yaml 里，不在方法里）。
- 但如果以后要改方法体逻辑，**必须改最后一处**，改前面的没有任何效果。
- 建议把重复的删掉，只留一份。

### 10.3 当前是"点位演示"，还不是真正的笔顺书写

现在的 7 个点位之间是直线插值，笔尖如果一直贴着纸，会在点位之间拖出连线。要做出真正的笔画效果，需要额外定义"抬笔位"，并在每笔之间先抬笔。可以参考如下思路改造：

1. 在 `settings.yaml` 增加 `writeLift`（抬笔位，z 比纸面高 2~3 cm）。
2. 在 `motion.py` 增加 `write_lift()` 方法，与 `write()` 写法一致。
3. 在 `write.py` 中改成"抬笔 → 起笔点 → 收笔点 → 抬笔"的循环。

### 10.4 握笔姿态已启用，但数值写死在代码里

`write.py` 第 109~116 行现在会依次调用 `finger_led1()` → `finger_pen()` → `finger_pen1()`，也就是**会动手指**。三个姿态的数值都在 `motion.py` 对应方法内部硬编码，不在 `settings.yaml` 里。

- 想调松紧或换成你实际用的握笔姿势，直接改 `motion.py` 里这三个方法的 `finger_control([...])` 列表。
- 列表 6 个数依次是：拇指根、拇指尖、食指、中指、无名指、小指，`0` 完全张开、`100` 完全闭合。
- 改完先在空场地单独重跑，确认笔杆被夹稳、且不会顶到末端外壳。

---

> 返回目录：[README.md](README.md)
