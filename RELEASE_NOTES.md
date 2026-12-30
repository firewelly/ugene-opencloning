# UGENE 53.1 + OpenCloning 3.5.0 + Geneious-style Portable — Release Notes v1.1.0

Release date: 2026-12-30
Baseline: UGENE 53.1 official portable (GPL-2.0) + OpenCloning 3.5.0 (MIT)
Platform: Windows x64 (.zip), no installation required. The Linux x86_64 asset from v1.0.0 remains available on the v1.0.0 release.

## What this package is

A portable integration that extends UGENE 53.1 with OpenCloning 3.5.0 for in-silico vector and
plasmid construction, together with a Geneious Prime-style annotation theme and English documentation:

- **10 UGENE Workflow Designer wizards**:
  Gibson Assembly (2 / 3 fragments), Golden Gate / restriction-ligation (2 / 3 fragments), PCR,
  Restriction Digest, In-Fusion Assembly (2 fragments), Homologous Recombination, Gateway (BP/LR),
  and CRISPR HDR.
- **Native UGENE → OpenCloning send actions** (`UGENE/plugins/opencloning.dll`):
  the **OpenCloning** submenu in the UGENE **Actions** menu and in the right-click
  menus of sequence views, circular views and the annotations tree sends the whole
  vector (with annotations + topology), selected sequence region(s), or selected
  feature(s) directly to the local OpenCloning web app. Minus-strand features are
  reverse-complemented and feature types/qualifiers are preserved. The first send
  starts the bundled local web server automatically if needed; the original UGENE
  document is never modified.
- **Generic OpenCloning local-import API** (`/local_import/import`, `/inbox`,
  `/job/{token}.json`, `/ack`, `/ping`, `/status`; opt-in via
  `ENABLE_LOCAL_IMPORT=1` in upstream OpenCloning, enabled by the portable local
  web app). Open tabs poll the inbox every 2 seconds and import automatically;
  `oc-bridge send-web` uses the same API for scripts and automation.
- **`oc-bridge.exe` (Windows) / `oc-bridge` (Linux) / `vd.py bridge` CLI** (offline, in-process OpenCloning calls):
  `doctor`, `info`, `digest`, `gibson`, `restriction-ligation`, `in-fusion`, `in-vivo`,
  `homologous-recombination`, `gateway`, `crispr`, `cre-lox`, `ligation`, `pcr`, `primers`
  (simple-pair / gibson / homologous-recombination).
- **Local OpenCloning web app**: bundled FastAPI backend and built React frontend, launched by
  `启动OpenCloningWeb.bat` (Windows) / `start-opencloning-web.sh` (Linux), `OpenCloning Web.lnk`, or the launcher button. Default address
  `http://127.0.0.1:8000/` (next free port if busy), opens the browser automatically; pLannotate and
  experimental Assembler are disabled offline. Circular Map and feature colors use the Geneious
  palette via bundled `geneious-theme.js`.
- **UGENE Circular View map rendering**: `vd.py map` defaults to the bundled UGENE 53.1 Circular
  View renderer (`render_ugene_map.py` / `.ps1`) with the Geneious palette, exporting PNG / SVG / PDF
  and auto-cropping PNG margins. If UGENE cannot run or the input is linear, it falls back to the
  headless Geneious-style `draw_plasmid_map.py` (`--renderer plasmid-map` selects it explicitly).
  On Linux the headless `plasmid-map` renderer is always used (the UGENE Circular View automation is
  Windows PowerShell UI Automation only).
- **8-language graphical launcher** (Windows WinForms `UGENE-OpenCloning-Launcher.exe`; Linux Tkinter
  `UGENE-OpenCloning-Launcher.sh` + `launcher/Launcher.py`): English, Simplified Chinese,
  Traditional Chinese, Russian, Japanese, French, Korean, German; defaults to the OS language
  (Windows display language / Linux `LANG`/`LC_ALL`) and persists the user's selection in `launcher_language.txt`.
- **Optional OpenCloning MCP server** (`opencloning-mcp 0.1.0`): `启动OpenCloningMCP.bat` (Windows) /
  `start-opencloning-mcp.sh` (Linux) starts `http://localhost:8002/mcp`; registration helpers for ZCode and
  VS Code are included. The local `allowed_hosts` fix for MCP SDK DNS-rebinding protection is applied on both platforms.
- **Offline manual**: rebuilt from the English documentation set (UGENE User Manual, OpenCloning docs,
  customization manual, portable guide, release notes, and skills).

## What's new in v1.1.0 (2026-12-30)

