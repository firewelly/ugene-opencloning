#!/usr/bin/env python3
"""Build the UGENE + OpenCloning macOS ARM64 portable package under dist/.

Usage:
    python3 scripts/build_portable_macos.py [--force] [--ugene-build PATH]
        [--python-runtime PATH] [--skip-qt-deploy]

Default sources (prepared once under build/):
    build/macos-arm64/dist  <- UGENE 53.1 built from source for arm64
                               (scripts/build_ugene_source_macos.sh, Homebrew qt@5)
    build/macos/python      <- python-build-standalone 3.12.16 (macOS aarch64)
                               + opencloning 3.5.0 + opencloning-mcp 0.1.0

Output:
    dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.3.0-macos-arm64/
      UGENE/UGENE.app        <- app bundle (binaries + libs + plugins + data,
                                Qt frameworks via macdeployqt, ad-hoc signed)
      UGENE/opencloning/     <- bundled Python runtime, bridge, web app, ...
      *.command / *.sh       <- double-click / terminal launchers

Layout follows the official UGENE macOS bundle recipe
(sources/ugene/etc/script/mac/bundle.sh): everything UGENE loads lives next to
the executables inside Contents/MacOS, Qt goes to Contents/Frameworks.
"""

from __future__ import annotations

import argparse
import datetime
import importlib.util
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "v1.3.0"
DIST_NAME = f"UGENE-53.1-OpenCloning-Geneious-Portable-{VERSION}-macos-arm64"
DIST = ROOT / "dist" / DIST_NAME
DEFAULT_UGENE_BUILD = ROOT / "build" / "macos-arm64" / "dist"
DEFAULT_PY_RUNTIME = ROOT / "build" / "macos" / "python"
UGENE_SRC = ROOT / "sources" / "ugene"

# UGENE core libraries copied next to the executables (official bundle list).
CORE_LIBS = [
    "QSpec", "U2Algorithm", "U2Core", "U2Designer", "U2Formats", "U2Gui",
    "U2Lang", "U2Private", "U2Script", "U2Test", "U2View",
    "breakpad", "qtscript", "ugenedb",
]
# Developer-only plugins that must not ship (same skip list as the Windows build).
DEV_PLUGINS = {"CoreTests", "GUITestBase", "api_tests", "perf_monitor", "test_runner"}

IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo", ".DS_Store", "*.log", "launcher_language.txt")


def copy_tree(src: Path, dst: Path) -> None:
    shutil.copytree(src, dst, ignore=IGNORE, dirs_exist_ok=True)


