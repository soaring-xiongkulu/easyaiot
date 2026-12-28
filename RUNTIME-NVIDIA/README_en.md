# RUNTIME-NVIDIA: keep the video-AI hot path on NVIDIA silicon

RUNTIME-NVIDIA is EasyAIoT's strict NVIDIA edge runtime. Frames stay on the NVDEC → CUDA preprocessing → TensorRT path. Missing NVIDIA capability is a startup failure; there is no ONNX Runtime, CPU inference, or software-codec fallback.

The runtime shares one deserialized TensorRT engine across independent execution contexts, preallocates every TensorRT I/O buffer, uses a non-default CUDA stream per lane, optionally captures `enqueueV3` as a CUDA Graph, and connects stages with fixed-capacity drop-oldest rings. “Zero memory” means zero host-frame copies on the hot path and zero unbounded growth—not literally zero RAM or VRAM.

## Jetson AGX Orin

On L4T R36.4.3 with CUDA 12.6 and TensorRT 10.3, the build scripts select SM 87 and the Jetson backend automatically. Install JetPack Multimedia API, the NVIDIA GStreamer plugins, GStreamer tools and development headers (core and plugins-base), plugins-good/bad, CMake, pkg-config, g++, libcurl and jsoncpp development packages. The discrete GPU build uses FFmpeg CUDA/NVDEC.

For H.264/H.265 RTSP over TCP or a local MP4 path, `nvv4l2decoder` feeds `nvvidconv` (VIC). The converter pool holds pitch-linear NV12 in NVMM. CUDA accesses both planes through EGL while the frame retains its GStreamer sample. Set `decoder_surfaces` to size this pool. Check `/metrics` for `decode_ep=jetson-nvv4l2decoder-nvmm-egl`, increasing `decoded` and `inferred` counts, and zero errors.

Run `tegrastats --interval 1000` in another terminal before and during streaming. NVDEC reports hardware decoding, VIC performs the NV12 layout conversion, and GR3D_FREQ shows GPU activity. Compare these system-wide readings with the process counters in `/metrics`. The CPU handles RTSP traffic, scheduling and detection postprocessing. This setup runs TensorRT FP16 with CUDA Graph on the GPU and leaves DLA disabled.

Run `python3 tests/jetson_smoke.py ./models/yolov8n-nvidia-fp16.engine /path/to/sample.mp4` with at least ten seconds of footage or an RTSP URL. The test uses a temporary task with alarms disabled and stops it after checking the live counters.

## Deployment

Only static TensorRT 10+ `.engine`/`.plan` files with `[1,3,H,W]` FP16/FP32 input are accepted. Engines are GPU-architecture and TensorRT-version specific, so build and validate them on the target box:

```bash
cd RUNTIME-NVIDIA
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh preflight
./install_linux.sh build
cp config/config.example.ini ./gate-a.ini
./install_linux.sh install ./gate-a.ini gate-a
```

For INT8, provide an explicitly quantized Q/DQ ONNX model or an offline calibration cache:

```bash
./scripts/build_engine.sh /path/to/yolov8n-qdq.onnx ./models/yolov8n-int8.engine int8
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-int8.engine int8 /path/to/calibration.cache
```

Quantization remains a deployment-time operation. Online tasks only deserialize the static engine.

Use one config/systemd instance per RTSP stream. A config may reference multiple engines with `model_path_1`, `model_path_2`, and so on. `/health` and `/metrics` expose the real GPU, compute capability, pipeline endpoints, inference latency, bounded-queue drops, and preallocated bytes; no fixed FPS is claimed without measurement on the deployed hardware.
