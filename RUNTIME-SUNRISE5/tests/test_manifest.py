import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from standalone_manifest import compile_tasks


class StandaloneTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.file = self.work / 'tasks.json'
        self.raw = json.loads((ROOT / 'config/standalone.tasks.local-test.json').read_text())
        self.task = self.raw['tasks'][0]
        (self.work / 'test.bin').write_bytes(b'placeholder for offline path validation')
        self.raw['models']['coco']['path'] = 'test.bin'

    def compile(self):
        self.file.write_text(json.dumps(self.raw))
        return compile_tasks(self.file, self.work / 'images')

    def test_render_private_multi_model_ini(self):
        self.raw['models']['second'] = dict(self.raw['models']['coco'], model_id=17)
        self.task['models'].append('second')
        self.task['rtsp_url'] = 'rtsp://user:p%40ss@127.0.0.1:8554/test?a=1&b=2'
        self.task['rtmp_url'] = 'rtmp://127.0.0.1/ai/test'
        self.task['regions'] = {'gate': [[0, 0], [1, 0], [1, 1]]}
        self.task['alarm']['alert_class_names'] = ['person']
        self.compile()
        dest = self.work / 'private'
        result = subprocess.run([sys.executable, str(ROOT/'scripts/standalone_manifest.py'),
                                 str(self.file), '--output', str(dest)],
                                check=True, capture_output=True, text=True)
        self.assertNotIn('p%40ss', result.stdout + result.stderr)
        path = dest/'x5-smoke.ini'
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        ini = path.read_text()
        for line in ['target=sunrise5', 'model_id_1=17', 'enable_rtmp=true',
                     'rtsp_url=' + self.task['rtsp_url'], 'alert_class_names=["person"]']:
            self.assertIn(line, ini)

    def test_reject_conflicts_before_writing(self):
        second = copy.deepcopy(self.task)
        self.raw['tasks'].append(second)
        with self.assertRaisesRegex(ValueError, 'ID'):
            self.compile()
        second['id'] = 'second'
        with self.assertRaisesRegex(ValueError, 'control_port'):
            self.compile()
        second['control_port'] = 8202
        self.assertEqual(len(self.compile()), 2)

    def test_reject_duplicate_business_model_ids(self):
        self.raw['models']['second'] = dict(
            self.raw['models']['coco'], model_id=self.raw['models']['coco']['model_id']
        )
        self.task['models'].append('second')
        with self.assertRaisesRegex(ValueError, '业务模型 ID 重复'):
            self.compile()

    def test_reject_wrong_chip_or_modified_weight(self):
        spec = self.raw['models']['coco']
        spec['sha256'] = hashlib.sha256((self.work / 'test.bin').read_bytes()).hexdigest()
        self.compile()
        (self.work / 'test.bin').write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'SHA256'):
            self.compile()
        spec.pop('sha256')
        for name in ('bogus.rknn', 'bogus.onnx', 'bogus.pt'):
            (self.work / name).write_bytes(b'invalid')
            spec['path'] = name
            with self.assertRaises(ValueError):
                self.compile()

    def test_reject_unsafe_or_invalid_fields(self):
        for key, value in [('id', '../bad'), ('id', 'a\n[alarm]'), ('control_port', True),
                           ('rtsp_url', 'file:///etc/passwd'), ('models', []), ('models', ['unknown']),
                           ('runtime', {'frame_skip': 0}), ('alarm', {'enabled': 'false'}),
                           ('alarm', {'confidence_threshold': 1.1}),
                           ('alarm', {'alert_hook_url': 'file:///etc/passwd'}),
                           ('regions', {'gate': [[0, 0], [1, 0], [2, 1]]})]:
            with self.subTest(field=key, value=value):
                old = self.task.get(key)
                self.task[key] = value
                with self.assertRaises(ValueError):
                    self.compile()
                if old is None:
                    del self.task[key]
                else:
                    self.task[key] = old


if __name__ == '__main__':
    unittest.main()
