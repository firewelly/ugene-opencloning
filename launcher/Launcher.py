#!/usr/bin/env python3
"""UGENE 53.1 x OpenCloning workflow launcher for the Linux/macOS portable packages.

Tkinter port of ``launcher/Launcher.cs`` (the Windows WinForms launcher). It
offers the same 10 workflow templates, the local OpenCloning web app, the MCP
server helpers and the offline manuals with an 8-language selector. The UI
language is remembered in ``<portable root>/launcher_language.txt``.

The module can also be checked without a display:
    python3 Launcher.py --self-test [--root <portable root>]
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

LANG_CODES = ["en", "zh-CN", "zh-TW", "ru", "ja", "fr", "ko", "de"]
LANG_NAMES = ["English", "简体中文", "繁體中文", "Русский", "日本語", "Français", "한국어", "Deutsch"]

ON_MACOS = sys.platform == "darwin"

# Script extensions differ per platform: the Linux package ships .sh helpers,
# the macOS package ships double-clickable .command equivalents.
SCRIPT_EXT = ".command" if ON_MACOS else ".sh"

# Workflow templates live under <root>/UGENE/opencloning/workflows/
FLOW_FILES = [
    "UGENE/opencloning/workflows/01_gibson_2frag.uwl",
    "UGENE/opencloning/workflows/02_gibson_3frag.uwl",
    "UGENE/opencloning/workflows/03_golden_gate_2frag.uwl",
    "UGENE/opencloning/workflows/04_golden_gate_3frag.uwl",
    "UGENE/opencloning/workflows/05_pcr.uwl",
    "UGENE/opencloning/workflows/06_restriction_digest.uwl",
    "UGENE/opencloning/workflows/07_in_fusion_2frag.uwl",
    "UGENE/opencloning/workflows/08_homologous_recombination.uwl",
    "UGENE/opencloning/workflows/09_gateway.uwl",
    "UGENE/opencloning/workflows/10_crispr_hdr.uwl",
]

REQUIRED_PACK_KEYS = [
    "AppTitle", "HeaderTitle", "Subtitle", "FlowGroup", "FlowTitles", "FlowDescs",
    "OpenFlowBtn", "BlankUgeneBtn", "BtnWeb", "ToolsGroup", "BtnMcp", "BtnSkills",
    "BtnZcode", "BtnVscode", "BtnExamples", "BtnManual", "BtnGuide", "BtnRelease",
    "BtnCustom", "StatusReady", "StatusWorkflowPrefix", "StatusWorkflowSuffix",
    "StatusBlankLaunched", "StatusStartedPrefix", "StatusOpenedPrefix",
    "ErrTitle", "ErrUgeneMissing", "ErrWorkflowMissing", "ErrUgeneFailed",
    "ErrScriptMissing", "ErrStartFailed", "ErrPathMissing", "ErrOpenFailed", "LangTip",
]


def load_packs() -> dict:
    path = Path(__file__).resolve().parent / "languages.json"
    return json.loads(path.read_text(encoding="utf-8"))


def ugene_gui_path(root: Path) -> Path:
    """Path of the UGENE GUI executable for the current platform layout."""
    candidates = []
    if ON_MACOS:
        candidates.append(root / "UGENE" / "UGENE.app" / "Contents" / "MacOS" / "ugeneui")
    candidates.append(root / "UGENE" / "ugeneui")
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    return candidates[0]


def detect_root() -> Path:
    here = Path(__file__).resolve()
    for candidate in (here.parents[3], here.parents[1], Path.cwd()):
        for rel in (("UGENE", "ugeneui"),
                    ("UGENE", "UGENE.app", "Contents", "MacOS", "ugeneui")):
            if (candidate.joinpath(*rel)).is_file():
                return candidate
    return here.parents[3]


def detect_language(root: Path, packs: dict) -> str:
    try:
        saved = (root / "launcher_language.txt").read_text(encoding="utf-8").strip()
        if saved in packs:
            return saved
    except OSError:
        pass
    loc = (os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES")
           or os.environ.get("LANG") or "").lower()
    if "zh" in loc:
        if any(tag in loc for tag in ("tw", "hk", "mo", "hant")):
            return "zh-TW"
        return "zh-CN"
    for prefix, code in (("ru", "ru"), ("ja", "ja"), ("fr", "fr"), ("ko", "ko"), ("de", "de")):
        if loc.startswith(prefix):
            return code
    return "en"


def save_language(root: Path, code: str) -> None:
    try:
        (root / "launcher_language.txt").write_text(code, encoding="utf-8")
    except OSError:
        pass


def _terminal_command(script: Path, cwd: Path):
    """Return an argv to run *script* inside a terminal emulator, or None."""
    if ON_MACOS:
        # .command scripts are bound to Terminal.app by default.
        return ["open", "-a", "Terminal", str(script)]
    inner = ["bash", "-lc", 'cd "$1" && exec "$2"', "_", str(cwd), str(script)]
    for exe, prefix in (
        ("gnome-terminal", ["gnome-terminal", "--"]),
        ("konsole", ["konsole", "-e"]),
        ("xfce4-terminal", ["xfce4-terminal", "-x"]),
        ("x-terminal-emulator", ["x-terminal-emulator", "-e"]),
        ("xterm", ["xterm", "-e"]),
    ):
        path = shutil.which(exe)
        if path:
            return [path, *prefix, *inner]
    return None


def launch_script(root: Path, script_name: str):
    script = root / script_name
    if not script.is_file():
        raise FileNotFoundError(str(script))
    cmd = _terminal_command(script, root)
    kwargs = {"cwd": str(root), "start_new_session": True}
    if cmd is None:
        cmd = ["bash", str(script)]
        kwargs["stdin"] = subprocess.DEVNULL
    return subprocess.Popen(cmd, **kwargs)


def launch_ugene(root: Path, uwl_rel: str | None = None) -> None:
    exe = ugene_gui_path(root)
    if not exe.is_file():
        raise FileNotFoundError(str(exe))
    workdir = exe.parent
    outdir = root / "workflow_output"
    outdir.mkdir(parents=True, exist_ok=True)
    args = [str(exe)]
    if uwl_rel:
        uwl = root / uwl_rel
        if not uwl.is_file():
            raise FileNotFoundError(str(uwl))
        args.append(str(uwl))
    args += ["-workflow-output-dir", str(outdir)]
    env = os.environ.copy()
    env["QT_FONT_DPI"] = "96"
    env["UGENE_WORKFLOW_OUTPUT_DIR"] = str(outdir)
    if ON_MACOS:
        # The portable UGENE.ini is plain-text QSettings INI; without this UGENE
        # would read/write it in the macOS native plist format.
        env["UGENE_FORCE_INI_FORMAT"] = "1"
    return subprocess.Popen(args, cwd=str(workdir), env=env, start_new_session=True)


def open_path(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(str(path))
    if ON_MACOS:
        subprocess.Popen(["open", str(path)], cwd=str(path.parent if path.is_file() else path),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
        return
    opener = shutil.which("xdg-open")
    if opener:
        subprocess.Popen([opener, str(path)], cwd=str(path.parent if path.is_file() else path),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    else:
        raise RuntimeError("xdg-open not found")


def build_ui(root: Path, packs: dict, current_lang: str):
    import tkinter as tk
    from tkinter import messagebox, ttk

    current = {"lang": current_lang}

    win = tk.Tk()
    win.geometry("700x690")
    win.minsize(700, 690)
    win.configure(bg="#F5F7FA")
    try:
        icon = tk.PhotoImage(file=str(root / "icons" / "ugene.png"))
        win.iconphoto(True, icon)
        win._icon_ref = icon  # type: ignore[attr-defined]
    except Exception:  # noqa: BLE001
        pass

    header = tk.Frame(win, bg="#1E3A5F", height=80)
    header.pack(fill="x")
    header.pack_propagate(False)
    header_title = tk.Label(header, bg="#1E3A5F", fg="white", font=("Sans", 13, "bold"), anchor="w")
    header_title.place(x=16, y=8)
    subtitle = tk.Label(header, bg="#1E3A5F", fg="#DBEAFE", font=("Sans", 9), anchor="w")
    subtitle.place(x=18, y=42, width=470, height=24)
    lang_label = tk.Label(header, bg="#1E3A5F", fg="#DBEAFE", font=("Sans", 9), anchor="e")
    lang_label.place(x=500, y=9, width=64, height=26)
    lang_var = tk.StringVar(value=LANG_NAMES[LANG_CODES.index(current_lang)])
    lang_box = ttk.Combobox(header, state="readonly", values=LANG_NAMES, textvariable=lang_var,
                            font=("Sans", 9), width=12)
    lang_box.place(x=568, y=9, width=116, height=28)

    flow_group = ttk.LabelFrame(win, padding=(10, 8))
    flow_group.pack(fill="x", padx=14, pady=(8, 6))
    list_frame = tk.Frame(flow_group)
    list_frame.pack(fill="x")
    flow_list = tk.Listbox(list_frame, height=10, font=("Sans", 10), activestyle="dotbox",
                           selectbackground="#2563EB", selectforeground="white",
                           highlightthickness=0, borderwidth=1)
    flow_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=flow_list.yview)
    flow_list.configure(yscrollcommand=flow_scroll.set)
    flow_list.pack(side="left", fill="x", expand=True)
    flow_scroll.pack(side="right", fill="y")
    flow_desc = tk.Label(flow_group, fg="#374151", font=("Sans", 9), anchor="w", justify="left", wraplength=640)
    flow_desc.pack(fill="x", pady=(6, 4))
    flow_buttons = tk.Frame(flow_group)
    flow_buttons.pack(fill="x", pady=(2, 0))
    open_flow_btn = tk.Button(flow_buttons, bg="#2563EB", fg="white", activebackground="#1D4ED8",
                              activeforeground="white", relief="flat", font=("Sans", 9), width=22)
    blank_btn = tk.Button(flow_buttons, font=("Sans", 9), width=22)
    web_btn = tk.Button(flow_buttons, bg="#0D9488", fg="white", activebackground="#0F766E",
                        activeforeground="white", relief="flat", font=("Sans", 9), width=26)
    open_flow_btn.pack(side="left", padx=(0, 6), ipady=4)
    blank_btn.pack(side="left", padx=(0, 6), ipady=4)
    web_btn.pack(side="left", ipady=4)

    tools_group = ttk.LabelFrame(win, padding=(10, 8))
    tools_group.pack(fill="both", expand=True, padx=14, pady=(4, 6))
    tool_keys = ["BtnMcp", "BtnSkills", "BtnZcode", "BtnVscode", "BtnExamples",
                 "BtnManual", "BtnGuide", "BtnRelease", "BtnCustom"]
    tool_buttons: dict[str, tk.Button] = {}

    status = tk.Label(win, bg="#E5E7EB", fg="#4B5563", font=("Sans", 9), anchor="w", padx=8)
    status.pack(fill="x", side="bottom")

    def pack() -> dict:
        return packs[current["lang"]]

    def set_status(text: str) -> None:
        status.config(text=text)

    def show_error(message: str) -> None:
        messagebox.showerror(pack()["ErrTitle"], message)

    def update_desc(_event=None) -> None:
        sel = flow_list.curselection()
        descs = pack()["FlowDescs"]
        if sel and sel[0] < len(descs):
            flow_desc.config(text=descs[sel[0]])
        else:
            flow_desc.config(text="")

    def open_selected_flow() -> None:
        sel = flow_list.curselection()
        if not sel:
            return
        rel = FLOW_FILES[sel[0]]
        p = pack()
        try:
            launch_ugene(root, rel)
            set_status(p["StatusWorkflowPrefix"] + Path(rel).name + p["StatusWorkflowSuffix"])
        except FileNotFoundError as exc:
            show_error(p["ErrWorkflowMissing"] + str(exc))
        except Exception as exc:  # noqa: BLE001
            show_error(p["ErrUgeneFailed"] + str(exc))

    def open_blank_ugene() -> None:
        p = pack()
        try:
            launch_ugene(root, None)
            set_status(p["StatusBlankLaunched"])
        except FileNotFoundError as exc:
            show_error(p["ErrUgeneMissing"] + str(exc))
        except Exception as exc:  # noqa: BLE001
            show_error(p["ErrUgeneFailed"] + str(exc))

    def on_script(name: str) -> None:
        p = pack()
        try:
            launch_script(root, name)
            set_status(p["StatusStartedPrefix"] + name)
        except FileNotFoundError as exc:
            show_error(p["ErrScriptMissing"] + str(exc))
        except Exception as exc:  # noqa: BLE001
            show_error(p["ErrStartFailed"] + str(exc))

    def on_open_path(rel_path: str) -> None:
        p = pack()
        target = root / rel_path
        try:
            open_path(target)
            set_status(p["StatusOpenedPrefix"] + str(target))
        except FileNotFoundError as exc:
            show_error(p["ErrPathMissing"] + str(exc))
        except Exception as exc:  # noqa: BLE001
            show_error(p["ErrOpenFailed"] + str(exc))

    handlers = {
        "BtnMcp": lambda: on_script("start-opencloning-mcp" + SCRIPT_EXT),
        "BtnSkills": lambda: on_script("install-vector-design-skills" + SCRIPT_EXT),
        "BtnZcode": lambda: on_script("configure-zcode-mcp" + SCRIPT_EXT),
        "BtnVscode": lambda: on_script("configure-vscode-mcp" + SCRIPT_EXT),
        "BtnExamples": lambda: on_open_path("UGENE/opencloning/examples"),
        "BtnManual": lambda: on_open_path("manual/index.html"),
        "BtnGuide": lambda: on_open_path("manual/portable-guide/index.html"),
        "BtnRelease": lambda: on_open_path("manual/release-notes/index.html"),
        "BtnCustom": lambda: on_open_path("manual/customizations/index.html"),
    }
    for i, key in enumerate(tool_keys):
        btn = tk.Button(tools_group, font=("Sans", 9), command=handlers[key], width=34)
        btn.grid(row=i // 3, column=i % 3, padx=4, pady=4, sticky="ew", ipady=4)
        tool_buttons[key] = btn
    for col in range(3):
        tools_group.columnconfigure(col, weight=1)

    def apply_language(code: str) -> None:
        p = packs[code]
        win.title(p["AppTitle"])
        header_title.config(text=p["HeaderTitle"])
        subtitle.config(text=p["Subtitle"])
        label_text = "Language"
        if code == "zh-CN":
            label_text = "界面语言"
        elif code == "zh-TW":
            label_text = "介面語言"
        elif code == "ru":
            label_text = "Язык"
        lang_label.config(text=label_text)
        flow_group.config(text=p["FlowGroup"])
        tools_group.config(text=p["ToolsGroup"])
        open_flow_btn.config(text=p["OpenFlowBtn"])
        blank_btn.config(text=p["BlankUgeneBtn"])
        web_btn.config(text=p["BtnWeb"])
        sel = flow_list.curselection()
        flow_list.delete(0, "end")
        for title in p["FlowTitles"]:
            flow_list.insert("end", title)
        if sel and sel[0] < len(FLOW_FILES):
            flow_list.selection_set(sel[0])
            flow_list.activate(sel[0])
        for key, btn in tool_buttons.items():
            btn.config(text=p[key])
        update_desc()
        set_status(p["StatusReady"] + str(root))

    def on_lang_selected(_event=None) -> None:
        idx = lang_box.current()
        if idx < 0:
            return
        code = LANG_CODES[idx]
        if code == current["lang"]:
            return
        current["lang"] = code
        save_language(root, code)
        apply_language(code)

    flow_list.bind("<<ListboxSelect>>", update_desc)
    flow_list.bind("<Double-Button-1>", lambda _e: open_selected_flow())
    open_flow_btn.config(command=open_selected_flow)
    blank_btn.config(command=open_blank_ugene)
    web_btn.config(command=lambda: on_script("start-opencloning-web" + SCRIPT_EXT))
    lang_box.bind("<<ComboboxSelected>>", on_lang_selected)

    apply_language(current["lang"])
    flow_list.selection_set(0)
    update_desc()
    return {
        "win": win,
        "current": current,
        "lang_var": lang_var,
        "lang_box": lang_box,
        "lang_label": lang_label,
        "header_title": header_title,
        "subtitle": subtitle,
        "flow_group": flow_group,
        "tools_group": tools_group,
        "flow_list": flow_list,
        "flow_desc": flow_desc,
        "open_flow_btn": open_flow_btn,
        "blank_btn": blank_btn,
        "web_btn": web_btn,
        "tool_buttons": tool_buttons,
        "status": status,
        "set_status": set_status,
        "apply_language": apply_language,
        "update_desc": update_desc,
        "open_selected_flow": open_selected_flow,
        "open_blank_ugene": open_blank_ugene,
        "handlers": handlers,
    }


def run_ui(root: Path, packs: dict, current_lang: str) -> int:
    ui = build_ui(root, packs, current_lang)
    ui["win"].mainloop()
    return 0


def self_test(root: Path, packs: dict, current_lang: str) -> int:
    problems: list[str] = []
    for code in LANG_CODES:
        if code not in packs:
            problems.append(f"missing language pack: {code}")
            continue
        p = packs[code]
        for key in REQUIRED_PACK_KEYS:
            if key not in p:
                problems.append(f"{code}: missing key {key}")
        if len(p.get("FlowTitles", [])) != len(FLOW_FILES):
            problems.append(f"{code}: FlowTitles count {len(p.get('FlowTitles', []))} != {len(FLOW_FILES)}")
        if len(p.get("FlowDescs", [])) != len(FLOW_FILES):
            problems.append(f"{code}: FlowDescs count {len(p.get('FlowDescs', []))} != {len(FLOW_FILES)}")
    missing_flows = [rel for rel in FLOW_FILES if not (root / rel).is_file()]
    if missing_flows:
        problems.append(f"missing flow templates: {missing_flows}")
    exe = ugene_gui_path(root)
    if not exe.is_file():
        problems.append(f"missing UGENE GUI: {exe}")
    for name in ("start-ugene-opencloning", "start-opencloning-web", "start-opencloning-mcp"):
        if not (root / (name + SCRIPT_EXT)).is_file():
            problems.append(f"missing script: {name + SCRIPT_EXT}")
    print(json.dumps({
        "ok": not problems,
        "root": str(root),
        "detected_language": current_lang,
        "languages": LANG_CODES,
        "flow_count": len(FLOW_FILES),
        "problems": problems,
    }, ensure_ascii=False, indent=2))
    return 0 if not problems else 1


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=None, help="Portable package root (default: auto-detect)")
    ap.add_argument("--self-test", action="store_true", help="Validate paths/language packs without opening a window")
    args = ap.parse_args(argv)
    root = Path(args.root).resolve() if args.root else detect_root()
    packs = load_packs()
    lang = detect_language(root, packs)
    if args.self_test:
        return self_test(root, packs, lang)
    return run_ui(root, packs, lang)


if __name__ == "__main__":
    raise SystemExit(main())
