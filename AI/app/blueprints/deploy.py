"""
模型部署服务路由
@author 翱翔的雄库鲁
@email andywebjava@163.com
@wechat EasyAIoT2025
"""
import base64
import json
import logging
import os
import time
from datetime import datetime, timedelta
import requests
from flask import Blueprint, request, jsonify
from sqlalchemy import desc

from db_models import db, Model, AIService, beijing_now
from app.services.deploy_service import (
    deploy_model,
    start_service,
    stop_service,
    restart_service,
    delete_service,
    get_service_logs
)

deploy_service_bp = Blueprint('deploy_service', __name__)
logger = logging.getLogger(__name__)


# 部署服务列表查询（按service_name分组）
@deploy_service_bp.route('/list', methods=['GET'])
def get_deploy_services():
    try:
        page_no = int(request.args.get('pageNo', 1))
        page_size = int(request.args.get('pageSize', 10))
        model_id = request.args.get('model_id', '').strip()
        server_ip = request.args.get('server_ip', '').strip()
        status_filter = request.args.get('status', '').strip()

        if page_no < 1 or page_size < 1:
            return jsonify({
                'code': 400,
                'msg': '参数错误：pageNo和pageSize必须为正整数'
            }), 400

        # 构建基础查询（使用 LEFT JOIN 支持 model_id 为空的情况）
        base_query = db.session.query(AIService, Model.name.label('model_name')).outerjoin(
            Model, AIService.model_id == Model.id
        )

        # 应用过滤条件
        if model_id:
            try:
                model_id_int = int(model_id)
                base_query = base_query.filter(AIService.model_id == model_id_int)
            except ValueError:
                pass
        
        if server_ip:
            base_query = base_query.filter(AIService.server_ip.ilike(f'%{server_ip}%'))
        
        # 支持状态过滤：只保留running和stopped
        if status_filter in ['stopped', 'running']:
            base_query = base_query.filter(AIService.status == status_filter)

        # 获取所有符合条件的服务
        all_services = base_query.all()
        
        # 按service_name分组
        grouped_services = {}
        for service, model_name in all_services:
            service_name = service.service_name
            if service_name not in grouped_services:
                grouped_services[service_name] = {
                    'services': [],
                    'model_name': model_name
                }
            grouped_services[service_name]['services'].append((service, model_name))
        
        # 为每个service_name生成一条合并记录
        merged_records = []
        for service_name, group_data in grouped_services.items():
            services_list = group_data['services']
            model_name = group_data['model_name']
            
            # 使用第一个服务作为主记录（按创建时间倒序，取最新的）
            services_list.sort(key=lambda x: x[0].created_at if x[0].created_at else datetime.min, reverse=True)
            main_service, _ = services_list[0]
            
            # 计算副本数
            replica_count = len(services_list)
            
            # 计算各状态的实例数（只保留running和stopped）
            statuses = [s[0].status for s in services_list]
            # 将offline和error状态转换为stopped
            normalized_statuses = ['stopped' if s in ['offline', 'error'] else s for s in statuses]
            running_count = sum(1 for status in normalized_statuses if status == 'running')
            stopped_count = sum(1 for status in normalized_statuses if status == 'stopped')
            
            # 计算聚合状态：如果有任何一个running，则显示running；否则显示stopped
            if 'running' in normalized_statuses:
                aggregated_status = 'running'
            else:
                aggregated_status = 'stopped'
            
            # 构建合并后的记录
            service_dict = main_service.to_dict()
            service_dict['model_name'] = model_name if model_name else None
            service_dict['replica_count'] = replica_count
            service_dict['status'] = aggregated_status
            service_dict['running_count'] = running_count
            service_dict['stopped_count'] = stopped_count
            
            # 如果服务记录中没有版本和格式，从Model表获取
            if not service_dict.get('model_version'):
                model = Model.query.get(main_service.model_id)
                if model:
                    service_dict['model_version'] = model.version
            if not service_dict.get('format'):
                model = Model.query.get(main_service.model_id)
                if model:
                    model_path = model.model_path or model.onnx_model_path or model.torchscript_model_path or model.tensorrt_model_path or model.openvino_model_path
                    if model_path:
                        model_path_lower = model_path.lower()
                        if model_path_lower.endswith('.onnx') or 'onnx' in model_path_lower:
                            service_dict['format'] = 'onnx'
                        elif model_path_lower.endswith(('.pt', '.pth')):
                            service_dict['format'] = 'pytorch'
                        elif 'openvino' in model_path_lower:
                            service_dict['format'] = 'openvino'
                        elif 'tensorrt' in model_path_lower:
                            service_dict['format'] = 'tensorrt'
                        elif model.onnx_model_path:
                            service_dict['format'] = 'onnx'
                        elif model.torchscript_model_path:
                            service_dict['format'] = 'torchscript'
                        elif model.tensorrt_model_path:
                            service_dict['format'] = 'tensorrt'
                        elif model.openvino_model_path:
                            service_dict['format'] = 'openvino'
            
            pipeline_models = []
            pipeline_streams = 0
            spec_raw = getattr(main_service, 'engine_spec', None)
            if spec_raw:
                try:
                    spec = json.loads(spec_raw) if isinstance(spec_raw, str) else spec_raw
                except (TypeError, ValueError):
                    spec = None
                if isinstance(spec, dict):
                    streams = spec.get('streams')
                    if isinstance(streams, list) and streams:
                        pipeline_streams = len(streams)
                        for stream_item in streams:
                            if isinstance(stream_item, dict) and isinstance(stream_item.get('models'), list):
                                pipeline_models.extend(stream_item['models'])
                    elif isinstance(spec.get('models'), list):
                        pipeline_models = spec['models']
                        pipeline_streams = 1 if pipeline_models else 0
            engines = set()
            for index, item in enumerate(pipeline_models):
                if isinstance(item, dict):
                    engines.add(str(item.get('engine') or item.get('model_path') or index))
                else:
                    engines.add(str(index))
            service_dict['pipeline_model_count'] = len(engines)
            service_dict['pipeline_stream_count'] = pipeline_streams

            merged_records.append(service_dict)
        
        # 按创建时间倒序排序
        merged_records.sort(key=lambda x: x.get('created_at') or '', reverse=True)
        
        # 手动分页
        total = len(merged_records)
        start_idx = (page_no - 1) * page_size
        end_idx = start_idx + page_size
        paginated_records = merged_records[start_idx:end_idx]

        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': paginated_records,
            'total': total
        })

    except ValueError:
        return jsonify({
            'code': 400,
            'msg': '参数类型错误：pageNo和pageSize需为整数'
        }), 400
    except Exception as e:
        logger.error(f'查询部署服务失败: {str(e)}')
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


