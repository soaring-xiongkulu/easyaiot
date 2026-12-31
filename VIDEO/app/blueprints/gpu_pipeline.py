"""
端侧算法管线（gpu_pipeline workload）平台接口。

  POST /video/gpu-pipeline/deploy     生成 pipeline.json 并下发到计算节点拉起
  POST /video/gpu-pipeline/stop       停止管线并回收调度绑定
  GET  /video/gpu-pipeline/list       查询平台登记的管线任务与存活状态
  POST /video/gpu-pipeline/heartbeat  端侧心跳回写（run_pipeline.py 上报）

@author 翱翔的雄库鲁
@email andywebjava@163.com
@wechat EasyAIoT2025
"""
import logging

from flask import Blueprint, jsonify, request

from app.services import gpu_pipeline_service

gpu_pipeline_bp = Blueprint('gpu_pipeline', __name__)
logger = logging.getLogger(__name__)


@gpu_pipeline_bp.route('/deploy', methods=['POST'])
def deploy_pipeline():
    try:
        payload = request.get_json(force=True) or {}
        record = gpu_pipeline_service.deploy_pipeline(payload)
        return jsonify({'code': 0, 'msg': 'success', 'data': record})
    except ValueError as e:
        return jsonify({'code': 400, 'msg': str(e)}), 400
    except Exception as e:
        logger.error('算法管线下发失败: %s', e, exc_info=True)
        return jsonify({'code': 500, 'msg': f'算法管线下发失败: {e}'}), 500


@gpu_pipeline_bp.route('/stop', methods=['POST'])
def stop_pipeline():
    try:
        payload = request.get_json(force=True) or {}
        task_id = payload.get('taskId') or payload.get('task_id')
        node_id = payload.get('nodeId') or payload.get('node_id')
        record = gpu_pipeline_service.stop_pipeline(task_id, int(node_id) if node_id else None)
        return jsonify({'code': 0, 'msg': 'success', 'data': record})
    except ValueError as e:
        return jsonify({'code': 400, 'msg': str(e)}), 400
    except Exception as e:
        logger.error('算法管线停止失败: %s', e, exc_info=True)
        return jsonify({'code': 500, 'msg': f'算法管线停止失败: {e}'}), 500


@gpu_pipeline_bp.route('/list', methods=['GET'])
def list_pipelines():
    try:
        return jsonify({'code': 0, 'msg': 'success', 'data': gpu_pipeline_service.list_pipelines()})
    except Exception as e:
        logger.error('算法管线列表查询失败: %s', e, exc_info=True)
        return jsonify({'code': 500, 'msg': f'算法管线列表查询失败: {e}'}), 500


@gpu_pipeline_bp.route('/heartbeat', methods=['POST'])
def heartbeat():
    try:
        payload = request.get_json(force=True) or {}
        return jsonify({'code': 0, 'msg': 'success',
                        'data': gpu_pipeline_service.record_heartbeat(payload)})
    except ValueError as e:
        return jsonify({'code': 400, 'msg': str(e)}), 400
    except Exception as e:
        logger.error('算法管线心跳处理失败: %s', e, exc_info=True)
        return jsonify({'code': 500, 'msg': f'算法管线心跳处理失败: {e}'}), 500