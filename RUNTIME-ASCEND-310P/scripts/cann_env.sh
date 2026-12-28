#!/usr/bin/env bash

find_cann_env() {
    local env_script="${ASCEND_CANN_ENV:-}" candidate
    if [[ -z "$env_script" && -n "${ASCEND_HOME_PATH:-}" && -r "${ASCEND_HOME_PATH}/set_env.sh" ]]; then
        env_script="${ASCEND_HOME_PATH}/set_env.sh"
    fi
    if [[ -z "$env_script" ]]; then
        for candidate in /usr/local/Ascend/cann/set_env.sh \
            /usr/local/Ascend/ascend-toolkit/set_env.sh /usr/local/Ascend/nnrt/set_env.sh \
            "${HOME:-}/Ascend/cann/set_env.sh" "${HOME:-}/Ascend/ascend-toolkit/set_env.sh"; do
            if [[ -r "$candidate" ]]; then
                env_script="$candidate"
                break
            fi
        done
    fi
    if [[ ! -r "$env_script" ]]; then
        echo "Cannot locate CANN set_env.sh. Install CANN and set ASCEND_CANN_ENV if needed." >&2
        return 1
    fi
    printf '%s\n' "$env_script"
}

load_cann_env() {
    local env_script
    env_script="$(find_cann_env)" || return 1
    # Vendor environment scripts may expand variables that have not been set.
    local result=0 had_nounset=0
    if [[ $- == *u* ]]; then had_nounset=1; set +u; fi
    source "$env_script" || result=$?
    if (( had_nounset )); then set -u; fi
    return "$result"
}
