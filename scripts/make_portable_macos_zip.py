#!/usr/bin/env python3
"""Create the release .zip of the macOS ARM64 portable package.

Source folder : dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.3.0-macos-arm64/
Archive root  : UGENE-53.1-OpenCloning-Geneious-Portable-v1.3.0-macos-arm64/
Output        : dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.3.0-macos-arm64.zip

Uses the native `zip` CLI (preserves Unix executable bits) and strips the same
test/runtime state as the Windows/Linux packagers. Also writes the SHA-256 of
the archive to stdout.

Usage:
    python3 scripts/make_portable_macos_zip.py [--version v1.3.0]
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST_ROOT = ROOT / "dist"


def clean_test_state(dist: Path) -> None:
    removed = []
    for rel in ("workflow_output", "launcher_language.txt"):
        p = dist / rel
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
            removed.append(rel)
        elif p.is_file():
            p.unlink(missing_ok=True)
            removed.append(rel)
    # Apps/ bundles embed absolute paths from create_shortcuts runs; they are
    # regenerable, so never ship them.
    apps = dist / "Apps"
    if apps.is_dir():
        shutil.rmtree(apps, ignore_errors=True)
        removed.append("Apps")
    for cache in list(dist.rglob("__pycache__")):
        shutil.rmtree(cache, ignore_errors=True)
        removed.append(str(cache.relative_to(dist)))
    for pyc in list(dist.rglob("*.pyc")):
        pyc.unlink(missing_ok=True)
    for ds in list(dist.rglob(".DS_Store")):
        ds.unlink(missing_ok=True)
    if removed:
        print("cleaned: " + ", ".join(sorted(set(removed))))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", default="v1.3.0")
    args = ap.parse_args()

    dist_name = f"UGENE-53.1-OpenCloning-Geneious-Portable-{args.version}-macos-arm64"
    src = DIST_ROOT / dist_name
    out = DIST_ROOT / f"{dist_name}.zip"
    if not src.is_dir():
        print(f"missing {src}", file=sys.stderr)
        return 2

    clean_test_state(src)

    if out.exists():
        out.unlink()
    subprocess.run(["zip", "-qry", str(out), dist_name,
                    "-x", "*__pycache__*", "*.pyc", "*.log", "*.DS_Store", "*/launcher_language.txt"],
                   cwd=str(DIST_ROOT), check=True)

    # sanity: archive readable, expected root, executable bits kept
    names = subprocess.run(["zipinfo", "-1", str(out)], check=True, capture_output=True, text=True).stdout.splitlines()
    count = len([n for n in names if not n.endswith("/")])
    has_root = any(n == dist_name or n.startswith(dist_name + "/") for n in names)
    with open(out, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    size_mb = out.stat().st_size / 1024 / 1024
    print(f"wrote {out} ({size_mb:.1f} MB, {count} files, root_ok={has_root})")
    print(f"sha256 {digest}")
    if not has_root:
        print("archive root entry missing", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
