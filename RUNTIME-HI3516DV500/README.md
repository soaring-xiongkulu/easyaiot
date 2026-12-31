# RUNTIME-HI3516DV500

海思 Hi3516DV500 板端独立运行时（Hi3519DV500 见 `RUNTIME-HI3519DV500`）。全链路使用海思硬件：

```
RTSP (FFmpeg demux) -> MPP VDEC 硬解 -> VPSS ch1 640x640 letterbox (AIPP 输入)
                                      -> VPSS ch0 输出分辨率 -> MPP VENC H264 -> RTMP
VPSS ch1 NV12 -> SVP ACL OM 推理 (ATC 转换的 .om) -> 检测框/告警/心跳
```

严格模式：只接受 `.om` 模型和 `h264_venc` 硬编码，`preallocate` / `require_vdec` /
`require_svp` / `require_venc` 必须为 `true`，不提供 CPU 推理或软件编码回退。

## 模型转换

模型转换与 `MODEL-CONVERTER` / `RUNTIME-HI3516DV500/scripts` 一致：

- 平台目标：`hi3516dv500`
- 转换脚本：`RUNTIME-HI3516DV500/scripts/convert_svp.sh`
- 输入：`640x640` YUV420SP（`svp_aipp.cfg` 中 AIPP 自动转 RGB 并归一化）
- 输出：带 `DecBBox -> Filter -> Sort -> NMS` 融合自定义算子的 `.om`
- 转换环境需要海思 ATC 工具链（`EASYAIOT_HISI_ATC_DIR` 或 `ASCEND_HOME`）

在 EasyAIoT 中导出模型时选择海思目标即可自动触发上述转换；也可以手工执行：

```bash
EASYAIOT_HISI_ATC_DIR=/path/to/canntoolkit/x86_64-linux \
  bash RUNTIME-HI3516DV500/scripts/convert_svp.sh model.onnx model.om Hi3516DV500 images 640 640
```

> 板端 OM 必须使用 YUV420SP AIPP 640x640 转换；若 `input0_size < 640*640*3/2`，
> 运行时会打印警告，推理结果将不正确。

## 依赖

构建/安装需要：

1. 海思 SDK：NVR 包中的 `platforms/hi3519/app/hi19dv500sdk`（含 `include/`、`lib/`、
   `libss_mpi.so`、`libss_mpi_sysbind.so`、`libsvp_acl.so`、`libsecurec.so` 等）
2. NVR thirdpart：`platforms/hi3519/app/thirdpart`（`ffmpeg/`、`curl/`、`json/`、`openssl/`、
   `rtmpdump/`）
3. 交叉工具链：`aarch64-linux-gnu-g++`（或板端原生 `g++`，需要 C++17、CMake >= 3.20）

通过环境变量指定路径：

```bash
export EASYAIOT_HISI_SDK_DIR=/path/to/hi19dv500sdk
export EASYAIOT_HISI_THIRDPART_DIR=/path/to/thirdpart
# 可选：交叉编译器前缀；不设置时在 x86 主机自动探测 aarch64-linux-gnu- / aarch64-v01c01-linux-gnu-
export EASYAIOT_HISI_CROSS_COMPILE=aarch64-linux-gnu-
```

### 板端兼容性要点

- SDK 以静态库组方式链接（`-Wl,--start-group ... --end-group`），并静态链接
  `libstdc++`/`libgcc`；避免板端缺少 SDK 动态库或 `libss_mpi.so` 依赖 ISP 符号的问题。
- 交叉工具链较新时，`src/glibc_compat.cpp` 提供 `__isoc23_*`、`arc4random`、`sqrtf`
  兼容符号，使二进制只依赖板端 glibc 2.35 已有符号。
- `.om` 必须先通过 `svp_acl_rt_malloc` 分配到设备内存，再调用
  `svp_acl_mdl_load_from_mem` 加载。
