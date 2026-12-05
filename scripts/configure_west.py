# SPDX-License-Identifier: Apache-2.0
"""Select the HC32 manifest in this checkout's own west workspace."""

import configparser
from pathlib import Path

from source_layout import workspace_root

ROOT = Path(__file__).resolve().parents[1]


def configure(root=ROOT):
    root = Path(root).resolve()
    if not (root / "hc32/west.yml").is_file():
        raise RuntimeError("Missing hc32/west.yml")
    workspace = workspace_root(root)
    if workspace != root:
        print(f"Using manifest repository {root} in west workspace {workspace}")
        return
    target = root / ".west" / "config"
    config = configparser.ConfigParser()
    if target.exists():
        config.read(target, encoding="utf-8")
        if (config.get("manifest", "path", fallback=None) != "hc32"
                or config.get("manifest", "file", fallback="west.yml") != "west.yml"):
            raise RuntimeError("Existing west configuration belongs to another layout; left unchanged")
    # Match west init -l hc32, including when a parent has its own .west.
    for section in ("manifest", "zephyr"):
        if not config.has_section(section):
            config.add_section(section)
    config["manifest"]["path"] = "hc32"
    config["manifest"]["file"] = "west.yml"
    config["zephyr"]["base"] = "zephyr"
    target.parent.mkdir(exist_ok=True)
    with target.open("w", encoding="utf-8") as stream:
        config.write(stream)
    print(f"Configured {target}: manifest.path=hc32, manifest.file=west.yml")


if __name__ == "__main__":
    configure()
