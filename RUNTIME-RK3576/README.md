# RUNTIME-RK3576

[English](README_en.md)

RK3576 边缘盒子的独立 C++ 运行时。每路 RTSP 由独立的 systemd 实例监管。FFmpeg 解复用，MPP 解码为 NV12 DMA-BUF，RGA 将图像缩放并转换到模型输入，RKNN 执行 INT8 检测。每个模型默认使用两个工作线程，分别绑定 NPU Core0 和 Core1。清单支持 `npu_workers` 为 1 或 2。

设备树必须声明 `rockchip,rk3576`。预检会检查 aarch64、RKNPU、RGA、MPP 和 DRM。RKNPU 的 render 节点编号由驱动绑定关系确定。板上需要厂商 MPP、RGA、RKNN 库及对应开发头文件。启用带画框的 RTMP 推流还需要链接提供 `h264_rkmpp` 的 FFmpeg。

## 在盒子上部署

在 RK3576 Linux 板上操作。以下命令从模块目录执行。脚本会安装编译依赖并检查驱动、板端模型和视频流。内存较小的板卡可设置 `BUILD_JOBS=3`。厂商 SDK 在自定义目录时，设置 `ROCKCHIP_SDK_ROOT` 指向包含 `include/rknn_api.h` 的目录。

```bash
cd RUNTIME-RK3576
bash scripts/rk3576_preflight.sh --devices
sudo bash install_linux.sh deps
sudo bash install_linux.sh test-feed install
sudo bash install_linux.sh install config/standalone.tasks.local-test.json
sudo bash install_linux.sh verify
```

从仓库根目录也可以使用 `sudo bash .scripts/docker/install_linux.sh rk3576 <子命令>`。平台任务选择 `rk3576`，本机自动识别读取设备树。独立运行无需部署中心服务。纳管配置见 [任务清单示例](config/standalone.tasks.example.json) 中的 `control_plane`，默认关闭。

### 本机双路验收

[测试清单](config/standalone.tasks.local-test.json) 使用同一份内置模型，输入为两路 640×360、15 FPS 的 H.264 测试图。测试源与独立任务的控制接口默认只监听回环地址。

| 任务 | 本机 RTSP | 健康接口 |
| --- | --- | --- |
| north-gate | `rtsp://127.0.0.1:18554/smoke` | `http://127.0.0.1:8201/health` |
| warehouse | `rtsp://127.0.0.1:18554/smoke2` | `http://127.0.0.1:8202/health` |

```bash
bash install_linux.sh list
bash install_linux.sh status
bash install_linux.sh verify
curl -fsS http://127.0.0.1:8201/health
curl -fsS http://127.0.0.1:8202/health
sudo journalctl -u easyaiot-runtime-rk3576@north-gate -n 40 --no-pager
```

在两次采样之间检查 `metrics.mpp_frames`、`metrics.rga_operations` 和 `npu_completed` 是否持续增加，同时检查 `metrics.npu_failed` 和 `npu_queue_drops`。默认推理端点为 `rknn-rk3576-2core-ring`，解码端点为 `mpp-rk3576`。`streaming` 表示 RTMP 输出状态，纯推理任务该值为 `false`。

### 切换到现场摄像头

将示例复制到受限文件，编辑 `tasks`。每路填写真实的 `rtsp_url`、唯一的 `id` 和 `control_port`，删去多余任务。控制端口范围为 8000 到 9000。清单默认使用 `control_host=127.0.0.1`，需要从其他主机直接控制时才显式设置为 `0.0.0.0`。

```bash
sudo install -m 600 config/standalone.tasks.example.json /etc/easyaiot/rk3576-cameras.json
sudoedit /etc/easyaiot/rk3576-cameras.json
sudo bash install_linux.sh config-check /etc/easyaiot/rk3576-cameras.json
sudo bash install_linux.sh probe /etc/easyaiot/rk3576-cameras.json
sudo bash install_linux.sh update /etc/easyaiot/rk3576-cameras.json
sudo bash install_linux.sh verify
sudo bash install_linux.sh test-feed uninstall
```

首次直接部署摄像头可使用 `install <清单>`。系统将清单保存为 `/etc/easyaiot/runtime-rk3576/tasks.json`，每路 INI 在同级的 `tasks/` 中生成。后续编辑已安装清单后运行 `sudo bash install_linux.sh update`。程序安装到 `/opt/easyaiot/RUNTIME-RK3576/bin`，服务名为 `easyaiot-runtime-rk3576@<任务ID>.service`。支持 `start`、`stop`、`restart`、`logs` 和 `verify`，各命令可追加任务 ID。

## 模型与复测

内置 [YOLOv8n INT8](models/yolov8n-rk3576-int8.rknn) 使用 RKNN Toolkit2 2.3.2、`target_platform=rk3576` 和 [COCO 类别表](models/coco.names)。模型由工作区 YOLOv8n ONNX 改写为九输出 DFL 检测头，再用 12 张样本图量化，适合验证部署和硬件链路。正式使用前建议用现场图片重新校准，在带标注的验证集上评估精度。不同芯片的 RKNN 文件需要分别编译。

在安装 Toolkit2 的转换机上执行。校准文件每行填写一张代表性图片的绝对路径。使用新模型时，同步修改清单中的 `path`、`classes` 和 `sha256`。

```bash
python3 scripts/optimize_yolo_onnx.py detector.onnx optimized.onnx --verify
python3 scripts/convert_rknn_model.py optimized.onnx detector-rk3576.rknn --dataset calibration.txt
sha256sum detector-rk3576.rknn
```

在盒子上可通过下列命令验证安装后的模型。基准程序先预热 2 秒，再按指定时长重复处理同一张 NV12 测试帧，计入 RGA、NPU 和后处理耗时。第四个参数是目标 FPS 验收门槛，低于门槛返回非 0；第五个参数是类别文件。独立压测前先停止同一盒子上的其他推理任务。

```bash
build/RUNTIME-RK3576-BENCH --check-model models/yolov8n-rk3576-int8.rknn
build/RUNTIME-RK3576-BENCH models/yolov8n-rk3576-int8.rknn test.jpg 30 30 models/coco.names
ctest --test-dir build --output-on-failure
```

## 板端兼容性

在 Ubuntu 22.04.5、Linux 6.1.118、RKNPU 0.9.8、RKNN Runtime 2.3.2 和 libavformat 58 的 RK3576 盒子上实测。FFmpeg 4.x 的 RTSP 客户端使用 `stimeout`，新版使用 `timeout`。摄像头检测只需要 FFmpeg 解复用库。系统有 `ffprobe` 时安装器还会检查编码格式。

若厂商锁定了系统 libcurl，可在独立 SDK 目录解包开发头文件，设置 `PKG_CONFIG_PATH` 并通过 CMake 的 `CURL_INCLUDE_DIR`、`CURL_LIBRARY` 指定对应路径。已部署盒子的源码位于 `/opt/easyaiot/src/RUNTIME-RK3576`。在该盒子上编译或更新前运行 `source /opt/easyaiot/sdk/rk3576/env.sh`，保留板载驱动与厂商库。
