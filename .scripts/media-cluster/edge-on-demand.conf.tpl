# 控制面「按需回源」边缘 SRS 配置模板
# 渲染: media_deployer.py apply --service edge（模板变量由 media-cluster.env / 环境变量提供）
#   变量: MEDIA_EDGE_ORIGIN(必需) MEDIA_EDGE_RTMP_PORT MEDIA_EDGE_HTTP_PORT MEDIA_EDGE_API_PORT
#
# 作用：边缘节点（盒子）本机常驻落流，只有观众播放时才从 origin 回源拉流；
#      空闲时与 origin 断开，不占用跨网带宽。
listen              ${MEDIA_EDGE_RTMP_PORT};
max_connections     300;
daemon              off;
srs_log_tank        console;

http_server {
    enabled         on;
    listen          ${MEDIA_EDGE_HTTP_PORT};
    dir             ./objs/nginx/html;
}

http_api {
    enabled         on;
    listen          ${MEDIA_EDGE_API_PORT};
    raw_api {
        enabled             on;
        allow_reload        on;
    }
}

stats {
    network         0;
}

vhost __defaultVhost__ {
    mode            remote;
    origin          ${MEDIA_EDGE_ORIGIN};

    play {
        gop_cache   on;
        queue_length 10;
    }

    http_remux {
        enabled     on;
        mount       [vhost]/[app]/[stream].flv;
    }
}
