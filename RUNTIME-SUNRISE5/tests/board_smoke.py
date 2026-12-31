#!/usr/bin/env python3
"""Run beside the demo service. Only uses temporary INIs and private loopback callbacks."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request

root = Path(__file__).resolve().parents[1]
candidates = (root / 'build/RUNTIME', Path('/opt/easyaiot/RUNTIME-SUNRISE5/bin/RUNTIME'))
binary = next((path for path in candidates if os.access(path, os.X_OK)), candidates[0])
parser = argparse.ArgumentParser()
parser.add_argument('--source', default='rtsp://127.0.0.1:18554/smoke')
parser.add_argument('--port', type=int, default=8202)
parser.add_argument('--binary', default=binary, type=Path)
args = parser.parse_args()
received = {}


class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        received[self.path] = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'{"code":200}')


def wait_for(fn, duration=40):
    end = time.monotonic() + duration
    while time.monotonic() < end:
        if process.poll() is not None:
            raise RuntimeError(f"Runtime exited {process.returncode}")
        try:
            if fn():
                return
        except OSError:
            pass
        time.sleep(.25)
    raise TimeoutError("Board smoke test timed out")


def health():
    with urllib.request.urlopen(f'http://127.0.0.1:{args.port}/health', timeout=3) as response:
        return json.load(response)


with tempfile.TemporaryDirectory() as tmp, HTTPServer(('127.0.0.1', 0), Receiver) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{server.server_port}'
    doc = json.loads((root/'config/standalone.tasks.local-test.json').read_text())
    task = doc['tasks'][0]
    task.update(id='x5-verify', control_port=args.port, rtsp_url=args.source,
                heartbeat_url=base + '/algorithm/heartbeat/realtime',
                regions={'gate': [[0, 0], [1, 0], [1, .5], [0, .5]]})
    task['alarm'].update(enabled=True, confidence_threshold=.35, alert_class_names=['kite'], alert_hook_url=base+'/alert/hook')
    manifest = Path(tmp)/'test.json'
    manifest.write_text(json.dumps(doc))
    subprocess.run([sys.executable, str(root/'scripts/standalone_manifest.py'), str(manifest),
                    '--output', tmp, '--image-root', tmp], check=True)
    ini = Path(tmp)/'x5-verify.ini'
    process = subprocess.Popen([str(args.binary), str(ini)])
    try:
        wait_for(lambda: '/alert/hook' in received and
                 received.get('/algorithm/heartbeat/realtime', {}).get('stream_runtime', [{}])[0].get('status')
                 == 'inferencing')
        event = received['/alert/hook']
        detections = json.loads(event['information'])['detections']
        assert detections and all(d['class_name'] == 'kite' and d['region'] == 'gate' for d in detections)
        assert Path(event['image_path']).read_bytes()[:2] == b'\xff\xd8'
        heartbeat = received['/algorithm/heartbeat/realtime']
        assert heartbeat['port'] == args.port
        assert heartbeat['stream_runtime'][0]['status'] == 'inferencing'
        assert heartbeat['stream_runtime'][0]['device_id'] == task['device_id']
        wait_for(lambda: health()['metrics']['alarms_emitted'] == 1)
        first = health()['metrics']
        time.sleep(3)
        last = health()['metrics']
        assert last['alarms_emitted'] == 1 and last['http_errors'] == 0
        assert last['frames_decoded'] > first['frames_decoded'] and last['bpu_completed'] > first['bpu_completed']
        print('SUNRISE5_SMOKE_OK', json.dumps(last))
    finally:
        process.terminate()
        process.wait(12)
        server.shutdown()
    assert process.returncode == 0, process.returncode
