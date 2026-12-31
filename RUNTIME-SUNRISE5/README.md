# RUNTIME-SUNRISE5

`RUNTIME-SUNRISE5` 是 EasyAIoT 为 **地瓜机器人 RDK X5（D-Robotics Sunrise 5）** 边缘 AI 盒子提供的独立执行模块，与通用 `RUNTIME`、`RUNTIME-RK3588` 等模块并列，不共享源码，也不会回退到 CPU/ONNX 推理或软件编解码。

模块直接使用 RDK X5 的系统运行时：

- **VPU 硬件解码**：`libmultimedia.so`（`hb_mm_mc_*`）解码 H.264 / H.265，输出 NV12 帧；
- **BPU 推理**：`libdnn.so`（`hbDNN*`）加载 X5 编译的 NV12 YOLOv8 `.bin` 模型；
- **VPU 硬件编码**：`libmultimedia.so` H.264 编码器，叠加检测框后封装 FLV 推 RTMP；
- **告警与状态**：libevent 本地 HTTP `/health`、`/control/streaming/*`，libcurl 上报 HTTP 告警和心跳。

```text
RTSP H.264/H.265
   │ FFmpeg 仅解复用 + Annex B BSF（不做软件解码）
   ▼
X5 VPU 硬解 ──► NV12 ──► OpenCV 转 BGR ──► BPU（libdnn）YOLOv8
                                            │
                 ┌──────────────────────────┼──────────────────────────┐
                 ▼                          ▼                          ▼
       HTTP /health 与控制接口       HTTP 告警 + JPEG 抓拍          VPU H.264 编码
                                                                    └─► FLV / RTMP（画框）
```

## 硬件与运行要求

- 硬件：RDK X5（`/proc/device-tree/model` 为 `D-Robotics X5 ...`），Linux aarch64，Ubuntu 22.04；
- 设备节点：`/dev/bpu`、`/dev/vpu`（进程用户需可读写）；
- 系统库与头文件：
  - 运行：`libdnn.so`、`libmultimedia.so`（RDK X5 系统镜像自带，通常位于 `/lib` 与 `/usr/hobot/lib`）；
  - 构建：`dnn/hb_dnn.h`、`hb_media_codec.h`，以及 `opencv4`、`libavformat`、`libavcodec`、`libavutil`、`libevent`、`jsoncpp`、`libcurl`、`glib-2.0`；
- 模型：X5 OpenExplorer 工具链编译的 YOLOv8 NV12 `.bin`，类别文件为逐行类别名文本（例如内置 [models/coco.names](models/coco.names)）。

模块没有 ONNX Runtime、CPU 推理、软件解码或 `libx264` 回退路径；硬件/模型/配置不满足时会在启动或模型自检阶段直接报错。

## 模型契约

运行时启动时严格校验 `.bin`：

- 单模型文件、单输入：NV12 NCHW，`1 × 3/2 × side × side`，`side` 为 32 的倍数（如 640）；
- 6 个输出头（3 个尺度 × 2）：
  - 偶数头：F32 分类 logits，NHWC，最后一维等于类别数；
  - 奇数头：S32 DFL 回归，每通道对称 SCALE 量化，最后一维为 `4 × 16`；
- 模型文件必须以 `.bin` 结尾，类别文件非空；`--check-model` 会用空帧实际跑一次 BPU 推理。

发行包示例使用 RDK X5 系统自带模型：

```text
/opt/hobot/model/x5/basic/yolov8_640x640_nv12.bin
```

安装器会在存在时自动软链为 `/opt/easyaiot/RUNTIME-SUNRISE5/models/yolov8_640x640_nv12.bin`。如果盒子上的模型路径不同，可在清单中直接写绝对路径或相对清单文件路径；平台上传的 `.bin` 会原样保存并校验 `\x08\x01\x10\x01` 文件头与类别文件。

## 模型转换与导出

模型导出新增 `sunrise5`（地瓜 RDK X5）目标，产物为 `.bin`：

