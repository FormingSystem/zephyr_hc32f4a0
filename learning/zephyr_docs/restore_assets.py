# SPDX-License-Identifier: Apache-2.0
"""Restore the original media and source examples used in the translation."""
import argparse
import hashlib
import json
import os
import sys
from http.client import HTTPException
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote
from urllib.request import urlopen
from zipfile import BadZipFile, ZipFile, ZIP_DEFLATED

DOCS = Path(__file__).resolve().parent
MANIFEST = DOCS / "upstream-assets.json"


def load_assets():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    revision = manifest["revision"]
    assets = {}
    for name, (source, digest) in manifest["assets"].items():
        url = f"https://raw.githubusercontent.com/zephyrproject-rtos/zephyr/{revision}/{quote(source)}"
        assets[name] = (source, url, digest)
    for name, (url, digest) in manifest["published_assets"].items():
        assets[name] = (None, url, digest)
    return assets


def verified(data, name, sha256):
    if hashlib.sha256(data).hexdigest() == sha256:
        return data
    # Git for Windows may check out the two original HTML examples with CRLF.
    if name.endswith("/index.original.html"):
        normalized = data.replace(b"\r\n", b"\n")
        if hashlib.sha256(normalized).hexdigest() == sha256:
            return normalized
    raise ValueError("SHA-256 与来源记录不符")


def restore_one(item, args):
    name, (source, url, digest) = item
    destination = DOCS / name
    try:
        if destination.exists():
            verified(destination.read_bytes(), name, digest)
            return None
        if args.check:
            raise FileNotFoundError("缺少文件")
        if args.bundle:
            with ZipFile(args.bundle) as archive:
                data = archive.read(name)
        elif args.source:
            if not source:
                raise FileNotFoundError("官方发布页的附件，请使用离线包或联网恢复")
            data = (args.source / source).read_bytes()
        elif url:
            with urlopen(url, timeout=30) as response:
                data = response.read()
            if name.endswith("display-animations.original.html"):
                # This published attachment is a contiguous fragment of the HTML page.
                record = json.loads((DOCS / "official-animations.json").read_text(encoding="utf-8"))["sources"][0]
                start = data.find(b"<style>\n  .zephyr-display-sample {")
                if start < 0:
                    raise ValueError("官网动画片段已变化，请从离线包恢复")
                data = data[start:start + record["bytes"]]
        data = verified(data, name, digest)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as tmp:
            temp_path = Path(tmp.name)
            try:
                tmp.write(data)
            except BaseException:
                tmp.close()
                temp_path.unlink(missing_ok=True)
                raise
        try:
            os.replace(temp_path, destination)
        finally:
            temp_path.unlink(missing_ok=True)
    except (OSError, ValueError, KeyError, BadZipFile, HTTPException) as exc:
        return f"{name}  {exc}"
    return None


def make_bundle(assets, destination):
    # Reserve the output name exclusively, including on removable FAT/exFAT media.
    with destination.open("xb") as output:
        try:
            with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=1) as archive:
                for name, (_, _, digest) in assets.items():
                    data = verified((DOCS / name).read_bytes(), name, digest)
                    archive.writestr(name, data)
        except BaseException:
            output.close()
            destination.unlink(missing_ok=True)
            raise


def main():
    parser = argparse.ArgumentParser(description="恢复译文所引用的原版附件并逐件核对 SHA-256")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--check", action="store_true", help="只核对当前目录的原版附件")
    modes.add_argument("--source", type=Path, help="从指定的离线 Zephyr 源码树恢复可用原件")
    modes.add_argument("--bundle", type=Path, help="从已有离线包恢复全部原版附件")
    modes.add_argument("--pack", type=Path, help="将当前齐全且通过校验的附件导出为新的 ZIP 包")
    args = parser.parse_args()
    assets = load_assets()
    if args.pack:
        try:
            make_bundle(assets, args.pack.resolve())
        except (OSError, ValueError) as error:
            sys.exit(f"导出失败：{error}")
    else:
        with ThreadPoolExecutor(max_workers=6) as pool:
            failures = [msg for msg in pool.map(lambda item: restore_one(item, args), assets.items()) if msg]
        if failures:
            sys.exit(f"尚有 {len(failures)} 项未通过：\n" + "\n".join(failures))
    print(f"已核对 {len(assets)} 项原版附件。")


if __name__ == "__main__":
    main()