# 部署模型服务
@deploy_service_bp.route('/deploy', methods=['POST'])
def deploy_model_route():
    try:
        data = request.get_json()
        model_id = data.get('model_id')
        start_port = int(data.get('start_port', 8000))
        target_node_id = data.get('target_node_id')
        auto_schedule = bool(data.get('auto_schedule', False))
        prefer_gpu = data.get('prefer_gpu')
        if prefer_gpu is not None:
            prefer_gpu = bool(prefer_gpu)
        if target_node_id is not None:
            target_node_id = int(target_node_id)

        engine_spec = data.get('engine_spec')
        if engine_spec is not None and not isinstance(engine_spec, str):
            engine_spec = json.dumps(engine_spec, ensure_ascii=False)
        input_source = data.get('input_source')
        push_url = data.get('push_url')
        engine_mode = (data.get('engine_mode') or '').strip() or None
        service_name = (data.get('service_name') or '').strip() or None
        # 设备侧元数据（部署页「盒子环境预检」采集），用于 engine 制品命中校验
        engine_requirement = data.get('engine_requirement')
        if not isinstance(engine_requirement, dict):
            engine_requirement = None
        # 部署格式（可选）：tensorrt/pytorch/onnx/torchscript/openvino；
        # 不传时远程服务模式默认用 TensorRT 引擎，本机部署保持原权重
        deploy_format = (data.get('deploy_format') or '').strip() or None

        if not model_id:
            return jsonify({
                'code': 400,
                'msg': '缺少必要参数：model_id'
            }), 400

        result = deploy_model(
            int(model_id),
            start_port,
            target_node_id=target_node_id,
            auto_schedule=auto_schedule,
            prefer_gpu=prefer_gpu,
            engine_spec=engine_spec,
            input_source=input_source,
            push_url=push_url,
            engine_mode=engine_mode,
            service_name=service_name,
            engine_requirement=engine_requirement,
            deploy_format=deploy_format,
        )
        return jsonify(result)

    except ValueError as e:
        return jsonify({
            'code': 400,
            'msg': str(e)
        }), 400
    except Exception as e:
        logger.error(f"部署模型失败: {str(e)}", exc_info=True)
        db.session.rollback()
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


