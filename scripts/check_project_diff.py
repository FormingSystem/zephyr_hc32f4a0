#!/usr/bin/env python3
# SPDX-FileCopyrightText: Copyright The zephyr_hc32f4a0 Contributors
# SPDX-License-Identifier: Apache-2.0
"""Check both Git diff views of the downstream project."""

from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]


def check_repository(root):
    """Report whitespace and conflict-marker errors in staged and unstaged edits."""
    root = root.resolve()
    git = ["git", "-C", str(root)]
    top = subprocess.check_output([*git, "rev-parse", "--show-toplevel"], encoding="utf-8")
    if Path(top.strip()).resolve() != root:
        raise RuntimeError(f"Refusing to check enclosing repository: {top.strip()}")

    failed = False
    for options in (["--cached"], []):
        result = subprocess.run(
            [*git, "diff", "--no-ext-diff", "--no-renames", "--check", *options, "--"],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
        )
        if result.stdout:
            print(result.stdout, end="")
        if result.returncode:
            failed = True

    if not failed:
        print("PASS: staged and unstaged downstream diffs")
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(check_repository(ROOT))
    except (OSError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
