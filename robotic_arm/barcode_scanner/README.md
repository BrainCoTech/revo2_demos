# Revo 2 基础版机械臂示例

`scan_barcode.py` 演示用机械臂带动扫描枪。脚本优先选用能通过连接探测的左臂，其次选右臂。两侧均无法连接时退出。

## 运行条码扫描

在本目录安装依赖：

```bash
python -m pip install -r requirements.txt
```

脚本会直接驱动设备。按[工位配置说明](operator-guide/08-settings.md)核对 [settings.yaml](settings.yaml) 中的机械臂地址、手侧、速度和点位，再启动：

```bash
python scan_barcode.py
```

[条码扫描操作手册](operator-guide/03-barcode-scanner.md)包含动作顺序和常见报错。抓纸、手势、预设点位倒水、写字、指示动作和腕部旋转见[操作手册索引](operator-guide/README.md)。使用 RealSense 定位的倒水流程见[视觉倒水示例](vision/README.md)。

旧版 `saomiao.py` 对应 `scan_barcode.py`。迁移旧工位配置时，将扫码点位前缀从 `saomiao` 改为 `scan_barcode`，并保留原工位标定值。写字点位见[左臂写字手册](operator-guide/06-writing.md)。
