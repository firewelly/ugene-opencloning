#!/usr/bin/env python
"""Helper for the vector-design skill: locate the UGENE+OpenCloning portable package
and run its bridge / map renderer.

Usage:
    python vd.py doctor
    python vd.py bridge <oc-bridge args...>
    python vd.py info <file.gb>
    python vd.py map <file.gb> [-o out.png] [--renderer ugene|plasmid-map]
    python vd.py web [--port 8000] [--no-browser]
    python vd.py templates
    python vd.py examples

Map rendering defaults to the UGENE Circular View (Geneious palette) on
Windows; on Linux the headless fallback renderer is used automatically. Use
--renderer plasmid-map to force the headless renderer; if UGENE fails (linear
input, unsupported platform), the fallback is used unless --no-fallback is given.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def _candidates():
    env = os.environ.get("UGENE_OPENCLONING_PORTABLE")
    if env:
        yield Path(env)
    # When vd.py sits inside the portable package:
    #   <portable>/UGENE/opencloning/skill/vector-design/scripts/vd.py
    here = Path(__file__).resolve()
    if len(here.parents) > 5:
        yield here.parents[5]
    if os.name == "nt":
        yield Path(r"D:\bin\ugene\ugene-opencloning\dist\UGENE-OpenCloning-Portable")
    cwd = Path.cwd()
    for parent in [cwd, *cwd.parents]:
        yield parent / "ugene-opencloning" / "dist" / "UGENE-OpenCloning-Portable"
        yield parent / "dist" / "UGENE-OpenCloning-Portable"
        yield parent / "ugene-opencloning" / "dist" / "UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64"
        yield parent / "dist" / "UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64"


def bridge_name() -> str:
    return "oc-bridge.exe" if os.name == "nt" else "oc-bridge"


def find_portable() -> Path:
    for cand in _candidates():
        try:
            if (cand / "UGENE" / "opencloning" / "bridge" / bridge_name()).is_file():
                return cand.resolve()
        except OSError:
            continue
    raise SystemExit(
        "Portable UGENE+OpenCloning package not found. Set UGENE_OPENCLONING_PORTABLE to the "
        "UGENE-OpenCloning-Portable (Windows) or UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64 "
        "(Linux) directory."
    )


def bridge_path(root: Path) -> Path:
    return root / "UGENE" / "opencloning" / "bridge" / bridge_name()


def run(cmd: list[str]) -> int:
    proc = subprocess.run(cmd)
    return proc.returncode


def find_plasmid_script(filename: str) -> Path:
    here = Path(__file__).resolve()
    candidates = []
    # bundled sibling skill inside the portable package: <skill>/plasmid-map/scripts/...
    if len(here.parents) > 2:
        candidates.append(here.parents[2] / "plasmid-map" / "scripts" / filename)
    candidates += [
        Path.home() / ".agents" / "skills" / "plasmid-map" / "scripts" / filename,
    ]
    if filename == "draw_plasmid_map.py" and os.name == "nt":
        candidates.append(Path(r"D:\bin\ugene\geneious-compat\research\scripts\draw_plasmid_map.py"))
    for c in candidates:
        if c.is_file():
            return c
    raise SystemExit(f"plasmid-map script not found: {filename} (expected ~/.agents/skills/plasmid-map/scripts/)")


def find_plasmid_map() -> Path:
    return find_plasmid_script("draw_plasmid_map.py")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="vd.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor")
    p = sub.add_parser("bridge")
    p.add_argument("args", nargs=argparse.REMAINDER)
    p = sub.add_parser("info")
    p.add_argument("file")
    p = sub.add_parser("map")
    p.add_argument("file")
    p.add_argument("-o", "--out", default=None)
    p.add_argument("--renderer", choices=["ugene", "plasmid-map"], default="ugene",
                   help="ugene (default, Circular View) or plasmid-map (headless fallback)")
    p.add_argument("--no-png", action="store_true", help="plasmid-map fallback: skip PNG preview")
    p.add_argument("--enzymes", default=None, help="plasmid-map fallback: enzyme list or file")
    p.add_argument("--rotation", type=int, default=0, help="UGENE map rotation 0-360 degrees (default 0)")
    p.add_argument("--label-font", type=int, default=15, help="UGENE feature label font size (default 15)")
    p.add_argument("--ruler-font", type=int, default=16, help="UGENE ruler font size (default 16)")
    p.add_argument("--title-font", type=int, default=20, help="UGENE center title font size (default 20)")
    p.add_argument("--label-position", default="Outside", choices=["Outside", "Inside", "Inside/Outside", "None"],
                   help="UGENE annotation label position (default Outside)")
    p.add_argument("--scale", type=float, default=2.0, help="UGENE export pixel scale (default 2)")
    p.add_argument("--width", type=int, default=0, help="UGENE export width in px")
    p.add_argument("--height", type=int, default=0, help="UGENE export height in px")
    p.add_argument("--no-crop", action="store_true", help="UGENE PNG export: keep white margins")
    p.add_argument("--keep-open", action="store_true", help="keep UGENE open after rendering")
    p.add_argument("--no-fallback", action="store_true", help="do not fall back to plasmid-map if UGENE fails")
    p = sub.add_parser("web", help="Start the local OpenCloning web GUI (FastAPI + bundled frontend)")
    p.add_argument("--port", type=int, default=None, help="First port to try (default 8000)")
    p.add_argument("--no-browser", action="store_true", help="Do not open the default browser")
    sub.add_parser("templates")
    sub.add_parser("examples")

    args = ap.parse_args(argv)
    root = find_portable()
    oc = root / "UGENE" / "opencloning"

    if args.cmd == "doctor":
        rc = run([str(bridge_path(root)), "doctor"])
        if rc == 0:
            print(json.dumps({
                "portable": str(root),
                "workflows": str(oc / "workflows"),
                "examples": str(oc / "examples"),
                "externalToolConfig": str(root / "UGENE" / "ExternalToolConfig"),
            }, indent=2, ensure_ascii=False))
        return rc

    if args.cmd == "bridge":
        if not args.args:
            ap.error("bridge requires arguments, e.g. 'vd.py bridge gibson --help'")
        return run([str(bridge_path(root)), *args.args])

    if args.cmd == "info":
        return run([str(bridge_path(root)), "info", args.file])

    if args.cmd == "map":
        if args.renderer == "ugene":
            script = find_plasmid_script("render_ugene_map.py")
            cmd = [
                sys.executable, str(script), args.file,
                "--rotation", str(args.rotation),
                "--label-font", str(args.label_font),
                "--ruler-font", str(args.ruler_font),
                "--title-font", str(args.title_font),
                "--label-position", args.label_position,
                "--scale", str(args.scale),
            ]
            if args.out:
                cmd += ["-o", args.out]
            if args.width:
                cmd += ["--width", str(args.width)]
            if args.height:
                cmd += ["--height", str(args.height)]
            if args.no_crop:
                cmd.append("--no-crop")
            if args.keep_open:
                cmd.append("--keep-open")
            rc = run(cmd)
            if rc == 0 or args.no_fallback:
                return rc
            print(f"UGENE renderer exited with {rc}; falling back to headless plasmid-map renderer...", file=sys.stderr)
        # Headless fallback renderer (draw_plasmid_map.py)
        script = find_plasmid_map()
        cmd = [sys.executable, str(script), args.file]
        if args.out:
            out_arg = args.out
            if out_arg.lower().endswith(".png"):
                out_arg = out_arg[:-4] + ".svg"
            cmd += ["-o", out_arg]
        if args.no_png:
            cmd += ["--no-png"]
        if args.enzymes:
            cmd += ["--enzymes", args.enzymes]
        return run(cmd)

    if args.cmd == "web":
        script = oc / "web" / "opencloning_web.py"
        if not script.is_file():
            print(f"Local OpenCloning web script not found: {script}", file=sys.stderr)
            return 2
        env = os.environ.copy()
        if args.port:
            env["OPENCLONING_WEB_PORT"] = str(args.port)
        if args.no_browser:
            env["OPENCLONING_NO_BROWSER"] = "1"
        return subprocess.run([sys.executable, str(script)], env=env).returncode

    if args.cmd == "templates":
        d = oc / "workflows"
        print(f"workflow templates ({d}):")
        for f in sorted(d.glob("*.uwl")):
            print(" -", f.name)
        launcher = "启动UGENE-OpenCloning.bat" if os.name == "nt" else "start-ugene-opencloning.sh"
        print(f"\nOpen UGENE ({launcher}) -> Workflow Designer -> Samples -> OpenCloning")
        return 0

    if args.cmd == "examples":
        d = oc / "examples"
        print(f"example fragments ({d}):")
        for f in sorted(d.glob("*")):
            if f.is_file():
                print(" -", f.name)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
