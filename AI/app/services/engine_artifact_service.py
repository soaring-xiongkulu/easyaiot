"""TensorRT engine 制品匹配：六项元数据任一不匹配即视为未命中。"""
import re

from sqlalchemy import or_

from db_models import ENGINE_METADATA_FIELDS, ModelEngineArtifact

_FIELD_LABELS = {
    'trt_version': 'TensorRT 版本',
    'cuda_version': 'CUDA 版本',
    'gpu_arch': 'GPU 架构',
    'precision': '精度',
    'input_shape': '输入形状',
    'onnx_hash': 'ONNX 哈希',
}

EMPTY_MARK = '未登记'
UNKNOWN_MARK = '未提供'

# 设备标识：不参与六项硬命中判定，但在六项全等时用于挑选“这一台设备”对应的那份制品
DEVICE_FIELDS = ('jetpack', 'soc')


def metadata_field_labels() -> dict:
    return dict(_FIELD_LABELS)


def _norm(field: str, value) -> str:
    text = re.sub(r'\s+', '', str(value or '')).strip().lower()
    if not text:
        return ''
    if text.startswith('v') and text[1:2].isdigit():
        text = text[1:]
    if field == 'input_shape':
        # 统一 1x3x640x640 / 1*3*640*640 / 1,3,640,640 等写法
        text = re.sub(r'[*,×_\-]', 'x', text)
        text = re.sub(r'x+', 'x', text).strip('x')
    return text


def normalize_requirement(requirement: dict) -> dict:
    """把设备侧上报的元数据规范成六个可比较字段。"""
    source = requirement or {}
    return {field: _norm(field, source.get(field)) for field in ENGINE_METADATA_FIELDS}


def compare_artifact(artifact: ModelEngineArtifact, requirement: dict) -> dict:
    """字段级比对：mismatches 为明确冲突，unverified 为设备侧未提供、无法判定的字段，
    device_mismatches 为 jetpack/soc 不一致的数量（只做同分优选，不判未命中）。"""
    expected = normalize_requirement({
        field: getattr(artifact, field, None) for field in ENGINE_METADATA_FIELDS
    })
    actual = normalize_requirement(requirement)
    mismatches = []
    unverified = []
    for field in ENGINE_METADATA_FIELDS:
        exp = expected.get(field) or ''
        act = actual.get(field) or ''
        if not act:
            if exp:
                unverified.append({
                    'field': field,
                    'label': _FIELD_LABELS[field],
                    'expected': exp,
                })
            continue
        if exp and exp == act:
            continue
        mismatches.append({
            'field': field,
            'label': _FIELD_LABELS[field],
            'expected': exp or EMPTY_MARK,
            'actual': act,
        })

    device_mismatches = 0
    for field in DEVICE_FIELDS:
        want = _norm(field, (requirement or {}).get(field))
        have = _norm(field, getattr(artifact, field, None))
        if want and have and want != have:
            device_mismatches += 1
    return {
        'mismatches': mismatches,
        'unverified': unverified,
        'device_mismatches': device_mismatches,
    }


def find_best_match(model_id: int, requirement: dict) -> dict:
    """在模型全部 TensorRT 制品里找最接近的一份，并给出不匹配字段。

    制品表同时保存 rk3588/bm1688/ascend 等芯片的产物，engine 命中必须先按 target 圈定，
    否则会把别的芯片制品当成候选给出误导性原因。
    """
    artifacts = (
        ModelEngineArtifact.query
        .filter(
            ModelEngineArtifact.model_id == model_id,
            or_(ModelEngineArtifact.target == 'nvidia', ModelEngineArtifact.target.is_(None)),
        )
        .order_by(ModelEngineArtifact.id.desc())
        .all()
    )
    actual = normalize_requirement(requirement)
    if not artifacts:
        return {
            'hit': False,
            'artifact': None,
            'mismatches': [],
            'unverified': [],
            'reason': '该模型尚未登记任何 TensorRT engine 制品',
            'requirement': actual,
            'candidates': [],
        }

    best = None
    for artifact in artifacts:
        compared = compare_artifact(artifact, requirement)
        # 六项全等时再按设备标识（jetpack/soc）优选，保证同一模型多版本盒子各取各的制品
        score = (len(compared['mismatches']), compared['device_mismatches'], len(compared['unverified']))
        if best is None or score < best['score']:
            best = {'artifact': artifact, 'score': score, **compared}
        if score == (0, 0, score[2]):
            break

    mismatches = best['mismatches']
    unverified = best['unverified']
    hit = not mismatches
    reason = ''
    if not hit:
        detail = '；'.join(
            f"{item['label']} 期望 {item['expected']} 实际 {item['actual']}"
            for item in mismatches
        )
        reason = f'engine 制品与目标设备不匹配：{detail}'
    elif unverified:
        detail = '、'.join(item['label'] for item in unverified)
        reason = f'engine 制品命中（以下字段设备侧未提供，未参与校验：{detail}）'
    return {
        'hit': hit,
        'artifact': best['artifact'].to_dict() if best and best['artifact'] else None,
        'mismatches': mismatches,
        'unverified': unverified,
        'device_mismatches': best['device_mismatches'],
        'reason': reason,
        'requirement': actual,
        'candidates': [artifact.to_dict() for artifact in artifacts],
    }