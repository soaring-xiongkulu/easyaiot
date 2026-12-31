#!/usr/bin/env bash

find_svp_atc() {
    local root="${SVP_ATC_ROOT:-}" candidate
    if [[ -n "$root" && -x "$root/atc/bin/atc" ]]; then
        printf '%s\n' "$root"
        return 0
    fi
    for candidate in \
        /opt/easyaiot/svp-atc/x86_64-linux \
        "${HOME:-}/edusight/canntoolkit/x86_64-linux"; do
        if [[ -x "$candidate/atc/bin/atc" ]]; then
            printf '%s\n' "$candidate"
            return 0
        fi
    done
    echo "Cannot locate the HiSilicon SVP ATC toolchain (atc/bin/atc). Install it and set SVP_ATC_ROOT." >&2
    return 1
}

load_svp_env() {
    local root
    root="$(find_svp_atc)" || return 1
    export SVP_ATC_ROOT="$root"
    export LD_LIBRARY_PATH="$root/atc/third_party_lib:$root/atc/lib64:$root/fwkacllib/lib64:$root/acllib/lib64:$root/toolkit/lib64${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
    export PATH="$root/atc/bin:$PATH"
    if [[ -d "$root/atc/python/site-packages" ]]; then
        export PYTHONPATH="$root/atc/python/site-packages${PYTHONPATH:+:$PYTHONPATH}"
    fi
}
