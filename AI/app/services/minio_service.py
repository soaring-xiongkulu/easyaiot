"""
@author 翱翔的雄库鲁
@email andywebjava@163.com
@wechat EasyAIoT2025
"""
import os
import shutil
import zipfile
import tempfile
import posixpath
from pathlib import Path
from flask import current_app
from minio import Minio
from minio.error import S3Error

from urllib.parse import parse_qs, unquote, urlparse

from app.utils.ai_env import load_ai_env

load_ai_env(override=False)


def parse_minio_download_url(url: str):
    """
    解析 MinIO 下载 URL，提取 bucket 与 object_key。
    格式: /api/v1/buckets/{bucket_name}/objects/download?prefix={object_key}
    """
    try:
        parsed = urlparse(url)
        path_parts = parsed.path.split('/')
        if len(path_parts) < 5 or path_parts[3] != 'buckets':
            return None, None
        bucket_name = path_parts[4]
        query_params = parse_qs(parsed.query)
        object_key = query_params.get('prefix', [None])[0]
        if object_key:
            object_key = unquote(object_key)
        return bucket_name, object_key
    except Exception:
        return None, None


class ModelService:
    @staticmethod
    def get_minio_client():
        """创建并返回Minio客户端（从.env加载配置）"""
        minio_endpoint = os.getenv('S3_ENDPOINT') or os.getenv('MINIO_ENDPOINT', 'RustFS:9000')
        access_key = os.getenv('S3_ACCESS_KEY') or os.getenv('MINIO_ACCESS_KEY', 'minioadmin')
        secret_key = os.getenv('S3_SECRET_KEY') or os.getenv('MINIO_SECRET_KEY', 'basiclab@iot975248395')
        secure = (os.getenv('S3_SECURE') or os.getenv('MINIO_SECURE', 'false')).lower() == 'true'

        return Minio(
            minio_endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure
        )
    
    @staticmethod
    def _get_minio_config_info():
        """获取MinIO配置信息（用于诊断，不包含敏感信息）"""
        minio_endpoint = os.getenv('S3_ENDPOINT') or os.getenv('MINIO_ENDPOINT', 'RustFS:9000')
        access_key = os.getenv('S3_ACCESS_KEY') or os.getenv('MINIO_ACCESS_KEY', 'minioadmin')
        secure = (os.getenv('S3_SECURE') or os.getenv('MINIO_SECURE', 'false')).lower() == 'true'
        # 只显示访问密钥的前4个字符，用于诊断
        access_key_display = access_key[:4] + '***' if len(access_key) > 4 else '***'
        return {
            'endpoint': minio_endpoint,
            'access_key': access_key_display,
            'secure': secure,
            'access_key_set': bool(access_key),
            'secret_key_set': bool(os.getenv('S3_SECRET_KEY') or os.getenv('MINIO_SECRET_KEY'))
        }
    
    @staticmethod
    def _format_minio_error(e, operation="操作"):
        """格式化MinIO错误信息，提供诊断信息"""
        error_code = getattr(e, 'code', 'Unknown')
        error_message = str(e)
        
        # 针对特定错误提供友好的错误信息
        if error_code == 'InvalidAccessKeyId':
            config_info = ModelService._get_minio_config_info()
            friendly_msg = (
                f"MinIO访问密钥配置错误：提供的Access Key ID不存在。\n"
                f"诊断信息：\n"
                f"  - MinIO端点: {config_info['endpoint']}\n"
                f"  - Access Key: {config_info['access_key']}\n"
                f"  - Access Key已设置: {config_info['access_key_set']}\n"
                f"  - Secret Key已设置: {config_info['secret_key_set']}\n"
                f"解决方案：\n"
                f"  1. 检查环境变量 MINIO_ACCESS_KEY 和 MINIO_SECRET_KEY 是否正确设置\n"
                f"  2. 确认MinIO服务器上的访问密钥与配置一致\n"
                f"  3. 如果使用Docker，检查 .env.docker 文件或 docker-compose.yaml 中的环境变量配置\n"
                f"  4. 如果MinIO服务已重新部署，可能需要更新访问密钥配置"
            )
            return friendly_msg
        elif error_code == 'SignatureDoesNotMatch':
            config_info = ModelService._get_minio_config_info()
            friendly_msg = (
                f"MinIO密钥签名不匹配：Secret Key可能不正确。\n"
                f"诊断信息：\n"
                f"  - MinIO端点: {config_info['endpoint']}\n"
                f"  - Access Key: {config_info['access_key']}\n"
                f"解决方案：检查环境变量 MINIO_SECRET_KEY 是否正确"
            )
            return friendly_msg
        elif error_code == 'NoSuchBucket':
            friendly_msg = f"MinIO存储桶不存在。请确认存储桶名称正确，或检查是否有权限创建存储桶"
            return friendly_msg
        else:
            return f"MinIO {operation}错误: {error_message} (错误代码: {error_code})"

    @staticmethod
    def _copy_local_object(bucket_name, object_name, destination_path, *, reason=''):
        """把 flat 本地存储（含 .scripts/minio 种子懒加载）中的对象复制到目标路径。

        Returns:
            tuple: (success: bool, error_message: str or None)
            error_message 为 None 且 success 为 False 时表示本地也没有该对象。
        """
        from app.services.local_storage_service import ensure_local_object

        try:
            src = ensure_local_object(bucket_name, object_name)
        except ValueError as exc:
            return False, f'本地对象路径非法: {exc}'
        if not src:
            return False, None
        try:
            os.makedirs(os.path.dirname(destination_path) or '.', exist_ok=True)
            if os.path.abspath(src) != os.path.abspath(destination_path):
                shutil.copy2(src, destination_path)
            current_app.logger.info(
                '对象命中本地存储: %s/%s -> %s%s',
                bucket_name, object_name, destination_path,
                f'（{reason}）' if reason else '',
            )
            return True, None
        except OSError as exc:
            return False, f'本地对象复制失败: {exc}'

    @staticmethod
    def download_from_minio(bucket_name, object_name, destination_path):
        """从 MinIO 下载文件；mini 形态从本地目录读取。

        对象存储未开启时直接读本地；开启但对象缺失（NoSuchKey/NoSuchBucket）时
        回退本地存储——桌面端安装只建空桶不灌种子，模型种子仅在本地。

        Returns:
            tuple: (success: bool, error_message: str or None)
        """
        from app.utils.service_urls import minio_storage_enabled

        if not minio_storage_enabled():
            success, error_msg = ModelService._copy_local_object(
                bucket_name, object_name, destination_path,
                reason='未启用对象存储，直接读本地',
            )
            if success:
                return True, None
            error_msg = error_msg or f'本地对象不存在: {bucket_name}/{object_name}'
            current_app.logger.error(error_msg)
            return False, error_msg

        try:
            minio_client = ModelService.get_minio_client()

            # 检查对象是否存在
            missing_in_object_store = False
            try:
                stat = minio_client.stat_object(bucket_name, object_name)
                if not stat:
                    missing_in_object_store = True
            except S3Error as e:
                if e.code in ('NoSuchKey', 'NoSuchBucket'):
                    missing_in_object_store = True
                else:
                    raise

            if missing_in_object_store:
                # 对象只存在于 local-storage（或种子目录）时回退，而不是直接 404
                success, local_error = ModelService._copy_local_object(
                    bucket_name, object_name, destination_path,
                    reason='对象存储缺失回退本地',
                )
                if success:
                    return True, None
                error_msg = local_error or f"Minio对象不存在: {bucket_name}/{object_name}"
                current_app.logger.error(error_msg)
                return False, error_msg

            # 下载文件
            minio_client.fget_object(bucket_name, object_name, destination_path)
            current_app.logger.info(f"成功下载Minio对象: {bucket_name}/{object_name} -> {destination_path}")
            return True, None
        except S3Error as e:
            error_msg = ModelService._format_minio_error(e, "下载")
            current_app.logger.error(error_msg)
            # 记录原始错误信息用于调试
            current_app.logger.debug(f"MinIO下载原始错误: {str(e)}")
            return False, error_msg
        except Exception as e:
            error_msg = f"Minio下载未知错误: {str(e)}"
            current_app.logger.error(error_msg)
            return False, error_msg

    @staticmethod
    def download_directory_from_minio(bucket_name, object_prefix, destination_zip_path):
        """从Minio下载目录并打包为zip文件
        
        Args:
            bucket_name: Minio存储桶名称
            object_prefix: 对象前缀（目录路径，应以'/'结尾）
            destination_zip_path: 目标zip文件路径
        
        Returns:
            tuple: (success: bool, error_message: str or None)
        """
        from app.utils.service_urls import minio_storage_enabled

        if not minio_storage_enabled():
            from app.services.local_storage_service import local_object_path

            try:
                directory = Path(local_object_path(bucket_name, object_prefix))
                files = [path for path in directory.rglob('*') if path.is_file() and not path.is_symlink()]
                if not files:
                    return False, f'本地目录不存在: {bucket_name}/{object_prefix}'
                with zipfile.ZipFile(destination_zip_path, 'w', zipfile.ZIP_DEFLATED) as archive:
                    for path in files:
                        archive.write(path, path.relative_to(directory))
                return True, None
            except (OSError, ValueError) as error:
                return False, str(error)

        try:
            minio_client = ModelService.get_minio_client()
            
            # 确保前缀以'/'结尾
            if not object_prefix.endswith('/'):
                object_prefix = object_prefix + '/'
            
            # 列出目录下的所有对象
            objects = minio_client.list_objects(
                bucket_name,
                prefix=object_prefix,
                recursive=True
            )
            
            objects_list = list(objects)
            if not objects_list:
                error_msg = f"Minio目录为空或不存在: {bucket_name}/{object_prefix}"
                current_app.logger.error(error_msg)
                return False, error_msg
            
            # 创建临时目录用于下载文件
            with tempfile.TemporaryDirectory() as tmp_dir:
                # 下载所有文件到临时目录
                for obj in objects_list:
                    # 获取相对路径
                    relative_path = obj.object_name[len(object_prefix):]
                    if not relative_path:  # 跳过目录本身
                        continue
                    
                    # 构建本地文件路径
                    local_file_path = os.path.join(tmp_dir, relative_path)
                    local_dir = os.path.dirname(local_file_path)
                    if local_dir:
                        os.makedirs(local_dir, exist_ok=True)
                    
                    # 下载文件
                    minio_client.fget_object(bucket_name, obj.object_name, local_file_path)
                    current_app.logger.debug(f"已下载: {obj.object_name} -> {local_file_path}")
                
                # 打包为zip文件
                with zipfile.ZipFile(destination_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    for root, dirs, files in os.walk(tmp_dir):
                        for file in files:
                            file_path = os.path.join(root, file)
                            # 计算在zip中的相对路径
                            arcname = os.path.relpath(file_path, tmp_dir)
                            zipf.write(file_path, arcname)
                
                current_app.logger.info(f"成功下载并打包Minio目录: {bucket_name}/{object_prefix} -> {destination_zip_path}")
                return True, None
                
        except S3Error as e:
            error_msg = ModelService._format_minio_error(e, "目录下载")
            current_app.logger.error(error_msg)
            # 记录原始错误信息用于调试
            current_app.logger.debug(f"MinIO目录下载原始错误: {str(e)}")
            return False, error_msg
        except Exception as e:
            error_msg = f"Minio目录下载未知错误: {str(e)}"
            current_app.logger.error(error_msg)
            return False, error_msg

    @staticmethod
    def upload_to_minio(bucket_name, object_name, file_path):
        """上传文件到 MinIO；mini 形态无 MinIO 时写入本地目录。
        
        Returns:
            tuple: (success: bool, error_message: str or None)
        """
        from app.utils.service_urls import minio_storage_enabled
        from app.services.local_storage_service import save_local_object

        if not minio_storage_enabled():
            ok, err = save_local_object(bucket_name, object_name, file_path)
            if ok:
                current_app.logger.info(
                    'mini 形态本地存储写入: %s/%s -> %s',
                    bucket_name, object_name, file_path,
                )
            return ok, err

        try:
            minio_client = ModelService.get_minio_client()

            # 检查本地文件是否存在
            if not os.path.exists(file_path):
                error_msg = f"本地文件不存在: {file_path}"
                current_app.logger.error(error_msg)
                return False, error_msg

            # 自动创建存储桶（如果不存在）
            if not minio_client.bucket_exists(bucket_name):
                minio_client.make_bucket(bucket_name)
                current_app.logger.info(f"创建Minio存储桶: {bucket_name}")

            # 执行文件上传
            minio_client.fput_object(bucket_name, object_name, file_path)
            current_app.logger.info(f"文件上传完成: {bucket_name}/{object_name}")

            # 验证上传是否成功：检查对象是否存在
            try:
                stat = minio_client.stat_object(bucket_name, object_name)
                if stat:
                    current_app.logger.info(f"文件上传验证成功: {bucket_name}/{object_name}, 大小: {stat.size} 字节")
                    return True, None
                else:
                    error_msg = f"文件上传后验证失败: {bucket_name}/{object_name} 不存在"
                    current_app.logger.error(error_msg)
                    return False, error_msg
            except S3Error as verify_error:
                error_msg = f"文件上传后验证失败: {bucket_name}/{object_name}, 错误: {str(verify_error)}"
                current_app.logger.error(error_msg)
                return False, error_msg

        except S3Error as e:
            error_msg = ModelService._format_minio_error(e, "上传")
            current_app.logger.error(error_msg)
            # 记录原始错误信息用于调试
            current_app.logger.debug(f"MinIO上传原始错误: {str(e)}")
            return False, error_msg
        except Exception as e:
            error_msg = f"Minio上传未知错误: {str(e)}"
            current_app.logger.error(error_msg)
            return False, error_msg

    @staticmethod
    def upload_directory_to_minio(bucket_name, object_prefix, local_dir):
        """上传整个目录到Minio
        
        Returns:
            tuple: (success: bool, error_message: str or None)
        """
        from app.utils.service_urls import minio_storage_enabled

        if not minio_storage_enabled():
            from app.services.local_storage_service import local_object_path

            try:
                destination = Path(local_object_path(bucket_name, object_prefix))
                destination.parent.mkdir(parents=True, exist_ok=True)
                with tempfile.TemporaryDirectory(dir=destination.parent) as temp:
                    staging = Path(temp) / 'objects'
                    shutil.copytree(local_dir, staging)
                    staging.replace(destination)
                return True, None
            except (OSError, ValueError) as error:
                return False, str(error)

        try:
            minio_client = ModelService.get_minio_client()

            # 检查本地目录是否存在
            if not os.path.exists(local_dir):
                error_msg = f"本地目录不存在: {local_dir}"
                current_app.logger.error(error_msg)
                return False, error_msg

            # 确保存储桶存在
            if not minio_client.bucket_exists(bucket_name):
                minio_client.make_bucket(bucket_name)
                current_app.logger.info(f"创建Minio存储桶: {bucket_name}")

            uploaded_files = []
            # 遍历目录并上传
            for root, _, files in os.walk(local_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    relative_path = os.path.relpath(file_path, local_dir)
                    object_name = os.path.join(object_prefix, relative_path).replace("\\", "/")

                    minio_client.fput_object(
                        bucket_name, object_name, file_path
                    )
                    uploaded_files.append(object_name)
                    current_app.logger.info(f"已上传: {object_name}")

            # 验证至少有一个文件被上传
            if not uploaded_files:
                error_msg = f"目录中没有文件可上传: {local_dir}"
                current_app.logger.error(error_msg)
                return False, error_msg

            # 验证第一个文件是否存在（作为上传成功的标志）
            if uploaded_files:
                try:
                    first_object = uploaded_files[0]
                    stat = minio_client.stat_object(bucket_name, first_object)
                    if stat:
                        current_app.logger.info(f"目录上传验证成功: 共上传 {len(uploaded_files)} 个文件")
                        return True, None
                    else:
                        error_msg = f"目录上传后验证失败: {bucket_name}/{first_object} 不存在"
                        current_app.logger.error(error_msg)
                        return False, error_msg
                except S3Error as verify_error:
                    error_msg = f"目录上传后验证失败: {bucket_name}/{uploaded_files[0]}, 错误: {str(verify_error)}"
                    current_app.logger.error(error_msg)
                    return False, error_msg

            return True, None
        except S3Error as e:
            error_msg = ModelService._format_minio_error(e, "目录上传")
            current_app.logger.error(error_msg)
            # 记录原始错误信息用于调试
            current_app.logger.debug(f"MinIO目录上传原始错误: {str(e)}")
            return False, error_msg
        except Exception as e:
            error_msg = f"Minio目录上传未知错误: {str(e)}"
            current_app.logger.error(error_msg)
            return False, error_msg

    @staticmethod
    def extract_zip(zip_path, extract_path):
        """解压ZIP文件"""
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_path)
            current_app.logger.info(f"成功解压ZIP文件: {zip_path} -> {extract_path}")
            return True
        except zipfile.BadZipFile:
            current_app.logger.error(f"ZIP文件损坏: {zip_path}")
            return False
        except Exception as e:
            current_app.logger.error(f"解压ZIP文件错误: {str(e)}")
            return False

    @staticmethod
    def get_model_upload_dir(model_id):
        """获取模型上传目录路径"""
        return os.path.join(current_app.root_path, 'static', 'uploads', str(model_id))

    @staticmethod
    def ensure_model_upload_dir(model_id):
        """确保模型上传目录存在"""
        model_dir = ModelService.get_model_upload_dir(model_id)
        os.makedirs(model_dir, exist_ok=True)
        return model_dir

    @staticmethod
    def get_dataset_dir(model_id):
        """获取模型数据集目录路径"""
        return os.path.join(current_app.root_path, 'static', 'datasets', str(model_id))

    @staticmethod
    def ensure_dataset_dir(model_id):
        """确保模型数据集目录存在"""
        model_dir = ModelService.get_dataset_dir(model_id)
        os.makedirs(model_dir, exist_ok=True)
        return model_dir

    @staticmethod
    def get_model_dir(model_id):
        """获取模型存储目录路径"""
        return os.path.join(current_app.root_path, 'static', 'models', str(model_id))

    @staticmethod
    def ensure_model_dir(model_id):
        """确保模型存储目录存在"""
        model_dir = ModelService.get_model_dir(model_id)
        os.makedirs(model_dir, exist_ok=True)
        return model_dir

    @staticmethod
    def get_relative_path(full_path):
        """将绝对路径转换为相对于static目录的路径"""
        static_dir = os.path.join(current_app.root_path, 'static')
        relative_to_static = os.path.relpath(full_path, static_dir)
        return relative_to_static

    @staticmethod
    def get_posix_path(relative_path):
        """将相对路径转换为POSIX风格路径（使用正斜杠）"""
        return posixpath.join(*relative_path.split(os.sep))

    @staticmethod
    def delete_from_minio(bucket_name, object_name):
        """从 MinIO 删除文件或目录。mini 形态没有 MinIO 时删除本地对象。"""
        from app.utils.service_urls import minio_storage_enabled

        if not minio_storage_enabled():
            from app.services.local_storage_service import delete_local_object, local_object_path
            path = local_object_path(bucket_name, object_name)
            if object_name.endswith('/') and os.path.isdir(path):
                try:
                    shutil.rmtree(path)
                    return True
                except OSError:
                    current_app.logger.exception('删除本地对象目录失败: %s/%s', bucket_name, object_name)
                    return False
            if not os.path.isfile(path):
                return True
            deleted = delete_local_object(bucket_name, object_name)
            if deleted:
                current_app.logger.info(f"已删除本地推理文件: {bucket_name}/{object_name}")
            return deleted

        try:
            minio_client = ModelService.get_minio_client()

            # 检查存储桶是否存在
            if not minio_client.bucket_exists(bucket_name):
                current_app.logger.warning(f"Minio存储桶不存在: {bucket_name}")
                return False

            # 判断是文件还是目录
            # 如果 object_name 以 '/' 结尾，需要递归删除目录
            if object_name.endswith('/'):
                # 删除目录下的所有对象
                objects_to_delete = minio_client.list_objects(
                    bucket_name, 
                    prefix=object_name, 
                    recursive=True
                )
                objects_list = list(objects_to_delete)
                
                if not objects_list:
                    current_app.logger.warning(f"Minio目录为空或不存在: {bucket_name}/{object_name}")
                    return True
                
                # 批量删除对象
                from minio.deleteobjects import DeleteObject
                delete_object_list = [DeleteObject(obj.object_name) for obj in objects_list]
                errors = minio_client.remove_objects(bucket_name, delete_object_list)
                
                # 检查是否有错误
                error_list = list(errors)
                if error_list:
                    for error in error_list:
                        current_app.logger.error(f"删除Minio对象失败: {error}")
                    return False
                
                current_app.logger.info(f"成功删除Minio目录: {bucket_name}/{object_name} (共 {len(objects_list)} 个对象)")
                return True
            else:
                # 先尝试作为单个文件删除
                try:
                    # 检查是否存在以该路径为前缀的多个对象（可能是目录）
                    objects_to_check = minio_client.list_objects(
                        bucket_name,
                        prefix=object_name + '/',
                        recursive=False
                    )
                    objects_list = list(objects_to_check)
                    
                    if objects_list:
                        # 存在以该路径为前缀的对象，作为目录处理
                        # 删除所有以该路径为前缀的对象
                        objects_to_delete = minio_client.list_objects(
                            bucket_name,
                            prefix=object_name + '/',
                            recursive=True
                        )
                        objects_list = list(objects_to_delete)
                        
                        if objects_list:
                            from minio.deleteobjects import DeleteObject
                            delete_object_list = [DeleteObject(obj.object_name) for obj in objects_list]
                            errors = minio_client.remove_objects(bucket_name, delete_object_list)
                            
                            error_list = list(errors)
                            if error_list:
                                for error in error_list:
                                    current_app.logger.error(f"删除Minio对象失败: {error}")
                                return False
                            
                            current_app.logger.info(f"成功删除Minio目录: {bucket_name}/{object_name} (共 {len(objects_list)} 个对象)")
                            return True
                    
                    # 作为单个文件删除
                    minio_client.remove_object(bucket_name, object_name)
                    current_app.logger.info(f"成功删除Minio对象: {bucket_name}/{object_name}")
                    return True
                except S3Error as e:
                    # 如果文件不存在，记录警告但不视为错误
                    if e.code == 'NoSuchKey':
                        current_app.logger.warning(f"Minio对象不存在: {bucket_name}/{object_name}")
                        return True
                    else:
                        raise
                        
        except S3Error as e:
            error_msg = ModelService._format_minio_error(e, "删除")
            current_app.logger.error(error_msg)
            # 记录原始错误信息用于调试
            current_app.logger.debug(f"MinIO删除原始错误: {str(e)}")
            return False
        except Exception as e:
            current_app.logger.error(f"Minio删除未知错误: {str(e)}")
            return False
