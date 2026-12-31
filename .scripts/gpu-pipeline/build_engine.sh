#!/usr/bin/env bash
set -euo pipefail

# 用法: build_engine.sh <model.onnx> <model.engine> [fp16|int8|fp32] [calibration.cache]
#
# 约定（与平台 deploy 契约一致）：
#   1. 同一 engine 路径加文件锁：多路同时启动只构建一次，其余进程等锁后直接复用；
#   2. INT8 必须提供熵校准缓存（IInt8EntropyCalibrator2 产出）或 ONNX 自带 Q/DQ，
#      否则显式失败，绝不静默降级成 FP16（避免掩盖精度问题）；
#   3. 构建失败显式非零退出并清理半成品 engine，由上层让心跳失败，不回退 CPU 推理；
#   4. 构建成功后自动采集六项元数据（trt_version/cuda_version/gpu_arch/precision/
#      input_shape/onnx_hash），配置了 EASYAIOT_API + EASYAIOT_MODEL_ID 时直接登记制品。
#
# 环境变量：
#   ENGINE_BUILD_LOCK_WAIT  等锁秒数，默认取 TRT_ENGINE_BUILD_TIMEOUT（再兜底 1200）
#   FORCE_REBUILD=1         忽略“engine 比 ONNX 新”的复用判断，强制重建（存量重建用）
#   TRT_INT8_QDQ_ONNX=1     声明 ONNX 自带显式 Q/DQ 量化节点，允许无校准缓存构建 INT8
#   EASYAIOT_API            平台 AI 服务地址，如 http://192.168.0.240:5000
#   EASYAIOT_MODEL_ID       模型 ID（登记制品必填，与 EASYAIOT_API 同时给出才登记）
#   EASYAIOT_METADATA_ONLY=1 只打印元数据不构建（用于排查环境）
#   TRT_VERSION / CUDA_VERSION / GPU_ARCH / SOC / JETPACK / INPUT_SHAPE
#                           手动覆盖自动探测到的元数据
#
# 说明：幂等复用（engine 已比 ONNX 新）与强制重建（FORCE_REBUILD=1）两条路径都会走
#       「统一制品入口」/model/<id>/engine_artifacts/upload 登记元数据；内容相同的文件
#       由平台按 md5 秒传复用，不会重复存储。

[[ $# -ge 2 ]] || {
  echo "用法: $0 <model.onnx> <model.engine> [fp16|int8|fp32] [calibration.cache]" >&2
  exit 2
}
ONNX="$1"
ENGINE="$2"
PRECISION="${3:-fp16}"
CALIBRATION_CACHE="${4:-}"

TRTEXEC_BIN="$(command -v trtexec 2>/dev/null || true)"
[[ -n "$TRTEXEC_BIN" ]] || TRTEXEC_BIN="/usr/src/tensorrt/bin/trtexec"

# ---------- 元数据采集（构建后登记、平台命中校验都用这六项） ----------
detect_trt_version() {
  [[ -n "${TRT_VERSION:-}" ]] && { echo "$TRT_VERSION"; return; }
  local raw dotted digits
  raw="$("$TRTEXEC_BIN" --version 2>/dev/null | head -1 || true)"
  dotted="$(printf '%s' "$raw" | grep -oE '[0-9]+\.[0-9]+\.[0-9]+' | head -1 || true)"
  if [[ -n "$dotted" ]]; then echo "$dotted"; return; fi
  digits="$(printf '%s' "$raw" | grep -oE 'v[0-9]{4,}' | head -1 | tr -d 'v' || true)"
  if [[ -n "$digits" ]]; then
    # v8502 -> 8.5.2（末两位为 patch，需去前导 0；v10100 -> 10.1.0）
    local patch="${digits:2}"
    patch="${patch#0}"
    printf '%s.%s.%s\n' "${digits:0:1}" "${digits:1:1}" "${patch:-0}"
    return
  fi
  # 兜底：trtexec 不可用时用 python tensorrt 版本（x86/容器场景）
  raw="$(python3 -c 'import tensorrt,sys;sys.stdout.write(tensorrt.__version__)' 2>/dev/null || true)"
  [[ -n "$raw" ]] && { echo "$raw"; return; }
  echo ""
}

detect_cuda_version() {
  [[ -n "${CUDA_VERSION:-}" ]] && { echo "$CUDA_VERSION"; return; }
  local out nvcc_bin
  out="$(nvcc --version 2>/dev/null | grep -oE 'release [0-9]+\.[0-9]+' | head -1 | sed 's/release //' || true)"
  if [[ -z "$out" && -x /usr/local/cuda/bin/nvcc ]]; then
    # 非登录 shell 的 PATH 里可能没有 nvcc（JetPack 默认安装位置）
    out="$(/usr/local/cuda/bin/nvcc --version 2>/dev/null | grep -oE 'release [0-9]+\.[0-9]+' | head -1 | sed 's/release //' || true)"
  fi
  [[ -n "$out" ]] && { echo "$out"; return; }
  if [[ -f /usr/local/cuda/version.json ]]; then
    out="$(grep -oE '"cuda_version"[^,]*' /usr/local/cuda/version.json | grep -oE '[0-9]+\.[0-9]+' | head -1 || true)"
    [[ -n "$out" ]] && { echo "$out"; return; }
  fi
  echo ""
}

detect_compatible() {
  # 注意：Jetson 的 compatible 是 NUL 分隔的多项，板卡项在前、tegraXXX 在后，
  # 只取第一行会漏掉芯片标识，这里必须输出全部项。
  if [[ -r /proc/device-tree/compatible ]]; then
    tr '\0' '\n' < /proc/device-tree/compatible
  fi
}

detect_gpu_arch() {
  [[ -n "${GPU_ARCH:-}" ]] && { echo "$GPU_ARCH"; return; }
  local cc compat
  if command -v nvidia-smi >/dev/null 2>&1; then
    cc="$(nvidia-smi --query-gpu=compute_cap --format=csv,noheader 2>/dev/null | head -1 | tr -d ' ' || true)"
    if [[ "$cc" =~ ^[0-9]+\.[0-9]+$ ]]; then
      echo "sm_${cc/./}"
      return
    fi
  fi
  compat="$(detect_compatible)"
  case "$compat" in
    *tegra234*) echo "sm_87" ;;
    *tegra194*) echo "sm_72" ;;
    *tegra210*) echo "sm_53" ;;
    *) echo "" ;;
  esac
}

