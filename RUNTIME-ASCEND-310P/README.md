# RUNTIME-ASCEND-310P

面向昇腾 310P 推理设备的本机实时视频运行时。使用对应的 CANN Toolkit、驱动与算子包。VDEC 通道编号为0 到 255，`vdec_channel=auto` 时自动选取空闲通道。静态 AIPP 输入宽度须为 16 的倍数。

## 构建和独立部署

通过 `npu-smi info` 确认具体 SoC，并用对应型号编译 OM。下列 ATC 命令中的 `Ascend310P3` 是示例型号，请按设备实际型号替换。

```bash
bash RUNTIME-ASCEND-310P/install_linux.sh build
bash RUNTIME-ASCEND-310P/install_linux.sh preflight
bash RUNTIME-ASCEND-310P/scripts/convert_om.sh model.onnx RUNTIME-ASCEND-310P/models/yolov8n.om Ascend310P3 images 640 640
cp RUNTIME-ASCEND-310P/config/config.example.ini RUNTIME-ASCEND-310P/config/gate-a.ini
```

编辑 `gate-a.ini` 中的 RTSP、模型和告警地址后安装任务。

```bash
sudo bash .scripts/docker/install_linux.sh ascend310p install RUNTIME-ASCEND-310P/config/gate-a.ini gate-a
bash .scripts/docker/install_linux.sh ascend310p verify gate-a 8200
```

systemd 实例为 `easyaiot-runtime-ascend-310p@gate-a.service`，配置目录为 `/etc/easyaiot/runtime-ascend-310p/`。

## 算法任务

在安装 VIDEO 时设置 `EASYAIOT_RUNTIME_TARGET=ascend310p`。在 WEB 摄像头的算法任务中选择 **昇腾 310P · DVPP + AscendCL**，创建本机实时低时延任务，选择为目标 SoC 编译的 OM。内置 YOLOv8n 默认读取本模块的 `models/yolov8n.om`，也可通过 `RUNTIME_ASCEND_310P_MODEL_PATH` 指定。

旧任务值 `ascend` 会根据 VIDEO 配置或本机唯一可识别的芯片系列解析。升级时把自定义二进制、模型和配置路径改为 `RUNTIME_ASCEND_310P_BIN`、`RUNTIME_ASCEND_310P_MODEL_PATH` 和 `RUNTIME_ASCEND_310P_CONFIG_DIR`。

[CANN、视频接口和模型约束](../RUNTIME-ASCEND-COMMON/README.md)
