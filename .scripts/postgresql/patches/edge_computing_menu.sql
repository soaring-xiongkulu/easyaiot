-- 系统库 ruoyi-vue-pro20。已有数据卷只增补菜单，保留现场配置和其他角色的授权。
DO $$
DECLARE
    edge_id bigint;
    admin public.system_role%ROWTYPE;
BEGIN
    LOCK TABLE public.system_menu, public.system_role_menu IN SHARE ROW EXCLUSIVE MODE;

    SELECT id INTO edge_id FROM public.system_menu
    WHERE parent_id = 0 AND component = 'edge-computing/index' AND deleted = 0
    ORDER BY id LIMIT 1;

    IF edge_id IS NULL THEN
        -- 路由已被定制或主动删除时尊重原有配置。
        IF EXISTS (SELECT 1 FROM public.system_menu WHERE component = 'edge-computing/index'
                   OR component_name = 'EdgeComputingIndex'
                   OR (parent_id = 0 AND trim(both '/' from path) IN ('edge-computing', 'edge-computing/index'))) THEN
            RETURN;
        END IF;

        -- 旧版初始化库的菜单序列可能落后于实际主键。
        PERFORM setval('public.system_menu_seq', max(id))
        FROM public.system_menu HAVING max(id) >= (SELECT last_value FROM public.system_menu_seq);
        INSERT INTO public.system_menu (
            id, name, permission, type, sort, parent_id, path, icon, component, component_name,
            status, visible, keep_alive, always_show, creator, updater, deleted
        ) VALUES (
            nextval('public.system_menu_seq'), '边缘计算', 'edge:node:query', 2, 24, 0,
            'edge-computing/index', 'ant-design:deployment-unit-outlined', 'edge-computing/index',
            'EdgeComputingIndex', 0, true, true, true, '1', '1', 0
        ) RETURNING id INTO edge_id;
    END IF;

    SELECT * INTO admin FROM public.system_role WHERE code = 'super_admin' AND deleted = 0 AND status = 0
    ORDER BY id LIMIT 1;
    IF NOT FOUND OR EXISTS (
        SELECT 1 FROM public.system_role_menu WHERE role_id = admin.id
        AND tenant_id = admin.tenant_id AND menu_id = edge_id
    ) THEN
        RETURN;
    END IF;

    PERFORM setval('public.system_role_menu_seq', max(id))
    FROM public.system_role_menu HAVING max(id) >= (SELECT last_value FROM public.system_role_menu_seq);
    INSERT INTO public.system_role_menu (id, role_id, menu_id, creator, updater, deleted, tenant_id)
    VALUES (nextval('public.system_role_menu_seq'), admin.id, edge_id, '1', '1', 0, admin.tenant_id);
END $$;
