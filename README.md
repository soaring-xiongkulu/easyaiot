<div align="center">
    <img src=".image/logo.png" width="30%" height="30%" alt="EasyAIoT">
</div>

<h1 align="center">EasyAIoT (Cloud-Edge-Device Integrated Intelligent Algorithm Application Platform)</h1>

<p align="center" style="font-size: 16px; line-height: 1.8; color: #555; font-weight: 400; margin: 20px 0; text-align: center;">
My vision is for this system to be accessible worldwide, achieving truly zero barriers to AI. Everyone should experience the benefits of AI, not just a privileged few.
</p>

<h4 align="center" style="display: flex; justify-content: center; gap: 20px; flex-wrap: wrap; padding: 20px; font-weight: bold;">
  <a href="./README.md">English</a>
  <span style="display: flex; align-items: center; color: #666; font-weight: bold;">|</span>
  <a href="./README_zh.md">简体中文</a>
  <span style="display: flex; align-items: center; color: #666; font-weight: bold;">|</span>
  <a href="./README_zh_tw.md">繁體中文</a>
  <span style="display: flex; align-items: center; color: #666; font-weight: bold;">|</span>
  <a href="./README_ru.md">Русский</a>
  <span style="display: flex; align-items: center; color: #666; font-weight: bold;">|</span>
  <a href="./README_fr.md">Français</a>
  <span style="display: flex; align-items: center; color: #666; font-weight: bold;">|</span>
  <a href="./README_ko.md">한국어</a>
</h4>

<div align="center" style="text-align: center; margin: 12px 0;">

