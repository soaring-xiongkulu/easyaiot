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

ascend_product_is_atlas_300v() {
    command -v npu-smi >/dev/null 2>&1 || return 1
    local ids id product
    ids="$(timeout 3 npu-smi info -l 2>/dev/null | sed -n 's/^[[:space:]]*NPU[[:space:]]*ID[[:space:]]*:[[:space:]]*\([0-9][0-9]*\).*/\1/p')"
    if [[ -z "$ids" ]]; then
        ids="$(timeout 3 npu-smi info -m 2>/dev/null | awk 'NR > 1 && $1 ~ /^[0-9]+$/ {print $1}' | sort -u)"
    fi
    for id in $ids; do
        product="$(timeout 3 npu-smi info -t product -i "$id" 2>/dev/null)" || continue
        case "${product,,}" in
            *"atlas 300v"*) return 0 ;;
        esac
    done
    return 1
}

detect_ascend_target() {
    local report targets
    command -v npu-smi >/dev/null 2>&1 || return 1
    report="$(timeout 3 npu-smi info 2>/dev/null)" || return 1
    targets="$(ascend_targets_in_report "$report")"
    if [[ "$targets" == "ascend310p" ]]; then
        if [[ "${report,,}" == *"atlas 300v"* ]] || ascend_product_is_atlas_300v; then
            targets='ascend300v'
        fi
    fi
    case "$targets" in
        ascend310b|ascend310p|ascend300v) printf '%s\n' "$targets" ;;
        '') return 1 ;;
        *) return 2 ;;
    esac
}