detect_soc() {
  [[ -n "${SOC:-}" ]] && { echo "$SOC"; return; }
  local compat
  compat="$(detect_compatible)"
  case "$compat" in
    *tegra234*) echo "orin" ;;
    *tegra194*) echo "xavier" ;;
    *tegra210*) echo "nano" ;;
    *) echo "" ;;
  esac
}

detect_jetpack() {
  [[ -n "${JETPACK:-}" ]] && { echo "$JETPACK"; return; }
  local line major rev
  [[ -r /etc/nv_tegra_release ]] || { echo ""; return; }
  line="$(grep -oE 'R[0-9]+ \(release\), REVISION: [0-9]+\.[0-9]+' /etc/nv_tegra_release | head -1 || true)"
  [[ -n "$line" ]] || { echo ""; return; }
  major="$(printf '%s' "$line" | sed -E 's/^R([0-9]+).*/\1/')"
  rev="$(printf '%s' "$line" | sed -E 's/.*REVISION: ([0-9]+)\.[0-9]+/\1/')"
  case "${major}.${rev}" in
    35.1) echo "5.0.2" ;;
    35.2) echo "5.1" ;;
    35.3) echo "5.1.1" ;;
    35.4) echo "5.1.2" ;;
    35.5) echo "5.1.3" ;;
    35.6) echo "5.1.4" ;;
    36.2|36.3) echo "6.0" ;;
    36.4) echo "6.1" ;;
    *) echo "r${major}.${rev}" ;;
  esac
}

detect_input_shape() {
  [[ -n "${INPUT_SHAPE:-}" ]] && { echo "$INPUT_SHAPE"; return; }
  local log="${1:-}"
  if [[ -n "$log" && -s "$log" ]]; then
    local shape
    shape="$(grep -oE '[0-9]+x[0-9]+x[0-9]+(x[0-9]+)*' "$log" | head -1 || true)"
    [[ -n "$shape" ]] && { echo "$shape"; return; }
  fi
  echo ""
}

detect_onnx_hash() {
  if [[ -s "$ONNX" ]]; then
    sha256sum "$ONNX" | cut -d' ' -f1
  else
    echo ""
  fi
}

print_metadata() {
  local log="${1:-}"
  echo "trt_version=$(detect_trt_version)"
  echo "cuda_version=$(detect_cuda_version)"
  echo "gpu_arch=$(detect_gpu_arch)"
  echo "precision=${PRECISION}"
  echo "input_shape=$(detect_input_shape "$log")"
  echo "onnx_hash=$(detect_onnx_hash)"
  echo "soc=$(detect_soc)"
  echo "jetpack=$(detect_jetpack)"
}

