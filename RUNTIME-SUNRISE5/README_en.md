# RUNTIME-SUNRISE5

`RUNTIME-SUNRISE5` is EasyAIoT's standalone execution module for **D-Robotics RDK X5 (Sunrise 5)** edge AI boxes. It is a separate module alongside `RUNTIME` and `RUNTIME-RK3588`, with no shared source and no CPU/ONNX or software-codec fallback.

It uses the RDK X5 system runtimes directly:

- **VPU hardware decode**: `libmultimedia.so` (`hb_mm_mc_*`) decodes H.264 / H.265 to NV12;
- **BPU inference**: `libdnn.so` (`hbDNN*`) loads X5-compiled NV12 YOLOv8 `.bin` models;
- **VPU hardware encode**: `libmultimedia.so` H.264 encoder muxes annotated frames into FLV/RTMP;
- **Alerting and status**: libevent local HTTP `/health` and `/control/streaming/*`, libcurl HTTP alerts and heartbeats.

```text
RTSP H.264/H.265
   │ FFmpeg demux + Annex B BSF only (no software decode)
   ▼
X5 VPU decode ──► NV12 ──► OpenCV BGR ──► BPU (libdnn) YOLOv8
                                           │
                ┌──────────────────────────┼──────────────────────────┐
                ▼                          ▼                          ▼
       HTTP /health and control      HTTP alerts + JPEG         VPU H.264 encode
                                                               └─► FLV / RTMP (boxes drawn)
```

## Requirements

- Hardware: RDK X5 (`/proc/device-tree/model` starts with `D-Robotics X5`), Linux aarch64, Ubuntu 22.04;
- Devices: `/dev/bpu`, `/dev/vpu` readable/writable by the service user;
- Libraries/headers:
  - Runtime: `libdnn.so`, `libmultimedia.so` (from the RDK X5 system image, typically `/lib` and `/usr/hobot/lib`);
  - Build: `dnn/hb_dnn.h`, `hb_media_codec.h`, plus `opencv4`, `libavformat`, `libavcodec`, `libavutil`, `libevent`, `jsoncpp`, `libcurl`, `glib-2.0`;
- Model: a YOLOv8 NV12 `.bin` compiled for X5 with OpenExplorer, plus a line-per-class labels file (for example [models/coco.names](models/coco.names)).

There is no ONNX Runtime, CPU inference, software decode, or `libx264` fallback. Missing hardware, drivers, SDK libraries, or an incompatible model fails preflight, build, or `--check-model`.

## Model contract

At startup the runtime validates the `.bin` strictly:

- one model, one input: NV12 NCHW, `1 × 3/2 × side × side`, square `side` divisible by 32 (for example 640);
- six output heads (3 scales × 2):
  - even heads: F32 class logits, NHWC, last dimension equal to the number of labels;
  - odd heads: S32 DFL regression with per-channel symmetric SCALE, last dimension `4 × 16`;
- the file must end in `.bin`; labels must be non-empty. `--check-model` runs one real BPU inference on a blank frame.

The RDK X5 system model is used when present:

```text
/opt/hobot/model/x5/basic/yolov8_640x640_nv12.bin
```

The installer symlinks it to `/opt/easyaiot/RUNTIME-SUNRISE5/models/yolov8_640x640_nv12.bin`. Manifests may also point at any absolute or manifest-relative `.bin` and labels file. Platform `.bin` uploads are stored verbatim and validated for the `\x08\x01\x10\x01` header and matching labels.

## Model conversion and export

The model export system includes the `sunrise5` (D-Robotics RDK X5) target and produces `.bin` artifacts:

- PT checkpoints export ONNX at opset 11; uploaded ONNX graphs must use a static square FP32 NCHW input and a standard single-output YOLOv8/YOLO11 detection graph;
- Export jobs require 1–100 JPEG/PNG calibration images; the converter letterboxes them into raw RGB float32 `.rgbchw` files and invokes OpenExplorer `hb_mapper makertbin` (`bayes-e`);
- `MODEL-CONVERTER/sunrise5` rewrites the standard detection heads into the six NHWC outputs required by the runtime (three class-logit heads and three 64-channel DFL heads). See [MODEL-CONVERTER/README.md](../MODEL-CONVERTER/README.md) for the toolchain setup and build steps.

## Standalone deployment

The runtime does not depend on WEB, AI, VIDEO, MQTT, or Docker and can run offline. Run these commands from the repository root.

### 1. Preflight and dependencies

```bash
bash RUNTIME-SUNRISE5/install_linux.sh preflight
sudo bash RUNTIME-SUNRISE5/install_linux.sh deps
sudo bash RUNTIME-SUNRISE5/install_linux.sh preflight
```

The second preflight also checks build headers and pkg-config dependencies. Success prints `SUNRISE5_PREFLIGHT_OK ...`. The unified entry point is equivalent:

