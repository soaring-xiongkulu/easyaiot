"""Persist and migrate geometry/plugin relationships with real SQLite queries."""
import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch
from sqlalchemy import Boolean, Column, DateTime, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from test_post_business_results import module, config, results

service=module('bindings','app/services/post_region_binding_service.py')
Base=declarative_base()


class Task(Base):
    __tablename__='task'
    id=Column(Integer,primary_key=True)
    post_pipeline=Column(String)
    template_revision=Column(Integer,default=1)
    task_type=Column(String,default='realtime')
    executor=Column(String,default='python')
    tracking_enabled=Column(Boolean,default=True)
    alert_event_enabled=Column(Boolean,default=True)
    post_process_enabled=Column(Boolean,default=False)
    pose_analysis_enabled=Column(Boolean,default=False)
    pose_intent_enabled=Column(Boolean,default=False)
    updated_at=Column(DateTime)


class Region(Base):
    __tablename__='region'
    id=Column(Integer,primary_key=True)
    task_id=Column(Integer)
    device_id=Column(String)
    region_type=Column(String)
    region_name=Column(String)
    is_enabled=Column(Boolean,default=True)


class Conflict(ValueError):
    pass


class BindingTest(unittest.TestCase):
    def setUp(self):
        self.engine=create_engine('sqlite://')
        Base.metadata.create_all(self.engine)
        self.session=sessionmaker(bind=self.engine)()
        Task.query=self.session.query(Task);Region.query=self.session.query(Region)
        self.session.add(Task(id=1,post_pipeline=json.dumps([
            {'plugin':'region_gate'}, {'plugin':'line_cross','params':{'direction':'forward','target_classes':['person']}}, {'plugin':'default_pass'}])))
        self.session.add_all([Region(id=1,task_id=1,device_id='a',region_type='line',region_name='正门'),Region(id=2,task_id=1,device_id='b',region_type='line',region_name='后门'),Region(id=3,task_id=1,device_id='a',region_type='polygon',region_name='大厅'),Region(id=4,task_id=99,device_id='x',region_type='line')])
        self.session.commit()
        self.modules=patch.dict(sys.modules,{'models':SimpleNamespace(db=SimpleNamespace(session=self.session),AlgorithmTask=Task,DeviceDetectionRegion=Region), 'app.utils.region_hit_mode':config,'app.services.device_detection_region_service':SimpleNamespace(RegionRevisionConflict=Conflict)})
        self.modules.start()

    def tearDown(self):
        self.modules.stop();self.session.close();self.engine.dispose()

    def test_migration_preserves_other_camera_and_parameters(self):
        state=service.save_binding(1,1,{'expected_revision':1,'plugin':'line_cross','params':{'direction':'both'}})
        self.assertEqual(2,state['revision'])
        self.assertEqual([],state['legacy_plugins'])
        rules=[s for s in state['pipeline'] if s['plugin']=='line_cross']
        self.assertEqual(2,len(rules))
        other=next(s for s in rules if s['params']['region_ids']==[2])
        self.assertEqual('forward',other['params']['direction'])
        with self.assertRaises(Conflict):
            service.save_binding(1,1,{'expected_revision':1,'plugin':'line_cross'})

    def test_rejects_foreign_region_and_wrong_geometry(self):
        for rid,plugin in [(4,'line_cross'),(3,'line_cross'),(1,'dwell_timer')]:
            with self.assertRaises(ValueError):
                service.save_binding(1,rid,{'expected_revision':1,'plugin':plugin})

    def test_remove_only_selected_binding(self):
        state=service.save_binding(1,1,{'expected_revision':1,'plugin':'line_cross','remove':True})
        rules=[s for s in state['pipeline'] if s['plugin']=='line_cross']
        self.assertEqual([[2]],[s['params']['region_ids'] for s in rules])

    def test_binding_never_disables_other_task_features(self):
        task = self.session.get(Task, 1)
        task.post_process_enabled = task.pose_analysis_enabled = task.pose_intent_enabled = True
        self.session.commit()
        data = {'expected_revision': 1, 'plugin': 'line_cross'}
        state = service.save_binding(1, 1, {**data, 'disable_sink_processing': True})
        self.assertEqual(2, state['revision'])
        for key in ('post_process_enabled', 'pose_analysis_enabled', 'pose_intent_enabled'):
            self.assertTrue(state['task'][key])
        rule = next(step for step in state['pipeline'] if step['plugin'] == 'line_cross' and step['params']['region_ids'] == [1])
        self.assertEqual('fail_open', rule['fail_strategy'])

    def test_runtime_gap_does_not_reject_or_rewrite_binding(self):
        task = self.session.get(Task, 1)
        task.post_process_enabled = True
        task.tracking_enabled = False
        self.session.commit()
        state = service.save_binding(1, 1, {'expected_revision': 1, 'plugin': 'line_cross',
                                           'disable_sink_processing': True})
        self.assertTrue(state['task']['post_process_enabled'])
        self.assertFalse(state['task']['tracking_enabled'])
        self.assertEqual(2, state['revision'])

    def test_runtime_incompatible_rule_can_be_bound_paused(self):
        task = self.session.get(Task, 1)
        task.post_pipeline = json.dumps([{'plugin': 'region_gate'}, {'plugin': 'default_pass'}])
        task.executor = 'cpp'
        task.tracking_enabled = False
        task.alert_event_enabled = False
        self.session.commit()

        state = service.save_binding(1, 3, {
            'expected_revision': 1,
            'plugin': 'region_enter_exit',
            'enabled': False,
            'params': {'event_type': 'both'},
        })

        rule = next(step for step in state['pipeline'] if step['plugin'] == 'region_enter_exit')
        self.assertFalse(rule['enabled'])
        self.assertEqual([3], rule['params']['region_ids'])
        self.assertFalse(state['task']['alert_event_enabled'])
        self.assertFalse(state['task']['tracking_enabled'])
        tail = next(step for step in state['pipeline'] if step['plugin'] == 'default_pass')
        self.assertNotIn('monitoring_mode', tail.get('params') or {})

        task = self.session.get(Task, 1)
        task.executor = 'python'
        task.tracking_enabled = True
        task.alert_event_enabled = True
        self.session.commit()
        activated = service.save_binding(1, 3, {
            'expected_revision': 2,
            'plugin': 'region_enter_exit',
            'enabled': True,
            'params': {'event_type': 'both'},
        })
        active_rule = next(step for step in activated['pipeline'] if step['plugin'] == 'region_enter_exit')
        self.assertTrue(active_rule['enabled'])

    def test_runtime_incompatible_rule_can_remain_enabled_as_user_intent(self):
        task = self.session.get(Task, 1)
        task.post_pipeline = json.dumps([{'plugin': 'region_gate'}, {'plugin': 'default_pass'}])
        task.executor = 'cpp'
        task.tracking_enabled = False
        task.alert_event_enabled = False
        self.session.commit()

        state = service.save_binding(1, 3, {
            'expected_revision': 1,
            'plugin': 'region_enter_exit',
            'enabled': True,
        })
        rule = next(step for step in state['pipeline'] if step['plugin'] == 'region_enter_exit')
        self.assertTrue(rule['enabled'])
        self.assertEqual('fail_open', rule['fail_strategy'])
        self.assertFalse(state['task']['alert_event_enabled'])
        self.assertFalse(state['task']['tracking_enabled'])
        self.assertEqual('cpp', state['task']['executor'])

    def test_legacy_bound_marker_is_dropped_with_the_last_binding(self):
        task = self.session.get(Task, 1)
        task.post_pipeline = json.dumps([
            {'plugin': 'region_gate'},
            {'plugin': 'line_cross', 'fail_strategy': 'fail_closed',
             'params': {'region_ids': [1], 'direction': 'forward'}},
            {'plugin': 'default_pass', 'params': {'monitoring_mode': 'bound'}},
        ])
        self.session.commit()
        state = service.save_binding(1, 1, {'expected_revision': 1, 'plugin': 'line_cross', 'remove': True})
        self.assertEqual(
            [{'plugin': 'region_gate'}, {'plugin': 'default_pass', 'params': {}, 'enabled': True}],
            state['pipeline'],
        )

    def test_statistics_for_each_bound_shape(self):
        info={'enrichment':{'business_rules':[
            {'plugin':'line_cross','region_id':1,'result':{'crossed':[{'region_id':1,'direction':'forward'}]}},
            {'plugin':'line_cross','region_id':2,'result':{'crossed':[{'region_id':2,'direction':'backward'}]}},
        ]}}
        self.assertEqual(2,len(results.business_results(info)['line_cross']['crossed']))
        self.assertEqual('forward',results.business_results(info,1)['line_cross']['crossed'][0]['direction'])
        self.assertEqual({},results.business_results(info,999))


