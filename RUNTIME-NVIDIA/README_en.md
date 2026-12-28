# RUNTIME-NVIDIA: keep the video-AI hot path on NVIDIA silicon

RUNTIME-NVIDIA is EasyAIoT's strict NVIDIA edge runtime. Frames stay on the NVDEC → CUDA preprocessing → TensorRT path. Missing NVIDIA capability is a startup failure; there is no ONNX Runtime, CPU inference, or software-codec fallback.

The runtime shares one deserialized TensorRT engine across independent execution contexts, preallocates every TensorRT I/O buffer, uses a non-default CUDA stream per lane, optionally captures `enqueueV3` as a CUDA Graph, and connects stages with fixed-capacity drop-oldest rings. “Zero memory” means zero host-frame copies on the hot path and zero unbounded growth—not literally zero RAM or VRAM.

## Jetson AGX Orin

On L4T R36.4.3 with CUDA 12.6 and TensorRT 10.3, the build scripts select SM 87 and the Jetson backend automatically. Install JetPack Multimedia API, the NVIDIA GStreamer plugins, GStreamer tools and development headers (core and plugins-base), plugins-good/bad, CMake, pkg-config, g++, libcurl and jsoncpp development packages. The discrete GPU build uses FFmpeg CUDA/NVDEC.

For H.264/H.265 RTSP over TCP or a local MP4 path, `nvv4l2decoder` feeds `nvvidconv` (VIC). The converter pool holds pitch-linear NV12 in NVMM. CUDA accesses both planes through EGL while the frame retains its GStreamer sample. Set `decoder_surfaces` to size this pool. Check `/metrics` for `decode_ep=jetson-nvv4l2decoder-nvmm-egl`, increasing `decoded` and `inferred` counts, and zero errors.

Run `tegrastats --interval 1000` in another terminal before and during streaming. NVDEC reports hardware decoding, VIC performs the NV12 layout conversion, and GR3D_FREQ shows GPU activity. Compare these system-wide readings with the process counters in `/metrics`. The CPU handles RTSP traffic, scheduling and detection postprocessing. This setup runs TensorRT FP16 with CUDA Graph on the GPU and leaves DLA disabled.

Run `python3 tests/jetson_smoke.py ./models/yolov8n-nvidia-fp16.engine /path/to/sample.mp4` with at least ten seconds of footage or an RTSP URL. The test uses a temporary task with alarms disabled and stops it after checking the live counters.

## Standalone and cluster deployment

### Standalone: runtime only

Jetson is ARM64 + JetPack, and `install_linux_arm.sh` has no `nvidia` subcommand, so run the installer in this directory directly on the box. Install the JetPack dependencies first if needed:

```bash
sudo apt-get install cmake g++ pkg-config libcurl4-openssl-dev libjsoncpp-dev \
  libgstreamer1.0-dev libgstreamer-plugins-base1.0-dev gstreamer1.0-tools \
  gstreamer1.0-plugins-good gstreamer1.0-plugins-bad
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./install_linux.sh build
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
cp config/config.example.ini ./jetson-gate-a.ini
# Set rtsp_url; point model_path at the absolute path of the .engine built above and classes_path at an absolute path; keep enable_rtmp=false
sudo ./install_linux.sh install ./jetson-gate-a.ini gate-a
./install_linux.sh status gate-a
curl -fsS http://127.0.0.1:8001/metrics   # decode_ep=jetson-nvv4l2decoder-nvmm-egl, compute_capability=8.7, errors=0
```

### Standalone: one-box WEB + VIDEO + RUNTIME-NVIDIA

Build the TensorRT engine on the box first with the commands above, then run:

```bash
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia \
  bash .scripts/docker/install_linux_arm.sh install
bash .scripts/docker/install_linux_arm.sh status
```

### Cluster: central platform + box-local VIDEO orchestration

Build the runtime and TensorRT engine on each Jetson with the commands above, then run:

```bash
# Central platform: standard or full (use install_linux_arm.sh on an ARM center)
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install

# Jetson box: lightweight local control plane + VIDEO orchestration pinned to the NVIDIA runtime
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia \
  bash .scripts/docker/install_linux_arm.sh install
bash .scripts/docker/install_linux_arm.sh status
```

