# SPDX-License-Identifier: Apache-2.0
"""Compare a workspace manifest with the Project objects built by west."""

import argparse
import subprocess
from pathlib import Path

import yaml
from west.manifest import (ImportFlag, MalformedManifest, Manifest,
                           ManifestImportFailed, ManifestVersionError)
from west.util import WestNotFound


IMPORTS = {
    "top": ImportFlag.IGNORE,
    "self": ImportFlag.IGNORE_PROJECTS,
    "all": ImportFlag.DEFAULT,
}


def show_project(m, p):
    print(f"{type(p).__name__} {p.name}:")
    keys = ["name", "path", "abspath", "west_commands", "userdata"]
    if p is not m.projects[0]:
        keys += ["description", "url", "remote_name", "revision",
                 "groups", "clone_depth", "submodules"]
    for key in keys:
        print(f"  p.{key} = {getattr(p, key)!r}")
    if p is m.projects[0]:
        return

    print(f"  m.is_active(p) = {m.is_active(p)}")
    cloned = p.is_cloned()
    print(f"  p.is_cloned() = {cloned}")
    if cloned:
        for ref in ("manifest-rev", "HEAD"):
            try:
                print(f"  p.sha({ref!r}) = {p.sha(ref)}")
            except subprocess.CalledProcessError:
                print(f"  {ref} is unavailable")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--imports", choices=IMPORTS, default="all",
                        help="top file only, include self imports, or resolve all (default)")
    parser.add_argument("--summary", action="store_true",
                        help="show only project names, revisions and paths")
    parser.add_argument("names", nargs="*", help="project names, including manifest")
    args = parser.parse_args()

    try:
        m = Manifest.from_file(import_flags=IMPORTS[args.imports])
    except ManifestImportFailed as exc:
        parser.error(f"{exc} Compare --imports top and --imports self.")
    except (MalformedManifest, ManifestVersionError, WestNotFound, FileNotFoundError) as exc:
        parser.error(str(exc))

    try:
        projects = m.get_projects(args.names, allow_paths=False)
    except ValueError as exc:
        unknown, _ = exc.args
        parser.error(f"unknown with --imports {args.imports}: {', '.join(unknown)}")

    if args.summary:
        for p in projects:
            print(p.name, p.revision, p.path)
        return

    source = yaml.safe_load(Path(m.abspath).read_text(encoding="utf-8"))["manifest"]
    print("top-level YAML only:")
    print(yaml.safe_dump(source, allow_unicode=True, sort_keys=False).rstrip())
    print(f"Manifest (--imports {args.imports}):")
    for key in ("topdir", "relative_path", "repo_path", "yaml_path",
                "group_filter", "has_imports", "userdata"):
        print(f"  m.{key} = {getattr(m, key)!r}")
    for p in projects:
        show_project(m, p)


if __name__ == "__main__":
    main()
