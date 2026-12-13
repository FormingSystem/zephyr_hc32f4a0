# SPDX-License-Identifier: Apache-2.0
"""Evaluate the local Kconfig tree with Zephyr's Kconfiglib."""

import sys
from pathlib import Path

if len(sys.argv) < 2:
    raise SystemExit("python read_config.py <Zephyr source directory> [fragment ...]")

sys.path.insert(0, str(Path(sys.argv[1]).resolve() / "scripts" / "kconfig"))
import kconfiglib

tree = kconfiglib.Kconfig("Kconfig")
for index, filename in enumerate(sys.argv[2:]):
    tree.load_config(filename, replace=(index == 0))
for name in ("BUS", "SENSOR", "ACTIVE", "PERIOD", "LABEL"):
    symbol = tree.syms[name]
    print(name, symbol.str_value, "visible" if symbol.visibility else "hidden")
tree.write_config(".config")
tree.write_autoconf("autoconf.h")
