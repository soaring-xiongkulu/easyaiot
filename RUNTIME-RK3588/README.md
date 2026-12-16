# RUNTIME-RK3588

`RUNTIME-RK3588` 是 EasyAIoT 为 **Rockchip RK3588 边缘 AI 盒子量身定制**的执行模块，不是通用 `RUNTIME` 的兼容构建。它强制使用 RK3588 的 MPP 视频引擎、RGA 图像加速器和三核 NPU；设备、驱动或 SDK 任一不满足时直接拒绝构建或启动，不会切换 ONNX Runtime、CPU 推理、软件解码或 `libx264`。

## 硬件与项目价值

![RK3588 盒子前面板与无线扩展](../.image/rk3588/rk3588-front-wireless.jpg)

前面板提供 Wi-Fi 与多路 4G/5G 天线位，适合弱网、移动点位和蜂窝备链场景。视频在盒子本地完成解码与推理，只回传检测结果、告警和按需画面，可降低上行带宽与告警时延。

![RK3588 边缘 AI 盒子](../.image/rk3588/rk3588-box.jpg)

大面积金属鳍片机身有利于持续视频解码和 NPU 推理时散热。运行时通过固定缓冲池、固定任务队列和三核分配控制峰值资源，避免长时间运行后队列与内存持续增长。

![RK3588 盒子接口与双网口](../.image/rk3588/rk3588-io-panel.jpg)

双 RJ45、HDMI IN/OUT、USB、Type-C 和 SIM 等接口让盒子可同时连接摄像头侧网络、平台侧网络及本地显示/存储设备，适合园区、门店、工业和交通现场的一体化部署。

RK3588 官方规格包括 4×Cortex-A76 + 4×Cortex-A55、Mali-G610、2D 图像加速器、最高 8K 编解码能力，以及支持 INT4/INT8/INT16/FP16/BF16/TF32 的 6 TOPS 三核 NPU。本模块围绕这些片上单元建立专用数据通路，不把 RK3588 当作普通 ARM CPU 使用。

## 硬件流水线

模块的系统架构如下：

![RK3588 系统架构图](../.image/rk3588/rk3588-architecture.jpg)

压缩包从输入到输出的具体数据通路如下：

```text
RTSP/文件
   │ FFmpeg 仅解复用压缩包
   ▼
MPP 硬解 ──► 固定数量 NV12 DMA-BUF ──────────────┐
   │                                             │
   ├──► RGA 缩放/颜色转换 ─► RKNN 预分配输入 FD ─► 三核 NPU
   │                                             │
   └──► RGA 转 BGR（画框/告警图）──► RGA NV12 ─► h264_rkmpp ─► RTMP
```

关键实现：

- MPP 通过外部缓冲组输出 NV12 DMA-BUF，缓冲数量由 `mpp_buffer_count` 限制。
- RGA 导入的 DMA-BUF 与 RKNN 输入 FD 按生命周期缓存复用，不逐帧 `import/release`。
- RKNN 输入、9 个 INT8 输出张量启动时一次分配并通过 `rknn_set_io_mem` 绑定；输入由 RGA 直接写入，YOLOv8 DFL 后处理直接读取原生 `NC1HWC2`，不逐帧转成 FP32。
- 三个工作实例固定绑定 `RKNN_NPU_CORE_0/1/2`，相同模型启用权重内存共享。
- 每个 NPU 核拥有独立任务环和完成环，调度器优先投递到最短 lane；完成结果由单独汇聚线程发布，避免三核争抢共享任务锁。
- MPP 帧环、每核任务环、每核完成环和告警结果环均为固定容量；满载时淘汰最旧帧并计数，不阻塞拉流、不无限堆积。
- 纯推理模式不创建 BGR 帧池，也不执行显示链路颜色转换；只有启用告警取证或 RTMP 输出时才分配固定 BGR 池。
- `snap` 与 `patrol` 同样使用 MPP/RGA，不调用 OpenCV `VideoCapture` 软件解码。
- RTMP 仅使用 `h264_rkmpp`；编码器缺失时失败，不回退 `libx264`。

