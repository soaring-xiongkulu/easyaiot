# RUNTIME-RK3568

[English](README_en.md)

RK3568 边缘盒子的独立 C++ 运行时，与通用 `RUNTIME` 分开维护。每路 RTSP 由独立的 systemd 实例监管。FFmpeg 解复用，MPP 解码为 NV12 DMA-BUF，RGA 将图像缩放并转换到模型输入，RKNN 在单核 RKNPU 上执行 INT8 检测。`npu_workers` 固定为 1，推理端点为 `rknn-rk3568-1core-ring`，解码端点为 `mpp-rk3568`。

设备树必须声明 `rockchip,rk3568`。预检会检查 aarch64、RKNPU、RGA、MPP 和 DRM；RKNPU 可能在 `/dev/rknpu`、`/dev/rknpu0`，也可能绑定在 DRM render 节点（例如 `/dev/dri/renderD129`）。板上需要厂商 MPP、RGA 库及对应开发头文件。启用带画框的 RTMP 推流还需要链接提供 `h264_rkmpp` 的 FFmpeg。

模块只接受 RK3568 专用 INT8 `.rknn`，不提供 ONNX、CPU 推理或软件解码回退；缺少硬件节点、驱动或模型契约不符时直接拒绝启动。

## 业务价值

RK3568 是低成本、低功耗的单核 NPU 边缘盒子。**单体模式**把 FFmpeg 解复用、MPP 硬解、RGA 预处理和 RKNN INT8 推理全部放在摄像头旁边的盒子里，原始视频不必回传中心，减少回传带宽和中心算力占用、降低告警时延，断网时也能独立持续检测；**集群模式**在同一运行时上增加轻量 MQTT Agent，把多台 RK3568 盒子统一接入中心 WEB「边缘计算」菜单，集中查看设备健康、温度、NPU、推理管线和纳管状态，单台盒子或单路任务故障不影响其他点位，适合门店、园区、仓库等成本敏感、需要大规模布点的场景。

## 单体部署（standalone）

在 RK3568 Linux 板上操作。以下命令从模块目录执行。`deps` 会安装编译工具和 OpenCV/glog/jsoncpp 开发包，并准备 RKNN Runtime 2.3.2 的 `librknnrt.so` 与 `rknn_api.h`。SDK 默认放在模块内的 `.rk3568-sdk`，不会覆盖厂商自带的 `/usr/lib/librknnrt.so`。内存较小的板卡可设置 `BUILD_JOBS=2`。

```bash
cd RUNTIME-RK3568
bash scripts/rk3568_preflight.sh --devices
sudo bash install_linux.sh deps
sudo bash install_linux.sh test-feed install
sudo bash install_linux.sh install config/standalone.tasks.local-test.json
sudo bash install_linux.sh verify
```