```bash
bash .scripts/docker/install_linux.sh sunrise5 preflight
```

### 2. Create a task manifest

```bash
cp RUNTIME-SUNRISE5/config/standalone.tasks.example.json x5.tasks.json
```

Minimal example using the built-in model (`model_id: -2`):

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
      "device_name": "North Gate",
      "rtsp_url": "rtsp://user:password@192.168.1.101/stream1",
      "models": ["person_vehicle"],
      "control_port": 8201,
      "alarm": {
        "enabled": true,
        "confidence_threshold": 0.45,
        "alert_class_names": ["person", "car"],
        "cooldown_time": 30,
        "alert_hook_url": "http://127.0.0.1:6000/video/alert/hook"
      }
    }
  ]
}
```

- Each `tasks` entry is one RTSP stream with its own INI, control port, and systemd process; multiple models per stream are supported (`model_path_1`, ...);
- Optional normalized polygon regions (`regions: {"gate": [[x,y], ...]}`);
- `alarm.enabled=true` requires `alert_hook_url` (platform mode uses VIDEO `/video/alert/hook`); alert JPEGs go to `/var/lib/easyaiot/sunrise5/alerts/<task_id>`;
- Setting `rtmp_url` enables `enable_rtmp=true` and publishes annotated H.264 FLV using `runtime.fps` and `bitrate_kbps`;
- `control_plane` and `remote_access` must remain disabled in standalone manifests; platform-managed tasks use VIDEO-generated INIs.

### 3. Validate and probe

```bash
bash RUNTIME-SUNRISE5/install_linux.sh config-check x5.tasks.json
bash RUNTIME-SUNRISE5/install_linux.sh probe x5.tasks.json
```

`probe` uses `ffprobe` to verify each RTSP stream is H.264/H.265 without printing camera credentials.

### 4. Install and start

```bash
sudo bash RUNTIME-SUNRISE5/install_linux.sh install x5.tasks.json
```

The installer validates and builds the module, installs `/opt/easyaiot/RUNTIME-SUNRISE5/{bin,models,scripts,config}`, writes 600-mode per-task INIs, installs `easyaiot-sunrise5@.service`, loads every model with `RUNTIME --check-model` on the BPU, and waits for each task's `/health` to show advancing VPU decode and BPU inference.

Re-run with `update` after changing the manifest:

```bash
sudo bash RUNTIME-SUNRISE5/install_linux.sh update x5.tasks.json
```

Available commands:

```text
preflight | deps | build | install-bin | test-deps
config-check/validate-config/check-config | probe/probe-streams
install/update <manifest.json> | list | status | verify | logs | start/stop/restart
enable/disable <task-id> | uninstall
test-feed install|start|stop|restart|status|uninstall
```

Operational checks:

```bash
bash RUNTIME-SUNRISE5/install_linux.sh list
bash RUNTIME-SUNRISE5/install_linux.sh status
bash RUNTIME-SUNRISE5/install_linux.sh verify
bash RUNTIME-SUNRISE5/install_linux.sh logs north-gate
curl -s http://127.0.0.1:8201/health
```

`/health` reports `service=RUNTIME-SUNRISE5`, `platform=sunrise5`, `decode_ep=hb_mm_mc`, `infer_ep=BPU`, and incrementing `frames_decoded`, `bpu_completed`, `detections`. With RTMP enabled it also reports `streaming=true`, `encode_ep=h264_vpu`, incrementing `frames_published`, and `rtmp_errors=0`.

### Loopback test feed

For boards without cameras, the module ships a loopback GStreamer RTSP source (`rtsp://127.0.0.1:18554/smoke`, 960×640@10 H.264 generated from the RDK X5 demo image `kite.jpg`):

```bash
sudo bash RUNTIME-SUNRISE5/install_linux.sh test-deps
sudo bash RUNTIME-SUNRISE5/install_linux.sh test-feed install
sudo bash RUNTIME-SUNRISE5/install_linux.sh install \
  RUNTIME-SUNRISE5/config/standalone.tasks.local-test.json
python3 RUNTIME-SUNRISE5/tests/board_smoke.py
```

`test-feed` uses `ffmpeg` to pre-encode the demo image into an Annex B H.264 loop with AUD (`--prepare`), then GStreamer appsrc serves it at 10 FPS. `--image` and `--clip` accept custom JPG/MP4/`.h264` sources.

## Platform integration

VIDEO supports target `sunrise5` (aliases `runtime-sunrise5`, `rdk-x5`, `rdkx5`):

