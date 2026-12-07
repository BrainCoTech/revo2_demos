# 腕部旋转

在基础版目录运行 `python wrist_rotate.py`。脚本按自身路径读取同目录 [settings.yaml](../settings.yaml)，使用 `RoboticLeftArmIP` 建立连接，使用 `ArmVelocity` 作为速度参数。

运行前确认左臂第 6 关节在当前姿态下能完成正向 90° 步进，并检查末端工具和线缆的活动空间。脚本启动后直接执行第 6 关节 +90°，等待一秒，再执行 −90°，再等待一秒。两次均使用阻塞调用。连接失败时，检查左臂地址、网络和共享驱动。[脚本](../wrist_rotate.py)
