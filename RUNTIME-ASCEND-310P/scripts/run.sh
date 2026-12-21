#!/usr/bin/env bash
set -euo pipefail
bin_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source "$bin_dir/cann_env.sh"
load_cann_env
exec "$bin_dir/RUNTIME" "$@"
