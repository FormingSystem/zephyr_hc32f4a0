# SPDX-License-Identifier: Apache-2.0
"""Read the current workspace without updating projects or loading extensions."""

import argparse
import subprocess
from pathlib import Path

import yaml
from west.manifest import Manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help="project names, including manifest")
    args = parser.parse_args()

    m = Manifest.from_file()
    source = yaml.safe_load(Path(m.abspath).read_text(encoding="utf-8"))["manifest"]
    print("top-level YAML only:")
    print(yaml.safe_dump(source, allow_unicode=True, sort_keys=False).rstrip())
    print("Manifest:")
    for key in ("topdir", "relative_path", "repo_path", "yaml_path",
                "group_filter", "has_imports", "userdata"):
        print(f"  m.{key} = {getattr(m, key)!r}")

    projects = m.get_projects(args.names, allow_paths=False) if args.names else m.projects
    for p in projects:
        print(f"{type(p).__name__} {p.name}:")
        keys = ["name", "path", "abspath", "west_commands", "userdata"]
        if p is not m.projects[0]:
            keys += ["description", "url", "remote_name", "revision",
                     "groups", "clone_depth", "submodules"]
        for key in keys:
            print(f"  p.{key} = {getattr(p, key)!r}")
        if p is m.projects[0]:
            continue
        print(f"  m.is_active(p) = {m.is_active(p)}")
        print(f"  p.is_cloned() = {p.is_cloned()}")
        if p.is_cloned():
            for ref in ("manifest-rev", "HEAD"):
                try:
                    print(f"  p.sha({ref!r}) = {p.sha(ref)}")
                except subprocess.CalledProcessError:
                    print(f"  {ref} is unavailable")


if __name__ == "__main__":
    main()