- VPSS 帧的 `virt_addr` 可能为 0，CPU 读写/画框需通过 `ss_mpi_sys_mmap` 映射物理地址，
  完成后 `ss_mpi_sys_munmap`。

## 构建与测试

```bash
bash RUNTIME-HI3516DV500/scripts/build_linux.sh
```

- 输出：`RUNTIME-HI3516DV500/build/RUNTIME` 与 `deploy.env`
- 主机交叉构建时会同时用本机编译器运行 `BoundedRing` / `Config` 单元测试
- 板端原生构建时直接运行全部 CTest

仅运行主机侧测试（不依赖 SDK）：

```bash
cmake -S RUNTIME-HI3516DV500 -B /tmp/hisi-host-tests -DHISI_HOST_TESTS_ONLY=ON
cmake --build /tmp/hisi-host-tests -j
ctest --test-dir /tmp/hisi-host-tests --output-on-failure
```

## 部署

```bash
# 构建
bash RUNTIME-HI3516DV500/install_linux.sh build

# 预检
bash RUNTIME-HI3516DV500/install_linux.sh preflight

# 安装依赖并启动任务（systemd: easyaiot-runtime-hi3516dv500@<task>.service）
bash RUNTIME-HI3516DV500/install_linux.sh install /path/to/task.ini <task-name>

# 管理
bash RUNTIME-HI3516DV500/install_linux.sh start|stop|restart|status <task-name>
bash RUNTIME-HI3516DV500/install_linux.sh remove <task-name>
```

安装目录与依赖目录：

- 程序：`/opt/easyaiot/RUNTIME-HI3516DV500/bin/RUNTIME`
- 配置：`/etc/easyaiot/runtime-hi3516dv500/<task>.ini`、`/etc/easyaiot/runtime-hi3516dv500/runtime.env`
- 环境：`/opt/easyaiot/RUNTIME-HI3516DV500/env.sh`
- 依赖库：`/opt/easyaiot/hisi-deps/lib`（SDK 运行库、FFmpeg、curl、OpenSSL、librtmp）
  与 `/opt/easyaiot/hisi-deps/env.sh`

可用 `EASYAIOT_HI3516DV500_INSTALL_DIR`、`EASYAIOT_HISI_DEPS_DIR`、`EASYAIOT_HI3516DV500_CONFIG_DIR`、
`EASYAIOT_HI3516DV500_SYSTEMD_DIR` 覆盖默认路径（便于打包到镜像或暂存目录）。

板端启动前确认已加载海思驱动（例如 `load3519dv500 -i -sensor0 ...`）并存在
`/dev/svp_npu`、`/dev/hi_mpi` 或 `/dev/hi_sys` 等设备节点。VIDEO 平台会自动探测
目标芯片并生成 `[hisi]` 配置；部署时会挂载 `/opt/easyaiot/RUNTIME-HI3516DV500` 与
`/opt/easyaiot/hisi-deps`，并设置 `LD_LIBRARY_PATH`。

## 配置

示例见 `config/config.example.ini`。VIDEO 平台 `runtime_config_service.py` 会自动生成
同样的 INI：

| 段 | 键 | 说明 |
| --- | --- | --- |
| `[video]` | `rtsp_url`, `rtmp_url`, `width`, `height`, `fps` | 输入 RTSP、输出 RTMP 与分辨率/帧率 |
| `[ai]` | `model_path[_N]`, `classes_path`, `model_id[_N]`, `frame_skip`, `nms_threshold` | `.om` 模型（可多模型），类别文件 |
| `[hisi]` | `device_id`, `infer_streams`, `decoder_surfaces`, `output_width`, `output_height`, `bitrate_kbps`, `gop`, `encoder=h264_venc`, `decoder=h264_vdec,hevc_vdec`, `draw_overlay`, `preallocate=true`, `require_vdec=true`, `require_svp=true`, `require_venc=true` | 海思硬件参数（严格模式键不可关闭） |
| `[alarm]` | `confidence_threshold`, `cooldown_time`, `alert_hook_url` | 告警阈值与 HTTP 回调 |
| `[task]` | `id`, `target`, `control_port` | 任务信息、目标芯片、控制端口 |
| `[video_task]` | `device_id`, `device_name`, `heartbeat_url`, `heartbeat_interval_sec`, `algo_bus_transport` | 心跳与总线 |
| `[mqtt]` | `broker_urls`, `username`, `password`, `client_id`, `tenant` | MQTT 告警总线 |
| `[features]` | `enable_rtmp`, `enable_alarm` | 功能开关 |