- PT 权重导出 ONNX 时使用 opset 11；直接上传的 ONNX 需为静态方形 FP32 NCHW 输入、标准 YOLOv8/YOLO11 单输出检测图；
- 导出任务需提供 1–100 张 JPEG/PNG 校准图片，转换模块按 letterbox 生成原始 RGB float32 `.rgbchw`，再调用 OpenExplorer `hb_mapper makertbin`（`bayes-e`）编译；
- 转换模块 `MODEL-CONVERTER/sunrise5` 会把标准检测头改写成运行时要求的 6 个 NHWC 输出（3 个分类 logits + 3 个 64 通道 DFL 回归），具体环境和构建方式见 [MODEL-CONVERTER/README.md](../MODEL-CONVERTER/README.md)。

## 独立一键部署

运行时本身不依赖 WEB、AI、VIDEO、MQTT 或 Docker，盒子可以完全离线运行。以下命令均在仓库根目录执行。

### 1. 预检与环境准备

```bash
# 只检查硬件、设备节点与系统库
bash RUNTIME-SUNRISE5/install_linux.sh preflight

# 安装编译依赖（需要 sudo）
sudo bash RUNTIME-SUNRISE5/install_linux.sh deps

# 同时检查编译头文件和 pkg-config 依赖
sudo bash RUNTIME-SUNRISE5/install_linux.sh preflight
```

成功时输出 `SUNRISE5_PREFLIGHT_OK ...`。也可以使用统一入口：

```bash
bash .scripts/docker/install_linux.sh sunrise5 preflight
```

### 2. 准备任务清单

复制示例并替换 RTSP 地址：

```bash
cp RUNTIME-SUNRISE5/config/standalone.tasks.example.json x5.tasks.json
```

最小清单（内置模型 `model_id: -2`，无需复制权重）：

```json
{
  "version": 1,
  "runtime": {"frame_skip": 2},
  "models": {
    "person_vehicle": {
      "path": "builtin:yolov8_640x640_nv12.bin",
      "classes": "builtin:coco.names",
      "model_id": -2
    }
  },
  "tasks": [
    {
      "id": "north-gate",
      "device_id": "camera-north-gate",
      "device_name": "园区北门",
      "rtsp_url": "rtsp://user:password@192.168.1.101/stream1",
      "models": ["person_vehicle"],
      "control_port": 8201,
      "alarm": {
        "enabled": true,
        "confidence_threshold": 0.45,
        "alert_class_names": ["person", "car"],
        "cooldown_time": 30
      }
    }
  ]
}
```

说明：

- 一个 `tasks` 元素对应一路 RTSP，每个任务有独立 INI、控制端口和 systemd 进程；同路可挂多个模型，配置中会生成 `model_path_1` 等字段；
- 区域过滤可选，使用归一化坐标多边形（`regions: {"gate": [[x,y], ...]}`）；
- `alarm.enabled=true` 时至少需要 `alert_hook_url`（或平台生成配置中的 VIDEO `/video/alert/hook`）；告警图片默认写入 `/var/lib/easyaiot/sunrise5/alerts/<task_id>`；
- 配置 `rtmp_url` 后自动开启 `enable_rtmp=true`，按 `runtime.fps` 和 `bitrate_kbps` 推带检测框的 H.264 FLV；
- 控制面/远程访问字段（`control_plane`、`remote_access`）在独立清单中必须保持 `enabled=false`；平台统管任务由 VIDEO 生成 INI/远程下发。

### 3. 静态校验与探测

```bash
# 只校验清单并打印任务与端口（不写系统）
bash RUNTIME-SUNRISE5/install_linux.sh config-check x5.tasks.json

# 校验清单并用 ffprobe 探测每路 RTSP 是否为 H.264/H.265（不打印摄像头凭据）
bash RUNTIME-SUNRISE5/install_linux.sh probe x5.tasks.json
```

### 4. 安装并启动

```bash
sudo bash RUNTIME-SUNRISE5/install_linux.sh install x5.tasks.json
```

安装器会：

1. 校验清单并编译（`build.sh` 会执行 `sunrise5_preflight.sh --build`）；
2. 安装二进制到 `/opt/easyaiot/RUNTIME-SUNRISE5/bin/RUNTIME`，脚本、模型软链与配置到 `/opt/easyaiot/RUNTIME-SUNRISE5/`；
3. 为每个任务生成 600 权限 INI，安装 `easyaiot-sunrise5@.service` systemd 模板；
4. 用 `RUNTIME --check-model` 在 BPU 上实际加载模型；
5. 确保每路服务启动并等待 `/health` 同时出现 VPU 解码帧和 BPU 推理推进。

