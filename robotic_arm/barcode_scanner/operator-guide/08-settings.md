# 工位配置 settings.yaml

基础版脚本读取 [settings.yaml](../settings.yaml)。修改前记录工位原值，核对手侧、机械臂地址、末端工具和点位。视觉和触觉目录各自使用自己的同名文件。

| 字段 | 用途 |
|---|---|
| `LeftHandSide`、`RightHandSide` | 与脚本传入的 `Left`、`Right` 对应 |
| `RoboticLeftArmIP`、`RoboticRightArmIP` | 左右臂的网络地址 |
| `ArmVelocity` | 使用此字段的运动命令的速度参数。部分动作在代码中单独指定速度 |
| `paper1Left` 至 `paper4Left`、对应的 `Right` 字段 | 抓纸的两套工位点位，启动参数决定使用哪一侧 |
| `scan_barcode*`、`gesture*`、`water*`、`led*` | 扫码、手势、倒水和指示动作的预设点位 |
| `writing_waypoints` | 左臂写字的有序位姿表，索引从 0 开始 |

传给直线运动的位姿按 `[x, y, z, rx, ry, rz]` 排列，位置单位为米，姿态为弧度。换工具或移动桌面后，先在工位复核坐标系和各点位，再执行整套动作。

在基础版目录可以离线查看写字配置：

```bash
python -c "import yaml; from pathlib import Path; print(yaml.safe_load(Path('settings.yaml').read_text(encoding='utf-8'))['writing_waypoints'])"
```

现有表包含索引 0 至 7。入口依次使用 0、1、2、0、3、4、0、5、6、0。修改位姿值会改变落点，修改 [write.py](../write.py) 中的路线会改变执行顺序。[写字操作手册](06-writing.md)
