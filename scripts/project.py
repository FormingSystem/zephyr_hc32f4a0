#!/usr/bin/env python3
# SPDX-FileCopyrightText: Copyright The zephyr_hc32f4a0 Contributors
# SPDX-License-Identifier: Apache-2.0
"""Build HC32 firmware using the downstream port and its locked dependencies."""

import argparse
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from source_layout import configure_sources, source_modules


ROOT = Path(__file__).resolve().parents[1]
LOCK = json.loads((ROOT / "dependencies.lock.json").read_text(encoding="utf-8"))
HC32_BOARD = "uyup_rpi_a/hc32f4a0pitb"
SIMULATION_BOARD = "mps2/an386"


def run(args, *, env=None, capture=False):
    print("+ " + " ".join(map(str, args)), flush=True)
    return subprocess.run(
        list(map(str, args)), cwd=ROOT, env=env, check=True,
        stdout=subprocess.PIPE if capture else None,
        stderr=subprocess.STDOUT,
        encoding="utf-8", errors="replace",
    )


def environment():
    env = os.environ.copy()
    configure_sources(ROOT, env)
    sdk = Path(env.get("ZEPHYR_SDK_INSTALL_DIR") or
               ROOT.parent / f"zephyr-sdk-{LOCK['sdk']['version']}")
    if not (sdk / "sdk_version").is_file():
        raise RuntimeError("Set ZEPHYR_SDK_INSTALL_DIR to the prepared Zephyr SDK")
    env["ZEPHYR_SDK_INSTALL_DIR"] = sdk.resolve().as_posix()
    env["ZEPHYR_TOOLCHAIN_VARIANT"] = "zephyr"
    env["PYTHONUTF8"] = "1"
    return env


def build_path(name):
    output_root = (ROOT / "build").resolve()
    path = (output_root / name).resolve()
    if (not output_root.is_relative_to(ROOT.resolve()) or
            not path.is_relative_to(output_root) or path == output_root):
        raise RuntimeError("Build output resolves outside this repository's build directory")
    return path


def doctor():
    env = environment()
    if sys.version_info < (3, 12):
        raise RuntimeError("Python 3.12 or newer is required")
    if importlib.metadata.version("pyocd") != LOCK["pyocd"]:
        raise RuntimeError("pyOCD differs from dependencies.lock.json")
    for name in ("git", "cmake", "ninja", "dtc", "gperf"):
        path = shutil.which(name)
        if path is None:
            raise RuntimeError(f"Missing host command: {name}; activate the project environment")
        print(f"{name}: {path}")
    base = Path(env["ZEPHYR_BASE"])
    modules = source_modules(ROOT, env)
    version_fields = dict(
        line.split("=", 1) for line in (base / "VERSION").read_text().splitlines()
        if "=" in line
    )
    version_fields = {key.strip(): value.strip() for key, value in version_fields.items()}
    version = ".".join(version_fields[key]
                       for key in ("VERSION_MAJOR", "VERSION_MINOR", "PATCHLEVEL"))
    if version != LOCK["zephyr"]["version"]:
        raise RuntimeError("Zephyr VERSION differs from dependencies.lock.json")
    required_sources = (
        base / "arch/arm/core/cortex_m/reset.S",
        base / "include/zephyr/kernel.h",
        base / "kernel/init.c",
        ROOT / "hc32/hardware/soc/xhsc/hc32f4a0/soc.yml",
        ROOT / "hc32/hardware/boards/uyup/uyup_rpi_a/board.yml",
        modules["cmsis_6"] / "CMSIS/Core/Include/core_cm4.h",
        modules["hal_xhsc"] / "hc32_ddl/hc32f4a0/soc/hc32f4a0.h",
    )
    for source in required_sources:
        if not source.is_file():
            raise RuntimeError(f"Missing required source: {source}")
    usb_hook = base / "drivers/usb/udc/udc_dwc2.h"
    if '#include "udc_dwc2_hc32f4a0.h"' not in usb_hook.read_text(encoding="utf-8"):
        raise RuntimeError("Apply patches/zephyr/0001-udc-dwc2-hc32f4a0.patch to the selected Zephyr checkout (see patches/README.md)")
    for name, path in {"zephyr": base, **modules}.items():
        if (path / ".git").exists():
            result = run(["git", "-C", path, "rev-parse", "HEAD"], capture=True)
            if result.stdout.strip() != LOCK[name]["revision"]:
                raise RuntimeError(f"{name} HEAD differs from dependencies.lock.json: {path}")
        else:
            print(f"{name}: archive at {path} (no Git revision metadata)")
    sdk_version = (Path(env["ZEPHYR_SDK_INSTALL_DIR"]) / "sdk_version").read_text().strip()
    if sdk_version != LOCK["sdk"]["version"]:
        raise RuntimeError("Zephyr SDK differs from dependencies.lock.json")
    import jsonschema
    import yaml
    schema = yaml.safe_load((base / "scripts/schemas/module-schema.yaml").read_text())
    for name, path in modules.items():
        module = yaml.safe_load((path / "zephyr/module.yml").read_text())
        jsonschema.validate(module, schema)
        print(f"Selected {name}: {path}; recorded upstream revision {LOCK[name]['revision']}")
    print(f"Zephyr {version}; recorded upstream baseline {LOCK['zephyr']['revision']}")
    run([sys.executable, "-m", "pip", "check"], env=env)
    run([sys.executable, ROOT / "debug/verify_pyocd.py"], env=env)
    print(f"PASS: downstream development repository {ROOT}")


