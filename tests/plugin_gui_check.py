"""Optional GUI check of the native OpenCloning plugin inside the portable UGENE.

Runs on the host Python (not the bundled runtime) and needs pywinauto, e.g.
``python -m pip install --target tmp/pydeps pywinauto==0.6.9`` with
``PYWINAUTO_PATH=tmp/pydeps``. It starts the bundled local OpenCloning web app,
opens an annotated plasmid in ``dist/.../UGENE/ugeneui.exe``, drives the
right-click menu (OpenCloning > Send vector) through UI Automation and verifies
the job in the local import API. Only processes started by this script are
stopped afterwards. Do not run it while another UGENE instance is open; run
``bridge/sanitize_ugene_ini.py`` on the package UGENE.ini afterwards.

Usage: python tests/plugin_gui_check.py
"""

from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

_PYDEPS = os.environ.get("PYWINAUTO_PATH")
if _PYDEPS:
    sys.path.insert(0, _PYDEPS)
try:
    from pywinauto import Desktop  # noqa: E402
except ImportError:
    print("pywinauto is required: python -m pip install --target tmp/pydeps pywinauto==0.6.9")
    print("then set PYWINAUTO_PATH=tmp/pydeps")
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist" / "UGENE-OpenCloning-Portable"
UG = DIST / "UGENE"
GB = ROOT / "repro" / "st4cl1" / "pET28a_St4CL1_His_annotated.gb"
EXPECTED_LEN = 6862

