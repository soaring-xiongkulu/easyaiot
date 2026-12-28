# RUNTIME-RK3576

[中文](README.md)

Standalone aarch64 runtime for Rockchip RK3576. Each RTSP stream has its own supervised process. FFmpeg demuxes packets, MPP decodes into NV12 DMA buffers, RGA preprocesses frames and RKNN runs INT8 detection. The two workers use NPU cores 0 and 1. Set `runtime.npu_workers` to 1 or 2.

## Run on the board

The device tree must identify `rockchip,rk3576`. Provide the matching RKNN, MPP and RGA libraries and headers. Set `ROCKCHIP_SDK_ROOT` for a custom SDK location. Run these commands from this module on the box.

```bash
bash scripts/rk3576_preflight.sh --devices
sudo bash install_linux.sh deps
sudo bash install_linux.sh test-feed install
sudo bash install_linux.sh install config/standalone.tasks.local-test.json
sudo bash install_linux.sh verify
```

The local test runs two 640×360 H.264 streams at 15 FPS. Inspect the loopback health endpoints on ports 8201 and 8202. Check that `metrics.mpp_frames`, `metrics.rga_operations` and `npu_completed` increase. The inference backend is `rknn-rk3576-2core-ring`. The streaming flag refers to optional RTMP output, which needs an FFmpeg build with the `h264_rkmpp` encoder.

## Connect cameras

Copy the [example manifest](config/standalone.tasks.example.json), replace its RTSP URLs and assign each task a unique ID and control port. The installer binds standalone controls to loopback by default. Set `control_host` to `0.0.0.0` only when remote clients need direct access.

```bash
sudo install -m 600 config/standalone.tasks.example.json /etc/easyaiot/rk3576-cameras.json
sudoedit /etc/easyaiot/rk3576-cameras.json
sudo bash install_linux.sh config-check /etc/easyaiot/rk3576-cameras.json
sudo bash install_linux.sh probe /etc/easyaiot/rk3576-cameras.json
sudo bash install_linux.sh update /etc/easyaiot/rk3576-cameras.json
sudo bash install_linux.sh verify
sudo bash install_linux.sh test-feed uninstall
```

The installed manifest is `/etc/easyaiot/runtime-rk3576/tasks.json`. The service template is `easyaiot-runtime-rk3576@.service`. Run `bash install_linux.sh status` or `bash install_linux.sh logs <task-id>` for diagnostics.

## Models

The bundled YOLOv8n INT8 model uses nine DFL outputs and targets RK3576. It was calibrated with 12 sample images for deployment testing. Calibrate with representative images and evaluate accuracy for each deployment. On the conversion host, use RKNN Toolkit2 2.3.2 and a calibration file containing one absolute image path per line.

```bash
python3 scripts/optimize_yolo_onnx.py detector.onnx optimized.onnx --verify
python3 scripts/convert_rknn_model.py optimized.onnx detector-rk3576.rknn --dataset calibration.txt
sha256sum detector-rk3576.rknn
```

Update the model path, label file and checksum in the task manifest. The installer checks the model with the board's RKNN library before switching tasks.
