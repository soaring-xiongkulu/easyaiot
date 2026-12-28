# RUNTIME-RK3568

[中文](README.md)

Standalone C++ runtime for Rockchip RK3568 edge boxes, maintained separately from the generic `RUNTIME`. Each RTSP stream has its own supervised systemd instance. FFmpeg demuxes packets, MPP decodes into NV12 DMA buffers, RGA resizes and converts frames to the model input, and RKNN runs INT8 detection on the single RKNPU core. `npu_workers` is fixed at 1; the inference endpoint is `rknn-rk3568-1core-ring` and the decode endpoint is `mpp-rk3568`.

The device tree must declare `rockchip,rk3568`. Preflight checks aarch64, RKNPU, RGA, MPP and DRM. RKNPU may appear as `/dev/rknpu`, `/dev/rknpu0`, or a DRM render node bound to the RKNPU driver such as `/dev/dri/renderD129`. Provide the vendor MPP and RGA libraries and their development headers; RTMP output with drawing requires an FFmpeg build with `h264_rkmpp`.

Only RK3568 INT8 `.rknn` models with the supported output contract are accepted. There is no ONNX, CPU inference or software-decode fallback; missing hardware or an incompatible model stops startup.

## Business value

RK3568 is a low-cost, low-power edge box with a single NPU core. **Standalone mode** runs FFmpeg demuxing, MPP hardware decode, RGA preprocessing and RKNN INT8 inference next to the cameras; raw video does not need to leave the local network, which reduces backhaul bandwidth and central compute load, lowers alert latency, and keeps detection working when the uplink is down. **Cluster mode** adds a lightweight MQTT agent to the same runtime so many RK3568 boxes are enrolled in the central WEB **Edge Computing** menu, with unified device health, temperature, NPU, pipeline and enrollment status. One failed box or stream does not affect other sites, which makes it suitable for cost-sensitive, high-volume rollouts across shops, campuses and warehouses.

## Standalone deployment

On an RK3568 Linux board, run these commands from this module. `deps` installs the compiler toolchain plus OpenCV/glog/jsoncpp development packages and prepares RKNN Runtime 2.3.2 (`librknnrt.so` and `rknn_api.h`). The SDK is stored in the module-local `.rk3568-sdk` directory and never overwrites the vendor `/usr/lib/librknnrt.so`. Boards with limited memory can set `BUILD_JOBS=2`.

```bash
cd RUNTIME-RK3568
bash scripts/rk3568_preflight.sh --devices
sudo bash install_linux.sh deps
sudo bash install_linux.sh test-feed install
sudo bash install_linux.sh install config/standalone.tasks.local-test.json
sudo bash install_linux.sh verify
```

