#!/usr/bin/env bash
set -euo pipefail

fail() { echo "RK3568_PREFLIGHT_FAIL: $*" >&2; exit 1; }

find_rknpu_node() {
  local dev_dir="$1" drm_class="$2"
  local node entry driver
  for node in "$dev_dir/rknpu" "$dev_dir/rknpu0"; do
    if [[ -c "$node" && ! -L "$node" ]]; then
      printf '%s\n' "$node"
      return 0
    fi
  done

  for entry in "$drm_class"/renderD*; do
    node="$dev_dir/dri/${entry##*/}"
    [[ -c "$node" ]] || continue
    driver="$(readlink "$entry/device/driver" 2>/dev/null)" || continue
    case "${driver##*/}" in
      RKNPU|rknpu)
        printf '%s\n' "$node"
        return 0
        ;;
    esac
  done
  return 1
}

[[ "$(uname -m)" == "aarch64" || "$(uname -m)" == "arm64" ]] || fail "仅支持 aarch64 RK3568"

compatible=""
for path in /proc/device-tree/compatible /sys/firmware/devicetree/base/compatible; do
  if [[ -r "$path" ]]; then compatible="$(tr '\0' ',' < "$path")"; break; fi
done
[[ ",$compatible" == *,rockchip,rk3568,* ]] || fail "设备树不是 rockchip,rk3568: $compatible"

rknpu_node="$(find_rknpu_node /dev /sys/class/drm)" \
  || fail "未找到 RKNPU 设备节点（内核 $(uname -r)）。请检查 /dev/rknpu、/dev/rknpu0 或 RKNPU 驱动绑定的 DRM render 节点，以及内核启动日志。"
[[ -e /dev/rga || -e /dev/rga2 ]] || fail "缺少 /dev/rga"
[[ -e /dev/mpp_service || -e /dev/vpu_service || -e /dev/hevc_service ]] || fail "缺少 MPP/VPU 驱动节点"
[[ "$rknpu_node" == /dev/dri/renderD* || -e /dev/dri/renderD128 || -e /dev/dri/card0 ]] \
  || fail "缺少 DRM 节点"

if [[ "${1:-}" == "--devices" ]]; then
  echo "RK3568_PREFLIGHT_OK: $compatible rknpu=$rknpu_node"
  exit 0
fi

root_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
sdk_root="${ROCKCHIP_SDK_ROOT:-$root_dir/.rk3568-sdk}"
if command -v ldconfig >/dev/null 2>&1; then
  cache="$(ldconfig -p 2>/dev/null || true)"
  [[ -s "$sdk_root/lib/librknnrt.so" || -s "$root_dir/lib/librknnrt.so" || "$cache" == *librknnrt.so* ]] || fail "动态链接器找不到 librknnrt.so"
  [[ "$cache" == *librga.so* ]] || fail "动态链接器找不到 librga.so"
  [[ "$cache" == *librockchip_mpp.so* || "$cache" == *libmpp.so* ]] || fail "动态链接器找不到 Rockchip MPP"
fi

if [[ "${1:-}" == "--build" ]]; then
  has_rknn_header=0
  has_rga_header=0
  has_mpp_header=0
  for root in "$sdk_root" /usr /usr/local /opt/rockchip /opt/rknn; do
    [[ -n "$root" ]] || continue
    [[ -f "$root/include/rknn_api.h" \
       || -f "$root/rknpu2/runtime/Linux/librknn_api/include/rknn_api.h" ]] && has_rknn_header=1
    [[ -f "$root/include/im2d.hpp" || -f "$root/include/rga/im2d.hpp" ]] && has_rga_header=1
    [[ -f "$root/include/rk_mpi.h" || -f "$root/include/rockchip/rk_mpi.h" \
       || -f "$root/mpp/inc/rk_mpi.h" ]] && has_mpp_header=1
  done
  [[ "$has_rknn_header" -eq 1 ]] || fail "缺少 RKNN 开发头文件 rknn_api.h；请安装 RKNN Runtime SDK 或设置 ROCKCHIP_SDK_ROOT"
  [[ "$has_rga_header" -eq 1 ]] || fail "缺少 RGA 开发头文件 im2d.hpp；请安装 librga SDK 或设置 ROCKCHIP_SDK_ROOT"
  [[ "$has_mpp_header" -eq 1 ]] || fail "缺少 MPP 开发头文件 rk_mpi.h；请安装 Rockchip MPP SDK 或设置 ROCKCHIP_SDK_ROOT"
elif [[ "${1:-}" == "--encode" ]]; then
  command -v ffmpeg >/dev/null 2>&1 || fail "缺少 ffmpeg，无法检查推流编码器"
  ffmpeg -hide_banner -encoders 2>/dev/null | awk '{print $2}' | grep -x h264_rkmpp >/dev/null \
    || fail "FFmpeg 未编入 h264_rkmpp 编码器"
fi
echo "RK3568_PREFLIGHT_OK: $compatible rknpu=$rknpu_node"
