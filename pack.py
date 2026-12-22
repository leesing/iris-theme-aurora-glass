#!/usr/bin/env python3
"""Build and pack this plugin into dist/<id>-v<version>.irisplugin plus dist/SHA256SUMS, and the same files unpacked in dist/dev/ for Iris developer mode (hot reload).

python3 pack.py                          # pack
python3 pack.py --release-tag v0.1.0     # CI: also check the tag and the plugin id

Only needs Python 3.9+. This is a declarative theme, so there is no Wasm build step.
The archive is byte-for-byte reproducible: same inputs, same SHA-256.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MANIFEST_LIMIT = 64 * 1024
EXPANDED_LIMIT = 64 * 1024 * 1024
ZIP_EPOCH = (1980, 1, 1, 0, 0, 0)
TEMPLATE_ID_PREFIX = "yourname."


def fail(msg: str) -> None:
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--release-tag", help="fail unless this tag is v<version> and the id was renamed")
    args = ap.parse_args()

    raw = (ROOT / "plugin.json").read_bytes()
    if len(raw) > MANIFEST_LIMIT:
        fail("plugin.json is larger than 64 KiB")
    manifest = json.loads(raw)
    pid, version = manifest["id"], manifest["version"]
    if pid.lower().startswith("iris."):
        fail("`iris.*` ids are reserved for official plugins")
    if args.release_tag is not None:
        if args.release_tag != f"v{version}":
            fail(f"tag {args.release_tag} does not match plugin.json version {version}")
        if pid.startswith(TEMPLATE_ID_PREFIX):
            fail(f"rename the template id `{pid}` in plugin.json before releasing")

    parts = {
        "plugin.json": (
            json.dumps(manifest, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"
        ).encode("utf-8")
    }
    if manifest.get("entry") is not None:
        fail('declarative themes must have `entry: null` in plugin.json')

    assets = ROOT / "assets"
    if assets.is_dir():
        for p in sorted(assets.rglob("*")):
            if p.is_symlink():
                fail(f"{p} is a symlink")
            if p.is_file():
                parts[p.relative_to(ROOT).as_posix()] = p.read_bytes()
    if sum(len(b) for b in parts.values()) > EXPANDED_LIMIT:
        fail("package contents exceed 64 MiB")

    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    name = f"{pid}-v{version}.irisplugin"
    archive = out / name
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_STORED) as zf:
        for entry, data in sorted(parts.items()):
            info = zipfile.ZipInfo(entry, ZIP_EPOCH)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            zf.writestr(info, data)

    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    (out / "SHA256SUMS").write_bytes(f"{digest} {name}\n".encode())
    print(f"{archive.relative_to(ROOT)} sha256 {digest}")

    dev = out / "dev"
    shutil.rmtree(dev, ignore_errors=True)
    for entry, data in parts.items():
        target = dev / entry
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
    print(f"{dev.relative_to(ROOT)}/ (Iris developer mode folder)")


if __name__ == "__main__":
    main()
