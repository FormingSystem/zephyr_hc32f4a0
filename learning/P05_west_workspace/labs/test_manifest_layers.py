# SPDX-License-Identifier: Apache-2.0
"""Run the P05 import experiment from a fresh, disposable workspace."""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import yaml


LABS = Path(__file__).resolve().parent


class ImportTest(unittest.TestCase):
    def command(self, *args, cwd=None, succeeds=True):
        result = subprocess.run(
            [sys.executable, *args], cwd=cwd or self.workspace, env=self.env,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8",
            timeout=60,
        )
        self.assertEqual(result.returncode == 0, succeeds, result.stdout + result.stderr)
        return result.stdout.strip() if succeeds else result.stderr.strip()

    def summary(self, layer, *names, succeeds=True):
        return self.command(LABS / "show_manifest.py", "--summary", "--imports", layer,
                            *names, succeeds=succeeds).splitlines()

    def setUp(self):
        cache = LABS.parents[2] / ".cache"
        cache.mkdir(exist_ok=True)
        tmp = tempfile.TemporaryDirectory(prefix="west-imports-", dir=cache)
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.env = dict(os.environ, PYTHONUTF8="1", TMP=tmp.name, TEMP=tmp.name,
                        WEST_CONFIG_SYSTEM=str(base / "system.ini"),
                        WEST_CONFIG_GLOBAL=str(base / "global.ini"),
                        GIT_CONFIG_GLOBAL=str(base / "gitconfig"))
        for key in ("ZEPHYR_BASE", "WEST_CONFIG_LOCAL"):
            self.env.pop(key, None)
        self.command(LABS / "prepare.py", cwd=base)
        self.workspace = base / "west-lab" / "combined"
        # Run init from outside any enclosing workspace, using the absolute local path.
        self.command("-m", "west", "init", "-l", self.workspace / "product",
                     cwd=self.workspace.anchor)

    def test_project_import_before_and_after_update(self):
        self.assertEqual(self.summary("top", "bus", "catalog"),
                         ["bus v1 libs/bus", "catalog v1 deps/catalog"])
        self.assertEqual(self.summary("self", "bus", "catalog"),
                         ["bus v2 pinned/bus", "catalog v1 deps/catalog"])
        self.assertIn("catalog", " ".join(self.summary("all", succeeds=False)))
        self.assertFalse((self.workspace / "deps").exists())

        self.command("-m", "west", "update")
        projects = self.summary("all")
        self.assertEqual(projects, ["manifest HEAD product", "bus v2 pinned/bus",
                                   "catalog v1 deps/catalog", "codec v1 deps/audio/codec"])
        query = self.command("-m", "west", "list", "--all", "-f", "{name} {revision} {path}")
        self.assertEqual(query.splitlines(), projects)
        self.assertIn("bench", " ".join(self.summary("all", "bench", succeeds=False)))

        # Even a different file in the catalog worktree does not change the Git input.
        (self.workspace / "deps/catalog/west.yml").write_text("manifest: {}\n", encoding="utf-8")
        self.assertEqual(self.summary("all"), projects)

        path = self.workspace / "product/west.yml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        manifest = data["manifest"]
        del manifest["self"]
        path.write_text(yaml.safe_dump(data), encoding="utf-8")
        self.assertEqual(self.summary("all", "bus"), ["bus v1 libs/bus"])
        manifest["projects"].pop(0)
        path.write_text(yaml.safe_dump(data), encoding="utf-8")
        self.assertEqual(self.summary("all", "bus"), ["bus v1 deps/upstream/bus"])

        rule = manifest["projects"][0]["import"]
        del rule["name-allowlist"]
        for pattern, keep in (("audio/*", True), ("deps/audio/*", True), ("other/audio/*", False)):
            with self.subTest(pattern=pattern):
                rule["path-allowlist"] = pattern
                path.write_text(yaml.safe_dump(data), encoding="utf-8")
                rows = self.summary("all")
                self.assertEqual("codec v1 deps/audio/codec" in rows, keep)
                self.assertFalse(any(row.startswith("bus ") for row in rows))


if __name__ == "__main__":
    unittest.main()