# 读取目标节点上的引擎/类别文件清单（节点侧只读资产服务，默认 9170）
@deploy_service_bp.route('/node_assets', methods=['GET'])
def get_node_assets():
    try:
        node_id = request.args.get('node_id', type=int)
        if not node_id:
            return jsonify({
                'code': 400,
                'msg': '缺少必要参数：node_id'
            }), 400

        from app.utils import node_client
        node = node_client.get_node(node_id)
        host = (node.get('host') or '').strip()
        if not host:
            return jsonify({
                'code': 404,
                'msg': f'节点 #{node_id} 未返回主机地址'
            }), 404

        port = int(os.getenv('NODE_ASSETS_PORT', '9170'))
        root = (request.args.get('root') or '').strip()
        resp = requests.get(
            f'http://{host}:{port}/assets',
            params={'root': root} if root else None,
            timeout=8,
        )
        resp.raise_for_status()
        payload = resp.json()
        if payload.get('code') != 0:
            raise RuntimeError(payload.get('msg') or '节点资产服务返回失败')
        data = payload.get('data') or {}
        data.update({'node_id': node_id, 'node_host': host, 'available': True})
        return jsonify({'code': 0, 'msg': 'success', 'data': data})
    except Exception as e:
        # 节点未安装资产服务或端口不通时不报错，前端降级为手工输入路径
        logger.warning(f'读取节点资产失败: {str(e)}')
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'available': False,
                'reason': str(e),
                'dirs': [],
                'node_id': request.args.get('node_id', type=int),
            }
        })


# 盒子环境预检：trtexec 是否在 PATH、显存是否够、磁盘缓存目录是否可写
# 与 node_assets 一致：节点未安装资产服务/端口不通时降级返回 available=false，不弹错误
@deploy_service_bp.route('/box_preflight', methods=['GET'])
def box_preflight():
    node_id = request.args.get('node_id', type=int)
    try:
        if not node_id:
            return jsonify({
                'code': 400,
                'msg': '缺少必要参数：node_id'
            }), 400

        from app.utils import node_client
        node = node_client.get_node(node_id)
        host = (node.get('host') or '').strip()
        if not host:
            return jsonify({
                'code': 404,
                'msg': f'节点 #{node_id} 未返回主机地址'
            }), 404

        port = int(os.getenv('NODE_ASSETS_PORT', '9170'))
        params = {}
        cache_dir = (request.args.get('cache_dir') or '').strip()
        if cache_dir:
            params['cache_dir'] = cache_dir
        resp = requests.get(f'http://{host}:{port}/preflight', params=params or None, timeout=20)
        resp.raise_for_status()
        payload = resp.json()
        if payload.get('code') != 0:
            raise RuntimeError(payload.get('msg') or '盒子环境预检返回失败')
        data = payload.get('data') or {}
        data.update({'node_id': node_id, 'node_host': host, 'available': True})
        return jsonify({'code': 0, 'msg': 'success', 'data': data})
    except Exception as e:
        logger.warning(f'盒子环境预检失败: {str(e)}')
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'available': False,
                'reason': str(e),
                'node_id': node_id,
                'checks': [],
            }
        })