results: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    results.append((name, ok, detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}{f'  ({detail})' if detail else ''}", flush=True)


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def http(url: str, data: bytes | None = None, method: str | None = None):
    req = urllib.request.Request(url, data=data, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()


def popup_menus(pid: int, main_title: str):
    """Top-level popup windows of the UGENE process that contain menu items."""
    found = []
    for w in Desktop(backend="uia").windows(process=pid):
        try:
            if w.window_text() == main_title:
                continue
            items = w.descendants(control_type="MenuItem")
        except Exception:  # noqa: BLE001
            continue
        if items:
            found.append((w, items))
    return found


def click_menu_item(pid: int, main_title: str, prefix: str, timeout: float = 20.0):
    deadline = time.time() + timeout
    while time.time() < deadline:
        for w, items in popup_menus(pid, main_title):
            for item in items:
                text = item.window_text().replace("&", "")
                if text.lower().startswith(prefix.lower()):
                    rect = item.rectangle()
                    item.click_input(coords=(max(rect.width() // 2, 1), max(rect.height() // 2, 1)))
                    return text
        time.sleep(0.4)
    return ""


def menu_texts(pid: int, main_title: str) -> list[str]:
    texts = []
    for w, items in popup_menus(pid, main_title):
        texts.extend(i.window_text().replace("&", "") for i in items)
    return texts


def main() -> int:
    port = free_port()
    base = f"http://127.0.0.1:{port}"
    web_py = UG / "opencloning" / "runtime" / "python" / "python.exe"
    log_dir = Path(os.environ.get("TEMP", "."))
    log_dir.mkdir(exist_ok=True)
    web_log = open(log_dir / "plugin_check_web.log", "w", encoding="utf-8")
    web = subprocess.Popen(
        [str(web_py), str(UG / "opencloning" / "web" / "opencloning_web.py")],
        cwd=str(UG / "opencloning" / "web"),
        env={**os.environ, "OPENCLONING_WEB_PORT": str(port), "OPENCLONING_NO_BROWSER": "1"},
        stdout=web_log,
        stderr=subprocess.STDOUT,
    )
    ugene = None
    try:
        for _ in range(60):
            try:
                if http(base + "/local_import/ping")[0] == 200:
                    break
            except Exception:  # noqa: BLE001
                pass
            time.sleep(1)
        check("local web app answers /local_import/ping", http(base + "/local_import/ping")[0] == 200)

        env = {**os.environ, "OPENCLONING_NO_BROWSER": "1", "OPENCLONING_WEB_PORT": str(port), "QT_FONT_DPI": "96"}
        ugene = subprocess.Popen([str(UG / "ugeneui.exe"), str(GB)], cwd=str(UG), env=env)
        pid = ugene.pid
        main = None
        deadline = time.time() + 120
        while time.time() < deadline and main is None:
            for w in Desktop(backend="uia").windows(process=pid):
                try:
                    title = w.window_text()
                except Exception:  # noqa: BLE001
                    continue
                if title and "UGENE" in title and rectangle_ok(w):
                    main = w
                    break
            if main is None:
                time.sleep(1)
        check("UGENE main window appears", main is not None)
        if main is None:
            return 1
        main_title = main.window_text()
        print("main window:", main_title, flush=True)
        # Give the document time to finish loading.
        time.sleep(8.0)
        main.set_focus()
        time.sleep(1.0)
        rect = main.rectangle()
        # Right-click inside the sequence/annotation area (middle of the window).
        main.click_input(button="right", coords=(rect.width() // 2, int(rect.height() * 0.55)))
        time.sleep(1.5)
        texts = menu_texts(pid, main_title)
        print("context menu items:", texts[:40], flush=True)
        check("right-click context menu shows the OpenCloning submenu", any(t.lower() == "opencloning" for t in texts), str(texts[:30]))
        clicked = click_menu_item(pid, main_title, "OpenCloning")
        check("OpenCloning submenu opens", bool(clicked), clicked)
        time.sleep(1.0)
        sub_texts = menu_texts(pid, main_title)
        print("submenu items:", [t for t in sub_texts if t.lower().startswith("send")], flush=True)
        vector_item = next((t for t in sub_texts if t.lower().startswith("send vector")), "")
        check("submenu offers 'Send vector ... to OpenCloning'", bool(vector_item), vector_item)
        clicked = click_menu_item(pid, main_title, "Send vector")
        check("send vector action triggered", bool(clicked), clicked)

        job = None
        deadline = time.time() + 90
        while time.time() < deadline and job is None:
            status, body = http(base + "/local_import/inbox")
            if status == 200:
                jobs = json.loads(body.decode("utf-8")).get("jobs", [])
                job = next((j for j in jobs if EXPECTED_LEN in j.get("lengths", [])), None)
            if job is None:
                time.sleep(1.5)
        check("plugin sent the vector to the local import API", job is not None, json.dumps(job) if job else "no job within 90s")
        if job is not None:
            check("job keeps length and circular topology", job["lengths"] == [EXPECTED_LEN] and job["circular"] == [True], f"{job['lengths']} {job['circular']}")
            status, body = http(base + f"/local_import/job/{job['token']}.json")
            strategy = json.loads(body.decode("utf-8"))
            content = strategy["sequences"][0]["file_content"]
            features = [ln for ln in content.splitlines() if ln[:5] == "     " and ln[5:16].strip() and not ln.startswith("                     /")]
            check("job strategy carries the annotations", len(features) >= 3, f"{len(features)} features: {[f.split()[0] for f in features][:8]}")
            check("ack marks the job delivered", http(base + f"/local_import/ack/{job['token']}", data=b"", method="POST")[0] == 200 and http(base + "/local_import/inbox")[1].count(job["token"].encode()) == 0)
    finally:
        if ugene is not None and ugene.poll() is None:
            ugene.terminate()
            try:
                ugene.wait(timeout=15)
            except subprocess.TimeoutExpired:
                ugene.kill()
        if web.poll() is None:
            web.terminate()
            try:
                web.wait(timeout=15)
            except subprocess.TimeoutExpired:
                web.kill()
        web_log.close()

    failed = [r for r in results if not r[1]]
    print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
    return 1 if failed else 0


def rectangle_ok(w) -> bool:
    try:
        r = w.rectangle()
        return r.width() > 300 and r.height() > 200
    except Exception:  # noqa: BLE001
        return False


if __name__ == "__main__":
    raise SystemExit(main())
