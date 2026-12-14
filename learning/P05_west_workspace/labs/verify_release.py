# SPDX-License-Identifier: Apache-2.0
"""P013 辅助程序，核对工作区当前的发布组合。"""

from pathlib import Path
import subprocess
import sys

from west.manifest import Manifest


# 从当前目录定位 .west/config，按 manifest.path 和 manifest.file 读取清单。
manifest = Manifest.from_file()
if Path(manifest.topdir).resolve() != Path.cwd().resolve():
    raise SystemExit("Run from the experiment workspace")

# 项目名对应约定的工作区相对路径和标签。第 0 项是清单仓库。
expected = {
    "app": ("app", "v1.0"),
    "arithmetic": ("libs/arithmetic", "v2.0"),
    "checklist": ("tools/checklist", "v2.0"),
}
active = {p.name: p for p in manifest.projects[1:] if manifest.is_active(p)}
if set(active) != set(expected):
    missing = sorted(expected.keys() - active.keys())
    extra = sorted(active.keys() - expected.keys())
    raise SystemExit(f"Active projects differ: missing={missing}, extra={extra}")

# 先核对声明，再查询本地仓库。不要让一次自动同步覆盖故障现场。
for name, (path, tag) in expected.items():
    project = active[name]
    if (project.path, project.revision) != (path, tag):
        raise SystemExit(f"Unexpected declaration: {name} {project.path} {project.revision}")
    if not project.is_cloned():
        raise SystemExit(f"Missing checkout: {name} at {path}")
    try:
        head = project.sha("HEAD")
        baseline = project.sha("manifest-rev")
        wanted = project.sha(f"refs/tags/{tag}")
    except subprocess.CalledProcessError as error:
        raise SystemExit(f"Cannot resolve revision: {name} {error.cmd[-1]}") from error
    if not head == baseline == wanted:
        raise SystemExit(f"Version mismatch: {name} HEAD={head} manifest-rev={baseline} {tag}={wanted}")

# 使用当前解释器执行业务程序，再检查第二版检查表的内容。
output = subprocess.check_output([sys.executable, "-B", "app/main.py"], text=True)
if output.strip() != "2 + 3 = 5":
    raise SystemExit(f"Unexpected application output: {output!r}")
checklist = Path("tools/checklist/README.md").read_text(encoding="utf-8")
if "Recreate dependencies in a fresh workspace." not in checklist:
    raise SystemExit("Missing release check")
print("PASS: active projects, declared versions, Git commits, application and checklist")