TensorRT engines are tied to the box GPU architecture and TensorRT version and are not distributed through generic iot-node today; create tasks in the box-local WEB, where VIDEO selects **NVIDIA · NVDEC + CUDA Graph + TensorRT**. The central platform provides shared business services while each box keeps local VIDEO orchestration and NVDEC → CUDA → TensorRT inference.

### Business value

- **Data stays on site, latency goes down:** NVDEC decode, CUDA preprocessing and TensorRT inference stay on the Jetson GPU; raw video is not uploaded, and only alerts, heartbeats and status leave the box, saving uplink bandwidth, lowering alert latency and meeting privacy/compliance needs. Local detection continues when the uplink is down.
- **Lightest standalone delivery:** runtime-only fits unattended sites; WEB + VIDEO + RUNTIME-NVIDIA on one box fits a single shop, construction site or production line that needs a local UI and task orchestration without a center, at the lowest deployment and replication cost.
- **Cluster scale without central GPU growth:** the central platform supplies shared business services and each Jetson keeps local VIDEO orchestration and near-camera inference; add a box per site to scale out without growing central GPU load, and one failed box or stream does not affect other sites.
- **Measured, not assumed:** on the validated AGX Orin (L4T R36.4.3 / CUDA 12.6 / TensorRT 10.3 / SM 8.7), two concurrent 1080p 30 FPS RTSP streams (H.264 + H.265) each decoded and inferred 907 frames over 30 seconds with zero queue drops and zero errors; check real capacity via `/metrics` on the target box. Missing NVDEC, CUDA, TensorRT or GStreamer plugins fail startup explicitly with no CPU or software-decode fallback.

## Deployment

Discrete-GPU hosts need an NVIDIA driver, CUDA Toolkit (including `nvcc`), TensorRT 10+ (headers, shared libraries and `trtexec`), CMake, a C++17 compiler, `pkg-config`, libcurl and JsonCpp development packages, and FFmpeg built with the `cuda` hardware accel and `*_cuvid` decoders (`libavformat-dev`, `libavcodec-dev`, `libavutil-dev`). The validated RTX 3090 stack is Ubuntu 22.04, Driver 580.196.07, CUDA 12.9, TensorRT 10.16.1.11 and FFmpeg 4.4.2. `preflight` verifies those libraries, FFmpeg NVDEC/CUDA capability and build tools.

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

A smoke script validates the discrete-GPU hardware path with alarms disabled: it checks `decode_ep=nvdec-cuda-surface`, continuous decode/inference counter growth and `errors=0`; adding `--require-no-drops` also enforces zero drops on all bounded rings. Use a live RTSP stream lasting at least 10 seconds:

```bash
python3 tests/nvidia_smoke.py ./models/yolov8n-nvidia-fp16.engine rtsp://user:password@camera/stream --seconds 10 --require-no-drops
```

## RTX 2080 Ti / 3090 / 4090 D / 5060 Ti standalone and cluster deployment

The four validated discrete GPUs cover different budget and throughput tiers. TensorRT engines are strictly bound to the GPU architecture and TensorRT version, so build them on the actual card:

```bash
nvidia-smi --query-gpu=name,compute_cap --format=csv,noheader
# RTX 2080 Ti -> 7.5; RTX 3090 -> 8.6; RTX 4090 D -> 8.9; RTX 5060 Ti -> 12.0
```

### Standalone deployment (RUNTIME-NVIDIA only)

**RTX 2080 Ti (Turing · SM 7.5)**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cp config/config.example.ini ./nvidia-2080ti-gate-a.ini
# Set rtsp_url, model_path (/absolute/path/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine) and classes_path to absolute paths
./install_linux.sh install ./nvidia-2080ti-gate-a.ini gate-a
./install_linux.sh status gate-a
```

**RTX 3090 (Ampere · SM 8.6)**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cp config/config.example.ini ./nvidia-3090-gate-a.ini
# Set rtsp_url, model_path (/absolute/path/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine) and classes_path to absolute paths
./install_linux.sh install ./nvidia-3090-gate-a.ini gate-a
./install_linux.sh status gate-a
curl -fsS http://127.0.0.1:8001/metrics   # decode_ep=nvdec-cuda-surface, compute_capability=8.6, errors=0
```