# 推理测试：管理端是 https 页面，不能直连盒子 http /inference（混合内容），
# 必须由 AI 服务代转发一张图片到节点上的常驻推理服务（trt_service 模式）。
@deploy_service_bp.route('/<int:service_id>/inference_test', methods=['POST'])
def inference_test(service_id):
    started = time.time()
    try:
        service = AIService.query.get(service_id)
        if service is None:
            return jsonify({'code': 404, 'msg': '服务不存在'}), 404
        if (service.engine_mode or '').strip().lower() == 'pipeline':
            return jsonify({
                'code': 400,
                'msg': '管线模式（多模型 + 推流）没有单图推理接口，请改用服务模式部署后再测试'
            }), 400
        if (service.status or '').lower() != 'running':
            return jsonify({'code': 400, 'msg': f'服务当前状态为 {service.status}，请先启动服务'}), 400

        host = (service.server_ip or '').strip()
        if not host or not service.port:
            return jsonify({'code': 400, 'msg': '服务缺少节点 IP/端口信息，无法测试'}), 400

        payload = None
        file = request.files.get('file') or request.files.get('image')
        if file is not None:
            payload = file.read()
        else:
            data = request.get_json(silent=True) or {}
            image_base64 = str(data.get('image_base64') or '').strip()
            if image_base64:
                if ',' in image_base64 and image_base64.startswith('data:'):
                    image_base64 = image_base64.split(',', 1)[1]
                payload = base64.b64decode(image_base64)
        if not payload:
            return jsonify({'code': 400, 'msg': '缺少必要参数：file（图片文件）或 image_base64'}), 400

        endpoint = f'http://{host}:{service.port}/inference'
        try:
            resp = requests.post(
                endpoint,
                data=payload,
                headers={'Content-Type': 'application/octet-stream'},
                timeout=60,
            )
        except requests.RequestException as e:
            return jsonify({
                'code': 502,
                'msg': f'调用节点推理接口失败（{endpoint}）：{str(e)}'
            }), 502

        latency_ms = int((time.time() - started) * 1000)
        try:
            result = resp.json()
        except ValueError:
            result = {'raw': resp.text[:2000]}
        return jsonify({
            'code': 0 if resp.status_code < 400 else 502,
            'msg': 'success' if resp.status_code < 400 else f'节点推理返回 {resp.status_code}',
            'data': {
                'service_id': service.id,
                'service_name': service.service_name,
                'endpoint': endpoint,
                'http_status': resp.status_code,
                'latency_ms': latency_ms,
                'image_bytes': len(payload),
                'result': result,
            }
        })
    except Exception as e:
        logger.error(f'推理测试失败: {str(e)}', exc_info=True)
        return jsonify({'code': 500, 'msg': f'服务器内部错误: {str(e)}'}), 500


# 管线模板（单路 / 双路）：读取 AI/config/pipeline_profiles.json，供部署弹窗一键带出各路参数
@deploy_service_bp.route('/pipeline_profiles', methods=['GET'])
def get_pipeline_profiles():
    try:
        ai_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        path = os.path.join(ai_root, 'config', 'pipeline_profiles.json')
        with open(path, 'r', encoding='utf-8') as handle:
            data = json.load(handle)
        return jsonify({'code': 0, 'msg': 'success', 'data': data})
    except FileNotFoundError:
        return jsonify({
            'code': 404,
            'msg': '管线模板文件不存在: AI/config/pipeline_profiles.json'
        }), 404
    except Exception as e:
        logger.error(f'读取管线模板失败: {str(e)}')
        return jsonify({
            'code': 500,
            'msg': f'读取管线模板失败: {str(e)}'
        }), 500


@deploy_service_bp.route('/<int:service_id>/start', methods=['POST'])
def start_service_route(service_id):
    try:
        result = start_service(service_id)
        return jsonify(result)
    except ValueError as e:
        return jsonify({
            'code': 400,
            'msg': str(e)
        }), 400
    except Exception as e:
        logger.error(f"启动服务失败: {str(e)}", exc_info=True)
        db.session.rollback()
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


