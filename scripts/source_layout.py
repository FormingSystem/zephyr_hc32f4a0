# SPDX-License-Identifier: Apache-2.0
"""Resolve the downstream repository, its pinned Zephyr sources and HAL modules."""

import configparser
import json
from pathlib import Path


def workspace_root(root):
    """Use sibling west projects only when this repository owns the parent manifest."""
    root = Path(root).resolve()
    if (root / ".west").is_dir():
        return root
    config = configparser.ConfigParser(interpolation=None)
    config.read(root.parent / ".west/config", encoding="utf-8")
    manifest_path = config.get("manifest", "path", fallback=None)
    if manifest_path and (root.parent / manifest_path).resolve() == root:
        return root.parent
    return root


def zephyr_base(root, env):
    lock = json.loads((root / "dependencies.lock.json").read_text(encoding="utf-8"))
    base = Path(env.get("ZEPHYR_BASE") or workspace_root(root) / lock["zephyr"]["source_path"]).resolve()
    if base == root.resolve():
        raise RuntimeError("ZEPHYR_BASE must select the upstream Zephyr checkout")
    return base


def source_modules(root, env):
    """Return the selected external modules by their Zephyr module names."""
    import yaml

    root = root.resolve()
    lock = json.loads((root / "dependencies.lock.json").read_text(encoding="utf-8"))
    explicit = env.get("ZEPHYR_MODULES")
    names = ("cmsis_6", "hal_xhsc")
    if explicit:
        paths = [Path(entry).resolve() for entry in explicit.split(";") if entry]
    else:
        workspace = workspace_root(root)
        paths = [(workspace / lock[name]["source_path"]).resolve() for name in names]
    modules = {}
    for path in paths:
        if path == root / "hc32":
            continue
        declaration = path / "zephyr/module.yml"
        if not declaration.is_file():
            raise RuntimeError(f"Missing Zephyr module declaration: {declaration}")
        name = yaml.safe_load(declaration.read_text(encoding="utf-8"))["name"]
        if name in modules or name not in names:
            raise RuntimeError(f"Unexpected or repeated module {name}: {path}")
        modules[name] = path
    missing = set(names) - modules.keys()
    if missing:
        raise RuntimeError(f"Missing required Zephyr modules: {', '.join(sorted(missing))}")
    return modules


def configure_sources(root, env):
    base = zephyr_base(root, env)
    for marker in ("VERSION", "CMakeLists.txt", "Kconfig", "scripts/twister"):
        if not (base / marker).is_file():
            raise RuntimeError(f"Missing Zephyr source: {base / marker}")
    modules = source_modules(root, env)
    env["ZEPHYR_BASE"] = base.as_posix()
    env["ZEPHYR_MODULES"] = ";".join(path.as_posix() for path in (root / "hc32", *modules.values()))
    for variable in ("EXTRA_ZEPHYR_MODULES", "ZEPHYR_EXTRA_MODULES"):
        env.pop(variable, None)
