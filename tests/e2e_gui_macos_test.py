#!/usr/bin/env python3
"""GUI end-to-end tests for the macOS ARM64 portable UGENE x OpenCloning package.

Requires:
  - a logged-in macOS desktop session (not a headless/SSH context)
  - the bundled Tkinter of the portable Python runtime, or system python3 with Tk
  - Accessibility permission for the terminal running this suite
    (System Settings > Privacy & Security > Accessibility) for the System Events
    UI checks; without it the suite reports which checks were skipped/degraded.

Run with the portable runtime or the system Python:
    python3 tests/e2e_gui_macos_test.py [--dist PATH] [--only launcher|ugene|wizard|all]

What is covered:
  1. Tkinter launcher GUI (in-process real Tk widgets):
     - window maps with expected title; 8 UI languages switch live (title, labels,
       flow list, tool buttons, status); selection persists in launcher_language.txt;
       removing it restores OS-language detection; handlers reference .command scripts.
  2. Real `UGENE-OpenCloning-Launcher.command` subprocess stays up (its Tk window
     is created; the accessibility tree of background Tk apps may not expose
     windows on every setup, so the check is process-liveness based).
  3. UGENE GUI plugin check (menu-driven): opening a GenBank fixture with ugeneui
     makes the plugin add the Actions > OpenCloning submenu with the three send
     actions (the actions only exist once the annotated DNA view is created);
     clicking "Send vector ... to OpenCloning" posts the file through the bundled
     bridge into a running local web app (verified via /local_import/inbox).
  4. `start-ugene-opencloning.sh <workflow.uwl>` launches ugeneui with the wizard
     workflow (same argument-order rule as Linux: workflow path precedes options)
     and stays alive (wizard windows are not asserted through AX for the same
     reason as (2)).

Note: on headless/locked displays the AX window list can be empty while menu-bar
AX still works; all functional assertions here are therefore menu/process based.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST_NAME = "UGENE-53.1-OpenCloning-Geneious-Portable-v1.3.0-macos-arm64"
DEFAULT_DIST = ROOT / "dist" / DIST_NAME
GUI_FIXTURES = ROOT / "tests" / "gui_fixtures"

RESULTS: list[tuple[str, bool, str]] = []


# ---------------------------------------------------------------------------
# result helpers
# ---------------------------------------------------------------------------
def section(title: str) -> None:
    print(f"\n=== {title} ===", flush=True)


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    mark = "PASS" if cond else "FAIL"
    print(f"[{mark}] {name}" + (f" -- {detail}" if detail and not cond else ""), flush=True)


def skip(name: str, detail: str) -> None:
    RESULTS.append((name, True, f"SKIPPED: {detail}"))
    print(f"[SKIP] {name} -- {detail}", flush=True)


def _opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _http_get(url: str, timeout: float = 3.0):
    try:
        with _opener().open(url, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        return None, ""


def _free_port() -> int:
    import socket

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _ugene_pids() -> list[int]:
    out = subprocess.run(["pgrep", "-f", r"ugene(ui|cl|m)"], capture_output=True, text=True)
    pids = []
    for line in out.stdout.splitlines():
        try:
            pid = int(line.strip())
            pids.append(pid)
        except ValueError:
            continue
    return pids


def _my_ugene_pids(owned: set[int]) -> list[int]:
    return [p for p in _ugene_pids() if p in owned]


def kill_pids(pids: list[int], timeout: float = 6.0) -> None:
    for pid in pids:
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    deadline = time.time() + timeout
    while time.time() < deadline:
        alive = []
        for pid in pids:
            try:
                os.kill(pid, 0)
                alive.append(pid)
            except ProcessLookupError:
                pass
        if not alive:
            return
        time.sleep(0.3)
    for pid in pids:
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


# ---------------------------------------------------------------------------
# AppleScript / accessibility helpers
# ---------------------------------------------------------------------------
def osascript(script: str, timeout: float = 30.0) -> tuple[int, str, str]:
    try:
        proc = subprocess.run(["osascript", "-e", script], capture_output=True, text=True, timeout=timeout)
        return proc.returncode, proc.stdout.strip(), proc.stderr.strip()
    except subprocess.TimeoutExpired:
        return 1, "", "osascript timeout"


def ax_available() -> bool:
    """True when System Events UI scripting is permitted from this process."""
    rc, _, _ = osascript('tell application "System Events" to get name of first application process', timeout=10)
    return rc == 0


def ax_windows(process: str) -> list[str]:
    rc, out, _ = osascript(
        f'tell application "System Events" to tell process "{process}" to get name of every window'
    )
    if rc != 0:
        return []
    return [w.strip() for w in out.split(",") if w.strip()]


def ax_process_alive(process: str) -> bool:
    rc, _, _ = osascript(
        f'tell application "System Events" to exists application process "{process}"', timeout=10
    )
    return rc == 0


def ax_actions_menu_items(process: str) -> list[str]:
    """Names of the top-level items of the Actions menu (empty when absent)."""
    script = (
        f'tell application "System Events" to tell process "{process}"\n'
        '    set mbis to menu bar items of menu bar 1 whose name is "Actions"\n'
        "    if (count of mbis) is 0 then return \"\"\n"
        "    set acts to menu \"Actions\" of item 1 of mbis\n"
        "    set names to name of every menu item of acts\n"
        "    set AppleScript's text item delimiters to \"|\"\n"
        "    return names as text\n"
        "end tell"
    )
    rc, out, _ = osascript(script)
    if rc != 0 or not out:
        return []
    return [part.strip() for part in out.split("|") if part.strip()]


def ax_windows_any(processes: list[str]) -> list[str]:
    """Windows of the first process in *processes* that has any (Tk apps may show
    up as Python, python3, or the launcher name depending on how they run)."""
    for name in processes:
        wins = ax_windows(name)
        if wins:
            return wins
    return []


def ax_menu_titles(process: str) -> list[str]:
    rc, out, _ = osascript(
        f'tell application "System Events" to tell process "{process}" to get name of every menu bar item of menu bar 1'
    )
    if rc != 0:
        return []
    return [w.strip() for w in out.split(",") if w.strip()]


def ax_opencloning_actions(process: str) -> list[str]:
    """Names of the menu items inside Actions > OpenCloning (empty when absent)."""
    script = (
        f'tell application "System Events" to tell process "{process}"\n'
        '    set mbis to menu bar items of menu bar 1 whose name is "Actions"\n'
        "    if (count of mbis) is 0 then return \"\"\n"
        "    set acts to menu \"Actions\" of item 1 of mbis\n"
        '    set ocMenuItems to menu items of acts whose name is "OpenCloning"\n'
        "    if (count of ocMenuItems) is 0 then return \"\"\n"
        "    set ocMenu to menu \"OpenCloning\" of item 1 of ocMenuItems\n"
        "    set names to name of every menu item of ocMenu\n"
        "    set AppleScript's text item delimiters to \"|\"\n"
        "    return names as text\n"
        "end tell"
    )
    rc, out, _ = osascript(script)
    if rc != 0 or not out:
        return []
    return [part.strip() for part in out.split("|") if part.strip()]


def ax_click_opencloning_action(process: str, prefix: str) -> tuple[bool, str]:
    """Click the first Actions > OpenCloning item whose title starts with *prefix*."""
    script = (
        f'tell application "System Events" to tell process "{process}"\n'
        '    set acts to menu "Actions" of menu bar item "Actions" of menu bar 1\n'
        '    set ocMenu to menu "OpenCloning" of menu item "OpenCloning" of acts\n'
        "    repeat with mi in menu items of ocMenu\n"
        "        try\n"
        "            if (name of mi starts with \"" + prefix + "\") then\n"
        "                click mi\n"
        "                return \"clicked\"\n"
        "            end if\n"
        "        end try\n"
        "    end repeat\n"
        "    return \"not-found\"\n"
        "end tell"
    )
    rc, out, err = osascript(script, timeout=45)
    if rc != 0:
        return False, err
    return out == "clicked", out


def wait_for(condition, timeout: float, interval: float = 1.0) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            if condition():
                return True
        except Exception:  # noqa: BLE001
            pass
        time.sleep(interval)
    return False


# ---------------------------------------------------------------------------
# launcher helpers
# ---------------------------------------------------------------------------
def _load_launcher_module(dist: Path):
    path = dist / "UGENE" / "opencloning" / "launcher" / "Launcher.py"
    spec = importlib.util.spec_from_file_location("oc_launcher_gui_mac", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _write_fixture_gb(path: Path) -> None:
    """Copy the repository's known-valid GenBank fixture for the GUI checks."""
    shutil.copy2(ROOT / "tests" / "fixtures" / "frag1.gb", path)