def write_script(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8", newline="\n")
    path.chmod(0o755)


def run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess:
    print("+ " + " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kwargs)


def sanitize_ini(ini: Path) -> None:
    spec = importlib.util.spec_from_file_location("sanitize_ugene_ini", ROOT / "bridge" / "sanitize_ugene_ini.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    text = ini.read_text(encoding="utf-8", errors="replace")
    new_text, removed = mod.sanitize(text)
    ini.write_text(new_text, encoding="utf-8", newline="\n")
    print(f"sanitized {ini.name}: removed {len(removed)} machine-specific entries")


def patch_opencloning_mcp(server_py: Path) -> None:
    """Allow localhost Host headers when the bundled MCP SDK enables DNS-rebinding protection."""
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


def ugene_version_from_cmake() -> str:
    text = (UGENE_SRC / "cmake" / "Version.cmake").read_text(encoding="utf-8")
    major = re.search(r"^set\(UGENE_VER_MAJOR (\d+)\)", text, re.M)
    minor = re.search(r"^set\(UGENE_VER_MINOR (\d+)\)", text, re.M)
    if not (major and minor):
        raise SystemExit("could not parse UGENE version from cmake/Version.cmake")
    return f"{major.group(1)}.{minor.group(1)}"


def _qt_prefix() -> Path:
    out = subprocess.run(["brew", "--prefix", "qt@5"], capture_output=True, text=True)
    prefix = out.stdout.strip()
    if not prefix:
        raise SystemExit("Homebrew qt@5 not found; needed to bundle Qt frameworks")
    return Path(prefix)


def _copy_missing_framework_deps(frameworks: Path, qt_prefix: Path) -> None:
    """Copy Homebrew dylibs macdeployqt missed (e.g. libbrotlicommon, libsharpyuv).

    macdeployqt deploys the direct Homebrew deps of the Qt frameworks but skips
    some second-level ones. Scan every bundled dylib's @rpath references and
    copy whatever is still missing from the Homebrew library dirs next to the
    Qt install.
    """
    search_dirs: list[Path] = []
    for opt in ("brotli", "webp", "jpeg-turbo", "libpng", "freetype", "glib",
                "gettext", "lz4", "xz", "zstd", "pcre2", "md4c", "tiff"):
        out = subprocess.run(["brew", "--prefix", opt], capture_output=True, text=True)
        p = out.stdout.strip()
        if p:
            search_dirs.append(Path(p) / "lib")
    search_dirs.append(qt_prefix / "lib")
    search_dirs.append(Path("/opt/homebrew/lib"))

    def locate(name: str) -> Path | None:
        for d in search_dirs:
            candidate = d / name
            if candidate.is_file():
                return candidate
        return None

    for _round in range(4):
        missing: dict[str, Path] = {}
        for lib in list(frameworks.glob("*.dylib")) + list(frameworks.glob("*.framework")):
            libs = [lib] if lib.is_file() else []
            if lib.is_dir():
                for sub in lib.rglob("*"):
                    if sub.is_file() and sub.suffix in ("", ".dylib") and "Versions" in str(sub):
                        libs.append(sub)
            for path in libs:
                if not path.is_file():
                    continue
                out = subprocess.run(["otool", "-L", str(path)], capture_output=True, text=True).stdout
                for line in out.splitlines()[1:]:
                    ref = line.strip().split(" ", 1)[0]
                    if ref.startswith("@rpath/"):
                        dep = Path(ref).name
                        if not (frameworks / dep).exists() and dep not in missing:
                            src = locate(dep)
                            if src is None:
                                raise SystemExit(f"cannot locate bundled dependency {dep} (needed by {path.name})")
                            missing[dep] = src
        if not missing:
            return
        for dep, src in missing.items():
            shutil.copy2(src, frameworks / dep)
            subprocess.run(["install_name_tool", "-id", f"@rpath/{dep}", str(frameworks / dep)], check=True)
            print(f"  copied missing dependency {dep}")


def _fix_remaining_qt_paths(exe_dir: Path, qt_prefix: Path) -> None:
    """Rewrite any absolute Homebrew Qt references macdeployqt did not touch.

    Plugins are passed to macdeployqt via -executable=, but if any Mach-O still
    carries /opt/homebrew/... load commands (or Homebrew LC_RPATH entries), the
    bundle would break outside this machine. This pass is a deterministic
    safety net; it also makes sure plugin dylibs can resolve @rpath Qt refs
    from MacOS/plugins.
    """
    qt_real = Path(os.path.realpath(qt_prefix))
    frameworks = exe_dir.parent / "Frameworks"

    def replace_path(text: str) -> str | None:
        if not (text.startswith(str(qt_prefix)) or text.startswith(str(qt_real))):
            return None
        # /opt/homebrew/opt/qt@5/lib/QtCore.framework/Versions/5/QtCore
        # -> @rpath/QtCore.framework/Versions/5/QtCore
        tail = text.split("/lib/", 1)[1] if "/lib/" in text else Path(text).name
        return f"@rpath/{tail}"

    macho_files = [p for p in exe_dir.rglob("*") if p.is_file() and _is_macho(p)]
    for path in macho_files:
        out = subprocess.run(["otool", "-L", str(path)], capture_output=True, text=True).stdout
        for line in out.splitlines()[1:]:
            ref = line.strip().split(" ", 1)[0]
            new = replace_path(ref)
            if new and new != ref:
                subprocess.run(["install_name_tool", "-change", ref, new, str(path)], check=True)
        # swap Homebrew rpath entries for bundle-relative ones
        out = subprocess.run(["otool", "-l", str(path)], capture_output=True, text=True).stdout
        rpaths = re.findall(r"path (\S+)", out)
        for rp in rpaths:
            if rp.startswith(str(qt_prefix)) or rp.startswith(str(qt_real)) or "/opt/homebrew" in rp:
                subprocess.run(["install_name_tool", "-delete_rpath", rp, str(path)], check=False)
        needed = "@loader_path/../../Frameworks" if path.parent.name == "plugins" else "@loader_path/../Frameworks"
        out = subprocess.run(["otool", "-l", str(path)], capture_output=True, text=True).stdout
        have = re.findall(r"path (\S+)", out)
        if not any(rp in have for rp in (needed, "@executable_path/../Frameworks")):
            subprocess.run(["install_name_tool", "-add_rpath", needed, str(path)], check=False)
    # the app-level Frameworks dir must exist with content for @rpath to resolve
    if not frameworks.is_dir() or not any(frameworks.iterdir()):
        raise SystemExit("Contents/Frameworks is empty; Qt frameworks were not bundled")


def _is_macho(path: Path) -> bool:
    try:
        out = subprocess.run(["file", "-b", str(path)], capture_output=True, text=True, timeout=10).stdout
        return "Mach-O" in out
    except Exception:  # noqa: BLE001
        return False


def build_app_bundle(ugene_build: Path, skip_qt_deploy: bool) -> None:
    """Assemble UGENE.app from the built dist tree (official bundle recipe)."""
    app = DIST / "UGENE" / "UGENE.app"
    exe_dir = app / "Contents" / "MacOS"
    (app / "Contents" / "Frameworks").mkdir(parents=True)
    (app / "Contents" / "Resources").mkdir(parents=True)
    exe_dir.mkdir(parents=True)

    # Resources: icons + Info.plist with the real version substituted.
    for icns in ("ugene-doc.icns", "ugeneui.icns"):
        shutil.copy2(UGENE_SRC / "src" / "ugeneui" / "images" / icns, app / "Contents" / "Resources" / icns)
    plist = (UGENE_SRC / "etc" / "script" / "mac" / "dmg" / "Info.plist").read_text(encoding="utf-8")
    plist = plist.replace("${UGENE_VERSION}", ugene_version_from_cmake())
    (app / "Contents" / "Info.plist").write_text(plist, encoding="utf-8")

    # Executables + core libraries + plugins, all next to the binaries.
    for binary in ("ugeneui", "ugenem", "ugenecl", "plugins_checker"):
        src = ugene_build / binary
        if not src.is_file():
            raise SystemExit(f"missing built binary: {src}")
        shutil.copy2(src, exe_dir / binary)
        (exe_dir / binary).chmod(0o755)
    for lib in CORE_LIBS:
        src = ugene_build / f"lib{lib}.dylib"
        if not src.is_file():
            raise SystemExit(f"missing built library: {src}")
        shutil.copy2(src, exe_dir / src.name)
    plugins_src = ugene_build / "plugins"
    plugins_dst = exe_dir / "plugins"
    plugins_dst.mkdir()
    shipped = []
    for desc in sorted(plugins_src.glob("*.plugin")):
        plugin_id = desc.stem
        if plugin_id in DEV_PLUGINS:
            continue
        dylib = plugins_src / f"lib{plugin_id}.dylib"
        license_ = plugins_src / f"{plugin_id}.license"
        if not dylib.is_file() or not license_.is_file():
            print(f"  [warn] skipping incomplete plugin {plugin_id}")
            continue
        shutil.copy2(dylib, plugins_dst / dylib.name)
        shutil.copy2(desc, plugins_dst / desc.name)
        shutil.copy2(license_, plugins_dst / license_.name)
        shipped.append(plugin_id)
    print(f"shipped {len(shipped)} plugins (skipped developer plugins: {sorted(DEV_PLUGINS)})")

    # Data directory and translations live next to the executables too.
    if (UGENE_SRC / "data").is_dir():
        copy_tree(UGENE_SRC / "data", exe_dir / "data")
    for qm in ugene_build.glob("transl_*.qm"):
        shutil.copy2(qm, exe_dir / qm.name)

    # Relocate UGENE's own dylibs (@rpath -> @loader_path), then bring in Qt.
    fix_rpath = UGENE_SRC / "etc" / "script" / "mac" / "fix-rpath.sh"
    run(["bash", fix_rpath, exe_dir])
    if not skip_qt_deploy:
        macdeployqt = shutil.which("macdeployqt")
        if macdeployqt is None:
            qt_prefix = subprocess.run(["brew", "--prefix", "qt@5"], capture_output=True, text=True).stdout.strip()
            macdeployqt = f"{qt_prefix}/bin/macdeployqt" if qt_prefix else "macdeployqt"
        cmd = [macdeployqt, str(app), "-no-strip",
               "-executable=" + str(exe_dir / "ugeneui"),
               "-executable=" + str(exe_dir / "ugenecl"),
               "-executable=" + str(exe_dir / "ugenem"),
               "-executable=" + str(exe_dir / "plugins_checker")]
        # UGENE plugins are dlopen'd dylibs, not known bundle plugin types;
        # pass them too so their Qt references get rewritten.
        for dylib in sorted((exe_dir / "plugins").glob("lib*.dylib")):
            cmd.append("-executable=" + str(dylib))
        run(cmd)
        _copy_missing_framework_deps(app / "Contents" / "Frameworks", _qt_prefix())
        _fix_remaining_qt_paths(exe_dir, _qt_prefix())
    # Signing is done at the end of main() once every file is copied into the
    # bundle: a later copy (e.g. workflow samples into Contents/MacOS/data)
    # would otherwise invalidate the resource seal.
    print("UGENE.app assembled (signing happens at the end of assembly)")


def write_root_scripts(dist: Path) -> None:
    """Write .command (double-click) and .sh (terminal) launchers at the package root."""
    ug_app = "$HERE/UGENE/UGENE.app/Contents/MacOS"

    body: dict[str, str] = {}
    body["start-ugene-opencloning"] = (
        "# Portable UGENE + OpenCloning launcher.\n"
        'UGENE_DIR="$HERE/UGENE"\n'
        'EXE="$UGENE_DIR/UGENE.app/Contents/MacOS/ugeneui"\n'
        'if [ ! -x "$EXE" ]; then echo "UGENE GUI not found: $EXE" >&2; exit 127; fi\n'
        "# The shipped UGENE.ini is plain-text QSettings INI (shared with Linux);\n"
        "# UGENE would otherwise use the macOS native plist format for it.\n"
        'export UGENE_FORCE_INI_FORMAT=1\n'
        'export UGENE_WORKFLOW_OUTPUT_DIR="$HERE/workflow_output"\n'
        'mkdir -p "$UGENE_WORKFLOW_OUTPUT_DIR"\n'
        'cd "' + ug_app + '"\n'
        'exec ./ugeneui "$@" -workflow-output-dir "$UGENE_WORKFLOW_OUTPUT_DIR" --ini-file="$UGENE_DIR/UGENE.ini"\n'
    )
    body["start-opencloning-web"] = (
        'PY="$HERE/UGENE/opencloning/runtime/python/bin/python3"\n'
        'if [ ! -x "$PY" ]; then echo "[OpenCloning web] bundled python not found: $PY" >&2; exit 127; fi\n'
        'exec "$PY" "$HERE/UGENE/opencloning/web/opencloning_web.py" "$@"\n'
    )
    body["start-opencloning-mcp"] = (
        'PY="$HERE/UGENE/opencloning/runtime/python/bin/python3"\n'
        'if [ ! -x "$PY" ]; then echo "[OpenCloning MCP] bundled python not found: $PY" >&2; exit 127; fi\n'
        'cd "$HERE/UGENE/opencloning/mcp"\n'
        'export OPENCLONING_MCP_PORT="${OPENCLONING_MCP_PORT:-8002}"\n'
        'echo "Starting OpenCloning MCP server at http://localhost:${OPENCLONING_MCP_PORT}/mcp"\n'
        'echo "Keep this terminal open while using MCP. Press Ctrl+C to stop."\n'
        'exec "$PY" -m opencloning_mcp.server "$@"\n'
    )
    body["install-vector-design-skills"] = (
        'SKILLS="$HERE/UGENE/opencloning/skill"\n'
        'for name in vector-design plasmid-map; do\n'
        '  if [ ! -f "$SKILLS/$name/SKILL.md" ]; then\n'
        '    echo "[skills] $name source not found under $SKILLS" >&2\n'
        '    exit 1\n'
        '  fi\n'
        'done\n'
        'DEST="$HOME/.agents/skills"\n'
        'mkdir -p "$DEST/vector-design" "$DEST/plasmid-map"\n'
        'cp -a "$SKILLS/vector-design/." "$DEST/vector-design/"\n'
        'cp -a "$SKILLS/plasmid-map/." "$DEST/plasmid-map/"\n'
        'echo "Installed vector-design and plasmid-map skills to: $DEST"\n'
        'echo "Restart ZCode / your agent to pick up the skills."\n'
        'if [ -t 0 ]; then read -r -p "Press Enter to close..." _; fi\n'
    )
    body["configure-zcode-mcp"] = (
        'PY="$HERE/UGENE/opencloning/runtime/python/bin/python3"\n'
        'if [ ! -x "$PY" ]; then echo "[OpenCloning MCP] bundled python not found: $PY" >&2; exit 127; fi\n'
        'exec "$PY" "$HERE/UGENE/opencloning/mcp/register_zcode_mcp.py" "$@"\n'
    )
    body["configure-vscode-mcp"] = (
        'PY="$HERE/UGENE/opencloning/runtime/python/bin/python3"\n'
        'if [ ! -x "$PY" ]; then echo "[OpenCloning MCP] bundled python not found: $PY" >&2; exit 127; fi\n'
        'exec "$PY" "$HERE/UGENE/opencloning/mcp/register_vscode_mcp.py" "$@"\n'
    )
    body["create-shortcuts"] = (
        'PY="$HERE/UGENE/opencloning/runtime/python/bin/python3"\n'
        'if [ ! -x "$PY" ]; then echo "[shortcuts] bundled python not found: $PY" >&2; exit 127; fi\n'
        'exec "$PY" "$HERE/create_shortcuts_macos.py" "$@"\n'
    )
    body["UGENE-OpenCloning-Launcher"] = (
        'PY="$HERE/UGENE/opencloning/runtime/python/bin/python3"\n'
        'if [ ! -x "$PY" ]; then echo "[launcher] bundled python not found: $PY" >&2; exit 127; fi\n'
        'exec "$PY" "$HERE/UGENE/opencloning/launcher/Launcher.py" --root "$HERE" "$@"\n'
    )

    header = (
        "#!/usr/bin/env bash\n"
        "set -euo pipefail\n"
        'HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"\n'
    )
    for name, text in body.items():
        write_script(dist / f"{name}.sh", header + text)
        # .command: double-clickable on macOS (opens Terminal.app)
        write_script(dist / f"{name}.command", header + text)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--force", action="store_true", help="Delete existing dist output first")
    ap.add_argument("--ugene-build", default=str(DEFAULT_UGENE_BUILD),
                    help="Built UGENE dist directory (arm64) to package")
    ap.add_argument("--python-runtime", default=str(DEFAULT_PY_RUNTIME),
                    help="macOS arm64 standalone Python runtime with opencloning installed")
    ap.add_argument("--skip-qt-deploy", action="store_true",
                    help="Skip macdeployqt (Qt must be bundled some other way)")
    args = ap.parse_args()

    ugene_build = Path(args.ugene_build)
    py_rt = Path(args.python_runtime)
    if not (ugene_build / "ugeneui").is_file() or not (ugene_build / "ugenecl").is_file():
        print(f"UGENE arm64 build not found or incomplete: {ugene_build}", file=sys.stderr)
        print("run scripts/build_ugene_source_macos.sh first", file=sys.stderr)
        return 2
    if not (py_rt / "bin" / "python3").is_file():
        print(f"macOS Python runtime not found: {py_rt}", file=sys.stderr)
        return 2
    if DIST.exists():
        if not args.force:
            print(f"{DIST} exists; pass --force to rebuild it", file=sys.stderr)
            return 2
        shutil.rmtree(DIST)

    DIST.mkdir(parents=True)
    print(f"assembling UGENE.app from {ugene_build}")
    build_app_bundle(ugene_build, args.skip_qt_deploy)
    ug = DIST / "UGENE"
    oc = ug / "opencloning"

    print("copying bundled macOS Python runtime and bridge")
    copy_tree(py_rt, oc / "runtime" / "python")
    (oc / "bridge").mkdir(parents=True, exist_ok=True)
    for name in ("oc-bridge", "opencloning_bridge.py", "send_web.py", "sanitize_ugene_ini.py"):
        shutil.copy2(ROOT / "bridge" / name, oc / "bridge" / name)
        (oc / "bridge" / name).chmod(0o755)

    print("installing UGENE configs, workflows and examples")
    (ug / "CustomExternalToolConfig").mkdir(parents=True, exist_ok=True)
    shutil.copy2(
        ROOT / "config" / "macos" / "CustomExternalToolConfig" / "opencloning_bridge.xml",
        ug / "CustomExternalToolConfig" / "opencloning_bridge.xml",
    )
    (ug / "ExternalToolConfig").mkdir(parents=True, exist_ok=True)
    for etc in sorted((ROOT / "config" / "ExternalToolConfig").glob("*.etc")):
        shutil.copy2(etc, ug / "ExternalToolConfig" / etc.name)
    (oc / "workflows").mkdir(parents=True, exist_ok=True)
    samples_dir = ug / "UGENE.app" / "Contents" / "MacOS" / "data" / "workflow_samples" / "OpenCloning"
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

    print("installing UGENE.ini (Geneious theme, first-launch dialogs pre-seeded)")
    shutil.copy2(ROOT / "config" / "macos" / "UGENE.ini", ug / "UGENE.ini")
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
    shutil.copy2(ROOT / "config" / "portable" / "create_shortcuts_macos.py", DIST / "create_shortcuts_macos.py")
    (DIST / "create_shortcuts_macos.py").chmod(0o755)
    if (ROOT / "manual").is_dir():
        copy_tree(ROOT / "manual", DIST / "manual")

    print("writing macOS launcher scripts")
    write_root_scripts(DIST)

    # strip any stray caches
    for cache in list(DIST.rglob("__pycache__")):
        shutil.rmtree(cache, ignore_errors=True)
    for pyc in list(DIST.rglob("*.pyc")):
        pyc.unlink(missing_ok=True)
    for ds_store in list(DIST.rglob(".DS_Store")):
        ds_store.unlink(missing_ok=True)

    # ARM64 macOS refuses to run unsigned Mach-O; sign the whole bundle ad hoc
    # as the final step (--deep signs every nested binary and seals resources;
    # install_name_tool invalidated the original signatures).
    app = ug / "UGENE.app"
    run(["codesign", "--force", "--deep", "--sign", "-", str(app)])
    print("UGENE.app ad-hoc signed")

    print(f"macOS portable package ready: {DIST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
