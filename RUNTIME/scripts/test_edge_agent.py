"""Hardware-independent tests of the RUNTIME management protocol and installers."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

REPO = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("runtime_edge_agent", Path(__file__).with_name("edge_agent.py"))
edge = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(edge)


class AgentTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.directory = Path(temporary.name)
        self.config = self.directory / "edge.json"
        self.config.write_text(json.dumps({"control_plane": {
            "enabled": True, "url": "http://127.0.0.1:48080/admin-api/video/edge",
            "node_name": "gate-1", "join_token": "test-join-token",
        }}))
        self.ini = self.directory / "gate-1.ini"
        self.ini.write_text("[task]\nid=3\ncontrol_port=8351\n")

    def agent(self, target="bm1688"):
        return edge.Agent(self.config, target, self.directory, "easyaiot-runtime-test", self.directory)

    def test_installers_check_without_enrollment_or_paho(self):
        modules = {
            "RUNTIME": "generic", "RUNTIME-NVIDIA": "nvidia", "RUNTIME-BM1684": "bm1684",
            "RUNTIME-BM1688": "bm1688", "RUNTIME-ASCEND-310B": "ascend310b",
            "RUNTIME-ASCEND-310P": "ascend310p", "RUNTIME-ASCEND-300I-DUO": "ascend300iduo",
        }
        for module, target in modules.items():
            with self.subTest(module=module):
                result = subprocess.run(
                    ["bash", str(REPO / module / "install_linux.sh"), "edge-check", str(self.config)],
                    cwd=self.directory, check=True, text=True, capture_output=True,
                )
                payload = json.loads(result.stdout.splitlines()[-1])
                self.assertEqual(payload["runtimeTarget"], target)
                self.assertNotIn("test-join-token", result.stdout + result.stderr)
        self.assertFalse((self.directory / "edge-agent-state.json").exists())

    def test_every_profile_reports_installed_pipelines(self):
        for target, profile in edge.PROFILES.items():
            with self.subTest(target=target), patch.object(edge, "gpu_snapshot", return_value=[]):
                agent = self.agent(target)
                responses = {
                    "health": {"status": "ok", "target": target, "inferred": 40, "infer_ep": "chip-sdk"},
                    "metrics": {"inferred_frames": 40},
                }
                if target == "generic":
                    responses["health"] = {"status": "ok", "metrics": {"infer_out": 40}}
                with patch.object(edge, "local_json", side_effect=lambda port, name: responses[name]), \
                     patch.object(edge, "accelerator_snapshot", return_value=[]):
                    first = agent.heartbeat_payload()
                    self.assertEqual(first["runtimeTarget"], target)
                    self.assertEqual(first["acceleratorType"], profile[2])
                    self.assertEqual(first["activeTasks"], 1)
                    self.assertEqual(first["pipelines"][0]["name"], "gate-1")
                    agent.previous_frames[("gate-1", 8351)] = (time.monotonic() - 2, 20)
                    self.assertAlmostEqual(agent.task_health()[0]["fps"], 10, delta=0.5)

    def test_ascend_300v_uses_310p_health_and_separate_metrics(self):
        self.ini.write_text("[task]\ntarget=ascend300v\ncontrol_port=8351\n")
        agent = self.agent("ascend310p")
        self.assertEqual(agent.hardware["runtimeTarget"], "ascend300v")
        with patch.object(edge, "local_json", side_effect=[
            {"status": "ok", "runtime_target": "ascend310p", "ok": True, "infer_ep": "cann-ascendcl"},
            {"inferred_frames": 44, "event_drops": 2},
        ]) as get:
            row = agent.task_health()[0]
            self.assertEqual(row["dropped"], 2)
            self.assertEqual(row["status"], "online")
            get.assert_called_with(8351, "metrics")

    def test_bad_or_stale_ports_do_not_report_a_live_pipeline(self):
        agent = self.agent()
        with patch.object(edge, "local_json", side_effect=[
            {"status": "ok", "target": "nvidia"}, {"status": "stopping", "target": "bm1688"},
            ConnectionRefusedError(), {"status": "ok", "target": "bm1688", "inferred": 9},
        ]):
            for _ in range(3):
                self.assertEqual(agent.task_health()[0]["status"], "offline")
            self.assertIsNone(agent.task_health()[0]["fps"])
        self.ini.unlink()
        self.assertEqual(agent.task_health(), [])
        self.assertEqual(agent.previous_frames, {})

    def test_port_conflicts_do_not_double_count_streams(self):
        agent = self.agent()
        (self.directory / "gate-2.ini").write_text(self.ini.read_text())
        (self.directory / "gate-3.ini").write_text("[task]\ncontrol_port=8756\n")
        with patch.object(edge, "local_json", return_value={"status": "ok", "target": "bm1688"}) as probe:
            payload = agent.heartbeat_payload()
            probe.assert_called_once_with(8756, "health")
            self.assertEqual(payload["activeTasks"], 1)
            self.assertEqual([item["status"] for item in payload["pipelines"]],
                             ["port_conflict", "port_conflict", "online"])

    def test_generic_example_and_stopped_stream(self):
        (self.directory / "atomic.example.ini").write_text("[task]\ncontrol_port=8123\n")
        with patch.object(edge, "local_json", return_value={"status": "ok", "streaming": False, "metrics": {}}):
            rows = self.agent("generic").task_health()
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["status"], "offline")

    def test_safe_restart_uses_only_installed_local_systemd_tasks(self):
        agent = self.agent()
        (self.directory / "north.ini").write_text("[task]\ncontrol_port=8053\n")
        (self.directory / "creds.ini").write_text("[other]\nname=ignore\n")
        (self.directory / "-bad.ini").write_text("[task]\ncontrol_port=8578\n")
        with patch.object(edge.subprocess, "run") as run:
            agent.execute_command("runtime.restart")
            self.assertEqual(run.call_args.args[0], [
                "systemctl", "try-restart", "easyaiot-runtime-test@gate-1.service",
                "easyaiot-runtime-test@north.service",
            ])
            with self.assertRaises(ValueError):
                agent.execute_command("systemctl reboot")
            run.assert_called_once()

    def test_enroll_and_refresh_keep_identity_and_private_credentials(self):
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = json.dumps({"code": 0, "data": {
            "nodeId": 9, "agentToken": "private", "mqttBrokerUrls": ["mqtt://broker:1883"]
        }}).encode()
        agent = self.agent()
        with patch.object(edge.urllib.request, "urlopen", return_value=response) as request:
            agent.enroll()
            self.assertEqual(agent.state_path.stat().st_mode & 0o777, 0o600)
            registration = request.call_args.args[0]
            self.assertTrue(registration.full_url.endswith("/enroll"))
            self.assertEqual(json.loads(registration.data)["runtimeTarget"], "bm1688")
            self.agent().enroll()
            refresh = request.call_args.args[0]
            self.assertTrue(refresh.full_url.endswith("/runtime-config"))
            self.assertEqual(json.loads(refresh.data), {"nodeId": 9, "agentToken": "private"})

    def test_signed_command_and_ack_with_replay_protection(self):
        agent = self.agent()
        agent.state = {"agentToken": "test-token", "nodeId": 8, "topics": {"commandAck": "ack"}}
        agent.connected.set()
        agent.client = Mock()
        message = edge.sign_envelope("test-token", "command", 8, {"command": "runtime.restart", "commandId": "c1"})
        with patch.object(edge.subprocess, "run") as restart:
            packet = SimpleNamespace(payload=json.dumps(message).encode())
            agent.on_message(None, None, packet)
            agent.on_message(None, None, packet)
            restart.assert_called_once()
            agent.client.publish.assert_called_once()
            topic, body = agent.client.publish.call_args.args
            self.assertEqual(topic, "ack")
            ack = edge.verify_envelope(json.loads(body), "test-token", 8, "command-ack")
            self.assertEqual((ack["commandId"], ack["status"]), ("c1", "success"))
            message["signature"] = "bad"
            agent.on_message(None, None, SimpleNamespace(payload=json.dumps(message).encode()))
            restart.assert_called_once()

    def test_no_cpu_sample_is_not_full_load(self):
        with patch.object(edge, "read_text", return_value=""), patch.object(edge, "local_json", side_effect=OSError()):
            self.assertIsNone(self.agent("generic").heartbeat_payload()["cpuPercent"])

    def test_cv186x_uses_bm1688_runtime(self):
        read = edge.read_text
        with patch.object(edge, "read_text", side_effect=lambda path: "sophon,cv186ah"
                          if path.endswith("/compatible") else read(path)):
            hardware = self.agent("bm1688").hardware
            self.assertEqual(hardware["runtimeTarget"], "bm1688")
            self.assertEqual(hardware["socModel"], "CV186X")

    def test_jetson_and_dedicated_gpu(self):
        with patch.object(edge.subprocess, "run", return_value=SimpleNamespace(stdout="RTX 3090, 57, 46\n")):
            self.assertEqual(edge.gpu_snapshot()[0]["loadPercent"], 57)
        read = edge.read_text
        with patch.object(edge, "read_text", side_effect=lambda path: "NVIDIA Jetson AGX Orin"
                          if path.endswith("/model") else read(path)), \
             patch.object(edge, "gpu_snapshot", return_value=[]):
            self.assertIn("Jetson", self.agent("nvidia").hardware["socModel"])

    def test_driver_missing_and_dual_chip_utilization(self):
        with patch.object(edge.shutil, "which", return_value=None):
            self.assertEqual(edge.accelerator_snapshot("ascend310p", 1), [])
        with patch.object(edge.shutil, "which", return_value="/usr/bin/npu-smi"), \
             patch.object(edge.subprocess, "run", side_effect=[
                 SimpleNamespace(stdout="NPU ID : 4\n"),
                 SimpleNamespace(stdout="AI Core Usage Rate(%) : 0"),
                 SimpleNamespace(stdout="AI Core Usage Rate(%) : 44"),
             ]):
            self.assertEqual([x["loadPercent"] for x in edge.accelerator_snapshot("ascend300iduo", 2)], [0, 44])

    def test_sophon_soc_and_pcie_counters(self):
        for driver, chip, content, expected in (
            ("bm-tpu", "bm1688", "usage:0 avusage:51", [0]),
            ("bm-sophon", "bm1684", '"usage": 36, "avusage": 19', [36]),
            ("bm-sophon", "bm1684", "37%", [37]),
            ("bm-sophon", "bm1684", "Please, set [Usage enable] to 1", []),
        ):
            with self.subTest(driver=driver, content=content):
                path = self.directory / driver / (driver + "0") / "device" / "npu_usage"
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content)
                with patch.object(edge, "Path", side_effect=lambda root, device: self.directory / device), \
                     patch.object(edge, "read_text", side_effect=lambda file: Path(file).read_text()):
                    loads = edge.accelerator_snapshot(chip, 1)
                    self.assertEqual([row["loadPercent"] for row in loads], expected)
                path.unlink()

    def test_camera_id_is_distinct_from_ascend_chip_and_service_state(self):
        self.ini.write_text("[task]\ncontrol_port=8351\n[video_task]\ndevice_id=camera-east\n")
        agent = self.agent("ascend300iduo")
        with patch.object(edge, "local_json", side_effect=[
            {"status": "ok", "runtime_target": "ascend300iduo", "device_id": 1},
            {"inferred_frames": 37}, ConnectionRefusedError(),
        ]):
            pipeline = agent.task_health()[0]
            self.assertEqual((pipeline["deviceId"], pipeline["acceleratorId"]), ("camera-east", 1))
            self.assertEqual(agent.task_health()[0]["status"], "offline")
            self.assertEqual(agent.previous_frames, {})

    def test_mqtt_startup_and_signed_heartbeat(self):
        agent = self.agent()
        agent.state = {
            "mqttBrokerUrls": ["mqtts://test-broker"], "mqttClientId": "test-client",
            "mqttUsername": "box", "mqttPassword": "local", "nodeId": 8, "agentToken": "test-token",
            "topics": {"heartbeat": "heart", "command": "cmd", "status": "status"},
        }
        client = Mock()
        mqtt = Mock(Client=Mock(return_value=client))
        paho = SimpleNamespace(mqtt=SimpleNamespace(client=mqtt))
        client.loop_start.side_effect = lambda: agent.on_connect(client, None, {}, 0)

        def publish(topic, message, **options):
            if topic == "heart":
                agent.stop()
                self.assertEqual(options["qos"], 1)
                payload = edge.verify_envelope(json.loads(message), "test-token", 8, "heartbeat")
                self.assertEqual(payload["runtimeTarget"], "bm1688")
                self.assertEqual(payload["activeTasks"], 0)

        client.publish.side_effect = publish
        with patch.dict(sys.modules, {"paho": paho, "paho.mqtt": paho.mqtt, "paho.mqtt.client": mqtt}), \
             patch.object(agent, "start_http"), patch.object(agent, "enroll"), \
             patch.object(edge, "local_json", side_effect=ConnectionRefusedError()), \
             patch.object(agent.stop_event, "wait") as wait:
            # Bound the loop even if a regression prevents heartbeat publication.
            wait.side_effect = lambda interval: self.assertTrue(agent.stop_event.is_set())
            agent.run()
        client.tls_set.assert_called_once()
        client.connect.assert_called_once_with("test-broker", 8883, keepalive=30)
        client.subscribe.assert_called_once_with("cmd", qos=1)
        client.disconnect.assert_called_once()

    def test_management_is_explicit_and_validates_settings(self):
        for change in ({"enabled": False}, {"url": "file:///tmp"}, {"agent_port": 0},
                       {"heartbeat_interval_seconds": -5}, {"accelerator_count": -1}):
            with self.subTest(change=change):
                self.config.write_text(json.dumps({"enabled": True, "url": "https://center/edge", **change}))
                with self.assertRaises(ValueError):
                    self.agent()


if __name__ == "__main__":
    unittest.main()
