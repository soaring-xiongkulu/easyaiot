# RUNTIME-HI3519DV500

Standalone edge runtime for HiSilicon Hi3519DV500 boards (see `RUNTIME-HI3516DV500` for Hi3516DV500). The whole
pipeline stays on HiSilicon hardware:

```
RTSP (FFmpeg demux) -> MPP VDEC -> VPSS ch1 640x640 letterbox (AIPP input)
                                 -> VPSS ch0 output size -> MPP VENC H264 -> RTMP
VPSS ch1 NV12 -> SVP ACL OM inference -> detections / alerts / heartbeat
```

Strict mode only accepts `.om` models and `h264_venc`; `preallocate`, `require_vdec`,
`require_svp`, `require_venc` must be `true`. There is no CPU inference or software
encoder fallback.

## Model conversion

- Target: `hi3519dv500`
- Converter: `RUNTIME-HI3519DV500/scripts/convert_svp.sh` (requires HiSilicon ATC)
- Input: `640x640` YUV420SP via `svp_aipp.cfg` AIPP (RGB + normalization in OM)
- Output: `.om` with fused `DecBBox -> Filter -> Sort -> NMS` custom ops

When exporting from EasyAIoT, choose the HiSilicon target to trigger conversion
automatically.

## Dependencies

1. HiSilicon SDK: `hi19dv500sdk` from the NVR package (`include/`, `lib/`)
2. NVR thirdpart: `thirdpart/` (`ffmpeg/`, `curl/`, `json/`, `openssl/`, `rtmpdump/`)
3. Toolchain: `aarch64-linux-gnu-g++` cross compiler or native board `g++` (C++17,
   CMake >= 3.20)

```bash
export EASYAIOT_HISI_SDK_DIR=/path/to/hi19dv500sdk
export EASYAIOT_HISI_THIRDPART_DIR=/path/to/thirdpart
# optional cross prefix (auto-detected on x86 hosts)
export EASYAIOT_HISI_CROSS_COMPILE=aarch64-linux-gnu-
```

### Board compatibility notes

- SDK archives are linked statically as a group (`-Wl,--start-group ... --end-group`)
  together with static `libstdc++`/`libgcc`, so the binary does not require SDK `.so`
  files or ISP symbols on the board.
- `src/glibc_compat.cpp` provides `__isoc23_*`, `arc4random` and `sqrtf` shims so the
  binary only requires glibc 2.35 symbols available on the board.
- `.om` files must be allocated with `svp_acl_rt_malloc` (device memory) before calling
  `svp_acl_mdl_load_from_mem`.
- VPSS frame `virt_addr` may be 0; CPU access/overlay drawing must map `phys_addr` via
  `ss_mpi_sys_mmap` and release with `ss_mpi_sys_munmap`.

## Build and tests

```bash
bash RUNTIME-HI3519DV500/scripts/build_linux.sh
```

Outputs `RUNTIME-HI3519DV500/build/RUNTIME` and `deploy.env`. Host-side tests:

```bash
cmake -S RUNTIME-HI3519DV500 -B /tmp/hisi-host-tests -DHISI_HOST_TESTS_ONLY=ON
cmake --build /tmp/hisi-host-tests -j
ctest --test-dir /tmp/hisi-host-tests --output-on-failure
```

## Deployment

```bash
bash RUNTIME-HI3519DV500/install_linux.sh build
bash RUNTIME-HI3519DV500/install_linux.sh preflight
bash RUNTIME-HI3519DV500/install_linux.sh install /path/to/task.ini <task-name>
bash RUNTIME-HI3519DV500/install_linux.sh start|stop|restart|status <task-name>
bash RUNTIME-HI3519DV500/install_linux.sh remove <task-name>
```

Default layout:

- Binary: `/opt/easyaiot/RUNTIME-HI3519DV500/bin/RUNTIME`
- Config: `/etc/easyaiot/runtime-hi3519dv500/<task>.ini`, `runtime.env`
- Environment: `/opt/easyaiot/RUNTIME-HI3519DV500/env.sh`
- Dependencies: `/opt/easyaiot/hisi-deps/lib` + `/opt/easyaiot/hisi-deps/env.sh`

Make sure board drivers are loaded (`load3519dv500 ...`) and MPP/SVP device nodes exist
before starting tasks.

## Configuration

See `config/config.example.ini`. Key `[hisi]` options: `device_id`, `infer_streams`,
`decoder_surfaces`, `output_width`, `output_height`, `bitrate_kbps`, `gop`,
`encoder=h264_venc`, `decoder=h264_vdec,hevc_vdec`, `draw_overlay`, and strict flags
`preallocate=true`, `require_vdec=true`, `require_svp=true`, `require_venc=true`.

## Runtime behavior

- FFmpeg demuxes RTSP over TCP (H264/H265) and feeds `ss_mpi_vdec_send_stream`; reconnects
  automatically on stream loss.
- VDEC is bound to VPSS group 0: `chn0` outputs `output_width x output_height` NV12 for
  encoding; `chn1` outputs `640x640` with `OT_ASPECT_RATIO_AUTO` and gray (114) letterbox
  background matching training.
- SVP ACL loads `.om` in the inference thread. Input 0 is 640x640 NV12, input 1 holds RPN
  params `{nms_threshold, confidence, 1.0, 1.0}`, remaining task/work buffers are allocated
  automatically. Both single-output `[1,1,6,N]`/`[6,N]` and dual-output NMS layouts are
  parsed; boxes are mapped back to source coordinates and class-aware NMS is applied.
- VPSS `chn0` frames are annotated (optional) and sent to MPP VENC H264; Annex-B access
  units are muxed to FLV/RTMP by FFmpeg with SPS/PPS AVCC extradata.
- Control HTTP on `[task] control_port`: `GET /health`, `GET /metrics`, `POST /stop`.
- Alerts and heartbeats reuse EasyAIoT JSON/MQTT formats.
