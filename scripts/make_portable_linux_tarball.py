#!/usr/bin/env python3
"""Create the release .tar.gz of the Linux portable package.

Source folder : dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64/
Archive root  : UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64/
Output        : dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64.tar.gz

Usage:
    python3 scripts/make_portable_linux_tarball.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST_ROOT = ROOT / "dist"
DIST_NAME = "UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64"
SRC = DIST_ROOT / DIST_NAME
OUT = DIST_ROOT / f"{DIST_NAME}.tar.gz"


def main() -> int:
    if not SRC.is_dir():
        print(f"missing {SRC}", file=sys.stderr)
        return 2
    if OUT.exists():
        OUT.unlink()
    cmd = [
        "tar", "-czf", str(OUT),
        "-C", str(DIST_ROOT),
        "--exclude=__pycache__",
        "--exclude=*.pyc",
        "--exclude=*.log",
        "--exclude=launcher_language.txt",
        DIST_NAME,
    ]
    subprocess.run(cmd, check=True)
    # sanity: archive readable and has the expected root entry
    names = subprocess.run(["tar", "-tzf", str(OUT)], check=True, capture_output=True, text=True).stdout.splitlines()
    count = len([n for n in names if not n.endswith("/")])
    has_root = any(n.startswith(DIST_NAME + "/") for n in names)
    size_mb = OUT.stat().st_size / 1024 / 1024
    print(f"wrote {OUT} ({size_mb:.1f} MB, {count} files, root_ok={has_root})")
    if not has_root:
        print("archive root entry missing", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
