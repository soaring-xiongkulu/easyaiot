# RUNTIME-BM1684

EasyAIoT 的 BM1684 本机实时检测运行时。它使用 Sophon VPU 解码 H.264/H.265、BMCV 做预处理、BMRuntime 调用 BM1684 TPU。配置、任务调度、告警、心跳和监控沿用 VIDEO 的接口。BM1684 与 BM1688 使用各自的构建目录、SDK、模型和 systemd 服务。

## 接入 WEB「边缘计算」（可选）

本机推理任务可独立运行。需要在中心查看盒子状态时，按[边缘纳管说明](../RUNTIME/edge-management.md)准备 `edge.json`，在仓库根目录执行以下命令。

```bash
sudo bash RUNTIME-BM1684/install_linux.sh edge-check ./edge.json
sudo bash RUNTIME-BM1684/install_linux.sh edge-enable ./edge.json
```

## 构建和模型

安装与设备形态匹配的 [BM1684 SOPHONSDK](https://doc.sophgo.com/sdk-docs/v24.04.01/docs_latest_release/docs/SophonSDK_doc/en/html/Quick_Start/2_pcie_mode.html)，包括开发版 BMLib、BMRuntime、BMCV、Sophon OpenCV 和 Sophon FFmpeg。还需要 CMake 3.16+、C++17、Make、libcurl 和 JsonCpp 开发包。支持 Linux aarch64 SoC 和 Linux x86_64/aarch64 PCIe 主机上的独立构建。使用非默认 SDK 路径时，在构建和部署时设置 `SOPHON_SDK_ROOT` 与 `SOPHON_MEDIA_ROOT`。

```bash
bash RUNTIME-BM1684/install_linux.sh build
bash RUNTIME-BM1684/install_linux.sh preflight
```

使用为 BM1684 编译的静态、单输入、RGB NCHW `.bmodel`，并提供与模型匹配的类别文件。运行时启动后会通过 BMLib 校验设备芯片 ID，由目标芯片的 BMRuntime 加载模型。

- YOLOv5 支持解码后的 `[N,K,5+C]` 和标准 YOLOv5 P5 的三个网格输出。网格输出使用 stride 8/16/32 锚框。算能 [YOLOv5 示例](https://github.com/sophgo/sophon-demo/blob/release/sample/YOLOv5/README_EN.md) 提供 BM1684 模型样例。
- YOLOv8、YOLO11 和普通检测头导出的 YOLO26 支持 `[N,4+C,K]` 或 `[N,K,4+C]` 输出。
- YOLO26 的端到端检测头支持 `[N,K,6]`，每行依次是 `x1,y1,x2,y2,confidence,class_id`。如果形状与普通检测头相同，运行时优先按普通检测头解析。此时请导出普通检测头。

使用 BMNNSDK 2.7.0 等早期运行库时，请使用 FP32 模型或输入、输出量化零点均为 0 的 INT8 模型。

## 独立部署

复制 [配置示例](config/config.example.ini)，填入 RTSP、模型与类别文件的绝对路径、控制端口和告警出口。可使用 HTTP hook 或 MQTT。PCIe 主机通过 `[bm1684].device_id` 选择设备，默认值为 0。

```bash
cp RUNTIME-BM1684/config/config.example.ini ./bm1684-camera.ini
sudo bash .scripts/docker/install_linux.sh bm1684 install ./bm1684-camera.ini camera
bash .scripts/docker/install_linux.sh bm1684 status camera
curl --fail http://127.0.0.1:8001/health
```

systemd 实例名为 `easyaiot-runtime-bm1684@camera.service`。每路摄像头使用一个任务实例和一个控制端口。`/health` 和 `/metrics` 提供解码、推理、告警与错误计数。

## VIDEO / WEB

在 BM1684 主机上按 edge 模式安装平台。

```bash
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=bm1684 \
  bash .scripts/docker/install_linux.sh install
```

在模型管理上传 BM1684 的 `.bmodel`，再在摄像头算法任务中选择 **BM1684 · VPU + BMCV + TPU** 和本机部署。使用内置 YOLOv8n 选项前，将已为 BM1684 编译的模型放到 `RUNTIME-BM1684/models/yolov8n-bm1684.bmodel`。多卡主机可在 VIDEO 环境用 `RUNTIME_BM1684_DEVICE_ID` 指定设备。

本机硬件运行时当前开放实时任务。设备上的 SDK/驱动组合、硬解、TPU 推理与告警回传需在目标硬件上联调。
