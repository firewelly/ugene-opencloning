#!/usr/bin/env python3
"""Create .desktop shortcuts for the Linux portable UGENE + OpenCloning package.

Creates in the package root:
  - UGENE + OpenCloning.desktop     -> start-ugene-opencloning.sh
  - OpenCloning Web.desktop         -> start-opencloning-web.sh
  - OpenCloning MCP.desktop         -> start-opencloning-mcp.sh
  - UGENE-OpenCloning-Launcher.desktop -> UGENE-OpenCloning-Launcher.sh

Unless --no-desktop is given, copies them to ~/Desktop (or
~/.local/share/applications if there is no Desktop directory).

Linux .desktop files require absolute Exec/Icon paths; re-run this script after
moving the portable package to another location.

Run with the bundled Python:
    UGENE/opencloning/runtime/python/bin/python3 create_shortcuts_linux.py [--no-desktop]
"""

from __future__ import annotations

import argparse
import shutil
import stat
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent

ENTRIES = [
    (
        "UGENE + OpenCloning.desktop",
        "UGENE + OpenCloning",
        "start-ugene-opencloning.sh",
        "icons/ugene.png",
        "UGENE 53.1 portable + OpenCloning 3.5.0",
        False,
    ),
    (
        "OpenCloning Web.desktop",
        "OpenCloning Web",
        "start-opencloning-web.sh",
        "icons/opencloning.png",
        "Local OpenCloning web application",
        True,
    ),
    (
        "OpenCloning MCP.desktop",
        "OpenCloning MCP",
        "start-opencloning-mcp.sh",
        "icons/opencloning.png",
        "OpenCloning MCP server (http://localhost:8002/mcp)",
        True,
    ),
    (
        "UGENE-OpenCloning-Launcher.desktop",
        "UGENE 53.1 x OpenCloning Launcher",
        "UGENE-OpenCloning-Launcher.sh",
        "icons/ugene.png",
        "Workflow launcher for UGENE + OpenCloning",
        False,
    ),
]


def desktop_entry(name: str, exec_path: Path, icon_path: Path, comment: str, terminal: bool) -> str:
    return "\n".join([
        "[Desktop Entry]",
        "Type=Application",
        "Version=1.0",
        f"Name={name}",
        f"Comment={comment}",
        f"Exec={exec_path}",
        f"Icon={icon_path}",
        f"Terminal={'true' if terminal else 'false'}",
        "Categories=Science;Biology;",
        "",
    ])


def write_entry(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)


def default_desktop_dirs() -> list[Path]:
    dirs: list[Path] = []
    desktop = Path.home() / "Desktop"
    if desktop.is_dir():
        dirs.append(desktop)
    else:
        dirs.append(Path.home() / ".local" / "share" / "applications")
    return dirs


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--no-desktop", action="store_true",
                    help="Only create the .desktop files in the package root, not on the Desktop")
    args = ap.parse_args()

    missing = []
    for name in ("start-ugene-opencloning.sh", "start-opencloning-web.sh", "start-opencloning-mcp.sh"):
        if not (HERE / name).is_file():
            missing.append(name)
    if missing:
        print(f"[shortcuts] missing scripts in {HERE}: {missing}", file=sys.stderr)
        return 2

    targets = [HERE] + ([] if args.no_desktop else default_desktop_dirs())
    created = 0
    for directory in targets:
        directory.mkdir(parents=True, exist_ok=True)
        for filename, title, script, icon_rel, comment, terminal in ENTRIES:
            exec_path = HERE / script
            icon_path = HERE / icon_rel
            text = desktop_entry(title, exec_path, icon_path, comment, terminal)
            write_entry(directory / filename, text)
            created += 1
            print(f"created {directory / filename}")
    if not args.no_desktop and shutil.which("update-desktop-database"):
        subprocess.run(["update-desktop-database", str(Path.home() / ".local" / "share" / "applications")],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"done: {created} shortcut file(s). Re-run after moving the portable folder.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