**RTX 4090 D (Ada Lovelace · SM 8.9)**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cp config/config.example.ini ./nvidia-4090d-gate-a.ini
# Set rtsp_url, model_path (/absolute/path/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine) and classes_path to absolute paths
./install_linux.sh install ./nvidia-4090d-gate-a.ini gate-a
./install_linux.sh status gate-a
```

**RTX 5060 Ti (Blackwell · SM 12.0)**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cp config/config.example.ini ./nvidia-5060ti-gate-a.ini
# Set rtsp_url, model_path (/absolute/path/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine) and classes_path to absolute paths
./install_linux.sh install ./nvidia-5060ti-gate-a.ini gate-a
./install_linux.sh status gate-a
```

RTX 5060 Ti is Blackwell (SM 12.0) and requires a driver, CUDA and TensorRT 10+ that support this architecture. Without support, preflight or engine build fails explicitly and never falls back to CPU or software decoding. On multi-GPU hosts, select the build card with `CUDA_VISIBLE_DEVICES` and the runtime card with `cuda_device` in `[nvidia]`.

RTX 3090 validated baseline (Ubuntu 22.04 / Driver 580.196.07 / CUDA 12.9 / TensorRT 10.16.1.11 / FFmpeg 4.4.2 / SM 8.6): the YOLOv8n FP16 engine was built on the 3090 (trtexec measured about 0.50 ms/frame GPU latency). Two processes concurrently served two 1080p 30 FPS RTSP streams (H.264 + H.265) for 30 seconds: 910 decoded / 909 inferred frames (one frame in flight at stop) and 925 decoded/inferred frames respectively, with zero queue drops and zero errors across all bounded rings; `nvidia-smi` showed about 6% GPU utilization and 1.5GB memory. A single 720p 30 FPS stream ran 15 seconds with 453 decoded and 453 inferred frames, zero drops and zero errors.

**Business value**

- **RTX 2080 Ti**: puts existing or spare cards (11GB VRAM) to work; measured zero queue drops and zero runtime errors on dual 720p H.264 + 480p H.265 streams—ideal for budget-sensitive retrofits without buying new cards.
- **RTX 3090**: 24GB VRAM and Ampere compute suit high-resolution, multi-stream and multi-model workloads; measured two concurrent 1080p 30 FPS streams (H.264 + H.265) with zero drops and errors at only about 6% GPU load—a low-cost on-premises option for existing GPU servers in campuses, production lines and gas stations.
- **RTX 4090 D**: high Ada compute density; a single 10 FPS RTSP stream measured 600 YOLOv8n inference frames over 60 seconds with zero drops and errors—suited to high-resolution, multi-stream, low-latency campus and production-line analysis, replacing several low-end devices.
- **RTX 5060 Ti**: current-generation mainstream card balancing power and purchase cost; a single 640×480 10 FPS stream over 65 seconds measured 624 decode/inference frames with zero drops and errors—suited to new projects, mass replication and multi-site expansion.
- **Standalone**: RTSP ingest, NVDEC decode, CUDA preprocessing, TensorRT inference and alert callbacks close the loop on one device; original video stays on site and no central platform is required—fast delivery for a single store, site or line.

### Cluster deployment (central platform + local VIDEO orchestration on GPU nodes)

```bash
# Central platform: standard or full; centrally manages cameras, tasks, models and alerts
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
```

Each GPU node installs only the lightweight local control plane, and local VIDEO runs NVDEC + CUDA + TensorRT tasks. Build the engine on each node for its actual GPU:

**RTX 2080 Ti node**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**RTX 3090 node**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**RTX 4090 D node**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**RTX 5060 Ti node**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Business value**

- **Unified management of heterogeneous GPUs**: one center brings 2080 Ti, 3090, 4090 D and 5060 Ti nodes into the same camera and algorithm task system; 2080 Ti serves existing or low-bitrate cameras, 3090 covers existing high-VRAM GPU servers, 4090 D handles high-value dense video and 5060 Ti covers new expansion—matching load to hardware while protecting prior investment.
- **Bandwidth and compute pushed to the edge**: decoding, preprocessing and inference run on GPU nodes; only alerts, heartbeats and status are aggregated centrally, cutting upstream raw-video traffic and central transcoding/inference load.
- **Horizontal scaling and unified operations**: add nodes with the same command; each node builds an engine for its own GPU, avoiding startup failures from copying engines across cards. Cameras, models, tasks and alert policies are configured centrally.
