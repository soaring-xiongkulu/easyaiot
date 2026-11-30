import json
import os
import pathlib
import re
import subprocess
import tempfile
import unittest


ROOT = pathlib.Path(__file__).resolve().parent
ENTRYPOINT = ROOT / "image" / "entrypoint.sh"
DOCKERFILE = ROOT / "image" / "Dockerfile"
APPLY_PRODUCT = ROOT / "image" / "apply-product.sh"
SETUP_COPILOT = ROOT / "workspace-template" / "scripts" / "setup-copilot.sh"


def gallery_literal(path: pathlib.Path) -> str:
    source = path.read_text(encoding="utf-8")
    match = re.search(r"(?:export\s+)?EXTENSIONS_GALLERY='([^']+)'", source)
    if not match:
        raise AssertionError(f"{path} 缺少单引号 EXTENSIONS_GALLERY 默认值")
    return match.group(1)


class WorkspaceImageContractTest(unittest.TestCase):
    def test_gallery_defaults_are_valid_and_consistent(self):
        entrypoint_gallery = gallery_literal(ENTRYPOINT)
        copilot_gallery = gallery_literal(SETUP_COPILOT)
        dockerfile_gallery = gallery_literal(DOCKERFILE)

        self.assertEqual(entrypoint_gallery, copilot_gallery)
        self.assertEqual(entrypoint_gallery, dockerfile_gallery)
        self.assertEqual(len(entrypoint_gallery), 193)
        parsed = json.loads(entrypoint_gallery)
        self.assertEqual(
            parsed["serviceUrl"],
            "https://marketplace.visualstudio.com/_apis/public/gallery",
        )

        for path in (ENTRYPOINT, SETUP_COPILOT):
            source = path.read_text(encoding="utf-8")
            self.assertNotIn('${EXTENSIONS_GALLERY:-{', source)

    def _run_entrypoint(self, custom_gallery: str | None = None) -> tuple[str, list[str]]:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            home = tmp_path / "home"
            repo = home / "project-data" / "easyaiot"
            bin_dir = tmp_path / "bin"
            repo.mkdir(parents=True)
            bin_dir.mkdir()

            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            subprocess.run(["git", "-C", str(repo), "config", "user.name", "IDEA Test"], check=True)
            subprocess.run(
                ["git", "-C", str(repo), "config", "user.email", "idea-test@example.invalid"],
                check=True,
            )
            (repo / "README.md").write_text("workspace contract test\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "README.md"], check=True)
            subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "test"], check=True)

            fake_code_server = bin_dir / "code-server"
            fake_code_server.write_text(
                "#!/usr/bin/env bash\n"
                "printf 'gallery=%s\\n' \"$EXTENSIONS_GALLERY\"\n"
                "printf 'arg=%s\\n' \"$@\"\n",
                encoding="utf-8",
            )
            fake_code_server.chmod(0o755)

            env = os.environ.copy()
            env.update(
                {
                    "HOME": str(home),
                    "IDEA_OPEN_FOLDER": str(repo),
                    "PATH": f"{bin_dir}:{env['PATH']}",
                }
            )
            if custom_gallery is None:
                env.pop("EXTENSIONS_GALLERY", None)
            else:
                env["EXTENSIONS_GALLERY"] = custom_gallery

            result = subprocess.run(
                ["bash", str(ENTRYPOINT)],
                env=env,
                check=True,
                capture_output=True,
                text=True,
            )
            lines = result.stdout.splitlines()
            gallery = next(line.removeprefix("gallery=") for line in lines if line.startswith("gallery="))
            args = [line.removeprefix("arg=") for line in lines if line.startswith("arg=")]
            return gallery, args

    def test_entrypoint_exports_valid_default_without_app_name(self):
        gallery, args = self._run_entrypoint()
        self.assertEqual(len(gallery), 193)
        json.loads(gallery)
        self.assertNotIn("--app-name", args)
        self.assertIn("--welcome-text", args)

    def test_entrypoint_preserves_custom_gallery(self):
        custom_gallery = '{"serviceUrl":"https://gallery.example.invalid"}'
        gallery, _ = self._run_entrypoint(custom_gallery)
        self.assertEqual(gallery, custom_gallery)

    def test_product_branding_preserves_application_name(self):
        source = APPLY_PRODUCT.read_text(encoding="utf-8")
        self.assertNotIn(".applicationName=", source)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = pathlib.Path(tmp)
            product = tmp_path / "product.json"
            pages = tmp_path / "pages"
            media = tmp_path / "media"
            pages.mkdir()
            media.mkdir()
            product.write_text(
                json.dumps(
                    {
                        "nameShort": "Code Server",
                        "nameLong": "Code Server",
                        "applicationName": "code-server",
                        "win32NameLong": "Code Server",
                        "darwinNameLong": "Code Server",
                    }
                ),
                encoding="utf-8",
            )
            env = os.environ.copy()
            env.update(
                {
                    "PRODUCT_JSON": str(product),
                    "PAGES_DIR": str(pages),
                    "MEDIA_DIR": str(media),
                    "LOGIN_SRC": str(tmp_path / "missing-login"),
                    "BRIDGE_SRC": str(tmp_path / "missing-bridge.js"),
                    "WORKBENCH_HTML": str(tmp_path / "missing-workbench.html"),
                    "IDEA_APP_NAME": "EasyAIoT",
                    "IDEA_APP_LONG": "EasyAIoT Workspace",
                }
            )
            subprocess.run(["bash", str(APPLY_PRODUCT)], env=env, check=True)
            branded = json.loads(product.read_text(encoding="utf-8"))
            self.assertEqual(branded["nameShort"], "EasyAIoT")
            self.assertEqual(branded["nameLong"], "EasyAIoT Workspace")
            self.assertEqual(branded["applicationName"], "code-server")


if __name__ == "__main__":
    unittest.main()
