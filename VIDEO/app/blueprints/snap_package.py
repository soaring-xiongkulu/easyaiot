"""盒子抓拍采集云端接口。

阶段②：策略 / 事件窗口 / 上传凭证 / 上传完成（盒子侧，MEDIA_INTERNAL_TOKEN + X-Node-Id）。
阶段③：包列表 / 包详情 / 包内成员 / 整包下载 / 成员导出 / 策略配置读写（管理页面）。

鉴权：盒子接口走内部令牌，管理页面接口沿用 VIDEO 现有网关鉴权（与 /video/snap/space 一致），
盒子不持有对象存储凭证，上传走预签名 PUT 直连对象存储。

阶段④：采集任务下发（目标节点 / 配置预览 / 下发启动 / 停止 / 状态），
由本模块把 `[capture]` 运行配置经节点 Agent 下发到盒子侧的采集载体
（SENTINEL snap_capture 或 RUNTIME capture），不在云端做采集本身。
"""
from __future__ import annotations

import hmac
import logging
import os

from flask import Blueprint, Response, jsonify, request

from models import db
from app.services import snap_capture_dispatch_service as dispatch_service
from app.services import snap_package_service as service


snap_package_bp = Blueprint('snap_package', __name__)
logger = logging.getLogger(__name__)


def _internal_token_valid() -> bool:
    expected = (os.getenv('MEDIA_INTERNAL_TOKEN') or '').strip()
    provided = (request.headers.get('X-Media-Internal-Token')
                or request.headers.get('X-Agent-Token') or '').strip()
    return bool(expected and provided and hmac.compare_digest(expected, provided))


def _node_id() -> int | None:
    if not _internal_token_valid():
        return None
    raw = request.headers.get('X-Node-Id')
    if raw in (None, ''):
        raw = request.args.get('node_id')
    if raw in (None, ''):
        body = request.get_json(silent=True) or {}
        raw = body.get('node_id')
    try:
        node_id = int(raw)
    except (TypeError, ValueError):
        return None
    return node_id if node_id > 0 else None


@snap_package_bp.route('/snap/capture-policy', methods=['GET'])
def capture_policy():
    """下发采集策略：版本号、槽位、间隔、档位、限速、保留天数与相机清单。"""
    node_id = _node_id()
    if node_id is None:
        return jsonify({'code': 403, 'msg': '抓拍节点身份无效'}), 403
    query_node = request.args.get('node_id')
    if query_node not in (None, '') and str(query_node) != str(node_id):
        return jsonify({'code': 403, 'msg': 'node_id 与令牌身份不一致'}), 403
    try:
        payload = service.build_policy_response(node_id)
        return jsonify({'code': 0, 'msg': 'success', 'data': payload})
    except Exception as exc:
        logger.exception('下发抓拍策略失败 node=%s', node_id)
        return jsonify({'code': 503, 'msg': str(exc)}), 503


@snap_package_bp.route('/snap/event/active', methods=['GET'])
def event_active():
    """近窗口内有告警的设备清单，盒子据此续期事件帧抓拍。"""
    node_id = _node_id()
    if node_id is None:
        return jsonify({'code': 403, 'msg': '抓拍节点身份无效'}), 403
    try:
        events = service.active_events(node_id)
        return jsonify({'code': 0, 'msg': 'success', 'data': {'events': events}})
    except Exception as exc:
        logger.exception('查询事件窗口失败 node=%s', node_id)
        return jsonify({'code': 503, 'msg': str(exc)}), 503


