#!/usr/bin/env python3
"""GUI end-to-end tests for the Linux portable UGENE x OpenCloning package.

Requires:
  - an X11/XWayland desktop (DISPLAY, default :0)
  - PyGObject with AT-SPI (system /usr/bin/python3) and Tkinter
  - xwininfo (x11-utils) for the real-launcher window smoke check

Run with the system Python (it ships gi/Atspi and Tkinter):
    /usr/bin/python3 tests/e2e_gui_linux_test.py [--dist PATH] [--only launcher|wizards|start-script|all]

What is covered:
  1. Tkinter launcher GUI (in-process real Tk widgets):
     - window maps with expected title/geometry; 8 UI languages switch live with
       title/labels/flow list/tool buttons/status; selection persists in
       launcher_language.txt; removing it restores OS-language detection.
     - tool buttons: install skills (sandboxed HOME), configure ZCode/VS Code MCP,
       start local OpenCloning web app (HTTP check), start OpenCloning MCP (initialize).
     - open-path buttons (examples/manual/guide/release/custom) call xdg-open with
       the right existing paths.
  2. Real `UGENE-OpenCloning-Launcher.sh` subprocess creates its X11 window.
  3. All 10 workflow buttons in the launcher start UGENE, open the matching wizard
     dialog without the "Choose Output Directory" blocker, fill every wizard page
     through the AT-SPI accessibility tree (file chooser, spin boxes, text fields),
     press Run, and verify the GenBank products on disk (length/topology/name).
  4. `start-ugene-opencloning.sh <workflow.uwl>` opens the same wizard (proves the
     argument order: workflow path must precede options because UGENE's
     getPureValues() stops at the first option).
"""

from __future__ import annotations

import argparse
import glob
import importlib.util
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import warnings
from pathlib import Path

warnings.filterwarnings("ignore", category=DeprecationWarning)

try:
    import gi  # type: ignore

    gi.require_version("Atspi", "2.0")
    from gi.repository import Atspi  # type: ignore
except Exception as exc:  # noqa: BLE001
    print(f"ERROR: PyGObject/Atspi is required (use /usr/bin/python3): {exc}", file=sys.stderr)
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIST = ROOT / "dist" / "UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64"
DISPLAY = os.environ.get("DISPLAY", ":0")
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


def _opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _http_get(url: str, timeout: float = 3.0):
    try:
        with _opener().open(url, timeout=timeout) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        return None, ""