1. **Native UGENE 53.1 plugin**: `Actions ▸ OpenCloning` and right-click context menu
   actions in sequence views, circular views and the annotations tree:
   - **Send vector '<name>' to OpenCloning** — whole sequence, all annotations and
     circular/linear topology preserved;
   - **Send region START..END to OpenCloning** — selected sequence region(s), linear,
     with overlapping annotations clipped to local coordinates;
   - **Send feature '<label>' to OpenCloning** (or **Send N features...**) — selected
     annotation(s), feature key and qualifiers preserved, minus-strand features
     reverse-complemented.
   The plugin writes a temporary GenBank file and invokes the bundled
   `ugene/opencloning/bridge/oc-bridge.exe send-web`, auto-starting the local
   OpenCloning web server if it is not already running.
2. **Generic local import API in OpenCloning** (also submitted upstream as
   https://github.com/OpenCloning/OpenCloning/pull/359): `/local_import/ping`,
   `/local_import/import`, `/local_import/inbox`, `/local_import/job/{token}.json`,
   `/local_import/ack/{token}`, `/local_import/status`; frontend inbox polling and
   `/?local_import=<token>` seed URL. Disabled by default upstream, enabled in the
   portable local web app.
3. **Generic bridge command**: `oc-bridge send-web --input FILE [--feature LABEL |
   --region START..END] [--circular true|false] [--source-name NAME] [--port ...]
   [--url ...] [--no-browser]`.
4. **Bug fix**: multi-record GenBank parsing no longer forces records after a
   circular record to be circular; per-record topology is preserved
   (`opencloning.dna_functions.custom_file_parser`, with regression test).
5. **Verification**: `tests/e2e_test.py` 166/166 checks (including plugin artifact
   and local-import checks); OpenCloning local-import unit tests 11 passed; UGENE UI
   verified with vector, region and negative-strand feature sends.

## Package contents

```
UGENE-53.1-OpenCloning-Geneious-Portable-v1.1.0/
├── UGENE-OpenCloning-Launcher.exe   Graphical launcher (10 workflows, local web app, tools; 8 languages)
├── 启动UGENE-OpenCloning.bat        Launch UGENE (QT_FONT_DPI=96, non-tabbed windows, workflow_output)
├── 启动OpenCloningWeb.bat           Launch the local OpenCloning web app
├── 启动OpenCloningMCP.bat           Launch the OpenCloning MCP server (http://localhost:8002/mcp)
├── 安装vector-design技能.bat        Install vector-design + plasmid-map skills to the user directory
├── 配置ZCode-MCP.bat                Register the OpenCloning MCP server in ZCode
├── 配置VSCode-MCP.bat               Register the OpenCloning MCP server in VS Code
├── 创建快捷方式.bat                 Create relative-path shortcuts (launcher, UGENE, OpenCloning Web/MCP)
├── README-Portable.md               User guide (English)
├── CUSTOMIZATION_MANUAL.md          Complete modification/customization manual (English)
├── RELEASE_NOTES.md                 This file
├── THIRD_PARTY_LICENSES/            Third-party licenses (including OpenCloning MIT)
├── icons/                           ugene.ico, opencloning.ico
├── manual/                          Offline HTML manual (English)
└── UGENE/                           UGENE 53.1 portable (Geneious theme)
    ├── UGENE.ini                    Geneious colors, non-tabbed windows, feature-label settings
    ├── ExternalToolConfig/oc_*.etc  10 OpenCloning external-tool elements
    ├── data/workflow_samples/OpenCloning/*.uwl  10 wizard workflow templates
    ├── plugins/opencloning.dll + opencloning.plugin  Native UGENE OpenCloning plugin (Actions / right-click)
    └── opencloning/
        ├── bridge/                  oc-bridge.exe + opencloning_bridge.py
        ├── runtime/python/          Bundled Python 3.12 + opencloning 3.5.0 + opencloning-mcp
        ├── web/                     Local OpenCloning web app (backend + built React frontend)
        ├── workflows/               Wizard template copies
        ├── examples/                Example GenBank inputs
        ├── skill/                   vector-design and plasmid-map skills
        └── mcp/                     MCP configuration and registration scripts
```

Linux package (`UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64/`, release `.tar.gz`) — same
`UGENE/` layout with the official UGENE 53.1 Linux x86_64 binaries, bundled Qt 5.15.6 libraries, Linux standalone
Python runtime (`UGENE/opencloning/runtime/python/bin/python3`) and Tkinter launcher:

```
├── UGENE-OpenCloning-Launcher.sh    Tkinter launcher (10 workflows, local web app, tools; 8 languages)
├── start-ugene-opencloning.sh       Launch UGENE (QT_FONT_DPI=96, --ini-file, workflow_output)
├── start-opencloning-web.sh         Launch the local OpenCloning web app
├── start-opencloning-mcp.sh         Launch the OpenCloning MCP server
├── install-vector-design-skills.sh  Install vector-design + plasmid-map skills to ~/.agents/skills
├── configure-zcode-mcp.sh           Register the OpenCloning MCP server in ZCode
├── configure-vscode-mcp.sh          Register the OpenCloning MCP server in VS Code
├── create-shortcuts.sh              Create .desktop shortcuts (root + Desktop/applications)
├── create_shortcuts_linux.py        .desktop shortcut generator
├── UGENE/ugeneui, ugenecl, ugenem   Official UGENE 53.1 Linux build
├── UGENE/UGENE.ini                  Geneious colors, non-tabbed windows
└── UGENE/opencloning/bridge/oc-bridge   Bash bridge wrapper (bundled runtime)
```

## Highlights in this build

1. **Geneious-style theme**: 78 groups / 84 feature types applied to both raw GenBank keys and
   UGENE visual names; `source` visible by default; `CDS/promoter/RBS/terminator` qualifier labels
   enabled for Circular View. Multi-document window mode (`tabbed_windows=false`) and a 96-DPI
   small-font launcher are included.
2. **Ten wizard workflows** covering Gibson (2/3), Golden Gate (2/3), PCR, restriction digest,
   In-Fusion (2), homologous recombination, Gateway BP/LR, and CRISPR HDR.
3. **Complete local OpenCloning web app** with Geneious-palette Circular Map display; no direct
   PNG/SVG map export is provided upstream — use UGENE (`vd.py map`) for final map files.
4. **English documentation throughout**: README-Portable, CUSTOMIZATION_MANUAL, RELEASE_NOTES,
   offline manual, skills, design documents, and the reproduction report/PDF in the project repository.
5. **Verified end-to-end**:
   - Windows (v1.1.0 rebuild): `tests/e2e_test.py` 166/166 checks passed (bridge CLI,
     workflows, runtime, relocation, web app, MCP, release ZIP CRC/key files, plugin
     artifacts); `tests/e2e_gui_test.py` 24/24 GUI checks passed (8 languages, 10 workflow
     wizards, local OpenCloning web button).
   - Linux: `tests/e2e_linux_test.py` 178/178 checks passed (bridge CLI, `.etc` end-to-end, workflow
     templates, portable integrity/permissions, relocation, `ugenecl` headless, local web app, MCP
     server, release `.tar.gz`).
   - Linux GUI: `tests/e2e_gui_linux_test.py` 68/68 GUI checks passed (Tkinter launcher 8-language
     switching/persistence, all tool buttons, real X11 window; all 10 workflow buttons open the
     matching wizard, fill every wizard page and Run, verified GenBank products; `start-ugene-opencloning.sh`
     argument order; local OpenCloning web UI rendered in headless Edge).
6. **Linux x86_64 portable build**: official UGENE 53.1 Linux build with the same Geneious
   `UGENE.ini` (sanitized `[annotation_settings]` + `tabbed_windows=false`), shell equivalents of all
   launcher/helper scripts, `oc-bridge` bash wrapper, Tkinter 8-language launcher with the same 10
   workflows, `.desktop` shortcut generator, and a python-build-standalone Linux runtime with the
   same pinned OpenCloning 3.5.0 package set as Windows.
7. **Reproduction report**: the repository includes an English HTML/PDF report reproducing the
   pET28a–St4CL1 Gibson build (6862 bp circular plasmid) with CLI and GUI screenshots and a UGENE
   Circular View map in the Geneious palette.

## Known limitations

- In-silico design aid only; not a substitute for wet-lab verification.
- GenBank files do not preserve OpenCloning sticky-end overhang metadata; use the Golden Gate
  workflow with original fragments + enzyme for restriction-based assembly.
- CRISPR covers OpenCloning HDR simulation with user-provided guides; pLannotate automatic
  annotation and the experimental Assembler are disabled offline.
- OpenCloning MCP is the upstream experimental proof-of-concept package; its interface may change.
- Linux GUI requires an X11/XWayland desktop with libGL/libX11 (Qt 5.15.6 libraries are bundled);
  `ugenecl` works headless with `QT_QPA_PLATFORM=offscreen`.
- In multi-product reactions (e.g. Golden Gate 2 fragments, Gateway), the UGENE Workflow Designer
  write-sequence actor only collects the first product (`$out`); use the `oc-bridge` CLI with `--output`
  or `--out-dir` to obtain all product files (`_2`, `_3`, ...).
- Linux GUI automation (`tests/e2e_gui_linux_test.py`) requires an X11/XWayland session, AT-SPI
  (PyGObject in the system Python) and `xwininfo`; it is not run in headless CI.
- Linux `vd.py map` always uses the headless `plasmid-map` renderer (UGENE Circular View automation is
  PowerShell/Windows UI Automation only).
- Unofficial community build; not affiliated with or endorsed by UniPro/UGENE, Geneious, or OpenCloning.

## Licenses

- UGENE 53.1 — GPL-2.0.
- OpenCloning 3.5.0 — MIT.
- Bundled Python runtime and dependencies — their respective open-source licenses.

## Release artifacts

- Windows v1.1.0: `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.1.0.zip`
- Linux v1.0.0: `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64.tar.gz` (available on the v1.0.0 release)