For a custom vendor SDK, point `ROCKCHIP_SDK_ROOT` to a directory containing `include/rknn_api.h` and `lib/librknnrt.so`. Offline boards can place the official `rknpu2/runtime/Linux/librknn_api/aarch64/librknnrt.so` and `include/rknn_api.h` in one directory and set `EASYAIOT_RK3568_RKNN_BUNDLE_DIR`; the script verifies both SHA-256 checksums before installing. [Rockchip Toolkit2 v2.3.2 SDK](https://github.com/airockchip/rknn-toolkit2/tree/v2.3.2/rknpu2/runtime/Linux/librknn_api)

From the repository root, `sudo bash .scripts/docker/install_linux.sh rk3568 <subcommand>` forwards to the same module script. Standalone operation needs no center services. `control_plane` in the [example manifest](config/standalone.tasks.example.json) is optional and disabled by default.

The local test runs two 640×360 H.264 streams at 15 FPS on ports 8201 and 8202. Check that `metrics.mpp_frames`, `metrics.rga_operations` and `npu_completed` increase; `streaming` refers to optional RTMP output, which is `false` for inference-only tasks. Health and test-feed endpoints listen on loopback by default; set `RUNTIME_RK3568_CONTROL_HOST=0.0.0.0` only for direct remote control.

```bash
bash install_linux.sh list
bash install_linux.sh status
bash install_linux.sh verify
curl -fsS http://127.0.0.1:8201/health
curl -fsS http://127.0.0.1:8202/health
sudo journalctl -u easyaiot-runtime-rk3568@north-gate -n 40 --no-pager
```

`test-feed install` installs and starts a systemd RTSP test feed and tries to install `python3-gi` and `gir1.2-gst-rtsp-server-1.0`. Stop or remove it with `test-feed stop|uninstall` after validating real cameras.

## Connect cameras

Copy the [example manifest](config/standalone.tasks.example.json), replace its RTSP URLs and assign each task a unique ID and control port (8000–9000).

```bash
sudo install -m 600 config/standalone.tasks.example.json /etc/easyaiot/rk3568-cameras.json
sudoedit /etc/easyaiot/rk3568-cameras.json
sudo bash install_linux.sh config-check /etc/easyaiot/rk3568-cameras.json
sudo bash install_linux.sh probe /etc/easyaiot/rk3568-cameras.json
sudo bash install_linux.sh update /etc/easyaiot/rk3568-cameras.json
sudo bash install_linux.sh verify
sudo bash install_linux.sh test-feed uninstall
```

The installed manifest is `/etc/easyaiot/runtime-rk3568/tasks.json`, with per-stream INI files under `tasks/` in the same directory. Services are `easyaiot-runtime-rk3568@<task-id>.service`; binaries are installed under `/opt/easyaiot/RUNTIME-RK3568/bin`. Use `status`, `logs`, `restart` and `verify` with an optional task ID.

## Cluster deployment

The central platform can use the `mini`, `standard` or `full` profile (the box reports through EMQX + iot-sink, which the `edge` profile does not include). Run this from the repository root on the center:

```bash
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start
```

Run the following from the repository root on the RK3568 box. Copy and edit the manifest, set `control_plane.enabled` to `true`, and fill in the center URL, enrollment token and node name; on an installed box, run `update` after editing the manifest:

```bash
cp RUNTIME-RK3568/config/standalone.tasks.example.json ./rk3568.tasks.json
# Edit tasks[].rtsp_url and control_plane.enabled/url/join_token/node_name
bash .scripts/docker/install_linux.sh rk3568 config-check ./rk3568.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3568 install ./rk3568.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3568 update ./rk3568.tasks.json
bash .scripts/docker/install_linux.sh rk3568 status
```

Example `control_plane` section (disabled by default in the example manifest; enable it for cluster deployment):

```json
"control_plane": {
  "enabled": true,
  "url": "http://<center-ip>:48080/admin-api/video/edge",
  "join_token": "<central EDGE_ENROLL_TOKEN; leave empty if the center sets none>",
  "node_name": "Park North-RK3568-01"
}
```

When enabled, the installer additionally installs and starts only the lightweight MQTT agent. On first enrollment the box appears in the central WEB **Edge Computing** menu; heartbeats, CPU/memory/temperature, NPU and per-stream pipeline status are reported as `RK3568`. Alerts follow the manifest's `alarm` and `mqtt` settings. Keep `control_plane.enabled=false` and use standalone deployment when there is no center. Enable `remote_access` only if the platform needs to reach the box; `status` shows whether MQTT management is online.

## Models

The bundled [YOLOv8n INT8 model](models/yolov8n-rk3568-int8.rknn) uses RKNN Toolkit2 2.3.2, `target_platform=rk3568` and the [COCO label list](models/coco.names). It has nine DFL outputs and was calibrated with 12 sample images for deployment and hardware-path validation. Recalibrate with representative site images and evaluate accuracy before production use.

```bash
sha256sum models/yolov8n-rk3568-int8.rknn
# Expected: cdf8b81cd0f97f593e64b5011f3005c8e81826eb45c7d2daeaa8319ca664668d
```

On the conversion host, use RKNN Toolkit2 2.3.2 and a calibration file containing one absolute image path per line. Update the model path, label list and checksum in the task manifest.

```bash
python3 scripts/optimize_yolo_onnx.py detector.onnx optimized.onnx --verify
python3 scripts/convert_rknn_model.py optimized.onnx detector-rk3568.rknn --dataset calibration.txt
sha256sum detector-rk3568.rknn
```

Or run `scripts/prepare_yolov8n_rk3568.sh calibration.txt` to download and convert the official optimized YOLOv8n model. Verify the installed model on the board:

```bash
build/RUNTIME-RK3568-BENCH --check-model models/yolov8n-rk3568-int8.rknn
build/RUNTIME-RK3568-BENCH models/yolov8n-rk3568-int8.rknn test.jpg 30 30 models/coco.names
(cd build && ctest --output-on-failure)
```

The benchmark warms up for two seconds, then processes a repeated NV12 DMA-BUF frame for the requested duration including RGA, NPU and post-processing. Stop other inference tasks on the same box before benchmarking.

## Board compatibility

Tested on a KickPi K1A (RK3568, 4×Cortex-A55, single-core RKNPU) running Debian 11, Linux 5.10.160, RKNPU 0.9.8, RKNN Runtime 2.3.2 and FFmpeg 4.3.7. RKNPU is bound to `/dev/dri/renderD129` while the GPU DRM node is `/dev/dri/renderD128`; preflight and the runtime locate RKNPU by driver binding rather than a hard-coded node index.

The bundled model reached about 25–27 FPS in the 10-second benchmark (24.8–26.7 FPS across runs) against a 10 FPS target; both local test streams decode and infer at 15 FPS each. FFmpeg 4.x uses `stimeout` for the RTSP client while newer releases use `timeout`. If a custom `ROCKCHIP_SDK_ROOT` contains a mismatched `librknnrt.so` or `rknn_api.h`, the script fails instead of overwriting it. Source `scripts/env.sh` before running binaries manually from the source tree so the module SDK and `lib/` take precedence; installed services load the matched `librknnrt.so` from `$ORIGIN/../lib`.