- Auto-detection reads RDK X5 device-tree strings (`D-Robotics X5`, `Horizon ... X5`, `Sunrise 5`);
- Runtime module is `RUNTIME-SUNRISE5`; only `realtime` tasks are accepted (`snap`/`patrol` are rejected) and placement is limited to `local`/`node`;
- Model upload accepts `.bin`, checks the first 64 bytes begin with `\x08\x01\x10\x01`, requires labels, and rejects duplicate business model IDs; only built-in model ID `-2` (`yolov8_640x640_nv12.bin`) is currently available;
- Generated INIs use `target=sunrise5`, `[ai] frame_skip=...`, HTTP alerts/heartbeats (`algo_bus_transport=http`), and optional `rtmp_url`;
- Remote nodes use `/opt/easyaiot/RUNTIME-SUNRISE5/bin/RUNTIME`, library path `/usr/hobot/lib:/usr/lib/aarch64-linux-gnu`, and verify `sunrise5_preflight.sh`, `RUNTIME-SUNRISE5 --version`, and model files;
- For local Docker deployments, run `bash VIDEO/scripts/ensure_runtime_cpp.sh wire`. It builds or reuses `RUNTIME-SUNRISE5/build/RUNTIME`, stages linked libraries into `VIDEO/.runtime-sunrise5-libs/`, and writes `.docker-compose.runtime.override.yaml` mounting the module, staged libraries, `/opt/hobot/model/x5/basic` when present, and `/dev/bpu`, `/dev/vpu`, `/dev/ion`, `/dev/dri`.
- **Container ABI caveat**: RDK X5 vendor libraries and this runtime require Ubuntu 22.04 / `GLIBC_2.34` or newer. The default `VIDEO/Dockerfile.arm` is based on AlmaLinux 8 (glibc 2.28), so it cannot load the RDK X5 vendor libraries or this runtime. Use an ARM64 VIDEO image based on Ubuntu 22.04 (glibc >= 2.34) for local Docker deployments; `wire` prints a warning when it detects a newer GLIBC requirement. On an RDK X5 board, prefer `install_linux.sh install` and run as a host systemd service without Docker.

### Alerts and heartbeats

Alerts are POSTed as JSON to `[alarm] alert_hook_url` (VIDEO `/video/alert/hook` in platform mode), including `task_id`, `device_id`, `device_name`, `task_type=realtime`, `event`, `object`, `region`, `time`, `correlation_id`, `image_path`, and `information` (`detections`, `detection_count`); optional JPEG snapshots are written under `[alarm] image_dir`.

Heartbeats are POSTed every `heartbeat_interval_sec` to `heartbeat_url` with task/device/port/process metadata and `stream_runtime[0].status` (`inferencing` / `publishing` / `source_waiting`) plus last inference/detection/alert timestamps.

## Control API

Bound to `127.0.0.1:<task.control_port>` only:

- `GET /health`: runtime status and metrics;
- `GET /control/streaming/status`: streaming state;
- `POST /control/streaming/start` / `POST /control/streaming/stop`: enable/stop RTMP publishing (returns 409 without `rtmp_url`).

## Hardware validation

Validated on an RDK X5 (Ubuntu 22.04, `D-Robotics X5 MD V1.2`):

- `sunrise5_preflight.sh --build` passes with accessible `/dev/bpu` and `/dev/vpu`;
- `--check-model` loads the system YOLOv8 NV12 `.bin` with 80 COCO labels on the BPU;
- A 960×640@10 H.264 loopback stream decodes on the VPU and infers on the BPU at ~10 FPS (`avg_infer_ms ≈ 35 ms`);
- Region filtering, `kite` alert hook delivery, JPEG snapshot, and heartbeat status (`inferencing` / `publishing`) pass;
- Annotated RTMP output is captured by a local FLV receiver with `rtmp_errors=0`, and inference continues after stopping publishing;
- Manifest unit tests, platform-generated INI integration, and concurrent H.264/H.265 decode smoke tests pass.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `需要 RDK X5 / Sunrise 5 的 aarch64 系统` | Confirm `/proc/device-tree/model` is an RDK X5 device tree and the system is aarch64. |
| Missing or inaccessible `/dev/bpu` / `/dev/vpu` | Check `ls -l /dev/bpu /dev/vpu` and group permissions (`vpu` etc.). |
| Missing `libdnn.so` / `libmultimedia.so` | Confirm the RDK X5 SDK is installed and visible in `ldconfig -p`; container deployments must mount the vendor libraries. |
| Model self-check fails | Use an X5 OpenExplorer NV12 YOLOv8 `.bin` whose output channels match the labels; read the `--check-model` error. |
| `frames_decoded=0` after start | Verify the RTSP stream is H.264/H.265 and reachable with `probe` or `ffprobe`; inspect `logs` for connection/VPU errors. |
| No RTMP output or growing `rtmp_errors` | Check `rtmp_url`, receiver (SRS/media server), network/firewall, and `/control/streaming/status`. |
| Alerts not delivered | Verify `alert_hook_url` is a reachable HTTP(S) URL, the class is in `alert_class_names`, and the box center falls inside the configured region. |