class TaskServiceContractTest(unittest.TestCase):
    """任务表单的告警开关不得清空或拒绝工作区已保存的规则链。"""

    def test_alert_switch_never_clears_or_rejects_rules(self):
        root = Path(__file__).parent
        service_source = (root / 'app/services/algorithm_task_service.py').read_text(encoding='utf-8')
        blueprint_source = (root / 'app/blueprints/algorithm_task.py').read_text(encoding='utf-8')
        self.assertNotIn("kwargs['post_pipeline'] = None", service_source)
        self.assertNotIn('未启用告警事件，无法配置后处理规则链', service_source + blueprint_source)


class TaskAlertSwitchKeepsRulesTest(unittest.TestCase):
    """走真实的 update_algorithm_task：告警开关与运行能力变化不得清空或拒绝已保存的规则。"""

    RULES = json.dumps([
        {'plugin': 'region_gate'},
        {'plugin': 'line_cross', 'fail_strategy': 'fail_open', 'params': {'region_ids': [4]}},
        {'plugin': 'default_pass', 'params': {}},
    ])

    def _update(self, task, **kwargs):
        from app.services import algorithm_task_service as service
        session = MagicMock()
        with patch.object(service, 'AlgorithmTask') as model, patch.object(service, 'db') as db:
            model.query.get_or_404.return_value = task
            db.session = session
            service.update_algorithm_task(7, **kwargs)
        session.commit.assert_called_once()
        session.rollback.assert_not_called()

    def _task(self):
        return SimpleNamespace(
            id=7, is_enabled=False, task_type='realtime', devices=[],
            schedule_policy='local', executor='cpp', tracking_enabled=False,
            model_ids='[-1]', face_matching_enabled=False, plate_matching_enabled=False,
            alert_event_enabled=True, alert_class_names='["person"]',
            defense_mode='full', defense_schedule=None, alert_notification_config=None,
            post_pipeline=self.RULES, template_revision=3,
            _parse_alert_class_names=lambda: ['person'],
        )

    def test_alert_switch_off_and_on_keeps_rules(self):
        task = self._task()
        for enabled in (False, True, False):
            self._update(task, alert_event_enabled=enabled)
            self.assertEqual(enabled, task.alert_event_enabled)
            self.assertEqual(self.RULES, task.post_pipeline)

    def test_task_fields_save_despite_runtime_gap(self):
        task = self._task()
        # 开着告警、C++ 执行器且未开追踪：规则暂不产出统计，任务字段照常可改。
        for change in ({'task_name': '大门'}, {'tracking_enabled': True}):
            with self.subTest(change=change):
                self._update(task, **change)
                self.assertEqual(self.RULES, task.post_pipeline)


if __name__=='__main__':
    unittest.main()
