"""
Sunrise 5（RDK X5）BPU 模型文件基础校验。

X5 OpenExplorer 编译生成的 YOLOv8 NV12 `.bin` 在前 64 字节内带有
`\x08\x01\x10\x01` 标识。这里只做文件头与最小大小校验，输入/输出张量
与类别数契约由 RUNTIME-SUNRISE5 在板端加载时强制校验。
"""
import os

SUNRISE5_BIN_MAGIC = b'\x08\x01\x10\x01'
SUNRISE5_HEADER_WINDOW = 64
_MIN_SUNRISE5_FILE_SIZE = SUNRISE5_HEADER_WINDOW


def validate_sunrise5_model(model_path: str) -> dict:
    """校验 Sunrise 5 `.bin` 文件头，返回格式、头标识与文件大小。"""
    if not model_path or not os.path.isfile(model_path):
        raise ValueError('Sunrise 5 模型文件不存在')

    size = os.path.getsize(model_path)
    if size < _MIN_SUNRISE5_FILE_SIZE:
        raise ValueError('Sunrise 5 模型文件过小，可能不完整')

    with open(model_path, 'rb') as file_obj:
        header = file_obj.read(SUNRISE5_HEADER_WINDOW)
    if SUNRISE5_BIN_MAGIC not in header:
        raise ValueError(
            '不是有效的 Sunrise 5 BPU 模型文件（前 64 字节缺少 08 01 10 01 文件头）'
        )

    return {
        'format': 'bin',
        'magic': SUNRISE5_BIN_MAGIC.hex(),
        'size': size,
    }