# 停止服务
@deploy_service_bp.route('/<int:service_id>/stop', methods=['POST'])
def stop_service_route(service_id):
    try:
        result = stop_service(service_id)
        return jsonify(result)
    except ValueError as e:
        return jsonify({
            'code': 400,
            'msg': str(e)
        }), 400
    except Exception as e:
        logger.error(f"停止服务失败: {str(e)}", exc_info=True)
        db.session.rollback()
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


# 重启服务
@deploy_service_bp.route('/<int:service_id>/restart', methods=['POST'])
def restart_service_route(service_id):
    try:
        result = restart_service(service_id)
        return jsonify(result)
    except ValueError as e:
        return jsonify({
            'code': 400,
            'msg': str(e)
        }), 400
    except Exception as e:
        logger.error(f"重启服务失败: {str(e)}", exc_info=True)
        db.session.rollback()
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


# 查看日志
@deploy_service_bp.route('/<int:service_id>/logs', methods=['GET'])
def get_service_logs_route(service_id):
    try:
        lines = int(request.args.get('lines', 100))
        date = request.args.get('date', '').strip()
        
        result = get_service_logs(service_id, lines, date if date else None)
        return jsonify(result)
    except ValueError as e:
        return jsonify({
            'code': 400,
            'msg': str(e)
        }), 400
    except Exception as e:
        logger.error(f"获取日志失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


# 接收心跳
@deploy_service_bp.route('/heartbeat', methods=['POST'])
def receive_heartbeat():
    try:
        data = request.get_json()
        service_name = data.get('service_name')
        service_id = data.get('service_id')
        model_id = data.get('model_id')
        server_ip = data.get('server_ip')
        port = data.get('port')
        inference_endpoint = data.get('inference_endpoint')
        mac_address = data.get('mac_address')
        model_version = data.get('model_version')
        format_type = data.get('format')
        process_id = data.get('process_id')

        # 强制要求必须提供 service_id，只根据 service_id 查找和更新
        if not service_id:
            return jsonify({
                'code': 400,
                'msg': '缺少必要参数：service_id。心跳上报必须提供 service_id 才能准确更新服务记录'
            }), 400
        
        # 根据 service_id 查找服务
        service = AIService.query.get(service_id)
        if not service:
            logger.error(f"通过 service_id={service_id} 未找到服务记录")
            return jsonify({
                'code': 404,
                'msg': f'服务不存在：service_id={service_id}。请确保服务已正确部署'
            }), 404
        
        logger.info(f"通过 service_id={service_id} 找到服务: {service.service_name}")

        # 更新心跳信息
        service.last_heartbeat = beijing_now()
        
        # 更新 service_name（如果提供了新的 service_name 且与数据库中的不同）
        # 允许 service_name 重复，支持同一服务名称的多个实例
        if service_name and service.service_name != service_name:
            logger.info(f"更新服务 ID {service.id} 的 service_name: {service.service_name} -> {service_name}")
            service.service_name = service_name
        
        if server_ip:
            service.server_ip = server_ip
        if port:
            service.port = port
        if inference_endpoint:
            service.inference_endpoint = inference_endpoint
        elif server_ip and port and not service.inference_endpoint:
            service.inference_endpoint = f"http://{server_ip}:{port}/inference"
        if mac_address:
            service.mac_address = mac_address
        if model_id and not service.model_id:
            service.model_id = model_id
        if model_version:
            service.model_version = model_version
        if format_type:
            service.format = format_type
        if process_id:
            service.process_id = process_id
        
        # 更新日志路径（如果提供了LOG_PATH环境变量，或者根据服务ID生成）
        log_path = data.get('log_path')
        if log_path:
            service.log_path = log_path
        elif not service.log_path:
            # 如果没有log_path，根据服务ID生成
            import os
            ai_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            log_base_dir = os.path.join(ai_root, 'logs')
            service.log_path = os.path.join(log_base_dir, str(service.id))
        
        # 如果服务状态是stopped，保持stopped状态；否则更新为running
        if service.status != 'stopped':
            service.status = 'running'

        db.session.commit()

        # 构建返回数据
        response_data = {
            'service_id': service.id,
            'service_name': service.service_name
        }
        
        # 如果服务状态是stopped，返回停止标识
        if service.status == 'stopped':
            response_data['should_stop'] = True

        return jsonify({
            'code': 0,
            'msg': '心跳接收成功',
            'data': response_data
        })

    except Exception as e:
        logger.error(f"接收心跳失败: {str(e)}", exc_info=True)
        db.session.rollback()
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


# 删除服务
@deploy_service_bp.route('/<int:service_id>/delete', methods=['POST'])
def delete_service_route(service_id):
    try:
        result = delete_service(service_id)
        return jsonify(result)
    except ValueError as e:
        return jsonify({
            'code': 400,
            'msg': str(e)
        }), 400
    except Exception as e:
        logger.error(f"删除服务失败: {str(e)}", exc_info=True)
        db.session.rollback()
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


# 批量启动服务（按service_name）
@deploy_service_bp.route('/batch/start', methods=['POST'])
def batch_start_service_route():
    try:
        data = request.get_json()
        service_name = data.get('service_name')
        
        if not service_name:
            return jsonify({
                'code': 400,
                'msg': '缺少必要参数：service_name'
            }), 400
        
        # 查找所有相同service_name的服务
        services = AIService.query.filter_by(service_name=service_name).all()
        if not services:
            return jsonify({
                'code': 404,
                'msg': f'未找到服务: {service_name}'
            }), 404
        
        # 批量启动
        success_count = 0
        fail_count = 0
        errors = []
        
        for service in services:
            try:
                result = start_service(service.id)
                if result.get('code') == 0:
                    success_count += 1
                else:
                    fail_count += 1
                    errors.append(f"服务ID {service.id}: {result.get('msg', '启动失败')}")
            except Exception as e:
                fail_count += 1
                errors.append(f"服务ID {service.id}: {str(e)}")
        
        return jsonify({
            'code': 0,
            'msg': f'批量启动完成：成功 {success_count} 个，失败 {fail_count} 个',
            'data': {
                'success_count': success_count,
                'fail_count': fail_count,
                'errors': errors
            }
        })
        
    except Exception as e:
        logger.error(f"批量启动服务失败: {str(e)}", exc_info=True)
        db.session.rollback()
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


# 批量停止服务（按service_name）
@deploy_service_bp.route('/batch/stop', methods=['POST'])
def batch_stop_service_route():
    try:
        data = request.get_json()
        service_name = data.get('service_name')
        
        if not service_name:
            return jsonify({
                'code': 400,
                'msg': '缺少必要参数：service_name'
            }), 400
        
        # 查找所有相同service_name的服务
        services = AIService.query.filter_by(service_name=service_name).all()
        if not services:
            return jsonify({
                'code': 404,
                'msg': f'未找到服务: {service_name}'
            }), 404
        
        # 批量停止
        success_count = 0
        fail_count = 0
        errors = []
        
        for service in services:
            try:
                result = stop_service(service.id)
                if result.get('code') == 0:
                    success_count += 1
                else:
                    fail_count += 1
                    errors.append(f"服务ID {service.id}: {result.get('msg', '停止失败')}")
            except Exception as e:
                fail_count += 1
                errors.append(f"服务ID {service.id}: {str(e)}")
        
        return jsonify({
            'code': 0,
            'msg': f'批量停止完成：成功 {success_count} 个，失败 {fail_count} 个',
            'data': {
                'success_count': success_count,
                'fail_count': fail_count,
                'errors': errors
            }
        })
        
    except Exception as e:
        logger.error(f"批量停止服务失败: {str(e)}", exc_info=True)
        db.session.rollback()
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


# 批量重启服务（按service_name）
@deploy_service_bp.route('/batch/restart', methods=['POST'])
def batch_restart_service_route():
    try:
        data = request.get_json()
        service_name = data.get('service_name')
        
        if not service_name:
            return jsonify({
                'code': 400,
                'msg': '缺少必要参数：service_name'
            }), 400
        
        # 查找所有相同service_name的服务
        services = AIService.query.filter_by(service_name=service_name).all()
        if not services:
            return jsonify({
                'code': 404,
                'msg': f'未找到服务: {service_name}'
            }), 404
        
        # 批量重启
        success_count = 0
        fail_count = 0
        errors = []
        
        for service in services:
            try:
                result = restart_service(service.id)
                if result.get('code') == 0:
                    success_count += 1
                else:
                    fail_count += 1
                    errors.append(f"服务ID {service.id}: {result.get('msg', '重启失败')}")
            except Exception as e:
                fail_count += 1
                errors.append(f"服务ID {service.id}: {str(e)}")
        
        return jsonify({
            'code': 0,
            'msg': f'批量重启完成：成功 {success_count} 个，失败 {fail_count} 个',
            'data': {
                'success_count': success_count,
                'fail_count': fail_count,
                'errors': errors
            }
        })
        
    except Exception as e:
        logger.error(f"批量重启服务失败: {str(e)}", exc_info=True)
        db.session.rollback()
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


# 获取service_name的所有副本详情
@deploy_service_bp.route('/replicas', methods=['GET'])
def get_service_replicas():
    try:
        service_name = request.args.get('service_name', '').strip()
        # 获取分页参数，默认为不分页（兼容旧版本）
        page_no = request.args.get('pageNo')
        page_size = request.args.get('pageSize')
        
        if not service_name:
            return jsonify({
                'code': 400,
                'msg': '缺少必要参数：service_name'
            }), 400
        
        # 构建基础查询
        base_query = db.session.query(AIService, Model.name.label('model_name')).outerjoin(
            Model, AIService.model_id == Model.id
        ).filter(AIService.service_name == service_name).order_by(desc(AIService.created_at))
        
        # 如果提供了分页参数，使用分页查询
        if page_no and page_size:
            try:
                page_no = int(page_no)
                page_size = int(page_size)
                
                if page_no < 1 or page_size < 1:
                    return jsonify({
                        'code': 400,
                        'msg': '参数错误：pageNo和pageSize必须为正整数'
                    }), 400
                
                # 执行分页查询
                pagination = base_query.paginate(
                    page=page_no,
                    per_page=page_size,
                    error_out=False
                )
                services = pagination.items
                total = pagination.total
            except ValueError:
                return jsonify({
                    'code': 400,
                    'msg': '参数类型错误：pageNo和pageSize需为整数'
                }), 400
        else:
            # 不分页，返回所有数据（兼容旧版本）
            services = base_query.all()
            total = len(services) if services else 0
        
        if not services:
            return jsonify({
                'code': 404,
                'msg': f'未找到服务: {service_name}'
            }), 404
        
        # 构建响应数据
        records = []
        for service, model_name in services:
            service_dict = service.to_dict()
            service_dict['model_name'] = model_name if model_name else None
            # 如果服务记录中没有版本和格式，从Model表获取
            if not service_dict.get('model_version'):
                model = Model.query.get(service.model_id)
                if model:
                    service_dict['model_version'] = model.version
            if not service_dict.get('format'):
                model = Model.query.get(service.model_id)
                if model:
                    model_path = model.model_path or model.onnx_model_path or model.torchscript_model_path or model.tensorrt_model_path or model.openvino_model_path
                    if model_path:
                        model_path_lower = model_path.lower()
                        if model_path_lower.endswith('.onnx') or 'onnx' in model_path_lower:
                            service_dict['format'] = 'onnx'
                        elif model_path_lower.endswith(('.pt', '.pth')):
                            service_dict['format'] = 'pytorch'
                        elif 'openvino' in model_path_lower:
                            service_dict['format'] = 'openvino'
                        elif 'tensorrt' in model_path_lower:
                            service_dict['format'] = 'tensorrt'
                        elif model.onnx_model_path:
                            service_dict['format'] = 'onnx'
                        elif model.torchscript_model_path:
                            service_dict['format'] = 'torchscript'
                        elif model.tensorrt_model_path:
                            service_dict['format'] = 'tensorrt'
                        elif model.openvino_model_path:
                            service_dict['format'] = 'openvino'
            records.append(service_dict)
        
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': records,
            'total': total
        })
        
    except Exception as e:
        logger.error(f'获取服务副本详情失败: {str(e)}')
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