if [[ "${EASYAIOT_METADATA_ONLY:-0}" == "1" ]]; then
  print_metadata ""
  exit 0
fi

[[ -s "$ONNX" ]] || { echo "ONNX 不存在或为空: $ONNX" >&2; exit 1; }
[[ -x "$TRTEXEC_BIN" ]] || command -v trtexec >/dev/null 2>&1 || {
  echo "缺少 TensorRT trtexec（JetPack 自带 /usr/src/tensorrt/bin/trtexec，请加入 PATH）" >&2
  exit 1
}
case "$ENGINE" in *.engine|*.plan) ;; *) echo "输出必须是 .engine 或 .plan" >&2; exit 1 ;; esac

mkdir -p "$(dirname "$ENGINE")"

# ---------- 文件锁：同一 engine 多路并发只构建一份 ----------
LOCK_FILE="${ENGINE}.lock"
LOCK_WAIT="${ENGINE_BUILD_LOCK_WAIT:-${TRT_ENGINE_BUILD_TIMEOUT:-1200}}"
exec 200>"$LOCK_FILE" || { echo "无法创建构建锁文件: $LOCK_FILE" >&2; exit 1; }
if command -v flock >/dev/null 2>&1; then
  if ! flock -w "$LOCK_WAIT" 200; then
    echo "[NVIDIA] 等待构建锁超时（${LOCK_WAIT}s）：已有进程正在构建 $ENGINE" >&2
    exit 3
  fi
else
  echo "[NVIDIA] 警告：系统缺少 flock，未加构建锁；并发启动可能重复 trtexec 抢占 GPU" >&2
fi

# 拿到锁后复查：并发的前一个进程可能已经把 engine 建好
# 存量重建场景用 FORCE_REBUILD=1 跳过复用；无论复用还是重建，都会继续走登记流程
REGISTER_ONLY=0
if [[ "${FORCE_REBUILD:-0}" != "1" && -s "$ENGINE" && "$ENGINE" -nt "$ONNX" ]]; then
  echo "[NVIDIA] engine 已存在且比 ONNX 新，跳过重建（仍按统一入口登记元数据）: $ENGINE"
  REGISTER_ONLY=1
fi

BUILD_STARTED=$(date +%s)
BUILD_LOG="${ENGINE}.build.log"
BUILD_SECONDS=0
if [[ "$REGISTER_ONLY" -eq 0 ]]; then
  precision_flags=()
  case "$PRECISION" in
    fp16) precision_flags+=(--fp16) ;;
    fp32) precision_flags+=(--noTF32) ;;
    int8)
      precision_flags+=(--int8)
      if [[ -n "$CALIBRATION_CACHE" ]]; then
        [[ -s "$CALIBRATION_CACHE" ]] || { echo "INT8 校准缓存不存在或为空: $CALIBRATION_CACHE" >&2; exit 1; }
        precision_flags+=("--calib=$CALIBRATION_CACHE")
        echo "[NVIDIA] INT8 使用校准缓存（IInt8EntropyCalibrator2 产出）: $CALIBRATION_CACHE"
      elif [[ "${TRT_INT8_QDQ_ONNX:-0}" == "1" ]]; then
        echo "[NVIDIA] INT8 无校准缓存，按 ONNX 自带显式 Q/DQ 量化节点构建（TRT_INT8_QDQ_ONNX=1）"
      else
        echo "INT8 需要校准缓存（IInt8EntropyCalibrator2 产出的 calibration.cache）或 ONNX 自带 Q/DQ；否则只能使用 FP16" >&2
        exit 4
      fi
      ;;
    *) echo "精度仅支持 fp16|int8|fp32" >&2; exit 1 ;;
  esac

  # 先构建到临时文件，成功后再原子替换：构建失败绝不删除线上正在使用的 engine
  BUILD_OUT="${ENGINE}.building"
  rm -f "$BUILD_OUT"
  # 不同 TRT 版本 trtexec 参数支持不同（如 JetPack5.1.1/TRT8.5 无 --builderOptimizationLevel），按实际支持情况拼接
  extra_flags=()
  if "$TRTEXEC_BIN" --help 2>&1 | grep -q -e '--useCudaGraph'; then
    extra_flags+=(--useCudaGraph)
  else
    echo "[NVIDIA] 当前 trtexec 不支持 --useCudaGraph，跳过该参数"
  fi
  if "$TRTEXEC_BIN" --help 2>&1 | grep -q -e '--noDataTransfers'; then
    extra_flags+=(--noDataTransfers)
  else
    echo "[NVIDIA] 当前 trtexec 不支持 --noDataTransfers，跳过该参数"
  fi
  if "$TRTEXEC_BIN" --help 2>&1 | grep -q -e '--builderOptimizationLevel'; then
    extra_flags+=(--builderOptimizationLevel=5)
  else
    echo "[NVIDIA] 当前 trtexec 不支持 --builderOptimizationLevel（TRT<8.6），按默认优化级别构建"
  fi
  if ! "$TRTEXEC_BIN" --onnx="$ONNX" --saveEngine="$BUILD_OUT" "${precision_flags[@]}" \
    "${extra_flags[@]}" \
    --timingCacheFile="${ENGINE}.timing.cache" 2>&1 | tee "$BUILD_LOG"; then
    rm -f "$BUILD_OUT"
    echo "[NVIDIA] trtexec 构建失败（耗时 $(( $(date +%s) - BUILD_STARTED ))s）：$ENGINE 保持原样未替换" >&2
    exit 5
  fi

  [[ -s "$BUILD_OUT" ]] || { rm -f "$BUILD_OUT"; echo "TensorRT 未生成有效 engine: $ENGINE" >&2; exit 5; }
  mv -f "$BUILD_OUT" "$ENGINE"
  BUILD_SECONDS=$(( $(date +%s) - BUILD_STARTED ))
  echo "[NVIDIA] TensorRT engine 已生成: $ENGINE（耗时 ${BUILD_SECONDS}s，精度 ${PRECISION}）"
  echo "[NVIDIA] engine 与 GPU 架构/TensorRT 版本绑定，请在实际盒子上构建并验收"
