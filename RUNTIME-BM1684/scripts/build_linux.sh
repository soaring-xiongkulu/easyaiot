#!/usr/bin/env bash
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
build_dir="${EASYAIOT_BM1684_BUILD_DIR:-$root/build}"
build_type="${CMAKE_BUILD_TYPE:-Release}"
version="${RUNTIME_BM1684_VERSION:-$(git -C "$root" describe --always --dirty 2>/dev/null || echo dev)}"
sdk_library_path="$(bash "$root/scripts/bm1684_preflight.sh" --library-path)"
export LD_LIBRARY_PATH="$sdk_library_path${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

bash "$root/scripts/bm1684_preflight.sh" --build
cmake -S "$root" -B "$build_dir" \
  -DCMAKE_BUILD_TYPE="$build_type" \
  -DSOPHON_SDK_ROOT="${SOPHON_SDK_ROOT:-/opt/sophon/libsophon-current}" \
  -DSOPHON_MEDIA_ROOT="${SOPHON_MEDIA_ROOT:-/opt/sophon}" \
  -DRUNTIME_VERSION_STR="$version" \
  -DBUILD_TESTING=ON
cmake --build "$build_dir" --parallel "${EASYAIOT_BUILD_JOBS:-$(nproc)}"
ctest --test-dir "$build_dir" --output-on-failure
install -m 0644 "$root/../RUNTIME-BM1688/models/coco.names" "$root/models/coco.names"

cat > "$build_dir/VERSION" <<EOF_VERSION
version=$version
arch=$(uname -m)
build_mode=$build_type
source=RUNTIME-BM1684
built_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)
sdk=sophon-bm1684
EOF_VERSION

cat > "$root/deploy.env" <<EOF_ENV
RUNTIME_BM1684_BIN=$build_dir/RUNTIME
RUNTIME_BM1684_CONFIG_DIR=$root/config
RUNTIME_BM1684_CLASSES_PATH=$root/models/coco.names
LD_LIBRARY_PATH=$sdk_library_path
EOF_ENV
echo "[BM1684] 构建完成: $build_dir/RUNTIME"