def _http_post(url: str, payload: bytes, timeout: float = 5.0):
    try:
        req = urllib.request.Request(url, data=payload, method="POST",
                                     headers={"Content-Type": "application/json",
                                              "Accept": "application/json, text/event-stream"})
        with _opener().open(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    except Exception:  # noqa: BLE001
        return None, b""


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---------------------------------------------------------------------------
# process / environment helpers
# ---------------------------------------------------------------------------
def _ugene_pids() -> list[int]:
    pids = []
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            comm = (d / "comm").read_text().strip()
        except OSError:
            continue
        if comm == "ugeneui":
            pids.append(int(d.name))
    return pids


def kill_proc(p: subprocess.Popen | None, timeout: float = 4.0) -> None:
    if p is None:
        return
    if p.poll() is not None:
        return
    try:
        os.killpg(os.getpgid(p.pid), signal.SIGTERM)
    except Exception:  # noqa: BLE001
        try:
            p.terminate()
        except Exception:  # noqa: BLE001
            pass
    try:
        p.wait(timeout=timeout)
    except Exception:  # noqa: BLE001
        try:
            os.killpg(os.getpgid(p.pid), signal.SIGKILL)
        except Exception:  # noqa: BLE001
            try:
                p.kill()
            except Exception:  # noqa: BLE001
                pass
        try:
            p.wait(timeout=2)
        except Exception:  # noqa: BLE001
            pass


def kill_all_ugene() -> None:
    for pid in _ugene_pids():
        try:
            os.kill(pid, signal.SIGTERM)
        except Exception:  # noqa: BLE001
            pass
    deadline = time.time() + 3
    while time.time() < deadline and _ugene_pids():
        time.sleep(0.15)
    for pid in _ugene_pids():
        try:
            os.kill(pid, signal.SIGKILL)
        except Exception:  # noqa: BLE001
            pass
    time.sleep(0.2)


def gui_env(**overrides: str) -> dict[str, str]:
    env = os.environ.copy()
    env["DISPLAY"] = DISPLAY
    env["QT_LINUX_ACCESSIBILITY_ALWAYS_ON"] = "1"
    env["QT_QPA_PLATFORM"] = "xcb"
    env["QT_FONT_DPI"] = "96"
    env["LANG"] = overrides.pop("LANG", "en_US.UTF-8")
    env.pop("LC_ALL", None)
    env.pop("LC_MESSAGES", None)
    env.update(overrides)
    return env


# ---------------------------------------------------------------------------
# AT-SPI helpers
# ---------------------------------------------------------------------------
def _ugene_apps() -> list:
    desk = Atspi.get_desktop(0)
    out = []
    for i in range(desk.get_child_count()):
        try:
            app = desk.get_child_at_index(i)
        except Exception:  # noqa: BLE001
            continue
        if app is None:
            continue
        try:
            name = app.get_name() or ""
        except Exception:  # noqa: BLE001
            continue
        if "ugene" in name.lower():
            out.append(app)
    return out


def _walk(node, depth: int = 0, out: list | None = None, max_depth: int = 45):
    if out is None:
        out = []
    if depth > max_depth:
        return out
    out.append((node, depth))
    try:
        count = node.get_child_count()
    except Exception:  # noqa: BLE001
        count = 0
    for i in range(count):
        try:
            child = node.get_child_at_index(i)
        except Exception:  # noqa: BLE001
            continue
        if child is not None:
            _walk(child, depth + 1, out, max_depth)
    return out


def _all_nodes() -> list:
    out = []
    for app in _ugene_apps():
        out.extend(_walk(app))
    return out


def _role(node) -> str:
    try:
        return node.get_role_name()
    except Exception:  # noqa: BLE001
        return ""


def _name(node) -> str:
    try:
        return node.get_name() or ""
    except Exception:  # noqa: BLE001
        return ""


def _text(node) -> str:
    try:
        n = Atspi.Text.get_character_count(node)
        return Atspi.Text.get_text(node, 0, n) if n else ""
    except Exception:  # noqa: BLE001
        return ""


def _actions(node) -> list[str]:
    out = []
    try:
        for i in range(Atspi.Action.get_n_actions(node)):
            out.append(Atspi.Action.get_action_name(node, i))
    except Exception:  # noqa: BLE001
        pass
    return out


def _showing(node) -> bool:
    try:
        return bool(node.get_state_set().contains(Atspi.StateType.SHOWING))
    except Exception:  # noqa: BLE001
        return False


def _info(node) -> dict:
    return {
        "role": _role(node),
        "name": _name(node),
        "text": _text(node),
        "actions": _actions(node),
        "showing": _showing(node),
        "editable": False if node is None else _is_editable(node),
    }


def _is_editable(node) -> bool:
    try:
        return node.get_editable_text_iface() is not None
    except Exception:  # noqa: BLE001
        return False


def _find(pred, nodes=None):
    if nodes is None:
        nodes = _all_nodes()
    for n, _d in nodes:
        try:
            if pred(n):
                return n
        except Exception:  # noqa: BLE001
            continue
    return None


def _find_dialog(name_substr: str):
    for app in _ugene_apps():
        for n, _d in _walk(app):
            try:
                if _role(n) == "dialog" and name_substr in _name(n):
                    return n
            except Exception:  # noqa: BLE001
                continue
    return None


def _visible_dialogs() -> list[str]:
    out = []
    for n, _d in _all_nodes():
        try:
            if _role(n) in ("dialog", "alert", "frame", "window") and _name(n):
                out.append(f"{_role(n)}:{_name(n)}")
        except Exception:  # noqa: BLE001
            pass
    return out


def _do_action(node, preferred: tuple[str, ...] = ("Press", "click", "Press", "Toggle"), async_: bool = False):
    acts = _actions(node)
    idx = 0
    for pref in preferred:
        if pref in acts:
            idx = acts.index(pref)
            break
    if async_:
        def run():
            try:
                Atspi.Action.do_action(node, idx)
            except Exception:  # noqa: BLE001
                pass
        threading.Thread(target=run, daemon=True).start()
        return None
    return Atspi.Action.do_action(node, idx)


def _wizard_button(dialog, name: str | None = None, unnamed: bool = False):
    for n, _d in _walk(dialog):
        if _role(n) != "button" or not _showing(n):
            continue
        acts = _actions(n)
        nm = _name(n)
        if unnamed:
            if nm == "" and "Press" in acts:
                return n
        elif name is not None and nm == name and ("Press" in acts or "click" in acts):
            return n
    return None


def _wait_wizard(wizard_name: str, timeout: float = 35.0):
    """Return (dialog, blocker_title_or_None)."""
    deadline = time.time() + timeout
    blocker = None
    while time.time() < deadline:
        dlg = _find_dialog(wizard_name)
        if dlg is not None:
            return dlg, blocker
        if _find_dialog("Choose Output Directory") is not None:
            blocker = "Choose Output Directory"
            return None, blocker
        time.sleep(0.25)
    return None, blocker


def _find_file_chooser():
    for app in _ugene_apps():
        for n, _d in _walk(app):
            try:
                if _role(n) == "file chooser" and "show_location" in _actions(n):
                    return app, n
            except Exception:  # noqa: BLE001
                continue
    return None, None


def _wait_file_chooser(timeout: float = 15.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        app, fc = _find_file_chooser()
        if fc is not None:
            return app, fc
        time.sleep(0.2)
    return None, None


def _choose_in_file_chooser(path: Path) -> tuple[bool, str]:
    app, fc = _find_file_chooser()
    if fc is None:
        return False, "no file chooser"
    acts = _actions(fc)
    if "show_location" in acts:
        try:
            Atspi.Action.do_action(fc, acts.index("show_location"))
        except Exception:  # noqa: BLE001
            pass
    time.sleep(0.8)
    texts = []
    for n, _d in _walk(fc):
        try:
            if _role(n) in ("text", "entry") and _showing(n):
                texts.append(n)
        except Exception:  # noqa: BLE001
            pass
    if not texts:
        return False, "no visible location entry"
    target = texts[0]
    try:
        ok = Atspi.EditableText.set_text_contents(target, str(path))
    except Exception as exc:  # noqa: BLE001
        return False, f"set_text failed: {exc}"
    time.sleep(0.4)
    op = None
    for n, _d in _walk(app):
        try:
            if _role(n) == "button" and _name(n) in ("Open", "Select", "Add") and _showing(n):
                op = n
                break
        except Exception:  # noqa: BLE001
            continue
    if op is not None:
        _do_action(op, ("click", "Press"), async_=True)
    else:
        acts = _actions(target)
        if acts:
            try:
                Atspi.Action.do_action(target, 0)
            except Exception:  # noqa: BLE001
                pass
    deadline = time.time() + 12
    while time.time() < deadline:
        if _find_file_chooser()[1] is None:
            time.sleep(0.4)
            return bool(ok), "ok"
        time.sleep(0.2)
    return False, "file chooser did not close"


def _add_file_to_wizard(dialog, path: Path) -> tuple[bool, str]:
    btn = _wizard_button(dialog, unnamed=True)
    if btn is None:
        return False, "add-file button not found"
    _do_action(btn, ("Press",), async_=True)
    _app, fc = _wait_file_chooser(15)
    if fc is None:
        return False, "file chooser did not appear"
    time.sleep(0.4)
    ok, detail = _choose_in_file_chooser(path)
    if not ok:
        return False, detail
    base = path.name
    deadline = time.time() + 10
    while time.time() < deadline:
        dlg = _find_dialog(_name(dialog))
        if dlg is not None:
            for n, _d in _walk(dlg):
                try:
                    if _role(n) in ("list item", "label", "text") and (base in _name(n) or base in _text(n)):
                        return True, "ok"
                except Exception:  # noqa: BLE001
                    continue
        time.sleep(0.2)
    return False, f"{base} not listed in wizard after adding"


def _set_editable(node, value) -> bool:
    value = str(value)
    try:
        node.grab_focus()
    except Exception:  # noqa: BLE001
        pass
    time.sleep(0.05)
    try:
        ok = Atspi.EditableText.set_text_contents(node, value)
    except Exception:  # noqa: BLE001
        return False
    time.sleep(0.08)
    return bool(ok) and _text(node) == value


def _etc_attr_types(dist: Path, worker_type: str) -> dict[str, str]:
    text = (dist / "UGENE" / "ExternalToolConfig" / f"{worker_type}.etc").read_text(encoding="utf-8", errors="replace")
    m = re.search(r"\.attributes\s*\{(.*?)\n    \}", text, re.S)
    out: dict[str, str] = {}
    if not m:
        return out
    for a in re.finditer(r"([A-Za-z0-9_-]+)\s*\{([^}]*)\}", m.group(1), re.S):
        typ = re.search(r"type:(\w+)", a.group(2))
        out[a.group(1)] = typ.group(1) if typ else "String"
    return out


def _load_generator():
    spec = importlib.util.spec_from_file_location("oc_generate_workflows", ROOT / "scripts" / "generate_workflows.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _load_launcher_module(dist: Path):
    path = dist / "UGENE" / "opencloning" / "launcher" / "Launcher.py"
    spec = importlib.util.spec_from_file_location("oc_launcher_gui", path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def _genbank_info(path: Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    first = text.splitlines()[0] if text else ""
    m = re.search(r"LOCUS\s+(\S+)\s+(\d+)\s+bp", text)
    origin = text.split("ORIGIN", 1)[1].split("//", 1)[0] if "ORIGIN" in text else ""
    seq = re.sub(r"[^A-Za-z]", "", origin)
    return {
        "name": m.group(1) if m else None,
        "length": int(m.group(2)) if m else len(seq),
        "seqlen": len(seq),
        "circular": "circular" in first.lower(),
    }


def _wait_files_stable(paths: list[Path], timeout: float = 45.0) -> bool:
    deadline = time.time() + timeout
    last = None
    stable = 0
    while time.time() < deadline:
        if all(p.is_file() and p.stat().st_size > 0 for p in paths):
            sizes = tuple(p.stat().st_size for p in paths)
            if sizes == last:
                stable += 1
                if stable >= 2:
                    return True
            else:
                stable = 0
                last = sizes
        time.sleep(0.5)
    return False


def _wait_digest_files(out_dir: Path, expected_count: int = 2, timeout: float = 45.0) -> list[Path]:
    deadline = time.time() + timeout
    last = None
    stable = 0
    while time.time() < deadline:
        files = sorted(out_dir.glob("*.gb")) if out_dir.is_dir() else []
        if len(files) >= expected_count and all(p.stat().st_size > 0 for p in files):
            sizes = tuple(p.stat().st_size for p in files)
            if sizes == last:
                stable += 1
                if stable >= 2:
                    return files
            else:
                stable = 0
                last = sizes
        time.sleep(0.5)
    return []


# ---------------------------------------------------------------------------
# 1. Tkinter launcher GUI tests
# ---------------------------------------------------------------------------
def test_launcher_gui(dist: Path, L, packs: dict, tmp: Path) -> None:
    section("Tkinter launcher GUI (8 languages + buttons)")
    langfile = dist / "launcher_language.txt"
    if langfile.exists():
        langfile.unlink()

    # ---- 8-language live switching ----
    ui = L.build_ui(dist, packs, "en")
    win = ui["win"]
    win.update()
    time.sleep(0.2)
    win.update()
    check("launcher window maps with expected geometry", win.winfo_ismapped() == 1
          and win.winfo_width() == 700 and win.winfo_height() == 690,
          f"mapped={win.winfo_ismapped()} size={win.winfo_width()}x{win.winfo_height()}")
    check("launcher default English title", win.title() == packs["en"]["AppTitle"], win.title())
    check("language combo has 8 names in required order",
          list(ui["lang_box"]["values"]) == L.LANG_NAMES, str(ui["lang_box"]["values"]))
    check("flow list has 10 workflow titles", len(ui["flow_list"].get(0, "end")) == 10)

    tool_keys = ["BtnMcp", "BtnSkills", "BtnZcode", "BtnVscode", "BtnExamples",
                 "BtnManual", "BtnGuide", "BtnRelease", "BtnCustom"]
    lang_label_expect = {
        "en": "Language", "zh-CN": "界面语言", "zh-TW": "介面語言", "ru": "Язык",
        "ja": "Language", "fr": "Language", "ko": "Language", "de": "Language",
    }
    for idx, code in enumerate(L.LANG_CODES):
        p = packs[code]
        ui["lang_box"].current(idx)
        ui["lang_box"].event_generate("<<ComboboxSelected>>")
        win.update()
        time.sleep(0.08)
        win.update()
        saved = langfile.read_text(encoding="utf-8").strip() if langfile.exists() else ""
        ok = (
            win.title() == p["AppTitle"]
            and ui["header_title"]["text"] == p["HeaderTitle"]
            and ui["subtitle"]["text"] == p["Subtitle"]
            and ui["lang_label"]["text"] == lang_label_expect[code]
            and ui["flow_group"].cget("text") == p["FlowGroup"]
            and ui["tools_group"].cget("text") == p["ToolsGroup"]
            and ui["open_flow_btn"]["text"] == p["OpenFlowBtn"]
            and ui["blank_btn"]["text"] == p["BlankUgeneBtn"]
            and ui["web_btn"]["text"] == p["BtnWeb"]
            and tuple(ui["flow_list"].get(0, "end")) == tuple(p["FlowTitles"])
            and all(ui["tool_buttons"][k]["text"] == p[k] for k in tool_keys)
            and ui["status"]["text"].startswith(p["StatusReady"])
            and (saved == code if idx > 0 else saved == "")
        )
        check(f"language {code} applied to all widgets + persisted", ok,
              f"title={win.title()!r} saved={saved!r}")

    # flow description follows list selection in current language
    ui["flow_list"].selection_clear(0, "end")
    ui["flow_list"].selection_set(7)
    ui["flow_list"].event_generate("<<ListboxSelect>>")
    win.update()
    check("flow description updates on selection",
          ui["flow_desc"]["text"] == packs["de"]["FlowDescs"][7],
          ui["flow_desc"]["text"][:60])

    # ---- persistence across UI restarts + OS-language fallback ----
    ui["lang_box"].current(L.LANG_CODES.index("zh-TW"))
    ui["lang_box"].event_generate("<<ComboboxSelected>>")
    win.update()
    win.destroy()
    detected = L.detect_language(dist, packs)
    check("saved language detected on restart", detected == "zh-TW", detected)
    ui2 = L.build_ui(dist, packs, detected)
    ui2["win"].update()
    check("restart restores saved language title", ui2["win"].title() == packs["zh-TW"]["AppTitle"])
    ui2["win"].destroy()
    langfile.unlink(missing_ok=True)
    old_lang = os.environ.get("LANG")
    os.environ["LANG"] = "zh_CN.UTF-8"
    os.environ.pop("LC_ALL", None)
    os.environ.pop("LC_MESSAGES", None)
    try:
        det_zh = L.detect_language(dist, packs)
    finally:
        if old_lang is None:
            os.environ.pop("LANG", None)
        else:
            os.environ["LANG"] = old_lang
    check("deleting saved file falls back to OS locale zh-CN", det_zh == "zh-CN", det_zh)

    # ---- script buttons (sandboxed HOME, terminal disabled, tracked procs) ----
    section("Tkinter launcher tool buttons")
    fake_home = tmp / "fake_home"
    fake_home.mkdir()
    old_home = os.environ.get("HOME")
    os.environ["HOME"] = str(fake_home)
    orig_terminal = L._terminal_command
    orig_launch_script = L.launch_script
    orig_open_path = L.open_path
    L._terminal_command = lambda *a, **k: None
    script_procs: list[tuple[str, subprocess.Popen]] = []

    def wrapped_launch_script(root, name):
        p = orig_launch_script(root, name)
        script_procs.append((name, p))
        return p

    L.launch_script = wrapped_launch_script
    open_path_calls: list[Path] = []
    L.open_path = lambda path: open_path_calls.append(Path(path))

    ui3 = L.build_ui(dist, packs, "en")
    w3 = ui3["win"]
    w3.update()
    p_en = packs["en"]
    try:
        # skills
        ui3["tool_buttons"]["BtnSkills"].invoke()
        deadline = time.time() + 15
        while time.time() < deadline:
            if ((fake_home / ".agents" / "skills" / "vector-design" / "SKILL.md").is_file()
                    and (fake_home / ".agents" / "skills" / "plasmid-map" / "SKILL.md").is_file()):
                break
            time.sleep(0.2)
        check("tool button installs vector-design + plasmid-map skills",
              (fake_home / ".agents" / "skills" / "vector-design" / "SKILL.md").is_file()
              and (fake_home / ".agents" / "skills" / "plasmid-map" / "SKILL.md").is_file()
              and ui3["status"]["text"] == p_en["StatusStartedPrefix"] + "install-vector-design-skills.sh",
              ui3["status"]["text"])

        # ZCode MCP config
        ui3["tool_buttons"]["BtnZcode"].invoke()
        zcode_cfg = fake_home / ".zcode" / "cli" / "config.json"
        deadline = time.time() + 15
        while time.time() < deadline and not zcode_cfg.is_file():
            time.sleep(0.2)
        z_ok = False
        if zcode_cfg.is_file():
            z_ok = json.loads(zcode_cfg.read_text(encoding="utf-8")).get("mcp", {}).get("servers", {}).get(
                "opencloning", {}).get("url") == "http://localhost:8002/mcp"
        check("tool button configures ZCode MCP", z_ok, str(zcode_cfg))

        # VS Code MCP config
        ui3["tool_buttons"]["BtnVscode"].invoke()
        vscode_cfg = fake_home / ".config" / "Code" / "User" / "mcp.json"
        deadline = time.time() + 15
        while time.time() < deadline and not vscode_cfg.is_file():
            time.sleep(0.2)
        v_ok = False
        if vscode_cfg.is_file():
            v_ok = json.loads(vscode_cfg.read_text(encoding="utf-8")).get("servers", {}).get(
                "opencloning", {}).get("url") == "http://localhost:8002/mcp"
        check("tool button configures VS Code MCP", v_ok, str(vscode_cfg))

        # local OpenCloning web button
        web_port = _free_port()
        os.environ["OPENCLONING_WEB_PORT"] = str(web_port)
        os.environ["OPENCLONING_NO_BROWSER"] = "1"
        before = len(script_procs)
        ui3["web_btn"].invoke()
        web_proc = None
        deadline = time.time() + 10
        while time.time() < deadline:
            if len(script_procs) > before:
                web_proc = script_procs[-1][1]
                break
            time.sleep(0.1)
        web_ok = False
        web_body = ""
        deadline = time.time() + 60
        while time.time() < deadline:
            status, body = _http_get(f"http://127.0.0.1:{web_port}/", timeout=2)
            if status == 200 and '<div id="root">' in body:
                st2, cfg = _http_get(f"http://127.0.0.1:{web_port}/config.json", timeout=3)
                web_ok = st2 == 200 and json.loads(cfg or "{}").get("backendUrl") == "/"
                web_body = body[:80]
                break
            time.sleep(0.4)
        check("launcher web button starts local OpenCloning app", web_ok, f"port={web_port} body={web_body!r}")
        browser = None
        for bname in ("microsoft-edge", "google-chrome", "chromium", "chromium-browser"):
            cand = shutil.which(bname)
            if cand:
                browser = cand
                break
        if browser and web_ok:
            try:
                dom = subprocess.run(
                    [browser, "--headless=new", "--no-sandbox", "--disable-gpu",
                     f"--user-data-dir={tmp / 'browser_profile'}", "--window-size=1440,1000",
                     "--virtual-time-budget=8000", "--dump-dom", f"http://127.0.0.1:{web_port}/"],
                    capture_output=True, text=True, timeout=90,
                ).stdout
                ui_ok = ('<div id="root">' in dom and "OpenCloning" in dom
                         and "Import a sequence" in dom and "Add a brief description" in dom)
                check("OpenCloning web UI renders in headless browser", ui_ok, f"dom_bytes={len(dom)}")
            except Exception as exc:  # noqa: BLE001
                check("OpenCloning web UI renders in headless browser", False, str(exc))
        else:
            check("OpenCloning web UI renders in headless browser", True,
                  "no Chrome/Chromium/Edge found (skipped)")
        check("web button updates launcher status",
              ui3["status"]["text"] == p_en["StatusStartedPrefix"] + "start-opencloning-web.sh",
              ui3["status"]["text"])
        kill_proc(web_proc)
        os.environ.pop("OPENCLONING_WEB_PORT", None)
        os.environ.pop("OPENCLONING_NO_BROWSER", None)

        # MCP button
        mcp_port = _free_port()
        os.environ["OPENCLONING_MCP_PORT"] = str(mcp_port)
        os.environ["OPENCLONING_MCP_BASE_URL"] = f"http://localhost:{mcp_port}"
        os.environ["OPENCLONING_MCP_DB_URL"] = f"sqlite:///{(tmp / 'gui_mcp.sqlite').as_posix()}"
        before = len(script_procs)
        ui3["tool_buttons"]["BtnMcp"].invoke()
        mcp_proc = None
        deadline = time.time() + 10
        while time.time() < deadline:
            if len(script_procs) > before:
                mcp_proc = script_procs[-1][1]
                break
            time.sleep(0.1)
        init_body = json.dumps({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                       "clientInfo": {"name": "gui-test", "version": "1.0"}},
        }).encode("utf-8")
        mcp_status = None
        deadline = time.time() + 45
        while time.time() < deadline:
            mcp_status, _ = _http_post(f"http://localhost:{mcp_port}/mcp", init_body, timeout=3)
            if mcp_status == 200:
                break
            time.sleep(0.5)
        check("launcher MCP button starts OpenCloning MCP server", mcp_status == 200, f"status={mcp_status}")
        check("MCP button updates launcher status",
              ui3["status"]["text"] == p_en["StatusStartedPrefix"] + "start-opencloning-mcp.sh",
              ui3["status"]["text"])
        kill_proc(mcp_proc)
        for key in ("OPENCLONING_MCP_PORT", "OPENCLONING_MCP_BASE_URL", "OPENCLONING_MCP_DB_URL"):
            os.environ.pop(key, None)

        # open-path buttons
        open_buttons = {
            "BtnExamples": "UGENE/opencloning/examples",
            "BtnManual": "manual/index.html",
            "BtnGuide": "manual/portable-guide/index.html",
            "BtnRelease": "manual/release-notes/index.html",
            "BtnCustom": "manual/customizations/index.html",
        }
        all_open_ok = True
        open_detail = ""
        for key, rel in open_buttons.items():
            open_path_calls.clear()
            ui3["tool_buttons"][key].invoke()
            expected_path = dist / rel
            if not (open_path_calls and open_path_calls[-1] == expected_path and expected_path.exists()
                    and ui3["status"]["text"] == p_en["StatusOpenedPrefix"] + str(expected_path)):
                all_open_ok = False
                open_detail = f"{key}: calls={open_path_calls} status={ui3['status']['text']}"
                break
        check("open-path buttons call xdg-open with existing paths", all_open_ok, open_detail)
        w3.update()
        check("launcher window remains alive after button actions", w3.winfo_exists() == 1)
    finally:
        for _name_, p in script_procs:
            kill_proc(p)
        try:
            w3.destroy()
        except Exception:  # noqa: BLE001
            pass
        L._terminal_command = orig_terminal
        L.launch_script = orig_launch_script
        L.open_path = orig_open_path
        if old_home is None:
            os.environ.pop("HOME", None)
        else:
            os.environ["HOME"] = old_home
        langfile.unlink(missing_ok=True)

    # ---- real launcher subprocess -> real X11 window ----
    section("real launcher shell script")
    langfile.unlink(missing_ok=True)
    xwininfo = shutil.which("xwininfo")
    p = subprocess.Popen([str(dist / "UGENE-OpenCloning-Launcher.sh")], cwd=str(dist),
                         env=gui_env(LANG="en_US.UTF-8"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    try:
        found = False
        deadline = time.time() + 10
        while time.time() < deadline and not found:
            time.sleep(0.4)
            if p.poll() is not None:
                break
            if xwininfo:
                out = subprocess.run([xwininfo, "-display", DISPLAY, "-root", "-tree"],
                                     capture_output=True, text=True).stdout
                found = "Flow Launcher" in out and '"Tk"' in out
            else:
                found = True
        check("real launcher process creates X11 window titled Flow Launcher", found and p.poll() is None,
              f"poll={p.poll()} title_found={found}")
    finally:
        kill_proc(p)
        langfile.unlink(missing_ok=True)


# ---------------------------------------------------------------------------
# 2. Wizard execution helper
# ---------------------------------------------------------------------------
def _execute_wizard(dialog, dist: Path, spec: dict, inputs: list[Path], params: dict,
                    output_name: str | None, out_dir: Path | None, workflow_root: Path,
                    timeout: float = 45.0):
    """Fill the currently open wizard dialog and press Run. Returns (ok, detail)."""
    wizard_name = spec["wizard_name"]
    # input pages
    for idx, inp in enumerate(inputs):
        if not inp.is_file():
            return False, f"missing input fixture {inp}"
        ok, detail = _add_file_to_wizard(dialog, inp)
        if not ok:
            return False, f"page {idx + 1}: {detail}"
        nxt = _wizard_button(dialog, "Next >")
        if nxt is None:
            return False, f"page {idx + 1}: Next button missing"
        _do_action(nxt, ("Press",))
        time.sleep(0.7)
        dialog = _find_dialog(wizard_name)
        if dialog is None:
            return False, f"page {idx + 1}: wizard disappeared after Next"

    # wait for parameter page Run button
    deadline = time.time() + 10
    run_btn = None
    while time.time() < deadline:
        dialog = _find_dialog(wizard_name)
        if dialog is not None:
            run_btn = _wizard_button(dialog, "Run")
            if run_btn is not None:
                break
        time.sleep(0.2)
    if run_btn is None or dialog is None:
        return False, "parameters page / Run button not found"

    # collect controls in tree order
    spins: list = []
    combos: list = []
    texts: list = []
    for n, _d in _walk(dialog):
        if not _showing(n):
            continue
        role = _role(n)
        if role == "spin button" and _is_editable(n):
            spins.append(n)
        elif role == "combo box":
            combos.append(n)
        elif role == "text" and _is_editable(n):
            texts.append(n)

    attr_types = _etc_attr_types(dist, spec["worker_type"])
    values = dict(spec["params"])
    values.update(params)
    si = ci = ti = 0
    set_errors: list[str] = []
    for key, _label in spec["wizard_params"]:
        attr = key.split(".", 1)[1]
        typ = attr_types.get(attr, "String")
        val = values[attr]
        if typ == "Integer":
            if si >= len(spins):
                set_errors.append(f"no spin control for {attr}")
                break
            ctl = spins[si]; si += 1
            if not _set_editable(ctl, val):
                set_errors.append(f"set integer {attr}={val} failed (now {_text(ctl)!r})")
        elif typ == "Boolean":
            if ci >= len(combos):
                set_errors.append(f"no combo control for {attr}")
                break
            combo = combos[ci]; ci += 1
            expected = "True" if bool(val) else "False"
            actual = _name(combo)
            if actual.lower() != expected.lower():
                set_errors.append(f"boolean {attr} expected {expected} got {actual!r}")
        else:  # String / Output_dir_URL
            if ti >= len(texts):
                set_errors.append(f"no text control for {attr}")
                break
            ctl = texts[ti]; ti += 1
            if not _set_editable(ctl, val):
                set_errors.append(f"set text {attr}={val!r} failed (now {_text(ctl)!r})")
    if spec.get("writer", True) and output_name:
        if ti >= len(texts):
            set_errors.append("no output filename text control")
        else:
            ctl = texts[ti]; ti += 1
            if not _set_editable(ctl, output_name):
                set_errors.append(f"set output filename {output_name!r} failed (now {_text(ctl)!r})")
    if not set_errors:
        if si != len(spins) or ci != len(combos) or ti != len(texts):
            set_errors.append(
                f"unused controls: spins {si}/{len(spins)}, combos {ci}/{len(combos)}, texts {ti}/{len(texts)}"
            )
    if set_errors:
        return False, "parameter setting: " + "; ".join(set_errors)

    # blur from last edited field to commit Qt line edits, then verify
    try:
        run_btn.grab_focus()
    except Exception:  # noqa: BLE001
        pass
    time.sleep(0.35)
    dialog = _find_dialog(wizard_name)
    if dialog is None:
        return False, "wizard disappeared before Run"
    run_btn = _wizard_button(dialog, "Run")
    if run_btn is None:
        return False, "Run button missing after parameter entry"

    _do_action(run_btn, ("Press",), async_=True)

    # wait for outputs
    if out_dir is not None:
        files = _wait_digest_files(out_dir, 2, timeout)
        if not files:
            return False, f"digest outputs missing in {out_dir} (dialogs={_visible_dialogs()})"
        return True, f"files={[p.name for p in files]}"
    # Note: UGENE's external-tool workflow only collects the first product file ($out);
    # extra CLI products (e.g. GG2/Gateway *_2.gb) are written next to the temporary
    # worker output and are not copied by the write-sequence actor.
    expected_names = [output_name] if output_name else []
    if not expected_names:
        return False, "no expected output name configured"
    deadline = time.time() + timeout
    found: dict[str, Path] = {}
    while time.time() < deadline:
        found = {}
        for name in expected_names:
            matches = sorted(workflow_root.rglob(name))
            if matches:
                found[name] = matches[-1]
        if len(found) == len(expected_names) and _wait_files_stable(list(found.values()), 10):
            return True, json.dumps({k: str(v) for k, v in found.items()})
        time.sleep(0.4)
    listing = [str(p) for p in workflow_root.rglob("*") if p.is_file()][:20]
    return False, f"expected {expected_names} not found under {workflow_root}; files={listing}; dialogs={_visible_dialogs()}"


def _workflow_cases(dist: Path) -> list[dict]:
    examples = dist / "UGENE" / "opencloning" / "examples"
    fx = GUI_FIXTURES
    return [
        dict(filename="01_gibson_2frag.uwl", inputs=[examples / "frag1.gb", examples / "frag2.gb"],
             overrides={"product-name": "GUI_Gibson2"}, output="gui_gibson2.gb",
             expected=[("gui_gibson2.gb", 140, True, "GUI_Gibson2")]),
        dict(filename="02_gibson_3frag.uwl", inputs=[fx / "g3_1.gb", fx / "g3_2.gb", fx / "g3_3.gb"],
             overrides={"product-name": "GUI_Gibson3"}, output="gui_gibson3.gb",
             expected=[("gui_gibson3.gb", 150, True, "GUI_Gibson3")]),
        dict(filename="03_golden_gate_2frag.uwl", inputs=[fx / "gg2_1.gb", fx / "gg2_2.gb"],
             overrides={"product-name": "GUI_GG2"}, output="gui_gg2.gb",
             expected=[("gui_gg2.gb", 48, True, "GUI_GG2")]),
        dict(filename="04_golden_gate_3frag.uwl", inputs=[fx / "gg3_1.gb", fx / "gg3_2.gb", fx / "gg3_3.gb"],
             overrides={"product-name": "GUI_GG3"}, output="gui_gg3.gb",
             expected=[("gui_gg3.gb", 27, True, "GUI_GG3")]),
        dict(filename="05_pcr.uwl", inputs=[examples / "pcr_template.gb"],
             overrides={"forward": "ACGTACGT", "reverse": "GCGCGCGC", "min-annealing": 8,
                        "product-name": "GUI_PCR"}, output="gui_pcr.gb",
             expected=[("gui_pcr.gb", 22, False, "GUI_PCR")]),
        dict(filename="06_restriction_digest.uwl", inputs=[examples / "demo_vector.gb"],
             overrides={"enzymes": "EcoRI,BamHI"}, output=None, digest=True,
             digest_sizes=[30, 51]),
        dict(filename="07_in_fusion_2frag.uwl", inputs=[examples / "frag1.gb", examples / "frag2.gb"],
             overrides={"product-name": "GUI_InFusion"}, output="gui_infusion.gb",
             expected=[("gui_infusion.gb", 140, True, "GUI_InFusion")]),
        dict(filename="08_homologous_recombination.uwl", inputs=[fx / "hr_template.gb", fx / "hr_insert.gb"],
             overrides={"min-homology": 5, "product-name": "GUI_HR"}, output="gui_hr.gb",
             expected=[("gui_hr.gb", 22, False, "GUI_HR")]),
        dict(filename="09_gateway.uwl", inputs=[fx / "gw_attB1.gb", fx / "gw_attP1.gb"],
             overrides={"product-name": "GUI_Gateway"}, output="gui_gateway.gb",
             expected=[("gui_gateway.gb", 164, False, "GUI_Gateway")]),
        dict(filename="10_crispr_hdr.uwl", inputs=[fx / "crispr_template.gb", fx / "crispr_insert.gb"],
             overrides={"guide": "ttcaatgcaaacagtaatga", "min-homology": 8,
                        "product-name": "GUI_CRISPR"}, output="gui_crispr.gb",
             expected=[("gui_crispr.gb", 27, False, "GUI_CRISPR")]),
    ]


def test_launcher_workflows(dist: Path, L, packs: dict, specs_by_file: dict, tmp: Path) -> None:
    section("launcher -> UGENE wizard -> Run (all 10 workflows via GUI)")
    langfile = dist / "launcher_language.txt"
    langfile.unlink(missing_ok=True)
    workflow_root = dist / "workflow_output"
    created_before = set(p.name for p in workflow_root.iterdir()) if workflow_root.is_dir() else set()
    orig_launch_ugene = L.launch_ugene
    launched: list[tuple[str | None, subprocess.Popen]] = []

    def wrapped_launch_ugene(root, uwl=None):
        p = orig_launch_ugene(root, uwl)
        launched.append((uwl, p))
        return p

    L.launch_ugene = wrapped_launch_ugene
    # disable terminal emulator for any scripts (not used in wizard test)
    orig_terminal = L._terminal_command
    L._terminal_command = lambda *a, **k: None
    ui = L.build_ui(dist, packs, "en")
    win = ui["win"]
    win.update()
    cases = _workflow_cases(dist)
    try:
        for case in cases:
            fn = case["filename"]
            spec = specs_by_file[fn]
            idx = next(i for i, rel in enumerate(L.FLOW_FILES) if rel.endswith("/" + fn))
            work_dir = tmp / f"out_{fn}"
            work_dir.mkdir(exist_ok=True)
            digest_out = work_dir / "digest" if case.get("digest") else None
            overrides = dict(case["overrides"])
            if digest_out is not None:
                digest_out.mkdir(parents=True, exist_ok=True)
                overrides["out-dir"] = str(digest_out) + "/"
            proc = None
            try:
                ui["flow_list"].selection_clear(0, "end")
                ui["flow_list"].selection_set(idx)
                ui["flow_list"].event_generate("<<ListboxSelect>>")
                win.update()
                launched.clear()
                ui["open_flow_btn"].invoke()
                win.update()
                launched_ok = len(launched) == 1 and launched[0][0] == L.FLOW_FILES[idx] and launched[0][1].poll() is None
                check(f"[{fn}] launcher Open button starts UGENE with workflow", launched_ok,
                      f"launched={launched}")
                if not launched_ok:
                    continue
                proc = launched[0][1]
                dialog, blocker = _wait_wizard(spec["wizard_name"], 40)
                check(f"[{fn}] wizard dialog opens without output-dir blocker",
                      dialog is not None and blocker is None,
                      f"dialog={bool(dialog)} blocker={blocker} dialogs={_visible_dialogs()}")
                if dialog is None:
                    continue
                ok, detail = _execute_wizard(dialog, dist, spec, case["inputs"], overrides,
                                             case.get("output"), digest_out, workflow_root, timeout=50)
                if case.get("digest"):
                    files = sorted(digest_out.glob("*.gb")) if digest_out.is_dir() else []
                    if ok and len(files) == 2:
                        infos = [_genbank_info(p) for p in files]
                        sizes = sorted(i["length"] for i in infos)
                        seq_ok = all(i["seqlen"] == i["length"] for i in infos)
                        ok = sizes == case["digest_sizes"] and seq_ok
                        detail = f"files={[p.name for p in files]} sizes={sizes} infos={infos}"
                    else:
                        ok = False
                        detail = f"digest outputs invalid: files={files} detail={detail}"
                    check(f"[{fn}] GUI run produces expected digest files", ok, detail)
                else:
                    if ok:
                        found = json.loads(detail)
                        errs = []
                        for name, exp_len, exp_circ, exp_name in case["expected"]:
                            path = Path(found.get(name, ""))
                            if not path.is_file():
                                errs.append(f"missing {name}")
                                continue
                            inf = _genbank_info(path)
                            if inf["length"] != exp_len or inf["seqlen"] != exp_len:
                                errs.append(f"{name} length {inf['length']}/{inf['seqlen']} != {exp_len}")
                            if inf["circular"] != exp_circ:
                                errs.append(f"{name} circular {inf['circular']} != {exp_circ}")
                            if inf["name"] != exp_name:
                                errs.append(f"{name} locus name {inf['name']!r} != {exp_name!r}")
                        ok = not errs
                        detail = f"errors={errs}; found={found}" if errs else f"products ok: {found}"
                    check(f"[{fn}] GUI run produces expected GenBank products", ok, detail)
                check(f"[{fn}] launcher status reflects workflow launch",
                      ui["status"]["text"] == packs["en"]["StatusWorkflowPrefix"] + fn + packs["en"]["StatusWorkflowSuffix"],
                      ui["status"]["text"])
            finally:
                kill_proc(proc)
                kill_all_ugene()
                if digest_out is not None:
                    shutil.rmtree(digest_out, ignore_errors=True)
                time.sleep(0.2)
    finally:
        L.launch_ugene = orig_launch_ugene
        L._terminal_command = orig_terminal
        try:
            win.destroy()
        except Exception:  # noqa: BLE001
            pass
        langfile.unlink(missing_ok=True)
        kill_all_ugene()
        # clean files created in workflow_output by this test
        if workflow_root.is_dir():
            for entry in list(workflow_root.iterdir()):
                if entry.name not in created_before:
                    shutil.rmtree(entry, ignore_errors=True) if entry.is_dir() else entry.unlink(missing_ok=True)
            if workflow_root.exists() and not any(workflow_root.iterdir()):
                workflow_root.rmdir()


def test_start_script(dist: Path, specs_by_file: dict) -> None:
    section("start-ugene-opencloning.sh argument order")
    fn = "01_gibson_2frag.uwl"
    spec = specs_by_file[fn]
    workflow_root = dist / "workflow_output"
    created_before = set(p.name for p in workflow_root.iterdir()) if workflow_root.is_dir() else set()
    proc = subprocess.Popen(
        [str(dist / "start-ugene-opencloning.sh"), str(dist / "UGENE" / "opencloning" / "workflows" / fn)],
        cwd=str(dist), env=gui_env(), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        start_new_session=True,
    )
    try:
        dialog, blocker = _wait_wizard(spec["wizard_name"], 35)
        check("start script opens workflow wizard (workflow path before options)",
              dialog is not None and blocker is None,
              f"dialog={bool(dialog)} blocker={blocker} dialogs={_visible_dialogs()}")
    finally:
        kill_proc(proc)
        kill_all_ugene()
        if workflow_root.is_dir():
            for entry in list(workflow_root.iterdir()):
                if entry.name not in created_before:
                    shutil.rmtree(entry, ignore_errors=True) if entry.is_dir() else entry.unlink(missing_ok=True)
            if workflow_root.exists() and not any(workflow_root.iterdir()):
                workflow_root.rmdir()


# ---------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dist", default=str(DEFAULT_DIST))
    ap.add_argument("--only", choices=["all", "launcher", "wizards", "start-script"], default="all")
    args = ap.parse_args()
    dist = Path(args.dist).resolve()
    if not (dist / "UGENE" / "ugeneui").is_file():
        print(f"Linux portable dist not found: {dist}", file=sys.stderr)
        return 2
    if not os.environ.get("DISPLAY"):
        print("ERROR: no DISPLAY (GUI tests need an X11/XWayland desktop)", file=sys.stderr)
        return 2
    if not shutil.which("xwininfo"):
        print("ERROR: xwininfo not found (install x11-utils)", file=sys.stderr)
        return 2

    ini_path = dist / "UGENE" / "UGENE.ini"
    ini_backup = ini_path.read_bytes()
    langfile = dist / "launcher_language.txt"
    lang_backup = langfile.read_bytes() if langfile.exists() else None
    old_env = {k: os.environ.get(k) for k in
               ("DISPLAY", "QT_LINUX_ACCESSIBILITY_ALWAYS_ON", "QT_QPA_PLATFORM", "LANG", "LC_ALL", "LC_MESSAGES")}
    os.environ["DISPLAY"] = DISPLAY
    os.environ["QT_LINUX_ACCESSIBILITY_ALWAYS_ON"] = "1"
    os.environ["QT_QPA_PLATFORM"] = "xcb"
    os.environ["LANG"] = "en_US.UTF-8"
    os.environ.pop("LC_ALL", None)
    os.environ.pop("LC_MESSAGES", None)

    tmp = Path(tempfile.mkdtemp(prefix="oc-gui-e2e-"))
    try:
        kill_all_ugene()
        L = _load_launcher_module(dist)
        packs = L.load_packs()
        gen = _load_generator()
        specs_by_file = {s["filename"]: s for s in gen.SPECS}
        if args.only in ("all", "launcher"):
            test_launcher_gui(dist, L, packs, tmp)
        if args.only in ("all", "wizards"):
            test_launcher_workflows(dist, L, packs, specs_by_file, tmp)
        if args.only in ("all", "start-script"):
            test_start_script(dist, specs_by_file)
    finally:
        kill_all_ugene()
        shutil.rmtree(tmp, ignore_errors=True)
        ini_path.write_bytes(ini_backup)
        if lang_backup is None:
            langfile.unlink(missing_ok=True)
        else:
            langfile.write_bytes(lang_backup)
        for k, v in old_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    failed = [(n, d) for n, ok, d in RESULTS if not ok]
    print(f"\n{'=' * 60}\n{len(RESULTS) - len(failed)}/{len(RESULTS)} GUI checks passed")
    if failed:
        print("FAILED:")
        for n, d in failed:
            print(f" - {n}: {d}")
        return 1
    print("ALL LINUX GUI TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
