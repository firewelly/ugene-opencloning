# UGENE 53.1 + OpenCloning 3.5.0 + Geneious-style Portable — Release Notes v1.3.0

Release date: 2027-01-02
Baseline: UGENE 53.1 source build (GPL-2.0, compiled from the official 53.1 source tag + OpenCloning plugin) + OpenCloning 3.5.0 (MIT)
Platform: **macOS ARM64 / Apple Silicon** (.zip), no installation required. The Windows x64 v1.2.0 asset and the Linux x86_64 v1.0.0 asset remain available on their respective releases. This is the first **native ARM64** UGENE 53.1 build — official UGENE macOS packages are x86_64-only (Rosetta).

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

## What's new in v1.3.0 (2027-01-02)

1. **Native macOS ARM64 port of the whole integration.** UGENE 53.1 with the
   OpenCloning plugin is compiled from source for Apple Silicon
   (`scripts/build_ugene_source_macos.sh`, Homebrew `qt@5` 5.15.19 arm64,
   CMake/Ninja, Release) — the first native-ARM64 UGENE 53.1 build. The source
   patches on top of the `53.1-opencloning-plugin` branch:
   - `CMakeLists.txt` honours `-DCMAKE_OSX_ARCHITECTURES` and defaults to
     `arm64` (deployment target 11.0) on Apple Silicon hosts instead of the
     hardcoded x86_64;
   - the vendored samtools/htscodecs `rANS_static4x16pr.c` falls back to plain
     C on Apple arm64 (`HTSCODECS_DISABLE_NEON`) because the vendored copy lacks
     `rANS_static32x16pr_neon.c` (fixes the U2Algorithm link failure);
   - the OpenCloning plugin's bridge search is cross-platform
     (`oc-bridge` instead of `oc-bridge.exe`, searching upward from the bundle's
     `Contents/MacOS` so `UGENE.app` finds `UGENE/opencloning/bridge/oc-bridge`).
2. **Portable package layout follows the official UGENE macOS bundle recipe**:
   `UGENE/UGENE.app/Contents/MacOS/` holds the executables, UGENE libraries,
   all non-developer plugins (including `libopencloning.dylib`), sample data and
   translations; Qt 5.15 frameworks are bundled via `macdeployqt` into
   `Contents/Frameworks`; every Mach-O is re-signed ad hoc (`codesign -s -`,
   required on arm64) and the bundle carries no Homebrew/user-absolute load
   paths, so it runs from any folder. Gatekeeper note: the build is unsigned
   for distribution — remove quarantine with `xattr -cr UGENE` or right-click ▸
   Open on first launch (see README-Portable.md).
3. **macOS launchers**: `start-ugene-opencloning.command`/`.sh` (UGENE with the
   Geneious `UGENE.ini` + `workflow_output`), `start-opencloning-web`,
   `start-opencloning-mcp`, `install-vector-design-skills`,
   `configure-zcode-mcp`, `configure-vscode-mcp`, `create-shortcuts` — each as a
   double-clickable `.command` and a terminal-friendly `.sh`. The Tkinter
   8-language launcher (`UGENE-OpenCloning-Launcher.command`) and
   `create_shortcuts_macos.py` (creates `.app` launcher bundles + optional
   desktop aliases) are shared with the Linux package.
4. **Bundled runtime**: python-build-standalone CPython 3.12.16 (macOS aarch64)
   with the same pinned OpenCloning 3.5.0 (hardened local-import API,
   `portable-geneious-theme` branch) and `opencloning-mcp 0.1.0` as Windows/Linux.
5. **New macOS test suites**: `tests/e2e_macos_test.py` (non-GUI: bridge CLI,
   `.etc` end-to-end, workflow templates, bundle integrity incl. arm64 slices /
   ad-hoc signatures / no Homebrew leakage, relocation, `ugenecl`, web app, MCP,
   release zip) and `tests/e2e_gui_macos_test.py` (Tk launcher in-process,
   real launcher subprocess, UGENE GUI plugin menu driven through the macOS
   accessibility tree — Actions ▸ OpenCloning lists the send actions and a real
   "Send vector" click posts the vector into the local web app inbox — plus
   wizard launches from `start-ugene-opencloning.sh`).
   **Verification (v1.3.0): `tests/e2e_macos_test.py` 131/131 checks passed,
   `tests/e2e_gui_macos_test.py` 26/26 GUI checks passed.**

## What's new in v1.2.0 (2026-12-31)

1. **UGENE fully rebuilt from source.** The UGENE executables, libraries and all
   34 plugins in the package are compiled from the official UGENE 53.1 source tag
   with the OpenCloning plugin built in-tree (same toolchain for every binary:
   Qt 5.15.2 msvc2019_64 + MSVC 2022, Release). Previously the package used the
   prebuilt official binaries plus a plugin compiled separately against them.
   `UGENE-BUILD-INFO.txt` in the package root lists every replaced file;
   `scripts/build_ugene_source.cmd` performs the clean rebuild and
   `scripts/build_portable.py --ugene-build <build>\dist` packages it.