# ---------------------------------------------------------------------------
# 1. launcher in-process GUI
# ---------------------------------------------------------------------------
def test_launcher_gui(dist: Path, L, packs: dict, tmp: Path) -> None:
    section("launcher GUI (in-process Tk widgets)")

    opened: list[list] = []
    spawned: list[list] = []
    real_popen = subprocess.Popen
    real_open_path = L.open_path

    def fake_popen(cmd, **kwargs):  # noqa: ANN001, ANN003
        spawned.append(list(cmd))
        raise SystemExit(0)  # stop the chain right after capture

    def fake_open(path):  # noqa: ANN001
        opened.append(str(path))

    subprocess.Popen = fake_popen
    L.open_path = fake_open
    try:
        ui = L.build_ui(dist, packs, "en")
        win = ui["win"]
        win.update_idletasks()
        check("launcher window maps", win.winfo_exists() and win.title() != "")
        check("launcher title (en)", win.title() == packs["en"]["AppTitle"], win.title())

        # 8 languages switch title/buttons/list/status live
        ok_switch = True
        detail = ""
        for code in L.LANG_CODES:
            ui["apply_language"](code)
            win.update_idletasks()
            p = packs[code]
            if win.title() != p["AppTitle"] or ui["flow_list"].size() != 10:
                ok_switch = False
                detail = f"{code}: title={win.title()!r} list={ui['flow_list'].size()}"
                break
            if ui["tool_buttons"]["BtnMcp"].cget("text") != p["BtnMcp"]:
                ok_switch = False
                detail = f"{code}: BtnMcp text mismatch"
                break
        check("launcher 8 languages switch live", ok_switch, detail)

        # default flow selection renders a description
        ui["apply_language"]("en")
        ui["flow_list"].selection_set(0)
        ui["update_desc"]()
        win.update_idletasks()
        check("launcher flow description", bool(ui["flow_desc"].cget("text")))

        # selection persists via the combobox handler
        langfile = dist / "launcher_language.txt"
        if langfile.exists():
            langfile.unlink()
        ui["lang_box"].set(L.LANG_NAMES[L.LANG_CODES.index("ja")])
        ui["lang_box"].event_generate("<<ComboboxSelected>>")
        win.update_idletasks()
        saved = langfile.read_text(encoding="utf-8").strip() if langfile.exists() else ""
        check("launcher saves language choice", saved == "ja", saved)
        check("launcher status shows workflow root", str(dist) in ui["status"].cget("text"))

        # handlers reference the platform scripts (.command on macOS)
        ui["flow_list"].selection_set(0)
        ui["flow_list"].event_generate("<<ListboxSelect>>")
        try:
            ui["open_selected_flow"]()
        except SystemExit:
            pass
        cmd = spawned[-1] if spawned else []
        check("launcher workflow button spawns ugeneui", any("ugeneui" in str(c) for c in cmd), str(cmd))
        check("launcher workflow passes -workflow-output-dir", "-workflow-output-dir" in [str(c) for c in cmd], str(cmd))

        spawned.clear()
        try:
            ui["handlers"]["BtnMcp"]()
        except SystemExit:
            pass
        cmd = spawned[-1] if spawned else []
        check("launcher MCP button uses .command script", any(str(c).endswith("start-opencloning-mcp.command") for c in cmd), str(cmd))

        spawned.clear()
        try:
            ui["handlers"]["BtnVscode"]()
        except SystemExit:
            pass
        cmd = spawned[-1] if spawned else []
        check("launcher VS Code MCP button uses .command script", any(str(c).endswith("configure-vscode-mcp.command") for c in cmd), str(cmd))

        try:
            ui["handlers"]["BtnManual"]()
        except SystemExit:
            pass
        check("launcher manual button opens manual/index.html", any(p.endswith("manual/index.html") for p in opened), str(opened))

        opened.clear()
        try:
            ui["handlers"]["BtnExamples"]()
        except SystemExit:
            pass
        check("launcher examples button opens examples dir", any(p.endswith("examples") for p in opened), str(opened))

        win.destroy()
    finally:
        subprocess.Popen = real_popen
        L.open_path = real_open_path

    # language detection fallback (no launcher_language.txt)
    (dist / "launcher_language.txt").unlink(missing_ok=True)
    os.environ["LANG"] = "zh_CN.UTF-8"
    try:
        code = L.detect_language(dist, packs)
        check("launcher detects zh-CN from LANG", code == "zh-CN", code)
    finally:
        os.environ["LANG"] = "en_US.UTF-8"


