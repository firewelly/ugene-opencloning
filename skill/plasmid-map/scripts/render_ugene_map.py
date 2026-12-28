#!/usr/bin/env python
"""Render a circular plasmid map with the portable UGENE 53.1 Circular View.

This is the default map renderer for the vector-design / plasmid-map skills.
It launches the bundled UGENE GUI, opens the GenBank file, configures the
Circular View settings (label font / position / rotation), and uses UGENE's
"Save circular view as image..." action. PNG/JPG/BMP/TIFF exports are
auto-cropped to the drawing bounding box.

Requirements: Windows with PowerShell 5.1 (UIAutomation) and the portable
UGENE package (UGENE/ugeneui.exe). For headless environments or linear inputs,
use draw_plasmid_map.py instead.

Usage:
    python render_ugene_map.py input.gb [-o out.png] [options]
    python render_ugene_map.py input.gb -o out.svg --rotation 315
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path


def _is_circular_genbank(path: Path) -> bool:
    try:
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            for _ in range(5):
                line = fh.readline()
                if not line:
                    break
                if line.upper().startswith("LOCUS"):
                    low = line.lower()
                    if "circular" in low:
                        return True
                    if "linear" in low:
                        return False
    except OSError:
        return False
    return True  # let UGENE decide if the LOCUS line is unusual


def _powershell() -> str:
    for name in ("powershell.exe", "powershell"):
        return name
    return "powershell.exe"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(
        description="Render a circular plasmid map using UGENE Circular View (Geneious palette).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("file", help="input circular GenBank file")
    ap.add_argument("-o", "--out", default=None, help="output image (default: <input>_ugene_map.png)")
    ap.add_argument("--format", default=None, choices=["png", "svg", "pdf", "jpg", "jpeg", "bmp", "tiff", "ps"],
                    help="output format (default: inferred from -o, else png)")
    ap.add_argument("--rotation", type=int, default=0, help="Circular View rotation in degrees (0-360, default 0)")
    ap.add_argument("--label-font", type=int, default=15, help="feature label font size (7-24, default 15)")
    ap.add_argument("--ruler-font", type=int, default=16, help="ruler label font size (7-24, default 16)")
    ap.add_argument("--title-font", type=int, default=20, help="center title font size (7-48, default 20)")
    ap.add_argument("--label-position", default="Outside",
                    choices=["Outside", "Inside", "Inside/Outside", "None"],
                    help="Circular View annotation label position (default: Outside)")
    ap.add_argument("--scale", type=float, default=2.0, help="export pixel scale vs on-screen view (default 2)")
    ap.add_argument("--width", type=int, default=0, help="explicit export width in px (overrides --scale)")
    ap.add_argument("--height", type=int, default=0, help="explicit export height in px (overrides --scale)")
    ap.add_argument("--no-crop", action="store_true", help="keep surrounding white margins in PNG-like exports")
    ap.add_argument("--keep-open", action="store_true", help="do not close the UGENE window after export")
    ap.add_argument("--no-maximize", action="store_true", help="do not maximize UGENE before rendering")
    args = ap.parse_args(argv)

    if os.name != "nt":
        print("UGENE map renderer requires Windows (UGENE GUI + PowerShell UIAutomation).", file=sys.stderr)
        return 2

    inp = Path(args.file).expanduser().resolve()
    if not inp.is_file():
        print(f"Input GenBank not found: {inp}", file=sys.stderr)
        return 2
    if not _is_circular_genbank(inp):
        print("Input GenBank is linear; UGENE Circular View requires a circular sequence. "
              "Use --renderer plasmid-map for a fallback map.", file=sys.stderr)
        return 3

    ps1 = Path(__file__).resolve().with_name("render_ugene_map.ps1")
    if not ps1.is_file():
        print(f"UGENE renderer helper not found: {ps1}", file=sys.stderr)
        return 2

    out = args.out
    if not out:
        out = str(inp.with_name(inp.stem + "_ugene_map.png"))
    out_path = Path(out).expanduser().resolve()
    fmt = args.format
    if not fmt:
        suffix = out_path.suffix.lower().lstrip(".")
        fmt = suffix if suffix in {"png", "svg", "pdf", "jpg", "jpeg", "bmp", "tiff", "ps"} else "png"

    cmd = [
        _powershell(), "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ps1),
        "-InputGb", str(inp),
        "-Output", str(out_path),
        "-Format", fmt,
        "-Rotation", str(args.rotation),
        "-LabelFontSize", str(args.label_font),
        "-RulerFontSize", str(args.ruler_font),
        "-TitleFontSize", str(args.title_font),
        "-LabelPosition", args.label_position,
        "-Scale", str(args.scale),
    ]
    if args.width:
        cmd += ["-Width", str(args.width)]
    if args.height:
        cmd += ["-Height", str(args.height)]
    if args.no_crop:
        cmd.append("-NoCrop")
    if args.keep_open:
        cmd.append("-KeepOpen")
    if args.no_maximize:
        cmd.append("-NoMaximize")

    try:
        proc = subprocess.run(cmd)
    except OSError as exc:
        print(f"Could not launch PowerShell/UGENE: {exc}", file=sys.stderr)
        return 2
    if proc.returncode != 0:
        print("UGENE map render failed.", file=sys.stderr)
        return proc.returncode or 1
    if not out_path.is_file():
        print(f"UGENE reported success but no output file: {out_path}", file=sys.stderr)
        return 1
    print(f"Map written: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