2. **Local import API hardened** (upstream review rounds on
   https://github.com/OpenCloning/OpenCloning/pull/359):
   - every request must target a loopback `Host` (`localhost`, `127.0.0.1`, `::1`)
     and, for browsers, a loopback `Origin`; anything else is rejected with HTTP 403
     before the upload is parsed or any job state changes (blocks cross-site posts
     and DNS-rebinding reads);
   - `GET /local_import/job/{token}.json` is read-only; the frontend acknowledges
     with `POST /local_import/ack/{token}` only after the strategy is applied;
   - a failed seed import (`/?local_import=<token>`) is handed back to inbox polling
     and retried with backoff; failed jobs raise visible alerts (max 5 retries);
   - inbox polling, job download, seed load and ack use the configured backend
     client (`backendUrl`), merge into an existing canvas keeps primers and the
     description, and inbox polling is paused while an initial URL load runs;
   - `LOCAL_IMPORT_FRONTEND_URL` sets the frontend address used in job links when
     frontend and backend run on separate origins (default: request address);
   - the gunicorn configuration forces a single worker when local import is enabled
     (jobs live in process memory).
3. **Verification** (v1.2.0): `tests/e2e_test.py` 179/179 checks,
   `tests/e2e_gui_test.py` 24/24 GUI checks, OpenCloning backend tests 32 passed,
   JS unit tests 344 passed, and 14 headless-browser checks of the seed retry /
   no-duplicate import behaviour against the bundled local web app.

## What was new in v1.1.0 (2026-12-30)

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
UGENE-53.1-OpenCloning-Geneious-Portable-v1.2.0/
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
├── UGENE-BUILD-INFO.txt             Provenance of the UGENE source build (source tag, toolchain, replaced files)
├── THIRD_PARTY_LICENSES/            Third-party licenses (including OpenCloning MIT)
├── icons/                           ugene.ico, opencloning.ico
├── manual/                          Offline HTML manual (English)
└── UGENE/                           UGENE 53.1 portable (Geneious theme, built from source)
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

macOS package (`UGENE-53.1-OpenCloning-Geneious-Portable-v1.3.0-macos-arm64/`, release `.zip`) — native
ARM64 UGENE 53.1 built from source inside an app bundle, bundled Qt 5.15 frameworks, macOS standalone
Python runtime (`UGENE/opencloning/runtime/python/bin/python3`) and the shared Tkinter launcher:

```
├── UGENE-OpenCloning-Launcher.command / .sh   Tkinter launcher (10 workflows, web app, tools; 8 languages)
├── start-ugene-opencloning.command / .sh      Launch UGENE (UGENE.ini, workflow_output)
├── start-opencloning-web.command / .sh        Launch the local OpenCloning web app
├── start-opencloning-mcp.command / .sh        Launch the OpenCloning MCP server
├── install-vector-design-skills.command / .sh Install vector-design + plasmid-map skills to ~/.agents/skills
├── configure-zcode-mcp.command / .sh          Register the OpenCloning MCP server in ZCode
├── configure-vscode-mcp.command / .sh         Register the OpenCloning MCP server in VS Code
├── create-shortcuts.command / .sh             Create .app launcher bundles (Apps/) + desktop aliases
├── create_shortcuts_macos.py                  .app bundle generator
├── UGENE/UGENE.app/Contents/MacOS/            ugeneui/ugenecl/ugenem/plugins_checker + UGENE libs +
│                                              plugins/ (libopencloning.dylib + all user plugins) + data/
├── UGENE/UGENE.app/Contents/Frameworks/       Bundled Qt 5.15 arm64 frameworks (macdeployqt)
├── UGENE/UGENE.ini                            Geneious colors, non-tabbed windows
└── UGENE/opencloning/bridge/oc-bridge         Bash bridge wrapper (bundled runtime)
```

First launch on macOS: the archive has no distribution signature. After unzipping run
`xattr -cr UGENE-53.1-OpenCloning-Geneious-Portable-v1.3.0-macos-arm64` once (or right-click ▸ Open
on the first UGENE start) to skip the Gatekeeper prompt.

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
   - Windows (v1.2.0 rebuild with the UGENE source build): `tests/e2e_test.py` 179/179 checks passed (bridge CLI,
     workflows, runtime, relocation, web app, MCP, release ZIP CRC/key files, source-built
     UGENE binaries and plugin artifacts); `tests/e2e_gui_test.py` 24/24 GUI checks passed
     (8 languages, 10 workflow wizards, local OpenCloning web button).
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
- macOS: the package is unsigned for distribution — Gatekeeper needs one-time approval
  (`xattr -cr <folder>` or right-click ▸ Open). The `vd.py map` Circular View renderer and the
  workflow write-sequence single-product limitation apply to macOS as on Linux; `vd.py map`
  uses the headless `plasmid-map` renderer. The macOS GUI suite needs Accessibility permission
  for the invoking terminal (System Events).
- Unofficial community build; not affiliated with or endorsed by UniPro/UGENE, Geneious, or OpenCloning.

## Licenses

- UGENE 53.1 — GPL-2.0. The binaries in this package were built from the public source tag
  `53.1` of https://github.com/ugeneunipro/ugene plus the OpenCloning plugin
  (`integrations/ugene-plugin` in the project repository, also submitted upstream as
  https://github.com/ugeneunipro/ugene/pull/2072); the build script is included.
- OpenCloning 3.5.0 — MIT. The bundled copy adds the local import API
  (https://github.com/OpenCloning/OpenCloning/pull/359; patch in `integrations/opencloning-local-import`).
- Bundled Python runtime and dependencies — their respective open-source licenses.

## Release artifacts

- macOS ARM64 v1.3.0: `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.3.0-macos-arm64.zip`
- Windows v1.2.0: `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.2.0.zip`
- Windows v1.1.0 and v1.0.0 ZIPs remain on their respective releases
- Linux v1.0.0: `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64.tar.gz` (available on the v1.0.0 release)
