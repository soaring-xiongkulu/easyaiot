#!/usr/bin/env bash
set -euo pipefail
common="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
chip="${1:-}"
case "$chip" in 310B|310P) ;; *) exit 2 ;; esac
shift
base="$(dirname -- "$common")/RUNTIME-ASCEND-$chip"
source "$common/scripts/cann_env.sh"
load_cann_env
build_var="ASCEND_${chip}_BUILD_DIR"
build_dir="${!build_var:-$base/build}"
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
source=RUNTIME-ASCEND-$chip
VERSION
fi