修改清单后执行 `sudo bash RUNTIME-SUNRISE5/install_linux.sh update x5.tasks.json`。`install_linux.sh` 也支持：

```text
preflight | deps | build | install-bin | test-deps
config-check/validate-config/check-config | probe/probe-streams
install/update <清单.json> | list | status | verify | logs | start/stop/restart
enable/disable <任务ID> | uninstall
test-feed install|start|stop|restart|status|uninstall
```

常用验收：

```bash
bash RUNTIME-SUNRISE5/install_linux.sh list
bash RUNTIME-SUNRISE5/install_linux.sh status
bash RUNTIME-SUNRISE5/install_linux.sh verify
bash RUNTIME-SUNRISE5/install_linux.sh logs north-gate
curl -s http://127.0.0.1:8201/health
```

`/health` 中应看到 `service=RUNTIME-SUNRISE5`、`platform=sunrise5`、`decode_ep=hb_mm_mc`、`infer_ep=BPU`，并持续增长 `frames_decoded`、`bpu_completed`、`detections`；开启推流后 `streaming=true`、`encode_ep=h264_vpu`、`frames_published` 增长且 `rtmp_errors=0`。

### 没有摄像头时：本机回环测试流

模块自带回环 GStreamer RTSP 测试源（默认 `rtsp://127.0.0.1:18554/smoke`，960×640@10 H.264，画面为 RDK X5 自带 `kite.jpg` 演示图）：

```bash
# 首次安装 GStreamer RTSP 测试依赖（需要 sudo，联网 apt）
sudo bash RUNTIME-SUNRISE5/install_linux.sh test-deps

# 安装并启动测试流 systemd 服务
sudo bash RUNTIME-SUNRISE5/install_linux.sh test-feed install

# 安装最小本机测试清单并启动推理
sudo bash RUNTIME-SUNRISE5/install_linux.sh install \
  RUNTIME-SUNRISE5/config/standalone.tasks.local-test.json

# 板端端到端冒烟：告警 hook、JPEG 抓拍、心跳、区域过滤和计数推进
python3 RUNTIME-SUNRISE5/tests/board_smoke.py
```

测试源使用 FFmpeg 将演示图预编码为带 AUD 的 Annex B H.264 循环片段（`--prepare`），GStreamer 通过 appsrc 按 10 FPS 推送到 RTSP；也可用 `--image` 指定其他 JPG，或用 `--clip` 播放本机 MP4/`.h264` 片段。

### 平台接入

VIDEO 已支持目标 `sunrise5`（别名 `runtime-sunrise5`、`rdk-x5`、`rdkx5`）：

- 自动识别 RDK X5 设备树（`D-Robotics X5` / `Horizon ... X5` / `Sunrise 5`）；
- 运行模块 `RUNTIME-SUNRISE5`，仅支持 `realtime` 任务（`snap`/`patrol` 会被拒绝），调度策略限 `local`/`node`；
- 模型管理接受 `.bin` 上传：校验前 64 字节为 `\x08\x01\x10\x01`，必须同时上传类别文件，业务模型 ID 不可重复；内置模型 IDs 目前仅开放 `-2`（`yolov8_640x640_nv12.bin`）；
- 生成的 INI 使用 `target=sunrise5`、`[ai] frame_skip=...`、HTTP 告警/心跳（`algo_bus_transport=http`），可选 `rtmp_url`；
- 远程节点部署约定二进制路径为 `/opt/easyaiot/RUNTIME-SUNRISE5/bin/RUNTIME`，库路径 `/usr/hobot/lib:/usr/lib/aarch64-linux-gnu`，并校验 `sunrise5_preflight.sh`、`RUNTIME-SUNRISE5 --version` 与模型文件；
- 本机 Docker 部署可执行 `bash VIDEO/scripts/ensure_runtime_cpp.sh wire`：编译/复用 `RUNTIME-SUNRISE5/build/RUNTIME`，收集运行时依赖库到 `VIDEO/.runtime-sunrise5-libs/`，生成 `.docker-compose.runtime.override.yaml`，挂载模块、依赖库、`/opt/hobot/model/x5/basic`（若存在）与 `/dev/bpu`、`/dev/vpu`、`/dev/ion`、`/dev/dri`。
- **容器 ABI 注意**：RDK X5 系统库与本运行时依赖 Ubuntu 22.04 / `GLIBC_2.34` 及以上；`VIDEO/Dockerfile.arm` 默认基于 AlmaLinux 8（glibc 2.28），无法加载 RDK X5 厂商库和本运行时。本机 Docker 部署请使用 Ubuntu 22.04（glibc >= 2.34）的 ARM64 VIDEO 镜像；`wire` 检测到高版本 GLIBC 依赖时会给出警告。在 RDK X5 上推荐直接使用 `install_linux.sh install` 以宿主机服务方式运行（不依赖 Docker）。