[![Gitee star](https://gitee.com/volara/easyaiot/badge/star.svg?theme=gvp)](https://gitee.com/soaring-xiongkulu/easyaiot/stargazers)
[![Gitee fork](https://gitee.com/volara/easyaiot/badge/fork.svg?theme=gvp)](https://gitee.com/soaring-xiongkulu/easyaiot/members)
[![GitHub stars](https://img.shields.io/github/stars/soaring-xiongkulu/easyaiot?style=social)](https://github.com/soaring-xiongkulu/easyaiot)
[![GitHub forks](https://img.shields.io/github/forks/soaring-xiongkulu/easyaiot?style=social)](https://github.com/soaring-xiongkulu/easyaiot/forks)

</div>

<p align="center" style="text-align: center; margin: 16px 0;">
    <a href="https://atomgit.com/volara/easyaiot"><img src="https://atomgit.com/volara/easyaiot/star/new_badge.svg" alt="AtomGit G-STAR"></a>
</p>

## 🌐 Official Website

EasyAIoT Official Website: [http://36.111.47.113:8090/](http://36.111.47.113:8090/)

Product introduction, feature overview, four hardware tiers, installer downloads, and documentation entry—so you can quickly understand the platform and start deploying.

## 🏗️ Platform Architecture

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
<strong>One EasyAIoT platform for multiple chip families.</strong> Devices, models, algorithm tasks, and alerts are managed in one place. Each chip uses its matching runtime and model artifacts.
EasyAIoT unifies field devices, edge execution, platform intelligence, and business applications on a shared data and event foundation. Models, tasks, configurations, and control commands flow downward, while video, telemetry, inference results, and alerts return centrally—forming a complete loop from sensing and inference to assessment, alerting, and action.
</p>

<div align="center">
    <a href=".image/easyaiot-platform-architecture.png"><img src=".image/easyaiot-platform-architecture.png" width="100%" alt="EasyAIoT unified multi-chip platform architecture"></a>
</div>

## 📖 Project Overview

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
<strong>EasyAIoT</strong> (Easy AI Internet of Things) is a <strong>cloud-edge-device integrated intelligent algorithm application platform</strong> dedicated to deeply fusing artificial intelligence with the Internet of Things—enabling cameras, sensors, and edge compute to work together on site. From device onboarding and data collection to real-time visual analysis, intelligent assessment, and alert orchestration, the entire chain runs on a single software stack.
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Many smart IoT projects hit the same wall at deployment: video systems, device platforms, and algorithm services live in silos—integration is costly, operations are fragmented, and scaling is painful. <strong>EasyAIoT resolves this with one platform</strong>—the same software can run a closed smart loop on a <strong>2 GB</strong> edge standalone (edge), land on a 4–8 GB edge box (mini) for single-point intelligence, ride AI all-in-one cameras for floor-level coverage, or pack into an enterprise full-stack appliance with IoT management, massive video access, and AI analysis—no multiple versions to maintain, no repeated integration across heterogeneous systems.
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
The platform comprises core modules including <strong>WEB, APP, DEVICE, EDGE, SENTINEL, VIDEO, RTC, AI, MODEL-CONVERTER, RUNTIME, POST, VISUALIZE, TWIN, TRANSFORM, PANEL, IDEA, HARNESS, SITE, and TERMINAL</strong>, with <strong>COMPILE</strong> handling multi-platform packaging and delivery (including Ubuntu / CentOS·RHEL <strong>7–9</strong> (x86 + <strong>CentOS ARM</strong>, packages per el7/el8/el9) / <strong>Kylin (麒麟) / openEuler (欧拉)</strong> / Windows / macOS / ARM). On the capability side, the platform covers GB28181 / ONVIF multi-protocol camera access, <strong>RTC consumer-camera P2P bridging</strong> (based on go2rtc, covering <strong>Tapo, Tuya, Ring, Nest, Xiaomi, Wyze, DoorBird, GoPro, and Roborock</strong>—store Tapo fill-in, Tuya white-label onboarding, overseas Ring/Nest doorbells, Xiaomi reuse, Wyze low-cost scale-out, DoorBird intercom, GoPro mobile views, Roborock vacuum cameras—with one-click Web onboarding into unified video and AI judgment), <strong>DJI dock and drone aerial view access</strong>, real-time / snapshot / patrol algorithm tasks, <strong>RUNTIME native high-speed execution layer</strong> (compiled binary owns pull/decode, YOLO inference, boxed push, and multi-channel raw forward—lower CPU/memory and steadier latency than interpreted paths. The generic RUNTIME handles real-time analysis, snapshots, patrols and forwarding), YOLO object detection and SAM zero-shot auto-annotation, face/plate recognition, <strong>POST custom judgment</strong> (after detection, filter and composite rules before alerting—change rules without retraining models), federated compute cluster scheduling, <strong>SENTINEL cluster-node sentinel</strong> (continuously reveals per-node readiness and schedulable business capacity, requests environment fill-in when gaps appear, and dispatches work by real capability), and <strong>Infinite Federated Edge Cluster mode</strong> (ordinary development boards ready out of the box, on-site intelligence for local decisions, alerts and evidence automatically aggregated to the cloud, compute scaling with business as needed), plus MQTT / TCP / HTTP / Modbus-TCP / Modbus-RTU / OPC UA IoT device lifecycle management, with the <strong>EDGE C# edge collection runtime</strong> handling Modbus RTU/TCP, OPC UA, and other on-site industrial protocols via pluggable collectors, local scheduling, and MQTT cloud-edge integration, plus <strong>visualization dashboards and Web SCADA configuration</strong>, so device data can be displayed as command-center situational awareness and mapped back to process screens; plus the new <strong>POST custom judgment service</strong>, which turns detections into field-ready business events—fewer false alarms, configurable rules, trial runs before go-live; plus the <strong>TRANSFORM multidirectional data-flow engine</strong>, which delivers platform-side business events to external systems such as MES / ERP / CRM / WMS by contract—multi-party integration that is configurable, traceable, and reusable; and the companion <strong>PANEL delivery & watch entry</strong>, so appliances can be installed and accepted on arrival day, and watch/troubleshooting no longer wait on developers running remote commands every time; plus the <strong>SITE official website</strong> to present product value, four hardware tiers, and installer entry—so visitors understand first, then download and deploy; and <strong>IDEA community cloud IDE</strong> so contributors can open the full repo in a browser, co-create with GitHub Copilot, publish local changes, and submit PRs—turning open-source collaboration from “set up the environment first” into “open and edit”; plus the <strong>TERMINAL module</strong> (integrated and renamed from the open-source uniTerm), an all-in-one terminal and remote-ops entry covering 30+ protocols including SSH / RDP / VNC / SFTP / databases / Kubernetes. On the experience side, the Web console and mobile App / mini-program are capability-aligned, so command centers and field inspections share the same business logic—handle incidents anytime, anywhere; and the new <strong>ANDROID / IOS / HARMONYOS packaging shells</strong> ship that mobile experience as installable apps on every mainstream phone OS (APK / IPA / HAP) from one frontend codebase, with one-command builds and unified version management.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>In one sentence:</strong> EasyAIoT = AI + IoT—interconnect everything while enabling intelligent vision and intelligent control for everything.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
📄 For a more complete illustrated introduction, see <a href=".doc/项目介绍/EasyAIoT项目介绍 V3.0.pptx" style="color: #3498db; text-decoration: none; font-weight: 600;">EasyAIoT Project Introduction V3.0 (PPT)</a>, and <a href=".doc/项目介绍/AI视频监控分析平台.pdf" style="color: #3498db; text-decoration: none; font-weight: 600;">AI Video Surveillance Analytics Platform (PDF)</a>. For day-to-day platform operations after deployment, see the Platform Operations Manual.
</p>

### 🧠 Mainstream chip support and business value

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>One EasyAIoT platform spans the full compute spectrum—from low-cost edge boxes to central inference cards.</strong> The platform handles device onboarding, model conversion, task orchestration, alerts, and operations; chip-specific runtimes push decoding, preprocessing, and inference onto each chip's hardware. You do not maintain separate business stacks for each chip: choose by compute, power, network, and localization requirements, then scale smoothly from standalone to cluster as the business grows.
</p>

| Chip / platform | Runtime & model | Core capabilities | Business value & typical scenarios |
| :-- | :-- | :-- | :-- |
| **Generic host** (x86_64 / generic ARM) | `RUNTIME`; ONNX / OpenVINO | CPU inference, general video ingestion and alert loop | Low-barrier pilots, reuse of existing servers, central platform and generic compute nodes |
| **Rockchip RK3568** | `RUNTIME-RK3568`; INT8 `.rknn` | Single-core NPU, MPP hardware decode, RGA preprocessing, standalone local manifest | High-volume, low-cost, low-power deployments; stores, communities, warehouses—local alerts even when offline |
| **Rockchip RK3576** | `RUNTIME-RK3576`; INT8 `.rknn` | Dual-core NPU, MPP hardware decode, RGA preprocessing, dual-core parallel inference | Balanced performance and power for multi-stream per-box analysis; retail, campus, and production-line upgrades |
| **Rockchip RK3588** | `RUNTIME-RK3588`; INT8 `.rknn` | 6 TOPS triple-core NPU, 8K encode/decode, dual Ethernet and cellular expansion | High-performance edge appliances; campus, industrial, transport, and mobile sites with local video loop closure |
| **D-Robotics RDK X5** (Sunrise 5) | `RUNTIME-SUNRISE5`; INT8 `.bin` | VPU hardware decode (H.264/H.265), BPU inference (`libdnn`, NV12 YOLOv8), VPU H.264 hardware encode, RTMP push | Local real-time detection on RDK X5 edge AI boxes; robotics, education, and compact low-power vision deployments, validated on real hardware |
| **Sophgo BM1684** | `RUNTIME-BM1684`; `.bmodel` | Sophon VPU hardware decode, BMCV preprocessing, BMRuntime inference | Reuse existing BM1684 fleets; high-throughput multi-stream real-time analysis in data rooms and campuses |
| **Sophgo BM1688 / CV186X** | `RUNTIME-BM1688`; single-core compiled `.bmodel` | VPU + VPSS/BMCV + dual-core TPU, zero-copy first, bounded memory, multi-model | Low-power, high-density edge boxes; long unattended operations in stores, industry, and energy |
| **Ascend 310B** (310B1 / 310B4) | `RUNTIME-ASCEND-310B`; `.om` | DVPP hardware decode, VPC/AIPP preprocessing, AscendCL inference, multiple models per stream | Localized low-power edge nodes; intelligent video analytics, communities and campuses—balanced cost and control |
| **Ascend 310P1** | `RUNTIME-ASCEND-310P`; `.om` | DVPP hardware decode, VDEC probing with FFmpeg software fallback, multiple OM per stream | Localized inference cards and edge servers; multi-stream real-time analysis in campuses and manufacturing |
| **Atlas 300V** (Ascend310P4) | `RUNTIME-ASCEND-310P`; dedicated `ascend300v` target + `.om` | Adapts Phytium D2000 / Kylin V10 ARM64; runtime-only standalone, single-box platform, and cluster | Localization and compliance-driven projects; government, energy, industry, isolated-network sites; validated on real hardware with 984 frames and zero errors |
| **Atlas 300I Duo** (dual Ascend310P3) | `RUNTIME-ASCEND-300I-DUO`; `.om` | Single card, dual chips with round-robin assignment; one process per chip; reuses Ascend310P3 OM | Uses both chips on one card; high-density deployments across campuses, factories, stores, and gas stations |
| **HiSilicon Hi3519DV500** | `RUNTIME-HI3519DV500`; SVP INT8 `.om` | MPP hardware decode (H.264/H.265), VPSS letterbox + AIPP, SVP NPU inference, MPP VENC H.264 hardware encode, RTMP push | Domestic HiSilicon edge video analytics; security and industrial IPC/NVR sites, validated on real hardware with zero errors |
| **HiSilicon Hi3516DV500** | `RUNTIME-HI3516DV500`; SVP INT8 `.om` | MPP hardware decode (H.264/H.265), VPSS letterbox + AIPP, SVP NPU inference, MPP VENC H.264 hardware encode, RTMP push | Cost-sensitive domestic HiSilicon edge vision boxes; shares the toolchain and model conversion path with Hi3519DV500, validated on real hardware with zero errors |
| **NVIDIA GPU** (RTX 2080 Ti / 3090 / 4090 D / 5060 Ti) | `RUNTIME-NVIDIA`; TensorRT `.engine` | NVDEC hardware decode, fused CUDA preprocessing, TensorRT + CUDA Graph | Upgrade existing GPU servers/workstations; high-compute, high-accuracy multi-stream inference and on-premises deployment |
| **NVIDIA Jetson AGX Orin** | ARM64 / JetPack; on-box TensorRT `.engine` | On-device `nvv4l2decoder → NVMM → nvvidconv/VIC → EGL` pipeline | Robotics, drones, mobile inspection, and weak-network sites; data stays on-box, low latency, network-resilient |
| **AMD GPU** (Ryzen AI Max+ 395 / Max 395 / Max 385, Radeon 8060S / 8050S) | `RUNTIME-AMD-GPU`; ONNX (MIGraphX EP) | VAAPI hardware decode, HIP GPU preprocessing, MIGraphX GPU inference, VAAPI hardware encode, RTMP push | Local real-time video analytics on existing AMD iGPU/GPU compute; Ryzen AI workstations and AMD GPU edge nodes |
| **AMD Ryzen AI NPU** (XDNA2, aie2p, 50 TOPS) | `RUNTIME-AMD-NPU`; ONNX (VitisAI NPU EP) | VAAPI hardware decode, HIP GPU preprocessing, VitisAI NPU inference, VAAPI hardware encode, RTMP push, local NPU compile cache | Energy-efficient real-time edge analytics; Ryzen AI devices offload inference to the NPU while the iGPU handles decode/preprocess/encode |

<details>
<summary>Inference diagrams for RDK X5, HiSilicon and AMD GPU / NPU</summary>

![RDK X5 · Sunrise 5](.image/sunrise5/sunrise5-architecture.png)

![HiSilicon Hi3519DV500 / Hi3516DV500](.image/hisi/hisi-architecture.png)

![AMD Radeon GPU / Ryzen AI NPU](.image/amd/amd-architecture.png)

</details>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
<strong>Platform-level business value:</strong> One WEB/VIDEO/DEVICE business foundation plus one model-export and task-orchestration workflow abstracts away differences in SDKs, decoding, and inference across chips. New sites choose silicon by cost, power, compute, and compliance; later expansion or hardware replacement requires no rebuild of business systems. Export models once, convert for the target chip, schedule tasks uniformly, and aggregate alerts centrally—significantly lowering integration, operations, and migration costs for mixed-chip deployments.
</p>

### 🏆 Certificates

| | | |
|:---:|:---:|:---:|
| <img src=".image/certificates/openatom-contest-4th-2026-2nd-prize.jpg" width="200" alt="4th OpenAtom Contest 2026 · Open Source Industry Solution Innovation Contest · Intelligent Hardware Solution Track · 2nd Prize"> | <img src=".image/certificates/shanghai-oss-innovation-2026-2nd-prize.jpg" width="200" alt="2026 Shanghai Open Source Software Application Innovation Contest · AI + Industrial Software Track · 2nd Prize"> | <img src=".image/certificates/gitee-oss-award-2025-top1.jpg" width="200" alt="Gitee Annual OSS Award 2025 · Industrial Software Track Top 1"> |
| <img src=".image/certificates/gitee-2000-stars.jpg" width="200" alt="Gitee 2000+ Stars"> | <img src=".image/certificates/gitee-gvp-2025.jpg" width="200" alt="Gitee GVP 2025 · Most Valuable Open Source Project"> | <img src=".image/certificates/csdn-blog-expert.jpg" width="200" alt="CSDN Blog Expert"> |

## 🚀 Quick Start

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Open the README and mutter: “Can my little box even run this?” — <strong>Yes. Don’t panic.</strong>
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Lightest tier, containers use about <strong>1 GB</strong> total. Cameras, real-time analysis, smart alerts—small machines still close the loop. Spin up that old laptop first; upgrade later when you’re hooked.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>Three steps (Linux):</strong>
</p>

```bash
git clone https://gitee.com/volara/easyaiot.git
cd easyaiot

# Option A (recommended; put env vars after sudo so they reach the script)
sudo EASYAIOT_DEPLOY_PROFILE=edge bash .scripts/docker/install_linux.sh install

# Option B
# sudo bash .scripts/docker/install_linux.sh edge install
```

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
Then open <code>https://&lt;server-ip&gt;:8888</code> — default <code>admin</code> / <code>admin123</code>. Sanity-check:
</p>

```bash
.scripts/docker/install_linux.sh verify
# Optional: peek at memory vs the tier budget
.scripts/docker/install_linux.sh resources
```

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
All green? You’re done—easier than you feared. Go grab that coffee early.
</p>

### 🧩 edge: standalone / cluster × generic / RK3568 / RK3576 / RK3588 / D-Robotics RDK X5 (Sunrise 5) / BM1684 / BM1688 (CV186X) / Ascend 310B / 310P1 / Atlas 300V / Atlas 300I DUO / HiSilicon Hi3519DV500 / Hi3516DV500 / NVIDIA / NVIDIA Jetson / AMD GPU / AMD Ryzen AI NPU

![Edge topology and task ownership](.image/iframe5.png)

Choose the installation steps according to who starts each task. In the examples below, the center schedules generic compute nodes, Rockchip boxes use local task manifests with optional central monitoring, and site appliances run their own WEB console.

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
<strong>Alerts, but no notifications:</strong> SMS, email, IM robots and Webhooks are sent by the platform's <code>iot-message</code> service, which the edge tier does not deploy. Standalone mode raises, persists and shows alerts in its own WEB only. Cluster-mode nodes hand alerts to the center, and the center notifies only when it runs <strong>standard / full</strong>—mini does not deploy <code>iot-message</code> either. Where notifications are unavailable (edge standalone and a mini center), the algorithm-task form hides the notification settings and shows a one-line note instead.
</p>

**① Generic host · standalone mode** (the three steps above)

```bash
# Deploy (already running when install finishes)
sudo EASYAIOT_DEPLOY_PROFILE=edge bash .scripts/docker/install_linux.sh install
# Start / stop / restart / status
bash .scripts/docker/install_linux.sh start
bash .scripts/docker/install_linux.sh stop
bash .scripts/docker/install_linux.sh restart
bash .scripts/docker/install_linux.sh status
```

**② Generic host · cluster mode** (one center + compute nodes)

```bash
# Central platform: pick standard / full (mini does not deploy iot-node, so it cannot dispatch tasks to compute nodes)
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # Start (already auto-started by install); stop | restart | status work the same

# Each compute node: clone this repo first, then install only the generic RUNTIME, pointing at the central VIDEO (default port 6000)
sudo VIDEO_BASE_URL=http://<center-ip>:6000 EASYAIOT_RUNTIME_BUILD_MODE=docker bash .scripts/docker/install_linux.sh runtime
bash RUNTIME/install_linux.sh status               # Acceptance: binary and node config are in place

# Enroll the node: in the central WEB open "Cluster Management → Server Nodes", create it with its SSH details; the platform installs the Agent
# Start tasks: a compute node is not a resident service. Tasks are created on the central WEB and dispatched by VIDEO + Agent
# Algorithm tasks → New → "High-performance" → Schedule policy "Specific node" or "Auto-schedule node" → Start
```

**Compute node prerequisites**: the OS must be in the RUNTIME support matrix (Ubuntu 24 / 26, RHEL-family 7 / 8 / 9, openEuler 22 / 24; Kylin arm64 needs a dedicated image first). While the node has no offline package, `runtime` compiles RUNTIME locally: that needs internet access, Docker (the script tries to auto-install it if missing) and Miniconda (`/opt/miniconda3` is the safest location: under `sudo`, conda is looked up by system path). To avoid compiling on the node, export the package on the center first: `bash .scripts/docker/install_linux.sh export-runtime-cpp ubuntu24` (pass the node's os_family, e.g. `ubuntu24`, `el9`). With that package you can either copy it into the node's `RUNTIME/.bundle-runtime/<os_family>/<arch>/` and run `runtime`, or—once the node is enrolled—install remotely from the central WEB via "Cluster Management → Server Nodes" → "Business Runtime Distribution" → "Distribute RUNTIME".

**③ RK3568 · standalone mode**

```bash
cp RUNTIME-RK3568/config/standalone.tasks.example.json ./rk3568.tasks.json
# The RK3568 YOLOv8n INT8 model is bundled; edit the RTSP URLs, task IDs and control ports
bash .scripts/docker/install_linux.sh rk3568 config-check ./rk3568.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3568 install ./rk3568.tasks.json
# Start / stop / restart / status / verify (already running after install; append a task ID to operate one stream)
bash .scripts/docker/install_linux.sh rk3568 start
bash .scripts/docker/install_linux.sh rk3568 stop
bash .scripts/docker/install_linux.sh rk3568 restart
bash .scripts/docker/install_linux.sh rk3568 status
bash .scripts/docker/install_linux.sh rk3568 verify
```

**④ RK3568 · cluster mode**

```bash
# Central platform: pick mini / standard / full (the box reports through EMQX + iot-sink, which the edge tier does not include; alert notifications need standard / full)
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # Start (already auto-started by install); stop | restart | status work the same

# Box: enable control_plane.enabled in the manifest and point it at the center; use update on an already-installed box after editing the manifest
sudo bash .scripts/docker/install_linux.sh rk3568 install ./rk3568.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3568 update ./rk3568.tasks.json
bash .scripts/docker/install_linux.sh rk3568 start      # Start; stop | restart | status work the same (status also shows whether MQTT management is online)
```

Fill in the `control_plane` section like this (disabled by default in the example manifest; enable it for cluster deployment):

```json
"control_plane": {
  "enabled": true,
  "url": "http://<center-ip>:48080/admin-api/video/edge",
  "join_token": "<central EDGE_ENROLL_TOKEN; leave empty if the center sets none>",
  "node_name": "Park North-RK3568-01"
}
```

**Business value**: RK3568 is a low-cost, low-power single-NPU edge box. Standalone mode keeps FFmpeg demuxing, MPP hardware decode, RGA preprocessing and RKNN INT8 inference next to the cameras, so raw video stays local: less backhaul bandwidth and central compute load, lower alert latency and continued detection when the uplink is down. Cluster mode adds a lightweight MQTT agent to the same runtime and enrolls many RK3568 boxes in the central WEB **Edge Computing** menu for unified visibility of device health, temperature, NPU, inference pipelines and management status; one failed box or stream does not affect other sites, making it suitable for cost-sensitive, high-volume rollouts across shops, campuses and warehouses.

**⑤ RK3588 · standalone mode**

```bash
cp RUNTIME-RK3588/config/standalone.tasks.example.json ./rk3588.tasks.json
# The RK3588 INT8 model is bundled; edit the RTSP URLs. Enable control_plane only when joining a center.
bash .scripts/docker/install_linux.sh rk3588 config-check ./rk3588.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3588 install ./rk3588.tasks.json
# Start / stop / restart / status (already running after install; append a task ID to operate one stream)
bash .scripts/docker/install_linux.sh rk3588 start
bash .scripts/docker/install_linux.sh rk3588 stop
bash .scripts/docker/install_linux.sh rk3588 restart
bash .scripts/docker/install_linux.sh rk3588 status
```

**⑥ RK3588 · cluster mode**

```bash
# Central platform: pick mini / standard / full (the box reports through EMQX + iot-sink, which the edge tier does not include; alert notifications need standard / full)
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # Start (already auto-started by install); stop | restart | status work the same

# Box: point the manifest's control_plane at the center, then install; on an already-installed box use update after editing the manifest
sudo bash .scripts/docker/install_linux.sh rk3588 install ./rk3588.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3588 update ./rk3588.tasks.json
bash .scripts/docker/install_linux.sh rk3588 start      # Start; stop | restart | status work the same (status also shows whether the MQTT agent is online)
```

Fill in the `control_plane` section like this (the example already has `enabled` on—just change the address, token and node name):

```json
"control_plane": {
  "enabled": true,
  "url": "http://<center-ip>:48080/admin-api/video/edge",
  "join_token": "<central EDGE_ENROLL_TOKEN; leave empty if the center sets none>",
"node_name": "Park North-RK3588-01"
}
```

**RK3576 · standalone mode**

```bash
cp RUNTIME-RK3576/config/standalone.tasks.example.json ./rk3576.tasks.json
# The RK3576 YOLOv8n INT8 model (dual-core NPU) is bundled; edit RTSP URLs and keep control_plane.enabled=false for pure local mode
bash .scripts/docker/install_linux.sh rk3576 config-check ./rk3576.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3576 install ./rk3576.tasks.json
# Start / stop / restart / status / verify (already running after install; append a task ID to operate one stream)
bash .scripts/docker/install_linux.sh rk3576 start
bash .scripts/docker/install_linux.sh rk3576 stop
bash .scripts/docker/install_linux.sh rk3576 restart
bash .scripts/docker/install_linux.sh rk3576 status
bash .scripts/docker/install_linux.sh rk3576 verify
```

The same commands can be run from `RUNTIME-RK3576/` using its `install_linux.sh`.

**RK3576 · cluster mode**

```bash
# Central platform: pick mini / standard / full (the box reports through EMQX + iot-sink, absent from edge; alert notifications need standard / full)
sudo EASYAIOT_DEPLOY_PROFILE=mini bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start        # Start (already auto-started by install); stop | restart | status work the same

# Box: set control_plane.enabled=true in ./rk3576.tasks.json and fill in the center URL, EDGE_ENROLL_TOKEN and node_name
sudo bash .scripts/docker/install_linux.sh rk3576 config-check ./rk3576.tasks.json
sudo bash .scripts/docker/install_linux.sh rk3576 install ./rk3576.tasks.json
# On an installed box, use update after editing the manifest (no reinstall needed)
sudo bash .scripts/docker/install_linux.sh rk3576 update ./rk3576.tasks.json
bash .scripts/docker/install_linux.sh rk3576 status   # Also shows whether the MQTT agent is online
```

The `control_plane` fields match the RK3588 example above; set `node_name` to the RK3576 box name, for example `Park North-RK3576-01`.

**Business value**: RK3576 sits between the single-core RK3568 and the triple-core RK3588. Its dual-core NPU delivers stronger parallel inference at controlled hardware cost and power; on real hardware it sustains two concurrent RTSP streams at about 15 fps each, with a YOLOv8n INT8 dual-core benchmark of about 93.9 fps.

- **Standalone mode**: the box performs RTSP hardware decoding, RGA preprocessing and RKNN inference on site with no center platform or Docker dependency. It runs without public internet or center connectivity, keeps inference data on site, and has the lightest deployment and operations footprint—ideal for fast delivery and low-cost replication at a single store, site, or production line.
- **Cluster mode**: the example uses an MQTT agent to report RK3576 device health, with optional FRP for remote maintenance. The local manifest selects cameras and models, and the box starts and stops inference locally.

**BM1684 · standalone runtime**

Install the matching SOPHONSDK and prepare a `.bmodel` compiled for BM1684.

```bash
cp RUNTIME-BM1684/config/config.example.ini ./bm1684-gate-a.ini
# Set the RTSP URL, model and alert destination in bm1684-gate-a.ini.
sudo bash .scripts/docker/install_linux.sh bm1684 install ./bm1684-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh bm1684 status gate-a
```

To use the local WEB and VIDEO task interface, install the edge profile on the BM1684 host.

```bash
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=bm1684 bash .scripts/docker/install_linux.sh install
```

**⑦ BM1688 / CV186X · standalone mode (dedicated runtime only)**

```bash
cp RUNTIME-BM1688/config/config.example.ini ./bm1688-gate-a.ini
# Fill in RTSP, .bmodel and the alert destination; install starts the task automatically
sudo bash .scripts/docker/install_linux.sh bm1688 install ./bm1688-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh bm1688 status gate-a
```

**⑧ BM1688 / CV186X · cluster mode (central platform + box-local VIDEO orchestration)**

```bash
# Central platform: shared business services and alert aggregation
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install

# BM1688 box: install the lightweight local control plane and pin tasks to RUNTIME-BM1688
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=bm1688 bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

BM1688 currently rejects generic iot-node runtime distribution from the center. Create algorithm tasks in the box-local WEB; its VIDEO selects **BM1688 · VPU + VPSS/BMCV + dual-core TPU**. Use ⑦ when the box needs only an unattended runtime.

**⑨ NVIDIA · standalone mode (dedicated runtime only)**

TensorRT engines are strictly bound to the target GPU architecture and TensorRT version, so build them on the actual card. Confirm the GPU model and compute capability first:

```bash
nvidia-smi --query-gpu=name,compute_cap --format=csv,noheader
# RTX 2080 Ti -> 7.5; RTX 3090 -> 8.6; RTX 4090 D -> 8.9; RTX 5060 Ti -> 12.0
```

**RTX 2080 Ti (Turing · SM 7.5) · standalone**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-2080ti-gate-a.ini
# Set rtsp_url, model_path (<repo>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine) and classes_path to absolute paths
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-2080ti-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

**RTX 3090 (Ampere · SM 8.6) · standalone**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-3090-gate-a.ini
# Set rtsp_url, model_path (<repo>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine) and classes_path to absolute paths
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-3090-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

**RTX 4090 D (Ada Lovelace · SM 8.9) · standalone**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-4090d-gate-a.ini
# Set rtsp_url, model_path (<repo>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine) and classes_path to absolute paths
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-4090d-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

**RTX 5060 Ti (Blackwell · SM 12.0) · standalone**

```bash
cd RUNTIME-NVIDIA
./install_linux.sh preflight
./scripts/build_engine.sh /path/to/yolov8n.onnx ./models/yolov8n-nvidia-fp16.engine fp16
./install_linux.sh build
cd ..
cp RUNTIME-NVIDIA/config/config.example.ini ./nvidia-5060ti-gate-a.ini
# Set rtsp_url, model_path (<repo>/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine) and classes_path to absolute paths
sudo bash .scripts/docker/install_linux.sh nvidia install ./nvidia-5060ti-gate-a.ini gate-a
bash .scripts/docker/install_linux.sh nvidia status gate-a
```

RTX 5060 Ti uses Blackwell (SM 12.0) and requires a driver, CUDA and TensorRT 10+ stack that supports it; when unsupported, preflight or engine build fails explicitly and never falls back to CPU or software decode. On multi-GPU hosts, use `CUDA_VISIBLE_DEVICES` to select the build GPU and set `cuda_device` under `[nvidia]` in the config for the runtime GPU.

**Business value**

- **RTX 2080 Ti:** reuse existing or spare cards (11 GB VRAM); verified two-stream 720p H.264 + 480p H.265 inference with zero queue drops or runtime errors—suited to budget-sensitive upgrades of existing sites without buying new cards.
- **RTX 3090:** Ampere flagship with 24 GB VRAM; verified dual concurrent 1080p30 RTSP streams (H.264 + H.265) over 30 seconds with 1,835 frames decoded, 1,834 inferred, and zero queue drops or runtime errors—suited to multi-stream HD analytics and replacing several mid-range hosts.
- **RTX 4090 D:** high Ada compute density; verified one 10 FPS RTSP stream over 60 seconds completed 600 YOLOv8n inference frames with zero drops and errors—suited to high-resolution, multi-stream or low-latency campus and production analysis, replacing several low-end boxes with one host.
- **RTX 5060 Ti:** current mainstream card balancing power and purchase cost; verified one 640×480 10 FPS stream over 65 seconds completed 624 decode and inference frames with no drops or errors—suited to new projects and batch replication.
- **Standalone mode:** RTSP ingestion, NVDEC decode, CUDA preprocessing, TensorRT inference and alert callbacks close the loop on one machine; raw video stays on site and no central platform is required—fast delivery for a single store, site or production line.

**⑩ NVIDIA · central dispatch to a GPU server or node-local VIDEO orchestration**

```bash
# Central platform: standard or full; manages cameras, tasks, models and alert aggregation
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
```

**Central dispatch.** Choose the command block for the target card and run through `./install_linux.sh build` on the GPU server. Once the runtime and model are in place, the node agent starts inference on request from the center. See [dispatch and reporting](#architecture-deployment).

Deploy the binary, engine and labels on the target node. The built-in YOLOv8n model uses these default paths.

- `/opt/easyaiot/RUNTIME-NVIDIA/bin/RUNTIME`
- `/opt/easyaiot/RUNTIME-NVIDIA/models/yolov8n-nvidia-fp16.engine`
- `/opt/easyaiot/RUNTIME-NVIDIA/models/coco.names`

**Site-local orchestration.** Run the `edge` installation and status commands below when operators create tasks in the server’s own WEB console.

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

Create tasks in the node’s WEB console and select **NVIDIA · NVDEC + CUDA Graph + TensorRT** in its local VIDEO. Use ⑨ for tasks managed by a local runtime configuration.

**Business value**

- **Unified management for heterogeneous cards:** one center brings 2080 Ti, 3090, 4090 D and 5060 Ti nodes into the same video and algorithm-task system; 2080 Ti serves existing or low-bitrate cameras, 3090 handles multi-stream HD analytics, 4090 D handles high-value high-density video, and 5060 Ti takes new expansion—matching cards to workloads while protecting existing investment.
- **Bandwidth and compute stay local:** decode, preprocessing and inference remain on the GPU node; only alerts, heartbeats and status converge to the center, cutting raw-video uplink and central transcoding/inference load.
- **Horizontal scaling with unified operations:** add nodes using the same commands; each node builds an engine matching its own GPU, avoiding startup failures from copying engines across GPUs; cameras, models, tasks and alert policies are configured centrally.

**NVIDIA Jetson (AGX Orin) · standalone mode**

Jetson is ARM64 + JetPack, and `install_linux_arm.sh` has no `nvidia` subcommand, so for a runtime-only standalone box run `RUNTIME-NVIDIA/install_linux.sh` directly on the device. The build detects the `nvidia,tegra` device tree and enables the `nvv4l2decoder → NVMM → nvvidconv/VIC → EGL` backend; the validated baseline is L4T R36.4.3 / CUDA 12.6 / TensorRT 10.3 / SM 8.7.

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

On-box all-in-one (WEB + VIDEO + `RUNTIME-NVIDIA` on one Jetson; build the TensorRT engine on this box first with the commands above):

```bash
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia \
  bash .scripts/docker/install_linux_arm.sh install
bash .scripts/docker/install_linux_arm.sh status
```

**NVIDIA Jetson (AGX Orin) · cluster mode (central platform + box-local VIDEO orchestration)**

First build the runtime and TensorRT engine on each Jetson with the standalone commands above, then run:

```bash
# Central platform: standard or full (use install_linux_arm.sh on an ARM center)
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install

# Jetson box: lightweight local control plane + VIDEO orchestration pinned to the NVIDIA runtime
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=nvidia \
  bash .scripts/docker/install_linux_arm.sh install
bash .scripts/docker/install_linux_arm.sh status
```

**Business value**: the Jetson box keeps NVDEC hardware decode, CUDA preprocessing and TensorRT FP16/INT8 inference on its local GPU, so raw video need not be uploaded and frame data stays on site—suited to factories, campuses, shops and construction sites sensitive to privacy/compliance, uplink bandwidth and alert latency. The validated AGX Orin box processed two concurrent 1080p 30 FPS RTSP streams (H.264 + H.265, 907 frames each over 30 seconds) with zero queue drops and zero errors; verify real capacity with `/metrics` on the target box. Standalone mode delivers a single box—either runtime-only or a local WEB + VIDEO appliance—with no center dependency and the lowest rollout cost. Cluster mode keeps VIDEO orchestration and inference local on each box while the central platform provides shared business services; add one Jetson per site for horizontal scaling and fault isolation without growing central GPU load. TensorRT engines are bound to the box GPU architecture and TensorRT version, so build and validate them on every Jetson; missing NVDEC, CUDA, TensorRT or GStreamer plugins fail fast with no CPU or software-decode fallback. Use ⑨ for discrete-GPU hosts.

**AMD GPU & AMD Ryzen AI NPU · local VIDEO orchestration**

AMD platforms have two hardware runtime pipelines, maintained separately in `RUNTIME-AMD-GPU` and `RUNTIME-AMD-NPU`; neither falls back to CPU inference, software decode, or software encode:

- **`RUNTIME-AMD-GPU` (`amd` target)**: VAAPI decode → HIP GPU preprocessing → ONNX Runtime MIGraphX GPU inference → VAAPI encode → RTMP push, for Radeon / Ryzen AI iGPUs and AMD GPU workstations.
- **`RUNTIME-AMD-NPU` (`amd-npu` target)**: VAAPI decode → HIP GPU preprocessing → ONNX Runtime VitisAI NPU inference → VAAPI encode → RTMP push, for Ryzen AI (XDNA NPU, Ryzen AI 1.9 + XRT 2.26).

**Supported hardware**: AMD Ryzen AI Max+ 395 / Max 395 / Max 385 (Strix Halo) — iGPU: Radeon 8060S / 8050S (`gfx1151`); NPU: XDNA2 (`aie2p` architecture, 50 TOPS). Reference machine: Lenovo Baiying AI Center (192.168.1.221), Ubuntu 26.04.1 LTS, kernel `7.0.0-48`.

Both targets share the host prerequisites: `amdgpu` / `amdkfd` loaded with `/dev/kfd` and `/dev/dri/renderD128` present; NPU additionally requires `amdxdna` and `/dev/accel/accel0`. Install ROCm base tools, VAAPI utilities, and build dependencies (Ubuntu 26.04 ships the drivers in-kernel; do not build `amdgpu-dkms`):

```bash
sudo usermod -aG render,video $USER
sudo apt-get install -y rocminfo hipcc libamdhip64-dev vainfo ffmpeg \
  cmake g++ pkg-config libavcodec-dev libavformat-dev libavutil-dev \
  libjsoncpp-dev libcurl4-openssl-dev libva-dev
rocminfo | grep -E "Marketing Name:|Name:[[:space:]]+gfx"
vainfo --display drm --device /dev/dri/renderD128
ffmpeg -hide_banner -hwaccels | grep vaapi
ffmpeg -hide_banner -encoders | grep h264_vaapi
```

**① Deploy the AMD GPU target (`amd` = `RUNTIME-AMD-GPU`)**

```bash
cd RUNTIME-AMD-GPU
./install_linux.sh deps       # extract ORT-MIGraphX 1.27.1 / ROCm 7.2.4 / MIGraphX / MIOpen 7.1 and generate deps/env.sh
./install_linux.sh preflight  # check /dev/kfd, VAAPI, MIGraphX/hipBLASLt/MIOpen and build dependencies
./install_linux.sh build      # build build/RUNTIME and run ctest
# Optional: standalone systemd deployment (outside VIDEO orchestration)
cp config/config.example.ini ./amd-gpu-gate.ini
sudo ./install_linux.sh install ./amd-gpu-gate.ini gate-a
./install_linux.sh status gate-a
cd ..
```

GPU dependencies default to `RUNTIME-AMD-GPU/deps`; point `EASYAIOT_AMD_DEPS_DIR` at an existing tree (the reference machine, Lenovo Baiying AI Center, uses `/home/AI600/rtamd-deps`). hipBLASLt and related libraries come from `EASYAIOT_AMD_GUFO_RUNTIME` (default `$HOME/gufo/runtime`).

**② Deploy the AMD NPU target (`amd-npu` = `RUNTIME-AMD-NPU`)**

```bash
# Prepare XRT 2.26 and Ryzen AI 1.9 C++ runtime on the host:
#   RAI_1.9_Linux_NPU_XRT/ (xrt base / npu / amdxdna plugin debs) and ryzen-ai-runtime_1.9.0-1_amd64.deb
#   Defaults to ../shuai/; override with EASYAIOT_AMD_NPU_XRT_DEBS / EASYAIOT_AMD_NPU_RUNTIME_DEB
sudo /opt/xilinx/xrt/bin/xrt-smi examine   # expect RyzenAI-npu5 | aie2p
cd RUNTIME-AMD-NPU
./install_linux.sh deps       # install XRT, unpack Ryzen AI runtime into deps/ryzenai, generate deps/env.sh
./install_linux.sh preflight  # check /dev/accel/accel0, VAAPI, HIP, XRT, VitisAI EP and build dependencies
./install_linux.sh build      # build build/RUNTIME and run ctest
# Optional: standalone systemd deployment
cp config/config.example.ini ./amd-npu-gate.ini
sudo ./install_linux.sh install ./amd-npu-gate.ini gate-a
./install_linux.sh status gate-a
cd ..
```

On Ubuntu 26.04, if `libpython3.12.so.1.0` is missing, supply it with `EASYAIOT_AMD_NPU_LIBPYTHON312=/path/to/libpython3.12.so.1.0 ./install_linux.sh deps`; if the container lacks `libncurses.so.6`, copy it into `RUNTIME-AMD-NPU/deps/ryzenai/deployment/lib/` and keep its symlinks.

**③ Wire into VIDEO (choose the default target at install time; both can be mounted together)**

```bash
# GPU as the default target (both runtimes are mounted when NPU is also built)
EASYAIOT_RUNTIME_TARGET=amd bash VIDEO/scripts/ensure_runtime_cpp.sh wire
# NPU as the default target (both runtimes are mounted when GPU is also built)
EASYAIOT_RUNTIME_TARGET=amd-npu bash VIDEO/scripts/ensure_runtime_cpp.sh wire
# Add EASYAIOT_RUNTIME_VIDEO_IMAGE=video-service:amd when using the prebuilt AMD image
# On an existing deployment, recreate only the video-service container; no other containers need restarting
```

| Item | `amd` (GPU) | `amd-npu` (NPU) |
| :-- | :-- | :-- |
| Runtime directory | `RUNTIME-AMD-GPU` | `RUNTIME-AMD-NPU` |
| Inference backend | ONNX Runtime MIGraphX EP | ONNX Runtime VitisAI NPU EP |
| Task config sections | `[amd]` only | `[amd]` + `[npu]` (`config_file`, `cache_dir`, `device`, `require_npu=true`) |
| Model requirement | ONNX | static-input `[1,3,H,W]` ONNX |
| First launch | MIGraphX JIT compiles in about 1 minute; repeats for every new process | VitisAI offline compile (about 5–10 minutes of high CPU), cached under `[npu] cache_dir` and reused |
| Container devices/permissions | `/dev/kfd`, `/dev/dri` | additionally `/dev/accel/accel0`, `IPC_LOCK`, `memlock=unlimited` |
| WEB runtime option | "AMD GPU · VAAPI + HIP + MIGraphX" | "AMD NPU · Ryzen AI + VAAPI + HIP + VitisAI" |
| `/health` verification | `runtime=RUNTIME-AMD`, `infer_ep=onnxruntime-migraphx-ep` | `runtime=RUNTIME-AMD-NPU`, `infer_ep=onnxruntime-vitisai-npu-ep` |

Both share the iGPU for VAAPI/HIP while keeping separate runtimes and dependency trees, so they can be installed together; keep `GPU_MAX_HW_QUEUES=1` when multiple processes coexist. For container environment variables, mounts, and troubleshooting, see [RUNTIME-AMD-GPU README](RUNTIME-AMD-GPU/README_en.md) and [RUNTIME-AMD-NPU README](RUNTIME-AMD-NPU/README_en.md).

Interactive equivalent: `sudo bash .scripts/docker/install_linux.sh install` → pick `0) edge` → then `1) standalone` or `2) integrated`. If the compute-node install prompts for a Gateway URL or MQTT broker, press Enter (the MQTT broker may be left empty: when the center dispatches a formal task it rewrites the alarm-bus address to one the node can reach). For ① and ②, on ARM hosts swap the script for `install_linux_arm.sh`, on Kylin for `install_linux_kylin.sh`; subcommands are identical.

## 🌟 Some Thoughts on the Project

### 📍 Project Positioning

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT is a cloud-edge-device integrated intelligent IoT platform that focuses on the deep integration of AI and IoT. Through core capabilities such as algorithm task management, real-time stream analysis, and model service cluster inference, the platform achieves a complete closed-loop from device access to data collection, AI analysis, and intelligent decision-making, truly realizing interconnected everything and intelligent control of everything.
</p>

### 🔧 RK3588 Edge AI Hardware Module

`RUNTIME-RK3588` is a standalone inference runtime for Rockchip RK3588, maintained separately from the generic `RUNTIME`. Video processing is bound to the SoC hardware units: FFmpeg only demuxes, MPP decodes, RGA resizes and converts color, all three NPU cores infer in parallel, and MPP encodes with `h264_rkmpp`. Frames move between hardware units as DMA-BUF; BGR images are created only where CPU access is required, such as overlay drawing, evidence capture and streaming.

- **Data path:** MPP writes NV12 DMA-BUF buffers from a count-limited group; RGA writes directly into preallocated RKNN input memory, with no per-frame copy or tensor rebuild.
- **Three-core parallelism:** each NPU core is pinned to one worker with its own task ring and completion ring, and model weights are shared. The scheduler picks the shortest lane; a dedicated thread collects results. The bundled benchmark targets 150 aggregate FPS for the specified YOLOv8n INT8 model.
- **Bounded resources:** the frame pool, per-core task and completion rings, and the result ring all have fixed capacity; buffers and tensors are allocated once at startup. Under overload the oldest frame is dropped and counted, so latency and memory do not grow with uptime.
- **Fail fast:** startup validates RK3588, RKNPU, RGA, MPP, DRM and `h264_rkmpp`; any missing component stops the process. There is no ONNX, CPU inference, software decode or `libx264` fallback, avoiding deployments that appear to work but have unusable latency and CPU load.
- **Deployment shape:** local inference returns only detections, alerts and evidence images, keeping original video on site and reducing uplink bandwidth and response latency. Dual Ethernet plus Wi-Fi, 4G/5G and SIM cover isolated networks, mobile sites and backup links.

**RK3568 / RK3576 / RK3588 system architecture**

![RK3568 / RK3576 / RK3588 system architecture diagram](.image/rk3588/rk3588-architecture.jpg)

The hardware path above runs on the RK3588 box shown below: front panel with wireless expansion, the enclosure, and the I/O panel.

<div align="center">
  <img src=".image/rk3588/rk3588-front-wireless.jpg" width="32%" alt="RK3588 front panel and wireless expansion">
  <img src=".image/rk3588/rk3588-box.jpg" width="32%" alt="RK3588 edge AI box">
  <img src=".image/rk3588/rk3588-io-panel.jpg" width="32%" alt="RK3588 I/O panel">
</div>

The RK3588 module determines whether the appliance can infer locally in real time and remain stable over long periods; PANEL, immediately below, determines whether it can be installed, accepted and operated in the field. Together they make edge AI a deliverable solution rather than a one-off benchmark.

The manifest follows the same convention as `RUNTIME`: `models` is a reusable RKNN model registry and each item in `tasks` is one RTSP stream that may bind one or more models. Ten streams are ten task entries—there is no one-stream or one-model limit. The installer validates paths, model references and ports, creates one supervised process per stream and verifies the MPP, RGA and RKNN path through `/health`. All standalone and cluster commands now live in the **edge: standalone / cluster** deployment section above.

When attached to a center, the box appears under the independent **Edge Computing** menu with chip/NPU identity, pipelines, load, temperature and optional service/SSH entrances. Telemetry follows `RK3588 → EMQX → iot-sink (authentication, HMAC verification, normalization, direct persistence) → VIDEO / WEB`; it does not pass through Kafka or NODE. FRP is an optional access channel and does not carry MQTT management telemetry.

### ⚡ BM1688 Dual-TPU Edge AI Module

`RUNTIME-BM1688` is not a generic ARM rebuild. It reshapes the hot path around BM1688 / CV186X: Sophon VPU decodes RTSP in hardware, extended YUV frames are referenced by `cv::bmcv::toBMI`, BMCV/VPSS performs resize, padding, colour conversion and quantisation on-device, and BMRuntime dispatches BModels explicitly to core 0 and core 1. CPU capacity remains available for device access and platform services instead of software decode and full-frame copies.

- Decode, dispatch, per-core inference and result delivery run as decoupled stages; image pools, tensors and neuron memory are preallocated.
- Fixed-capacity rings bound memory under backpressure and drop the oldest frame to preserve realtime latency.
- Only `.bmodel`, BMRuntime/BMCV and `h264_bm` / `hevc_bm` are accepted. Missing hardware fails startup—there is no ONNX, CPU or software-codec fallback.
- VIDEO exposes BM1688 as an explicit local realtime target, while alerts retain the common MQTT → iot-sink persistence contract. The runtime can also be delivered alone.
- `/health` and `/metrics` report measured frames, inference time, errors and ring drops; throughput claims are tied to the actual box, BModel, batch, resolution, firmware and SDK.

**BM1684 / BM1688 (CV186X) system architecture**

![BM1684 and BM1688 (CV186X) edge AI inference architecture](.image/bm1688/bm1688-architecture.png)

Each camera has one supervised task, while `model_path_1`, `model_path_2`, and so on bind multiple BModels to one stream. The dedicated runtime does not start unrelated modules; BM1688 standalone and cluster commands are centralized in the deployment section above.

### 🧠 Edge AI runtimes for the Ascend 310B and 310P families

`RUNTIME-ASCEND-310B`, `RUNTIME-ASCEND-310P`, and `RUNTIME-ASCEND-300I-DUO` support Ascend 310B, Ascend 310P1 and Atlas 300V (`Ascend310P4`), and dual-chip Atlas 300I Duo (`Ascend310P3`), respectively. Atlas 300V and 310P1 share a runtime. Their model targets are `ascend300v` and `ascend310p`, respectively. The 310B and 310P runtimes use CANN 8.5.0; install the CANN Toolkit matching the target chip for 300I DUO. FFmpeg demuxes RTSP or local files into H.264/H.265 Annex B. DVPP VDEC decodes the stream to NV12 in device memory, then DVPP VPC resizes and pads the frame directly into the OM model input. Static AIPP converts color and normalizes the data before AscendCL runs asynchronous NPU inference. The CPU applies YOLO post-processing and maps boxes to the source frame.

- On **310P1 / Atlas 300V / Atlas 300I DUO**, the runtime aligns the NV12 row stride to 16 bytes and the VPC paste region’s width and left offset to 16 pixels. It uses the resulting region to map boxes back to the source frame. The static AIPP input width must be a multiple of 16.
- Each stream has one process and uses its own `ascend.vdec_channel`. Channel IDs range from 0–127 on 310B and 0–255 on 310P1, Atlas 300V, and Atlas 300I DUO. One process can run multiple `.om` models with reusable input and output buffers. On 300I DUO, `device_id=0` and `1` bind its two chips; VIDEO rotates streams across both by default (`RUNTIME_ASCEND_300I_DUO_DEVICE_ID` pins one chip).
- `/health`, `/metrics`, and `/detections` are available on the loopback interface. VIDEO can receive alerts and task heartbeats over HTTP.

**System architecture of the Ascend 310B and 310P families**

![The Ascend 310P family includes Ascend310P1, Atlas 300V (Ascend310P4) and Atlas 300I DUO (two Ascend310P3 chips)](.image/ascend/ascend-310b-architecture.png)

Install the CANN Toolkit and drivers for your chip before building. Each runtime ships its own source, build scripts, configuration and systemd service. Run the commands for your chip from the repository root. Check the exact SoC with `npu-smi info` and prepare a matching `.om` model.

**Ascend 310B4 (Orange Pi AIpro) · standalone deployment**

```bash
# Prerequisite: install the CANN Toolkit, drivers and operator packages matching the target SoC; platform single-box mode also needs Docker and Huawei Ascend Docker Runtime
bash RUNTIME-ASCEND-310B/install_linux.sh build
bash RUNTIME-ASCEND-310B/install_linux.sh preflight
# Expected: ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK; if VDEC is unavailable set [ascend] decoder=ffmpeg

# Convert an OM for the exact SoC (ATC needs Python with numpy; a YOLOv8n ONNX model works)
export PATH=/usr/local/miniconda3/bin:$PATH
bash RUNTIME-ASCEND-310B/scripts/convert_om.sh model.onnx RUNTIME-ASCEND-310B/models/yolov8n.om Ascend310B4 images 640 640

# Option A: runtime only on one box; systemd runs the task and verify the health endpoint
cp RUNTIME-ASCEND-310B/config/config.example.ini RUNTIME-ASCEND-310B/config/gate-a.ini
# Set the RTSP URL, model_path and alert/heartbeat destination in gate-a.ini.
sudo bash RUNTIME-ASCEND-310B/install_linux.sh install RUNTIME-ASCEND-310B/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310B/install_linux.sh verify gate-a 8200

# Option B: single-box platform loop (WEB + VIDEO + 310B runtime; ingest, analysis and alerts on one host)
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend310b bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Ascend 310B4 · cluster deployment (central platform + multiple 310B4 compute nodes)**

```bash
# Central platform: standard or full; unified business management, task orchestration and alert aggregation
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# Each 310B4 compute node: install CANN/drivers, build and install the runtime (no full central platform on the node)
bash RUNTIME-ASCEND-310B/install_linux.sh build
sudo install -Dm0755 RUNTIME-ASCEND-310B/build/RUNTIME /opt/easyaiot/RUNTIME-ASCEND-310B/bin/RUNTIME
sudo install -Dm0644 RUNTIME-ASCEND-310B/scripts/cann_env.sh /opt/easyaiot/RUNTIME-ASCEND-310B/bin/cann_env.sh
bash RUNTIME-ASCEND-310B/install_linux.sh preflight   # Node check: ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK

# Central WEB: Cluster Management → Server Nodes → add the node with SSH; the platform installs the Agent automatically
# Central WEB: Algorithm Tasks → new Realtime Video Analysis (Low Latency) → runtime Ascend 310B · DVPP + AscendCL
#   → choose an OM for the exact SoC → schedule policy Specify Node and pick the 310B4 node → start
# The node sends alerts and task heartbeats to central VIDEO over HTTP; add more 310B4 boxes to scale parallel streams
```

**Business value**: Standalone deployment puts DVPP hardware decoding, AscendCL inference and the local alert loop on a single Orange Pi AIpro, making low-cost pilots at a shop or site fast to validate, with measured 1080p H.264 processing averaging about 13.9 ms per frame. Cluster deployment lets the central platform manage tasks, models and alerts in one place while multiple 310B4 nodes scale parallel analysis horizontally; raw video stays at the edge and only alerts and heartbeats travel upstream, reducing uplink bandwidth and central compute load. Both modes share the same RUNTIME, OM models and configuration assets, so a pilot can grow from one box to a multi-node cluster without re-adaptation or version forks.

**Ascend 310P1 · standalone deployment**

```bash
bash RUNTIME-ASCEND-310P/install_linux.sh build
cp RUNTIME-ASCEND-310P/config/config.example.ini RUNTIME-ASCEND-310P/config/gate-a.ini
# Set the RTSP URL, model and alert destination in gate-a.ini.
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install RUNTIME-ASCEND-310P/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310P/install_linux.sh verify gate-a 8200
```

**Ascend 300V (Atlas 300V / Ascend310P4) · standalone deployment**

```bash
# Prerequisite: install the CANN Toolkit, drivers and operator packages matching Ascend310P4; platform single-box mode also needs Docker and Huawei Ascend Docker Runtime
bash RUNTIME-ASCEND-310P/install_linux.sh build
bash RUNTIME-ASCEND-310P/install_linux.sh preflight
# Expected: ASCEND_PREFLIGHT_OK Ascend310P4 VDEC_OK; decoder=auto uses DVPP VDEC and falls back to FFmpeg when VDEC is unavailable

# Convert an OM for Ascend310P4 (ATC needs Python with numpy; the AIPP input width must be a multiple of 16)
export PATH=/usr/local/miniconda3/bin:$PATH
bash RUNTIME-ASCEND-310P/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-310P/models/yolov8n.om Ascend310P4 images 640 640

# Option A: runtime only on one 300V box; systemd runs the task and verifies the health endpoint
cp RUNTIME-ASCEND-310P/config/config.example.ini RUNTIME-ASCEND-310P/config/gate-a.ini
# Set the RTSP URL, model_path, classes_path and alert/heartbeat destination in gate-a.ini (target may be ascend300v or ascend310p)
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install RUNTIME-ASCEND-310P/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-310P/install_linux.sh verify gate-a 8200

# Option B: single-box platform loop (WEB + VIDEO + 300V runtime; ingest, analysis and alerts on one host)
# On Kylin ARM64 use .scripts/docker/install_linux_kylin.sh; on other ARM hosts use install_linux_arm.sh
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend300v bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Ascend 300V · cluster deployment (central platform + multiple 300V compute nodes)**

```bash
# Central platform: standard or full; unified business management, task orchestration and alert aggregation
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# Each 300V compute node: install CANN/drivers, build and publish the runtime to /opt/easyaiot/RUNTIME-ASCEND-310P (no full central platform on the node)
bash RUNTIME-ASCEND-310P/install_linux.sh build
bash RUNTIME-ASCEND-310P/install_linux.sh preflight   # Node check: ASCEND_PREFLIGHT_OK Ascend310P4 VDEC_OK
bash RUNTIME-ASCEND-310P/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-310P/models/yolov8n.om Ascend310P4 images 640 640
sudo bash RUNTIME-ASCEND-310P/install_linux.sh install-runtime

# Central WEB: Cluster Management → Server Nodes → add the node with SSH; the platform installs the Agent automatically
# Central WEB: Algorithm Tasks → new Realtime Video Analysis (Low Latency) → runtime Ascend 300V · DVPP + AscendCL
#   → choose an OM for Ascend310P4 → schedule policy Specify Node and pick the 300V node → start
# The node sends alerts and task heartbeats to central VIDEO over HTTP; add more 300V boxes to scale parallel streams
```

**Business value**: Atlas 300V (Phytium D2000, Kylin V10 ARM64, Ascend310P4) shares `RUNTIME-ASCEND-310P` and the 310P DVPP VDEC / VPC / AIPP + AscendCL toolchain. Standalone deployment keeps RTSP ingest, hardware decode, preprocessing, inference and the local alert loop on one box; runtime-only mode has no Docker or central-platform dependency, suiting isolated networks and unattended sites, while the single-box platform adds WEB/VIDEO camera onboarding, task and model management and alert display for fast store or production-line pilots. Cluster deployment lets one central platform (standard/full) manage nodes, tasks, models and alerts across multiple 300V boxes; video is decoded and analysed at the edge and only alerts, heartbeats and evidence travel upstream, reducing uplink bandwidth and central compute load and supporting data localisation. The `ascend300v` product target stays separate from `ascend310p`, so tasks and OM models are routed to the right product, while one runtime codebase covers both 310P1 and 300V without version forks. On a real 300V box (Phytium D2000, Kylin V10 ARM64), YOLOv8n OM conversion, full decode/inference of 984 frames with zero errors, VDEC probing and FFmpeg software-decode fallback were validated.

**Ascend 300I DUO · standalone deployment**

```bash
# Prerequisite: install the CANN Toolkit, drivers and operator packages matching the target SoC; platform single-box mode also needs Docker and Huawei Ascend Docker Runtime
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh build
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh preflight
# Expected: ASCEND_PREFLIGHT_OK Ascend310P3 VDEC_OK; if VDEC is unavailable set [ascend] decoder=ffmpeg

# Convert an OM for the exact SoC (ATC needs Python with numpy; a YOLOv8n ONNX model works)
bash RUNTIME-ASCEND-300I-DUO/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-300I-DUO/models/yolov8n.om Ascend310P3 images 640 640

# Option A: runtime only on one box; systemd runs the task and verify the health endpoint
cp RUNTIME-ASCEND-300I-DUO/config/config.example.ini RUNTIME-ASCEND-300I-DUO/config/gate-a.ini
# Set the RTSP URL, model_path and alert/heartbeat destination in gate-a.ini.
sudo bash RUNTIME-ASCEND-300I-DUO/install_linux.sh install RUNTIME-ASCEND-300I-DUO/config/gate-a.ini gate-a
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh verify gate-a 8200

# Option B: single-box platform loop (WEB + VIDEO + 300I DUO runtime; ingest, analysis and alerts on one host)
sudo EASYAIOT_DEPLOY_PROFILE=edge EASYAIOT_RUNTIME_TARGET=ascend300iduo bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh status
```

**Ascend 300I DUO · cluster deployment (central platform + multiple 300I DUO compute nodes)**

```bash
# Central platform: standard or full; unified business management, task orchestration and alert aggregation
sudo EASYAIOT_DEPLOY_PROFILE=standard bash .scripts/docker/install_linux.sh install
bash .scripts/docker/install_linux.sh start

# Each 300I DUO compute node: install CANN/drivers, build the runtime and check the card (no full central platform on the node)
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh build
bash RUNTIME-ASCEND-300I-DUO/install_linux.sh preflight   # Node check: ASCEND_PREFLIGHT_OK Ascend310P3 VDEC_OK

# Install the runtime under /opt/easyaiot/RUNTIME-ASCEND-300I-DUO; optionally convert the built-in YOLOv8n OM first and install-runtime copies existing models/*.om and *.names too
bash RUNTIME-ASCEND-300I-DUO/scripts/convert_om.sh RUNTIME/models/yolov8n.onnx RUNTIME-ASCEND-300I-DUO/models/yolov8n.om Ascend310P3 images 640 640
sudo bash RUNTIME-ASCEND-300I-DUO/install_linux.sh install-runtime

# Central WEB: Cluster Management → Server Nodes → add the node with SSH; the platform installs the Agent automatically
# Central WEB: Algorithm Tasks → new Realtime Video Analysis (Low Latency) → runtime Ascend 300I DUO · DVPP + AscendCL
#   → choose an OM for the exact SoC → schedule policy Specify Node and pick the 300I DUO node → start
# Streams on the node rotate across device_id=0/1 by default; alerts and heartbeats return to central VIDEO over HTTP
```

**Business value**: Atlas 300I Duo integrates two `Ascend310P3` chips on one card, and this runtime keeps demuxing, DVPP hardware decoding, VPC preprocessing and AscendCL inference on the card. VIDEO rotates streams across `device_id=0/1` by default, so both chips analyse video in parallel instead of leaving one idle, while raw video stays on site and only detections, alerts and heartbeats travel upstream, cutting uplink bandwidth, CPU load and response latency. Each stream runs in an isolated process with up to 16 `.om` models; `vdec_channel=auto` selects a free VDEC channel, and `decoder=auto` falls back to FFmpeg software decode while still using DVPP VPC and AscendCL inference. `/health` reports `device_id`, `device_count`, `decode_ep` and frame counters, `/metrics` exposes throughput and errors, and `/stop` supports graceful shutdown. On the real Atlas 300I DUO box provided by `core`, both chips decoded and inferred all 984 frames with zero decode/inference errors, and preflight reported `VDEC_OK`. Standalone and cluster deployments share the same RUNTIME, OM models and configuration assets, so a pilot can grow into a multi-node cluster without re-adaptation.

**Run with local VIDEO**

Install CANN and Huawei Ascend Docker Runtime on the target host. Run the VIDEO install command for that chip. In WEB, create a low-latency real-time video analysis task with the matching Ascend target, local scheduling and an OM model for that SoC.

**310B**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend310b bash VIDEO/install_linux.sh install
```

**310P1**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend310p bash VIDEO/install_linux.sh install
```

**300V (shared `RUNTIME-ASCEND-310P`)**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend300v bash VIDEO/install_linux.sh install
```

**300I DUO**

```bash
sudo EASYAIOT_RUNTIME_TARGET=ascend300iduo bash VIDEO/install_linux.sh install
```

### 🚀 NVIDIA GPU Edge AI Module

`RUNTIME-NVIDIA` keeps the video-AI hot path on NVIDIA silicon: NVDEC emits CUDA/NV12 surfaces, one fused CUDA kernel performs colour conversion, letterbox and normalization directly into the TensorRT input, and independent non-default streams run separate `IExecutionContext` instances over one shared engine. Static shapes can capture `enqueueV3` as a CUDA Graph, cutting CPU launch overhead without duplicating model weights.

- **No host-frame round trip:** decoded surfaces are referenced through bounded rings and released immediately after inference; result delivery never holds NVDEC surfaces while MQTT or HTTP is slow.
- **“Zero memory” with a measurable definition:** TensorRT I/O and pinned outputs are allocated at startup, queues have fixed capacities, and the hot path performs no per-frame device allocation. It means zero host-frame copies and zero unbounded growth, not zero RAM/VRAM.
- **Hard contract, not optimistic fallback:** only target-box-built static `.engine` / `.plan` files are accepted. Missing CUDA, TensorRT 10+, FFmpeg CUDA/NVDEC, a static shape, or CUDA Graph support fails explicitly; ONNX Runtime, CPU inference and software decode are absent from the execution path.
- **One abstraction above several chips:** VIDEO presents NVIDIA beside RK3588 and BM1688 as an explicit local realtime target. Camera/task/alarm contracts remain common, while the lower runtime uses the correct silicon API.
- **Performance must be proven on the box:** `/health` and `/metrics` expose the GPU and compute capability, active streams, inference latency, preallocated bytes and ring drops. No synthetic fixed FPS promise replaces deployment measurements.

**NVIDIA RTX / Jetson AGX Orin System Architecture**

![NVIDIA RTX / Jetson AGX Orin edge AI module architecture](.image/nvidia/nvidia-architecture.png)

TensorRT engines must be built on the target box for its GPU architecture and TensorRT version. Each camera uses a supervised task, while `model_path_1`, `model_path_2`, and so on attach multiple engines to one stream. Standalone and cluster commands plus business value for RTX 2080 Ti, RTX 3090, RTX 4090 D and RTX 5060 Ti are centralized in the deployment section above.

### ⚡ AMD GPU & Ryzen AI NPU Edge AI Runtimes

EasyAIoT provides two independent AMD hardware runtimes: RUNTIME-AMD-GPU and RUNTIME-AMD-NPU. Both share the same VIDEO task orchestration and alert pipeline, while offloading inference to the iGPU (MIGraphX) or XDNA NPU (VitisAI EP) respectively. The video hot path is fixed to VAAPI hardware decode, HIP preprocessing, and VAAPI H.264 hardware encode, with only NMS/box decoding on the CPU.

- **End-to-end hardware path**: `RUNTIME-AMD-GPU` runs `VAAPI decode → HIP preprocessing → MIGraphX GPU inference → VAAPI encode → RTMP`; `RUNTIME-AMD-NPU` replaces inference with `onnxruntime-vitisai-npu-ep`, letting Ryzen AI devices offload detection to the NPU while the iGPU handles decode/preprocessing/encode.
- **Dependencies and preflight**: the NPU runtime depends on XRT 2.26 (with amdxdna driver plugin) and Ryzen AI 1.9 C++ runtime, prepared by `RUNTIME-AMD-NPU/install_linux.sh deps`; `preflight` checks `/dev/accel/accel0`, VAAPI, HIP and the VitisAI EP.
- **Startup and cache**: a static ONNX model is compiled offline by VitisAI on first launch (several minutes), then cached in `[npu] cache_dir` for fast subsequent starts; inputs must be static `[1,3,H,W]`.
- **Verifiable metrics**: task `/health` reports `runtime=RUNTIME-AMD-NPU`, `decode_ep=vaapi-vcn-surface`, `preprocess_ep=hip-nv12-letterbox`, `infer_ep=onnxruntime-vitisai-npu-ep`, `errors=0`; validated on hardware with single-stream YOLO11n full-frame (25 fps) inference at about `10.5 ms` per frame.
- **Deployment and coexistence**: VIDEO exposes two independent targets: `amd` for `RUNTIME-AMD-GPU` and `amd-npu` for `RUNTIME-AMD-NPU`. Pick the default capability at install time with `EASYAIOT_RUNTIME_TARGET=amd` or `amd-npu`; when both runtimes are built on the same host, both are mounted and selectable per task in the WEB UI ("AMD GPU" or "AMD NPU"). Keep `GPU_MAX_HW_QUEUES=1` for multi-process coexistence, and mount `/dev/accel/accel0` with `IPC_LOCK` and `memlock=unlimited` for NPU containers. Per-target dependency setup, build, standalone deployment, and VIDEO wiring commands are in the AMD GPU / AMD Ryzen AI NPU subsection of the edge deployment section above.

Full dependency setup, configuration fields, and troubleshooting are in [RUNTIME-AMD-NPU README (Chinese)](RUNTIME-AMD-NPU/README.md) / [English](RUNTIME-AMD-NPU/README_en.md) and [RUNTIME-AMD-GPU README (Chinese)](RUNTIME-AMD-GPU/README.md) / [English](RUNTIME-AMD-GPU/README_en.md).

### 🎛️ PANEL: Install & Accept on Arrival Day—Watch Duty Without Waiting for Remote Devs

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Smart IoT projects most often stall at the last mile: the machine is on site, yet <strong>it won't install, won't pass acceptance, and when something breaks you can only wait for developers to run remote commands</strong>—on-site cost and acceptance cycles are held hostage by people. PANEL is an <strong>independent delivery and watch entry</strong> for integrators and field ops—one-click install by tier, see whole-machine health and dependencies, start/stop services and inspect logs on the spot; <strong>even before the business console is ready, you can bring up, hold, and hand over the appliance</strong>, turning “machine on site → platform usable → acceptance-ready” from waiting on people into a same-day closed loop.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Shorter acceptance cycles</strong>: On arrival pick edge / mini / standard / full, install, and see progress and results on the spot—fewer “stuck halfway, unsure where” cases from incomplete commands or skipped steps; PoC and production delivery clear acceptance faster</li>
  <li><strong>Lower on-site and remote cost</strong>: Whether containers are running, resources are tight, and where logs stall is obvious at a glance—restart, clean cache, and pull images without first hunting docs or waiting for developer support; watch staff can self-serve common faults</li>
  <li><strong>One playbook across projects</strong>: The same install and ops entry reuses across appliances and rooms—delivery, watch, and handoff share one standard, avoiding “each site has its own oral tradition”</li>
</ul>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
📦 <strong>Installer download</strong>: Packages for Ubuntu / Debian, CentOS / RHEL <strong>7–9</strong> (x86 + <strong>CentOS ARM</strong>, el7/el8/el9 RPMs), Windows, macOS, and ARM / <strong>Kylin (麒麟) / openEuler (欧拉)</strong> targets are on <a href="https://gitee.com/volara/easyaiot/releases" style="color: #3498db; text-decoration: none; font-weight: 600;">Gitee Releases</a>.
</p>

| | | |
|:---:|:---:|:---:|
| ![Overview](.image/banner/panel/panel_1000.png) | ![Containers](.image/banner/panel/panel_1001.png) | ![Logs](.image/banner/panel/panel_1002.png) |
| ![Deploy](.image/banner/panel/panel_1003.png) | ![Images](.image/banner/panel/panel_1004.png) | ![Pull](.image/banner/panel/panel_1005.png) |
| ![Diagnose](.image/banner/panel/panel_1006.png) | ![Maintain](.image/banner/panel/panel_1007.png) | ![Topology](.image/banner/panel/panel_1008.png) |

### ⌨️ TERMINAL: 30+ Protocols Behind One Entry—No More Toolbelt for On-Call Troubleshooting

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
On-site troubleshooting rarely stalls on the fault itself—it stalls on stitching tools together: one client for SSH, a separate install of Navicat for databases, another app for Redis, a standalone SFTP client for transfers, and raw server logins just to run docker commands—accounts, tunnels, and jump hosts configured per machine, and reconfigured on every new one. TERMINAL, integrated and renamed from the open-source uniTerm, covers <strong>30+ protocols</strong> across five ops scenarios—remote terminal, remote desktop, file transfer, databases, and containers—and connects the full EasyAIoT middleware stack with one click from the left panel; packaged with Wails v3 (Go + Vue 3) as a single app for Windows / macOS / Linux, or run in server mode over pure HTTP—turning “a toolbelt of tools and a pile of clients” into “one entry, every site.”
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Remote terminals & desktops</strong>: SSH / Telnet / Mosh remote terminals plus local and serial terminals, with password / key auth and <strong>SSH tunnel port forwarding</strong> straight into intranets; RDP / VNC / SPICE / X11 remote desktops—operate Windows machines with no extra remote-control installs</li>
  <li><strong>File transfer</strong>: dual-pane browsing over SFTP / SCP / FTP / SMB / WebDAV / S3 with <code>rz</code>/<code>sz</code> and drag-and-drop upload—pull log bundles and evidence files back on the spot</li>
  <li><strong>Database clients</strong>: MySQL / PostgreSQL / Oracle / SQL Server / Redis / MongoDB out of the box—table structures, SQL queries, result-set editing, and visual Redis key management in one place, with no more side-installed Navicat / RDM</li>
  <li><strong>Containers & monitoring</strong>: Kubernetes / Docker / Podman / nerdctl container terminals, logs, and start/stop on one screen, plus real-time CPU / memory / disk / network / process monitoring to locate resource bottlenecks</li>
</ul>

| | | |
|:---:|:---:|:---:|
| ![SSH terminal](.image/banner/terminal/terminal_1002.png) | ![Containers](.image/banner/terminal/terminal_1000.png) | ![Container logs](.image/banner/terminal/terminal_1001.png) |
| ![Service logs](.image/banner/terminal/terminal_1008.png) | ![Table structures](.image/banner/terminal/terminal_1003.png) | ![Multi-database](.image/banner/terminal/terminal_1005.png) |
| ![SQL query](.image/banner/terminal/terminal_1004.png) | ![S3 files](.image/banner/terminal/terminal_1007.png) | ![Redis keys](.image/banner/terminal/terminal_1006.png) |

### 📡 RTC: Consumer-Camera P2P Bridging—Bring "No RTSP" Devices Into the Platform

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
In homes, retail stores, and light-security deployments, many devices already in use come from <strong>Tapo, Tuya, Ring, Nest, Xiaomi, Wyze, DoorBird, GoPro, and Roborock</strong>—they rely on vendor-private P2P protocols and <strong>do not expose standard RTSP</strong>. Traditional VMS platforms often push users toward Micam, Home Assistant, or other middleware, leaving long integration chains, fragmented ops, and no path to AI judgment. EasyAIoT adds a dedicated <strong>RTC module</strong> built on <a href="https://github.com/AlexxIT/go2rtc" style="color: #3498db; text-decoration: none; font-weight: 600;">go2rtc</a>, that <strong>unifies streaming and two-way audio for all nine brands</strong>—consumer devices can register, preview, relay, run AI tasks, and trigger alerts just like GB28181/ONVIF cameras.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
<strong>Supported brands and typical value:</strong>
</p>

<table style="width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 14px;">
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 14%;">Brand</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 18%;">Vendor</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 28%;">Typical devices</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600;">Value</td>
</tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Tapo</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">TP-Link</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Home/store IPC, indoor/outdoor cams</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444; line-height: 1.7;"><strong>Low-cost blind-spot fill</strong> for shops; cloud-password connect; <strong>two-way audio</strong></td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Tuya</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Tuya Smart</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Tuya-ecosystem IPC, doorbells</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444; line-height: 1.7;"><strong>Mass white-label/OEM onboarding</strong>; one integration for countless rebranded cameras</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Ring</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Amazon</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Doorbells, outdoor cams</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444; line-height: 1.7;"><strong>Overseas doorbell monitoring</strong> in platform; local P2P after OAuth; remote talk</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Nest</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Google</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Nest Cam, Doorbell</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444; line-height: 1.7;"><strong>Google-ecosystem premium sites</strong> unified with pro cameras on one screen</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Xiaomi</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Mi Home</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Mi Home cams, doorbells</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444; line-height: 1.7;"><strong>Reuse installed Mi Home fleet</strong>; no Micam middleware; attach AI directly</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Wyze</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Wyze</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Wyze Cam v3/v4, doorbells</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444; line-height: 1.7;"><strong>Ultra-low-cost scale-out</strong>; local P2P; two-way audio for pilots</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>DoorBird</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">DoorBird</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">Smart doorbells, door stations</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444; line-height: 1.7;"><strong>Premium entry intercom</strong> + video; MJPEG/audio/talk in one bridge</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>GoPro</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">GoPro</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">HERO9–12 (USB / Wi-Fi)</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444; line-height: 1.7;"><strong>Mobile tactical views</strong> for patrol and emergency survey</td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>Roborock</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0;">Roborock</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">S6/S7/Qrevo MaxV vacuums with cameras</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444; line-height: 1.7;"><strong>Moving under-furniture views</strong> fixed cameras cannot reach; talk on supported models</td></tr>
</table>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>One-click Web onboarding</strong>: "Connect RTC camera" in the console with per-brand dynamic forms; OAuth brands (Ring/Nest/Xiaomi/Wyze/Roborock) bind via go2rtc WebUI then paste stream URL</li>
  <li><strong>Full pipeline wired</strong>: WEB → VIDEO <code>/register/device/rtc-live</code> → RTC API → go2rtc P2P → RTSP → SRS relay → Jessibuca + AI—<strong>same flow for all nine brands</strong></li>
  <li><strong>Two-way audio</strong>: Tapo, Tuya, Ring, Wyze, DoorBird, Roborock support go2rtc intercom for remote talk and doorbell scenarios</li>
  <li><strong>Lifecycle sync</strong>: Deleting a device cleans up go2rtc streams; works with device tree, map pins, and algorithm tasks</li>
  <li><strong>Docker all-in-one</strong>: <code>bash RTC/install_linux.sh start</code> runs go2rtc + management API; host network for P2P LAN</li>
</ul>

### 🏷️ LLM Smart Labeling: Describe the Business Scene, Train a Field-Specific Small Model

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Conventional auto-labeling usually accepts only class words such as “person,” “vehicle,” or “helmet.” It can locate generic objects, but cannot precisely express what a customer actually cares about on site. EasyAIoT adds an independent <strong>LLM Smart Labeling</strong> workflow built on the existing <strong>HARNESS model foundation</strong>. Users describe a real business scene in natural language—for example, “label people who enter the construction area without correctly wearing a helmet, and exclude compliant workers.” The LLM understands objects, actions, relationships, conditions, and exclusions before producing structured annotations. After users review the bootstrap results, the platform automatically trains, publishes, binds, and applies a YOLO small model, turning one scene description into a dedicated capability that can run continuously and efficiently in production.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Natural language matches real requirements better than class labels</strong>: It can describe where an object is, what it is doing, its relationships, required conditions, and explicit exclusions—not merely what category it belongs to</li>
  <li><strong>Better cold starts for customized datasets</strong>: No mature detector or large manually labeled dataset is required up front; users describe the scene, review the first candidate annotations, and immediately feed field knowledge into training</li>
  <li><strong>LLM understanding with small-model runtime efficiency</strong>: The LLM handles complex semantics on a small bootstrap set, while the reviewed results teach a small model that supports fast, economical, and edge-friendly production inference</li>
  <li><strong>Models fit the customer's actual site</strong>: Training targets come from the user's language, images, and review decisions instead of broad classes from generic datasets, aligning the resulting detector with the project's real acceptance criteria</li>
  <li><strong>A full learning loop, not a one-off AI call</strong>: Scene description → LLM candidate annotations → human review → small-model training → automatic publishing and dataset binding → batch relabeling, with traceable model versions and origins</li>
</ul>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
<strong>How it differs from SAM3 Smart Labeling:</strong> SAM3 uses concise visual prompts and excels at locating or segmenting “things that look like this target.” LLM Smart Labeling accepts a complete business description and determines “which target, under which conditions, is the one the user actually wants labeled.” The two workflows have separate entries and tasks but share the review, training, and small-model relabeling pipeline. Use SAM3 for fast generic-object extraction; use LLM Smart Labeling when the scene depends on actions, relationships, conditions, exceptions, or domain semantics.
</p>

### 🔌 EDGE: C# Edge Collection Runtime

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
On industrial and building sites, PLCs, meters, and sensors often hang on RS-485 or Ethernet while the cloud platform still needs a separate data-acquisition stack—protocols written one-off, every config change requiring a site visit. Long access chains, fragmented ops, and cloud-edge metric drift are the norm. EasyAIoT adds a dedicated <strong>EDGE module</strong> (C#) as an <strong>independently deployable edge collection runtime</strong>: pluggable multi-protocol collectors, local scheduling, config-driven parsing, and MQTT integration with the EasyAIoT cloud platform—lifting on-site Modbus RTU/TCP, OPC UA, and other points into a unified thing model uplink, with cloud config push and property writes reaching the edge for execution.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0;">
<strong>Difference from Device Management "gateway":</strong> In device management, a gateway is a cloud-side product/device type (GATEWAY + SUBSET sub-device topology) for provisioning, shadow, binding, and downlink. EDGE has no separate device page—it is the on-site process that <strong>acts as that gateway</strong>; collected data appears in the same device management UI. Another path is <strong>iot-sink cloud-side polling</strong> of Modbus/OPC UA (the platform must reach field devices); EDGE collects on site and uplinks via MQTT only—suited to OT isolation and RS-485. Gateway property uplink/downlink, sub-device property proxy reporting, and config push are already aligned for use as an on-site industrial gateway; proactive topology reporting, sub-device event/service passthrough, OTA, and the full gateway protocol surface are still evolving.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
<strong>Why C# for edge IoT acquisition?</strong>
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Industrial site affinity</strong>: C# has a mature ecosystem in industrial control, SCADA, and HMI—rich protocol libraries and engineering practice for Modbus, OPC UA, serial communication, and more; low onboarding cost for integrators and automation engineers</li>
  <li><strong>Strong typing + structured engineering</strong>: Point mapping, register parsing, and config validation surface errors at compile time—more stable and testable than script languages when maintaining multi-protocol collectors long term</li>
  <li><strong>Async concurrency without blocking</strong>: <code>async/await</code> fits multi-device polling and concurrent serial/network I/O—a single gateway can schedule dozens of sub-device collection jobs without the throughput bottlenecks of interpreted paths like Python GIL under high-frequency polling</li>
  <li><strong>Long-running service stability</strong>: The .NET runtime suits 7×24 edge gateway daemons with predictable memory and GC behavior; dependency injection and plugin architecture let collectors hot-swap and version without restarting the whole site</li>
  <li><strong>Cross-platform deliverability</strong>: The same C# codebase publishes to Linux x86_64 / ARM64 industrial PCs and edge boxes—single-file/self-contained deployment without Python virtualenvs or JVM on site</li>
  <li><strong>Clear division with the cloud platform</strong>: The edge focuses on collect—parse—publish; DEVICE focuses on thing models and device lifecycle—C# does not carry heavy platform business or AI inference, stays lightweight, and runs independently on RS-485 bus sides or low-power gateways</li>
</ul>

<table style="width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 14px;">
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50; width: 18%;">Collector</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50;">Protocol / Scenario</td>
</tr>
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;"><code>modbus-rtu</code></td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">Modbus RTU (RS485/serial)—meters, instruments, PLCs on the bus</td>
</tr>
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;"><code>modbus-tcp</code></td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">Modbus TCP—Ethernet-side industrial devices, VFDs, gateways</td>
</tr>
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444;"><code>opc-ua</code></td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; vertical-align: top; color: #444; line-height: 1.7;">OPC UA—modern industrial control and upper-system interconnect</td>
</tr>
</table>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Plugin collection architecture</strong>: Implement <code>ICollector</code> to extend new protocols; the Host handles registration, scheduling, and result reporting—collection logic decoupled from the runtime</li>
  <li><strong>Dual config channels</strong>: Local <code>device-jobs.json</code> for offline operation; cloud MQTT <code>config/downstream/push</code> can remotely override collection jobs—no site visit to change config</li>
  <li><strong>MQTT cloud-edge integration</strong>: Joins as platform GATEWAY—gateway property reporting, sub-device property proxy reporting, cloud property write downlink via EMQX to DEVICE/<strong>iot-sink</strong>; sub-devices auto-created with shadow persistence; data shown in Device Management</li>
  <li><strong>Standalone packaging</strong>: <code>pack_linux.sh</code> produces x86_64 / ARM64 Linux deployment packages for industrial PCs and edge gateways—decoupled from the main platform stack</li>
  <li><strong>E2E integration out of the box</strong>: <code>bash EDGE/demo/run_e2e.sh</code> validates the full chain—collection → MQTT uplink → cloud persistence</li>
</ul>

### 🛰️ SENTINEL: Cluster-Node Sentinel—Onboard Ready, Schedule by Real Capability

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Federated scale-out often fails at “the machine joined, but nobody knows if it can take work”—video analytics, stream forwarding, and model training each need different readiness; jobs land only to discover missing environment pieces, and sites keep boarding servers to install dependencies until acceptance stalls on “installed but won’t run.” EasyAIoT adds a dedicated <strong>SENTINEL module</strong> as a <strong>business-readiness sentinel</strong> that travels with every schedulable node: it continuously checks whether the box can truly take the selected workloads, aggregates schedulable capacity into the console, and can request environment fill-in when gaps appear—so ops board fewer machines, jobs hit fewer dead ends, and scale-out can be accepted the same day.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Capability by business choice</strong>: Video analytics, stream forwarding, live ingest, model training, LLMs, smart labeling—whatever business you select is what readiness tracks; no more guessing by role what a machine “probably” can do</li>
  <li><strong>Monitor on onboard</strong>: After a node joins the platform, sentinel inspection starts automatically—see “can it take work?” the same day, shortening the idle window of “add machine → wait for integration → discover it can’t run”</li>
  <li><strong>Schedule by real capability</strong>: Only truly ready nodes enter the schedulable pool, cutting rework and complaints from “dispatched but won’t start”</li>
  <li><strong>Self-serve gap fill-in</strong>: When expected environment is missing, the platform can be asked to fill it in—turning manual on-site installs into a closed loop and fewer server logins for duty staff</li>
  <li><strong>Scale without public internet</strong>: Air-gapped or restricted sites can still onboard offline and sync environments—edge expansion is not blocked by WAN access</li>
  <li><strong>Acceptance at a glance</strong>: Component health and schedulable functions share one console view—less guessing, less machine hopping, one delivery language</li>
</ul>

### 🧭 POST: Custom Judgment—Turn “Detections” into Operable Business Events

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Vision projects often stall at “the model already boxed people/vehicles/objects, but alerts are unusable”—passers-by outside the zone still alarm, normal work still alarms, and customers need line-crossing, loitering, or people-over-limit, yet teams keep retraining models, stopping tasks, and waiting on developers. EasyAIoT adds a dedicated <strong>POST custom judgment service</strong> that separates <strong>visual perception</strong> from <strong>business judgment</strong>: detection keeps focusing on “seeing,” while judgment orchestrates per task “whether to alert and what to report”—change rules without retraining, and analysis keeps running, so alerts finally match site, campus, traffic, and plant management standards.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Orchestrate judgment per task</strong>: Each algorithm task can configure its own post-processing steps—default filter by detection regions, then enter standard alerting; insert business scripts or industry plugins to compose people counting, line-crossing, dwell timeout, area loitering, and multi-condition composite alerts into field-ready rule chains—configure once per scenario, reuse across tasks</li>
  <li><strong>Alert only where business cares</strong>: Linked with device “region detection,” targets outside regions are filtered out—no screen flood; with no regions drawn, alerts are not blocked—avoid “no regions configured, everything goes silent.” Duty attention stays on forbidden zones, passages, and workstations that truly matter; false alarms and manual review drop sharply</li>
  <li><strong>Business scripts and rule chains can coexist</strong>: Base-config scripts express judgment in field language; the rules page owns filtering and step order. Both capabilities are independent and can run together—delivery need not choose between “write a script” and “configure steps”; complex sites can state the standard once</li>
  <li><strong>Pluggable industry logic</strong>: Differentiated judgment for campuses, sites, and traffic need not change the platform core. Integrators and solution providers can register, start/stop their own judgment capabilities and attach them per task—one detection model serves many customer projects, turning “rewrite analysis per site” into “configure rules, attach capability, accept the standard”</li>
  <li><strong>Trial-run before go-live</strong>: Replay current rules online with sample or real detection events—step through pass vs drop and whether an alert will fire. Integration and acceptance can answer “what did this rule actually block,” instead of tuning after go-live from complaints</li>
  <li><strong>Rule changes take effect immediately</strong>: Saving rules on a running task adopts the new standard—no need to stop analysis or re-push video. Temporary forbidden-zone changes or an extra judgment step can be operated the same day, shortening the “wait for a maintenance window → change → re-accept” idle gap</li>
  <li><strong>Perception and judgment do not drag each other down</strong>: Monitoring keeps analyzing smoothly while business judgment scales on demand; on judgment failure choose “skip this step and keep alerting” or “prefer no alert over a wrong one,” matching field risk preference between misses and false alarms. Floor-level (standard) and full-stack appliances (full) include this capability by default; light standalones can first close the detection-alert loop and upgrade when deeper operations are needed</li>
  <li><strong>Four built-in judgment plugins (no registration)</strong>: <strong><code>line_cross</code></strong> (line crossing with <code>line</code> detection lines + tracking), <strong><code>region_enter_exit</code></strong> (enter/exit polygon zones), <strong><code>dwell_timer</code></strong> (dwell/loiter timeout in zone), <strong><code>headcount_gate</code></strong> (headcount threshold in zone)—compose with region gate, pass-through, business scripts, and industry plugins into field-ready rule chains</li>
</ul>

### 📱 ANDROID / IOS / HARMONYOS: One Frontend, Three Native Shells—Every Phone, One App

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Mobile delivery often stalls on platform coverage: an app that only runs on one OS chains field staff to company-issued devices, and maintaining a separate native codebase per platform triples cost while the feature sets drift apart. EasyAIoT's mobile side is <strong>one uni-app frontend + three native shells</strong>: the same <strong>APP</strong> pages compile into installable apps for <strong>ANDROID</strong> (DCloud offline runtime + Gradle → APK), <strong>IOS</strong> (WKWebView shell + xcodebuild → .app / .ipa), and <strong>HARMONYOS</strong> (ArkWeb shell + hvigor → HAP)—one set of business logic, native installers on every mainstream phone OS, without maintaining three codebases.
</p>

<table style="width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 14px;">
<tr>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 14%;">Platform</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 34%;">Shell technology</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; width: 30%;">Build output</td>
<td style="padding: 10px 12px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600;">One-command script</td>
</tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>ANDROID</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">DCloud uni-app offline runtime + Gradle</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>easyaiot-&lt;version&gt;-&lt;env&gt;-android.apk</code></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>ANDROID/make-apk.sh</code> / <code>make-apk.bat</code></td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>IOS</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">WKWebView shell + xcodebuild (Xcode 16+)</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>.app</code> (simulator, no signing) / <code>.ipa</code> (device)</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>IOS/make-ipa.sh</code></td></tr>
<tr><td style="padding: 10px 12px; border: 1px solid #e0e0e0;"><strong>HARMONYOS</strong></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;">ArkWeb shell + hvigor (DevEco Studio)</td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>easyaiot-&lt;version&gt;-&lt;env&gt;-harmonyos.hap</code></td><td style="padding: 10px 12px; border: 1px solid #e0e0e0; color: #444;"><code>HARMONYOS/make-hap.sh</code></td></tr>
</table>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>One codebase, zero divergence</strong>: All three shells share the same APP pages and admin-api—device management, live preview, stream forwarding, algorithm tasks, alert center, model inference/training—matching the PC console feature-for-feature on Android, iOS, and HarmonyOS alike; frontend capability differences are isolated in conditional compilation, so one change ships to every platform</li>
  <li><strong>System-native rendering on each platform</strong>: Android runs the uni-app offline runtime for a native App experience; iOS serves the H5 build through a custom <code>easyiot://</code> scheme so pages run as a normal website (ES Modules, localStorage, and cross-origin admin-api behave as on a real deployment); HarmonyOS maps rawfile resources to the <code>http://appassets.local/</code> virtual host in ArkWeb—no third-party engines, no file:// quirks, no behavior forks</li>
  <li><strong>One-command packaging per platform</strong>: <code>make-apk.sh</code> / <code>make-ipa.sh</code> (simulator .app or device .ipa) / <code>make-hap.sh</code> each run version-consistency check → frontend build → resource sync → native build → named artifact; prod / test / dev environments produce independent packages that never overwrite each other</li>
  <li><strong>Unified management entry</strong>: <code>.scripts/docker/mobile.sh</code> covers all three ends—<code>status</code> (version consistency + toolchain readiness + existing artifacts), <code>build android|ios|harmonyos|all</code>, <code>bump</code>, <code>artifacts</code>, and <code>clean</code>—daily operations never need to enter each module separately</li>
  <li><strong>One command to bump all five version fields</strong>: APP manifest + Android build.gradle + <code>dcloud_control.xml</code> + iOS pbxproj (Debug/Release) + HarmonyOS <code>app.json5</code>—<code>.scripts/docker/mobile.sh bump 1.0.1 101</code> updates every copy and re-reads to verify; each packaging script refuses to build when the copies disagree, so a mismatched version never ships</li>
  <li><strong>Standardized artifact naming</strong>: lowercase kebab-case <code>easyaiot-&lt;version&gt;-&lt;env&gt;-&lt;platform&gt;.&lt;ext&gt;</code>—sorted-stable for archiving, friendly to object storage / CDN and CI artifact collection; <code>mobile.sh artifacts/clean/status</code> recognize both new and legacy names</li>
  <li><strong>CI-friendly split pipeline</strong>: any Linux runner can run <code>--skip-native</code> to build and sync the frontend resources, then hand the prepared project to a macOS runner (iOS) or a self-hosted DevEco runner (HarmonyOS) for the native compile—one pipeline, three platforms, no platform toolchain on every machine</li>
  <li><strong>Signing and distribution ready</strong>: Android signs with the built-in <code>iot.jks</code> (DCloud AppKey registered); iOS simulator builds need no account while device / App Store builds use automatic signing with a Team ID; HarmonyOS auto-generates debug signatures in DevEco and supports release signing via AppGallery Connect</li>
  <li><strong>Per-module docs and troubleshooting</strong>: each module ships its own README covering environment prep (JDK / Xcode 16+ / DevEco), version management, signing, and a FAQ table; the unified three-end guide lives in <a href="MOBILE.md" style="color: #3498db; text-decoration: none; font-weight: 600;">MOBILE.md</a></li>
</ul>

### 🎯 Four Hardware Tiers, One Platform

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Many intelligent IoT projects stall at deployment: <strong>full features won't fit on small machines; to make them fit, you cut capabilities, split versions, and maintain multiple deployment packages.</strong> EasyAIoT resolves this with one platform—from <strong>edge ultra-light standalone</strong> to <strong>edge boxes for point intelligence, AI all-in-one cameras for on-wall analysis, AIoT full-stack all-in-ones for the complete stack in one box</strong>. Pick among the four common field hardware classes; the same software runs from “just get it running” through single-site pilots, floor coverage, and full-stack delivery—no split versions.
</p>

| Tier | Typical hardware (examples) | Recommended RAM | What you can do | Verified |
| :-- | :-- | :--: | :-- | :--: |
| **edge** Edge Standalone | <strong>Light edge standalone</strong> (2 GB industrial PC, old laptop, smallest cloud VM, store trial box) | ≥ 2 GB | <strong>One machine closes the loop first</strong> (standalone mode): WEB + VIDEO + RUNTIME; camera access, real-time analysis, smart alerts (shown in WEB, not pushed out); zero DEVICE, login led by VIDEO; cluster mode installs only the compute node and joins a center | ~**1.02 GB**, nearly 1 GB headroom |
| **mini** Edge Lite | <strong>Edge box</strong> (8 GB industrial PC, store security all-in-one, site gateway) | ≥ 8 GB | <strong>Intelligence at one point</strong>: camera access, real-time analysis, smart alerts (shown in WEB, not pushed out), model inference; event plane same as standard/full (Gateway + iot-sink + EMQX) | ~4–6 GB used, ample headroom |
| **standard** Standard | <strong>AI all-in-one camera</strong> (smart camera terminal, AI surveillance camera with compute, multi-sensor AI analyzer) | ≥ 16 GB | <strong>Each camera is a smart node</strong>: multiple cameras on the wall cover a floor/campus; devices, rules, and compute orchestrated together; <strong>POST custom judgment</strong> makes alerts match field standards | ~10 GB, stable with headroom |
| **full** Full (default) | <strong>AIoT full-stack all-in-one</strong> (enterprise full-stack control all-in-one, industry IoT full-stack host, cloud-edge-device smart platform all-in-one) | ≥ 20 GB | <strong>IoT + video + AI in one box</strong>: device management, massive access, intelligent analysis, command and judgment unified—full capabilities long-term; includes <strong>POST custom judgment</strong> and outbound business flow | ~14 GB, full features with headroom |

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
<strong>Edge deployment:</strong> see the edge deployment section above and the runtime sections for standalone and cluster commands.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 16px 0 8px 0;">
<strong>Install tier selection and resource compliance (verified):</strong>
</p>

| | |
|:---:|:---:|
| ![Edge standalone edge](.image/deploy-profile-edge.png) | ![Edge box mini](.image/deploy-profile-mini.png) |
| ![AI all-in-one camera standard](.image/deploy-profile-standard.png) | ![Full-stack all-in-one full](.image/deploy-profile-full.png) |

#### 🧠 AI Capabilities

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>RUNTIME High-Speed Execution Layer</strong>: Pulls “watch / compute / push” out of interpreted-language paths into a <strong>native binary</strong> that owns <strong>pull → decode → infer → alert callback → boxed push</strong>. Versus Python executors, it avoids GIL and multi-process orchestration overhead—on the same hardware you get <strong>more channels per box, lower end-to-end latency, and less CPU/memory</strong>. Realtime / snap / patrol and multi-channel raw forward share one execution stack; default <code>executor=cpp</code>. In practice: keep dozens of NVR channels clear first, then enable AI only on critical channels; switch raw preview and boxed judgment without either path dragging the other down; VIDEO/WEB keep orchestration, archiving, and access control while RUNTIME focuses on throughput and latency—scale channels without replacing the whole appliance</li>
  <li><strong>High-Performance Stream Forwarding</strong>: Built for the real delivery need to “fill the video wall / split view first, without turning AI on for every channel”—batch NVR channels and building endpoints can create forwarding tasks in one click. Default path is <strong>RUNTIME</strong> high-performance (compatibility mode still available) so multi-channel raw video stays on wall at lower resource cost. Raw viewing and AI judgment can run on the same device in parallel; when algorithm tasks start/stop, forwarding policy follows automatically. Side-by-side preview shortens acceptance by comparing latency and overlay quality directly</li>
  <li><strong>Custom Platform Name &amp; Logo Across All Touchpoints</strong>: After deploying EasyAIoT on site, users should see <em>their</em> platform—not a generic product name. The monitoring dashboard includes a visual "Platform Branding" panel where administrators can rebrand in the UI: update the admin console name and logo (synced to the sidebar and browser tab); set an independent command-center title on the big screen; and customize the login page name, logo, form title, plus light/dark background images—all three touchpoints stay visually consistent, take effect immediately, and can be saved or reset with one click.
    <ul style="margin: 5px 0; padding-left: 20px;">
      <li><strong>For system integrators and solution providers</strong>: Eliminates front-end reskinning, custom development, and release cycles; switch branding quickly between PoC demos and production delivery, reuse one codebase across multiple customers, shorten payment cycles, and improve solution reuse</li>
      <li><strong>For government, campus, hospital, and other end users</strong>: Login page, command dashboard, and daily admin console all display their organization's name and identity—stronger ownership and credibility for leadership visits and internal rollout, meeting branding requirements for public-sector and large-enterprise IT projects</li>
      <li><strong>For private-deployment and operations teams</strong>: Configure on site the same day for acceptance—no waiting on development schedules; one-click restore after multi-customer demos or pilot phases, lowering switching and redeployment costs</li>
    </ul>
  </li>
  <li><strong>YOLO26 Next-Generation Object Detection</strong>: Built-in next-generation object detection, ready out of the box for real-time feed analysis and snapshot recognition. On the same hardware, connect more camera streams with faster response and fewer false alarms. Supports the full loop from data collection, annotation, and training to deployment and inference—helping users iteratively build custom detection models at lower cost and quickly cover common security and industrial scenarios such as hard hat compliance, unauthorized entry, and fire hazards, making "see accurately, compute fast, scale easily" the default capability</li>
  <li><strong>YOLO26 Human Pose Analysis</strong>: Builds on object detection with human keypoint and skeleton pose analysis, ready out of the box. Supports three input modes—images, videos, and real-time camera streams. Image mode can synchronously output skeleton annotations and person counts; video mode supports progress tracking and result download; camera mode can connect to RTSP/RTMP live streams and overlay pose recognition results on relayed output for remote monitoring and behavior analysis. The model inference page provides one-click switching between "Pose Analysis" and "Object Detection", suitable for construction site compliance, fitness form assessment, crowd gathering awareness, and other scenarios that require understanding human structure and motion—moving the platform from "boxing targets" to "understanding poses"</li>
  <li><strong>Multi-Protocol Camera Access Support</strong>: Comprehensive support for GB28181 and ONVIF, two mainstream video surveillance protocols, enabling standardized device access and management. GB28181, as China's national standard, perfectly adapts to mainstream domestic surveillance equipment; ONVIF, as an international universal standard, is widely compatible with global mainstream camera brands. Through dual-protocol support, the platform seamlessly integrates with existing surveillance systems, achieving plug-and-play device access, automatic discovery, and unified management, significantly reducing device access barriers, enhancing system compatibility and scalability, and providing a solid technical foundation for large-scale camera deployment. In addition, NVR batch scan, registration, and unified management across same-segment and cross-segment networks are supported, covering mainstream brands including Hikvision, Dahua, Huawei, Ezviz, and Xiaomi, with native-protocol subnet discovery, one-click registration, and batch channel import. For consumer cameras such as Mi Home that natively lack RTSP, the <strong>RTC module (go2rtc bridge)</strong> brings them into the same platform, further reducing large-scale surveillance onboarding and ops costs</li>
  <li><strong>DJI dock / drone aerial view access</strong>: Breaks fixed-camera “ground-only, hard to cover wide areas” limits; brings DJI FlightHub dock and drone aerial video into the platform’s unified video and AI judgment loop. Streaming module offers “Connect DJI livestream”: supports <strong>FlightHub API start livestream</strong> and <strong>manual livestream source</strong> — API mode one-click pulls vendor livestream and auto-registers device; manual mode accepts RTSP / RTMP / HTTP-FLV / HLS sources. After connect, aerial views can share the same screen as GB28181/ONVIF fixed points. Operators can view dock/aircraft live like fixed cameras, and attach real-time AI analysis, alarm linkage and evidence retention—covering wide-area patrol, emergency survey, perimeter fill-in that fixed points cannot reach; shortens “detect—locate—respond”; upgrades security from planar deployment to sky–ground collaborative sensing.</li>
  <li><strong>RTC Consumer-Camera P2P Bridging</strong>: One integration for <strong>Tapo (TP-Link home/store IPC), Tuya (mass white-label devices), Ring / Nest (overseas doorbell ecosystems), Xiaomi Mi Home (domestic reuse), Wyze (low-cost fill-in), DoorBird (premium entry intercom), GoPro (mobile patrol views), Roborock (vacuum mobile cameras)</strong>—all nine brands natively lack standard RTSP. The RTC module, built on go2rtc, provides P2P bridging and a unified management API. Web console "Connect RTC camera" guides per-brand form fill or OAuth binding, one-click go2rtc stream registration, VIDEO device enrollment, and SRS relay; after bridging, consumer and GB28181/ONVIF pro cameras <strong>share one screen, AI tasks, and alert linkage</strong>, bringing home/store cameras and project-grade devices into one video judgment system at lower integration and reuse cost</li>
  <li><strong>Real-Time Intercom & PTZ Remote Control</strong>: Breaks through traditional surveillance's "watch-only, can't act" limitation. Operators can conduct voice broadcasting and PTZ control on the same real-time preview screen—no system switching, no on-site presence required. Remotely communicate, guide evacuations, or stop violations, compressing response from "dispatch personnel" to "speak and reach instantly." PTZ control lets cameras pan, tilt, and zoom on demand—quickly aim at incident areas and magnify details during emergencies, forming an integrated on-site response loop of "see clearly, aim precisely, speak and reach." Fully compatible with GB28181 and ONVIF devices, leveraging existing surveillance assets without additional intercom hardware or third-party software, instantly upgrading deployed cameras with remote communication and flexible dispatch capabilities, significantly reducing system silos and monitoring costs</li>
  <li><strong>POST Custom Judgment (Orchestrable Post-Processing)</strong>: Breaks through the "detect but can't judge" bottleneck with a dedicated <strong>POST</strong> service as the business judgment layer, transforming visual perception into operable, accountable, and statistically trackable business events. Inside each algorithm task, orchestrate a rule chain: default filter by detection regions before alerting, and layer business scripts plus industry plugins for people counting, line-crossing, dwell timeout, area loitering, and multi-condition composite alerts—adapt to construction safety, campus security, and traffic control without repeatedly tuning models. Trial-run rules with sample events before go-live to see what is blocked and whether alerts fire; saving rules on a running task takes effect immediately without stopping analysis. Perception and judgment run independently in parallel—feeds keep analyzing smoothly while business logic scales on demand; judgment results archive automatically and drive precise alerts, cutting false positives/negatives and manual review. Business users focus on rules, integrators plug in industry capabilities, and the platform handles distribution, execution, and scale—from "being able to see" to "judge clearly, control effectively, and put it to use"</li>
  <li><strong>Multi-Central-Node × Multi-Worker-Node Federated Cluster</strong>: Designed for cross-region, multi-datacenter, and cloud-edge collaborative deployments, the platform adopts an "N central nodes + N worker nodes" federated architecture—central nodes provide unified orchestration while worker nodes carry compute and media execution, scaling horizontally. Each central node manages its domain worker nodes, supporting remote distribution and one-click deployment of streaming, AV transcoding, video analytics, model inference, and training capabilities; multiple central nodes can interconnect and synchronize; the cluster swimlane view intuitively presents "central—worker" topology and resource levels. Algorithm tasks, auto-labeling pipelines, and stream relay workloads are intelligently scheduled by node role and GPU capability—enabling massive stream ingestion, high-concurrency inference, and distributed training to run together in one cluster, truly delivering "onboard easily, schedule clearly, scale openly, govern completely"</li>
  <li><strong>SENTINEL Cluster-Node Sentinel</strong>: Built for federated scale-out and cross-datacenter compute pools—solves the delivery pain of “the machine joined, but nobody knows if it can take work.” Continuously reveals each node’s readiness and schedulable capacity by business function, so jobs land only on truly ready machines; can request environment fill-in when gaps appear, and supports offline onboarding for air-gapped sites—so the cluster truly “onboards cleanly, recognizes clearly, dispatches accurately, and boards fewer servers”</li>

  <li><strong>SAM Zero-Start Auto-Labeling Orchestration Pipeline</strong>: Built for cold-start scenarios with no annotated samples and no usable detection model, the platform integrates SAM open-vocabulary segmentation to deliver a one-click, unattended labeling pipeline. Per strategy, the system automatically chains camera frame extraction, SAM text-prompt bootstrap labeling, YOLO fine-tuning once thresholds are met, production-phase YOLO high-speed inference with intelligent SAM fallback for missed detections, periodic iterative training, and automatic dataset packaging and export—closing the full "capture-annotate-train-export" loop. Supports pause/resume and elastic scheduling on local or cluster compute queues. With visual strategy configuration and run logs, users can grow a custom detection capability from zero samples and zero models, making "define categories in words, watch the model take shape" the default path for dataset building</li>
  <li><strong>Ten-Thousand-Node Elastic Compute Cluster & Horizontal Scaling Pool</strong>: Built for hyperscale AI and video workloads, the platform provides a cloud-edge-end distributed compute foundation that unifies algorithm tasks, stream relay, algorithm services, model training, and inference under one horizontal load-balancing and elastic scaling fabric. New servers join the fleet with one-click onboarding and immediately become schedulable compute units—the scheduling hub automatically dispatches tasks and balances load based on resource levels and business pressure, enabling linear scaling from hundreds to tens of thousands of camera streams and from a single machine to ten-thousand-node clusters without redeployment or manual tuning. Massive stream ingestion, high-concurrency inference, and distributed training run together in a shared compute pool—truly delivering "scale on demand, run reliably, govern with confidence"</li>
  <li><strong>Distributed Storage Driver (Compute + Storage Dual-Cluster Decoupling)</strong>: Moving beyond the legacy pattern of per-node local directory mounts, hard-coded paths, and config rewrites on every scale-out, the platform replaces raw local-directory drivers with a <strong>cluster event-driven</strong> storage fabric—Export readiness, client mount state, primary/standby failover, and multi-cluster bridge links are sensed and propagated as events, so snapshots, recordings, alert evidence, and model assets flow into a distributed NFS cluster without business layers tracking mount paths. Compute and storage form <strong>two independently scalable domains</strong>: the compute side fully embraces the <strong>C++ RUNTIME</strong> high-speed execution pipeline, while the storage side builds an NFS cluster pool that scales out horizontally without bound—compute and storage grow on their own watermarks, not locked together. With cluster swimlanes, topology views, and multi-cluster bridge sync, new nodes join the storage domain with one-click onboarding, so "compute scales" and "storage scales" advance in parallel under massive stream ingestion—truly delivering "decoupled compute and storage, independent scale-out, event-driven coordination, unified governance, limitless expansion"</li>
  <li><strong>Tianditu Spatial Visualization & Map-Based Analysis</strong>: Integrated with China's national Tianditu map service, the platform brings cameras, alerts, and person/vehicle recognition onto a single map—upgrading surveillance from "watching feeds" to "seeing the big picture." Both the streaming media and alert modules offer a "Map Distribution" view with a device directory tree for regional focus, giving instant visibility into checkpoint layout and online status. Map click-to-pin, location search, and batch coordinate import help GB channels, NVR channels, and direct-connect cameras get mapped quickly so every feed has clear spatial context. Alerts are automatically placed on the map via linked camera coordinates; filter by time, event type, task, and business tags, then open snapshots and recordings in one click—helping operators move fast from "where did it happen" to action. Combined with face and plate libraries, hits across multiple sites can be woven into spatial trails—<strong>trace by person</strong> to reconstruct movement and presence within a monitored area; <strong>trace by vehicle</strong> to link passing records and pinpoint routes and stop zones for find-person/find-vehicle, patrol deployment, and post-incident review. Mobile devices also support track playback to replay patrol and travel paths on a timeline. Switch freely between vector and satellite basemaps with auto-fit view, so managers use the map as the anchor to spot anomalies, lock onto targets, and coordinate response faster</li>
  <li><strong>Qwen / DeepSeek Multi-GPU Deployment</strong>: Supports deploying Qwen, DeepSeek, and other large language models across multiple GPUs in parallel. GPU resources can be scheduled flexibly at the cluster level, enabling elastic scaling and load balancing of model instances to deliver stable inference under high concurrency and long-context workloads</li>
  <li><strong>Vision Large Model Intelligent Understanding</strong>: Integrated with QwenVL3 vision large model, supports deep visual reasoning and semantic understanding of real-time video frames, enabling intelligent analysis and scene comprehension of frame content, providing richer visual cognitive capabilities, achieving a leap from pixel-level perception to semantic-level understanding</li>
  <li><strong>Real-Time Camera Feed AI Analysis</strong>: For RTSP/RTMP real-time video streams, provides full-chain analysis from stream pull, frame extraction, model inference, structured output, and alert linkage—converting frame changes into searchable, analyzable structured detection events with millisecond response. Viewing and algorithm chains operate independently, balancing preview clarity with high-concurrency throughput. Analysis results seamlessly connect with detection regions, defense time periods, face/plate recognition, and orchestrable post-processing rules, upgrading the traditional "human staring at screens, reviewing after the fact" duty model to "machines monitor 24/7, anomalies pushed in seconds, evidence auto-archived", turning real-time video from passive viewing into infrastructure for active perception and intelligent judgment</li>
  <li><strong>Intelligent Camera Patrol</strong>: Designed for monitoring scenarios with many camera streams but limited staffing, the platform provides split-screen patrol and device-directory batch patrol capabilities, performing rotational AI analysis across large-scale camera fleets under limited concurrent connections. Supports three scheduling modes—rotation, connection pool, and hybrid—automatically capturing frames at set intervals, running detection models, and linking alerts with face/plate recognition. In hybrid mode, focus streams stay permanently monitored while background streams rotate on schedule, balancing priority surveillance and full-area coverage. Patrol progress is pushed in real time, captured frames are automatically archived, and patrol sessions for hundreds of cameras can be launched in one click from split-screen views or device directories—upgrading traditional manual screen-by-screen monitoring to intelligent automated patrol with "fewer connections, broader coverage, faster discovery"</li>
  <li><strong>Cloud-Edge-Device Integrated Algorithm Alert Monitoring Dashboard</strong>: Provides a unified cloud-edge-device integrated algorithm alert monitoring dashboard that displays key information in real-time, including device status, algorithm task operations, alarm event statistics, and video stream analysis results. Supports multi-dimensional data visualization, achieving unified monitoring and management of cloud, edge, and device layers, providing decision-makers with a global perspective intelligent monitoring command center</li>
  <li><strong>Face Recognition and Face Library Management</strong>: Supports flexibly enabling face recognition in camera tasks. Provides face library and facial feature management with create/query/update/delete capabilities for face samples and feature vectors, as well as high-performance vector retrieval. Supports efficient face comparison and identity retrieval on captured frames, while fully recording match results, snapshots, camera location information, and device context for personnel trajectory tracing, security forensics, and multidimensional statistical analysis.</li>
  <li><strong>License Plate Recognition and Plate Library Management</strong>: Enable license plate recognition in monitoring tasks with one click. Automatically reads plate information from passing vehicles and compares against your own plate libraries in real time. Flexibly maintain whitelists, blacklists, and business tags; trigger instant alerts when vehicles match rules—supporting access control at entrances and exits, targeted vehicle watchlists, and visitor vs. registered vehicle management. Automatically registers newly seen plates and keeps complete capture and match records for post-incident lookups, trace verification, and evidence retention. Recognition runs in parallel with existing video analytics without affecting monitoring and alert stability or real-time performance</li>
  <li><strong>Device Detection Region Drawing</strong>: Provides a visual device detection region drawing tool that supports drawing rectangular and polygonal detection regions on device snapshot images, supports flexible association configuration between regions and algorithm models, supports visual management, editing, and deletion of regions, supports keyboard shortcuts to improve drawing efficiency, enabling precise region detection configuration and providing accurate detection range definitions for algorithm tasks</li>
  <li><strong>Intelligent Linked Alert Mechanism</strong>: Supports a triple-link mechanism between detection regions, defense time periods, and event alerts. The system intelligently determines whether a detected event simultaneously meets the specified detection region range, falls within the defense time period, and matches the alert event type. Alerts are only triggered when all three conditions are met, achieving precise spatiotemporal condition filtering, significantly reducing false positive rates, and improving the accuracy and practicality of the alert system</li>
  <li><strong>Alert Work Orders (AI Alert Responsibility Closed Loop)</strong>: Makes "AI raises an alert" truly land as "someone is responsible, a workflow follows up, and the outcome is traceable." Once an alert is persisted, <strong>routing rules</strong> match it automatically (combining alert object / event / task / device / edge node conditions); a hit immediately generates an <strong>alert work order</strong> and starts a handling process—no manual dispatching, responsibility goes straight to a person. Work orders run on the platform's built-in <strong>process orchestration</strong> (visual flow designer: approval, countersign, copy, conditional branches, parallel branches, timeout reminders, etc.), supporting approve / reject / return / delegate / transfer / add-signature actions with in-app and mobile notifications (deep links straight to the approval detail). Each alert's handling status, current assignee, and elapsed time stay fully recorded, forming a complete "alert → work order → handling → review" loop; existing alerts can also be manually promoted to work orders as a fallback so none are missed</li>
  <li><strong>Large-Scale Camera Management</strong>: Supports access to hundreds of cameras, providing end-to-end services including collection, annotation, training, inference, export, analysis, alerting, recording, storage, and deployment</li>
  <li><strong>Algorithm Task Management</strong>: Supports creation and management of real-time, snapshot, and patrol algorithm tasks; each task can flexibly bind frame extractors and sorters for precise video frame extraction and result sorting
    <ul style="margin: 5px 0; padding-left: 20px;">
      <li><strong>Real-Time Algorithm Tasks</strong>: Real-time video analysis with RTSP/RTMP processing; default backend <code>executor=cpp</code> (starts <strong>RUNTIME</strong>, default-pushes boxed AI streams and returns alerts/heartbeats), optional <code>python</code> compatibility path</li>
      <li><strong>Snapshot Algorithm Tasks</strong>: Captured-image analysis; default can also use <code>executor=cpp</code> (RUNTIME SnapScheduler / Cron)</li>
      <li><strong>Patrol Algorithm Tasks</strong>: Multi-stream rotation and connection-pool scheduling; default can also use <code>executor=cpp</code> (RUNTIME PatrolScheduler) for “fewer connections, wider coverage”</li>
    </ul>
  </li>
  <li><strong>Dataset Annotation and Multi-Format Dataset Management</strong>: Provides a visual image annotation workspace supporting rectangle and polygon labeling, category management, and progress tracking; fully supports flexible import and export of mainstream dataset formats including YOLO, COCO, and ImageFolder, with cloud platform dataset integration enabling one-click import and synchronized export of cloud-hosted datasets—seamlessly connecting data collection, annotation, training, and deployment across the full pipeline</li>
  <li><strong>Multi-GPU Training, Checkpoint Resume, and Node-Side Deployment</strong>: Breaks through the training bottlenecks of “GPUs available but unused, tasks hard to control, and progress lost on interruption” by systematically connecting multi-GPU utilization, controllable task scheduling, and node-side deployment—so on-site GPUs are truly usable and training jobs are truly manageable. The platform automatically discovers and schedules all server GPUs; users can select single- or multi-GPU on the training page instead of being limited to “only one card visible.” It supports common dataset formats and directory layouts, large local dataset uploads, and keeps original data after failed runs for quick retry—greatly reducing data-prep and rework costs. Training progress is fully visible, and jobs can be stopped and resumed—avoiding lost results after interruption or “stop clicked but still spinning in the background.” Local and remote training schedulers also roll back promptly on failure with clear feedback. Front-end GPU selection, resume training, and stop-state display are improved in parallel, and issues such as false failure on model publish, custom preview images being overwritten, models not found by name/version, and dataset sync timeouts/conflicts are fixed—making the train–publish–use loop smoother and more reliable</li>
  <li><strong>Stream Forwarding</strong>: View live camera feeds without enabling AI; batch push and auto NVR channel tasks work out of the box. Default <strong>RUNTIME</strong> high-performance path keeps multi-channel raw video cheaper on wall—“fill the wall first, AI on critical channels”; special sites can switch to Python/FFmpeg compatibility mode</li>
  <li><strong>GPU Discovery, Load-Aware Allocation, and Multi-GPU Collaboration</strong>: The platform provides GPU resource discovery and intelligent scheduling: it detects the number of available GPUs and dynamically assigns video encode/decode and algorithm inference work across cards according to per-GPU load, running tasks in parallel where appropriate to raise multi-stream throughput and utilization while keeping the pipeline stable—coordinating frame processing and model inference in multi-GPU deployments</li>
  <li><strong>Smart Transport Selection and Resilient Stream Pull</strong>: On RTSP and similar pull paths, the system can automatically select appropriate transport modes based on scenario to balance latency and stability. When consecutive frames indicate gray screen, decode errors, or stream stall, automatic reconnect and link recovery run to limit prolonged artifacts or frozen video</li>
  <li><strong>Dual Pathways for Watching and Judgment</strong>: Split “raw video on wall / split view” from “algorithm results”—duty side prioritizes clarity and smoothness; judgment side outputs boxed results independently, so neither starves the other. The same camera can keep both live and analyzed views, making shift switches natural and channel scale-out no longer a choice between “see clearly” and “analyze enough”</li>
  <li><strong>Model Service Cluster Inference</strong>: Supports distributed model inference service clusters, achieving intelligent load balancing, automatic failover, and high availability guarantees, significantly improving inference throughput and system stability</li>
  <li><strong>Defense Time Period Management</strong>: Supports two defense strategies: full defense mode and half defense mode, allowing flexible configuration of defense rules for different time periods, achieving precise time-based intelligent monitoring and alerting</li>
  <li><strong>OCR and Speech Recognition</strong>: Provides high-precision text recognition and speech-to-text capabilities, supporting multi-language recognition</li>
  <li><strong>Multimodal Vision Large Models</strong>: Supports various vision tasks including object recognition and text recognition, providing powerful image understanding and scene analysis capabilities</li>
  <li><strong>LLM Large Language Models</strong>: Supports intelligent analysis and understanding of multiple input formats including RTSP streams, video, images, audio, and text, achieving multimodal content understanding</li>
  <li><strong>Model Deployment and Version Management</strong>: Supports rapid deployment and version management of AI models, enabling one-click model deployment, version rollback, and gray release</li>
  <li><strong>Multi-Instance Management</strong>: Supports concurrent operation and resource scheduling of multiple model instances, improving system utilization and resource efficiency</li>
  <li><strong>Camera Snapshot</strong>: Supports real-time camera snapshot functionality with configurable snapshot rules and trigger conditions, achieving intelligent snapshot capture and event recording</li>
  <li><strong>Snapshot Storage Space Management</strong>: Provides storage space management for snapshot images with quota and cleanup policy support, ensuring rational utilization of storage resources</li>
  <li><strong>Video Storage Space Management</strong>: Provides storage space management for video files with automatic cleanup and archiving, achieving intelligent storage resource management</li>
  <li><strong>Snapshot Image Management</strong>: Supports full lifecycle management of snapshot images including viewing, searching, downloading, and deletion, providing convenient image management functionality</li>
  <li><strong>Device Directory Management</strong>: Provides hierarchical device directory management with device grouping, multi-level management, and permission control, achieving organized and fine-grained device management</li>
  <li><strong>Alarm Recording</strong>: Supports automatic recording triggered by alarm events. When abnormal events are detected, relevant video clips are automatically recorded, providing a complete alarm evidence chain. Supports viewing, downloading, and management of alarm recordings</li>
  <li><strong>Alarm Events</strong>: Provides comprehensive alarm event management functionality, supporting real-time alarm event push, historical query, statistical analysis, event processing, and status tracking, achieving full lifecycle management of alarms</li>
  <li><strong>Video Playback</strong>: Supports fast retrieval and playback of historical recordings, providing convenient operations such as timeline positioning, variable speed playback, and keyframe jumping. Supports synchronized playback of multiple video streams, meeting event backtracking and analysis needs</li>
  <li><strong>Alert review and AI analysis of gallery images</strong> — With scheduled snapshots from an edge device, operators can review images by camera and time to see where a person came from or where a vehicle went after an alert. They can export key images as evidence. To investigate a possible missed alert, operators can filter gallery images by device and time range and run AI analysis in batches, reducing manual review.</li>
</ul>

#### 🌐 IoT Capabilities

<p style="font-size: 14px; line-height: 1.8; color: #444; margin: 12px 0 8px 0;">
Many projects reduce IoT to a "device ledger + message relay"—devices connect but cannot be governed; data reports but cannot drive action; alerts fire but the site stays invisible; you have data but cannot build screens or align with process flows. EasyAIoT positions IoT as the <strong>execution nerve</strong> in a <strong>sense—understand—decide—act</strong> closed loop: sensors and actuators provide "numbers," cameras and AI provide "pictures," visualization dashboards and SCADA configuration turn "numbers" into commandable situational awareness, and rules plus device shadows weave both into operable business actions—so the platform not only "sees clearly," but also "displays on screen, understands the process, governs effectively, controls precisely, and scales openly."
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Visual Management</strong>: When device metrics, alerts, and business KPIs stay trapped in lists and message payloads, leadership cannot see the full picture, duty staff cannot read the situation, and reports still need separate PPTs—data value stalls at "collected but not displayed." The platform consolidates visualization projects, template center, asset library, data sources, and service deployment into one capability: drag IoT data into operational dashboards for campus situational awareness, production-line KPIs, equipment operations, and more—draft, refine, publish, and deploy—upgrading IoT from "data in the back office" to "screens in the front office," without bolting on a separate dashboard tool for command and display</li>
  <li><strong>Visualization Project Full Lifecycle</strong>: When dashboard projects live on personal PCs and temporary links, handoffs get messy, versions get lost, and go-live becomes contentious. The platform manages dashboard project creation, editing, preview, publishing, and retirement in one place—table/card views for inventory, published vs. unpublished at a glance—who is working on what, how far along, and whether it can go on the wall; project status is trackable, handoff-ready, and acceptance-ready, turning "build one screen" into a deliverable operational asset</li>
  <li><strong>Visualization Template Center</strong>: Starting every project from a blank canvas inevitably stretches delivery with design and integration. Mature templates for campus overview, factory situational awareness, equipment boards, and more can be reused—create a new project, apply a template, fine-tune—fewer blank-canvas starts for similar scenarios, faster PoC and multi-project replication with consistent metrics, turning "did it once" into "can deliver many times"</li>
  <li><strong>Visualization Assets & Data Source Governance</strong>: When icons, backgrounds, and video assets are hoarded per project and data APIs are rewritten per screen, styles clash and fields drift. The asset library centralizes reusable visual assets; data sources uniformly connect device and business APIs—the same visual style and data definitions serve multiple dashboards; change once, benefit everywhere, with less duplicate build and fewer metric disputes</li>
  <li><strong>Visualization Publishing & Service Deployment</strong>: A dashboard that cannot be deployed is wasted effort. After confirmation, projects link to service deployment and go live in command centers, duty rooms, or public display entry points—preview and production use the same project—from "edit mode" to "on-duty mode" with a clear path; acceptance and daily watch no longer rely on temporary links and verbal agreements</li>
  <li><strong>SCADA Configuration Management</strong>: Industrial and building sites fear "gauges everywhere but process unreadable"—meters, valves, and tank levels have readings, yet duty staff cannot map them to pipelines and steps, and anomalies are guessed from experience. The platform provides Web SCADA capability, binding device metrics to water-plant process overviews, production-line boards, plant network topology, electrical room monitoring, and more—edit and preview in one entry, publish for duty—so "numbers" return to "diagrams," process state is obvious at a glance, and watch shifts from flipping tables to reading process diagrams for judgment and action</li>
  <li><strong>SCADA Screen Real-Time Monitoring & Limited Control</strong>: Pure list monitoring "shows points but not the process"—slow anomaly localization, hard shift handoffs, and on-site training by senior staff only. SCADA runtime animates key metrics onto tanks, valve groups, motors, and switches; trends and status refresh on one screen; limited start/stop and reset actions can be done from the diagram when needed—newcomers learn from the diagram, shifts hand off on the same screen, and anomalies compress from "find the point" to "read the process," bringing industrial sites into daily operations that are watchable, accountable, and extensible</li>
  <li><strong>Product Model Management</strong>: The costliest part of IoT rollout is often not buying devices, but rebuilding profiles for every new device class. Products serve as templates for similar devices—create, enable/disable, search, and switch between table/card views; configure application scenarios, vendor, and model once—then scale by reusing the product template instead of filling each unit from scratch. Define once, reuse many times, and turn linear access cost into a reusable asset</li>
  <li><strong>Multi-Type Product Modeling</strong>: When direct terminals, edge gateways, gateway sub-devices, and video devices coexist, forcing one access path mixes topology and breaks protocols. Model four forms separately—direct-connected, gateway, gateway sub-device, and video—so edge aggregation, direct terminals, and video devices each follow their own path. Topology stays clean, protocols stay correct, and large-scale onboarding starts from the right product skeleton</li>
  <li><strong>Product Access Protocol & Auth Configuration</strong>: Agreeing protocol and auth per device is a classic source of integration rework. Finalize access protocol (MQTT / TCP / HTTP / Modbus-TCP / Modbus-RTU / OPC UA), data format, authentication, and encryption/decryption at the product level; child devices inherit the same rules—no more per-device auth or payload negotiations. Access norms shift from “oral tradition” to an inheritable product-level contract</li>
  <li><strong>Modbus-TCP industrial Ethernet access</strong>: For meters, PLCs, VFDs and other Ethernet-side industrial devices, built-in Modbus-TCP master acquisition—configure access parameters and measurement points at product/device level to go live; polled reads flow into device shadow and online status; register writes and property downlink are connected, so industrial points share the same closed loop as IoT thing models, rule engine and alarms—no separate SCADA/acquisition tool required.</li>
  <li><strong>Modbus-RTU serial field access</strong>: Many field instruments remain on RS-485; TCP-gateway-only paths double cost and failure points. Platform supports Modbus-RTU serial master acquisition, works with virtual and real serial ports—bus-side devices enter unified management and uplink/downlink control, filling the gap where Ethernet cannot reach and serial was unmanaged.</li>
  <li><strong>OPC UA industrial interconnect access</strong>: For modern industrial control and upper-system interconnect, OPC UA client access—configure node address, namespace and point mapping for subscribe/read/write; complex device models map to platform thing-model properties; uplink acquisition and downlink write points seamlessly connect to device shadow, rule chains and message push—bringing OPC UA field assets into an AIoT ops system that can “see, control, and link”.</li>
  <li><strong>EDGE C# edge collection runtime</strong>: An independently deployable edge collection module for industrial sites—C# pluggable collectors for Modbus RTU, Modbus TCP, OPC UA, and more; local scheduled acquisition and config-driven parsing; MQTT integration with DEVICE/<strong>iot-sink</strong> on the cloud platform. It maps to the GATEWAY role in device management (not a separate device UI): on-site aggregation, cloud-side governance; gateway/sub-device property uplink-downlink and config push are covered; topology and sub-device event/service passthrough are still evolving. Packagable for x86_64 / ARM64 Linux industrial PCs and edge gateways—"accurate on site, governed in the cloud" cloud-edge closed loop</li>
  <li><strong>Thing Model Property Definition</strong>: If dashboards, rules, and alerts each invent their own metric names, they will never understand each other. Define reportable/readable-writable properties first, with standard templates and custom ones; edit as draft, publish to take effect—dashboards, rules, and alerts then share one field set. “What can be observed” has unified semantics, and inconsistent metric-name rework is cut at the root</li>
  <li><strong>Thing Model Service Definition</strong>: Writing a one-off API for every remote start/stop or reset fragments the control plane. Define callable services with input/output parameters as a contract; edit as draft, publish to take effect—“what can be done remotely” is invoked by filling contract parameters, without stacking one-off control APIs. Control becomes reusable and auditable</li>
  <li><strong>Thing Model Event Definition</strong>: Without agreeing upfront on which business events devices report, alert wording will conflict over time. Define event types first; after draft publish they take effect uniformly—event logs and rule triggers share the same semantics. “What can happen” has one vocabulary, and alerts no longer speak past each other</li>
  <li><strong>Thing Model Publish Control</strong>: Pushing model changes straight to online devices can hit an entire fleet with one misoperation. Changes land as drafts first; only confirm-and-publish pushes them to the device side—unverified edits never strike live field devices, and misoperation risk drops sharply</li>
  <li><strong>Protocol Script Adaptation</strong>: The hardest part on site is rarely standard MQTT—it is private multi-vendor payloads and black-box devices that only local tools can debug. Standard messages work out of the box; for private protocols, write uplink/downlink encode-decode scripts with templates, validation, instant debug, and save-to-hot-reload—integration shifts from “change firmware and wait on the vendor” to “configure a script and hot-apply.” Legacy multi-vendor devices join a unified thing model without firmware changes</li>
  <li><strong>Product Access Guide</strong>: If newcomers depend entirely on on-site expert walkthroughs, delivery pace is capped by people. Product details include built-in integration parameters, auth, message samples, and acceptance notes—follow the page to accept a device. Each product ships with a standard integration playbook, less reliance on oral expertise, and faster, steadier PoC and acceptance</li>
  <li><strong>Product-Linked Device Overview</strong>: Ops and acceptance often argue over “how many devices does this batch cover, and what’s the online rate?” Open a product to see its device list and online status—coverage and online rate at a glance, with clear ownership boundaries between ops and acceptance</li>
  <li><strong>Device Profile Management</strong>: Devices scattered across spreadsheets, chat logs, and field memory make inventory and handoff chaotic. Full CRUD, search by product/identifier/online status, and table/card views turn scattered terminals into a searchable ledger—inventory, handoff, and expansion all enter through one door</li>
  <li><strong>Device Online & Activation Status</strong>: Problem devices buried in “all devices” force blind hunting on duty. Lists and details surface connection status, activation status, activation time, and last online time—offline and inactive units float up first, so ops energy hits truly abnormal devices</li>
  <li><strong>Register Devices by Product</strong>: Re-picking protocol and re-filling auth for every new unit is the biggest friction in scale-out. Bind the product on create to inherit protocol and scenario—registration attaches the right template; scale by cloning the product, with far less repeated protocol/auth work</li>
  <li><strong>Industrial Collection Access Config</strong>: If meters and sensors still need a separate collection tool, the site ends up running dual systems. When registering industrial collection devices, configure host, metrics, and collection interval in the same step—field points are filed once, no switch to another SCADA/collection tool; industrial collection and platform onboarding complete together</li>
  <li><strong>Device Basic Profile</strong>: If replacement, accountability, and reconciliation rely on verbal “who is this,” the responsibility chain breaks. Persist name, identifier, SN, product, version, IP, and other one-device-one-record fields—open the profile to confirm identity, with less verbal chasing and on-site digging</li>
  <li><strong>Device Access Guide</strong>: If field integration still means hunting thick docs and asking experts, go-live stretches endlessly. Per device type: recommended commands, integration parameters, auth, messages, and acceptance notes; copy commands after parameter edits—integration becomes copy-command acceptance, and go-live/PoC pace tightens</li>
  <li><strong>Real-Time Running Status</strong>: If operators must log into devices and parse raw payloads every time to judge metrics, duty cost stays high. Spread current property live values by thing model, with table/card views and refresh—judge key metrics at a glance without logging into devices or reading raw messages</li>
  <li><strong>Sensor Float Data Prediction</strong>: If key metrics can only be reviewed after the fact on historical curves, anomalies often stay invisible until they have already crossed the line. The platform forecasts trends for sensor float properties, turning past readings into forward-looking trajectories—ops upgrades from “looking at numbers after the fact” to “seeing ahead,” buying time to act</li>
  <li><strong>Running-Status Property Thresholds</strong>: If health boundaries live only in code or oral agreements, every new model or scenario means rework. Configure upper/lower thresholds for running-status properties by thing model—boundaries become definable, reusable, and fine-grained, turning each device’s “normal range” into a governable asset instead of scattered tribal knowledge</li>
  <li><strong>Threshold Alarms & Threshold Rules</strong>: Thresholds are decoration if crossings go unnoticed or cannot be linked. Out-of-bound metrics trigger alerts automatically and can drive rule-based actions—“know when crossed, manage when known,” closing health boundaries into an operable loop</li>
  <li><strong>Central-Device Associated Sub-Device One-Screen Control</strong>: If subordinate health must be checked device by device, inspection and incident response always lag. From the central-device view, survey associated sub-device running status on one screen—no device-by-device switching, faster field inspection and anomaly localization, so the device side truly closes the loop of “see the numbers, govern the bounds, raise the alerts, and grasp the whole picture”</li>
  <li><strong>Device Shadow Comparison</strong>: Classic troubleshooting pain is not knowing whether “desired” matches “actual.” View reported state, desired state, and diffs side by side, with full JSON retained—troubleshooting shifts from guessing to comparing, and consistency is obvious at a glance</li>
  <li><strong>Desired Property Push</strong>: Driving to site just to change one parameter is classic scale-out waste. Batch-edit desired values for writable properties and push in one click; track processing/success/failure—remote tuning has receipts, no truck roll for a parameter change, fewer wasted trips</li>
  <li><strong>Thing Model Service Invocation</strong>: If start/stop or reset cannot confirm execution after issue, disposal falls back to verbal accounting. Fill parameters for published services and invoke; track command receipts—actions confirm whether they executed, disposal is auditable, and “we said we controlled it” upgrades to a closed loop with receipts</li>
  <li><strong>Offline Command Queue</strong>: Commands dropped during weak network or brief offline must be redone later. While offline, commands still write to desired shadow and are pulled or received after reconnect per protocol—control intent survives jitter, catch-up on return, fewer repeated operations</li>
  <li><strong>Sub-Device Gateway Proxy Control</strong>: Requiring every edge terminal to connect directly to the platform explodes access complexity and certificate cost. Sub-devices are controlled via their parent gateway—edge terminals can be remoted without direct platform links, lowering terminal access complexity and making the gateway a truly operable aggregation plane</li>
  <li><strong>Linked Cameras</strong>: Sensor alerts without a live view leave operators “hearing numbers and guessing the scene.” IoT devices can bind cameras from the device catalog, mapping telemetry points to video locations—when something goes wrong, you know which stream to open, upgrading “report a number” to “find the picture”</li>
  <li><strong>Split-Screen Monitoring & AI Linkage</strong>: This is EasyAIoT’s key difference from pure IoT platforms—pure IoT “sees numbers but not the site,” pure video “sees the site but cannot control devices.” In function invocation, switch 1/4/9 split-screen preview of linked cameras and enable AI analysis—tune parameters and issue commands while watching the site. “Numbers” and “pictures” are verified and handled on one screen, with fewer system switches and missed judgments—true AI + IoT fusion value</li>
  <li><strong>Event Logs</strong>: Alert pop-ups vanish in a flash; postmortems then rely on memory and argument. Aggregate info/warning/error events from devices; filter by type, name, and time—reviews read the raw event stream, answering “what happened on site” with evidence, not just instantaneous pop-ups</li>
  <li><strong>Command Logs</strong>: Integration troubleshooting fears both sides claiming opposite facts: did the command reach the device, and did it accept it? Track processing/success/failure for property sets and service calls—end verbal blame games; the command path is checkable and accountable</li>
  <li><strong>Device Logs</strong>: If locating firmware or business faults still means logging into devices for local files, field network and permission walls kill efficiency. Aggregate multi-level device-side logs to the cloud with keyword and time search—locate anomalies in the cloud without logging into devices for local logs</li>
  <li><strong>Gateway Sub-Device Binding</strong>: Industrial and building sites often hang dozens or hundreds of sub-devices under one gateway; if topology lives only in oral memory, expansion and fault isolation fail. Gateways can batch bind/unbind sub-devices—who hangs under whom is clear, and ownership stays sharp when expanding, replacing gateways, or isolating faults</li>
  <li><strong>Topic Capability Inventory</strong>: If R&D and integration each hold a different channel contract, integration rework is guaranteed. Per device, list uplink/downlink channel docs for config, shadow, properties, services, events, OTA, clock sync, and more—integrate against one shared catalog, with fewer reworks from mismatched channel agreements</li>
  <li><strong>OTA Package Management</strong>: If patches and firmware rely on USB-stick copying device by device, scale-out upgrades are nearly impossible. Centrally upload and archive software/firmware packages with version, download, edit, delete, and dual views—patches and firmware live in one reusable place, no per-device media copying; firmware becomes a manageable delivery asset</li>
  <li><strong>OTA Upgrade Strategy</strong>: Missed upgrades leave security holes; chaotic upgrades create compatibility risk—the classic scale-out dilemma. Mark critical versions and choose forced/non-forced modes—urgent fixes can be pushed through, routine versions stay orderly, and both miss-upgrade and chaos risks stay controlled</li>
  <li><strong>Rule Chain Management</strong>: Business linkage rules scattered everywhere and impossible to toggle centrally breed false triggers and idle chains. Create, enable/disable, and batch-delete rules with list/card management—linkage chains switch centrally, idle rules turn off anytime, and false triggers drop</li>
  <li><strong>Visual Rule Chain Orchestration</strong>: Field business changes daily—thresholds to tune, linkages to add—if every change waits on custom code, response is always half a beat late. On a chain canvas, link data flow, conditions, and downstream actions by intent—scenario changes land by drag-and-drop, no waiting on a sprint. “What happens after device data arrives” is configured by business users</li>
  <li><strong>Rule Import/Export</strong>: If mature rules cannot travel, every project rewrites from scratch. Import/export rules across environments and projects—mature rules become copyable delivery assets</li>
  <li><strong>Message Configuration</strong>: If swapping notification channels or accounts still requires business-code changes, ops stays blocked by developers. Centrally maintain notification channels and base message settings—swap channels or accounts by config only, without touching business code</li>
  <li><strong>Message Templates</strong>: Ad-hoc alert wording is error-prone and hard to unify. Maintain templates for email, SMS, Enterprise WeChat, DingTalk, Feishu, Webhook, and more—copy once, reuse everywhere; unified alert wording, fewer temporary composition mistakes</li>
  <li><strong>Message Push</strong>: Even perfect detection and complete device events are worthless if stuck inside the system waiting for someone to open it. Create push tasks by channel; test first, then start—alerts and business events land in owners’ daily work tools, not trapped in the system</li>
  <li><strong>Push History</strong>: Without records of whether notices were sent or delivered, audit and optimization are guesswork. Review push records by channel—sent or not, delivered or not, with evidence for audit and reach-strategy improvement</li>
  <li><strong>Notification Users & Groups</strong>: All-hands critical alerts cause fatigue; missing the right people causes misses. Maintain notification users and groups for precise reach by role/shift—the right people get them, all-hands spam fatigue drops, and sense—judge—notify—act finally closes to the person</li>
  <li><strong>TRANSFORM Multidirectional Business Flow</strong>: If platform-side alerts, device events, and business results stay trapped inside EasyAIoT, integrating MES / ERP / CRM / WMS still means per-project custom APIs—delivery cycles and rework costs explode. TRANSFORM turns “who to send to, by which rules, how fields map, and whether it arrived” into configurable capability: destinations, forwarding rules, and mapping templates are set once and reused; delivery is monitorable and reviewable—multi-system integration shifts from “custom API per partner” to “wire by contract, accept by trail,” so platform data truly enters the customer’s existing business loop</li>
</ul>

#### 📱 Mobile APP

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Multi-Channel Access</strong>: Available on phones, mini programs, and apps—ops and management are no longer tied to a desk; handle issues on-site in real time</li>
  <li><strong>Capability Parity</strong>: Mobile matches the PC admin console feature-for-feature; switch devices without losing control</li>
  <li><strong>Device Management</strong>: Unified management across access methods; browse channels at a glance and tap for live view—stay informed during field inspections</li>
  <li><strong>Stream Forwarding</strong>: Create and stop forwarding anytime; see node and channel status; multi-channel raw video can go on screen efficiently—even while away from the desk</li>
  <li><strong>Algorithm Tasks</strong>: Start and stop real-time and snapshot tasks on the go; track detection results without waiting to get back to the office</li>
  <li><strong>Alert Center</strong>: Search alerts instantly; tap to view snapshots and recordings—verify and follow up while on mobile duty</li>
  <li><strong>Model Management</strong>: Deployment status at a glance; always know what's live</li>
  <li><strong>Model Inference</strong>: Upload an image on-site and get results immediately—spot checks without returning to PC</li>
  <li><strong>Model Training</strong>: Monitor training progress anytime; stop remotely when needed to avoid wasted compute</li>
  <li><strong>Personal Center</strong>: Account, tenant, and app preferences in one place—convenient across devices</li>
  <li><strong>Smooth Viewing</strong>: Live feeds and alarm recordings play smoothly on mobile—low latency, no stutter, uncompromised duty experience</li>
  <li><strong>Stay Connected</strong>: Sessions stay active with less re-login—bringing cloud-edge-device intelligent control to phones and mini programs</li>
</ul>

#### 💻 IDEA Cloud IDE

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Develop in the browser</strong>: VS Code–style online IDE on code-server; clones the full EasyAIoT repo by default—contributors can edit, run module-level checks, and open PRs without setting up a local toolchain first</li>
  <li><strong>Standalone portal and multi-user</strong>: Ops console on <code>:9300</code>, decoupled from the WEB admin; one Docker workspace per person; port pool 13338–13437 for concurrent users; console floating ball jumps to the portal</li>
  <li><strong>Six-language toolchain aligned with the host</strong>: Preinstalled <strong>JDK 21</strong>, Node 22, Python, Go, CMake/C++, and .NET 8—covers reading, light edits, and module-level checks for WEB / DEVICE / AI / RUNTIME / EDGE</li>
  <li><strong>AI co-creation</strong>: GitHub Copilot preinstalled (sign in with your own GitHub account; the platform never holds keys); without a Copilot subscription, bring your own OpenAI-compatible API key via Continue; toolbar opens HARNESS AI Assistant in a split pane—drag files to auto <code>@</code>-mention while you edit</li>
  <li><strong>Local publish</strong>: Suggests modules from workspace diffs, one-click build and replace running containers on the host—refresh to verify, shortening the edit-to-see loop</li>
  <li><strong>OAuth and idle reclaim</strong>: Gitee / GitHub login (can be required), one account per workspace; idle auto-stop after 8 hours by default; heartbeat and opening the IDE refresh activity so compute is not left spinning</li>
  <li><strong>Contribution loop</strong>: Bind your fork → branch → edit → push to the fork → open a PR to upstream</li>
</ul>

### 🔌 LLM Unified Gateway — One Protocol, Every Major LLM Vendor

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
The platform converges every major LLM vendor onto a single OpenAI-compatible protocol (<code>/v1/chat/completions</code>). Only one model is active at a time — all in-page AI capabilities (image/video understanding, auto labeling, chat) switch to it instantly. Adding a vendor is zero-code: just one entry in the template registry. Preset template data is seeded automatically on first deployment (placeholder keys <code>sk-placeholder-*</code>, inactive); fill in a real API key in the editor and enable it — the UI guides you through the whole flow.
</p>

| Vendor | Template Key | Model IDs (suggestions) | Notes |
| :-- | :-- | :-- | :-- |
| DeepSeek | `deepseek` | deepseek-v4-flash, deepseek-v4-pro, deepseek-v4-flash-vision-exp | 1M context; official API |
| Alibaba Cloud Bailian | `dashscope` | qwen3.8-max, qwen3.7-max/plus/flash, qwen3.6-plus/flash, qwen3.5-plus/flash, qwen3.5-omni-plus/flash, qwen3-vl-plus/flash, qwen-vl-max | OpenAI-compatible mode endpoint |
| Zhipu GLM | `zhipu` | glm-5.3, glm-5.2, glm-5.1, glm-5-turbo, glm-5, glm-4.7, glm-4.7-flash, glm-4.5-flash, glm-4-plus/flash/air, glm-4v-plus/flash, glm-ocr | v4 endpoint |
| OpenAI | `openai` | gpt-5.6-sol, gpt-5.6, gpt-5.6-sol-pro, gpt-5.6-terra, gpt-5.6-luna, gpt-5.5, gpt-5.4-mini, gpt-4.1-mini | max_completion_tokens auto-compat |
| Kimi (Moonshot) | `kimi` | kimi-k2.6, kimi-k2.7-code | K2 forces temperature=1 |
| Claude (Anthropic) | `claude` | claude-opus-4-7/4-6/4-5, claude-sonnet-4-6/4-5, claude-haiku-4-5 | Native Messages API — connect via an OpenAI-compatible relay/gateway |
| Anthropic Compatible | `anthropic` | — | Fill an OpenAI-compatible relay endpoint |
| Custom | `custom` | — | Any OpenAI-compatible endpoint |

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Preset template data</strong>: 6 templates (DeepSeek / Bailian / GLM / OpenAI / Kimi / Claude) are seeded on fresh deployment; activation and connectivity tests are blocked until a real API key replaces the placeholder — no dead-end 401s</li>
  <li><strong>For other services</strong>: the platform exposes the active model as an OpenAI-compatible endpoint (<code>POST /v1/chat/completions</code>, <code>GET /v1/models</code>) — any OpenAI SDK can call it with a Bearer token</li>
  <li><strong>Resilience</strong>: ordered parameter fallback (temperature → max_completion_tokens), streaming SSE, per-vendor timeouts</li>
</ul>

### 🤖 RAG Knowledge Base & AI Agents

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Built on the unified LLM gateway, the platform turns business documents into <strong>answerable knowledge assets</strong> packaged as conversational <strong>AI agents</strong> — one pipeline from knowledge curation to retrieval-backed answers to in-page and in-IDE assistants.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Documents → segments → knowledge sets</strong>: Upload TXT / Markdown / CSV / JSON / LOG files (UTF-8, up to 10 MB); each document is auto-split into Milvus vector-indexed segments — editable, individually toggleable in retrieval, and composable across documents into reusable knowledge sets</li>
  <li><strong>RAG experts (agents)</strong>: Combine multiple knowledge sets, set a role prompt and welcome message, and start chatting — answers cite <code>【Source N】</code>, refuse to fabricate when the material is insufficient, and degrade gracefully to retrieval-only mode when the model is unreachable</li>
  <li><strong>Hybrid retrieval</strong>: Milvus vector search fused with keyword/BM25-style scoring; an offline <code>local-hash</code> embedding fallback keeps the whole chain demo-able without external keys</li>
  <li><strong>AI assistant</strong>: A floating assistant answers right on business pages; the HARNESS conversational assistant lives inside the IDEA cloud IDE — drag files to auto <code>@</code>, co-create in split pane — and the same <code>easyaiot_*</code> capabilities are exposed via MCP + Cursor Skill to Cursor and other IDEs</li>
</ul>

### 🧠 LLM Post-Processing for Alerts (LLM Judgment) — From “Detected” to “Trusted”

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Traditional vision algorithms solve “seeing” but leave “believing” to people — bounding boxes for helmets, line-crossing, flames and sleep-on-duty flood the screen every day, forcing watch officers to open each alert image and re-check it manually; false alarms drown out real incidents, and real incidents are feared to be missed. EasyAIoT connects <strong>LLM semantic understanding to the alert pipeline</strong>: algorithm tasks can attach <strong>LLM post-processing rules</strong>, alerts that match a rule automatically enter a dedicated judgment queue, where a multimodal LLM inspects each scene image (or short clip) one by one and writes back a <strong>“Confirmed / False Positive” verdict with confidence and reasoning</strong> — watch officers go from “staring at every frame” to “reading conclusions”, and high-frequency false alarms are kept out of notifications.
</p>

<ul style="font-size: 14px; line-height: 1.8; color: #444; margin: 10px 0;">
  <li><strong>Dedicated async judgment queue</strong>: rule-matched alerts are delivered via Kafka and judged asynchronously — slow or flaky models never block alert persistence or the notification pipeline; a failed judgment only logs, never disrupts the main flow</li>
  <li><strong>Sampling & throttling control cost</strong>: matched alerts enter the LLM queue by a <strong>sampling rate</strong> (e.g. 10% = 1 in 10), combined with a <strong>per-task minimum judgment interval</strong> to avoid repeated calls on high-frequency events; alerts not sampled or throttled are automatically marked “Not Sampled / Rate-Limited Skipped”, decoupling LLM spend from alert volume</li>
  <li><strong>Image / video dual judgment</strong>: image judgment by default, switchable to short-clip judgment with configurable pre/post event windows and max slice duration; automatically falls back to image judgment when footage is missing</li>
  <li><strong>Gated notifications (secondary judgment)</strong>: for false-alarm-sensitive tasks, <strong>notifications are sent only after the LLM confirms the event; false positives are suppressed</strong> — turning an alert storm into precise reminders, so duty phones are not bombarded</li>
  <li><strong>Failure policy chosen per site</strong>: on model-call failure choose <code>skip</code> (leave original result) / <code>confirm</code> (let notification pass) / <code>reject</code> (suppress notification) — trade false-negative vs false-positive risk the way the site prefers</li>
  <li><strong>Bindable agents & models</strong>: judgment can mount a RAG expert (answering with knowledge-base context), or pin a specific LLM, override the judgment prompt, and force JSON structured output — vendor switching is one click away via the unified LLM gateway</li>
  <li><strong>Full verdict write-back & display</strong>: judgment status (Confirmed / False Positive / Judging / Failed / Not Sampled…), confidence, reasoning and structured attributes are all written back to the alert; WEB and APP alert lists carry status tags, filter by “Sampled / Not Sampled / per verdict”, and the judgment detail modal shows the image, verdict, reasoning and execution info in one screen</li>
</ul>

### 📦 Built-in AI Models

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
The platform is ready to use out of the box, with multiple pre-trained models built in for security monitoring, industrial sites, smart transportation, and similar scenarios. Select them directly in algorithm tasks for rapid deployment and inference—no training from scratch required to cover common vision detection needs.
</p>

| Model Name | Inference Format | Base Model | Capability |
| :-- | :--: | :--: | :-- |
| Safety Helmet Model | ONNX | YOLOv8 | Detect whether workers are wearing safety helmets |
| Sleeping on Duty Model | PyTorch | YOLOv8 | Detect sleeping on duty, leaving post, and other abnormal behaviors |
| Person Detection Model | PyTorch | YOLOv8 | General human detection for identifying and locating people in the frame |
| License Plate Model | ONNX | YOLOv8 | Recognize vehicle license plate information |
| Reflective Vest Model | PyTorch | YOLOv8 | Detect whether workers are wearing reflective vests |
| Flame Model | PyTorch | YOLOv8 | Detect open flames and fire hazards |
| Smoking Detection Model | PyTorch | YOLOv8 | Detect smoking behavior |
| Phone Call Detection Model | ONNX | YOLOv8 | Detect phone calls and mobile phone use |
| Road Waterlogging Model | ONNX | YOLOv8 | Detect road water accumulation and surface flooding |
| Face Mask Model | ONNX | YOLOv8 | Detect whether people are wearing masks correctly |
| Fall Detection Model | ONNX | YOLOv8 | Detect falls and other abnormal postures |
| Face Detection Model | ONNX | YOLOv8 | Detect face locations in the frame to support face recognition workflows |

### 💡 Technical Philosophy

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
We believe no single programming language excels at everything. EasyAIoT uses six programming languages mixed by scenario: Java for platform architecture, Python for AI algorithms and model conversion, C++ for video execution, Go for protocol gateway, TypeScript for management UI, C# for edge industrial acquisition—cloud management, algorithms, execution, protocols, UI, and on-site acquisition each in its place, forming a complete cloud-edge-device technical closed loop.
</p>

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Java excels at building stable and reliable platform architectures, but is ill-suited to network programming and AI development; Python excels at network programming and AI algorithms, but hits GIL and process-overhead bottlenecks on high-channel, low-latency frame execution; C++ excels at high-performance task execution, but is ill-suited to platform architecture and algorithm orchestration; Go excels at high-concurrency networking and protocol implementation, but is ill-suited to platform control planes and AI algorithms; TypeScript excels at complex front-end interactions and type-safe engineered UIs, but is ill-suited to high-performance backend computing and AI inference; C# excels at industrial protocol acquisition and edge runtime orchestration, with strong typing ensuring reliable point mapping and protocol parsing, <code>async/await</code> supporting concurrent multi-device polling, .NET cross-platform publishing adapting to x86/ARM industrial sites, mature industrial/SCADA ecosystem with fast integrator onboarding, but is ill-suited to cloud platform core business and AI algorithms. Six languages each play to their strengths and avoid weaknesses—challenging to implement, yet extremely easy to use.
</p>

![EasyAIoT technical architecture and language responsibilities](.image/iframe2.jpg)

<a name="architecture-data-flow"></a>

### 🔄 Module Data Flow

![Module data flow](.image/iframe3.jpg)

<a name="architecture-labeling"></a>

### 🤖 Zero-Shot Labeling Technology

SAM3 uses target terms to propose boxes or masks on an initial batch of images. HARNESS uses a vision model and a natural-language scene description to propose boxes based on actions, relationships, and conditions. After a reviewer corrects the candidates and confirms the quality check, AI can train a YOLO model and bind it to the dataset. With relay enabled, the trained model labels the remaining images in batches.

![Zero-shot labeling and YOLO relay](.image/iframe4.jpg)

<a name="architecture-model-delivery"></a>

### 📦 Multi-chip model delivery

AI manages asynchronous exports and registers completed chip artifacts by source model and target. Each compiler environment can be deployed independently. VIDEO resolves the weights and labels for the selected runtime when preparing an algorithm task.

![Multi-chip model delivery](.image/easyaiot-model-delivery-architecture.png)

[Hardware, runtime targets and model artifacts](.image/easyaiot-runtime-architecture.png)

<a name="architecture-deployment"></a>

### 🏗️ Project Architecture Features

In edge standalone, the same host handles video, inference, alerts, and playback. The mini profile adds a lightweight platform for site-level operation. In standard and full, iot-node uses SENTINEL reports to manage compute nodes, while VIDEO checks the runtime and model artifacts required by the task. Media storage can be provisioned separately through a shared NFS mount.

#### Dispatch to a GPU server

Use `standard` or `full` at the center. Enroll the server under Cluster Management → Server Nodes and verify that SENTINEL is online. For NVIDIA real-time inference, prepare `RUNTIME-NVIDIA` and build a TensorRT engine on the target machine for its GPU and TensorRT version.

Create a real-time C++ task in the central WEB console. Choose **Specific node**, the server and **NVIDIA**, then check runtime and model readiness before starting. Automatic scheduling uses the generic `RUNTIME`. The GPU preference affects node selection. Check [`/metrics`](RUNTIME-NVIDIA/README.md) on the task’s control port. Confirm that `inferred` increases and `errors` stays at zero.

#### Optional reporting from an independent device

For box health, hardware utilization and per-stream status in the WEB **Edge Computing** menu, follow the [device enrollment guide](RUNTIME/edge-management.md). The local manifest still controls the tasks.

Manage the video source, model and service locally. In the [NVIDIA example](RUNTIME-NVIDIA/config/config.example.ini), set `heartbeat_url` to `<VIDEO base URL>/video/algorithm/heartbeat/realtime` and `id` under `[task]` to an [existing VIDEO task ID](VIDEO/app/blueprints/algorithm_task.py#L329). VIDEO uses the reported `task_id` to match each heartbeat. Configure HTTP or MQTT alerts as supported by the module. Annotated video can go to SRS.

![Cloud-edge deployment and task scheduling](.image/easyaiot-edge-deployment-architecture.png)

<div style="margin: 30px 0; padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white;">

<p style="font-size: 16px; line-height: 1.8; margin: 0; font-weight: 500;">
🌟 Genuine open source is rare. If you find this project useful, please star it before leaving - your support means everything to us!<br>
<small style="font-size: 14px; opacity: 0.9;">(In an era where fake open-source projects are rampant, this project stands out as an exception.)</small>
</p>

</div>

### 🌍 Localization Support

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT actively responds to localization strategies, providing comprehensive support for localized hardware and operating systems, delivering secure and controllable AIoT solutions for users. Deployment and PANEL packaging already cover domestic OS targets such as <strong>Kylin (麒麟) / openEuler (欧拉)</strong>.
</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">

<div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🖥️ Server-Side Support</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Full compatibility with Hygon x86 architecture processors</li>
  <li>Support for localized server hardware platforms</li>
  <li>Targeted performance optimization solutions</li>
  <li>Ensures stable operation of enterprise applications</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">📱 Edge-Side Support</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Ordinary development boards can perform on-site intelligent watch duty</li>
  <li><strong>EDGE</strong> C# edge collection deployable independently on industrial PCs and RS485 sites</li>
  <li>Lightweight deployment on site—no need to stack heavy storage at every site</li>
  <li>Intelligence out of the box, shortening edge go-live cycles</li>
  <li>Compute scales with deployment points; alerts and evidence automatically aggregate to the cloud</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🖱️ Operating System Support</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Compatible with <strong>Kylin (麒麟) / openEuler (欧拉)</strong></li>
  <li>Support for localized Linux distributions like Founder</li>
  <li>Adaptation to mainstream localized operating systems like UOS</li>
  <li>Provides complete localized deployment solutions</li>
</ul>
</div>

</div>

## 🎯 Application Scenarios

![Application Scenarios.png](.image/适用场景.png)

## 🧩 Project Structure

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT comprises core modules including WEB, APP, DEVICE, EDGE, SENTINEL, VIDEO, RTC, AI, MODEL-CONVERTER, RUNTIME, POST, VISUALIZE, TWIN, TRANSFORM, PANEL, IDEA, HARNESS, SITE, and TERMINAL, plus COMPILE multi-platform packaging and delivery:
</p>

<table style="width: 100%; border-collapse: collapse; margin: 20px 0; font-size: 14px;">
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50; width: 20%;">Module</td>
<td style="padding: 15px; border: 1px solid #e0e0e0; background-color: #f8f9fa; font-weight: 600; color: #2c3e50;">Description</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>SITE Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Official value entry</strong>: Standalone official website for visitors, integrators, and end customers—explain cloud-edge-device integration clearly, then guide people to download and deploy</li>
    <li><strong>Shorter learning path</strong>: Features, four hardware tiers, installer entry, and docs on one site—less time hunting the repo or asking around for packages</li>
    <li><strong>Supports tier selection</strong>: Present edge / mini / standard / full for light standalone, edge boxes, AI cameras, and full-stack appliances so sites pick the right tier once</li>
    <li><strong>From interest to install</strong>: Website, demo, open-source repos, and Releases form one loop—understand → try → download → install</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>WEB Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Unified Admin UI</strong>: Frontend management interface with a consistent user experience</li>
    <li><strong>Multi-Protocol Onboarding Wizard</strong>: Tabbed guides for IPC / NVR / GB28181 / RTC platforms; ONVIF scan, cross-subnet scan, manual RTSP, DJI livestream, and consumer-camera P2P access</li>
    <li><strong>RTC Platform Access</strong>: "Connect RTC camera" shortcut with dynamic forms for <strong>Tapo / Tuya / Ring / Nest / Xiaomi / Wyze / DoorBird / GoPro / Roborock</strong>; OAuth platforms guided to go2rtc WebUI for binding</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>APP Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Multi-Channel Access</strong>: One build, multiple touchpoints—phones, mini programs, and apps</li>
    <li><strong>Capability Parity</strong>: Matches PC admin console capabilities with multi-tenant switching</li>
    <li><strong>Device Management</strong>: Unified management for direct cameras, GB28181, NVR, and RTC consumer cameras; online status and channel browsing with one-tap live preview in device details</li>
    <li><strong>Stream Forwarding</strong>: Task create/start/stop, node status, and multi-channel viewing; switch high-performance / compatibility mode by site</li>
    <li><strong>Algorithm Tasks</strong>: Real-time/snapshot algorithm task list, start/stop control, and detection/frame stats</li>
    <li><strong>Alert Center</strong>: Alert search, snapshot preview, and alarm recording VOD playback</li>
    <li><strong>Models & AI</strong>: Model list and deployment status, mobile image inference workbench, training task progress monitoring and stop</li>
    <li><strong>Profile</strong>: Personal info, account security, FAQ, feedback, and app settings</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>ANDROID / IOS / HARMONYOS Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>One frontend, three native shells</strong>: APP uni-app pages packaged into installable apps on Android (DCloud offline runtime + Gradle → APK), iOS (WKWebView shell + xcodebuild → .app / .ipa), and HarmonyOS (ArkWeb shell + hvigor → HAP)—same business logic on every mainstream phone OS</li>
    <li><strong>One-command packaging</strong>: <code>make-apk.sh</code> / <code>make-ipa.sh</code> / <code>make-hap.sh</code> with version-consistency checks; prod / test / dev environments build independent artifacts</li>
    <li><strong>Unified management</strong>: <code>.scripts/docker/mobile.sh</code> for status / build / bump / artifacts / clean; <code>bump</code> updates all five version fields at once and packaging refuses mismatched versions</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>DEVICE Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Device Management</strong>: Device registration, authentication, status monitoring, lifecycle management</li>
    <li><strong>Product Management</strong>: Product definition, thing model management, product configuration</li>
    <li><strong>Protocol Support</strong>: Multiple IoT and industrial protocols including MQTT, TCP, HTTP, Modbus-TCP, Modbus-RTU, OPC UA</li>
    <li><strong>Device Authentication</strong>: Device dynamic registration, identity authentication, secure access</li>
    <li><strong>Rule Engine</strong>: Data flow rules, message routing, data transformation</li>
    <li><strong>Data Collection</strong>: Device data collection, storage, query, and analysis</li>
    <li><strong>Node Orchestration</strong>: Compute/media node onboarding, connectivity testing, workload scheduling, and media node pool allocation</li>
    <li><strong>Visualization Backend</strong>: Unified management of dashboard/SCADA projects, templates, assets, data sources, and service deployment, providing project management and publishing for the visualization editor and Web SCADA</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>EDGE Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Why C#</strong>: Strong-typed point mapping, async multi-device concurrent polling, 7×24 long-running stability, Linux x86/ARM cross-platform self-contained publishing—mature industrial ecosystem, fast integrator onboarding</li>
    <li><strong>C# edge collection runtime</strong>: Independently deployable edge-side collection service—pluggable collectors + local scheduling + config-driven parsing</li>
    <li><strong>Multi-protocol collectors</strong>: Built-in Modbus RTU (RS485/serial), Modbus TCP, OPC UA collectors; extend via <code>ICollector</code> plugins per job</li>
    <li><strong>MQTT cloud-edge integration</strong>: Joins as device-management GATEWAY—property reporting, sub-device property proxy reporting, cloud config push (<code>config/downstream/push</code>) and property write downlink—integrated with DEVICE/<strong>iot-sink</strong>; data shown in the same device management UI, complementary to cloud-side industrial polling (platform reaches field devices directly)—EDGE suits OT isolation and RS-485 field sites</li>
    <li><strong>Dual config channels</strong>: Local <code>device-jobs.json</code> and cloud MQTT config push both drive collection jobs</li>
    <li><strong>Linux packaging</strong>: <code>pack_linux.sh</code> produces x86_64 / ARM64 standalone deployment packages for industrial PCs and edge gateways</li>
    <li><strong>Out-of-box integration</strong>: Built-in E2E demo validates collection → MQTT uplink → cloud persistence; cloud platform integration included</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>SENTINEL Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Business-readiness sentinel</strong>: Travels with every schedulable node; continuously checks whether the box can truly take the selected workloads</li>
    <li><strong>Monitor on onboard</strong>: Inspection starts automatically after join—accept readiness the same day of scale-out</li>
    <li><strong>Schedulable capacity aggregation</strong>: Surfaces “can this node run this business?” in the console so dispatch follows real capability</li>
    <li><strong>Self-serve gap fill-in</strong>: Requests platform fill-in when expected environment is missing—fewer on-site installs</li>
    <li><strong>Air-gap friendly scale-out</strong>: Offline onboarding and environment sync for sites without public internet</li>
    <li><strong>One delivery language</strong>: Component health and schedulable functions on one screen—less guessing during acceptance and troubleshooting</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>VIDEO Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Stream Processing</strong>: Supports RTSP/RTMP stream real-time processing and transmission</li>
    <li><strong>Multi-Protocol Camera Access</strong>: Unified management for GB28181, ONVIF, NVR batch scan, DJI FlightHub livestream, and RTC consumer cameras</li>
    <li><strong>RTC Integration API</strong>: <code>/register/device/rtc-live</code> one-click go2rtc stream registration and device enrollment; auto-cleanup of RTC streams on device delete</li>
    <li><strong>Algorithm Task Management</strong>: Supports realtime / snapshot / patrol; high-performance execution is the default with boxed judgment views, and compatibility mode remains available</li>
    <li><strong>Stream Forwarding Orchestration</strong>: Multi-channel raw wall display defaults to high performance; special sites can use compatibility mode; start/stop and policy changes follow automatically to cut manual rework</li>
    <li><strong>Frame Extractor and Sorter</strong>: Supports flexible frame extraction strategies and result sorting mechanisms, each algorithm task can bind independent frame extractors and sorters</li>
    <li><strong>Defense Time Period</strong>: Supports time-based configuration for full defense mode and half defense mode</li>
    <li><strong>Orchestration vs Execution</strong>: VIDEO owns device orchestration, raw preview, alert archiving, and start/stop; heavy lifting goes to <strong>RUNTIME</strong> (inference and high-performance forward)—“governed” and “fast” stay separate so channel count and latency are not dragged by Python orchestration</li>
    <li><strong>Handoff to POST judgment</strong>: Algorithm tasks can configure post-processing rules so detections enter standard alerting only after custom judgment—change rules without stopping analysis</li>
    <li><strong>Acceptance Preview</strong>: Side-by-side raw vs judgment views for faster on-site checks of latency and overlay quality</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>RTC Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>go2rtc</strong>: Built on <a href="https://github.com/AlexxIT/go2rtc">go2rtc</a> source; vendor pulled by install script</li>
    <li><strong>Nine-Brand P2P Bridging</strong>:
      <ul style="margin: 4px 0; padding-left: 18px; line-height: 1.7;">
        <li><strong>Tapo</strong> (TP-Link) — home/store IPC, cloud-password connect + two-way audio</li>
        <li><strong>Tuya</strong> — mass white-label/OEM camera onboarding</li>
        <li><strong>Ring</strong> (Amazon) — doorbells/outdoor cams for overseas sites</li>
        <li><strong>Nest</strong> (Google) — Nest Cam / Doorbell for premium projects</li>
        <li><strong>Xiaomi</strong> (Mi Home) — domestic fleet reuse without Micam</li>
        <li><strong>Wyze</strong> — ultra-low-cost IPC for pilots and wide fill-in</li>
        <li><strong>DoorBird</strong> — smart doorbell entry intercom + video</li>
        <li><strong>GoPro</strong> — HERO9–12 mobile views / emergency patrol</li>
        <li><strong>Roborock</strong> — vacuum cameras for moving under-furniture views</li>
      </ul>
    </li>
    <li><strong>Unified Management API</strong>: Platform registry, stream URL builder, go2rtc REST proxy; default ports 6100 (mgmt) / 1984 (WebUI) / 8554 (RTSP)</li>
    <li><strong>Full VIDEO Pipeline</strong>: P2P ingest → standard RTSP → SRS relay → Web playback and AI analysis—consumer and pro cameras under one ops model</li>
    <li><strong>Docker All-in-One</strong>: Single container runs go2rtc core + Python management service; host network for P2P LAN access</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>AI Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Intelligent Analysis</strong>: Responsible for video analysis and AI algorithm execution</li>
    <li><strong>Model Service Cluster</strong>: Supports distributed model inference services, achieving load balancing and high availability</li>
    <li><strong>Real-Time Inference</strong>: Provides millisecond-level response real-time intelligent analysis capabilities</li>
    <li><strong>Model Management</strong>: Supports model deployment, version management, and multi-instance scheduling</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>MODEL-CONVERTER Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  AI invokes the independent conversion toolchain for the selected export target. Export targets include RK3568, RK3576, RK3588, D-Robotics RDK X5 (Sunrise 5), BM1684, BM1688, Ascend 310B, Ascend 310P1, Atlas 300V, Atlas 300I DUO, HiSilicon Hi3519DV500/Hi3516DV500, NVIDIA, and OpenVINO. VIDEO selects the registered weights that match the chip runtime.
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>RUNTIME Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>High-Performance Native Execution</strong>: One binary owns pull, decode, ONNX inference, alert/heartbeat callbacks, and boxed push; default <code>executor=cpp</code>—more channels per box, lower latency, leaner resources than Python paths</li>
    <li><strong>AMD Hardware Runtime Docs</strong>: <a href="RUNTIME-AMD-NPU/README.md">RUNTIME-AMD-NPU (Chinese)</a> / <a href="RUNTIME-AMD-NPU/README_en.md">English</a>; <a href="RUNTIME-AMD-GPU/README.md">RUNTIME-AMD-GPU (Chinese)</a> / <a href="RUNTIME-AMD-GPU/README_en.md">English</a></li>
    <li><strong>Four Field Shapes</strong>: Realtime watch, scheduled snapshot, rotating patrol, and raw-only forwarding—pick by business need so “just want video” does not pay full AI cost</li>
    <li><strong>Raw + Judgment Dual Views</strong>: Realtime tasks default-output boxed detection streams, presented separately from VIDEO raw preview—paths do not steal from each other</li>
    <li><strong>Resource-Efficient Multi-Channel Raw Wall</strong>: Stream forward defaults to the high-performance path so “many channels watch raw, few channels run AI” can coexist on NVR sites</li>
    <li><strong>Alerts &amp; Status Back to Center</strong>: Alerts and run status aggregate to VIDEO for persistence and notification; nodes do not stack business data locally</li>
    <li><strong>Keep Realtime Under Load</strong>: When compute is tight, prioritize current picture and alert freshness—avoid “busier means more lag, more lag means more misses”</li>
    <li><strong>Prefer Acceleration, Keep Running on Fallback</strong>: Use accelerators when available; automatically continue when not—tasks do not stop</li>
    <li><strong>One-Click Distribute</strong>: WEB “workload distribute” or install scripts batch-deploy; center VIDEO install auto-mounts the local executor</li>
    <li><strong>Event plane MQTT</strong>: Alerts/snapshots/post-process via EMQX algo bus; <strong>iot-sink</strong> persists, archives, and enriches notifications</li>
    <li><strong>Management plane HTTP heartbeat</strong>: Task liveness reports to VIDEO; start/stop and task table managed by VIDEO</li>
    <li><strong>NFS media root</strong>: Alert images and SRS DVR unified to <strong>NFS shared media root</strong> (<code>EASYAIOT_MEDIA_ROOT</code>, default <code>/mnt/easyaiot-media</code>; falls back to <code>$HOME/easyaiot/media</code> without sudo); MQTT carries paths only; <strong>iot-sink</strong> reads disk and archives to RustFS</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>POST Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Custom judgment</strong>: Independent business judgment on top of object detection—turn “boxed targets” into “whether to alert and under which standard”</li>
    <li><strong>Rules per task</strong>: Region filtering, pass-through, business scripts, and industry plugins compose into rule chains for sites, campuses, traffic, and more</li>
    <li><strong>Fewer false alarms, ready to accept</strong>: Outside regions do not flood screens; trial-run rules before go-live to see what is blocked and whether alerts fire</li>
    <li><strong>Change standards without stopping analysis</strong>: Saving rules on a running task takes effect immediately—no need to stop tasks to adjust forbidden zones or add a judgment step</li>
    <li><strong>Perception and judgment decoupled</strong>: Video analysis keeps running while business logic scales on demand; industry capabilities are pluggable so one detection stack serves many projects</li>
    <li><strong>Built-in plugins</strong>: <code>line_cross</code> line crossing, <code>region_enter_exit</code> zone enter/exit, <code>dwell_timer</code> dwell timeout, <code>headcount_gate</code> headcount threshold—select in algorithm task post-processing rules without plugin registration; line crossing, enter/exit, and dwell require target tracking (<code>track_id</code>)</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>VISUALIZE Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Drag-and-Drop Dashboard Editor</strong>: A high-performance low-code visualization editor focused on canvas editing and preview</li>
    <li><strong>Integrated with WEB</strong>: Project creation, templates, assets, data sources, publishing, and deployment are done in the admin console "Visualization" menu; click "Open Editor" to enter the canvas</li>
    <li><strong>Dashboard Delivery</strong>: Drag-and-drop charts, metrics, and layouts; components can connect to platform data sources and IoT metrics, supporting rapid command dashboards for campus situational awareness, production-line KPIs, equipment ops, energy consumption, and more</li>
    <li><strong>Clear Division with SCADA</strong>: Dashboards use this module; process SCADA uses Web SCADA capability; project metadata is unified under the DEVICE visualization backend</li>
    <li><strong>Deployment Profile</strong>: Same as APP as a full-edition capability; mini / standard can skip per field hardware, reducing edge lite deployment size</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>TWIN Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Multi-industry digital twins</strong>: Four built-in Three.js scenes for an industrial park, smart campus, smart port, and net-zero energy base, with project-specific themes and operational views</li>
    <li><strong>3D navigation and spatial positioning</strong>: Rotate, zoom, and smoothly switch preset viewpoints; device locations, online/warning/offline states, and live alerts highlight together in the scene</li>
    <li><strong>Building and floor operations</strong>: Focus a building, switch floors, isolate devices on the active floor, and track device, online, warning, and unbound counts together</li>
    <li><strong>Device and data binding</strong>: In edit mode, bind 3D objects and points to sensors, cameras, PLCs / edge gateways via MQTT, Modbus TCP, OPC UA, GB28181, or ONVIF</li>
    <li><strong>Replaceable model and data layers</strong>: The MVP currently uses procedural scenes and simulated live data; stable device-ID mapping allows later replacement with Blender / GLB assets and EasyAIoT API, MQTT over WebSocket, or backend WebSocket sources</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>TRANSFORM Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Multidirectional Business Flow</strong>: Delivers platform-side alerts, device events, and business results to external systems such as MES / ERP / CRM / WMS by contract, closing the last mile from “the platform has data” to “business systems can use it”</li>
    <li><strong>Configurable Integration</strong>: Configure destinations, forwarding rules, and field mappings once and reuse them—cutting the cost of “custom APIs for every customer system”</li>
    <li><strong>Delivery You Can Accept</strong>: Runtime clusters and delivery trails are monitorable and reviewable, so integration and acceptance can answer “did it arrive, and where did it stall”—less verbal reconciliation</li>
    <li><strong>Horizontal Scale-Out</strong>: As traffic grows, expand consume and delivery capacity by business contract—supporting parallel integration across lines, plants, and systems</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>PANEL Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Delivery & Watch Entry</strong>: Independent of the business console: install, accept, and watch on arrival—shorten acceptance cycles and cut on-site / remote support cost</li>
    <li><strong>Same-Day Closed Loop</strong>: UI-driven install by tier with progress and results on the spot; bring up and hand over the appliance even before the business console is ready</li>
    <li><strong>Self-Serve Troubleshooting</strong>: Container health, resource levels, task logs, and image readiness at a glance—common start/stop, pull, and cache cleanup without waiting for developer commands</li>
    <li><strong>Reuse Across Sites</strong>: One entry across appliances and machine rooms—PoC and production delivery share the same playbook</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>IDEA Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Community cloud IDE</strong>: Open a VS Code–style workspace in the browser, clones the full repo by default; one Docker workspace per person, with local publish and idle reclaim—turning open-source contribution from “set up an environment first” into “open and edit”</li>
    <li><strong>Split-pane AI Assistant</strong>: Toolbar opens HARNESS on the right; drag files to auto <code>@</code>; deep-link with <code>?file=&harness=1</code></li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>HARNESS Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Conversational assistant</strong>: Ask about health, architecture, and issues—shorter troubleshooting and PoC, less vendor dependency</li>
    <li><strong>In-page floating drawer</strong>: Chat without leaving business pages; included by default in <code>mini / standard / full</code></li>
    <li><strong>IDEA split-pane link</strong>: Assistant beside the editor; drag-to-<code>@</code>, deep links, and two-way jump</li>
    <li><strong>MCP / Skill</strong>: Console and IDE share platform semantics; Skills reusable across projects</li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>TERMINAL Module</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>All-in-one terminal (终端 / Terminal)</strong>: integrated and renamed from the open-source <code>uniTerm</code>; SSH / Telnet / Mosh remote terminal plus local and serial terminals, password / key auth, and SSH tunnel port forwarding</li>
    <li><strong>Multi-protocol remote ops</strong>: SFTP / SCP / FTP / SMB / WebDAV / S3 file transfer (dual-pane browsing and <code>rz</code>/<code>sz</code>), RDP / VNC / SPICE / X11 remote desktop, and database clients for MySQL / PostgreSQL / Oracle / SQL Server / Redis / MongoDB</li>
    <li><strong>Containers &amp; monitoring</strong>: Kubernetes / Docker / Podman / nerdctl container access and real-time server CPU / memory / disk / network / process monitoring</li>
    <li><strong>Cross-platform desktop delivery</strong>: built with Wails v3 (Go + Vue 3); artifacts cover Windows / macOS / Linux, and it can also run headless as a pure HTTP <code>server</code></li>
  </ul>
</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; vertical-align: top;"><strong>COMPILE Packaging</strong></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; line-height: 1.8; color: #444;">
  <ul style="margin: 5px 0; padding-left: 20px;">
    <li><strong>Multi-Platform Artifacts</strong>: Package PANEL and related capabilities into installers or binaries for Ubuntu / Debian, CentOS / RHEL <strong>7–9</strong> (x86 + <strong>CentOS ARM</strong>, packages per el7/el8/el9), Windows, macOS, and ARM / <strong>Kylin (麒麟) / openEuler (欧拉)</strong> targets—so customers can install without compiling from source on site</li>
    <li><strong>Shorter Delivery Chain</strong>: Integrators pick the matching package for the target environment to deploy and upgrade—unified install, start/stop, and uninstall paths reduce cross-OS delivery variance</li>
    <li><strong>Paired with PANEL</strong>: Build outputs land the on-site ops entry directly, connecting “package it out” with “install and watch on arrival” on one delivery chain</li>
  </ul>
</td>
</tr>
</table>

## 🖥️ Cross-Platform Deployment Advantages

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
EasyAIoT supports deployment on Linux, Mac, and Windows, providing flexible and convenient deployment solutions for users in different environments; with <strong>COMPILE</strong> producing installers and binaries per target OS, and <strong>PANEL</strong> completing on-site install and day-to-day watch:
</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">

<div style="padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🐧 Linux Deployment Advantages</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Ideal for production environments, stable and reliable with low resource consumption</li>
  <li>Supports Docker containerized deployment with one-click service startup</li>
  <li>Perfect compatibility with servers and edge computing devices (such as RK3588 and other ARM architecture devices)</li>
  <li>Provides complete automated installation scripts to simplify deployment</li>
  <li>Covers mainstream server distros including Ubuntu, CentOS/RHEL <strong>7–9</strong> (incl. <strong>CentOS ARM</strong>), <strong>Kylin (麒麟) / openEuler (欧拉)</strong></li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🍎 Mac Deployment Advantages</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Suitable for development and testing environments with deep macOS integration</li>
  <li>Supports local development and debugging for rapid feature validation</li>
  <li>Provides convenient installation scripts compatible with package managers like Homebrew</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🪟 Windows Deployment Advantages</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Suitable for Windows server environments, reducing learning curve</li>
  <li>Supports PowerShell automation scripts to simplify deployment operations</li>
  <li>Compatible with both Windows Server and desktop Windows systems</li>
  <li>Provides graphical installation wizards for user-friendly experience</li>
</ul>
</div>

</div>


<p style="font-size: 14px; line-height: 1.8; color: #2c3e50; font-weight: 500; margin: 20px 0; padding: 15px; background-color: #e8f4f8; border-left: 4px solid #3498db; border-radius: 4px;">
<strong>Unified Experience</strong>: Regardless of the operating system chosen, EasyAIoT provides consistent installation scripts and deployment documentation, ensuring a uniform cross-platform deployment experience.
</p>

## ☁️ EasyAIoT = AI + IoT = Cloud-Edge-Device Integrated Solution

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Supports thousands of vertical scenarios, with customizable AI models and algorithm development, deeply integrated.
</p>

<div style="background-color: #f8f9fa; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #3498db;">
<h3 style="color: #2c3e50; margin-top: 0;">Empowering Intelligent Vision for Everything: EasyAIoT</h3>
<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 10px 0;">
EasyAIoT constructs an efficient access and management network for IoT devices (especially massive cameras). We deeply integrate real-time streaming technology with cutting-edge AI to create a unified service core. This solution not only enables interoperability across heterogeneous devices but also deeply integrates HD video streams with powerful AI analytics engines, giving surveillance systems "intelligent eyes" – accurately enabling facial recognition, abnormal behavior analysis, risk personnel monitoring, and perimeter intrusion detection.
</p>
<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 10px 0;">
Real-time, snapshot and patrol tasks on the generic runtime default to the <strong>RUNTIME high-speed execution layer</strong> (<code>executor=cpp</code>)—a native binary for long-lived pull, decode, YOLO inference, and result callbacks; realtime <strong>default-pushes boxed AI detection streams</strong>; snap uses Cron capture; patrol rotates multi-channel coverage; stream forward can use the same high-performance path for resource-efficient raw walls. Versus the Python compatibility backend, RUNTIME holds up better under high channel counts and low latency. Alerts and heartbeats return to VIDEO. Algorithm task management keeps frame extraction and sorting flexible; model-service cluster inference ensures millisecond response and high availability. Full and half defense modes support precise time-based monitoring and alerting.
</p>
<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 10px 0;">
In terms of IoT device management, EasyAIoT provides comprehensive device lifecycle management capabilities, supporting multiple IoT and industrial protocols (MQTT, TCP, HTTP, Modbus-TCP, Modbus-RTU, OPC UA). Gateways in device management are cloud-side GATEWAY / sub-device topology; the <strong>EDGE</strong> C# edge collection runtime acts as that gateway on site, handling industrial protocol acquisition and MQTT cloud-edge integration, with data flowing back into the same device management UI—achieving rapid device access, secure authentication, real-time monitoring, and intelligent control. Through the rule engine, intelligent data flow and processing of device data are realized, combined with AI capabilities for in-depth analysis of device data, achieving full-process automation from device access, data collection, intelligent analysis to decision execution, truly realizing interconnected everything and intelligent control of everything.
</p>
</div>

<a name="architecture-alert-evidence"></a>

### Alert handling and evidence

![Alert handling and evidence](.image/iframe1.jpg)

## ⚠️ Disclaimer

EasyAIoT is an open-source learning project unrelated to commercial activities. Users must comply with laws and
regulations and refrain from illegal activities. If EasyAIoT discovers user violations, it will cooperate with
authorities and report to government agencies. Users bear full legal responsibility for illegal actions and shall
compensate third parties for damages caused by usage. All EasyAIoT-related resources are used at the user's own risk.

## 📚 Deployment Documentation

- [Platform Deployment Documentation](.doc/部署文档/平台部署文档.md) — Step-by-step guide for Linux (Ubuntu / CentOS·RHEL **7–9** / **CentOS ARM** / ARM / **Kylin (麒麟) / openEuler (欧拉)**) / Mac / Windows
- [macOS Image Deploy](.doc/部署文档/平台macOS部署文档.md) — One-click pull of pre-built images with Docker Desktop
- [Windows Image Deploy](.doc/部署文档/平台Windows部署文档.md) — `install_windows.ps1` recommended entry
- [Deployment Best Practices](.doc/部署文档/部署最佳实践_en.md) — Profiles, environment requirements, one-click deploy (incl. CentOS **7–9** / **CentOS ARM** / **Kylin (麒麟) / openEuler (欧拉)**), troubleshooting, and production recommendations

## 📘 Operations Manual

For delivery, watchkeeping, and business operations: organized by **operation chains** (goal → prerequisites → steps → acceptance). Assumes the platform is already deployed and available. (Content is currently in Simplified Chinese.)

- Platform Operations Manual (Index) — How to read, shortest closed loop, and doc index
- [Operation Chain Overview](.doc/操作手册/00-操作链总览.md) — Global map, menu quick reference, same-day PoC checklist
- [Login & Basic Setup](.doc/操作手册/01-登录与基础准备.md) — Accounts, org, permissions, notification channels
- [Video Device Onboarding](.doc/操作手册/02-视频设备接入.md) — ONVIF / NVR / GB28181 / RTC / DJI → preview & stream forward
- [AI Algorithm Task Loop](.doc/操作手册/03-AI算法任务闭环.md) — Labeling/models → tasks → alerts
- [IoT Device Onboarding](.doc/操作手册/04-物联网设备接入.md) — Product thing model → devices → EDGE / industrial acquisition
- [Alerts, Notifications & External Integration](.doc/操作手册/05-告警通知与对外联动.md) — Alert handling, notifications, TRANSFORM
- [Visualization Dashboards](.doc/操作手册/06-可视化大屏.md) — Dashboard/SCADA edit, publish, and display
- [APP Mobile Watchkeeping](.doc/操作手册/07-APP移动值守.md) — Mobile vs WEB capability map

## 🎮 Demo Environment

- Demo URL: http://36.111.47.113:8888/
- Username: admin
- Password: admin123

## 🎬 Demo Video

- Bilibili: https://www.bilibili.com/video/BV1Kkaw6NE1B/?vd_source=2f810014df44025e0bcef187560a91c4

## ⚙️ Project Repositories

- Gitee: https://gitee.com/soaring-xiongkulu/easyaiot
- Github: https://github.com/soaring-xiongkulu/easyaiot
- GitCode: <https://gitcode.com/soaring-xiongkulu/easyaiot>

## 📸 Screenshots

<div>
  <img src=".image/banner/banner-video1000.gif" alt="Demo" width="49%" style="margin-right: 10px">
  <img src=".image/banner/banner-video1001.gif" alt="Demo" width="49%">
</div>

#### 🖥️ Monitoring Dashboard

| | | |
|:---:|:---:|:---:|
| ![Situational Awareness](.image/banner/banner1001.png) | ![Overview](.image/banner/banner1076.jpg) | ![Alerts](.image/banner/banner1074.jpg) |
| ![Dashboard](.image/banner/banner1075.jpg) | ![Multi-Dimensional](.image/banner/banner1095.jpg) | ![Comprehensive](.image/banner/banner1096.jpg) |
| ![Monitoring](.image/banner/banner1078.jpg) | ![Real-Time](.image/banner/banner1077.jpg) |  |

#### 📺 Visualization & SCADA

| | | |
|:---:|:---:|:---:|
| ![Project](.image/banner/banner1185.png) | ![SCADA](.image/banner/banner1186.png) | ![Editor](.image/banner/banner1187.png) |
| ![Preview](.image/banner/banner1188.png) | ![Components](.image/banner/banner1189.png) | ![Data Source](.image/banner/banner1190.png) |
| ![Publish](.image/banner/banner1191.png) | ![Runtime](.image/banner/banner1192.png) | ![Template](.image/banner/banner1193.png) |
| ![Assets](.image/banner/banner1194.png) | ![Big Screen](.image/banner/banner1195.png) | ![Display](.image/banner/banner1196.png) |
| ![Digital Twin](.image/banner/banner1258.png) | ![Exploded View](.image/banner/banner1259.png) | ![Floor View](.image/banner/banner1260.png) |
| ![Digital Twin](.image/banner/banner1261.png) | ![Exploded View](.image/banner/banner1262.png) | ![Floor View](.image/banner/banner1263.png) |
| ![Digital Twin](.image/banner/banner1264.png) | ![Exploded View](.image/banner/banner1265.png) | ![Floor View](.image/banner/banner1266.png) |
| ![Digital Twin](.image/banner/banner1267.png) | ![Exploded View](.image/banner/banner1268.png) | ![Floor View](.image/banner/banner1269.png) |

#### 📹 Video Surveillance

| | | |
|:---:|:---:|:---:|
| ![Video Surveillance](.image/banner/banner1255.png) | ![Video Surveillance](.image/banner/banner1256.png) | ![Video Surveillance](.image/banner/banner1257.png) |
| ![Video Surveillance](.image/banner/banner1237.png) | ![Video Surveillance](.image/banner/banner1238.png) | ![Video Surveillance](.image/banner/banner1239.png) |
| ![Video Surveillance](.image/banner/banner1225.png) | ![Video Surveillance](.image/banner/banner1226.png) | ![Video Surveillance](.image/banner/banner1227.png) |
| ![Video Surveillance](.image/banner/banner1228.png) | ![Video Surveillance](.image/banner/banner1229.png) | ![Video Surveillance](.image/banner/banner1230.png) |
| ![Video Surveillance](.image/banner/banner1219.png) | ![Video Surveillance](.image/banner/banner1220.png) | ![Video Surveillance](.image/banner/banner1221.png) |
| ![Video Surveillance](.image/banner/banner1222.png) | ![Video Surveillance](.image/banner/banner1223.png) | ![Video Surveillance](.image/banner/banner1224.png) |
| ![Region Detection](.image/banner/banner1213.png) | ![Region Detection](.image/banner/banner1214.png) | ![Region Detection](.image/banner/banner1218.png) |
| ![Post-processing Rule Chain](.image/banner/banner1216.png) | ![Post-processing Rule Chain](.image/banner/banner1217.png) | ![Post-processing Rule Chain](.image/banner/banner1215.png) |
| ![Live Stream](.image/banner/banner1145.jpg) | ![Preview](.image/banner/banner1146.jpg) | ![Camera](.image/banner/banner1051.jpg) |
| ![List](.image/banner/banner1053.jpg) | ![Stream Push](.image/banner/banner1083.jpg) | ![Relay](.image/banner/banner1084.jpg) |
| ![Storage](.image/banner/banner1121.png) | ![Snapshot](.image/banner/banner1122.png) | ![Recording](.image/banner/banner1123.png) |
| ![Configuration](.image/banner/banner1124.png) | ![Capacity](.image/banner/banner1125.png) | ![Playback](.image/banner/banner1126.png) |
| ![Snapshot](.image/banner/banner1117.png) | ![Files](.image/banner/banner1118.png) | ![Policy](.image/banner/banner1119.png) |
| ![Quota](.image/banner/banner1120.png) | ![Gallery](.image/banner/banner1057.jpg) | ![Archive](.image/banner/banner1058.jpg) |
| ![Monitoring](.image/banner/banner1068.jpg) | ![Statistics](.image/banner/banner1069.jpg) | ![Map](.image/banner/banner1113.png) |
| ![Location](.image/banner/banner1114.png) | ![Distribution](.image/banner/banner1115.png) | ![Points](.image/banner/banner1116.png) |
| ![Live View](.image/banner/banner1026.jpg) | ![Multi-Stream](.image/banner/banner1028.jpg) | ![Stream Push](.image/banner/banner1103.png) |
| ![Preview](.image/banner/banner1104.png) | ![Access](.image/banner/banner1105.png) | ![NVR](.image/banner/banner1106.png) |
| ![Live View](.image/banner/banner1183.jpg) | ![Map](.image/banner/banner1184.jpg) |  |

#### 🤖 RAG Knowledge Base & AI Agents

| | | |
|:---:|:---:|:---:|
| ![LLM Gateway](.image/banner/banner1240.png) | ![LLM Model Management](.image/banner/banner1241.png) | ![LLM Configuration](.image/banner/banner1242.png) |
| ![LLM Templates](.image/banner/banner1243.png) | ![LLM Vendor](.image/banner/banner1244.png) | ![LLM Invocation](.image/banner/banner1245.png) |
| ![Knowledge Base](.image/banner/banner1246.png) | ![Knowledge Documents](.image/banner/banner1247.png) | ![Knowledge Segments](.image/banner/banner1248.png) |
| ![Knowledge Sets](.image/banner/banner1249.png) | ![RAG Expert](.image/banner/banner1250.png) | ![RAG Q&A](.image/banner/banner1251.png) |
| ![AI Assistant](.image/banner/banner1252.png) | ![AI Agent Chat](.image/banner/banner1253.png) | ![Agent Effect Test](.image/banner/banner1254.png) |
| ![IDEA Login](.image/banner/banner1203.png) | ![IDEA Workspace](.image/banner/banner1204.png) | ![IDEA Development](.image/banner/banner1205.png) |
| ![AI Assistant Chat](.image/banner/banner1210.png) | ![AI Assistant Analysis](.image/banner/banner1211.png) | ![AI Assistant Collaboration](.image/banner/banner1212.png) |

#### 🧠 AI Models

| | | |
|:---:|:---:|:---:|
| ![Multi-cluster Sync](.image/banner/banner1200.png) | ![NFS Cluster Topology](.image/banner/banner1198.png) | ![NFS Cluster Management](.image/banner/banner1197.png) |
| ![Node Management](.image/banner/banner1199.png) | ![NFS File Directory](.image/banner/banner1201.png) | ![NFS Directory Browser](.image/banner/banner1202.png) |
| ![Qwen](.image/banner/banner1093.jpg) | ![Vision Model](.image/banner/banner1094.jpg) | ![List](.image/banner/banner1099.png) |
| ![Configuration](.image/banner/banner1100.png) | ![Details](.image/banner/banner1101.png) | ![Invocation](.image/banner/banner1102.png) |
| ![Training](.image/banner/banner1019.jpg) | ![Task](.image/banner/banner1020.jpg) | ![List](.image/banner/banner1023.jpg) |
| ![Progress](.image/banner/banner1024.jpg) | ![Parameters](.image/banner/banner1017.jpg) | ![Evaluation](.image/banner/banner1018.jpg) |
| ![Details](.image/banner/banner1021.png) | ![Logs](.image/banner/banner1022.jpg) | ![Management](.image/banner/banner1097.png) |
| ![Repository](.image/banner/banner1098.png) | ![Version](.image/banner/banner1039.jpg) | ![Assets](.image/banner/banner1061.jpg) |
| ![Inference](.image/banner/banner1040.jpg) | ![Configuration](.image/banner/banner1042.jpg) | ![Results](.image/banner/banner1043.jpg) |
| ![Online](.image/banner/banner1044.jpg) | ![Batch](.image/banner/banner1047.jpg) | ![Monitoring](.image/banner/banner1048.jpg) |
| ![Service](.image/banner/banner1045.jpg) | ![Deployment](.image/banner/banner1046.jpg) | ![Cluster](.image/banner/banner1049.jpg) |
| ![Invocation](.image/banner/banner1050.jpg) | ![Weights](.image/banner/banner1111.png) | ![Download](.image/banner/banner1112.png) |
| ![Pose](.image/banner/banner1147.jpg) | ![Recognition](.image/banner/banner1148.jpg) | ![Task](.image/banner/banner1085.jpg) |
| ![Configuration](.image/banner/banner1086.jpg) | ![Details](.image/banner/banner1087.jpg) | ![Runtime](.image/banner/banner1088.jpg) |
| ![Region](.image/banner/banner1079.jpg) | ![Detection Box](.image/banner/banner1080.jpg) | ![Defense](.image/banner/banner1081.jpg) |
| ![Preview](.image/banner/banner1082.jpg) | ![Algorithm](.image/banner/banner1062.jpg) | ![Create](.image/banner/banner1063.png) |
| ![Frame](.image/banner/banner1064.jpg) | ![Analysis](.image/banner/banner1065.jpg) | ![Results](.image/banner/banner1066.jpg) |
| ![Playback](.image/banner/banner1067.jpg) | ![Live View](.image/banner/banner1052.jpg) | ![Intelligent](.image/banner/banner1054.jpg) |

#### 📦 Datasets

| | | |
|:---:|:---:|:---:|
| ![Management](.image/banner/banner1015.png) | ![List](.image/banner/banner1010.jpg) | ![Annotation](.image/banner/banner1027.png) |
| ![Task](.image/banner/banner1016.jpg) | ![Tools](.image/banner/banner1059.jpg) | ![Preview](.image/banner/banner1060.jpg) |
| ![Details](.image/banner/banner1107.png) | ![Import](.image/banner/banner1108.png) | ![Project](.image/banner/banner1109.png) |
| ![Review](.image/banner/banner1110.png) | ![Create](.image/banner/banner1007.jpg) | ![Samples](.image/banner/banner1008.jpg) |

#### 🔌 IoT

| | | |
|:---:|:---:|:---:|
| ![Thing Model](.image/banner/banner1149.jpg) | ![Definition](.image/banner/banner1150.jpg) | ![Product](.image/banner/banner1151.jpg) |
| ![Details](.image/banner/banner1152.jpg) | ![Device](.image/banner/banner1153.jpg) | ![Details](.image/banner/banner1154.jpg) |
| ![Status](.image/banner/banner1155.jpg) | ![Properties](.image/banner/banner1156.jpg) | ![Service](.image/banner/banner1157.jpg) |
| ![Events](.image/banner/banner1158.jpg) | ![Shadow](.image/banner/banner1159.jpg) | ![Topology](.image/banner/banner1160.jpg) |
| ![Sub-Devices](.image/banner/banner1161.jpg) | ![Groups](.image/banner/banner1162.jpg) | ![Control](.image/banner/banner1163.jpg) |
| ![Telemetry](.image/banner/banner1164.jpg) | ![History](.image/banner/banner1165.jpg) | ![Protocol](.image/banner/banner1166.jpg) |
| ![Connection](.image/banner/banner1167.jpg) | ![Authentication](.image/banner/banner1168.jpg) | ![Debug](.image/banner/banner1169.jpg) |
| ![Functions](.image/banner/banner1170.jpg) | ![Read/Write](.image/banner/banner1171.jpg) | ![Service](.image/banner/banner1172.jpg) |
| ![Subscribe](.image/banner/banner1173.jpg) | ![Logs](.image/banner/banner1174.jpg) | ![Online](.image/banner/banner1175.jpg) |
| ![Statistics](.image/banner/banner1176.jpg) | ![Overview](.image/banner/banner1177.jpg) | ![Dashboard](.image/banner/banner1178.jpg) |
| ![Product](.image/banner/banner1006.jpg) | ![Device](.image/banner/banner1009.jpg) | ![OTA](.image/banner/banner1179.jpg) |
| ![Firmware](.image/banner/banner1180.jpg) | ![Task](.image/banner/banner1181.jpg) | ![Progress](.image/banner/banner1182.jpg) |
| ![Rules](.image/banner/banner1013.jpg) | ![Orchestration](.image/banner/banner1014.png) | ![Forwarding](.image/banner/banner1206.png) |
| ![Running](.image/banner/banner1209.png) | ![Destination](.image/banner/banner1207.png) | ![Delivery](.image/banner/banner1208.png) |

#### 🖥️ Cluster

| | | |
|:---:|:---:|:---:|
| ![Overview](.image/banner/banner1127.jpg) | ![Compute](.image/banner/banner1128.jpg) | ![Node](.image/banner/banner1129.jpg) |
| ![Details](.image/banner/banner1130.jpg) | ![Monitoring](.image/banner/banner1131.jpg) | ![Scheduling](.image/banner/banner1132.jpg) |
| ![List](.image/banner/banner1133.jpg) | ![Status](.image/banner/banner1134.jpg) | ![Configuration](.image/banner/banner1135.jpg) |
| ![Allocation](.image/banner/banner1136.jpg) |  |  |

#### 🔔 Alert Events

| | | |
|:---:|:---:|:---:|
| ![Events](.image/banner/banner1089.jpg) | ![Processing](.image/banner/banner1090.jpg) | ![Notification](.image/banner/banner1029.jpg) |
| ![Configuration](.image/banner/banner1030.jpg) | ![List](.image/banner/banner1072.jpg) | ![Details](.image/banner/banner1031.jpg) |
| ![Handling](.image/banner/banner1070.jpg) | ![Statistics](.image/banner/banner1071.jpg) |  |

#### 📋 Alert Work Orders

| | | |
|:---:|:---:|:---:|
| ![Flow Design](.image/banner/banner1231.png) | ![Node Configuration](.image/banner/banner1232.png) | ![Select Approver](.image/banner/banner1233.png) |
| ![Condition Branches](.image/banner/banner1234.png) | ![Condition Rules](.image/banner/banner1235.png) | ![Parallel Branches](.image/banner/banner1236.png) |

#### ⚙️ System

| | | |
|:---:|:---:|:---:|
| ![Branding](.image/banner/banner1143.jpg) | ![Reset](.image/banner/banner1144.jpg) | ![Users](.image/banner/banner1003.png) |
| ![Permissions](.image/banner/banner1004.png) | ![Menu](.image/banner/banner1005.png) | ![Configuration](.image/banner/banner1002.png) |

#### 📱 APP

| | | |
|:---:|:---:|:---:|
| ![APP Screenshot](.image/banner/app/app_1008.jpg) | ![APP Screenshot](.image/banner/app/app_1009.jpg) | ![APP Screenshot](.image/banner/app/app_1010.jpg) |
| ![APP Screenshot](.image/banner/app/app_1011.jpg) | ![APP Screenshot](.image/banner/app/app_1012.jpg) | ![APP Screenshot](.image/banner/app/app_1013.jpg) |
| ![APP Screenshot](.image/banner/app/app_2023.png) | ![APP Screenshot](.image/banner/app/app_2024.png) | ![APP Screenshot](.image/banner/app/app_2025.png) |
| ![APP Screenshot](.image/banner/app/app_2026.png) | ![APP Screenshot](.image/banner/app/app_2027.png) | ![APP Screenshot](.image/banner/app/app_2028.png) |
| ![APP Screenshot](.image/banner/app/app_1014.jpg) | ![APP Screenshot](.image/banner/app/app_1015.jpg) | ![APP Screenshot](.image/banner/app/app_1016.jpg) |
| ![APP Screenshot](.image/banner/app/app_1017.jpg) | ![APP Screenshot](.image/banner/app/app_1018.jpg) | ![APP Screenshot](.image/banner/app/app_1019.jpg) |
| ![APP Screenshot](.image/banner/app/app_1020.jpg) | ![APP Screenshot](.image/banner/app/app_1021.jpg) | ![APP Screenshot](.image/banner/app/app_1022.jpg) |
| ![APP Screenshot](.image/banner/app/app_2029.jpg) | ![APP Screenshot](.image/banner/app/app_2030.jpg) | ![APP Screenshot](.image/banner/app/app_2031.jpg) |

## 📞 Contact Information

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
Please follow our official account below first, then reach us via the technical exchange group or WeChat.
</p>

## 👥 Official Account

<div>
  <img src=".image/公众号.jpg" alt="Official Account" width="30%">
</div>

## 💬 Technical Exchange Group

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
After following the official account, scan the QR code below with WeChat to join the EasyAIoT technical exchange group.
</p>

<div>
  <img src=".image/交流群3群.jpg" alt="EasyAIoT Technical Exchange Group" width="30%">
</div>

## 💬 WeChat Contact

<p style="font-size: 14px; line-height: 1.8; color: #555; margin: 15px 0;">
After following the official account, scan the QR code below to add us as a WeChat friend for one-on-one communication.
</p>

<div>
  <img src=".image/微信联系方式.jpg" alt="WeChat Contact" width="200">
</div>

## 🪐 Knowledge Planet:

<p>
  <img src=".image/知识星球.jpg" alt="Knowledge Planet" width="30%">
</p>

## 💰 Sponsorship

<div>
    <img src=".image/微信支付.jpg" alt="WeChat Pay" width="30%" height="30%">
    <img src=".image/支付宝支付.jpg" alt="Alipay" width="30%" height="10%">
</div>

## 🤝 Contributing Guide

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
We welcome all forms of contributions! Whether you are a code developer, documentation writer, or issue reporter, your contribution will help make EasyAIoT better. Here are the main ways to contribute:
</p>

<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; margin: 20px 0;">

<div style="padding: 20px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">💻 Code Contribution</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Fork the project to your GitHub/Gitee account</li>
  <li>Create a feature branch (git checkout -b feature/AmazingFeature)</li>
  <li>Commit your changes (git commit -m 'Add some AmazingFeature')</li>
  <li>Push to the branch (git push origin feature/AmazingFeature)</li>
  <li>Open a Pull Request</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">📚 Documentation Contribution</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Improve existing documentation content</li>
  <li>Add usage examples and best practices</li>
  <li>Provide multilingual translations</li>
  <li>Fix documentation errors</li>
</ul>
</div>

<div style="padding: 20px; background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); border-radius: 10px; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
<h4 style="margin-top: 0; color: white; font-size: 18px;">🌟 Other Contribution Methods</h4>
<ul style="font-size: 14px; line-height: 1.8; margin: 10px 0; padding-left: 20px;">
  <li>Report and fix bugs</li>
  <li>Suggest feature improvements</li>
  <li>Participate in community discussions and help other developers</li>
  <li>Share usage experiences and case studies</li>
</ul>
</div>

</div>

## 🌟 Major Contributors

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
The following are outstanding contributors who have made major contributions to the EasyAIoT project. Their contributions have played a key role in promoting the project's development. We express our most sincere gratitude!
</p>

<table style="width: 100%; table-layout: fixed; border-collapse: collapse; margin: 20px 0; font-size: 14px; box-shadow: 0 2px 8px rgba(0,0,0,0.1);">
<thead>
<tr style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white;">
<th style="padding: 15px; text-align: left; font-weight: 600; border: 1px solid #e0e0e0; width: 32%; min-width: 9rem;">Contributor</th>
<th style="padding: 15px; text-align: left; font-weight: 600; border: 1px solid #e0e0e0;">Contribution</th>
</tr>
</thead>
<tbody>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>℡夏别</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Contributed Windows deployment documentation for the EasyAIoT project, providing a complete deployment guide for Windows platform users, greatly reducing the deployment difficulty in Windows environments, and enabling more users to easily use the EasyAIoT platform.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>YiYaYiYaho</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Contributed Mac container one-click deployment script for the EasyAIoT project, providing an automated deployment solution for Mac platform users, significantly simplifying the deployment process in Mac environments, and improving the deployment experience for developers and users.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>山寒</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Contributed Linux container deployment script for the EasyAIoT project, providing a containerized deployment solution for Linux platform users, achieving fast and reliable container deployment, and providing important guarantees for stable operation in production environments.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>玖零。</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Contributed Linux container deployment script for the EasyAIoT project, further improving the containerized deployment solution for Linux platforms, providing more options for users of different Linux distributions, and promoting the project's cross-platform deployment capabilities.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>爱吃小柚子</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT toward training that actually runs, stays stable, and stays easy to operate, systematically delivered multi-GPU training, checkpoint resume, and node-side deployment so on-site compute can be fully used and training jobs stay under control: servers can auto-detect and use all GPUs, and users can pick one or more cards on the training page instead of being stuck with a single visible GPU; common dataset formats and directory layouts are supported, large local datasets can be uploaded, and original data is kept after failed runs for quick retries—greatly cutting the cost of data prep and rework; training progress is visible, jobs can be stopped and resumed, avoiding lost results after interruptions or “stop” clicks that leave processes spinning in the background, with clear fallback and feedback when local or remote scheduling fails; also improved frontend GPU selection, resume, and stop-state display, and fixed false “publish failed” results, custom preview images being overwritten, model lookup by name/version not working, and dataset sync timeouts or conflicts—making the train–publish–use loop smoother and more reliable. Previously also led end-to-end GB28181 and AI workflow integration testing and dedicated image-clarity evaluation, providing a strong basis for reliable national-standard access and better viewing experience.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>Dark</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Contributed end-to-end integration of GB28181 for EasyAIoT in national-standard video surveillance, delivering video playback and PTZ (pan-tilt) control so that device access supports practical live preview and remote camera steering.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>machh</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Contributed to the EasyAIoT-Edge project by validating camera onboarding and AI capabilities end to end, and wiring these features into a coherent edge-side workflow.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>遗忘的星空</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Contributed to EasyAIoT's direct device onboarding by delivering a multi-vendor IP camera asset inventory and subnet scanner, supporting batch discovery and identification of Hikvision IPCs, NVRs, and related devices; improved batch search and one-click registration for directly connected devices across same-subnet and cross-subnet scenarios. Device access is implemented via native protocols, bypassing the Hikvision SDK and reducing reliance on the Hikvision platform—laying the groundwork for open, controllable large-scale camera onboarding.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>阿龙</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT in map visualization and spatial intelligence, independently contributed the complete implementation of Tianditu spatial visualization capabilities, covering national Tianditu basemap integration, camera and alarm device placement, map distribution views, location search and batch coordinate import, automatic alarm event mapping, person/vehicle trajectory tracking, and mobile device track playback—bringing the platform's "Tianditu spatial visualization and map-based analysis" capability from design to production-ready, usable form. Building on that, he further contributed forward-looking reference code for "drawing tracking trajectories along actual roads"—addressing the common pain point that raw capture-point connections cut straight across buildings and water and deviate from real movement paths. He proposed a technical approach that treats consecutive capture points as origin–destination pairs, queries the map route-planning service segment by segment to match passable roads (driving strategy for vehicles, walking strategy for persons) and overlays the road-snapped paths, together with key implementation references for parsing route-planning results and gracefully degrading unmatched segments. This upgrades person/vehicle trajectories from "two-point straight lines" to "street-level reconstruction," making spatial-temporal analysis conclusions far closer to real movement routes and markedly improving their readability, credibility, and practical value. His selfless sharing of a reusable reference implementation also cleared technical barriers for the community and greatly lowered the reproduction threshold for similar capabilities.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>雨落流殇</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT in ultra-large-scale streaming media delivery, contributed deployment and scheduling approaches for heterogeneous streaming media server clusters, proposing scalable solutions including multi-node pool coordination, decoupling of streaming from the business layer, and node registration scheduling—laying an important architectural foundation for the platform to support concurrent access of tens of thousands of camera streams with stable distribution and elastic scaling.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>常康</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT in intelligent transportation and vehicle management, independently contributed the license plate recognition algorithm and complete code implementation, covering plate detection, plate number and color recognition, double-layer plate merging and tilt/perspective correction, plate library management and multi-library sequential matching, one-click integration with algorithm tasks, and asynchronous matching—supporting mainstream plate types including blue, yellow, green, white, and new energy vehicle plates—bringing the platform's "license plate recognition and plate library management" capability from planning to production-ready, closed-loop application.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>Li</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT in youth developer community building and collaborative ecosystem development, demonstrated outstanding organizational leadership and rallying power by leading fellow students across campus to actively co-build the project, bringing together young talent and collective momentum to inject a continuous, enduring stream of growth energy into EasyAIoT; also made pivotal, irreplaceable contributions in project outreach, hands-on implementation, and cultivating the next generation of contributors.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>陈家林</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT in IoT device interoperability, industrial protocol access, and air–ground video fusion, delivered a closed loop for device commands and status so the platform can truly “send commands down, see status, and stay in control”; systematically contributed Modbus-TCP, Modbus-RTU, and OPC UA industrial protocol access—unified acquisition of Ethernet- and serial-side industrial devices and OPC UA nodes, with measurement read/write and thing-model mapping—so meters, sensors, PLCs, controllers and other industrial equipment data can be aggregated, monitored and linked on the platform, completing the key puzzle of “seeing the scene and hearing the devices”; also contributed DJI FlightHub dock and drone video integration, bringing aerial inspection into the unified video and alarm system, significantly expanding value in industrial data acquisition, production-line intelligence, wide-area patrol, emergency survey, and sky–ground collaborative sensing.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>空空</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT in camera direct-connect from “discoverable” to “production-ready,” closed critical gaps in authentication, channel sync, config changes, and multi-vendor stream URLs so the platform is deliverable on real NVR / multi-vendor sites: made device login work reliably so direct-connect devices can truly “log in and stay managed”; improved the post-NVR-sync streaming model so batch-synced channels play and scale; ensured access parameters remain maintainable; built stream URL rule libraries for common domestic camera brands and opened custom brand rules so heterogeneous devices can go live in one click without manual address trials—moving direct-connect from “devices can be scanned” to “login works, sync is accurate, configs can be changed, and multi-brand streams play,” laying a solid foundation for later PTZ and zoom controls.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>狗娃</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT toward "IoT data displayed on screen," proactively proposed the product vision of a visualization Board (drag-and-drop dashboard) module: traditional dashboards often require hand-written SQL for every screen and component, slowing delivery, making every change ripple across the stack, and leaving business users unable to self-serve. The Board approach puts charts, metrics, and layout on a drag-and-drop canvas and binds component variables directly to platform IoT thing-model metrics—real-time and historical values pulled from devices in one step, without bespoke queries per dashboard; campus situational awareness, production-line KPIs, equipment operations, and similar screens upgrade from "developers write SQL to get a screen" to "pick metrics, drag components, screen done," significantly shortening visualization delivery and turning IoT "data in the back office" into an operational "screens in the front office" capability. Previously also contributed sensor float data prediction, running-status property threshold configuration, threshold alarms with rule linkage, and one-screen running-status views for central-device associated sub-devices—closing the device operations loop of "predict—bound—alert—rule—one-screen control" so the device side can "see the numbers, govern the bounds, raise the alerts, and grasp the whole picture."</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>大老刘</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT in external communication and solution storytelling, contributed the illustrated introduction material <em>AI Video Surveillance Analytics Platform</em>, systematically presenting the platform's capability landscape and deployment value in AI video surveillance scenarios so that users, integrators, and partners can quickly grasp the positioning and key highlights—significantly improving outreach and business communication efficiency.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>刘兆中ᯤ⁵ᴳ</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT toward one-click macOS deployment, pioneered part of the Mac one-click deployment scripts—largely opening the main path of image pull, container orchestration, and environment precondition checks so that follow-on work only needed to close the “last mile.” His exploration clarified key nodes and risk points on the Mac deployment chain, substantially shortening the path to engineering completion, and remains an indispensable foundational contribution in taking macOS deployment from zero to usable.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>添旺</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT in cloud-edge collaborative video ingestion and AI analytics, independently delivered several pivotal capabilities that confront the core pain points of real-world edge delivery—“can't get cameras in, can't schedule right, doesn't truly run, can't look back”: pioneered edge camera ingress with algorithm-node affinity—IPC/NVR devices can designate an online edge node as their “ingress node,” so discovery, subnet scanning, ONVIF probing, and NVR channel enumeration all run locally on that node while source streams are pushed back to the control-plane media service for unified distribution and playback; cameras in branch sites or cross-segment/private networks no longer need direct reachability to the central platform to be onboarded and streamed, and algorithm tasks are automatically pinned to their cameras' ingress node so workloads never land on nodes that cannot reach the source stream. Diagnosed and fixed the critical defect where multiple algorithm tasks or multi-model pipelines on one camera left only a single channel effective—isolating inference chains with task-scoped stream identities, reusing one shared decode across concurrent tasks via a dedicated camera-source service, and propagating task identity through alerts and runtime status end to end—one camera can now stably run multiple algorithm tasks and multi-model detection (face + vehicle in the same frame) in parallel, guarded by regression tests over the long term. Also contributed tiered storage for edge recordings with unified event replay—recordings retained in tiers at the edge while alert events and video evidence stay searchable and replayable through one cloud-edge unified entry, closing the evidence loop from “event happened” to “proof in hand.” Together these markedly strengthen the platform's delivery certainty in complex real-world network environments and the trustworthiness of its AI analytics results.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>临海轩</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT's edge-box solution, generously contributed an RK3588 edge computing box, providing key hardware support for edge-side solution validation, performance evaluation, and real-scenario adaptation—enabling the edge-box solution to complete end-to-end validation and performance benchmarking on a flagship NPU-class compute platform, turning “will it run, how well, and for which scenarios” from assumptions into evidence-backed engineering conclusions, markedly accelerating its journey from validation to a replicable, deliverable production form, and adding significant value to the completeness and advancement of the project's edge capabilities. His open-source spirit—backing the project with real hardware and embodying sharing through action—is especially commendable. Our special thanks!</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>松香接地走</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT's RK3588 edge-side real-device validation and deployment, actively promoted real-hardware testing and issue feedback for RK3588, took part in on-device deployment verification and troubleshooting, and helped open up the end-to-end real-device path from environment deployment and video ingestion to inference execution—moving the RK3588 edge solution from “it can run” to “it runs reliably” on actual hardware and providing valuable hands-on experience for the engineering delivery and continuous improvement of the project's edge computing capabilities.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>墨者</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT on domestic edge computing platforms, provided real-device test environments for BM1684, Ascend 310B, and Ascend 310B1 and continuously carried out on-device validation. For BM1684, deeply participated in end-to-end integration across model conversion, inference execution, and platform deployment, actively reported real-environment issues, and helped locate and troubleshoot them—opening the end-to-end on-device path from environment deployment and video ingestion to inference alerts and moving the BM1684 edge solution from technical validation to real business-scenario deployment. For Ascend, helped bring up and install the Ascend 310B and 310B1 RUNTIME on real devices; both paths completed the full DVPP hardware decoding → NPU inference → HTTP callback chain with zero decoding and callback errors, and on-device alerts and heartbeats were verified through VIDEO interface replay, marking the Ascend edge solution as stably deployed in production on real hardware. Their solid frontline testing and continuous feedback have taken edge intelligence on domestic computing platforms from “it can run” to “stable and usable,” providing valuable practical support for the project's engineering deployment, industry-scenario adaptation, and business delivery of edge computing capabilities. Additionally, generously provided an NVIDIA GeForce RTX 3090 24 GB real-device test environment, enabling the team to complete end-to-end bring-up and validation of RUNTIME-NVIDIA on the RTX 3090 (Ampere · SM 8.6): set up CUDA 12.9, TensorRT 10.16, and FFmpeg NVDEC; built the runtime and FP16 engine; verified single-stream 720p30 and dual concurrent 1080p30 (H.264 + H.265) RTSP streams with zero queue drops and zero errors, with the dual-stream 30-second test decoding 1,835 frames and inferring 1,834 frames; and validated systemd service installation plus the /metrics and /stop control endpoints—establishing a reproducible, deliverable real-device acceptance baseline for RUNTIME-NVIDIA on 24 GB Ampere desktop/server-class GPUs.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>Nukez</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT's BM1688 edge computing direction, generously provided a BM1688 real-device server as an on-device testing environment, using this key hardware support to help the BM1688 edge solution achieve on-device deployment and end-to-end validation: the BM1688 RUNTIME was deployed to real hardware and passed acceptance of the complete video inference chain; H.264 and H.265 RTSP inputs were hardware-decoded through the VPU and preprocessed by BMCV; YOLOv8n produced person detection results on both TPU core 0 and core 1, with alert screenshots and heartbeat callbacks verified; and 1080p H.264 video streamed to SRS was successfully pulled back and decoded. This real-device validation opened the end-to-end BM1688 path from video ingestion, hardware decoding and preprocessing, dual-core TPU inference to alert delivery and video forwarding—moving the BM1688 edge solution on real hardware from “it can run” to “stable, usable, and deliverable,” effectively accelerating the path of domestic edge computing solutions from technical validation to real business-scenario deployment and large-scale delivery, which is of great value to the improvement of the project's edge computing capability system.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>小满藏舟</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT's stable deployment on Ascend 310B edge computing, provided Ascend 310B real-device environments such as Orange Pi AIpro 20T and continuously supported on-device testing, helping the project deliver several key stability improvements: added automatic fallback to FFmpeg software decoding when VDEC is unavailable (new decoder=auto|dvpp|ffmpeg option; software-decoded NV12 frames still go through DVPP VPC and AscendCL NPU inference, and preflight/--check-device now detects VDEC and prints configuration guidance), addressing VDEC firmware memory-mapping failures on certain image kernels; and fixed systemd startup failures caused by a missing HOME environment variable, which triggered aclrtSetDevice initialization errors (ACL_ERROR_RT_DEV_SETUP_ERROR), ensuring Ascend 310B can start and run reliably on real devices. This on-device validation moved the Ascend 310B solution from “works in specific environments” to “stable, usable, and deployable across environments,” significantly reducing field deployment and troubleshooting costs and providing valuable frontline practice support for the project's engineering deployment, device adaptation, and business delivery on Ascend edge computing platforms.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>子非渔</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Provided an NVIDIA GeForce RTX 5060 Ti graphics card so the EasyAIoT team could test RUNTIME-NVIDIA on real hardware, from RTSP ingestion and NVDEC hardware decoding through CUDA preprocessing, TensorRT inference, and HTTP alert delivery. In a 65-second test replaying one 640×480 stream at 10 FPS, the runtime decoded all 624 received frames and ran YOLOv8n on each, with no reported drops or errors. Teams can repeat this test before deployment to catch driver and inference software compatibility issues, guide GPU selection, and agree on acceptance criteria with customers, reducing on-site troubleshooting and rework.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>simon</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Provided an NVIDIA GeForce RTX 4090 D for testing RUNTIME-NVIDIA on a multi-GPU server. The team identified and resolved an issue that prevented NVDEC hardware decoding even though the container could see its assigned GPU. In a 60-second test with one 10 FPS RTSP stream, YOLOv8n processed all 600 frames with no drops or errors. A local HTTP receiver recorded 20 alerts and 22 heartbeats. Deployment teams can repeat this test with a customer’s container settings to verify decoding, detection, and alert delivery before arriving on site, reducing troubleshooting time and the risk of rollout delays. In addition, simon provided an Ascend 310B4 device for RUNTIME-ASCEND-310B testing and submitted multiple 310B4 adaptation and validation commits. On an Ascend310B4 (Orange Pi AIpro, CANN 7.0.0), the work completed preflight (ASCEND_PREFLIGHT_OK Ascend310B4 VDEC_OK), converted YOLOv8n to an OM targeting the exact SoC, and verified the full chain from DVPP VDEC hardware decoding through DVPP VPC/AIPP and AscendCL NPU inference to the HTTP control endpoints. All 269 frames of a 1080p H.264 video were decoded and inferred with zero decode errors at roughly 13.9 ms per frame, and vehicles were detected successfully. The work also covered VDEC channel 127 and auto selection, the FFmpeg software-decode fallback, and the systemd install/start/stop flow, and fixed POST /stop returning 400 for an empty request body. These real-device results turn Ascend 310B4 bring-up into a reproducible loop from SoC detection and model conversion to deployment acceptance, giving delivery teams a concrete basis for catching 310B4-specific compatibility issues before site work and reducing debugging and rework.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>core</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">Provided an NVIDIA Jetson AGX Orin edge device so the EasyAIoT team could adapt RUNTIME-NVIDIA to Jetson and test the full pipeline on the device. The team verified NVDEC hardware decoding, CUDA preprocessing and TensorRT FP16 inference with two concurrent 1080p RTSP streams at 30 fps each, one H.264 and one H.265. The runtime reported no queue drops or errors during the 30-second test. core also provided an NVIDIA GeForce RTX 2080 Ti graphics card for the team to build a YOLOv8n FP16 engine and test two RTSP streams concurrently. Over 25 seconds, inference averaged 29.96 fps for H.264 (1280×720) and 10 fps for H.265 (640×480). The runtime reported no queue drops or errors on either stream. A local HTTP test server received 25 alerts and 19 heartbeats in total. core also provided an Atlas 300V edge box (Phytium D2000, Kylin V10 ARM64, Ascend310P4 SoC) so the team could validate shared RUNTIME-ASCEND-310P support for Atlas 300V on real hardware. The team completed the runtime build and contract tests, converted YOLOv8n to an OM model with ATC, and verified DVPP VDEC hardware decoding, AscendCL inference, systemd service management and the /health endpoint on the device. The validation test decoded and inferred 984 frames with zero decode or inference errors, and preflight reported VDEC_OK. core also provided an RK3576 edge AI box (HZ-RK3576B38-CM, Rockchip RK3576) so the team could build and validate the independent RUNTIME-RK3576 module on real hardware. The team verified MPP hardware decoding, RGA preprocessing and dual-core RKNPU INT8 inference with two concurrent RTSP streams at about 15 fps each, with zero NPU failures and zero queue drops. A YOLOv8n INT8 benchmark reached 93.90 fps across the two NPU cores. core also provided an Atlas 300I Duo box (Hygon 3350, Kylin V10 x86, dual Ascend310P3 chips) so the team could build and validate the standalone RUNTIME-ASCEND-300I-DUO module on real hardware. The team completed the runtime build and contract tests, converted YOLOv8n to an OM model with ATC, and verified DVPP VDEC hardware decoding, AscendCL inference, concurrent operation across both chips, FFmpeg software-decode fallback, the /health endpoint and the /stop endpoint. In the dual-chip validation test, each chip decoded and inferred 984 frames with zero decode or inference errors, and preflight reported VDEC_OK for both chips.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>智能化弱电-叶生</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT's RK3568 edge computing platform, generously provided an RK3568 edge computing box as a real-device validation environment for the standalone RUNTIME-RK3568 module. On this box the team adapted RKNN Runtime 2.3.2 to the single-core RKNPU and completed the full MPP hardware decode → RGA preprocessing → RKNN INT8 inference pipeline, then validated systemd-managed dual-stream 640×360 15 FPS RTSP tasks and health checks: each stream ran steadily at about 15 FPS, NPU inference errors were 0, and the YOLOv8n INT8 benchmark reached 24.8 FPS against a 10 FPS target. This box provided key hardware support for end-to-end deployment, performance evaluation and validation of the standalone RK3568 runtime, establishing a reproducible, deliverable real-device validation loop on a domestic mid-range edge computing platform and adding significant value to EasyAIoT's edge computing lineup.</td>
</tr>
<tr>
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>刘帅</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT's support for the AMD hardware ecosystem and its heterogeneous compute coverage, contributed from scratch the complete implementation of dual AMD hardware inference runtimes (the standalone RUNTIME-AMD-GPU and RUNTIME-AMD-NPU modules): an end-to-end hardware-accelerated video path of RTSP pull → VAAPI hardware decode → HIP GPU preprocessing → ONNX Runtime inference → VAAPI H.264 hardware encode → RTMP push, with MIGraphX EP on the GPU side and VitisAI NPU EP on the NPU side; the runtime fails fast instead of falling back to CPU software processing when the hardware path is unavailable, and GPU inference and VAAPI encoding are serialized with in-process mutual exclusion to avoid MIGraphX/VAAPI concurrency conflicts. Also contributed dependency preparation, environment preflight, build and install scripts, systemd services, VIDEO cloud-side runtime target selection and per-module deployment regression tests, and completed end-to-end validation of both the GPU and NPU paths on an AMD Ryzen AI Max+ 395 (Strix Halo) reference machine (NPU single-stream YOLO11n full-frame inference at 25 fps, ~10.5 ms per frame with zero errors), making the platform one of the few open-source AI video solutions covering both AMD iGPU and XDNA NPU and significantly broadening the project's heterogeneous compute landscape.</td>
</tr>
<tr style="background-color: #f8f9fa;">
<td style="padding: 15px; border: 1px solid #e0e0e0; font-weight: 600; color: #2c3e50; width: 32%; min-width: 9rem;"><nobr>哒宰~🐾</nobr></td>
<td style="padding: 15px; border: 1px solid #e0e0e0; color: #444; line-height: 1.8;">To advance EasyAIoT's edge video analytics on domestic HiSilicon chips, contributed from scratch the complete implementation of the HiSilicon Hi3519DV500 / Hi3516DV500 SVP dual runtimes (the standalone RUNTIME-HI3519DV500 and RUNTIME-HI3516DV500 modules, merged via PR !117, 88 files and over 9,300 lines): an end-to-end hardware-accelerated video path of RTSP pull → MPP VDEC hardware decode → VPSS letterbox + AIPP → SVP ACL OM inference → MPP VENC H.264 hardware encode → RTMP push, with inference running on .om models converted by the HiSilicon ATC toolchain (YUV420SP AIPP input with fused DecBBox → Filter → Sort → NMS custom operators); under strict mode the runtime fails fast when the hardware path is unavailable instead of falling back to CPU inference or software encoding. Also contributed the model conversion pipelines for both HiSilicon targets in MODEL-CONVERTER, VIDEO cloud-side runtime target recognition and deployment orchestration, WEB task configuration and edge monitoring adaptations, deployment regression tests, and completed real-device validation on both the Hi3519DV500 and Hi3516DV500 boards (decode, inference, encode and RTMP streaming all working end to end with zero errors), filling the platform's gap in HiSilicon SVP compute support and significantly expanding its domestic edge compute matrix. In addition, 哒宰~🐾 provided physical D-Robotics RDK X5 (Sunrise 5) hardware for adaptation and integration, directly supporting end-to-end bring-up and business-scenario validation of the Sunrise 5 runtime, model conversion, and VIDEO/WEB/DEVICE integration; this key hardware support helped the platform complete its domestic edge AI compute portfolio and deliver a practical RDK X5 business solution, making a major business and ecosystem contribution to the project.</td>
</tr>
</tbody>
</table>

<p style="font-size: 14px; line-height: 1.8; color: #2c3e50; font-weight: 500; margin: 20px 0; padding: 15px; background-color: #e8f4f8; border-left: 4px solid #3498db; border-radius: 4px;">
<strong>Special Thanks</strong>: The above contributors have advanced EasyAIoT in cross-platform deployment documentation and scripts, foundational macOS one-click deployment scripting and path exploration, national-standard video capability delivery and AI integration verification, multi-GPU training and checkpoint resume, multi-vendor camera direct discovery and batch onboarding, Tianditu spatial visualization, road-snapped trajectory reconstruction reference implementation, heterogeneous streaming media cluster deployment and scheduling, license plate recognition algorithm and complete implementation, EasyAIoT-Edge end-to-end edge-side integration, campus developer community organization and youth collaborative ecosystem building, IoT device uplink/downlink closed loop and DJI FlightHub aerial view integration, Modbus-TCP / Modbus-RTU / OPC UA industrial protocol access, the production-ready closed loop of camera direct-connect from discovery through login/sync/config/multi-brand streaming, the drag-and-drop Board vision with IoT metric real-time/historical value integration, sensor float data prediction with threshold alarm rules plus one-screen running-status views for central-device associated sub-devices, and illustrated introduction materials for the AI video surveillance analytics platform, edge camera ingress with algorithm-node affinity, isolation of multi-task/multi-model inference on the same camera, and tiered edge recording storage with unified event replay, plus real-device RK3588 testing and issue feedback that helped deliver end-to-end on-device deployment, BM1684 real-device testing and business-scenario deployment validation, the key hardware support of a contributed BM1688 real-device server and its contribution to end-to-end deployment validation, Ascend 310B/310B1 real-device deployment and end-to-end validation, Ascend 310B real-device environment support and stability improvement validation, hardware support for the RK3588 edge box, the RTX 5060 Ti and RTX 4090 D graphics cards that enabled end-to-end testing of RUNTIME-NVIDIA, the Jetson AGX Orin device and RTX 2080 Ti graphics card that core provided for dual-stream decoding and inference tests, the Atlas 300V edge box (Phytium D2000, Kylin V10 ARM64, Ascend310P4) that core provided for real-device validation of the shared Ascend 310P / Atlas 300V runtime, the RK3576 edge AI box that core provided for real-device validation of the independent RUNTIME-RK3576 module, the Atlas 300I Duo box (Hygon 3350, Kylin V10 x86, dual Ascend310P3) that core provided for end-to-end validation of RUNTIME-ASCEND-300I-DUO including dual-chip operation, and the Ascend 310B4 device and multiple 310B4 adaptation and validation commits that simon provided, and the RK3568 edge box that 智能化弱电-叶生 provided for end-to-end real-device validation of the standalone RUNTIME-RK3568 runtime, and the NVIDIA GeForce RTX 3090 graphics card and real-device server that 墨者 provided for end-to-end validation of RUNTIME-NVIDIA on RTX 3090 (SM 8.6), and the complete AMD GPU and Ryzen AI NPU dual-hardware inference runtime implementation that 刘帅 contributed with end-to-end GPU/NPU validation on a Strix Halo reference machine, and the complete HiSilicon Hi3519DV500/Hi3516DV500 SVP dual-hardware runtime implementation that 哒宰~🐾 contributed with end-to-end real-device validation on both boards, as well as the RDK X5 (Sunrise 5) real hardware that enabled end-to-end Sunrise 5 integration and business-scenario validation. Their professionalism and selfless dedication are worthy of our learning and respect. Once again, we express our most sincere gratitude to these outstanding contributors! 🙏
</p>

## 💝 Open Source Guardians

Sustaining an open-source project takes more than code and documentation. During the days when EasyAIoT's compute resources were most strained and the project was on the brink of stalling, the following individuals stepped forward with tangible financial support that gave the project the momentum it needed to keep going. You may never have submitted a single line of code, yet every act of trust and support helped EasyAIoT cross its hardest hurdles and continue to evolve. As long as people use it and stand behind it, the open-source ecosystem deserves to go further; what EasyAIoT has achieved today would not have been possible without these companions who reached out at critical moments. We extend our deepest respect and gratitude to every friend who lent a hand. The following rankings are in no particular order:

<table>
  <tbody>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/lysss.jpg" width="80px;" alt="lysss"/><br /><sub><b>lysss</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Sean-宋阳.jpg" width="80px;" alt="Sean-宋阳"/><br /><sub><b>Sean-宋阳</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/XYZ.jpg" width="80px;" alt="XYZ"/><br /><sub><b>XYZ</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/大虚子民🎼.jpg" width="80px;" alt="大虚子民🎼"/><br /><sub><b>大虚子民🎼</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/哈兰葱.jpg" width="80px;" alt="哈兰葱"/><br /><sub><b>哈兰葱</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/曲超.jpg" width="80px;" alt="曲超"/><br /><sub><b>曲超</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/李雪汉.jpg" width="80px;" alt="李雪汉"/><br /><sub><b>李雪汉</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/梦影·清之韵.jpg" width="80px;" alt="梦影·清之韵"/><br /><sub><b>梦影·清之韵</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/dasic.png" width="80px;" alt="dasic"/><br /><sub><b>dasic</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/战刀.jpg" width="80px;" alt="战刀"/><br /><sub><b>战刀</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/禾一虫.jpg" width="80px;" alt="禾一虫"/><br /><sub><b>禾一虫</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/钟意月月🍹.jpg" width="80px;" alt="钟意月月🍹"/><br /><sub><b>钟意月月🍹</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/山人.jpg" width="80px;" alt="山人"/><br /><sub><b>山人</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/林大侠.jpg" width="80px;" alt="林大侠"/><br /><sub><b>林大侠</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/core.jpg" width="80px;" alt="core"/><br /><sub><b>core</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/王亚鹏.jpg" width="80px;" alt="王亚鹏"/><br /><sub><b>王亚鹏</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/今早好大雾.jpg" width="80px;" alt="今早好大雾"/><br /><sub><b>今早好大雾</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/头像飞鱼.jpg" width="80px;" alt="头像飞鱼"/><br /><sub><b>头像飞鱼</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/simon.jpg" width="80px;" alt="simon"/><br /><sub><b>simon</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/万博览.jpg" width="80px;" alt="万博览"/><br /><sub><b>万博览</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/董永乐.jpg" width="80px;" alt="董永乐"/><br /><sub><b>董永乐</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/℡夏别.jpg" width="80px;" alt="℡夏别"/><br /><sub><b>℡夏别</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/wangqiqi" target="_blank"><img src="./.image/open-source-guardian/周金旺.jpg" width="80px;" alt="周金旺"/><br /><sub><b>周金旺</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/无忧.jpg" width="80px;" alt="无忧"/><br /><sub><b>无忧</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/许多.jpg" width="80px;" alt="许多"/><br /><sub><b>许多</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/王军.jpg" width="80px;" alt="王军"/><br /><sub><b>王军</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/子非鱼.png" width="80px;" alt="子非鱼"/><br /><sub><b>子非鱼</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/苏州小朱.jpg" width="80px;" alt="苏州小朱"/><br /><sub><b>苏州小朱</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/空白.jpg" width="80px;" alt=""/><br /><sub><b></b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/HuaZy.jpg" width="80px;" alt="HuaZy"/><br /><sub><b>HuaZy</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/越南打印机网络监控电脑门禁何工.jpg" width="80px;" alt="越南打印机网络监控电脑门禁何工"/><br /><sub><b>越南打印机网络监控电脑门禁何工</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/熊勇辉.jpg" width="80px;" alt="熊勇辉"/><br /><sub><b>熊勇辉</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/旭.jpg" width="80px;" alt="旭"/><br /><sub><b>旭</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/心远.jpg" width="80px;" alt="心远"/><br /><sub><b>心远</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Mr.Peng.jpg" width="80px;" alt="Mr.Peng"/><br /><sub><b>Mr.Peng</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/舒韩春💭成都云速广告💭.jpg" width="80px;" alt="舒韩春💭成都云速广告💭"/><br /><sub><b>舒韩春💭成都云速广告💭</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/前进!.png" width="80px;" alt="前进!"/><br /><sub><b>前进!</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/永恒.png" width="80px;" alt="永恒"/><br /><sub><b>永恒</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Catwings.png" width="80px;" alt="Catwings"/><br /><sub><b>Catwings</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/刘振达.png" width="80px;" alt="刘振达"/><br /><sub><b>刘振达</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/雷沛奇.png" width="80px;" alt="雷沛奇"/><br /><sub><b>雷沛奇</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/CSL.png" width="80px;" alt="CSL"/><br /><sub><b>CSL</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/自胜.png" width="80px;" alt="自胜"/><br /><sub><b>自胜</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/朱江山.png" width="80px;" alt="朱江山"/><br /><sub><b>朱江山</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/安.png" width="80px;" alt="安"/><br /><sub><b>安</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/简单.png" width="80px;" alt="简单"/><br /><sub><b>简单</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/郝艳军.png" width="80px;" alt="郝艳军"/><br /><sub><b>郝艳军</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Star&Li.png" width="80px;" alt="Star&Li"/><br /><sub><b>Star&Li</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/工体东路.png" width="80px;" alt="工体东路"/><br /><sub><b>工体东路</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Sunder..png" width="80px;" alt="Sunder."/><br /><sub><b>Sunder.</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/程亮🌟.png" width="80px;" alt="程亮🌟"/><br /><sub><b>程亮🌟</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/should.png" width="80px;" alt="should"/><br /><sub><b>should</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/黄国洪.png" width="80px;" alt="黄国洪"/><br /><sub><b>黄国洪</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Holmesian.png" width="80px;" alt="Holmesian"/><br /><sub><b>Holmesian</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Issac.png" width="80px;" alt="Issac"/><br /><sub><b>Issac</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/习惯.png" width="80px;" alt="习惯"/><br /><sub><b>习惯</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/黄杰.png" width="80px;" alt="黄杰"/><br /><sub><b>黄杰</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/唐智灵.png" width="80px;" alt="唐智灵"/><br /><sub><b>唐智灵</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/巴波儿奔🇨🇳.png" width="80px;" alt="巴波儿奔🇨🇳"/><br /><sub><b>巴波儿奔🇨🇳</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/冯振华.png" width="80px;" alt="冯振华"/><br /><sub><b>冯振华</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/风清扬.png" width="80px;" alt="风清扬"/><br /><sub><b>风清扬</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/take your time or.png" width="80px;" alt="take your time or"/><br /><sub><b>take your time or</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Rising徐.png" width="80px;" alt="Rising徐"/><br /><sub><b>Rising徐</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Mr.G.png" width="80px;" alt="Mr.G"/><br /><sub><b>Mr.G</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/吴翕然.png" width="80px;" alt="吴翕然"/><br /><sub><b>吴翕然</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/蓝天白云.png" width="80px;" alt="蓝天白云"/><br /><sub><b>蓝天白云</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Charlie.png" width="80px;" alt="Charlie"/><br /><sub><b>Charlie</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/胖哥.png" width="80px;" alt="胖哥"/><br /><sub><b>胖哥</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/王宪芳.png" width="80px;" alt="王宪芳"/><br /><sub><b>王宪芳</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/lk.png" width="80px;" alt="lk"/><br /><sub><b>lk</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/阿旺.png" width="80px;" alt="阿旺*"/><br /><sub><b>阿旺*</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/🍃一笑奈何🍃.png" width="80px;" alt="🍃一笑奈何🍃"/><br /><sub><b>🍃一笑奈何🍃</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/刘召.png" width="80px;" alt="刘召"/><br /><sub><b>刘召</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/🍻Jamie.png" width="80px;" alt="🍻Jamie"/><br /><sub><b>🍻Jamie</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/薛磊.png" width="80px;" alt="薛磊"/><br /><sub><b>薛磊</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Jack.png" width="80px;" alt="Jack"/><br /><sub><b>Jack</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/啊这.png" width="80px;" alt="啊这"/><br /><sub><b>啊这</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/在希望德田野上.png" width="80px;" alt="在希望德田野上"/><br /><sub><b>在希望德田野上</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/莫建民.png" width="80px;" alt="莫建民"/><br /><sub><b>莫建民</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/马景祥.png" width="80px;" alt="马景祥"/><br /><sub><b>马景祥</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/谭远彪.png" width="80px;" alt="谭远彪"/><br /><sub><b>谭远彪</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/一杯陈豆浆🥲🥲.png" width="80px;" alt="一杯陈豆浆🥲🥲"/><br /><sub><b>一杯陈豆浆🥲🥲</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/chen.png" width="80px;" alt="chen"/><br /><sub><b>chen</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/xingzhedu2030.png" width="80px;" alt="xingzhedu2030"/><br /><sub><b>xingzhedu2030</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/machh.png" width="80px;" alt="machh"/><br /><sub><b>machh</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/开炫🍊🍊🍊.png" width="80px;" alt="开炫🍊🍊🍊"/><br /><sub><b>开炫🍊🍊🍊</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Dark.png" width="80px;" alt="Dark"/><br /><sub><b>Dark</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/A-Tree.png" width="80px;" alt="A-Tree"/><br /><sub><b>A-Tree</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/陈.png" width="80px;" alt="陈"/><br /><sub><b>陈</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/月半.png" width="80px;" alt="月半"/><br /><sub><b>月半</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/吴军.png" width="80px;" alt="吴军"/><br /><sub><b>吴军</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/青衫.png" width="80px;" alt="青衫"/><br /><sub><b>青衫</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/梓淇東來.png" width="80px;" alt="梓淇東來"/><br /><sub><b>梓淇東來</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/潇潇.png" width="80px;" alt="潇潇"/><br /><sub><b>潇潇</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/依依.png" width="80px;" alt="依依"/><br /><sub><b>依依</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/金·郁金香.png" width="80px;" alt="金·郁金香"/><br /><sub><b>金·郁金香</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/David.png" width="80px;" alt="David"/><br /><sub><b>David</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/榕德天锐-邱国城.png" width="80px;" alt="榕德天锐-邱国城"/><br /><sub><b>榕德天锐-邱国城</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Wzs.png" width="80px;" alt="Wzs"/><br /><sub><b>Wzs</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/张军伟.png" width="80px;" alt="张军伟"/><br /><sub><b>张军伟</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/菜rainbow狗.png" width="80px;" alt="菜rainbow狗"/><br /><sub><b>菜rainbow狗</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/闻达.png" width="80px;" alt="闻达"/><br /><sub><b>闻达</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/银之匙.png" width="80px;" alt="银之匙"/><br /><sub><b>银之匙</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/命中注定.png" width="80px;" alt="命中注定"/><br /><sub><b>命中注定</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/..png" width="80px;" alt="..."/><br /><sub><b>...</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/爱吃小柚子.png" width="80px;" alt="爱吃小柚子"/><br /><sub><b>爱吃小柚子</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/草原雄鹰.png" width="80px;" alt="草原雄鹰"/><br /><sub><b>草原雄鹰</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/顺流致远.png" width="80px;" alt="顺流致远"/><br /><sub><b>顺流致远</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/香草口味.png" width="80px;" alt="香草口味"/><br /><sub><b>香草口味</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/雨落流殇.png" width="80px;" alt="雨落流殇"/><br /><sub><b>雨落流殇</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/弱电安防.png" width="80px;" alt="弱电安防"/><br /><sub><b>弱电安防</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/山里人.png" width="80px;" alt="山里人"/><br /><sub><b>山里人</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/诗如画.png" width="80px;" alt="诗如画"/><br /><sub><b>诗如画</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/星空🌃.png" width="80px;" alt="星空🌃"/><br /><sub><b>星空🌃</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/楠哥.png" width="80px;" alt="楠哥"/><br /><sub><b>楠哥</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/蜗牛.png" width="80px;" alt="蜗牛"/><br /><sub><b>蜗牛</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/大周.png" width="80px;" alt="大周"/><br /><sub><b>大周</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/歌德de花烛.png" width="80px;" alt="歌德de花烛"/><br /><sub><b>歌德de花烛</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/noname.png" width="80px;" alt="noname"/><br /><sub><b>noname</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/兔子.png" width="80px;" alt="兔子"/><br /><sub><b>兔子</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/ThinkInStack.png" width="80px;" alt="ThinkInStack"/><br /><sub><b>ThinkInStack</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/Louis.png" width="80px;" alt="Louis"/><br /><sub><b>Louis</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/胡首凡 梯控门禁五方对讲.png" width="80px;" alt="胡首凡 梯控门禁五方对讲"/><br /><sub><b>胡首凡 梯控门禁五方对讲</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/袁建华.png" width="80px;" alt="袁建华"/><br /><sub><b>袁建华</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/空空.png" width="80px;" alt="空空"/><br /><sub><b>空空</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/阿涛.png" width="80px;" alt="阿涛"/><br /><sub><b>阿涛</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/NULL.png" width="80px;" alt="NULL"/><br /><sub><b>NULL</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/一片天.png" width="80px;" alt="一片天"/><br /><sub><b>一片天</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/小满藏舟.png" width="80px;" alt="小满藏舟"/><br /><sub><b>小满藏舟</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/M.png" width="80px;" alt="M"/><br /><sub><b>M</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/舍得.png" width="80px;" alt="舍得"/><br /><sub><b>舍得</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/默者.png" width="80px;" alt="默者"/><br /><sub><b>默者</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/火车叨位去、.png" width="80px;" alt="火车叨位去、"/><br /><sub><b>火车叨位去、</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/payne.png" width="80px;" alt="payne"/><br /><sub><b>payne</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/滕虎.png" width="80px;" alt="滕虎"/><br /><sub><b>滕虎</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/天天.png" width="80px;" alt="天天"/><br /><sub><b>天天</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/王超.png" width="80px;" alt="王超"/><br /><sub><b>王超</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/南北.png" width="80px;" alt="南北"/><br /><sub><b>南北</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/最后的轻语.png" width="80px;" alt="最后的轻语"/><br /><sub><b>最后的轻语</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/西乡一粒沙.png" width="80px;" alt="西乡一粒沙"/><br /><sub><b>西乡一粒沙</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/yang.png" width="80px;" alt="yang"/><br /><sub><b>yang</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/何行者.png" width="80px;" alt="何行者"/><br /><sub><b>何行者</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/在路上.png" width="80px;" alt="在路上"/><br /><sub><b>在路上</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/ANDY.png" width="80px;" alt="ANDY"/><br /><sub><b>ANDY</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/冯.png" width="80px;" alt="冯"/><br /><sub><b>冯</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/忘记时间.png" width="80px;" alt="忘记时间"/><br /><sub><b>忘记时间</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/A许庆.png" width="80px;" alt="A许庆"/><br /><sub><b>A许庆</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/刘兆中📶⁵ᴳ.png" width="80px;" alt="刘兆中📶⁵ᴳ"/><br /><sub><b>刘兆中📶⁵ᴳ</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/莫斯克.png" width="80px;" alt="莫斯克"/><br /><sub><b>莫斯克</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/open-source-guardian/赵欢.png" width="80px;" alt="赵欢"/><br /><sub><b>赵欢</b></sub></a></td>
    </tr>
  </tbody>
</table>

## 🏆 Best Practitioners

They are the pioneers who push EasyAIoT from "usable" to "easy to use and use well" — the following individuals have completed EasyAIoT project deployment or business scenario implementation. Their exploration and achievements set replicable and referable benchmarks for the community. We extend our highest respect and heartfelt congratulations to these outstanding practitioners! The following rankings are in no particular order:

<table>
  <tbody>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/℡夏别.jpg" width="80px;" alt="℡夏别"/><br /><sub><b>℡夏别</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/YiYaYiYaho.jpg" width="80px;" alt="YiYaYiYaho"/><br /><sub><b>YiYaYiYaho</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/冯.jpg" width="80px;" alt="冯"/><br /><sub><b>冯</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/在希望德田野上.jpg" width="80px;" alt="在希望德田野上"/><br /><sub><b>在希望德田野上</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/漠然.png" width="80px;" alt="漠然"/><br /><sub><b>漠然</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/爱吃小柚子.jpg" width="80px;" alt="爱吃小柚子"/><br /><sub><b>爱吃小柚子</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/Wzs.jpg" width="80px;" alt="Wzs"/><br /><sub><b>Wzs</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/Dark.jpg" width="80px;" alt="Dark"/><br /><sub><b>Dark</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/best-practitioner/刘延波.jpg" width="80px;" alt="刘延波"/><br /><sub><b>刘延波</b></sub></a></td>
    </tr>
  </tbody>
</table>

## 🙏 Acknowledgements

Thanks to the following contributors for code, feedback, donations, and support (in no particular order):
<table>
  <tbody>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/默者.png" width="80px;" alt="默者"/><br /><sub><b>默者</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/小满藏舟.png" width="80px;" alt="小满藏舟"/><br /><sub><b>小满藏舟</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/空空.png" width="80px;" alt="空空"/><br /><sub><b>空空</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/chen_jialin123" target="_blank"><img src="./.image/sponsor/陈家林.png" width="80px;" alt="陈家林"/><br /><sub><b>陈家林</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/NULL.png" width="80px;" alt="NULL"/><br /><sub><b>NULL</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/陈勇至.jpg" width="80px;" alt="陈勇至"/><br /><sub><b>陈勇至</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Dark.jpg" width="80px;" alt="Dark"/><br /><sub><b>Dark</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/machh" target="_blank"><img src="./.image/sponsor/machh.jpg" width="80px;" alt="machh"/><br /><sub><b>machh</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/三块两毛四.jpg" width="80px;" alt="三块两毛四"/><br /><sub><b>三块两毛四</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/物语晨水²⁰²⁶.jpg" width="80px;" alt="物语晨水²⁰²⁶"/><br /><sub><b>物语晨水²⁰²⁶</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/L_Z_M" target="_blank"><img src=".image/sponsor/玖零。.jpg" width="80px;" alt="玖零。"/><br /><sub><b>玖零。</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/36436022" target="_blank"><img src=".image/sponsor/金鸿伟.jpg" width="80px;" alt="金鸿伟"/><br /><sub><b>金鸿伟</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/cnlijf" target="_blank"><img src="./.image/sponsor/李江峰.jpg" width="80px;" alt="李江峰"/><br /><sub><b>李江峰</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src=".image/sponsor/Best%20Yao.jpg" width="80px;" alt="Best Yao"/><br /><sub><b>Best Yao</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/weiloser" target="_blank"><img src=".image/sponsor/无为而治.jpg" width="80px;" alt="无为而治"/><br /><sub><b>无为而治</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/shup092_admin" target="_blank"><img src="./.image/sponsor/shup.jpg" width="80px;" alt="shup"/><br /><sub><b>shup</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/gampa" target="_blank"><img src="./.image/sponsor/也许.jpg" width="80px;" alt="也许"/><br /><sub><b>也许</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/leishaozhuanshudi" target="_blank"><img src="./.image/sponsor/⁰ʚᦔrꫀꪖꪑ⁰ɞ%20..jpg" width="80px;" alt="⁰ʚᦔrꫀꪖꪑ⁰ɞ ."/><br /><sub><b>⁰ʚᦔrꫀꪖꪑ⁰ɞ .</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/fateson" target="_blank"><img src="./.image/sponsor/逆.jpg" width="80px;" alt="逆"/><br /><sub><b>逆</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/dongGezzz_admin" target="_blank"><img src="./.image/sponsor/廖东旺.jpg" width="80px;" alt="廖东旺"/><br /><sub><b>廖东旺</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/huangzhen1993" target="_blank"><img src="./.image/sponsor/黄振.jpg" width="80px;" alt="黄振"/><br /><sub><b>黄振</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/fengchunshen" target="_blank"><img src="./.image/sponsor/春生.jpg" width="80px;" alt="春生"/><br /><sub><b>春生</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/mrfox_wang" target="_blank"><img src="./.image/sponsor/贵阳王老板.jpg" width="80px;" alt="贵阳王老板"/><br /><sub><b>贵阳王老板</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/haobaby" target="_blank"><img src="./.image/sponsor/hao_chen.jpg" width="80px;" alt="hao_chen"/><br /><sub><b>hao_chen</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/finalice" target="_blank"><img src="./.image/sponsor/尽千.jpg" width="80px;" alt="尽千"/><br /><sub><b>尽千</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/yuer629" target="_blank"><img src="./.image/sponsor/yuer629.jpg" width="80px;" alt="yuer629"/><br /><sub><b>yuer629</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/cai-peikai/ai-project" target="_blank"><img src="./.image/sponsor/kong.jpg" width="80px;" alt="kong"/><br /><sub><b>kong</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/HB1731276584" target="_blank"><img src="./.image/sponsor/岁月静好.jpg" width="80px;" alt="岁月静好"/><br /><sub><b>岁月静好</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/hy5128" target="_blank"><img src="./.image/sponsor/Kunkka.jpg" width="80px;" alt="Kunkka"/><br /><sub><b>Kunkka</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/guo-dida" target="_blank"><img src="./.image/sponsor/灬.jpg" width="80px;" alt="灬"/><br /><sub><b>灬</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/XyhBill" target="_blank"><img src="./.image/sponsor/Mr.LuCkY.jpg" width="80px;" alt="Mr.LuCkY"/><br /><sub><b>Mr.LuCkY</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/timeforeverz" target="_blank"><img src="./.image/sponsor/泓.jpg" width="80px;" alt="泓"/><br /><sub><b>泓</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/mySia" target="_blank"><img src="./.image/sponsor/i.jpg" width="80px;" alt="i"/><br /><sub><b>i</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/依依.jpg" width="80px;" alt="依依"/><br /><sub><b>依依</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/sunbirder" target="_blank"><img src="./.image/sponsor/小菜鸟先飞.jpg" width="80px;" alt="小菜鸟先飞"/><br /><sub><b>小菜鸟先飞</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/mmy0" target="_blank"><img src="./.image/sponsor/追溯未来-_-.jpg" width="80px;" alt="追溯未来"/><br /><sub><b>追溯未来</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/ccqingshan" target="_blank"><img src="./.image/sponsor/青衫.jpg" width="80px;" alt="青衫"/><br /><sub><b>青衫</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/jiangchunJava" target="_blank"><img src="./.image/sponsor/Fae.jpg" width="80px;" alt="Fae"/><br /><sub><b>Fae</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/huang-xiangtai" target="_blank"><img src="./.image/sponsor/憨憨.jpg" width="80px;" alt="憨憨"/><br /><sub><b>憨憨</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/gu-beichen-starlight" target="_blank"><img src="./.image/sponsor/文艺小青年.jpg" width="80px;" alt="文艺小青年"/><br /><sub><b>文艺小青年</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/zhangnanchao" target="_blank"><img src="./.image/sponsor/lion.jpg" width="80px;" alt="lion"/><br /><sub><b>lion</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/yupccc" target="_blank"><img src="./.image/sponsor/汪汪队立大功.jpg" width="80px;" alt="汪汪队立大功"/><br /><sub><b>汪汪队立大功</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/wcjjjjjjj" target="_blank"><img src="./.image/sponsor/wcj.jpg" width="80px;" alt="wcj"/><br /><sub><b>wcj</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/hufanglei" target="_blank"><img src="./.image/sponsor/🌹怒放de生命😋.jpg" width="80px;" alt="怒放de生命"/><br /><sub><b>怒放de生命</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/juyunsuan" target="_blank"><img src="./.image/sponsor/蓝速传媒.jpg" width="80px;" alt="蓝速传媒"/><br /><sub><b>蓝速传媒</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/achieve275" target="_blank"><img src="./.image/sponsor/Achieve_Xu.jpg" width="80px;" alt="Achieve_Xu"/><br /><sub><b>Achieve_Xu</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/nicholasld" target="_blank"><img src="./.image/sponsor/NicholasLD.jpg" width="80px;" alt="NicholasLD"/><br /><sub><b>NicholasLD</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/ADVISORYZ" target="_blank"><img src=".image/sponsor/ADVISORYZ.jpg" width="80px;" alt="ADVISORYZ"/><br /><sub><b>ADVISORYZ</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/dongxinji" target="_blank"><img src="./.image/sponsor/take%20your%20time%20or.jpg" width="80px;" alt="take your time or"/><br /><sub><b>take your time or</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/xu756" target="_blank"><img src="./.image/sponsor/碎碎念..jpg" width="80px;" alt="碎碎念."/><br /><sub><b>碎碎念.</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/lwisme" target="_blank"><img src="./.image/sponsor/北街.jpg" width="80px;" alt="北街"/><br /><sub><b>北街</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/yu-xinyan71" target="_blank"><img src="./.image/sponsor/Dorky%20TAT.jpg" width="80px;" alt="Dorky TAT"/><br /><sub><b>Dorky TAT</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/chenxiaohong" target="_blank"><img src=".image/sponsor/右耳向西.jpg" width="80px;" alt="右耳向西"/><br /><sub><b>右耳向西</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://github.com/派大星" target="_blank"><img src="./.image/sponsor/派大星.jpg" width="80px;" alt="派大星"/><br /><sub><b>派大星</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/wz_vue_gitee_181" target="_blank"><img src="./.image/sponsor/棒槌🧿🍹🍹🧿.jpg" width="80px;" alt="棒槌🧿🍹🍹🧿"/><br /><sub><b>棒槌</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/nctwo" target="_blank"><img src=".image/sponsor/信微输传助手.jpg" width="80px;" alt="信微输传助手"/><br /><sub><b>信微输传助手</b></sub></a></td>
    </tr>
    <tr>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/l9999_admin" target="_blank"><img src=".image/sponsor/一往无前.jpg" width="80px;" alt="一往无前"/><br /><sub><benen>一往无前</benen></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/stenin" target="_blank"><img src="./.image/sponsor/Charon.jpg" width="80px;" alt="Charon"/><br /><sub><b>Charon</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/zhao-yihuiwifi" target="_blank"><img src="./.image/sponsor/赵WIFI..jpg" width="80px;" alt="赵WIFI."/><br /><sub><b>赵WIFI.</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/Yang619" target="_blank"><img src="./.image/sponsor/Chao..jpg" width="80px;" alt="Chao."/><br /><sub><b>Chao.</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/lcrsd123" target="_blank"><img src=".image/sponsor/城市稻草人.jpg" width="80px;" alt="城市稻草人"/><br /><sub><b>城市稻草人</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/Mo_bai1016" target="_blank"><img src=".image/sponsor/Bug写手墨白.jpg" width="80px;" alt="Bug写手墨白"/><br /><sub><b>Bug写手墨白</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/kevinosc_admin" target="_blank"><img src=".image/sponsor/kevin.jpg" width="80px;" alt="kevin"/><br /><sub><b>kevin</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/lhyicn" target="_blank"><img src=".image/sponsor/童年.jpg" width="80px;" alt="童年"/><br /><sub><b>童年</b></sub></a></td>
      <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/dubai100" target="_blank"><img src="./.image/sponsor/sherry金.jpg" width="80px;" alt="sherry金"/><br /><sub><b>sherry金</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/℡夏别.jpg" width="80px;" alt="℡夏别"/><br /><sub><b>℡夏别</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/翠翠草原.jpg" width="80px;" alt="翠翠草原"/><br /><sub><b>翠翠草原</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/慕容曦.jpg" width="80px;" alt="慕容曦"/><br /><sub><b>慕容曦</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Tyrion.jpg" width="80px;" alt="Tyrion"/><br /><sub><b>Tyrion</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/大漠孤烟.jpg" width="80px;" alt="大漠孤烟"/><br /><sub><b>大漠孤烟</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Return.jpg" width="80px;" alt="Return"/><br /><sub><b>Return</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/一杯拿铁.jpg" width="80px;" alt="一杯拿铁"/><br /><sub><b>一杯拿铁</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Thuri.jpg" width="80px;" alt="Thuri"/><br /><sub><b>Thuri</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Liu.jpg" width="80px;" alt="Liu"/><br /><sub><b>Liu</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/三金.jpg" width="80px;" alt="三金"/><br /><sub><b>三金</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/ZPort.jpg" width="80px;" alt="ZPort"/><br /><sub><b>ZPort</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Li.jpg" width="80px;" alt="Li"/><br /><sub><b>Li</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/嘉树.jpg" width="80px;" alt="嘉树"/><br /><sub><b>嘉树</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/俊采星驰.jpg" width="80px;" alt="俊采星驰"/><br /><sub><b>俊采星驰</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/oi.jpg" width="80px;" alt="oi"/><br /><sub><b>oi</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/ZhangY_000.jpg" width="80px;" alt="ZhangY_000"/><br /><sub><b>ZhangY_000</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/℡夏别.jpg" width="80px;" alt="℡夏别"/><br /><sub><b>℡夏别</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/张瑞麟.jpg" width="80px;" alt="张瑞麟"/><br /><sub><b>张瑞麟</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Lion King.jpg" width="80px;" alt="Lion King"/><br /><sub><b>Lion King</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Frank.jpg" width="80px;" alt="Frank"/><br /><sub><b>Frank</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/徐梦阳.jpg" width="80px;" alt="徐梦阳"/><br /><sub><b>徐梦阳</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/九月.jpg" width="80px;" alt="九月"/><br /><sub><b>九月</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/tangl伟.jpg" width="80px;" alt="tangl伟"/><br /><sub><b>tangl伟</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/冯瑞伦.jpg" width="80px;" alt="冯瑞伦"/><br /><sub><b>冯瑞伦</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/杨林.jpg" width="80px;" alt="杨林"/><br /><sub><b>杨林</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/梧桐有语。.jpg" width="80px;" alt="梧桐有语。"/><br /><sub><b>梧桐有语。</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/歌德de花烛.jpg" width="80px;" alt="歌德de花烛"/><br /><sub><b>歌德de花烛</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/泥嚎.jpg" width="80px;" alt="泥嚎"/><br /><sub><b>泥嚎</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/翠翠草原.jpg" width="80px;" alt="翠翠草原"/><br /><sub><b>翠翠草原</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/胡泽龙.jpg" width="80px;" alt="胡泽龙"/><br /><sub><b>胡泽龙</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/苏叶.jpg" width="80px;" alt="苏叶"/><br /><sub><b>苏叶</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/裴先生.jpg" width="80px;" alt="裴先生"/><br /><sub><b>裴先生</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/谭远彪.jpg" width="80px;" alt="谭远彪"/><br /><sub><b>谭远彪</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/陈祺.jpg" width="80px;" alt="陈祺"/><br /><sub><b>陈祺</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/零点就睡.jpg" width="80px;" alt="零点就睡"/><br /><sub><b>零点就睡</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/风之羽.jpg" width="80px;" alt="风之羽"/><br /><sub><b>风之羽</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/fufeng1908" target="_blank"><img src="./.image/sponsor/王守仁.jpg" width="80px;" alt="王守仁"/><br /><sub><b>王守仁</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/kaigejava" target="_blank"><img src="./.image/sponsor/狼ྂ图ྂ腾ྂ.jpg" width="80px;" alt="狼图腾"/><br /><sub><b>狼图腾</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/马到成功.jpg" width="80px;" alt="马到成功"/><br /><sub><b>马到成功</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/做生活的高手.jpg" width="80px;" alt="做生活的高手"/><br /><sub><b>做生活的高手</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/清欢之恋.jpg" width="80px;" alt="清欢之恋"/><br /><sub><b>清欢之恋</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/绝域时空.jpg" width="80px;" alt="绝域时空"/><br /><sub><b>绝域时空</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/风雨.jpg" width="80px;" alt="风雨"/><br /><sub><b>风雨</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Nicola.jpg" width="80px;" alt="Nicola"/><br /><sub><b>Nicola</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/云住.jpg" width="80px;" alt="云住"/><br /><sub><b>云住</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Mr.Zhang.jpg" width="80px;" alt="Mr.Zhang"/><br /><sub><b>Mr.Zhang</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/剑.jpg" width="80px;" alt="剑"/><br /><sub><b>剑</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/shen.jpg" width="80px;" alt="shen"/><br /><sub><b>shen</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/嗯.jpg" width="80px;" alt="嗯"/><br /><sub><b>嗯</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/周华.jpg" width="80px;" alt="周华"/><br /><sub><b>周华</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/太阳鸟.jpg" width="80px;" alt="太阳鸟"/><br /><sub><b>太阳鸟</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/了了.jpg" width="80px;" alt="了了"/><br /><sub><b>了了</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/第七次日落.jpg" width="80px;" alt="第七次日落"/><br /><sub><b>第七次日落</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/npc.jpg" width="80px;" alt="npc"/><br /><sub><b>npc</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/承担不一样的天空.jpg" width="80px;" alt="承担不一样的天空"/><br /><sub><b>承担不一样的天空</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/铁木.jpg" width="80px;" alt="铁木"/><br /><sub><b>铁木</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Orion.jpg" width="80px;" alt="Orion"/><br /><sub><b>Orion</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/森源-金福洪.jpg" width="80px;" alt="森源-金福洪"/><br /><sub><b>森源-金福洪</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/薛继超.jpg" width="80px;" alt="薛继超"/><br /><sub><b>薛继超</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/虎虎虎.jpg" width="80px;" alt="虎虎虎"/><br /><sub><b>虎虎虎</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Everyman.jpg" width="80px;" alt="Everyman"/><br /><sub><b>Everyman</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/NXL.jpg" width="80px;" alt="NXL"/><br /><sub><b>NXL</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/孙涛.jpg" width="80px;" alt="孙涛"/><br /><sub><b>孙涛</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/bcake" target="_blank"><img src=".image/sponsor/大饼.jpg" width="80px;" alt="大饼"/><br /><sub><b>大饼</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/hrsjw1.jpg" width="80px;" alt="hrsjw1"/><br /><sub><b>hrsjw1</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/linguanghuan.jpg" width="80px;" alt="linguanghuan"/><br /><sub><b>linguanghuan</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/YiYaYiYaho.jpg" width="80px;" alt="YiYaYiYaho"/><br /><sub><b>YiYaYiYaho</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/慢慢慢.jpg" width="80px;" alt="慢慢慢"/><br /><sub><b>慢慢慢</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/lilOne.jpg" width="80px;" alt="lilOne"/><br /><sub><b>lilOne</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src=".image/sponsor/icon.jpg" width="80px;" alt="icon"/><br /><sub><b>icon</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/jiang4yu" target="_blank"><img src=".image/sponsor/山寒.jpg" width="80px;" alt="山寒"/><br /><sub><b>山寒</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/baobaomo" target="_blank"><img src="./.image/sponsor/放学丶别走.jpg" width="80px;" alt="放学丶别走"/><br /><sub><b>放学丶别走</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/wagger" target="_blank"><img src="./.image/sponsor/春和.jpg" width="80px;" alt="春和"/><br /><sub><b>春和</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="https://gitee.com/longbinwu" target="_blank"><img src="./.image/sponsor/章鱼小丸子.jpg" width="80px;" alt="章鱼小丸子"/><br /><sub><b>章鱼小丸子</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/Catwings.jpg" width="80px;" alt="Catwings"/><br /><sub><b>Catwings</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/小工头.jpg" width="80px;" alt="小工头"/><br /><sub><b>小工头</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/西乡一粒沙.jpg" width="80px;" alt="西乡一粒沙"/><br /><sub><b>西乡一粒沙</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/爱吃小柚子.jpg" width="80px;" alt="爱吃小柚子"/><br /><sub><b>爱吃小柚子</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/阿龙.jpg" width="80px;" alt="阿龙"/><br /><sub><b>阿龙</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/雨落流殇.jpg" width="80px;" alt="雨落流殇"/><br /><sub><b>雨落流殇</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/遗忘的星空.jpg" width="80px;" alt="遗忘的星空"/><br /><sub><b>遗忘的星空</b></sub></a></td>
    </tr>
    <tr>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/常康.jpg" width="80px;" alt="常康"/><br /><sub><b>常康</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/嘎嗝.jpg" width="80px;" alt="嘎嗝"/><br /><sub><b>嘎嗝</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/曹.jpg" width="80px;" alt="曹"/><br /><sub><b>曹</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/滔滔.jpg" width="80px;" alt="滔滔"/><br /><sub><b>滔滔</b></sub></a></td>
        <td align="center" valign="top" width="11.11%"><a href="javascript:void(0)" target="_blank"><img src="./.image/sponsor/狗娃.jpg" width="80px;" alt="狗娃"/><br /><sub><b>狗娃</b></sub></a></td>
    </tr>
  </tbody>
</table>

## 💡 Expectations

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
We welcome suggestions for improvement to help refine EasyAIoT.
</p>

## 📄 Copyright

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
Soaring Xiongkulu / easyaiot is licensed under the <a href="https://gitee.com/soaring-xiongkulu/easyaiot/blob/main/LICENSE" style="color: #3498db; text-decoration: none; font-weight: 600;">MIT LICENSE</a>. We are committed to promoting the popularization and development of AI technology, enabling more people to freely use and benefit from this technology.
</p>

<p style="font-size: 15px; line-height: 1.8; color: #333; margin: 15px 0;">
<strong>Usage License</strong>: Individuals and enterprises can use it 100% free of charge, without the need to retain author or Copyright information. We believe the value of technology lies in its widespread use and continuous innovation, rather than being bound by copyright. We hope you can freely use, modify, and distribute this project, making AI technology truly benefit everyone.
</p>
