import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from flask import Flask
from PIL import Image

from app.blueprints import export
from app.blueprints.model import model_bp
from app.services import model_conversion_service as conversion
from db_models import ExportRecord, Model, db


class ExportJobTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        app = Flask(__name__)
        app.config.update(SQLALCHEMY_DATABASE_URI="sqlite://", TESTING=True)
        db.init_app(app)
        app.register_blueprint(export.export_bp, url_prefix="/model/export")
        app.register_blueprint(model_bp, url_prefix="/model")
        self.context = app.app_context()
        self.context.push()
        self.addCleanup(self.context.pop)
        db.create_all()
        model = Model(name="detector", model_path="detector.onnx", class_names='["person"]')
        db.session.add(model)
        db.session.commit()
        self.model_id = model.id
        self.client = app.test_client()

    def test_targets_can_be_listed_without_loading_a_compiler(self):
        with patch.object(conversion, "call_converter") as invoke:
            response = self.client.get("/model/export/targets")
            self.assertEqual(response.status_code, 200)
            self.assertEqual(
                {item["target"] for item in response.json["data"]},
                {"onnx", "openvino", "rk3568", "rk3576", "rk3588", "bm1684", "bm1688", "ascend310b", "ascend310p", "ascend300v", "ascend300iduo", "hi3519dv500", "hi3516dv500", "sunrise5", "nvidia"},
            )
            invoke.assert_not_called()

    def test_same_extension_is_published_separately_for_each_chip(self):
        for chip in ("bm1684", "bm1688"):
            response = self.run_job(chip)
            self.assertEqual(response.status_code, 202)
            export_id = response.json["data"]["export_id"]
            status = self.client.get(f"/model/export/status/{export_id}").json["data"]
            self.assertEqual(status["status"], "COMPLETED")
            self.assertTrue(status["minio_path"].endswith("/model.bmodel"))

        data = self.client.get(f"/model/{self.model_id}").json["data"]
        self.assertEqual(set(data["runtime_artifacts"]), {"bm1684", "bm1688"})
        self.assertNotEqual(data["runtime_artifacts"]["bm1684"], data["runtime_artifacts"]["bm1688"])
        self.assertEqual(data["model_path"], "detector.onnx")

    def test_rk3576_requires_calibration_and_keeps_its_chip_target(self):
        self.assertEqual(self.run_job("rk3576").status_code, 400)
        image = io.BytesIO()
        Image.new("RGB", (32, 32)).save(image, format="PNG")
        image.seek(0)
        response = self.run_job("rk3576", {"calibration": (image, "calibration.png")})
        self.assertEqual(response.status_code, 202)
        record = db.session.get(ExportRecord, response.json["data"]["export_id"])
        self.assertEqual(record.status, "COMPLETED")
        self.assertEqual(record.format, "rk3576")

    def test_rk3588_requires_images_and_cleans_the_temporary_job(self):
        response = self.run_job("rk3588")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(list(self.root.glob("job-*")), [])

        image = io.BytesIO()
        Image.new("RGB", (32, 32)).save(image, format="PNG")
        image.seek(0)
        response = self.run_job("rk3588", {"calibration": (image, "calibration.png")})
        self.assertEqual(response.status_code, 202)
        record = db.session.get(ExportRecord, response.json["data"]["export_id"])
        self.assertEqual(record.status, "COMPLETED")
        self.assertTrue(record.minio_path.endswith(".rknn"))
        self.assertEqual(list(self.root.glob("job-*")), [])

    def test_hisi_svp_requires_calibration_and_keeps_its_chip_target(self):
        self.assertEqual(self.run_job("hi3519dv500").status_code, 400)
        image = io.BytesIO()
        Image.new("RGB", (32, 32)).save(image, format="PNG")
        image.seek(0)
        response = self.run_job("hi3516dv500", {"calibration": (image, "calibration.png")})
        self.assertEqual(response.status_code, 202)
        record = db.session.get(ExportRecord, response.json["data"]["export_id"])
        self.assertEqual(record.status, "COMPLETED")
        self.assertEqual(record.format, "hi3516dv500")
        self.assertTrue(record.minio_path.endswith(".om"))

    def test_sunrise5_requires_calibration_and_exports_bin_artifact(self):
        self.assertEqual(self.run_job("sunrise5").status_code, 400)
        image = io.BytesIO()
        Image.new("RGB", (32, 32)).save(image, format="PNG")
        image.seek(0)
        response = self.run_job("sunrise5", {"calibration": (image, "calibration.png")})
        self.assertEqual(response.status_code, 202)
        record = db.session.get(ExportRecord, response.json["data"]["export_id"])
        self.assertEqual(record.status, "COMPLETED")
        self.assertEqual(record.format, "sunrise5")
        self.assertTrue(record.minio_path.endswith("/model.bin"))
        target = conversion.target_capability("sunrise5")
        self.assertEqual(target["extension"], ".bin")
        self.assertEqual(target["precision"], "INT8")
        self.assertTrue(target["requires_calibration"])

    def test_sunrise5_pt_export_uses_opset_11(self):
        import sys
        import types

        calls = {}
        root = self.root

        class FakeYOLO:
            task = "detect"
            names = {0: "person"}

            def __init__(self, path):
                self.path = path

            def export(self, **kwargs):
                calls.update(kwargs)
                output = root / "exported.onnx"
                output.write_bytes(b"onnx")
                return str(output)

        fake_ultralytics = types.ModuleType("ultralytics")
        fake_ultralytics.YOLO = FakeYOLO
        with patch.dict(sys.modules, {"ultralytics": fake_ultralytics}):
            classes = export._export_onnx(
                self.root / "source.pt", self.root / "source.onnx", "sunrise5")
        self.assertEqual(calls["opset"], 11)
        self.assertEqual(classes, ["person"])
        self.assertEqual((self.root / "source.onnx").read_bytes(), b"onnx")

    def test_openvino_directory_can_round_trip_in_local_storage(self):
        model_dir = self.root / "openvino"
        model_dir.mkdir()
        (model_dir / "model.xml").write_text("<net/>")
        (model_dir / "model.bin").write_bytes(b"weights")
        download = self.root / "model.zip"
        prefix = "exports/model_1/openvino/1/model_openvino_model/"

        with patch.dict(os.environ, {"LOCAL_STORAGE_ROOT": str(self.root / "storage")}), patch(
            "app.utils.service_urls.minio_storage_enabled", return_value=False,
        ):
            storage = export.ModelService
            self.assertEqual(storage.upload_directory_to_minio("export-bucket", prefix, model_dir), (True, None))
            self.assertEqual(storage.download_directory_from_minio("export-bucket", prefix, download), (True, None))
            with ZipFile(download) as archive:
                self.assertEqual(archive.read("model.bin"), b"weights")
            self.assertTrue(storage.delete_from_minio("export-bucket", prefix))
            self.assertFalse(storage.download_directory_from_minio("export-bucket", prefix, download)[0])

    def test_legacy_export_retains_download_size_and_byte_ranges(self):
        record = ExportRecord(model_id=self.model_id, format="onnx", status="COMPLETED",
                              minio_path=f"exports/model_{self.model_id}/onnx/model.onnx")
        db.session.add(record)
        db.session.commit()
        url = f"/model/export/download/{record.id}"

        def download(_bucket, _key, path):
            Path(path).write_bytes(b"0123456789")
            return True, None

        with patch.object(export.ModelService, "download_from_minio", side_effect=download):
            with self.client.get(url) as response:
                self.assertEqual(response.headers["Content-Length"], "10")
                self.assertEqual(response.data, b"0123456789")
            with self.client.get(url, headers={"Range": "bytes=2-4"}) as response:
                self.assertEqual(response.status_code, 206)
                self.assertEqual(response.headers["Content-Range"], "bytes 2-4/10")
                self.assertEqual(response.data, b"234")
            with self.client.get(url, headers={"Range": "bytes=50-60"}) as response:
                self.assertEqual(response.status_code, 416)

    def test_pending_download_preserves_not_ready_response(self):
        record = ExportRecord(model_id=self.model_id, format="onnx", status="PENDING")
        db.session.add(record)
        db.session.commit()
        with self.client.get(f"/model/export/download/{record.id}") as response:
            self.assertEqual(response.status_code, 400)

    def test_failed_conversion_preserves_previous_export_and_allows_retry(self):
        self.run_job("bm1688")
        previous = self.client.get(f"/model/{self.model_id}").json["data"]["runtime_artifacts"]
        response = self.run_job("bm1688", compiler_error="compiler failed")
        record_id = response.json["data"]["export_id"]
        failed = self.client.get(f"/model/export/status/{record_id}").json["data"]
        self.assertEqual(failed["status"], "FAILED")
        self.assertEqual(failed["error"], "compiler failed")
        self.assertIsNone(failed["minio_path"])
        self.assertEqual(self.client.get(f"/model/{self.model_id}").json["data"]["runtime_artifacts"], previous)
        self.assertEqual(list(self.root.glob("job-*")), [])

        self.run_job("bm1688")
        current = self.client.get(f"/model/{self.model_id}").json["data"]["runtime_artifacts"]
        self.assertNotEqual(current["bm1688"], previous["bm1688"])

    def run_job(self, target, form=None, *, compiler_error=None):
        def download(_bucket, _key, path):
            Path(path).write_bytes(b"model source")
            return True, None

        def convert(chip, job=None):
            if job is None:
                return ""
            if compiler_error:
                raise conversion.ConverterError(compiler_error)
            metadata = json.loads((job / "job.json").read_text())
            self.assertEqual(metadata["target"], chip)
            if chip in ("rk3568", "rk3576", "rk3588", "hi3519dv500", "hi3516dv500", "sunrise5"):
                self.assertEqual([file.name for file in (job / "calibration").iterdir()], ["000.png"])
            (job / f"model{conversion.TARGETS[chip][1]}").write_bytes(b"converted model")

        with patch.dict(os.environ, {"MODEL_CONVERTER_WORKSPACE": str(self.root)}), (
            patch.object(conversion, "converter_address", return_value=self.root / "CONVERTER")
        ), patch.object(conversion, "call_converter", side_effect=convert), (
            patch.object(conversion, "read_onnx")
        ), patch.object(conversion, "hardware_contract", return_value={"input_name": "images"}), (
            patch.object(export.ModelService, "download_from_minio", side_effect=download)
        ), patch.object(export.ModelService, "upload_to_minio", return_value=(True, None)), (
            patch.object(export.executor, "submit", side_effect=lambda func, *args: func(*args))
        ):
            return self.client.post(f"/model/export/{self.model_id}/export/{target}", data=form)


if __name__ == "__main__":
    unittest.main()