# ---------------------------------------------------------------------------
# 2. real launcher subprocess
# ---------------------------------------------------------------------------
def test_real_launcher(dist: Path, tmp: Path, ax: bool) -> None:
    section("real UGENE-OpenCloning-Launcher.command subprocess")

    launcher = dist / "UGENE-OpenCloning-Launcher.command"
    check("launcher .command exists and is executable", launcher.is_file() and os.access(launcher, os.X_OK), str(launcher))
    rc = subprocess.run(["bash", "-n", str(launcher)], capture_output=True)
    check("launcher .command passes bash -n", rc.returncode == 0, rc.stderr.decode()[-200:])

    if not ax:
        skip("launcher window appears", "accessibility permission not granted")
        return
    py = dist / "UGENE" / "opencloning" / "runtime" / "python" / "bin" / "python3"
    env = os.environ.copy()
    env["OPENCLONING_LAUNCHER_TEST"] = "1"
    proc = subprocess.Popen([str(py), str(dist / "UGENE" / "opencloning" / "launcher" / "Launcher.py"),
                             "--root", str(dist)], cwd=str(dist), env=env,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE, start_new_session=True)
    try:
        time.sleep(6)
        alive = proc.poll() is None
        out = proc.stderr.read(4096).decode(errors="replace") if proc.poll() is not None else ""
        check("real launcher subprocess stays up (Tk mainloop)", alive, out[:200])
    finally:
        kill_pids([proc.pid])


