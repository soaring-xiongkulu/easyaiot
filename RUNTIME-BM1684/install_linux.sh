#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
exec bash "$root/../RUNTIME-BM1688/install_sophon.sh" bm1684 "$@"