@snap_package_bp.route('/snap/upload-ticket', methods=['POST'])
def upload_ticket():
    """签发单包/单图的最长 5 分钟 PUT 地址（一次可带包 + manifest）。"""
    node_id = _node_id()
    if node_id is None:
        return jsonify({'code': 403, 'msg': '抓拍节点身份无效'}), 403
    data = request.get_json(silent=True) or {}
    try:
        kind = str(data.get('kind') or '').strip().lower()
        device_id = str(data.get('device_id') or '').strip()
        objects = data.get('objects') or []
        if not device_id:
            raise ValueError('缺少 device_id')
        urls = service.issue_upload_tickets(node_id, kind, device_id, objects)
        return jsonify({'code': 0, 'msg': 'success', 'data': {'urls': urls, 'expires_in': 300}})
    except ValueError as exc:
        db.session.rollback()
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        db.session.rollback()
        logger.exception('签发抓拍上传凭证失败 node=%s', node_id)
        return jsonify({'code': 503, 'msg': str(exc)}), 503


@snap_package_bp.route('/snap/upload-complete', methods=['POST'])
def upload_complete():
    """确认上传：校验对象已落盘、记录包索引与保留期。"""
    node_id = _node_id()
    if node_id is None:
        return jsonify({'code': 403, 'msg': '抓拍节点身份无效'}), 403
    data = request.get_json(silent=True) or {}
    try:
        row = service.complete_upload(node_id, data)
        return jsonify({'code': 0, 'msg': 'success', 'data': {
            'package_id': row.id,
            'status': row.status,
            'expires_at': row.to_dict().get('expires_at'),
        }})
    except ValueError as exc:
        db.session.rollback()
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        db.session.rollback()
        logger.exception('确认抓拍上传失败 node=%s', node_id)
        return jsonify({'code': 503, 'msg': str(exc)}), 503


# --------------------------------------------------------------------------- 管理页面（包查看）

