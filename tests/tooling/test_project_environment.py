# SPDX-License-Identifier: Apache-2.0
"""Verify per-checkout environment selection and safe west configuration."""
import configparser
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import sys
import unittest
from unittest.mock import patch
from west.manifest import Manifest

ROOT = Path(__file__).resolve().parents[2]


sys.path.insert(0, str(ROOT / "scripts"))


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


envtool = load("project_env")
westtool = load("configure_west")


class ProjectEnvironmentTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="project-env-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve() / "checkout"
        self.root.mkdir()
        self.sdk = self.root / "sdk"
        self.sdk.mkdir()
        (self.sdk / "sdk_version").write_text("1.0.1")
        (self.root / ".local").mkdir()
        (self.root / ".local/environment.json").write_text(json.dumps({"sdk_root": str(self.sdk)}))
        (self.root / "dependencies.lock.json").write_text(json.dumps({
            "zephyr": {"source_path": "zephyr"},
            "sdk": {"version": "1.0.1"},
            "cmsis_6": {"source_path": "modules/hal/cmsis_6"},
            "hal_xhsc": {"source_path": "modules/hal/xhsc"},
        }))
        self.zephyr = self.root / "zephyr"
        for marker in ("VERSION", "CMakeLists.txt", "Kconfig", "scripts/twister"):
            path = self.zephyr / marker
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        for folder, name in (("cmsis_6", "cmsis_6"), ("xhsc", "hal_xhsc")):
            folder = self.root / "modules/hal" / folder / "zephyr"
            folder.mkdir(parents=True)
            (folder / "module.yml").write_text(f"name: {name}\n")
        python = envtool.python_path(self.root)
        python.parent.mkdir(parents=True)
        python.touch()

    def test_foreign_venv_and_module_variables_do_not_redirect_checkout(self):
        with patch.object(envtool, "windows_paths", return_value=[]):
            env = envtool.environment(self.root, {"VIRTUAL_ENV": "foreign",
                "PYTHONPATH": "foreign", "EXTRA_ZEPHYR_MODULES": "foreign", "PATH": ""})
        self.assertEqual(env["VIRTUAL_ENV"], str(self.root / ".venv"))
        self.assertEqual(Path(env["ZEPHYR_BASE"]), self.zephyr)
        self.assertNotIn("PYTHONPATH", env)
        self.assertNotIn("EXTRA_ZEPHYR_MODULES", env)
        self.assertTrue(env["PATH"].startswith(str(envtool.python_path(self.root).parent)))

    def test_no_shared_environment_fallback(self):
        envtool.python_path(self.root).unlink()
        with self.assertRaisesRegex(RuntimeError, ".venv"):
            envtool.environment(self.root, {"VIRTUAL_ENV": "shared"})

    def test_bootstrap_host_tools_precede_old_system_tools(self):
        selected = str(self.root / "selected-tools")
        old = str(self.root / "old-tools")
        (self.root / ".local/environment.json").write_text(json.dumps({
            "sdk_root": str(self.sdk), "host_paths": [selected]}))
        with patch.object(envtool, "windows_paths", return_value=[old]):
            env = envtool.environment(self.root, {"PATH": old})
        paths = env["PATH"].split(os.pathsep)
        self.assertLess(paths.index(selected), paths.index(old))
        self.assertEqual(paths[0], str(envtool.python_path(self.root).parent))

    def test_invalid_host_paths_are_rejected(self):
        (self.root / ".local/environment.json").write_text(json.dumps({
            "sdk_root": str(self.sdk), "host_paths": "not-a-list"}))
        with self.assertRaisesRegex(RuntimeError, "host_paths"):
            envtool.environment(self.root, {})

    def test_wrong_sdk_version_fails(self):
        (self.sdk / "sdk_version").write_text("wrong")
        with self.assertRaisesRegex(RuntimeError, "SDK"):
            envtool.environment(self.root, {})

    def test_west_configuration_is_relative_and_idempotent(self):
        (self.root / "hc32").mkdir()
        (self.root / "hc32/west.yml").write_text("manifest: {}")
        westtool.configure(self.root)
        config = self.root / ".west/config"
        original = config.read_bytes()
        westtool.configure(self.root)
        self.assertEqual(config.read_bytes(), original)
        parsed = configparser.ConfigParser()
        parsed.read(config)
        self.assertEqual(parsed["manifest"]["path"], "hc32")
        self.assertEqual(parsed["zephyr"]["base"], "zephyr")
        self.assertEqual(parsed["manifest"]["file"], "west.yml")

    def test_foreign_west_configuration_is_not_overwritten(self):
        (self.root / "hc32").mkdir()
        (self.root / "hc32/west.yml").write_text("manifest: {}")
        (self.root / ".west").mkdir()
        config = self.root / ".west/config"
        config.write_text("[manifest]\npath=other\nfile=west.yml\n")
        before = config.read_bytes()
        with self.assertRaisesRegex(RuntimeError, "another layout"):
            westtool.configure(self.root)
        self.assertEqual(config.read_bytes(), before)

    def test_west_finds_the_port_and_pinned_dependencies_in_the_checkout(self):
        (self.root / "hc32").mkdir()
        (self.root / "hc32/west.yml").write_bytes((ROOT / "hc32/west.yml").read_bytes())
        westtool.configure(self.root)
        manifest = Manifest.from_topdir(self.root)
        self.assertEqual(Path(manifest.repo_abspath), self.root / "hc32")
        lock = json.loads((ROOT / "dependencies.lock.json").read_text(encoding="utf-8"))
        for project in manifest.projects[1:]:
            self.assertEqual(Path(project.abspath), self.root / lock[project.name]["source_path"])
            self.assertEqual(project.revision, lock[project.name]["revision"])

    def test_nested_workspace_leaves_parent_configuration_intact(self):
        (self.root / "hc32").mkdir()
        (self.root / "hc32/west.yml").write_text("manifest: {}")
        (self.root / ".git").mkdir()
        parent_config = self.root.parent / ".west/config"
        parent_config.parent.mkdir()
        parent_config.write_text("[manifest]\npath=some-other-repository\n")
        before = parent_config.read_bytes()
        westtool.configure(self.root)
        self.assertTrue((self.root / ".west/config").is_file())
        self.assertEqual(parent_config.read_bytes(), before)
