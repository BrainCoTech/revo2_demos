# 单臂抓纸

在基础版示例目录运行 `python paper.py`，默认使用左臂。右臂工位运行 `python paper.py --side right`。每次只连接指定一侧。

运行前核对 `settings.yaml` 中所选侧的机械臂 IP、速度和四个纸巾点位。左臂使用 `paper1Left` 至 `paper4Left`，右臂使用对应的 `Right` 点位。启动后手先松开并移动到第一个点位，第一次回车后移动到第二个点位，第二次回车后夹纸。随后依次经过点位 1、3、4，松手结束。
