#!/usr/bin/env bash
# 历史数据卷不会重新导入系统库。只执行菜单增量，避免覆盖已有数据。
set -euo pipefail
[[ "${EASYAIOT_DEPLOY_PROFILE:-full}" != edge ]] || exit 0

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
docker exec -i postgres-server psql -X -U postgres -d ruoyi-vue-pro20 -v ON_ERROR_STOP=1 \
    < "$script_dir/../postgresql/patches/edge_computing_menu.sql"
