#!/usr/bin/env bash
set -euo pipefail

SDK_VERSION=2.3.2
SDK_URL="https://raw.githubusercontent.com/airockchip/rknn-toolkit2/v${SDK_VERSION}/rknpu2/runtime/Linux/librknn_api"
LIB_SHA256=d31fc19c85b85f6091b2bd0f6af9d962d5264a4e410bfb536402ec92bac738e8
HEADER_SHA256=c48e11a6f41b451a5fd1e4ad774ea60252d3d94f78bee9b21ea3d21b21deba9a

fail() { echo "RK3568_RKNN_SDK_FAIL: $*" >&2; exit 1; }
matches_sha256() { printf '%s  %s\n' "$1" "$2" | sha256sum --check --status; }

case "$(uname -m)" in
  aarch64|arm64) ;;
  *) fail "RKNN Runtime $SDK_VERSION 安装器仅支持 Linux aarch64" ;;
esac

sdk_root="${ROCKCHIP_SDK_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)/.rk3568-sdk}"
library="$sdk_root/lib/librknnrt.so"
header="$sdk_root/include/rknn_api.h"
if [[ -e "$library" ]]; then
  matches_sha256 "$LIB_SHA256" "$library" || fail "已有 $library 与 SDK $SDK_VERSION 不匹配，请选择单独的 ROCKCHIP_SDK_ROOT"
fi
if [[ -e "$header" ]]; then
  matches_sha256 "$HEADER_SHA256" "$header" || fail "已有 $header 与 SDK $SDK_VERSION 不匹配，请选择单独的 ROCKCHIP_SDK_ROOT"
fi
if [[ -f "$library" && -f "$header" ]]; then exit 0; fi

work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
bundle="${EASYAIOT_RK3568_RKNN_BUNDLE_DIR:-}"
echo "[RK3568] 补齐 RKNN Runtime $SDK_VERSION"

stage_file() {
  local name="$1" remote_path="$2" expected="$3"
  if [[ -n "$bundle" ]]; then
    cp -- "$bundle/$name" "$work/$name" || fail "离线 SDK 缺少 $name"
  else
    curl --fail --silent --show-error --location --retry 1 --connect-timeout 8 --max-time 90 \
      "$SDK_URL/$remote_path" -o "$work/$name" \
      || fail "下载 $name 失败。可用 EASYAIOT_RK3568_RKNN_BUNDLE_DIR 指定离线 SDK 目录。"
  fi
  matches_sha256 "$expected" "$work/$name" || fail "$name 的 SHA-256 校验失败"
}

# Verify both artifacts before installing either. Never overwrite the vendor's loader.
if [[ ! -f "$library" ]]; then stage_file librknnrt.so aarch64/librknnrt.so "$LIB_SHA256"; fi
if [[ ! -f "$header" ]]; then stage_file rknn_api.h include/rknn_api.h "$HEADER_SHA256"; fi

install_missing_file() {
  local source="$1" destination="$2" temporary
  [[ -f "$source" ]] || return 0
  mkdir -p -- "$(dirname "$destination")"
  temporary="$(mktemp "$destination.XXXXXXXX")"
  install -m 0644 -- "$source" "$temporary"
  ln -T -- "$temporary" "$destination" || cmp -s -- "$source" "$destination"
  rm -f -- "$temporary"
}

install_missing_file "$work/librknnrt.so" "$library"
install_missing_file "$work/rknn_api.h" "$header"