# 接收日志上报
@deploy_service_bp.route('/logs', methods=['POST'])
def receive_logs():
    """接收来自部署服务的日志上报，按servicename创建文件夹存储日志"""
    try:
        data = request.get_json()
        service_name = data.get('service_name')
        log_content = data.get('log')
        log_level = data.get('level', 'INFO')
        timestamp = data.get('timestamp')
        
        if not service_name or not log_content:
            return jsonify({
                'code': 400,
                'msg': '缺少必要参数：service_name 或 log'
            }), 400
        
        # 查找服务记录以获取服务ID
        service = AIService.query.filter_by(service_name=service_name).first()
        if not service:
            return jsonify({
                'code': 404,
                'msg': f'服务不存在: {service_name}'
            }), 404
        
        # 按服务ID创建日志目录
        ai_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
        log_base_dir = os.path.join(ai_root, 'logs')
        service_log_dir = os.path.join(log_base_dir, str(service.id))
        os.makedirs(service_log_dir, exist_ok=True)
        
        # 按日期创建日志文件，格式：YYYY-MM-DD.log
        log_date = datetime.now().strftime('%Y-%m-%d')
        log_filename = f"{log_date}.log"
        log_file_path = os.path.join(service_log_dir, log_filename)
        
        # 构建日志行
        log_line = f"[{timestamp or datetime.now().isoformat()}] [{log_level}] {log_content}\n"
        
        # 将日志写入日期文件
        try:
            with open(log_file_path, 'a', encoding='utf-8') as f:
                f.write(log_line)
                f.flush()
        except Exception as e:
            logger.error(f"写入日志文件失败: {str(e)}")
            return jsonify({
                'code': 500,
                'msg': f'写入日志文件失败: {str(e)}'
            }), 500
        
        # 更新服务的log_path（如果不同）
        if not service.log_path or service.log_path != service_log_dir:
            service.log_path = service_log_dir
            db.session.commit()
        
        # 同时记录到主程序日志
        if log_level == 'ERROR':
            logger.error(f"[{service_name}] {log_content}")
        elif log_level == 'WARNING':
            logger.warning(f"[{service_name}] {log_content}")
        else:
            logger.info(f"[{service_name}] {log_content}")
        
        return jsonify({
            'code': 0,
            'msg': '日志接收成功',
            'data': {
                'log_file': log_file_path
            }
        })
        
    except Exception as e:
        logger.error(f"接收日志失败: {str(e)}", exc_info=True)
        return jsonify({
            'code': 500,
            'msg': f'服务器内部错误: {str(e)}'
        }), 500


