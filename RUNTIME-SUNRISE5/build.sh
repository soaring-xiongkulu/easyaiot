#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
bash scripts/sunrise5_preflight.sh --build
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel "${SUNRISE5_JOBS:-2}"
build/RUNTIME --version
