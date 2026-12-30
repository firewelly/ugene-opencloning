#!/usr/bin/env python
"""Rebuild the UGENE + OpenCloning portable package under dist/.

Usage:
    runtime/python/python.exe scripts/build_portable.py [--force]

Sources:
    D:/bin/ugene/app (UGENE 53.1 portable, may be overridden with --ugene-app)
    runtime/python   (bundled Python 3.12 + opencloning)
    bridge/          (oc-bridge.exe + opencloning_bridge.py)
    config/          (CustomExternalToolConfig, ExternalToolConfig, workflows)
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist" / "UGENE-OpenCloning-Portable"
DEFAULT_UGENE_APP = Path(r"D:/bin/ugene/app")


def copy_tree(src: Path, dst: Path, *, ignore=None) -> None:
    shutil.copytree(src, dst, ignore=ignore, dirs_exist_ok=True)



def clear_directory(path: Path) -> None:
    """Remove a directory tree, tolerating folders held as cwd by a browser.

    A browser opened from the local OpenCloning web app may keep
    ``UGENE/opencloning/web`` as its current working directory, which prevents
    removing/renaming that single folder on Windows. Clear everything we can
    and leave such an empty locked folder so the build can repopulate it.
    """
    for child in list(path.iterdir()):
        if child.is_dir():
            try:
                shutil.rmtree(child)
            except PermissionError:
                clear_directory(child)
        else:
            try:
                child.unlink()
            except PermissionError:
                pass


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--force", action="store_true", help="Delete existing dist/UGENE-OpenCloning-Portable first")
    ap.add_argument("--ugene-app", default=str(DEFAULT_UGENE_APP), help="UGENE 53.1 portable dir (contains UGENE.ini)")
    args = ap.parse_args()

    ugene_app = Path(args.ugene_app)
    if not (ugene_app / "ugeneui.exe").is_file():
        print(f"UGENE app dir not found: {ugene_app}", file=sys.stderr)
        return 2
    if DIST.exists():
        if not args.force:
            print(f"{DIST} exists; pass --force to rebuild it", file=sys.stderr)
            return 2
        try:
            shutil.rmtree(DIST)
        except PermissionError:
            print(f"{DIST} has a locked subfolder; clearing contents in place")
            clear_directory(DIST)

    print(f"copying UGENE app from {ugene_app} -> {DIST / 'UGENE'}")
    copy_tree(ugene_app, DIST / "UGENE")

    ug = DIST / "UGENE"
    oc = ug / "opencloning"
    print("copying bundled runtime and bridge")
    copy_tree(ROOT / "runtime" / "python", oc / "runtime" / "python")
    (oc / "bridge").mkdir(parents=True, exist_ok=True)
    for name in ("oc-bridge.exe", "oc-bridge.cmd", "opencloning_bridge.py", "send_web.py", "OcBridgeLauncher.cs"):
        shutil.copy2(ROOT / "bridge" / name, oc / "bridge" / name)

    print("installing UGENE configs and sample workflow")
    (ug / "CustomExternalToolConfig").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        ROOT / "config" / "CustomExternalToolConfig" / "opencloning_bridge.xml",
        ug / "CustomExternalToolConfig" / "opencloning_bridge.xml",
    )
    (ug / "ExternalToolConfig").mkdir(parents=True, exist_ok=True)
    for etc in (ROOT / "config" / "ExternalToolConfig").glob("*.etc"):
        shutil.copy2(etc, ug / "ExternalToolConfig" / etc.name)
    print("installing UGENE OpenCloning plugin")
    plugin_source = ROOT / "config" / "ugene_plugins"
    if plugin_source.is_dir():
        (ug / "plugins").mkdir(parents=True, exist_ok=True)
        for plugin_file in sorted(plugin_source.iterdir()):
            if plugin_file.is_file() and plugin_file.suffix.lower() in (".dll", ".plugin", ".license"):
                shutil.copy2(plugin_file, ug / "plugins" / plugin_file.name)

    (oc / "workflows").mkdir(parents=True, exist_ok=True)
    samples_dir = ug / "data" / "workflow_samples" / "OpenCloning"
    samples_dir.mkdir(parents=True, exist_ok=True)
    for uwl in sorted((ROOT / "config" / "workflows").glob("*.uwl")):
        shutil.copy2(uwl, oc / "workflows" / uwl.name)
        shutil.copy2(uwl, samples_dir / uwl.name)

    # demo fixtures (generated once and kept in tests/fixtures if present)
    fixtures = ROOT / "tests" / "fixtures"
    if fixtures.is_dir():
        (oc / "examples").mkdir(parents=True, exist_ok=True)
        for gb in fixtures.glob("*.gb"):
            shutil.copy2(gb, oc / "examples" / gb.name)

    launcher = DIST / "启动UGENE-OpenCloning.bat"
    launcher.write_text(
        "@echo off\n"
        "rem Portable UGENE + OpenCloning launcher (QT_FONT_DPI=96 for 150%% DPI displays).\n"
        "cd /d \"%~dp0UGENE\"\n"
        "set QT_FONT_DPI=96\n"
        "set UGENE_WORKFLOW_OUTPUT_DIR=%~dp0workflow_output\n"
        "start \"\" \"%~dp0UGENE\\ugeneui.exe\" -workflow-output-dir \"%~dp0workflow_output\" %*\n",
        encoding="ascii",
    )

    print("installing skills, MCP files, local web app, docs and launchers")
    ignore_pyc = shutil.ignore_patterns("__pycache__", "*.pyc")
    copy_tree(ROOT / "skill" / "vector-design", oc / "skill" / "vector-design", ignore=ignore_pyc)
    copy_tree(ROOT / "skill" / "plasmid-map", oc / "skill" / "plasmid-map", ignore=ignore_pyc)
    copy_tree(ROOT / "config" / "portable" / "mcp", oc / "mcp", ignore=ignore_pyc)
    copy_tree(ROOT / "config" / "web", oc / "web", ignore=ignore_pyc)
    shutil.copy2(ROOT / "config" / "portable" / "README-Portable.md", DIST / "README-Portable.md")
    shutil.copy2(ROOT / "config" / "portable" / "RELEASE_NOTES.md", DIST / "RELEASE_NOTES.md")
    shutil.copy2(ROOT / "config" / "portable" / "CUSTOMIZATION_MANUAL.md", DIST / "CUSTOMIZATION_MANUAL.md")
    shutil.copy2(ROOT / "config" / "portable" / "USER_MANUAL_BILINGUAL.md", DIST / "USER_MANUAL_BILINGUAL.md")
    shutil.copy2(ROOT / "config" / "portable" / "UGENE_Manual_zh-CN.md", DIST / "UGENE_Manual_zh-CN.md")
    shutil.copy2(ROOT / "config" / "portable" / "OpenCloning_Manual_zh-CN.md", DIST / "OpenCloning_Manual_zh-CN.md")
    copy_tree(ROOT / "config" / "portable" / "THIRD_PARTY_LICENSES", DIST / "THIRD_PARTY_LICENSES", ignore=ignore_pyc)
    copy_tree(ROOT / "config" / "portable" / "icons", DIST / "icons", ignore=ignore_pyc)
    shutil.copy2(ROOT / "config" / "portable" / "create_shortcuts.py", DIST / "create_shortcuts.py")
    launcher_exe = ROOT / "launcher" / "UGENE-OpenCloning-Launcher.exe"
    if launcher_exe.is_file():
        shutil.copy2(launcher_exe, DIST / "UGENE-OpenCloning-Launcher.exe")
    if (ROOT / "manual").is_dir():
        copy_tree(ROOT / "manual", DIST / "manual", ignore=ignore_pyc)
    single_manual = ROOT / "docs" / "UGENE-OpenCloning-Portable-Manual.html"
    if single_manual.is_file():
        shutil.copy2(single_manual, DIST / "UGENE-OpenCloning-Portable-Manual.html")
    (DIST / "创建快捷方式.bat").write_text(
        "@echo off\n"
        "setlocal\n"
        "set \"PY=%~dp0UGENE\\opencloning\\runtime\\python\\python.exe\"\n"
        "if not exist \"%PY%\" (\n"
        "  echo [shortcuts] bundled python not found: \"%PY%\"\n"
        "  exit /b 9009\n"
        ")\n"
        "\"%PY%\" \"%~dp0create_shortcuts.py\" %*\n"
        "pause\n",
        encoding="ascii",
    )

    (DIST / "启动OpenCloningWeb.bat").write_text(
        "@echo off\n"
        "setlocal\n"
        "set \"HERE=%~dp0\"\n"
        "set \"PY=%HERE%UGENE\\opencloning\\runtime\\python\\python.exe\"\n"
        "if not exist \"%PY%\" (\n"
        "  echo [OpenCloning web] bundled python not found: \"%PY%\"\n"
        "  exit /b 9009\n"
        ")\n"
        "\"%PY%\" \"%HERE%UGENE\\opencloning\\web\\opencloning_web.py\"\n"
        "echo.\n"
        "pause\n",
        encoding="ascii",
    )

    (DIST / "启动OpenCloningMCP.bat").write_text(
        "@echo off\n"
        "setlocal\n"
        "set \"HERE=%~dp0\"\n"
        "set \"PY=%HERE%UGENE\\opencloning\\runtime\\python\\python.exe\"\n"
        "if not exist \"%PY%\" (\n"
        "  echo [OpenCloning MCP] bundled python not found: \"%PY%\"\n"
        "  exit /b 9009\n"
        ")\n"
        "cd /d \"%HERE%UGENE\\opencloning\\mcp\"\n"
        "if \"%OPENCLONING_MCP_PORT%\"==\"\" set OPENCLONING_MCP_PORT=8002\n"
        "echo Starting OpenCloning MCP server at http://localhost:%OPENCLONING_MCP_PORT%/mcp\n"
        "echo Keep this window open while using MCP. Press Ctrl+C to stop.\n"
        "\"%PY%\" -m opencloning_mcp.server\n",
        encoding="ascii",
    )

    (DIST / "安装vector-design技能.bat").write_text(
        "@echo off\n"
        "setlocal\n"
        "set \"SKILLS=%~dp0UGENE\\opencloning\\skill\"\n"
        "if not exist \"%SKILLS%\\vector-design\\SKILL.md\" (\n"
        "  echo [skills] vector-design source not found under \"%SKILLS%\"\n"
        "  exit /b 9009\n"
        ")\n"
        "if not exist \"%SKILLS%\\plasmid-map\\SKILL.md\" (\n"
        "  echo [skills] plasmid-map source not found under \"%SKILLS%\"\n"
        "  exit /b 9009\n"
        ")\n"
        "if not exist \"%USERPROFILE%\\.agents\\skills\\vector-design\" mkdir \"%USERPROFILE%\\.agents\\skills\\vector-design\"\n"
        "xcopy \"%SKILLS%\\vector-design\\*\" \"%USERPROFILE%\\.agents\\skills\\vector-design\\\" /E /I /Y >nul\n"
        "if errorlevel 1 exit /b 1\n"
        "if not exist \"%USERPROFILE%\\.agents\\skills\\plasmid-map\" mkdir \"%USERPROFILE%\\.agents\\skills\\plasmid-map\"\n"
        "xcopy \"%SKILLS%\\plasmid-map\\*\" \"%USERPROFILE%\\.agents\\skills\\plasmid-map\\\" /E /I /Y >nul\n"
        "if errorlevel 1 exit /b 1\n"
        "echo Installed vector-design and plasmid-map skills to: %USERPROFILE%\\.agents\\skills\\\n"
        "echo Restart ZCode / your agent to pick up the skills.\n",
        encoding="ascii",
    )

    (DIST / "配置ZCode-MCP.bat").write_text(
        "@echo off\n"
        "setlocal\n"
        "set \"HERE=%~dp0\"\n"
        "set \"PY=%HERE%UGENE\\opencloning\\runtime\\python\\python.exe\"\n"
        "if not exist \"%PY%\" (\n"
        "  echo [OpenCloning MCP] bundled python not found: \"%PY%\"\n"
        "  exit /b 9009\n"
        ")\n"
        "\"%PY%\" \"%HERE%UGENE\\opencloning\\mcp\\register_zcode_mcp.py\" %*\n"
        "echo.\n"
        "echo Restart ZCode and check Settings -^> MCP. Start the OpenCloning MCP launcher first.\n"
        "pause\n",
        encoding="ascii",
    )

    (DIST / "配置VSCode-MCP.bat").write_text(
        "@echo off\n"
        "setlocal\n"
        "set \"HERE=%~dp0\"\n"
        "set \"PY=%HERE%UGENE\\opencloning\\runtime\\python\\python.exe\"\n"
        "if not exist \"%PY%\" (\n"
        "  echo [OpenCloning MCP] bundled python not found: \"%PY%\"\n"
        "  exit /b 9009\n"
        ")\n"
        "\"%PY%\" \"%HERE%UGENE\\opencloning\\mcp\\register_vscode_mcp.py\" %*\n"
        "echo.\n"
        "echo Start the OpenCloning MCP launcher first, then reload VS Code and run 'MCP: List Servers'.\n"
        "pause\n",
        encoding="ascii",
    )

    print("sanitizing UGENE.ini (removing machine-specific paths)")
    ini = ug / "UGENE.ini"
    subprocess.run(
        [sys.executable, str(ROOT / "bridge" / "sanitize_ugene_ini.py"), str(ini)],
        check=True,
        stdout=subprocess.DEVNULL,
    )
    print(f"portable package ready: {DIST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