def check():
    # Tooling checks use local source schemas and scripts without accessing hardware.
    run([sys.executable, "-m", "unittest", "discover", "-s", "tests/tooling", "-v"])
    run([sys.executable, ROOT / "debug/verify_pyocd.py"])
    run([sys.executable, ROOT / "scripts/check_project_diff.py"])
    print("PASS: project tooling and debug configuration")


def build_firmware(board, *, pristine=False):
    env = environment()
    destination = build_path("bringup" if board == HC32_BOARD else "mps2")
    configure = ["cmake", "-S", ROOT / "samples/bringup", "-B", destination,
                 "-G", "Ninja", f"-DBOARD={board}",
                 f"-DPython3_EXECUTABLE={Path(sys.executable).as_posix()}",
                 f"-DZephyr_DIR={env['ZEPHYR_BASE']}/share/zephyr-package/cmake",
                 f"-DZEPHYR_BASE={env['ZEPHYR_BASE']}",
                 f"-DZEPHYR_MODULES={env['ZEPHYR_MODULES']}",
                 "-DEXTRA_ZEPHYR_MODULES=", "-DZEPHYR_EXTRA_MODULES=",
                 "-DCMAKE_EXPORT_COMPILE_COMMANDS=ON"]
    if pristine:
        configure.append("--fresh")
    run(configure, env=env)
    run(["cmake", "--build", destination], env=env)
    if board == HC32_BOARD:
        run([sys.executable, ROOT / "scripts/verify_hc32_image.py",
             "--build-dir", destination], env=env)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("doctor", help="Check installed tools and complete project sources")
    subparsers.add_parser("check", help="Test repository tools and offline debug configuration")
    build = subparsers.add_parser("build", help="Build the HC32 bring-up sample")
    build.add_argument("--board", default=HC32_BOARD, choices=[HC32_BOARD, SIMULATION_BOARD])
    build.add_argument("--pristine", action="store_true")
    test = subparsers.add_parser("test", help="Run the bring-up simulation using Twister")
    test.add_argument("--board", default=SIMULATION_BOARD, choices=[SIMULATION_BOARD])
    debug = subparsers.add_parser("debug", help="Start pyOCD GDB server on a connected HC32 board")
    debug.add_argument("--probe", help="Select a probe by unique ID")
    debug.add_argument("--frequency", type=int, default=10000000)
    args = parser.parse_args(argv)
    if args.command == "doctor":
        doctor()
    elif args.command == "check":
        check()
    elif args.command == "build":
        build_firmware(args.board, pristine=args.pristine)
    elif args.command == "test":
        env = environment()
        run([sys.executable, Path(env["ZEPHYR_BASE"]) / "scripts/twister", "-p", args.board,
             "-T", ROOT / "samples/bringup", "--outdir", build_path("twister"),
             "--inline-logs", "--short-build-path",
             "-x", f"ZEPHYR_MODULES={env['ZEPHYR_MODULES']}"], env=env)
    else:
        command = [sys.executable, "-m", "pyocd", "gdbserver", "--project", ROOT,
                   "--config", ROOT / "debug/pyocd.yaml", "-f", str(args.frequency)]
        if args.probe:
            command.extend(["--uid", args.probe])
        run(command)


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, subprocess.CalledProcessError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