厂商 SDK 已安装在自定义目录时，设置 `ROCKCHIP_SDK_ROOT` 指向包含 `include/rknn_api.h` 和 `lib/librknnrt.so` 的目录。盒子访问不了 GitHub 时，把官方 SDK 中 `rknpu2/runtime/Linux/librknn_api/aarch64/librknnrt.so` 和 `include/rknn_api.h` 放到同一目录，通过 `EASYAIOT_RK3568_RKNN_BUNDLE_DIR` 指定离线目录；脚本会先校验两者的 SHA-256 再安装。[Rockchip Toolkit2 v2.3.2 SDK](https://github.com/airockchip/rknn-toolkit2/tree/v2.3.2/rknpu2/runtime/Linux/librknn_api)

从仓库根目录也可以使用 `sudo bash .scripts/docker/install_linux.sh rk3568 <子命令>`。平台任务选择 `rk3568`，本机自动识别读取设备树。独立运行无需部署中心服务。纳管配置见 [任务清单示例](config/standalone.tasks.example.json) 中的 `control_plane`，默认关闭。

### 本机双路验收

[测试清单](config/standalone.tasks.local-test.json) 使用同一份内置模型，输入为两路 640×360、15 FPS 的 H.264 测试图。测试源与独立任务的控制接口默认只监听回环地址；需要从其他主机直接控制时可在运行环境中设置 `RUNTIME_RK3568_CONTROL_HOST=0.0.0.0`。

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
sudo journalctl -u easyaiot-runtime-rk3568@north-gate -n 40 --no-pager
```

在两次采样之间检查 `metrics.mpp_frames`、`metrics.rga_operations` 和 `npu_completed` 是否持续增加，同时检查 `metrics.npu_failed` 和 `npu_queue_drops`。`streaming` 表示 RTMP 输出状态，纯推理任务该值为 `false`。

`test-feed install` 会安装并启动 systemd 测试流服务，自动尝试补齐 `python3-gi`、`gir1.2-gst-rtsp-server-1.0`；GStreamer 缺少 `h264` 编码插件或 `rtph264pay` 时会提示需要安装的包。验收完成后改回现场清单执行 `update`，测试流可用 `test-feed stop|status|uninstall` 管理。

### 切换到现场摄像头

将示例复制到受限文件，编辑 `tasks`。每路填写真实的 `rtsp_url`、唯一的 `id` 和 `control_port`，删去多余任务。控制端口范围为 8000 到 9000。

```bash
sudo install -m 600 config/standalone.tasks.example.json /etc/easyaiot/rk3568-cameras.json
sudoedit /etc/easyaiot/rk3568-cameras.json
sudo bash install_linux.sh config-check /etc/easyaiot/rk3568-cameras.json
sudo bash install_linux.sh probe /etc/easyaiot/rk3568-cameras.json
sudo bash install_linux.sh update /etc/easyaiot/rk3568-cameras.json
sudo bash install_linux.sh verify
sudo bash install_linux.sh test-feed uninstall
```

首次直接部署摄像头可使用 `install <清单>`。系统将清单保存为 `/etc/easyaiot/runtime-rk3568/tasks.json`，每路 INI 在同级的 `tasks/` 中生成。后续编辑已安装清单后运行 `sudo bash install_linux.sh update`。程序安装到 `/opt/easyaiot/RUNTIME-RK3568/bin`，服务名为 `easyaiot-runtime-rk3568@<任务ID>.service`。支持 `start`、`stop`、`restart`、`logs` 和 `verify`，各命令可追加任务 ID。

## 集群部署（cluster）

中心平台使用 `mini`、`standard` 或 `full` 任一档即可（盒子经 EMQX + iot-sink 上报，`edge` 档不包含这些服务）。在中心仓库根目录执行：

```bash
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start
```

在 RK3568 盒子仓库根目录执行。复制并编辑清单，将 `control_plane.enabled` 设为 `true` 并填写中心地址、注册口令和节点名；已安装过的盒子改完清单后执行 `update`：

```bash
cp RUNTIME-RK3568/config/standalone.tasks.example.json ./rk3568.tasks.json
# 编辑 tasks[].rtsp_url，以及 control_plane.enabled/url/join_token/node_name
bash .scripts/docker/install_linux.sh rk3568 config-check ./rk3568.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3568 install ./rk3568.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3568 update ./rk3568.tasks.json
bash .scripts/docker/install_linux.sh rk3568 status
```

清单里的 `control_plane` 段示例（示例文件默认关闭，集群部署时打开）：

```json
"control_plane": {
  "enabled": true,
  "url": "http://<中心IP>:48080/admin-api/video/edge",
  "join_token": "<中心 EDGE_ENROLL_TOKEN；中心未设置则留空>",
  "node_name": "园区北区-RK3568-01"
}
```

启用后安装器只额外安装并启动轻量 MQTT Agent，首次通过中心 VIDEO 完成纳管，盒子出现在 WEB「边缘计算」菜单；心跳、CPU/内存/温度、NPU 与每路推理管线状态按 `RK3568` 上报。告警按清单中的 `alarm` 与 `mqtt` 配置投递；不接中心时保持 `control_plane.enabled=false`，按单体部署即可。需要从平台访问盒子时再启用 `remote_access`；`status` 会显示「MQTT 平台纳管：在线/未运行/未启用」。

## 模型与复测

内置 [YOLOv8n INT8](models/yolov8n-rk3568-int8.rknn) 使用 RKNN Toolkit2 2.3.2、`target_platform=rk3568` 和 [COCO 类别表](models/coco.names)。模型由工作区 YOLOv8n ONNX 改写为九输出 DFL 检测头，再用 12 张样本图量化，适合验证部署和硬件链路。正式使用前建议用现场图片重新校准，在带标注的验证集上评估精度。不同芯片的 RKNN 文件需要分别编译。

```bash
sha256sum models/yolov8n-rk3568-int8.rknn
# 期望：cdf8b81cd0f97f593e64b5011f3005c8e81826eb45c7d2daeaa8319ca664668d
```

在安装 Toolkit2 的转换机上执行。校准文件每行填写一张代表性图片的绝对路径。使用新模型时，同步修改清单中的 `path`、`classes` 和 `sha256`。

```bash
python3 scripts/optimize_yolo_onnx.py detector.onnx optimized.onnx --verify
python3 scripts/convert_rknn_model.py optimized.onnx detector-rk3568.rknn --dataset calibration.txt
sha256sum detector-rk3568.rknn
```

也可直接使用 `scripts/prepare_yolov8n_rk3568.sh calibration.txt` 下载官方优化 YOLOv8n 并转换。在盒子上可通过下列命令验证安装后的模型。基准程序先预热 2 秒，再按指定时长重复处理同一张 NV12 测试帧，计入 RGA、NPU 和后处理耗时。第五个参数是验收门槛。独立压测前先停止同一盒子上的其他推理任务。

```bash
build/RUNTIME-RK3568-BENCH --check-model models/yolov8n-rk3568-int8.rknn
build/RUNTIME-RK3568-BENCH models/yolov8n-rk3568-int8.rknn test.jpg 30 30 models/coco.names
(cd build && ctest --output-on-failure)
```

## 板端兼容性

在 KickPi K1A（RK3568、4×Cortex-A55、单核 RKNPU）、Debian 11、Linux 5.10.160、RKNPU 0.9.8、RKNN Runtime 2.3.2 和 FFmpeg 4.3.7 的盒子上实测。RKNPU 绑定在 `/dev/dri/renderD129`，GPU DRM 节点为 `/dev/dri/renderD128`；预检与平台自检都按驱动绑定关系查找 RKNPU 节点，不写死编号。

内置模型在 10 秒基准中实测约 25–27 FPS（不同运行间为 24.8–26.7 FPS），目标门槛 10 FPS；双路本地测试流各以 15 FPS 解码并完成推理。FFmpeg 4.x 的 RTSP 客户端使用 `stimeout`，新版使用 `timeout`；摄像头检测只需要 FFmpeg 解复用库。系统有 `ffprobe` 时安装器还会检查编码格式。

若 `ROCKCHIP_SDK_ROOT` 指向的自定义 SDK 已有 `librknnrt.so` 或 `rknn_api.h` 且版本不匹配，脚本会报错而不是覆盖；请换用独立目录并清理旧的文件。盒子上编译或手动运行程序前可先 `source scripts/env.sh`，让动态库搜索路径优先使用模块内 SDK 与 `lib/`。安装后的服务由 `$ORIGIN/../lib` 加载安装目录中的匹配版 `librknnrt.so`。
