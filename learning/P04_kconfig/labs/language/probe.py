# SPDX-License-Identifier: Apache-2.0
"""Inspect one standalone Kconfig tree. Run from the language lab root."""

import argparse
import sys
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zephyr", type=Path)
    parser.add_argument("root")
    parser.add_argument("fragments", nargs="*")
    parser.add_argument("--explain", metavar="SYMBOL")
    args = parser.parse_args()
    scripts = args.zephyr.resolve() / "scripts" / "kconfig"
    if not (scripts / "kconfiglib.py").is_file():
        parser.error("Expected a Zephyr tree containing scripts/kconfig/kconfiglib.py")
    sys.path.insert(0, str(scripts))
    import kconfiglib as k

    tree = k.Kconfig(args.root)
    tree.warn_assign_undef = True
    for index, path in enumerate(args.fragments):
        tree.load_config(path, replace=(index == 0))

    def value(x):
        return k.TRI_TO_STR[x] if isinstance(x, int) else repr(x)

    print("files:", " -> ".join(tree.kconfig_filenames))
    for sym in tree.unique_defined_syms:
        print(f"{sym.name}: requested={value(sym.user_value)} "
              f"visible={k.TRI_TO_STR[sym.visibility]} effective={sym.str_value!r}")
    for choice in tree.unique_choices:
        chosen = choice.selection.name if choice.selection else "-"
        print(f"choice {choice.name}: {chosen}")

    if args.explain:
        if args.explain not in tree.syms:
            parser.error("Supply a defined symbol name without CONFIG_")
        sym = tree.syms[args.explain]
        for node in sym.nodes:
            print(f"defined at {node.filename}:{node.linenr}")
        for label, expr in (("depends", sym.direct_dep), ("select", sym.rev_dep),
                            ("imply", sym.weak_rev_dep)):
            print(f"{label}: {k.expr_str(expr)} => {k.TRI_TO_STR[k.expr_value(expr)]}")
        for default, condition, *_ in sym.defaults:
            print(f"default {k.expr_str(default)} if {k.expr_str(condition)}")
        print("assignable:", [k.TRI_TO_STR[x] for x in sym.assignable])


if __name__ == "__main__":
    main()
