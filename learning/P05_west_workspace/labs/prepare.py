# SPDX-License-Identifier: Apache-2.0
"""Create local Git fixtures for the west manifest lessons. No west commands run here."""

from pathlib import Path
import subprocess


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.strip() + "\n", encoding="utf-8")


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True)


def commit(repo, label):
    git(repo, "add", "--", ".")
    git(repo, "-c", "user.name=Manifest Lab", "-c", "user.email=lab@example.invalid",
        "-c", "commit.gpgSign=false", "commit", "-q", "-m", label)


def seed(repo, files):
    repo.mkdir(parents=True)
    git(repo, "init", "-q")
    for name, text in files.items():
        write(repo / name, text)
    commit(repo, "v1")
    git(repo, "-c", "tag.gpgSign=false", "tag", "v1")


def main():
    base = Path.cwd() / "west-lab"
    if base.exists():
        raise SystemExit("west-lab already exists. Choose another empty directory.")
    base.mkdir()
    sources = base / "sources"
    url = sources.as_uri()
    for name in ("BusCore", "trace", "codec", "bench"):
        seed(sources / name, {"version.txt": f"{name} v1"})
    bus = sources / "BusCore"
    write(bus / "version.txt", "BusCore v2")
    commit(bus, "v2")
    git(bus, "-c", "tag.gpgSign=false", "tag", "v2")

    common = f"""manifest:
  version: "1.2"
  remotes:
    - name: local
      url-base: "{url}"
  defaults:
    remote: local
    revision: v1"""
    basic = common + """
  group-filter: [-debug]
  projects:
    - name: bus
      repo-path: BusCore
      path: libs/bus
    - name: trace
      groups: [debug]"""
    seed(base / "basic/product", {"west.yml": basic})

    catalog = common + """
  projects:
    - name: bus
      repo-path: BusCore
      path: upstream/bus
    - name: codec
      path: audio/codec
    - name: bench"""
    seed(sources / "catalog", {"west.yml": catalog})

    pins = f"""manifest:
  projects:
    - name: bus
      url: "{url}/BusCore"
      revision: v2
      path: pinned/bus"""
    combined = common + """
  self:
    import: pins.yml
  projects:
    - name: bus
      repo-path: BusCore
      path: libs/bus
    - name: catalog
      import:
        file: west.yml
        name-allowlist: [bus, codec]
        path-prefix: deps"""
    seed(base / "combined/product", {"west.yml": combined, "pins.yml": pins})
    print(f"Local sources: {url}")
    print("Choose west-lab/basic or west-lab/combined, then run west init -l product.")


if __name__ == "__main__":
    main()
