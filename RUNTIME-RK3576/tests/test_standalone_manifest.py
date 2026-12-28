#!/usr/bin/env python3
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "standalone_manifest.py"


class StandaloneManifestTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        (self.base / "a.rknn").write_bytes(b"model-a")
        (self.base / "b.rknn").write_bytes(b"model-b")
        (self.base / "classes.names").write_text("person\ncar\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def run_compile(self, document):
        manifest = self.base / "tasks.json"
        manifest.write_text(json.dumps(document), encoding="utf-8")
        output = self.base / "out"
        result = subprocess.run([
            "python3", str(SCRIPT), "compile",
            "--manifest", str(manifest),
            "--output", str(output),
            "--prefix", "/opt/easyaiot/RUNTIME-RK3576",
            "--log-dir", "/var/log/easyaiot/runtime-rk3576",
            "--default-classes", str(self.base / "classes.names"),
        ], text=True, capture_output=True)
        return result, output

    def document(self):
        return {
            "version": 1,
            "models": {
                "people": {"path": "a.rknn", "classes": "classes.names", "business_model_id": 1},
                "helmet": {"path": "b.rknn", "classes": "classes.names", "business_model_id": 2},
            },
            "tasks": [
                {"id": "gate", "rtsp_url": "rtsp://camera/gate", "models": ["people", "helmet"], "control_port": 8201},
                {"id": "yard", "rtsp_url": "rtsp://camera/yard", "models": ["people"], "control_port": 8202},
            ],
        }

    def test_control_host_must_allow_local_health_probes(self):
        document = self.document()
        document["tasks"][0]["control_host"] = "192.0.2.1"
        result, _ = self.run_compile(document)
        self.assertEqual(result.returncode, 2)
        self.assertIn("control_host", result.stderr)

    def test_limits_workers_to_two_npu_cores(self):
        document = self.document()
        result, output = self.run_compile(document)
        self.assertEqual(result.returncode, 0, result.stderr)
        config = (output / "tasks" / "gate.ini").read_text(encoding="utf-8")
        self.assertIn("[rk3576]\nnpu_workers=2", config)
        self.assertIn("control_host=127.0.0.1", config)
        document["runtime"] = {"npu_workers": 3}
        result, _ = self.run_compile(document)
        self.assertEqual(result.returncode, 2)
        self.assertIn("npu_workers", result.stderr)

    def test_compiles_one_ini_per_stream_and_multiple_models(self):
        result, output = self.run_compile(self.document())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 路 RTSP、2 个 RKNN 模型、3 个任务模型绑定", result.stdout)
        gate = (output / "tasks" / "gate.ini").read_text(encoding="utf-8")
        self.assertIn("model_path=/opt/easyaiot/RUNTIME-RK3576/models/people.rknn", gate)
        self.assertIn("model_path_helmet=/opt/easyaiot/RUNTIME-RK3576/models/helmet.rknn", gate)
        self.assertTrue((output / "tasks" / "yard.ini").is_file())

    def test_model_checks_only_include_models_referenced_by_tasks(self):
        document = self.document()
        document["models"]["unused"] = {"path": "a.rknn", "classes": "classes.names"}
        result, output = self.run_compile(document)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            (output / "model-checks.tsv").read_text(encoding="utf-8").splitlines(),
            [f"people\t{self.base / 'a.rknn'}", f"helmet\t{self.base / 'b.rknn'}"],
        )

    def test_update_stops_before_touching_services_when_rknn_probe_crashes(self):
        module = self.base / "runtime"
        commands = self.base / "commands"
        state = self.base / "state"
        for directory in ("scripts", "build", "models"):
            (module / directory).mkdir(parents=True)
        commands.mkdir()
        (state / "tasks").mkdir(parents=True)
        (state / "tasks.tsv").write_text("gate\t8201\n", encoding="utf-8")
        existing_config = state / "tasks" / "gate.ini"
        existing_config.write_text("existing task configuration", encoding="utf-8")
        shutil.copy2(ROOT / "install_linux.sh", module / "install_linux.sh")
        shutil.copy2(SCRIPT, module / "scripts" / SCRIPT.name)
        shutil.copy2(self.base / "classes.names", module / "models" / "coco.names")

        service_calls = self.base / "service-calls"
        for path, body in {
            module / "scripts/rk3576_preflight.sh": "exit 0",
            module / "scripts/ensure_rknn_sdk.sh": "exit 0",
            module / "scripts/build_linux.sh": "exit 0",
            module / "build/RUNTIME": "exit 0",
            module / "build/RUNTIME-RK3576-BENCH": 'test "$1" = --check-model || exit 2\nkill -SEGV "$$"',
            commands / "pkg-config": "exit 0",
            commands / "sudo": 'exec "$@"',
            commands / "cmake": 'install -D "$2/RUNTIME-RK3576-BENCH" "$4/bin/RUNTIME-RK3576-BENCH"',
            commands / "systemctl": 'printf "%s\\n" "$*" >> "$TEST_SERVICE_CALLS"',
        }.items():
            path.write_text(f"#!/bin/bash\n{body}\n", encoding="utf-8")
            path.chmod(0o755)

        manifest = self.base / "tasks.json"
        manifest.write_text(json.dumps(self.document()), encoding="utf-8")
        prefix = self.base / "install"
        env = dict(os.environ, PATH=f"{commands}{os.pathsep}{os.environ['PATH']}",
                   TEST_SERVICE_CALLS=str(service_calls),
                   EASYAIOT_RK3576_INSTALL_DIR=str(prefix),
                   EASYAIOT_RK3576_STATE_DIR=str(state),
                   EASYAIOT_RK3576_LOG_DIR=str(self.base / "logs"),
                   EASYAIOT_RK3576_UNIT_FILE=str(self.base / "runtime@.service"),
                   EASYAIOT_RK3576_SERVICE_NAME=f"rk3576-test-{self.base.name}",
                   EASYAIOT_RK3576_SKIP_STREAM_CHECK="1",
                   EASYAIOT_RK3576_INSTALL_BUILD_DEPS="0")
        result = subprocess.run(
            ["bash", str(module / "install_linux.sh"), "update", str(manifest)],
            env=env, text=True, capture_output=True, timeout=10,
        )
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("RKNN 模型自检失败: people（退出码 139）", result.stderr)
        self.assertFalse(service_calls.exists())
        self.assertFalse(prefix.exists())
        self.assertEqual(existing_config.read_text(encoding="utf-8"), "existing task configuration")

    def test_update_rejects_unreachable_rtsp_before_building_or_touching_services(self):
        import socket

        module = self.base / "runtime"
        commands = self.base / "commands"
        state = self.base / "state"
        for directory in ("scripts", "build", "models"):
            (module / directory).mkdir(parents=True)
        commands.mkdir()
        (state / "tasks").mkdir(parents=True)
        (state / "tasks.tsv").write_text("gate\t8201\n", encoding="utf-8")
        existing_config = state / "tasks" / "gate.ini"
        existing_config.write_text("existing task configuration", encoding="utf-8")
        shutil.copy2(ROOT / "install_linux.sh", module / "install_linux.sh")
        shutil.copy2(SCRIPT, module / "scripts" / SCRIPT.name)
        shutil.copy2(ROOT / "scripts" / "rtsp_probe.py", module / "scripts" / "rtsp_probe.py")
        shutil.copy2(self.base / "classes.names", module / "models" / "coco.names")

        service_calls = self.base / "service-calls"
        build_marker = self.base / "build-was-called"
        for path, body in {
            module / "scripts/rk3576_preflight.sh": "exit 0",
            module / "scripts/ensure_rknn_sdk.sh": "exit 0",
            module / "scripts/build_linux.sh": f'touch "{build_marker}"',
            commands / "sudo": 'exec "$@"',
            commands / "systemctl": f'printf "%s\\n" "$*" >> "{service_calls}"',
        }.items():
            path.write_text(f"#!/bin/bash\n{body}\n", encoding="utf-8")
            path.chmod(0o755)

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        closed_port = sock.getsockname()[1]
        sock.close()

        document = self.document()
        document["tasks"][0]["rtsp_url"] = (
            f"rtsp://admin:TopSecret123@127.0.0.1:{closed_port}/stream1"
        )
        manifest = self.base / "tasks.json"
        manifest.write_text(json.dumps(document), encoding="utf-8")
        prefix = self.base / "install"
        env = dict(os.environ, PATH=f"{commands}{os.pathsep}{os.environ['PATH']}",
                   EASYAIOT_RK3576_INSTALL_DIR=str(prefix),
                   EASYAIOT_RK3576_STATE_DIR=str(state),
                   EASYAIOT_RK3576_LOG_DIR=str(self.base / "logs"),
                   EASYAIOT_RK3576_UNIT_FILE=str(self.base / "runtime@.service"),
                   EASYAIOT_RK3576_SERVICE_NAME=f"rk3576-test-{self.base.name}",
                   EASYAIOT_RK3576_INSTALL_BUILD_DEPS="0")
        result = subprocess.run(
            ["bash", str(module / "install_linux.sh"), "update", str(manifest)],
            env=env, text=True, capture_output=True, timeout=10,
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 1, output)
        self.assertIn("任务 gate 的 RTSP 视频流不可用", result.stderr)
        self.assertIn("reason=tcp_failed", output)
        self.assertIn("tasks 中 id=gate 的 rtsp_url", output)
        self.assertIn(str(manifest), output)
        self.assertIn("standalone.tasks.local-test.json", output)
        self.assertIn("EASYAIOT_RK3576_SKIP_STREAM_CHECK=1", output)
        self.assertIn(f"url=rtsp://***:***@127.0.0.1:{closed_port}/stream1", output)
        self.assertNotIn("TopSecret123", output)
        self.assertFalse(service_calls.exists())
        self.assertFalse(build_marker.exists())
        self.assertFalse(prefix.exists())
        self.assertEqual(existing_config.read_text(encoding="utf-8"), "existing task configuration")

    def test_start_probes_installed_stream_before_starting_services(self):
        import socket

        module = self.base / "runtime"
        commands = self.base / "commands"
        state = self.base / "state"
        prefix = self.base / "install"
        for directory in (module / "scripts", state / "tasks", prefix / "bin"):
            directory.mkdir(parents=True)
        commands.mkdir()
        (state / "tasks.tsv").write_text("gate\t8201\n", encoding="utf-8")
        shutil.copy2(ROOT / "install_linux.sh", module / "install_linux.sh")
        shutil.copy2(ROOT / "scripts" / "rtsp_probe.py", module / "scripts" / "rtsp_probe.py")
        (module / "scripts/rk3576_preflight.sh").write_text("#!/bin/bash\nexit 0\n", encoding="utf-8")
        (module / "scripts/rk3576_preflight.sh").chmod(0o755)
        runtime_bin = prefix / "bin/RUNTIME"
        runtime_bin.write_text("#!/bin/bash\nexit 0\n", encoding="utf-8")
        runtime_bin.chmod(0o755)

        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.bind(("127.0.0.1", 0))
        closed_port = sock.getsockname()[1]
        sock.close()
        (state / "tasks/gate.ini").write_text(
            f"[video]\nrtsp_url=rtsp://admin:TopSecret123@127.0.0.1:{closed_port}/stream1\n",
            encoding="utf-8",
        )

        service_calls = self.base / "service-calls"
        for path, body in {
            commands / "sudo": 'exec "$@"',
            commands / "systemctl": f'printf "%s\\n" "$*" >> "{service_calls}"',
        }.items():
            path.write_text(f"#!/bin/bash\n{body}\n", encoding="utf-8")
            path.chmod(0o755)
        env = dict(os.environ, PATH=f"{commands}{os.pathsep}{os.environ['PATH']}",
                   EASYAIOT_RK3576_INSTALL_DIR=str(prefix),
                   EASYAIOT_RK3576_STATE_DIR=str(state),
                   EASYAIOT_RK3576_LOG_DIR=str(self.base / "logs"),
                   EASYAIOT_RK3576_UNIT_FILE=str(self.base / "runtime@.service"),
                   EASYAIOT_RK3576_SERVICE_NAME=f"rk3576-test-{self.base.name}")
        result = subprocess.run(
            ["bash", str(module / "install_linux.sh"), "start"],
            env=env, text=True, capture_output=True, timeout=10,
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, 1, output)
        self.assertIn("任务 gate 的 RTSP 视频流不可用", result.stderr)
        self.assertIn("tasks 中 id=gate 的 rtsp_url", output)
        self.assertIn(str(state / "tasks.json"), output)
        self.assertIn(f"url=rtsp://***:***@127.0.0.1:{closed_port}/stream1", output)
        self.assertNotIn("TopSecret123", output)
        self.assertFalse(service_calls.exists())

    def test_rejects_duplicate_control_ports(self):
        document = self.document()
        document["tasks"][1]["control_port"] = 8201
        result, _ = self.run_compile(document)
        self.assertEqual(result.returncode, 2)
        self.assertIn("控制端口重复", result.stderr)

    def test_rejects_undefined_model(self):
        document = self.document()
        document["tasks"][0]["models"] = ["missing"]
        result, _ = self.run_compile(document)
        self.assertEqual(result.returncode, 2)
        self.assertIn("未定义模型", result.stderr)

    def test_builtin_model_alias_uses_default_model_directory(self):
        (self.base / "builtin.rknn").write_bytes(b"builtin-model")
        document = self.document()
        document["models"] = {
            "people": {"path": "builtin:builtin.rknn", "classes": "builtin:classes.names"},
        }
        document["tasks"] = [
            {"id": "gate", "rtsp_url": "rtsp://camera/gate", "models": ["people"]},
        ]
        result, _ = self.run_compile(document)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_missing_rknn_has_actionable_message(self):
        document = self.document()
        document["models"]["people"]["path"] = "missing.rknn"
        result, _ = self.run_compile(document)
        self.assertEqual(result.returncode, 2)
        self.assertIn("builtin:yolov8n-rk3576-int8.rknn", result.stderr)

    def test_bundled_example_compiles_with_bundled_model(self):
        output = self.base / "bundled-out"
        result = subprocess.run([
            "python3", str(SCRIPT), "compile",
            "--manifest", str(ROOT / "config" / "standalone.tasks.example.json"),
            "--output", str(output),
            "--prefix", "/opt/easyaiot/RUNTIME-RK3576",
            "--log-dir", "/var/log/easyaiot/runtime-rk3576",
            "--default-classes", str(ROOT / "models" / "coco.names"),
        ], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 路 RTSP、1 个 RKNN 模型", result.stdout)

    def test_bundled_local_test_manifest_compiles(self):
        output = self.base / "local-test-out"
        result = subprocess.run([
            "python3", str(SCRIPT), "compile",
            "--manifest", str(ROOT / "config" / "standalone.tasks.local-test.json"),
            "--output", str(output),
            "--prefix", "/opt/easyaiot/RUNTIME-RK3576",
            "--log-dir", "/var/log/easyaiot/runtime-rk3576",
            "--default-classes", str(ROOT / "models" / "coco.names"),
        ], text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("2 路 RTSP、1 个 RKNN 模型", result.stdout)
        gate = (output / "tasks" / "north-gate.ini").read_text(encoding="utf-8")
        self.assertIn("rtsp_url=rtsp://127.0.0.1:18554/smoke", gate)
        warehouse = (output / "tasks" / "warehouse.ini").read_text(encoding="utf-8")
        self.assertIn("rtsp_url=rtsp://127.0.0.1:18554/smoke2", warehouse)

    def test_tasks_raise_no_alarm_by_default(self):
        result, output = self.run_compile(self.document())
        self.assertEqual(result.returncode, 0, result.stderr)
        gate = (output / "tasks" / "gate.ini").read_text(encoding="utf-8")
        self.assertIn("[alarm]\nenable=false\n", gate)
        self.assertIn("enable_alarm=false\n", gate)
        self.assertIn("algo_bus_transport=off\n", gate)

    def test_alarm_delivery_recipe_from_readme_is_rendered_into_the_task_ini(self):
        """README「告警投递」的两条路径：接中心走 MQTT，不接中心走 VIDEO hook。"""
        document = self.document()
        document["mqtt"] = {"transport": "http"}
        document["tasks"][0]["alarm"] = {
            "enabled": True,
            "cooldown_time": 30,
            "alert_hook_url": "http://192.168.1.20:6000/video/alert/hook",
        }
        # 单个任务的 mqtt 可以覆盖顶层缺省
        document["tasks"][1]["mqtt"] = {"transport": "mqtt", "broker_urls": "10.0.0.5:1883"}
        document["tasks"][1]["alarm"] = {"enabled": True}

        result, output = self.run_compile(document)
        self.assertEqual(result.returncode, 0, result.stderr)

        gate = (output / "tasks" / "gate.ini").read_text(encoding="utf-8")
        self.assertIn("[alarm]\nenable=true\nconfidence_threshold=0.5\ncooldown_time=30\n", gate)
        self.assertIn("enable_alarm=true\n", gate)
        self.assertIn("alert_hook_url=http://192.168.1.20:6000/video/alert/hook\n", gate)
        self.assertIn("algo_bus_transport=http\n", gate)
        self.assertIn("mqtt_broker_urls=\n", gate)

        yard = (output / "tasks" / "yard.ini").read_text(encoding="utf-8")
        self.assertIn("enable_alarm=true\n", yard)
        self.assertIn("alert_hook_url=\n", yard)
        self.assertIn("algo_bus_transport=mqtt\n", yard)
        self.assertIn("mqtt_broker_urls=10.0.0.5:1883\n", yard)

    def test_compiles_control_plane_and_optional_frp(self):
        document = self.document()
        document["control_plane"] = {
            "enabled": True,
            "url": "http://platform.example/admin-api/video/edge",
            "join_token": "join-secret",
            "node_name": "rk3576-lab",
            "heartbeat_interval_seconds": 10,
            "agent_port": 9100,
        }
        document["remote_access"] = {
            "enabled": True,
            "provider": "frp",
            "server_addr": "frp.example.com",
            "server_port": 7000,
            "auth_token": "frp-secret",
            "frpc_binary": "/usr/local/bin/frpc",
            "service": {"enabled": True, "remote_port": 19100},
            "ssh": {"enabled": True, "remote_port": 16022, "username": "rock"},
        }
        result, output = self.run_compile(document)
        self.assertEqual(result.returncode, 0, result.stderr)
        agent = json.loads((output / "edge-agent.json").read_text(encoding="utf-8"))
        self.assertTrue(agent["enabled"])
        self.assertEqual(agent["remote_access"]["sshAccessPort"], 16022)
        frpc = (output / "frpc.toml").read_text(encoding="utf-8")
        self.assertIn('name = "easyaiot-edge-service"', frpc)
        self.assertIn('name = "easyaiot-edge-ssh"', frpc)

    def test_rejects_frp_without_control_plane(self):
        document = self.document()
        document["remote_access"] = {
            "enabled": True,
            "server_addr": "frp.example.com",
            "auth_token": "secret",
        }
        result, _ = self.run_compile(document)
        self.assertEqual(result.returncode, 2)
        self.assertIn("必须先启用 control_plane", result.stderr)

    def run_root_config_check(self, manifest):
        installer = ROOT.parent / ".scripts" / "docker" / "install_linux.sh"
        if not installer.is_file():
            self.skipTest("仓库根安装脚本不在独立模块部署目录中")
        env = os.environ.copy()
        env.update({
            "EASYAIOT_RK3576_INSTALL_DIR": str(self.base / "install"),
            "EASYAIOT_RK3576_STATE_DIR": str(self.base / "state"),
            "EASYAIOT_RK3576_LOG_DIR": str(self.base / "logs"),
        })
        return subprocess.run([
            "bash", str(installer),
            "rk3576", "config-check", str(manifest),
        ], cwd=ROOT.parent, env=env, text=True, capture_output=True)

    def test_root_installer_forwards_manifest_to_config_check(self):
        manifest = self.base / "tasks.json"
        manifest.write_text(json.dumps(self.document()), encoding="utf-8")
        result = self.run_root_config_check(manifest)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("任务清单校验通过", result.stdout)
        self.assertIn("硬件和模型加载将在安装时检查", result.stdout)

    def test_root_installer_writes_module_errors_to_its_log_and_keeps_failure_status(self):
        result = self.run_root_config_check(self.base / "missing.json")
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("任务清单不存在或为空", result.stdout)
        log_marker = "日志文件已保存到: "
        self.assertIn(log_marker, result.stdout)
        log_file = Path(result.stdout.rsplit(log_marker, 1)[1].splitlines()[0])
        log = log_file.read_text(encoding="utf-8")
        self.assertIn("任务清单不存在或为空", log)
        self.assertIn("脚本结束时间", log)


if __name__ == "__main__":
    unittest.main()