def check_heartbeat_timeout(app):
    """定时检查心跳超时，超过1分钟没上报则更新状态为stopped"""
    try:
        with app.app_context():
            timeout_threshold = beijing_now() - timedelta(minutes=1)
            
            timeout_services = AIService.query.filter(
                AIService.status.in_(['running', 'online']),
                (AIService.last_heartbeat < timeout_threshold) | (AIService.last_heartbeat.is_(None))
            ).all()
            
            for service in timeout_services:
                old_status = service.status
                service.status = 'stopped'
                logger.info(f"服务心跳超时，状态从 {old_status} 更新为 stopped: {service.service_name}")
            
            if timeout_services:
                db.session.commit()
                logger.info(f"已更新 {len(timeout_services)} 个服务状态为stopped")
    except Exception as e:
        logger.error(f"检查心跳超时失败: {str(e)}")
        try:
            db.session.rollback()
        except:
            pass


def start_heartbeat_checker(app):
    """启动心跳检查定时任务"""
    import threading
    import time
    
    def checker_loop():
        while True:
            try:
                check_heartbeat_timeout(app)
            except Exception as e:
                logger.error(f"心跳检查任务异常: {str(e)}")
            time.sleep(30)  # 每30秒检查一次
    
    checker_thread = threading.Thread(target=checker_loop, daemon=True)
    checker_thread.start()
    logger.info("心跳超时检查任务已启动（每30秒检查一次）")
