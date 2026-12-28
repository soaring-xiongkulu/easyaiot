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

ascend_products_targets() {
    command -v npu-smi >/dev/null 2>&1 || return 0
    local ids id product
    ids="$(timeout 3 npu-smi info -l 2>/dev/null | sed -n 's/^[[:space:]]*NPU[[:space:]]*ID[[:space:]]*:[[:space:]]*\([0-9][0-9]*\).*/\1/p')"
    if [[ -z "$ids" ]]; then
        ids="$(timeout 3 npu-smi info -m 2>/dev/null | awk 'NR > 1 && $1 ~ /^[0-9]+$/ {print $1}' | sort -u)"
    fi
    for id in $ids; do
        product="$(timeout 3 npu-smi info -t product -i "$id" 2>/dev/null)" || continue
        case "${product,,}" in
            *"atlas 300i duo"*) printf 'ascend300iduo\n' ;;
            *"atlas 300v"*) printf 'ascend300v\n' ;;
        esac
    done | sort -u
}

ascend_product_is_atlas_300v() {
    ascend_products_targets | grep -qx 'ascend300v'
}

ascend_product_is_atlas_300i_duo() {
    ascend_products_targets | grep -qx 'ascend300iduo'
}

detect_ascend_target() {
    local report targets products
    command -v npu-smi >/dev/null 2>&1 || return 1
    report="$(timeout 3 npu-smi info 2>/dev/null)" || return 1
    targets="$(ascend_targets_in_report "$report")"
    if [[ "$targets" == "ascend310p" ]]; then
        products="$(ascend_products_targets)"
        if [[ -z "$products" ]]; then
            if [[ "${report,,}" == *"atlas 300i duo"* ]]; then
                products='ascend300iduo'
            elif [[ "${report,,}" == *"atlas 300v"* ]]; then
                products='ascend300v'
            fi
        fi
        case "$products" in
            '') ;;
            ascend300v|ascend300iduo) targets="$products" ;;
            *) targets="ascend310p $products" ;;
        esac
    fi
    case "$targets" in
        ascend310b|ascend310p|ascend300v|ascend300iduo) printf '%s\n' "$targets" ;;
        '') return 1 ;;
        *) return 2 ;;
    esac
}