### 告警与回调

告警 POST JSON 到 `[alarm] alert_hook_url`（平台配置为 VIDEO `/video/alert/hook`），字段包括 `task_id`、`device_id`、`device_name`、`task_type=realtime`、`event`、`object`、`region`、`time`、`correlation_id`、`image_path`、`information`（含 `detections`、`detection_count`）；可选 JPEG 抓拍路径位于 `[alarm] image_dir`。

心跳按 `[video_task] heartbeat_interval_sec` POST 到 `heartbeat_url`，包含任务/设备/端口/进程 ID、`stream_runtime[0].status`（`inferencing` / `publishing` / `source_waiting`）及最近推理/检测/告警时间。

## 控制接口

仅监听 `127.0.0.1:<task.control_port>`：

- `GET /health`：运行状态与指标；
- `GET /control/streaming/status`：推流开关状态；
- `POST /control/streaming/start` / `POST /control/streaming/stop`：启用或停止 RTMP 推流（未配置 `rtmp_url` 时返回 409）。

## 真机验收记录

在 RDK X5（Ubuntu 22.04，`D-Robotics X5 MD V1.2`，VPU + BPU 系统库）上验证：

- `sunrise5_preflight.sh --build` 通过，`/dev/bpu`、`/dev/vpu` 可访问；
- `--check-model` 成功加载 X5 系统内置 YOLOv8 NV12 `.bin`，类别为 COCO 80 类；
- 960×640@10 H.264 回环流持续 VPU 解码 + BPU 推理约 10 FPS，`avg_infer_ms ≈ 35 ms`；
- 区域过滤、`kite` 目标告警 hook、JPEG 抓拍、心跳上报（`inferencing` / `publishing`）通过；
- 带检测框 RTMP 推流可被本地 FLV 接收端完整收录，`rtmp_errors=0`，停止推流后推理继续；
- 清单模拟测试、平台生成 INI 集成测试与多路 H.264/H.265 解码冒烟均通过。

## 故障排查

| 现象 | 检查 |
| --- | --- |
| `需要 RDK X5 / Sunrise 5 的 aarch64 系统` | 确认 `/proc/device-tree/model` 为 RDK X5 设备树，且运行在板端 aarch64 系统。 |
| `缺少设备或访问权限 /dev/bpu` / `/dev/vpu` | 检查 `ls -l /dev/bpu /dev/vpu`，将运行用户加入对应组（如 `vpu`）或使用安装器默认创建的权限配置。 |
| `缺少 libdnn.so` / `libmultimedia.so` | 确认 RDK X5 系统镜像 SDK 已安装且 `ldconfig -p` 能查到；容器部署需挂载完整厂商库。 |
| 模型自检失败 | 确认使用 X5 OpenExplorer 编译的 NV12 YOLOv8 `.bin`，类别数与模型输出通道一致；查看 `--check-model` 报错。 |
| 启动后 `frames_decoded=0` | 用 `ffprobe` 或 `probe` 检查 RTSP 是否 H.264/H.265、网络是否可达；查看 `logs` 中的连接/VPU 错误。 |
| RTMP 不推流或 `rtmp_errors` 增长 | 检查清单 `rtmp_url`、接收端（SRS/媒体服务）是否监听、网络和防火墙；`/control/streaming/status` 确认已启用。 |
| 告警未到达 | 检查 `alert_hook_url` 是否为可达 HTTP(S) 地址、告警类别是否在 `alert_class_names` 且检测框中心落入区域。 |