`[video] width/height` 表示 VDEC/VPSS 支持的最大分辨率（默认 1920x1080），实际以 RTSP
`codecpar` 为准并自动取较大值。

## 运行时行为

- **解码**：FFmpeg 以 TCP 拉 RTSP，H264/H265 码流经 `ss_mpi_vdec_send_stream` 送 MPP VDEC；
  断流自动重连。
- **预处理**：VDEC 绑定 VPSS group0；`chn0` 输出 `output_width x output_height`（线性 NV12，
  用于编码），`chn1` 输出 `640x640`（`OT_ASPECT_RATIO_AUTO` 等比缩放居中，背景灰度 114，
  与训练 letterbox 一致）。
- **推理**：`SvpRuntime` 在推理线程内初始化 SVP ACL、加载 `.om`；输入 0 为 640x640 NV12，
  输入 1 为 RPN 检测参数 `{nms_threshold, confidence, 1.0, 1.0}`，其余内部 task/work 缓冲
  自动分配。输出解析同时兼容：
  - 单输出 `[1,1,6,N]` / `[6,N]`（`lx,ly,rx,ry,score,class_id`）
  - 双输出（每类有效框数量 + `6xN` 框）
  坐标从 640x640 反算回源图坐标，并按类别做 NMS。
- **编码/推流**：VPSS `chn0` 帧在 CPU 上绘制检测框（`draw_overlay`）后送 MPP VENC H264，
  Annex-B 码流由 FFmpeg FLV/RTMP muxer 推送；SPS/PPS 自动提取为 AVCC extradata。
- **控制接口**：监听 `[task] control_port`：
  - `GET /health`、`GET /metrics` 返回运行指标 JSON（`runtime=RUNTIME-HI3516DV500`、
    `target`、`decode_ep`、`infer_ep`、`encode_ep`、`decoded`、`inferred`、`encoded` 等）
  - `POST /stop` 触发优雅退出
- **告警/心跳**：复用 EasyAIoT 告警 JSON 与 MQTT envelope 格式；支持 HTTP hook 或 MQTT。

## 故障排查

- `未找到海思 SDK` / `未找到 NVR thirdpart`：设置 `EASYAIOT_HISI_SDK_DIR` /
  `EASYAIOT_HISI_THIRDPART_DIR`。
- `ss_mpi_vb_set_cfg` / `ss_mpi_sys_init` 失败：确认已加载 MPP 驱动（`load3519dv500`），
  且没有其他进程独占 MPP/VDEC/VENC 资源。
- `svp_acl_mdl_execute` / `load_from_mem` 失败：确认 `.om` 由海思 ATC 生成、与目标芯片
  （Hi3516DV500）匹配，且 SVP 驱动/固件已加载。
- `RTMP open failed`：确认 RTMP 服务可达，且 `hisi-deps/lib` 中包含 FFmpeg/curl/OpenSSL/
  librtmp 依赖；必要时执行 `ldd /opt/easyaiot/RUNTIME-HI3516DV500/bin/RUNTIME` 检查缺失库。
- 检测框偏移：确认 OM 使用 `svp_aipp.cfg`（YUV420SP 640x640 AIPP）转换，且
  `input0_size` 与 `640*640*3/2` 一致。