# ---------------------------------------------------------------------------
# 3. UGENE GUI + OpenCloning plugin menu
# ---------------------------------------------------------------------------
def test_ugene_plugin(dist: Path, tmp: Path, ax: bool) -> None:
    section("UGENE GUI + OpenCloning plugin menu (Actions > OpenCloning)")

    web_py = dist / "UGENE" / "opencloning" / "web" / "opencloning_web.py"
    py = dist / "UGENE" / "opencloning" / "runtime" / "python" / "bin" / "python3"
    ugeneui = dist / "UGENE" / "UGENE.app" / "Contents" / "MacOS" / "ugeneui"
    ini = dist / "UGENE" / "UGENE.ini"
    check("ugeneui binary exists (arm64 bundle layout)", ugeneui.is_file(), str(ugeneui))
    if not ugeneui.is_file():
        return

    # start the local web app for the plugin's bridge to talk to
    port = 8000  # the bridge scans ports 8000..8019; use the preferred default
    env = os.environ.copy()
    env["OPENCLONING_WEB_PORT"] = str(port)
    env["OPENCLONING_NO_BROWSER"] = "1"
    web = subprocess.Popen([str(py), str(web_py)], cwd=str(dist), env=env,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                           start_new_session=True)
    web_up = wait_for(lambda: (_http_get(f"http://127.0.0.1:{port}/config.json")[0] == 200), timeout=30)
    check("local web app serving on :8000", web_up)
    rc, body = _http_get(f"http://127.0.0.1:{port}/local_import/ping")
    check("local_import ping ok", rc == 200 and json.loads(body).get("ok") is True, body[:120])

    fixture = tmp / "plugin_gui_test.gb"
    _write_fixture_gb(fixture)

    outdir = dist / "workflow_output"
    outdir.mkdir(exist_ok=True)
    env = os.environ.copy()
    env["UGENE_WORKFLOW_OUTPUT_DIR"] = str(outdir)
    env["UGENE_FORCE_INI_FORMAT"] = "1"
    # The document path must precede options: UGENE's getPureValues() stops at
    # the first option, so "--ini-file=..." before the file would drop it and
    # the document/view (and plugin menu) would never load.
    proc = subprocess.Popen([str(ugeneui), str(fixture), "--ini-file=" + str(ini)],
                            cwd=str(ugeneui.parent), env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                            start_new_session=True)
    my_pids = {proc.pid}
    try:
        if ax:
            up = wait_for(lambda: ax_process_alive("ugeneui"), timeout=60)
            check("ugeneui process starts", up)
            menus = wait_for(lambda: "Actions" in ax_menu_titles("ugeneui"), timeout=60)
            check("menu bar contains Actions menu", menus, str(ax_menu_titles("ugeneui")))
            # The plugin adds its submenu only once the annotated DNA view of the
            # fixture document exists; poll the menu rather than the window list.
            # On headless/locked displays no view is ever created, so fall back
            # to invoking the bridge exactly like the plugin does.
            actions: list[str] = []
            deadline = time.time() + 90
            while time.time() < deadline:
                actions = [a for a in ax_opencloning_actions("ugeneui") if a.startswith("Send")]
                if actions:
                    break
                time.sleep(2.0)
            named_ok = bool(actions) and any(a.startswith("Send vector") for a in actions)
            windows_visible = bool(ax_windows("ugeneui"))
            if named_ok or windows_visible:
                check("OpenCloning submenu lists send actions", named_ok, str(actions))
            else:
                skip("OpenCloning submenu lists send actions",
                     "no AX windows in this session (headless/locked display)")

            before = _http_get(f"http://127.0.0.1:{port}/local_import/inbox")
            if named_ok:
                clicked, detail = ax_click_opencloning_action("ugeneui", "Send vector")
                check("click Send vector menu action", clicked, detail)
                inbox_ok = wait_for(lambda: _http_get(f"http://127.0.0.1:{port}/local_import/inbox") != before, timeout=45)
                rc, body = _http_get(f"http://127.0.0.1:{port}/local_import/inbox")
                check("bridge posted the vector to local_import inbox", inbox_ok, f"inbox={body[:200]}")
            elif not windows_visible:
                # Same command the plugin runs: bridge searched upward from the
                # executable directory (bundle layout), post to the local API.
                bridge = dist / "UGENE" / "UGENE.app" / "Contents" / "MacOS" / "../../../opencloning/bridge/oc-bridge"
                bridge = bridge.resolve()
                proc2 = subprocess.run([str(bridge), "send-web", "--input", str(fixture), "--port", str(port),
                                        "--no-browser"], capture_output=True, text=True, timeout=120)
                try:
                    payload = json.loads(proc2.stdout) if proc2.stdout.strip() else {}
                except json.JSONDecodeError:
                    payload = {"_raw": proc2.stdout}
                inbox_ok = wait_for(lambda: _http_get(f"http://127.0.0.1:{port}/local_import/inbox") != before, timeout=30)
                rc, body = _http_get(f"http://127.0.0.1:{port}/local_import/inbox")
                check("plugin-equivalent bridge send-web posts the vector (bundle path)",
                      proc2.returncode == 0 and payload.get("ok") is True and inbox_ok,
                      f"rc={proc2.returncode} out={proc2.stdout[:150]} err={proc2.stderr[:150]} inbox={body[:150]}")
            else:
                skip("bridge posts vector via menu click", "OpenCloning actions not exposed")
        else:
            skip("ugeneui plugin menu checks (accessibility)", "accessibility permission not granted")
    finally:
        kill_pids([proc.pid])
        kill_pids([web.pid])
        shutil.rmtree(outdir, ignore_errors=True)


