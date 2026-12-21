#!/usr/bin/env bash

ascend_targets_in_report() {
    local report="${1,,}"
    local family
    for family in b p; do
        if [[ "$report" =~ (^|[^[:alnum:]_])(ascend[[:space:]_-]*)?310${family}[0-9]*([^[:alnum:]_]|$) ]]; then
            printf 'ascend310%s\n' "$family"
        fi
    done
}

detect_ascend_target() {
    local report targets
    command -v npu-smi >/dev/null 2>&1 || return 1
    report="$(timeout 3 npu-smi info 2>/dev/null)" || return 1
    targets="$(ascend_targets_in_report "$report")"
    case "$targets" in
        ascend310b|ascend310p) printf '%s\n' "$targets" ;;
        '') return 1 ;;
        *) return 2 ;;
    esac
}
