# SPDX-FileCopyrightText: Copyright The zephyr_hc32f4a0 Contributors
# SPDX-License-Identifier: Apache-2.0
"""Check downstream edits against real temporary Git indexes and working trees."""

from contextlib import redirect_stdout
import importlib.util
from io import StringIO
from pathlib import Path
import subprocess
import tempfile
import unittest


source = Path(__file__).resolve().parents[2] / "scripts/check_project_diff.py"
spec = importlib.util.spec_from_file_location("hc32_diff_check", source)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class ProjectDiffTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="hc32-diff-")
        self.addCleanup(self.temporary.cleanup)
        self.repo = Path(self.temporary.name).resolve()
        self.git("init", "--quiet")
        self.git("config", "core.autocrlf", "false")
        self.git("config", "core.hooksPath", "no-hooks")
        self.git("config", "user.name", "Diff Fixture")
        self.git("config", "user.email", "diff@example.invalid")
        self.git("config", "core.whitespace", "blank-at-eol,blank-at-eof,space-before-tab")
        self.write("seed.txt", "initial\n")
        self.git("add", "--", "seed.txt")
        self.git("commit", "--quiet", "-m", "initial fixture")

    def git(self, *args):
        result = subprocess.run(
            ["git", "-C", str(self.repo), *args], check=True,
            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            encoding="utf-8", errors="replace",
        )
        return result.stdout

    def write(self, relative, content):
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")

    def check(self):
        output = StringIO()
        with redirect_stdout(output):
            result = checker.check_repository(self.repo)
        return result, output.getvalue()

    def test_clean_changes_pass(self):
        self.write("seed.txt", "clean staged\n")
        self.git("add", "--", "seed.txt")
        self.write("seed.txt", "clean staged\nclean unstaged\n")
        self.assertEqual(self.check()[0], 0)

    def test_new_local_file_is_checked(self):
        self.write("local.c", "new local code  \n")
        self.git("add", "--", "local.c")
        result, output = self.check()
        self.assertEqual(result, 1)
        self.assertIn("local.c", output)

    def test_unstaged_fix_does_not_hide_staged_error(self):
        self.write("seed.txt", "invalid staged line  \n")
        self.git("add", "--", "seed.txt")
        self.write("seed.txt", "valid working tree\n")
        result, output = self.check()
        self.assertEqual(result, 1)
        self.assertIn("seed.txt", output)

    def test_unstaged_edit_to_head_file_is_checked(self):
        self.write("seed.txt", "modified unstaged  \n")
        result, output = self.check()
        self.assertEqual(result, 1)
        self.assertIn("seed.txt", output)

    def test_file_with_brackets_is_checked(self):
        self.write("local[1].c", "local code  \n")
        self.git("add", "--", "local[1].c")
        result, output = self.check()
        self.assertEqual(result, 1)
        self.assertIn("local[1].c", output)

    def test_both_diff_views_are_reported(self):
        self.write("staged.c", "bad staged whitespace  \n")
        self.git("add", "--", "staged.c")
        self.write("seed.txt", "bad unstaged whitespace  \n")
        result, output = self.check()
        self.assertEqual(result, 1)
        self.assertIn("staged.c", output)
        self.assertIn("seed.txt", output)

    def test_rejects_subdirectory(self):
        nested = self.repo / "nested"
        nested.mkdir()
        with self.assertRaisesRegex(RuntimeError, "enclosing repository"):
            checker.check_repository(nested)


if __name__ == "__main__":
    unittest.main()
