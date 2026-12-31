#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="${1:-}"
[[ -n "$CONFIG" ]] || { echo "用法: $0 <config.ini>" >&2; exit 2; }
DEPS_DIR="${EASYAIOT_HISI_DEPS_DIR:-/opt/easyaiot/hisi-deps}"
if [[ -f "${DEPS_DIR}/env.sh" ]]; then
    # shellcheck disable=SC1091
    source "${DEPS_DIR}/env.sh"
elif [[ -f "${ROOT}/env.sh" ]]; then
    # shellcheck disable=SC1091
    source "${ROOT}/env.sh"
elif [[ -f "${ROOT}/deploy.env" ]]; then
    # shellcheck disable=SC1091
    source "${ROOT}/deploy.env"
    export LD_LIBRARY_PATH EASYAIOT_HISI_DEPS_DIR
fi
exec "${EASYAIOT_HI3519DV500_BUILD_DIR:-${EASYAIOT_HISI_BUILD_DIR:-${ROOT}/build}}/RUNTIME" "$CONFIG"
