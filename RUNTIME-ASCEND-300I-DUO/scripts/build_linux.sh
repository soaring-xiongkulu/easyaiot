#!/usr/bin/env bash
set -euo pipefail
base="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
source "$base/scripts/cann_env.sh"
load_cann_env
build_dir="${ASCEND_300I_DUO_BUILD_DIR:-$base/build}"
version="$(git -C "$base" rev-parse --short HEAD 2>/dev/null || printf unknown)"
cmake -S "$base" -B "$build_dir" \
    -DCANN_ROOT="${CANN_ROOT:-${ASCEND_HOME_PATH:-}}" -DRUNTIME_VERSION_STR="$version" "$@"
cmake --build "$build_dir" --parallel "${ASCEND_BUILD_JOBS:-2}"
if [[ -x "$build_dir/RUNTIME" ]]; then
    cat > "$build_dir/VERSION" <<VERSION
version=$version
git=$version
arch=$(uname -m)
built_at=$(date -u +%Y-%m-%dT%H:%M:%SZ)
source=RUNTIME-ASCEND-300I-DUO
VERSION
fi