@snap_package_bp.route('/snap/package/list', methods=['GET'])
def package_list():
    """包列表：按节点/设备/类别/状态/时间窗分页查 snap_package 索引。"""
    try:
        result = service.list_packages(
            kind=(request.args.get('kind') or 'full').strip(),
            node_id=request.args.get('node_id'),
            device_id=(request.args.get('device_id') or '').strip() or None,
            status=(request.args.get('status') or '').strip() or None,
            start=request.args.get('startTime'),
            end=request.args.get('endTime'),
            page=int(request.args.get('pageNo', 1)),
            page_size=int(request.args.get('pageSize', 20)),
        )
        return jsonify({'code': 0, 'msg': 'success', 'data': result['items'],
                        'total': result['total']})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('查询抓拍包列表失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@snap_package_bp.route('/snap/package/detail', methods=['GET'])
def package_detail():
    """包详情：包索引 + manifest 条目（缺失时回退解析 zip 中央目录）。"""
    try:
        data = service.package_detail(request.args.get('package_id'))
        return jsonify({'code': 0, 'msg': 'success', 'data': data})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('查询抓拍包详情失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@snap_package_bp.route('/snap/package/member', methods=['GET'])
def package_member():
    """包内单张图片；thumb=1 返回 320px 缩略图（Range 读取 + 磁盘 LRU）。"""
    try:
        thumb = (request.args.get('thumb') or '').lower() in ('1', 'true', 'yes')
        content, mime = service.read_package_member(
            request.args.get('package_id'), request.args.get('member'), thumb=thumb)
        return Response(content, mimetype=mime, headers={
            'Cache-Control': 'private, max-age=86400',
            'Content-Disposition': 'inline',
        })
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('读取包内成员失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@snap_package_bp.route('/snap/package/download-url', methods=['GET'])
def package_download_url():
    """整包下载：返回预签名 GET 地址，避免经应用服务器转发。"""
    try:
        data = service.presign_package_download(request.args.get('package_id'))
        return jsonify({'code': 0, 'msg': 'success', 'data': data})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('签发整包下载地址失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@snap_package_bp.route('/snap/package/export', methods=['POST'])
def package_export():
    """按成员列表抽取并打包下发（上限 20 张 / 20MB）。"""
    data = request.get_json(silent=True) or {}
    try:
        result = service.export_package_members(data.get('package_id'), data.get('members'))
        return Response(result['content'], mimetype='application/zip', headers={
            'Content-Disposition': 'attachment; filename="%s"' % result['filename'],
            'X-Export-Count': str(result['count']),
            'X-Export-Bytes': str(result['bytes']),
        })
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('导出包内成员失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


# --------------------------------------------------------------------------- 管理页面（统计）

@snap_package_bp.route('/snap/package/stats', methods=['GET'])
def package_stats():
    """包统计/存储用量：总量、按类别、按日、按节点（含缺帧与占用字节）。"""
    try:
        data = service.package_stats(
            node_id=request.args.get('node_id'),
            device_id=(request.args.get('device_id') or '').strip() or None,
            start=request.args.get('startTime'),
            end=request.args.get('endTime'),
        )
        return jsonify({'code': 0, 'msg': 'success', 'data': data})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('查询抓拍包统计失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


# --------------------------------------------------------------------------- 管理页面（策略配置）

@snap_package_bp.route('/snap/capture-policy/config', methods=['GET'])
def capture_policy_config():
    """读取策略配置：全局片段、节点覆盖片段、生效策略、相机清单与预算。"""
    try:
        data = service.policy_config(request.args.get('node_id'))
        return jsonify({'code': 0, 'msg': 'success', 'data': data})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('读取抓拍策略配置失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@snap_package_bp.route('/snap/capture-policy/config', methods=['PUT'])
def save_capture_policy_config():
    """保存策略片段（服务端预算兜底：>90% 拒绝、单包超限拒绝、限速下限拒绝）。"""
    data = request.get_json(silent=True) or {}
    try:
        result = service.save_policy_config(
            str(data.get('scope') or 'global').strip(),
            data.get('node_id'),
            data.get('payload') or {},
        )
        return jsonify({'code': 0, 'msg': 'success', 'data': result})
    except ValueError as exc:
        db.session.rollback()
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        db.session.rollback()
        logger.exception('保存抓拍策略配置失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@snap_package_bp.route('/snap/capture-policy/preview', methods=['GET'])
def capture_policy_preview():
    """多节点预览：逐节点返回相机数与带宽预算，便于批量下发前评估。"""
    try:
        data = service.policy_preview(request.args.get('node_ids'))
        return jsonify({'code': 0, 'msg': 'success', 'data': data})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('预览多节点抓拍策略失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@snap_package_bp.route('/snap/capture-policy/batch', methods=['POST'])
def capture_policy_batch():
    """批量应用策略：逐节点校验预算后落库；dry_run=true 只回预览。"""
    data = request.get_json(silent=True) or {}
    try:
        result = service.apply_policy_batch(
            data.get('node_ids'), data.get('payload') or {},
            dry_run=bool(data.get('dry_run')),
        )
        return jsonify({'code': 0, 'msg': 'success', 'data': result})
    except ValueError as exc:
        db.session.rollback()
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        db.session.rollback()
        logger.exception('批量应用抓拍策略失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


# --------------------------------------------------------------------------- 管理页面（抽样帧分析）

@snap_package_bp.route('/snap/sample/scan', methods=['POST'])
def sample_scan():
    """手动扫描 snap-sample/：补建包索引/图库行，并按需触发 AI 自动分析。"""
    data = request.get_json(silent=True) or {}
    try:
        analyze = bool(data['analyze']) if 'analyze' in data and data['analyze'] is not None else None
        result = service.scan_sample_objects(lookback_days=data.get('lookback_days'), analyze=analyze)
        return jsonify({'code': 0, 'msg': 'success', 'data': result})
    except ValueError as exc:
        db.session.rollback()
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        db.session.rollback()
        logger.exception('扫描抽样帧失败')
        return jsonify({'code': 503, 'msg': str(exc)}), 503


@snap_package_bp.route('/snap/sample/analysis/list', methods=['GET'])
def sample_analysis_list():
    """抽样帧分析列表（按节点/设备/状态分页）。"""
    try:
        result = service.list_sample_analysis(
            node_id=request.args.get('node_id'),
            device_id=(request.args.get('device_id') or '').strip() or None,
            status=(request.args.get('status') or '').strip() or None,
            page=int(request.args.get('pageNo', 1)),
            page_size=int(request.args.get('pageSize', 20)),
        )
        return jsonify({'code': 0, 'msg': 'success', 'data': result['items'],
                        'total': result['total']})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('查询抽样帧分析列表失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


# --------------------------------------------------------------------------- 管理页面（采集任务下发）

@snap_package_bp.route('/snap/capture-task/targets', methods=['GET'])
def capture_task_targets():
    """可选下发节点：已登记 Agent 凭据的节点 + 有设备接入但未上报的节点。"""
    try:
        data = dispatch_service.list_targets()
        data['api_base'] = dispatch_service.api_base_for_host(request.host)
        return jsonify({'code': 0, 'msg': 'success', 'data': data})
    except Exception as exc:
        logger.exception('查询采集任务节点失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@snap_package_bp.route('/snap/capture-task/ini', methods=['GET'])
def capture_task_ini_preview():
    """预览下发到盒子的 [capture] 运行配置（不触发启动）。"""
    try:
        target = dispatch_service.resolve_target({
            'node_id': request.args.get('node_id'),
            'host': request.args.get('host'),
            'agent_port': request.args.get('agent_port'),
            'agent_token': request.args.get('agent_token'),
        })
        api_base = request.args.get('api_base') or dispatch_service.api_base_for_host(request.host)
        return jsonify({'code': 0, 'msg': 'success', 'data': {
            'node_id': target.node_id,
            'host': target.host,
            'ini_path': dispatch_service.capture_ini_path(target.node_id),
            'ini': dispatch_service.capture_ini_text(target.node_id, api_base),
            'api_base': api_base,
        }})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('预览采集任务配置失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@snap_package_bp.route('/snap/capture-task/dispatch', methods=['POST'])
def capture_task_dispatch():
    """下发并启动节点上的抓拍采集任务（经节点 Agent /workload/deploy）。"""
    data = request.get_json(silent=True) or {}
    try:
        if not str(data.get('api_base') or '').strip():
            data['api_base'] = dispatch_service.api_base_for_host(request.host)
        result = dispatch_service.dispatch_capture(data)
        return jsonify({'code': 0, 'msg': 'success', 'data': result})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('下发采集任务失败')
        return jsonify({'code': 503, 'msg': str(exc)}), 503


@snap_package_bp.route('/snap/capture-task/stop', methods=['POST'])
def capture_task_stop():
    """停止节点上的抓拍采集任务。"""
    data = request.get_json(silent=True) or {}
    try:
        result = dispatch_service.stop_capture(data)
        return jsonify({'code': 0, 'msg': 'success', 'data': result})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('停止采集任务失败')
        return jsonify({'code': 503, 'msg': str(exc)}), 503


@snap_package_bp.route('/snap/capture-task/status', methods=['GET'])
def capture_task_status():
    """查询节点上抓拍采集任务是否在跑。"""
    try:
        result = dispatch_service.capture_status({
            'node_id': request.args.get('node_id'),
            'host': request.args.get('host'),
            'agent_port': request.args.get('agent_port'),
            'agent_token': request.args.get('agent_token'),
        })
        return jsonify({'code': 0, 'msg': 'success', 'data': result})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('查询采集任务状态失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@snap_package_bp.route('/snap/sample/analysis/retry', methods=['POST'])
def sample_analysis_retry():
    """重试抽样帧分析（按 analysis_id 或 package_id）。"""
    data = request.get_json(silent=True) or {}
    try:
        result = service.retry_sample_analysis(data.get('analysis_id'), data.get('package_id'))
        return jsonify({'code': 0, 'msg': 'success', 'data': result})
    except ValueError as exc:
        db.session.rollback()
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        db.session.rollback()
        logger.exception('重试抽样帧分析失败')
        return jsonify({'code': 503, 'msg': str(exc)}), 503