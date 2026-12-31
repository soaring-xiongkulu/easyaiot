"""图库批量图片分析接口（二期）。

与抓拍图库管理接口一致走网关鉴权，前缀 /video/snap/analysis：
- 批次：创建（图库多选 / 设备+时间范围）、列表、详情、取消
- 子项：列表（按状态过滤）、失败重跑
"""
from __future__ import annotations

import logging

from flask import Blueprint, jsonify, request

from models import db
from app.services import image_analysis_batch_service as service

image_analysis_batch_bp = Blueprint('image_analysis_batch', __name__)
logger = logging.getLogger(__name__)


def _created_by() -> str | None:
    value = (request.headers.get('X-User-Id') or request.headers.get('X-Username')
             or request.headers.get('X-User-Name') or '').strip()
    return value or None


@image_analysis_batch_bp.route('/snap/analysis/limits', methods=['GET'])
def analysis_limits():
    """批次上限（张数/字节/并发/重试/限速），前端据此做提交前校验与提示。"""
    return jsonify({'code': 0, 'msg': 'success', 'data': service.batch_limits()})


@image_analysis_batch_bp.route('/snap/analysis/batch', methods=['POST'])
def create_batch():
    """创建批量分析批次：objects（图库多选）或 device_id + 时间范围（服务端展开）。"""
    data = request.get_json(silent=True) or {}
    try:
        result = service.create_batch(data, created_by=_created_by())
        return jsonify({'code': 0, 'msg': 'success', 'data': result})
    except ValueError as exc:
        db.session.rollback()
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        db.session.rollback()
        logger.exception('创建批量分析批次失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@image_analysis_batch_bp.route('/snap/analysis/batch/list', methods=['GET'])
def batch_list():
    try:
        result = service.list_batches(
            status=(request.args.get('status') or '').strip() or None,
            page=int(request.args.get('pageNo', 1)),
            page_size=int(request.args.get('pageSize', 20)),
        )
        return jsonify({'code': 0, 'msg': 'success', 'data': result['items'],
                        'total': result['total']})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('查询批量分析批次失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@image_analysis_batch_bp.route('/snap/analysis/batch/detail', methods=['GET'])
def batch_detail():
    try:
        data = service.batch_detail(request.args.get('batch_id'))
        return jsonify({'code': 0, 'msg': 'success', 'data': data})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('查询批量分析批次详情失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@image_analysis_batch_bp.route('/snap/analysis/batch/cancel', methods=['POST'])
def batch_cancel():
    data = request.get_json(silent=True) or {}
    try:
        result = service.cancel_batch(data.get('batch_id'))
        return jsonify({'code': 0, 'msg': 'success', 'data': result})
    except ValueError as exc:
        db.session.rollback()
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        db.session.rollback()
        logger.exception('取消批量分析批次失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@image_analysis_batch_bp.route('/snap/analysis/item/list', methods=['GET'])
def item_list():
    try:
        result = service.list_items(
            request.args.get('batch_id'),
            status=(request.args.get('status') or '').strip() or None,
            page=int(request.args.get('pageNo', 1)),
            page_size=int(request.args.get('pageSize', 20)),
        )
        return jsonify({'code': 0, 'msg': 'success', 'data': result['items'],
                        'total': result['total']})
    except ValueError as exc:
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        logger.exception('查询批量分析子项失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500


@image_analysis_batch_bp.route('/snap/analysis/item/retry', methods=['POST'])
def item_retry():
    """重跑失败子项：传 item_ids 或 batch_id（该批次全部 dead/取消子项）。"""
    data = request.get_json(silent=True) or {}
    try:
        result = service.retry_items(data.get('item_ids'), data.get('batch_id'))
        return jsonify({'code': 0, 'msg': 'success', 'data': result})
    except ValueError as exc:
        db.session.rollback()
        return jsonify({'code': 400, 'msg': str(exc)}), 400
    except Exception as exc:
        db.session.rollback()
        logger.exception('重跑批量分析子项失败')
        return jsonify({'code': 500, 'msg': str(exc)}), 500