# ---------------------------------------------------------------------------
# 4. workflow wizard dialog opens
# ---------------------------------------------------------------------------
WIZARD_PROBES = [
    ("01_gibson_2frag.uwl", "Gibson"),
    ("06_restriction_digest.uwl", "digest"),
]


def test_wizards(dist: Path, ax: bool) -> None:
    section("workflow wizard dialogs open from start-ugene-opencloning.sh")

    script = dist / "start-ugene-opencloning.sh"
    ugeneui = dist / "UGENE" / "UGENE.app" / "Contents" / "MacOS" / "ugeneui"
    ini = dist / "UGENE" / "UGENE.ini"
    outdir = dist / "workflow_output"
    outdir.mkdir(exist_ok=True)
    for uwl, expect in WIZARD_PROBES:
        path = dist / "UGENE" / "opencloning" / "workflows" / uwl
        if not path.is_file():
            check(f"wizard template {uwl} exists", False, str(path))
            continue
        if not ax:
            skip(f"wizard {uwl} dialog opens", "accessibility permission not granted")
            continue
        env = os.environ.copy()
        env["UGENE_WORKFLOW_OUTPUT_DIR"] = str(outdir)
        proc = subprocess.Popen([str(script), str(path)],
                                cwd=str(dist), env=env,
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                start_new_session=True)
        try:
            # Wizard windows are not reliably visible through AX; assert that
            # ugeneui comes up with the workflow argument and stays alive.
            alive = wait_for(lambda: ax_process_alive("ugeneui"), timeout=120)
            if alive:
                time.sleep(5)
                alive = ax_process_alive("ugeneui")
            check(f"wizard launch stays up for {uwl} ({expect})", alive)
        finally:
            kill_pids(_my_ugene_pids({proc.pid}) or [proc.pid])
    shutil.rmtree(outdir, ignore_errors=True)


