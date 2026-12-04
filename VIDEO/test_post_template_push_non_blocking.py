"""规则链里的可选步骤不能拦住任务的 POST 模板，否则基础告警会整体丢失。"""
import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.services import algorithm_task_launcher_service as launcher


def _task(pipeline, alert_event_enabled=True):
    return SimpleNamespace(
        id=7,
        post_pipeline=json.dumps(pipeline) if pipeline is not None else None,
        alert_event_enabled=alert_event_enabled,
    )


class PushPostTemplateTest(unittest.TestCase):
    def test_unready_external_step_still_pushes_template(self):
        task = _task([{'plugin': 'llm_describe'}, {'plugin': 'default_pass'}])
        with patch('app.services.post_plugin_service.ensure_external_services_ready',
                   return_value=(False, '外置插件未就绪: llm_describe')), \
             patch('app.services.post_template_client.push_template_on_start', return_value=True) as push:
            launcher._push_post_template(task)
        push.assert_called_once_with(task)

    def test_builtin_pipeline_pushes_template(self):
        task = _task([{'plugin': 'region_gate'}, {'plugin': 'default_pass'}])
        with patch('app.services.post_template_client.push_template_on_start', return_value=True) as push:
            launcher._push_post_template(task)
        push.assert_called_once_with(task)

    def test_alert_event_off_skips_template(self):
        task = _task([{'plugin': 'region_gate'}, {'plugin': 'default_pass'}], alert_event_enabled=False)
        with patch('app.services.post_template_client.push_template_on_start', return_value=True) as push:
            launcher._push_post_template(task)
        push.assert_not_called()

    def test_template_push_failure_never_breaks_task_start(self):
        task = _task([{'plugin': 'region_gate'}, {'plugin': 'default_pass'}])
        with patch('app.services.post_template_client.push_template_on_start',
                   side_effect=RuntimeError('POST unavailable')):
            launcher._push_post_template(task)


if __name__ == '__main__':
    unittest.main()
