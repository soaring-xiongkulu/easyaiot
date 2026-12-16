#!/usr/bin/env bash
set -euo pipefail

SDK_VERSION=2.3.2
SDK_URL="https://raw.githubusercontent.com/airockchip/rknn-toolkit2/v${SDK_VERSION}/rknpu2/runtime/Linux/librknn_api"
LIB_SHA256=d31fc19c85b85f6091b2bd0f6af9d962d5264a4e410bfb536402ec92bac738e8
HEADER_SHA256=c48e11a6f41b451a5fd1e4ad774ea60252d3d94f78bee9b21ea3d21b21deba9a

fail() { echo "RK3588_RKNN_SDK_FAIL: $*" >&2; exit 1; }
matches_sha256() { printf '%s  %s\n' "$1" "$2" | sha256sum --check --status; }

case "$(uname -m)" in
  aarch64|arm64) ;;
  *) fail "RKNN Runtime $SDK_VERSION 安装器仅支持 Linux aarch64" ;;
esac

library="$(ldconfig -p | awk '$1 == "librknnrt.so" && !path { path = $NF } END { print path }')"
header=""
for root in "${ROCKCHIP_SDK_ROOT:-}" /usr /usr/local /opt/rockchip /opt/rknn; do
  [[ -n "$root" ]] || continue
  for candidate in "$root/include/rknn_api.h" "$root/rknpu2/runtime/Linux/librknn_api/include/rknn_api.h"; do
    if [[ -f "$candidate" ]]; then
      header="$candidate"
      break 2
    fi
  done
done
if [[ -n "$library" && -n "$header" ]]; then exit 0; fi

if [[ -n "$library" ]] && ! matches_sha256 "$LIB_SHA256" "$library"; then
  fail "已安装 $library，缺少配套的 rknn_api.h。请安装板卡厂商提供的配套头文件。"
fi
if [[ -n "$header" ]] && ! matches_sha256 "$HEADER_SHA256" "$header"; then
  fail "已安装 $header，缺少配套的 librknnrt.so。请安装板卡厂商提供的配套运行库。"
fi

work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
bundle="${EASYAIOT_RK3588_RKNN_BUNDLE_DIR:-}"
echo "[RK3588] 补齐 RKNN Runtime $SDK_VERSION"

stage_file() {
  local name="$1" remote_path="$2" expected="$3"
  if [[ -n "$bundle" ]]; then
    cp -- "$bundle/$name" "$work/$name" || fail "离线 SDK 缺少 $name"
  else
    curl --fail --silent --show-error --location --retry 1 --connect-timeout 8 --max-time 90 \
      "$SDK_URL/$remote_path" -o "$work/$name" \
      || fail "下载 $name 失败。可用 EASYAIOT_RK3588_RKNN_BUNDLE_DIR 指定离线 SDK 目录。"
  fi
  matches_sha256 "$expected" "$work/$name" || fail "$name 的 SHA-256 校验失败"
}

install_missing_file() {
  local -a root_command=(bash)
  if [[ "$EUID" -ne 0 ]]; then root_command=(sudo bash); fi
  "${root_command[@]}" -e -c '
    destination="$2"
    mkdir -p -- "$(dirname "$destination")"
    temporary="$(mktemp "${destination}.easyaiot.XXXXXXXX")"
    trap '\''rm -f -- "$temporary"'\'' EXIT
    install -m 0644 -- "$1" "$temporary"
    ln -T -- "$temporary" "$destination" || cmp -s -- "$1" "$destination"
  ' _ "$1" "$2"
}

if [[ -z "$library" ]]; then stage_file librknnrt.so aarch64/librknnrt.so "$LIB_SHA256"; fi
if [[ -z "$header" ]]; then stage_file rknn_api.h include/rknn_api.h "$HEADER_SHA256"; fi
if [[ -z "$library" ]]; then
  install_missing_file "$work/librknnrt.so" /usr/local/lib/librknnrt.so \
    || fail "无法安装 /usr/local/lib/librknnrt.so"
  if [[ "$EUID" -eq 0 ]]; then ldconfig; else sudo ldconfig; fi
fi
if [[ -z "$header" ]]; then
  install_missing_file "$work/rknn_api.h" /usr/local/include/rknn_api.h \
    || fail "无法安装 /usr/local/include/rknn_api.h"
fi