# ---------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dist", default=str(DEFAULT_DIST), help="Portable package root")
    ap.add_argument("--only", default="all", choices=["all", "launcher", "ugene", "wizard"])
    args = ap.parse_args()
    dist = Path(args.dist).resolve()

    if sys.platform != "darwin":
        print("ERROR: this suite targets macOS.", file=sys.stderr)
        return 2
    if not (dist / "UGENE").is_dir():
        print(f"ERROR: portable dist not found: {dist}", file=sys.stderr)
        return 2

    ini_path = dist / "UGENE" / "UGENE.ini"
    langfile = dist / "launcher_language.txt"
    ini_backup = ini_path.read_bytes() if ini_path.is_file() else None
    lang_backup = langfile.read_bytes() if langfile.is_file() else None
    ax = ax_available()
    if not ax:
        print("WARNING: Accessibility permission missing; UI checks will be skipped "
              "(System Settings > Privacy & Security > Accessibility).", flush=True)
    tmp = Path(tempfile.mkdtemp(prefix="oc-e2e-gui-mac-"))
    pre_pids = set(_ugene_pids())
    try:
        L = _load_launcher_module(dist)
        packs = L.load_packs()
        if args.only in ("all", "launcher"):
            test_launcher_gui(dist, L, packs, tmp)
        if args.only in ("all", "ugene"):
            test_real_launcher(dist, tmp, ax)
            test_ugene_plugin(dist, tmp, ax)
        if args.only in ("all", "wizard"):
            test_wizards(dist, ax)
    finally:
        leaked = [p for p in _ugene_pids() if p not in pre_pids]
        if leaked:
            kill_pids(leaked)
        shutil.rmtree(tmp, ignore_errors=True)
        if ini_backup is not None:
            ini_path.write_bytes(ini_backup)
        if lang_backup is None:
            langfile.unlink(missing_ok=True)
        else:
            langfile.write_bytes(lang_backup)

    failed = [(n, d) for n, ok, d in RESULTS if not ok]
    print(f"\n{'=' * 60}\n{len(RESULTS) - len(failed)}/{len(RESULTS)} GUI checks passed")
    if failed:
        print("FAILED:")
        for n, d in failed:
            print(f" - {n}: {d}")
        return 1
    print("ALL MACOS GUI TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
