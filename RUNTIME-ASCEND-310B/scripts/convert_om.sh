#!/usr/bin/env bash
set -euo pipefail
base="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
exec bash "$base/../RUNTIME-ASCEND-COMMON/scripts/convert_om.sh" 310B "$@"