“零内存”在这里指**零拷贝优先、零无界增长、零逐帧大块分配**，并不表示进程占用 0 字节内存。压缩包进入 MPP 时仍有一次有界拷贝，画框和告警图片也需要固定 BGR 缓冲。

实现遵循 Rockchip MPP、RKNN Runtime 2 与 RGA 的官方接口约定，并严格校验硬件节点、驱动、张量布局和编解码能力。

## 强制运行条件

- RK3588/RK3588S，Linux aarch64；
- NPU 使用 `/dev/rknpu`、`/dev/rknpu0`，或 RKNPU 驱动绑定的 `/dev/dri/renderD*`。另外需要 RGA、MPP/VPU 和 DRM 节点。
- RKNN Runtime 2、librga、Rockchip MPP；
- FFmpeg/libavformat，以及带 `h264_rkmpp` 编码器的 Rockchip FFmpeg；
- OpenCV 只用于检测框、区域和告警图片，不承担解码、缩放预处理或推理。

## 独立一键部署

运行时本身不依赖 WEB、AI、VIDEO、MQTT 或 Docker，盒子可以完全离线运行。下面命令都在仓库根目录执行，第一次按顺序复制即可跑通一路视频。

### 1. 确认盒子可用

```bash
# 新盒子先确认设备节点，再补齐构建依赖和板端 RKNN SDK
bash RUNTIME-RK3588/scripts/rk3588_preflight.sh --devices
sudo bash .scripts/docker/install_linux.sh rk3588 deps
bash .scripts/docker/install_linux.sh rk3588 preflight
```

输出 `RK3588_PREFLIGHT_OK` 时会列出实际 NPU 节点。缺少 NPU 节点时，先检查当前系统内核是否加载并绑定了 Rockchip RKNPU 驱动。

`install` 和 `build` 也会补齐依赖。板上已有成套的 RKNN 运行库和头文件时，安装器直接使用它们。缺少 SDK 时，安装器会从官方 Toolkit2 v2.3.2 获取并校验 Linux aarch64 的 `librknnrt.so` 和 `rknn_api.h`，按需装到 `/usr/local/lib` 和 `/usr/local/include`。厂商 SDK 缺少配套文件时，安装器会提示补齐对应版本。

