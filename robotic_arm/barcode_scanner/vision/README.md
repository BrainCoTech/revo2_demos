# Revo 2 视觉倒水示例

示例用腕部 RealSense 相机定位瓶子和杯子，将识别坐标转换到机械臂基座坐标后执行倒水。

## 安装依赖和下载模型

在本目录运行：

```bash
python -m pip install -r requirements.txt
python download_model.py
```

下载脚本把默认 YOLO 权重放到 `model/yolo/`，校验 SHA-256，并复用已经通过校验的本地文件。

## 配置和运行

在 [settings.yaml](settings.yaml) 中核对机械臂地址、手侧、速度、识别位姿、抓取偏移和手眼标定矩阵。`Model` 指定 `model/yolo/` 下的权重文件，`DetectClasses` 指定要识别的目标类别。默认流程需要同时识别 [COCO 类别表](coco.yaml)里的 `bottle`（39）和 `cup`（41）。

脚本启动后会驱动机械臂到识别位。确认工位和标定后，在本目录运行：

```bash
python main.py
```

每轮最多等待目标稳定 30 秒，超时退出。手眼标定、相机单独检查和排错见[视觉操作手册](../operator-guide/10-vision.md)。
