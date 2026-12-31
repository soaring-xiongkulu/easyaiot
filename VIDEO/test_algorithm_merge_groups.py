"""算法任务合并流水线：分组解析、持久化与只读展示字段的单元测试。

覆盖：建组/解析、展示字段、快照过滤、校验、解散、环境变量兜底。
使用 SQLite 内存库，无外部依赖。
"""
import os

import pytest
from flask import Flask

import models as models_module
from models import db, AlgorithmTask, AlgorithmTaskMergedGroup
from app.utils import algorithm_merge_groups as merge_groups


@pytest.fixture()
def app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['TESTING'] = True
    db.init_app(app)
    with app.app_context():
        db.create_all()
        merge_groups.refresh_cache()
        yield app
        db.session.remove()
        db.drop_all()


def _seed_task(task_code, name, model_ids='[1]'):
    task = AlgorithmTask(
        task_code=task_code,
        task_name=name,
        task_type='realtime',
        model_ids=model_ids,
        is_enabled=True,
        run_status='stopped',
    )
    db.session.add(task)
    db.session.commit()
    return task


def test_upsert_group_marks_first_task_as_primary(app):
    """组内首个任务为主任务，成员可从任意方向解析回同一组。"""
    primary = _seed_task('t1', '主任务')
    member = _seed_task('t2', '成员任务')

    group = merge_groups.upsert_group([primary.id, member.id], '合并组', 'cam1')

    assert group['task_ids'] == [primary.id, member.id]
    assert group['device_id'] == 'cam1'
    assert merge_groups.merged_group_for(primary.id) == (primary.id, member.id)
    assert merge_groups.merged_group_for(member.id) == (primary.id, member.id)


def test_non_member_has_no_group(app):
    """未加入合并组的任务返回 None，不影响独立启动。"""
    lone = _seed_task('t9', '独立任务')
    assert merge_groups.merged_group_for(lone.id) is None


def test_decorate_task_items_exposes_readonly_fields(app):
    """列表/详情展示字段：成员数、主任务名、非成员默认值。"""
    primary = _seed_task('t1', '主任务')
    member = _seed_task('t2', '成员任务')
    lone = _seed_task('t3', '独立任务')
    merge_groups.upsert_group([primary.id, member.id], '合并组', 'cam1')

    items = [primary.to_dict(), member.to_dict(), lone.to_dict()]
    merge_groups.decorate_task_items(items)

    by_id = {item['id']: item for item in items}
    assert by_id[primary.id]['merged_member_count'] == 2
    assert by_id[primary.id]['merged_is_primary'] is True
    assert by_id[primary.id]['merged_primary_task_id'] == primary.id
    assert by_id[member.id]['merged_is_primary'] is False
    assert by_id[member.id]['merged_primary_task_id'] == primary.id
    assert by_id[member.id]['merged_primary_task_name'] == '主任务'
    assert by_id[lone.id]['merged_group_id'] is None
    assert by_id[lone.id]['merged_member_count'] == 0


def test_snapshot_filters_by_task_ids(app):
    """快照接口按 task_ids 过滤，未命中返回空列表。"""
    primary = _seed_task('t1', '主任务')
    member = _seed_task('t2', '成员任务')
    lone = _seed_task('t3', '独立任务')
    merge_groups.upsert_group([primary.id, member.id], '合并组', 'cam1')

    snapshot = merge_groups.merged_group_snapshot([member.id])
    assert snapshot and snapshot[0]['member_count'] == 2
    assert snapshot[0]['primary_task_id'] == primary.id
    assert merge_groups.merged_group_snapshot([lone.id]) == []


def test_upsert_group_rejects_invalid_input(app):
    """少于两个任务、任务不存在都要拒绝，避免产生不可运行的组。"""
    primary = _seed_task('t1', '主任务')

    with pytest.raises(ValueError):
        merge_groups.upsert_group([primary.id], 'x', 'cam1')

    with pytest.raises(ValueError):
        merge_groups.upsert_group([primary.id, 999999], 'x', 'cam1')


def test_dissolve_group_restores_independent_tasks(app):
    """解散后成员恢复独立，组解析结果为空。"""
    primary = _seed_task('t1', '主任务')
    member = _seed_task('t2', '成员任务')
    group = merge_groups.upsert_group([primary.id, member.id], '合并组', 'cam1')

    members = merge_groups.dissolve_group(group['id'])

    assert set(members) == {primary.id, member.id}
    assert merge_groups.merged_group_for(primary.id) is None
    assert merge_groups.merged_group_for(member.id) is None


def test_env_var_fallback_when_table_empty(app):
    """表中无记录（未迁移）时回退 ALGORITHM_MERGED_GROUPS。"""
    primary = _seed_task('t1', '主任务')
    member = _seed_task('t2', '成员任务')
    AlgorithmTaskMergedGroup.query.delete()
    db.session.commit()

    os.environ['ALGORITHM_MERGED_GROUPS'] = f'{primary.id},{member.id}'
    merge_groups.refresh_cache()
    try:
        assert merge_groups.merged_group_for(member.id) == (primary.id, member.id)
    finally:
        os.environ.pop('ALGORITHM_MERGED_GROUPS', None)
        merge_groups.refresh_cache()


def test_models_expose_merged_group_table():
    """模型层暴露合并组成表，供启动时自动建表。"""
    assert models_module.AlgorithmTaskMergedGroup.__tablename__ == 'algorithm_task_merged_group'