fi

# ---------- 自动登记制品（可选，不配置则只打印元数据） ----------
META_TRT="$(detect_trt_version)"
META_CUDA="$(detect_cuda_version)"
META_ARCH="$(detect_gpu_arch)"
META_SHAPE="$(detect_input_shape "$BUILD_LOG")"
META_HASH="$(detect_onnx_hash)"
META_SOC="$(detect_soc)"
META_JETPACK="$(detect_jetpack)"
echo "[NVIDIA] engine 元数据: trt=${META_TRT:-未知} cuda=${META_CUDA:-未知} arch=${META_ARCH:-未知} shape=${META_SHAPE:-未知} jetpack=${META_JETPACK:-未知} soc=${META_SOC:-未知}"
if [[ -z "$META_SHAPE" ]]; then
  echo "[NVIDIA] 警告：未能确定 input_shape（无构建日志时可设 INPUT_SHAPE=1x3x640x640 覆盖），缺失会导致平台命中校验判为未登记" >&2
fi

if [[ -n "${EASYAIOT_API:-}" && -n "${EASYAIOT_MODEL_ID:-}" ]]; then
  REGISTER_URL="${EASYAIOT_API%/}/model/${EASYAIOT_MODEL_ID}/engine_artifacts/upload"
  # 登记响应写在与 engine 同目录（调用方有写权限），不要写 /tmp：
  # 服务以 root 调用时，sticky 位 /tmp 下属于其他用户的旧文件会被 fs.protected_regular 拦下
  REGISTER_LOG="${ENGINE}.register.json"
  echo "[NVIDIA] 登记制品到平台: $REGISTER_URL"
  if curl -sS -f -X POST "$REGISTER_URL" \
    -F "file=@${ENGINE};filename=$(basename "$ENGINE")" \
    -F "trt_version=${META_TRT}" \
    -F "cuda_version=${META_CUDA}" \
    -F "gpu_arch=${META_ARCH}" \
    -F "precision=${PRECISION}" \
    -F "input_shape=${META_SHAPE}" \
    -F "onnx_hash=${META_HASH}" \
    -F "soc=${META_SOC}" \
    -F "jetpack=${META_JETPACK}" \
    -F "source=box-build" \
    -F "build_duration_ms=$(( BUILD_SECONDS * 1000 ))" \
    -o "$REGISTER_LOG"; then
    echo "[NVIDIA] 制品登记成功: $(head -c 400 "$REGISTER_LOG" 2>/dev/null || true)"
  else
    echo "[NVIDIA] 警告：制品登记失败（engine 已生成，可稍后重试）；响应: $(head -c 400 "$REGISTER_LOG" 2>/dev/null || true)" >&2
  fi
else
  echo "[NVIDIA] 未配置 EASYAIOT_API / EASYAIOT_MODEL_ID，跳过制品登记（可手动调用 /model/<id>/engine_artifacts/upload）"
fi