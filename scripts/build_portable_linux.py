#!/usr/bin/env python3
"""Build the UGENE + OpenCloning Linux portable package under dist/.

Usage:
    python3 scripts/build_portable_linux.py [--force] [--ugene-src PATH] [--python-runtime PATH]

Default sources (prepared once under build/linux/):
    build/linux/ugene-53.1  <- extracted from ugene-53.1-linux-x86-64.tar.gz
    build/linux/python      <- python-build-standalone 3.12.16 (Linux x86_64)
                               + opencloning 3.5.0 + opencloning-mcp 0.1.0

Output:
    dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64/
"""

from __future__ import annotations

import argparse
import importlib.util
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST_NAME = "UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64"
DIST = ROOT / "dist" / DIST_NAME
DEFAULT_UGENE_SRC = ROOT / "build" / "linux" / "ugene-53.1"
DEFAULT_PY_RUNTIME = ROOT / "build" / "linux" / "python"

IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store", "*.log", "launcher_language.txt")


def copy_tree(src: Path, dst: Path) -> None:
    shutil.copytree(src, dst, ignore=IGNORE, dirs_exist_ok=True)


def write_script(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")
    path.chmod(0o755)


def script_header() -> str:
    return (
        "#!/usr/bin/env bash\n"
        'set -euo pipefail\n'
        'HERE="$(cd "$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")" && pwd)"\n'
    )


def write_root_scripts(dist: Path) -> None:
    write_script(
        dist / "start-ugene-opencloning.sh",
        script_header()
        + "# Portable UGENE + OpenCloning launcher (QT_FONT_DPI=96 for 150% DPI displays).\n"
        + 'cd "$HERE/UGENE"\n'
        + "export QT_FONT_DPI=96\n"
        + 'export UGENE_WORKFLOW_OUTPUT_DIR="$HERE/workflow_output"\n'
        + 'mkdir -p "$UGENE_WORKFLOW_OUTPUT_DIR"\n'
        + 'exec ./ugeneui "$@" -workflow-output-dir "$UGENE_WORKFLOW_OUTPUT_DIR" --ini-file="$HERE/UGENE/UGENE.ini"\n',
    )
    write_script(
        dist / "start-opencloning-web.sh",
        script_header()
        + 'PY="$HERE/UGENE/opencloning/runtime/python/bin/python3"\n'
        + 'if [ ! -x "$PY" ]; then echo "[OpenCloning web] bundled python not found: $PY" >&2; exit 127; fi\n'
        + 'exec "$PY" "$HERE/UGENE/opencloning/web/opencloning_web.py" "$@"\n',
    )
    write_script(
        dist / "start-opencloning-mcp.sh",
        script_header()
        + 'PY="$HERE/UGENE/opencloning/runtime/python/bin/python3"\n'
        + 'if [ ! -x "$PY" ]; then echo "[OpenCloning MCP] bundled python not found: $PY" >&2; exit 127; fi\n'
        + 'cd "$HERE/UGENE/opencloning/mcp"\n'
        + 'export OPENCLONING_MCP_PORT="${OPENCLONING_MCP_PORT:-8002}"\n'
        + 'echo "Starting OpenCloning MCP server at http://localhost:${OPENCLONING_MCP_PORT}/mcp"\n'
        + 'echo "Keep this terminal open while using MCP. Press Ctrl+C to stop."\n'
        + 'exec "$PY" -m opencloning_mcp.server "$@"\n',
    )
    write_script(
        dist / "install-vector-design-skills.sh",
        script_header()
        + 'SKILLS="$HERE/UGENE/opencloning/skill"\n'
        + 'for name in vector-design plasmid-map; do\n'
        + '  if [ ! -f "$SKILLS/$name/SKILL.md" ]; then\n'
        + '    echo "[skills] $name source not found under $SKILLS" >&2\n'
        + '    exit 1\n'
        + '  fi\n'
        + 'done\n'
        + 'DEST="$HOME/.agents/skills"\n'
        + 'mkdir -p "$DEST/vector-design" "$DEST/plasmid-map"\n'
        + 'cp -a "$SKILLS/vector-design/." "$DEST/vector-design/"\n'
        + 'cp -a "$SKILLS/plasmid-map/." "$DEST/plasmid-map/"\n'
        + 'echo "Installed vector-design and plasmid-map skills to: $DEST"\n'
        + 'echo "Restart ZCode / your agent to pick up the skills."\n'
        + 'if [ -t 0 ]; then read -r -p "Press Enter to close..." _; fi\n',
    )
    write_script(
        dist / "configure-zcode-mcp.sh",
        script_header()
        + 'PY="$HERE/UGENE/opencloning/runtime/python/bin/python3"\n'
        + 'if [ ! -x "$PY" ]; then echo "[OpenCloning MCP] bundled python not found: $PY" >&2; exit 127; fi\n'
        + 'exec "$PY" "$HERE/UGENE/opencloning/mcp/register_zcode_mcp.py" "$@"\n',
    )
    write_script(
        dist / "configure-vscode-mcp.sh",
        script_header()
        + 'PY="$HERE/UGENE/opencloning/runtime/python/bin/python3"\n'
        + 'if [ ! -x "$PY" ]; then echo "[OpenCloning MCP] bundled python not found: $PY" >&2; exit 127; fi\n'
        + 'exec "$PY" "$HERE/UGENE/opencloning/mcp/register_vscode_mcp.py" "$@"\n',
    )
    write_script(
        dist / "create-shortcuts.sh",
        script_header()
        + 'PY="$HERE/UGENE/opencloning/runtime/python/bin/python3"\n'
        + 'if [ ! -x "$PY" ]; then echo "[shortcuts] bundled python not found: $PY" >&2; exit 127; fi\n'
        + 'exec "$PY" "$HERE/create_shortcuts_linux.py" "$@"\n',
    )
    write_script(
        dist / "UGENE-OpenCloning-Launcher.sh",
        script_header()
        + 'PY="$HERE/UGENE/opencloning/runtime/python/bin/python3"\n'
        + 'if [ ! -x "$PY" ]; then echo "[launcher] bundled python not found: $PY" >&2; exit 127; fi\n'
        + 'exec "$PY" "$HERE/UGENE/opencloning/launcher/Launcher.py" --root "$HERE" "$@"\n',
    )


def patch_opencloning_mcp(server_py: Path) -> None:
    """Allow localhost Host headers when the bundled MCP SDK enables DNS-rebinding protection.

    The installed opencloning-mcp ships allows_hosts=[] with DNS-rebinding protection enabled,
    which makes every POST /mcp on 127.0.0.1/localhost fail with HTTP 421. The Windows runtime
    carries the same small fix; make it reproducible for Linux builds as well.
    """
    if not server_py.is_file():
        return
    text = server_py.read_text(encoding="utf-8")
    if "local_hosts" in text:
        return
    old = "    security = TransportSecuritySettings(enable_dns_rebinding_protection=is_local)\n"
    new = (
        "    local_hosts = ['localhost', 'localhost:*', '127.0.0.1', '127.0.0.1:*']\n"
        "    security = TransportSecuritySettings(\n"
        "        enable_dns_rebinding_protection=is_local,\n"
        "        allowed_hosts=local_hosts if is_local else [],\n"
        "        allowed_origins=[FRONTEND_URL] if (is_local and FRONTEND_URL) else [],\n"
        "    )\n"
    )
    if old not in text:
        raise SystemExit(f"could not patch opencloning_mcp server: expected block not found in {server_py}")
    server_py.write_text(text.replace(old, new), encoding="utf-8", newline="\n")


def sanitize_ini(ini: Path) -> None:
    spec = importlib.util.spec_from_file_location("sanitize_ugene_ini", ROOT / "bridge" / "sanitize_ugene_ini.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    text = ini.read_text(encoding="utf-8", errors="replace")
    new_text, removed = mod.sanitize(text)
    ini.write_text(new_text, encoding="utf-8", newline="\n")
    print(f"sanitized {ini.name}: removed {len(removed)} machine-specific entries")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--force", action="store_true", help="Delete existing dist output first")
    ap.add_argument("--ugene-src", default=str(DEFAULT_UGENE_SRC), help="Extracted ugene-53.1 Linux directory")
    ap.add_argument("--python-runtime", default=str(DEFAULT_PY_RUNTIME), help="Linux standalone Python runtime")
    args = ap.parse_args()

    ugene_src = Path(args.ugene_src)
    py_rt = Path(args.python_runtime)
    if not (ugene_src / "ugeneui").is_file() or not (ugene_src / "ugenecl").is_file():
        print(f"UGENE Linux dir not found or incomplete: {ugene_src}", file=sys.stderr)
        return 2
    if not (py_rt / "bin" / "python3").is_file():
        print(f"Linux Python runtime not found: {py_rt}", file=sys.stderr)
        return 2
    if DIST.exists():
        if not args.force:
            print(f"{DIST} exists; pass --force to rebuild it", file=sys.stderr)
            return 2
        shutil.rmtree(DIST)

    print(f"copying UGENE Linux build {ugene_src} -> {DIST / 'UGENE'}")
    copy_tree(ugene_src, DIST / "UGENE")
    ug = DIST / "UGENE"
    oc = ug / "opencloning"

    print("copying bundled Linux Python runtime and bridge")
    copy_tree(py_rt, oc / "runtime" / "python")
    (oc / "bridge").mkdir(parents=True, exist_ok=True)
    for name in ("oc-bridge", "opencloning_bridge.py", "send_web.py", "sanitize_ugene_ini.py"):
        shutil.copy2(ROOT / "bridge" / name, oc / "bridge" / name)
    (oc / "bridge" / "oc-bridge").chmod(0o755)
    (oc / "bridge" / "opencloning_bridge.py").chmod(0o755)
    (oc / "bridge" / "send_web.py").chmod(0o755)
    (oc / "bridge" / "sanitize_ugene_ini.py").chmod(0o755)

    print("installing UGENE configs, workflows and examples")
    (ug / "CustomExternalToolConfig").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        ROOT / "config" / "linux" / "CustomExternalToolConfig" / "opencloning_bridge.xml",
        ug / "CustomExternalToolConfig" / "opencloning_bridge.xml",
    )
    (ug / "ExternalToolConfig").mkdir(parents=True, exist_ok=True)
    for etc in sorted((ROOT / "config" / "ExternalToolConfig").glob("*.etc")):
        shutil.copy2(etc, ug / "ExternalToolConfig" / etc.name)
    (oc / "workflows").mkdir(parents=True, exist_ok=True)
    samples_dir = ug / "data" / "workflow_samples" / "OpenCloning"
    samples_dir.mkdir(parents=True, exist_ok=True)
    for uwl in sorted((ROOT / "config" / "workflows").glob("*.uwl")):
        shutil.copy2(uwl, oc / "workflows" / uwl.name)
        shutil.copy2(uwl, samples_dir / uwl.name)
    fixtures = ROOT / "tests" / "fixtures"
    if fixtures.is_dir():
        (oc / "examples").mkdir(parents=True, exist_ok=True)
        for gb in sorted(fixtures.glob("*.gb")):
            shutil.copy2(gb, oc / "examples" / gb.name)

    patch_opencloning_mcp(oc / "runtime" / "python" / "lib" / "python3.12" / "site-packages" / "opencloning_mcp" / "server.py")

    print("installing Linux UGENE.ini (Geneious theme)")
    shutil.copy2(ROOT / "config" / "linux" / "UGENE.ini", ug / "UGENE.ini")
    sanitize_ini(ug / "UGENE.ini")

    print("installing skills, MCP files, local web app, launcher, docs and manuals")
    copy_tree(ROOT / "skill" / "vector-design", oc / "skill" / "vector-design")
    copy_tree(ROOT / "skill" / "plasmid-map", oc / "skill" / "plasmid-map")
    copy_tree(ROOT / "config" / "portable" / "mcp", oc / "mcp")
    copy_tree(ROOT / "config" / "web", oc / "web")
    copy_tree(ROOT / "launcher", oc / "launcher")
    (oc / "launcher" / "Launcher.py").chmod(0o755)
    shutil.copy2(ROOT / "config" / "portable" / "README-Portable.md", DIST / "README-Portable.md")
    shutil.copy2(ROOT / "config" / "portable" / "RELEASE_NOTES.md", DIST / "RELEASE_NOTES.md")
    shutil.copy2(ROOT / "config" / "portable" / "CUSTOMIZATION_MANUAL.md", DIST / "CUSTOMIZATION_MANUAL.md")
    copy_tree(ROOT / "config" / "portable" / "THIRD_PARTY_LICENSES", DIST / "THIRD_PARTY_LICENSES")
    copy_tree(ROOT / "config" / "portable" / "icons", DIST / "icons")
    shutil.copy2(ROOT / "config" / "portable" / "create_shortcuts_linux.py", DIST / "create_shortcuts_linux.py")
    (DIST / "create_shortcuts_linux.py").chmod(0o755)
    if (ROOT / "manual").is_dir():
        copy_tree(ROOT / "manual", DIST / "manual")

    print("writing Linux launcher scripts")
    write_root_scripts(DIST)

    for exe in ("ugeneui", "ugenecl", "ugenem", "plugins_checker"):
        p = ug / exe
        if p.is_file():
            p.chmod(p.stat().st_mode | 0o111)

    # strip any stray caches
    for cache in list(DIST.rglob("__pycache__")):
        shutil.rmtree(cache, ignore_errors=True)
    for pyc in list(DIST.rglob("*.pyc")):
        pyc.unlink(missing_ok=True)

    print(f"Linux portable package ready: {DIST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
