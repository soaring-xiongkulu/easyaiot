#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export ROCKCHIP_SDK_ROOT="${ROCKCHIP_SDK_ROOT:-$ROOT/.rk3568-sdk}"
bash "$ROOT/scripts/ensure_rknn_sdk.sh"
bash "$ROOT/scripts/rk3568_preflight.sh" --build

BUILD_DIR="${EASYAIOT_RK3568_BUILD_DIR:-$ROOT/build}"
cmake -S "$ROOT" -B "$BUILD_DIR" \
  -DCMAKE_BUILD_TYPE="${CMAKE_BUILD_TYPE:-Release}" \
  -DRKNN_LIBRARY:FILEPATH="$ROCKCHIP_SDK_ROOT/lib/librknnrt.so" \
  -DRKNN_INCLUDE_DIR:PATH="$ROCKCHIP_SDK_ROOT/include" \
  -DROCKCHIP_SDK_ROOT="$ROCKCHIP_SDK_ROOT" \
  -DRUNTIME_VERSION_STR="${RUNTIME_VERSION:-rk3568-dev}"
cmake --build "$BUILD_DIR" --parallel "${BUILD_JOBS:-2}"
echo "OK: $BUILD_DIR/RUNTIME"
echo "OK: $BUILD_DIR/RUNTIME-RK3568-BENCH"