盒子访问不到 GitHub 时，把官方 SDK 中 `rknpu2/runtime/Linux/librknn_api/aarch64/librknnrt.so` 和 `include/rknn_api.h` 放到同一个目录，文件名保持原样。[Rockchip Toolkit2 v2.3.2 SDK](https://github.com/airockchip/rknn-toolkit2/tree/v2.3.2/rknpu2/runtime/Linux/librknn_api)

```bash
sudo env EASYAIOT_RK3588_RKNN_BUNDLE_DIR=/path/to/rknn-sdk-2.3.2 \
  bash .scripts/docker/install_linux.sh rk3588 deps
```

安装器会使用板端已经通过 `pkg-config` 提供的 FFmpeg 开发库，仅安装 OpenCV 的 `core`、`imgproc`、`imgcodecs` 开发包。这样可以保留厂商 FFmpeg 的 `h264_rkmpp` 支持，并避免 Ubuntu 通用开发包的版本冲突。

### 2. 确认内置模型和类别文件

发行包已经内置 Rockchip Model Zoo 优化版 YOLOv8n INT8 RKNN（1 输入 9 输出）和 [coco.names](models/coco.names)，可检测 COCO 中的人员、汽车、公交车、卡车等类别。先确认文件和校验值：

```bash
ls -lh RUNTIME-RK3588/models/yolov8n-rk3588-int8.rknn RUNTIME-RK3588/models/coco.names
sha256sum RUNTIME-RK3588/models/yolov8n-rk3588-int8.rknn
# 期望：249f097a108901fa9acbd74ac037f88a0a3d7e3be9ede7ddc07b824dcade3f1a
```

示例中的 `builtin:` 会从本发行包的 `RUNTIME-RK3588/models` 解析文件，因此复制清单后不用再改模型路径。平台演示库中的人、安全帽、反光衣等 12 条记录仍是通用 `.pt`/单输出 `.onnx`，不是这套运行时可加载的 RKNN；需要按下面“RKNN 模型”的契约分别重新导出后才能加入清单。

### 3. 写一份最小任务清单

第一次先不接平台，只跑一路视频；保留内置模型引用，把 RTSP 地址换成真实值：

```bash
cat > rk3588.tasks.json <<'JSON'
{
  "version": 1,
  "control_plane": { "enabled": false },
  "remote_access": { "enabled": false },
  "models": {
    "person_vehicle": {
      "path": "builtin:yolov8n-rk3588-int8.rknn",
      "classes": "builtin:coco.names",
      "sha256": "249f097a108901fa9acbd74ac037f88a0a3d7e3be9ede7ddc07b824dcade3f1a"
    }
  },
  "tasks": [
    {
      "id": "north-gate",
      "device_name": "园区北门",
      "rtsp_url": "rtsp://user:password@192.168.1.101/stream1",
      "models": ["person_vehicle"],
      "control_port": 8201
    }
  ]
}
JSON
```

模型只登记一次。要加第二路视频，复制一个 `tasks` 元素、换成新的 `id` 和 `rtsp_url` 即可；同一路要同时跑多个模型时，在 `models` 里再加一个键，并把键名放进该任务的 `models` 数组。`control_port` 是该路 `/health` 的端口，示例固定为 8201；不写时默认从 8200 开始按任务顺序分配。

清单里的 `rtsp://user:password@192.168.1.101/stream1` 是示例占位地址。安装/启动前脚本会自动探测每路 RTSP：先检查 TCP 端口（含 DNS/路由错误分类），再用 `ffprobe` 确认能取到 MPP 支持的视频编码（H.264/H.265/VP8/VP9/AV1/MJPEG）。地址不可达、仍含占位凭据或编码不支持时，脚本会打印探测原因、出错任务、要修改的清单路径和重跑命令，并中止在编译或改动服务之前。

### 4. 先校验，不改系统

```bash
bash RUNTIME-RK3588/install_linux.sh config-check ./rk3588.tasks.json
bash RUNTIME-RK3588/install_linux.sh probe ./rk3588.tasks.json
```

`config-check` 只做静态校验，不联网；看到 `任务清单校验通过` 说明路径、模型引用、任务 ID 和控制端口有效。`probe` 会实际探测清单中每一路 RTSP（也可 `probe north-gate` 检查已安装的单个任务），硬件预检和模型加载仍在安装阶段执行。

### 5. 安装并启动

```bash
sudo bash RUNTIME-RK3588/install_linux.sh install ./rk3588.tasks.json
```

安装器先静态校验清单并探测 RTSP 视频流，再做硬件预检和本机编译，然后用板端 RKNN 运行库试加载任务引用的模型。模型自检通过后，才会替换本机服务和逐路配置，并逐路等待 `/health` 通过。没有 systemd 时改用逐任务 PID 与日志；不会启动 Docker、WEB、AI、VIDEO 或 MQTT Agent（除非清单显式启用 `control_plane`）。统一入口 `bash .scripts/docker/install_linux.sh rk3588 <子命令>` 只是转交给同一个模块脚本，两种写法等价。

摄像头暂时离线、只想先把程序装好时，可用 `EASYAIOT_RK3588_SKIP_STREAM_CHECK=1` 跳过探测；摄像头恢复后再执行 `probe` 或 `start`。仍建议先修好地址，避免启动后反复重连。

### 没有摄像头时：新盒子本机验收

`RUNTIME-RK3588` 自带本机 GStreamer RTSP 测试流（`rtsp://127.0.0.1:18554/smoke` 与 `/smoke2`，640×360@15 H.264）和对应清单：

```bash
sudo bash RUNTIME-RK3588/install_linux.sh test-feed install
bash RUNTIME-RK3588/install_linux.sh probe RUNTIME-RK3588/config/standalone.tasks.local-test.json
sudo bash RUNTIME-RK3588/install_linux.sh install RUNTIME-RK3588/config/standalone.tasks.local-test.json
```

`test-feed install` 会安装并启动 systemd 测试流服务，自动尝试补齐 `python3-gi`、`gir1.2-gst-rtsp-server-1.0`；GStreamer 缺少 `openh264enc`/`rtph264pay` 时会明确提示要装的插件包。验收完成后改回现场清单 `update` 即可；测试流可用 `test-feed stop|status|uninstall` 管理。

### 6. 验收与日常运维

```bash
# 所有任务
bash RUNTIME-RK3588/install_linux.sh list
bash RUNTIME-RK3588/install_linux.sh status

# 只操作一路（任务 ID 就是清单里的 id）
bash RUNTIME-RK3588/install_linux.sh verify north-gate
bash RUNTIME-RK3588/install_linux.sh logs north-gate
bash RUNTIME-RK3588/install_linux.sh restart north-gate

# 直接查看这一路的硬件后端
curl -s http://127.0.0.1:8201/health
```

`verify` 通过表示该任务已有 MPP 硬解帧和成功的 RKNN 推理。接入实际摄像头后，间隔几秒查看两次 `/health`，确认 `metrics.mpp_frames` 和 `npu_completed` 都在增长。启用 RTMP 时还可检查 `encode_ep=h264_rkmpp`。不写任务 ID 时 `status`、`logs`、`verify`、`restart` 作用于全部视频流。`logs` 默认实时跟随，按 `Ctrl+C` 退出；只看最近 200 行可执行 `EASYAIOT_RK3588_LOG_FOLLOW=0 bash RUNTIME-RK3588/install_linux.sh logs north-gate`。

新盒子遇到启动问题时，按出错阶段排查：

| 现象 | 检查 |
| --- | --- |
| `未找到 RKNPU 设备节点` | 看 `/sys/class/drm/renderD*/device/driver` 是否指向 RKNPU，结合 `uname -r` 和 `sudo dmesg \| grep -i rknpu` 检查内核驱动。 |
| `RTSP 视频流不可用` / 日志 `No route to host` | 清单仍用示例地址，或盒子到摄像头网络不通。按 `[RK3588 修复指引]` 修改对应 `tasks[].rtsp_url`，用 `probe <清单>` 或 `ffprobe` 验证；无摄像头时按上一节用 `test-feed install` 和 `standalone.tasks.local-test.json` 验收。 |
| `视频编码 ... 不受 RK3588 MPP 支持` | 摄像头输出编码不在 MPP 支持列表（如 MPEG-4）。在摄像头或推流端改为 H.264 或 H.265，再用 `probe` 复测。 |
| 安装前模型自检失败 | 记录 `RKNN_CHECK` 打印的运行库路径和返回码。核对 RKNN 运行库与模型转换版本，驱动版本可从 `/sys/kernel/debug/rknpu/version` 读取。 |
| `/health` 已响应，帧数或推理数持续为零 | 查看该任务日志。MPP 解码帧不增长时检查 RTSP 和 MPP，解码增长而成功推理不增长时检查 RGA 和 RKNN。 |

LubanCat 5 V2 的实测环境为 Ubuntu 22.04、内核 6.1.84、RKNPU 0.9.8、RKNN Runtime 2.3.2 和板载 Rockchip FFmpeg 6.1。两路 640×360 H.264 测试流重启后持续以每路 15 FPS 解码与推理，抽样期间 NPU 队列丢帧为 0。项目中的 RTSP 地址是示例，接入正式摄像头时请换成现场地址。

修改清单（例如加一路视频）后重新编排：

```bash
sudo bash RUNTIME-RK3588/install_linux.sh update ./rk3588.tasks.json
```

需要单独编译而不安装时：

```bash
sudo bash RUNTIME-RK3588/install_linux.sh build
```

构建产物在 `RUNTIME-RK3588/build/`，可直接删除；卸载用 `bash RUNTIME-RK3588/install_linux.sh uninstall`，默认保留任务清单、逐路配置、模型和日志。

### 接入中心平台（可选）

需要中心统管时，在刚才的清单里加入 `control_plane`；需要从平台访问盒子时再打开 `remote_access`。不接平台则保持两个 `enabled` 都为 `false`：

```json
{
  "control_plane": {
    "enabled": true,
    "url": "http://平台IP:48080/admin-api/video/edge",
    "join_token": "中心平台配置的 EDGE_ENROLL_TOKEN",
    "node_name": "园区北区-RK3588-01"
  },
  "remote_access": {
    "enabled": false,
    "provider": "frp"
  }
}
```

- `control_plane.enabled=true`：安装器自动注册 MQTT Agent，首次通过 VIDEO 完成纳管，此后心跳、CPU/内存/温度、NPU、推理管线和 FRP 状态只走 MQTT；WEB 的独立“边缘计算”菜单会自动出现盒子，不需要手工建节点。
- 遥测链路固定为 `RK3588 → EMQX → iot-sink（鉴权、HMAC 验签、协议归一化、直接写 iot-video20）→ VIDEO / WEB`，不绕 Kafka，也不进入 NODE 模块。
- `remote_access.enabled=false`：不下载、不安装、不启动 frpc；盒子只主动连接 MQTT，不暴露任何公网端口。
- `remote_access.enabled=true`：一键安装并校验 arm64 frpc；`service.enabled` 与 `ssh.enabled` 分别控制状态服务和 SSH 隧道。FRP 只解决“从平台访问/登录盒子”，不承载心跳和指标，因此隧道短暂中断不会破坏 MQTT 统管。
- MQTT 除 Broker 登录鉴权外，每条消息还使用节点独立 token 做 HMAC-SHA256，并校验时间窗、Topic/nodeId 与 messageId 去重；FRP token、SSH 凭据不会进入 WEB 返回值。

清单与平台 `RUNTIME` 的运行约定一致：

- `models` 集中登记 RKNN 模型、类别文件与可选业务模型 ID；模型安装一次，可被任意任务复用；
- `tasks` 每一项代表一路 RTSP，`models` 数组决定该路同时运行哪些模型；增加视频流只需增加任务；
- 每路实时视频生成独立 INI、控制端口和受监管进程，某一路故障不会把其他路一起带走；
- 全部路径、模型引用、任务 ID 和控制端口先校验后安装，避免部署到一半才发现配置错误。

启用平台纳管时才会安装轻量 MQTT Agent；启用 FRP 时才会下载、校验并注册 frpc。安装后的清单保存在 `/etc/easyaiot/runtime-rk3588/tasks.json`，也可以直接编辑它再执行 `update`。旧版单流环境变量仍会自动转换为一条任务，仅用于向后兼容。

### 告警投递（可选）

任务默认不产生告警：`alarm.enabled` 和 `mqtt.transport` 的缺省值分别是 `false` 和 `off`。需要告警时按形态二选一，改完清单执行 `update`：

- **接入中心**：`mqtt.transport` 设为 `mqtt`，`mqtt.broker_urls` 指向中心 EMQX；告警发布到 `mqtt/iot-alert-notification`，由中心的 iot-sink 落库、iot-message 下发通知。mini 中心不部署 iot-message，告警只落库、在平台内展示，不下发通知；需要通知时中心用 standard 或 full。
- **不接中心**：`mqtt.transport` 设为 `http`，并在任务的 `alarm.alert_hook_url` 填一个 VIDEO 的 `/video/alert/hook` 地址；告警由该 VIDEO 直接落库，没有通知下发。

在上面最小清单的基础上加两处即可（`mqtt` 写在顶层供所有任务共用，也可以写进单个任务）：

```json
{
  "mqtt": { "transport": "mqtt", "broker_urls": "中心IP:1883" },
  "tasks": [
    {
      "id": "north-gate",
      "alarm": { "enabled": true, "cooldown_time": 30 }
    }
  ]
}
```

板端不部署 POST 定制后处理，安装器因此让运行进程默认带着 `POST_ENABLED=false` 启动，告警直接发布。确需让盒子的事件进入中心 POST 时再覆盖它，并一并提供 `NACOS_SERVER`（或 `POST_BASE_URL`）：systemd 下用 `systemctl edit easyaiot-runtime-rk3588@.service` 加 drop-in；没有 systemd 时执行 `sudo env POST_ENABLED=true bash RUNTIME-RK3588/install_linux.sh start`。POST 探活失败时默认 fail-open，告警带着旁路标记直接发布，不会阻塞；要求 POST 不可用即抑制告警时再显式设置 `POST_FAIL_STRATEGY=closed`。

交叉编译时必须提供 aarch64 RK3588 工具链，并通过 `ROCKCHIP_SDK_ROOT` 指向包含 RKNN/RGA/MPP 头文件和库的 SDK sysroot。CMake 在非 aarch64 或依赖缺失时会直接报错。

## RKNN 模型

运行时只接受 RK3588 专用 INT8 `.rknn`，输出契约有两种：

- **YOLOv8/YOLO11**（Rockchip Model Zoo 优化版约定）：1 输入、9 输出，三个尺度各包含 DFL 框、分类分数和分数和张量。发行包内置的 YOLOv8n 就是这种。
- **YOLO26**：1 输入、2 输出，分别是已解码的 N 通道分类分数和 4 通道框。

普通 Ultralytics 单输出 ONNX/RKNN、FP 模型以及其他输出契约会在启动时被拒绝，避免“能运行但结果错”或悄悄走低性能路径。发行包内置模型由 RKNN-Toolkit2 2.3.2 生成；若盒子的 `librknnrt` 版本不兼容，使用匹配盒子运行库版本的 Toolkit2 重新生成。

若启动在 RKNN 模型初始化阶段失败，可在盒子上单独检查 `librknnrt` 和 NPU 驱动能否加载内置模型。自检会先打印实际加载的 `librknnrt` 路径，成功时 `RKNN_CHECK_OK` 会显示运行库和驱动版本。

```bash
./RUNTIME-RK3588/bin/RUNTIME-RK3588-BENCH --check-model \
  ./RUNTIME-RK3588/models/yolov8n-rk3588-int8.rknn
```

在安装 RKNN-Toolkit2 的转换机上下载官方优化 ONNX 并转换：

```bash
./RUNTIME-RK3588/scripts/prepare_yolov8n_rk3588.sh \
  calibration.txt /opt/models/yolov8n-rk3588-int8.rknn
```

`calibration.txt` 每行一个有代表性的现场图片路径。脚本采用 Rockchip Model Zoo 的 YOLOv8 九输出优化模型约定，目标固定为 `rk3588`、INT8、优化等级 3，并在转换前验证 1 输入/9 输出契约。

自训练的 YOLOv8/YOLO11 或 YOLO26 模型，先用 `optimize_yolo_onnx.py` 把 Ultralytics 导出的单输出检测 ONNX 改写成上述契约，再转换：

```bash
python3 ./RUNTIME-RK3588/scripts/optimize_yolo_onnx.py \
  /path/to/yolo26n.onnx /path/to/yolo26n-optimized.onnx --verify
python3 ./RUNTIME-RK3588/scripts/convert_rknn_model.py \
  /path/to/yolo26n-optimized.onnx /opt/models/yolo26n-rk3588-int8.rknn \
  --dataset calibration.txt
```

`optimize_yolo_onnx.py` 按检测头的框通道数自动选择布局：框通道为 4 时按 YOLO26 处理，否则按 DFL 处理，也可以用 `--mode` 显式指定。`--verify` 需要 ONNX Runtime，会用随机输入对照改写前后的输出。两个脚本也随发行包安装在 `scripts/` 目录。

## 配置

```ini
[ai]
enable=true
model_path=/opt/easyaiot/RUNTIME-RK3588/models/yolov8n-rk3588-int8.rknn
classes_path=/opt/easyaiot/RUNTIME-RK3588/models/coco.names
frame_skip=1

[rk3588]
npu_workers=3
task_queue_depth=2
frame_pool_size=6
mpp_buffer_count=8
use_sram=true
enable_perf_query=false
```

资源参数都带硬上限：NPU worker 为 1–3，`task_queue_depth` 是**每个 NPU lane** 的环深度（1–16），帧池 3–32，MPP 缓冲 4–32。实时场景建议从 `3/2/6/8` 开始；`enable_perf_query=false` 可避免逐帧性能查询影响极限吞吐，吞吐计数本身仍会持续统计。

`GET /health` 会返回 `infer_ep=rknn-rk3588-3core-ring`、`decode_ep=mpp-rk3588`、`encode_ep=h264_rkmpp`，以及 `npu_throughput_fps`、`npu_completed`、NPU 采样耗时与环队列丢帧计数。任何字段出现通用 CPU 后端都应视为部署错误；本模块本身没有这些回退代码。

## 150 FPS 真机基准

构建会同时生成 `RUNTIME-RK3588-BENCH`。工具在计时前把测试图片转成 NV12 DMA-BUF，随后压测正式任务所用的 RGA 预处理、三核 RKNN 和 INT8 后处理。运行前请停止同板上的推理任务，默认门槛是三核合计 150 FPS。

```bash
/opt/easyaiot/RUNTIME-RK3588/bin/RUNTIME-RK3588-BENCH \
  /opt/easyaiot/RUNTIME-RK3588/models/yolov8n-rk3588-int8.rknn \
  test.jpg 30 150 \
  /opt/easyaiot/RUNTIME-RK3588/models/coco.names
```

验收条件为 `BENCH_PASS`、`dropped=0` 和 `failed=0`。硬件预热或推理失败时会提前退出。150 FPS 衡量固定模型在三核上的合计推理吞吐。真实摄像头的吞吐和掉帧以现场 RTSP 长时间运行的数据为准。

上述 LubanCat 5 V2 使用内置 YOLOv8n INT8、640×360 测试图片和默认三核配置，30 秒完成 5,378 次推理，实测 **179.267 FPS**，丢帧和失败均为 0。

## 真机验收

仓库开发机不是 RK3588 时只能做语法和逻辑检查，最终交付必须在目标盒子完成：

1. `rk3588_preflight.sh` 全部通过；
2. 连续运行至少 2 小时，进程 RSS 与 DMA 占用进入稳定区间，不随帧数线性增长；
3. `/health` 三个 EP 均为 RK3588 硬件后端；
4. 使用上述基准记录 `npu_throughput_fps`，并记录每路输入分辨率/FPS、`npu_duration_us`、端到端 P50/P95、队列丢帧和温度；
5. 同时开启目标路数、告警截图和 RTMP 后复测，确认没有热降频与驱动错误。

性能没有脱离模型、分辨率、码流和散热条件的单一“最大值”；以目标盒子的持续 P95 和稳定性为验收标准。
