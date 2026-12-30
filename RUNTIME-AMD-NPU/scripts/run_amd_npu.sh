#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="${1:-}"
[[ -n "$CONFIG" ]] || { echo "用法: $0 <config.ini>" >&2; exit 2; }
DEPS_DIR="${EASYAIOT_AMD_NPU_DEPS_DIR:-${ROOT}/deps}"
if [[ -f "${DEPS_DIR}/env.sh" ]]; then
    # shellcheck disable=SC1091
    source "${DEPS_DIR}/env.sh"
elif [[ -f "${ROOT}/deploy.env" ]]; then
    # shellcheck disable=SC1091
    source "${ROOT}/deploy.env"
    export EASYAIOT_AMD_NPU_DEPS_DIR LD_LIBRARY_PATH
fi
exec "${EASYAIOT_AMD_NPU_BUILD_DIR:-${ROOT}/build}/RUNTIME" "$CONFIG"
