# UGENE + OpenCloning Portable — User Guide

This is a portable package for **Windows x64**, **Linux x86_64** and **macOS ARM64 (Apple Silicon)** that can be copied/moved as a whole:
**UGENE 53.1** (sequence analysis / Workflow Designer) + **OpenCloning 3.5.0** (in-silico vector design:
Gibson / Golden Gate / PCR / restriction-ligation, etc.; includes a local web app) + `vector-design` / `plasmid-map`
skills + optional OpenCloning MCP server; bundled with a Geneious-style color theme.
All builds contain the same `UGENE/` tree (UGENE binaries, `opencloning/` runtime, workflows, skills, web app, docs);
only the launcher and helper scripts differ per platform (`*.exe`/`*.bat` on Windows, `*.sh` + Tkinter on Linux,
`*.command`/`*.sh` + Tkinter + `UGENE.app` on macOS).

> - **Detailed single-file HTML manual (Chinese, screenshots, step-by-step, embedded manuals):** `UGENE-OpenCloning-Portable-Manual.html`

## What's in the folder

```
UGENE-OpenCloning-Portable\
├── UGENE-OpenCloning-Launcher.exe   ← GUI launcher (workflows / local web app / tools / manual, 8 UI languages)
├── 启动UGENE-OpenCloning.bat        ← Launch the UGENE portable edition
├── 启动OpenCloningWeb.bat           ← Launch the local OpenCloning web app (opens browser automatically)
├── 启动OpenCloningMCP.bat           ← Launch the OpenCloning MCP server (http://localhost:8002/mcp)
├── 安装vector-design技能.bat        ← Install vector-design + plasmid-map to %USERPROFILE%\.agents\skills
├── 配置ZCode-MCP.bat                ← Register the OpenCloning MCP in the current user's ZCode configuration
├── 配置VSCode-MCP.bat               ← Register the OpenCloning MCP in the current user's VS Code mcp.json
├── 创建快捷方式.bat                 ← Create relative-path shortcuts in the root folder and on the desktop (UGENE + OpenCloning / OpenCloning MCP / OpenCloning Web / workflow launcher)
├── workflow_output\                 ← Default workflow output directory (created automatically on first launch; one subdirectory per run)
├── manual\                           ← Offline manual (official UGENE manual + OpenCloning docs + modification notes + skills)
├── README-Portable.md               ← This file
├── RELEASE_NOTES.md                 ← Version notes and list of changes
├── UGENE-BUILD-INFO.txt             ← Windows: UGENE binaries compiled from the official 53.1 source tag (list of built files)
├── create_shortcuts.py              ← Relative-path shortcut generation script (called by 创建快捷方式.bat)
├── icons\                           ← ugene.ico / opencloning.ico (shortcut icons)
├── THIRD_PARTY_LICENSES\            ← OpenCloning MIT and other licenses
└── UGENE\
    ├── ugeneui.exe                  ← UGENE 53.1 (with Geneious color scheme); Windows build compiled from source, see UGENE-BUILD-INFO.txt
    ├── CustomExternalToolConfig\opencloning_bridge.xml
    ├── ExternalToolConfig\oc_*.etc  ← 10 OpenCloning external tool elements
    ├── data\workflow_samples\OpenCloning\*.uwl  ← 10 wizard-style workflow templates
    ├── plugins\opencloning.dll + opencloning.plugin  ← native UGENE → OpenCloning context-menu actions
    └── opencloning\
        ├── bridge\oc-bridge.exe + opencloning_bridge.py   ← CLI bridge (no server)
        ├── runtime\python\          ← Standalone Python 3.12 + bundled full opencloning 3.5.0 + opencloning-mcp
        ├── web\                     ← Local OpenCloning web app (FastAPI backend + built React frontend)
        ├── workflows\*.uwl          ← Template copies
        ├── examples\                ← Example fragments frag1/frag2/pcr_template/demo_vector
        ├── skill\vector-design\     ← vector-design skill (SKILL.md + scripts\vd.py)
        ├── skill\plasmid-map\       ← Vector map skill (defaults to UGENE Circular View + Geneious colors; headless fallback)
        └── mcp\                     ← MCP configuration examples, registration scripts, docs
```

Linux build (`UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64/`):

```
├── UGENE-OpenCloning-Launcher.sh    ← Tkinter GUI launcher (10 workflows / local web app / tools, 8 UI languages)
├── start-ugene-opencloning.sh       ← Launch the UGENE Linux portable edition (QT_FONT_DPI=96, --ini-file, workflow_output)
├── start-opencloning-web.sh         ← Launch the local OpenCloning web app (opens browser automatically)
├── start-opencloning-mcp.sh         ← Launch the OpenCloning MCP server (http://localhost:8002/mcp)
├── install-vector-design-skills.sh  ← Install vector-design + plasmid-map to ~/.agents/skills
├── configure-zcode-mcp.sh           ← Register the OpenCloning MCP in ~/.zcode/cli/config.json
├── configure-vscode-mcp.sh          ← Register the OpenCloning MCP in ~/.config/Code/User/mcp.json
├── create-shortcuts.sh              ← Create .desktop shortcuts in the root folder and on the Desktop / applications menu
├── workflow_output/                 ← Default workflow output directory (created automatically on first launch)
├── manual/                          ← Offline manual
├── README-Portable.md / RELEASE_NOTES.md / CUSTOMIZATION_MANUAL.md
├── create_shortcuts_linux.py        ← .desktop shortcut generation script (called by create-shortcuts.sh)
├── icons/                           ← ugene.png / opencloning.png (and .ico for Windows)
├── THIRD_PARTY_LICENSES/
└── UGENE/
    ├── ugeneui / ugenecl / ugenem   ← Official UGENE 53.1 Linux x86_64 build (bundled Qt 5.15.6 libraries; Geneious theme via UGENE.ini)
    ├── CustomExternalToolConfig/opencloning_bridge.xml  ← executableName `oc-bridge`
    ├── ExternalToolConfig/oc_*.etc  ← 10 OpenCloning external tool elements (unchanged)
    ├── data/workflow_samples/OpenCloning/*.uwl  ← 10 wizard-style workflow templates
    └── opencloning/
        ├── bridge/oc-bridge + opencloning_bridge.py   ← bash bridge wrapper + CLI bridge (no server)
        ├── runtime/python/bin/python3  ← Standalone Python 3.12 + bundled opencloning 3.5.0 + opencloning-mcp
        ├── web/                     ← Local OpenCloning web app (FastAPI backend + built React frontend)
        ├── workflows/ examples/ skill/ mcp/
        └── launcher/Launcher.py + languages.json  ← Tkinter launcher and 8-language UI data
```

macOS ARM64 build (`UGENE-53.1-OpenCloning-Geneious-Portable-v1.3.0-macos-arm64/`) — **native Apple Silicon
UGENE 53.1 compiled from source** (official UGENE macOS packages are x86_64/Rosetta-only):

```
├── UGENE-OpenCloning-Launcher.command / .sh  ← Tkinter GUI launcher (10 workflows / local web app / tools, 8 UI languages)
├── start-ugene-opencloning.command / .sh     ← Launch the UGENE macOS portable edition (UGENE.ini, workflow_output)
├── start-opencloning-web.command / .sh       ← Launch the local OpenCloning web app (opens browser automatically)
├── start-opencloning-mcp.command / .sh       ← Launch the OpenCloning MCP server (http://localhost:8002/mcp)
├── install-vector-design-skills.command / .sh ← Install vector-design + plasmid-map to ~/.agents/skills
├── configure-zcode-mcp.command / .sh         ← Register the OpenCloning MCP in ~/.zcode/cli/config.json
├── configure-vscode-mcp.command / .sh        ← Register the OpenCloning MCP in ~/Library/Application Support/Code/User/mcp.json
├── create-shortcuts.command / .sh            ← Create .app launcher bundles in Apps/ (+ optional desktop aliases)
├── create_shortcuts_macos.py                 ← .app bundle generation script (called by create-shortcuts)
├── workflow_output/                          ← Default workflow output directory (created automatically on first launch)
├── manual/  icons/  THIRD_PARTY_LICENSES/    ← Same as Linux
└── UGENE/
    ├── UGENE.ini                             ← Geneious colors, non-tabbed windows
    ├── CustomExternalToolConfig/opencloning_bridge.xml  ← executableName `oc-bridge` (bundle-relative path)
    ├── ExternalToolConfig/oc_*.etc           ← 10 OpenCloning external tool elements (unchanged)
    ├── UGENE.app/Contents/MacOS/             ← ugeneui/ugenecl/ugenem + UGENE libraries + plugins/ (incl. libopencloning.dylib)
    │                                            + data/ (samples, workflow_samples) + translations
    ├── UGENE.app/Contents/Frameworks/        ← Bundled Qt 5.15 arm64 frameworks
    └── opencloning/
        ├── bridge/oc-bridge + opencloning_bridge.py   ← bash bridge wrapper + CLI bridge (no server)
        ├── runtime/python/bin/python3  ← Standalone Python 3.12 (macOS aarch64) + opencloning 3.5.0 + opencloning-mcp
        ├── web/ workflows/ examples/ skill/ mcp/ launcher/
        └── ...
```

**First launch on macOS (Gatekeeper):** the archive carries no distribution signature. After unzipping, run once:

```bash
xattr -cr UGENE-53.1-OpenCloning-Geneious-Portable-v1.3.0-macos-arm64
```

or right-click `UGENE.app` → **Open** on the first start (then confirm). Everything inside is ad-hoc
signed and self-contained (Qt frameworks bundled, no Homebrew paths), so the folder can be moved freely.

## 0. Launcher and UI languages

- **Windows:** double-click `UGENE-OpenCloning-Launcher.exe` (or `流程启动器.lnk` in the root folder).
- **Linux:** run `./UGENE-OpenCloning-Launcher.sh` (or double-click the `.desktop` shortcut created by `./create-shortcuts.sh`).
- **macOS:** run `./UGENE-OpenCloning-Launcher.command` (or double-click it — Terminal.app runs it; or use the `.app` bundles in `Apps/` created by `create-shortcuts.command`).

There is a language dropdown in the upper-right corner, offering 8 UI languages in the following order:

`English`, `Simplified Chinese`, `Traditional Chinese`, `Russian`, `Japanese`, `French`, `Korean`, `German`

- On first launch, the language is selected automatically based on the operating-system language (Windows display language; Linux `LANG`/`LC_ALL`, e.g. `zh_CN.UTF-8` → Simplified Chinese, `zh_TW.UTF-8` → Traditional Chinese, `ru_RU.UTF-8` → Russian, otherwise English);
- Switching takes effect immediately and is written to `launcher_language.txt`; subsequent launches use the last selection (delete this file to revert to system-language selection).
- Three main buttons:
  - **Open Selected Workflow (UGENE)**: launches UGENE and directly opens the selected wizard (Gibson / Golden Gate / PCR / restriction digest);
  - **Launch Blank UGENE Workbench**; **Open Local OpenCloning Web App**: launches the local OpenCloning app and opens it in the browser.
- Tool buttons below: Launch OpenCloning MCP, Install/Update Skills, Configure ZCode/VS Code MCP, Example Fragments, Offline Manual,
  User Guide, Release Notes, Modification Notes.

## 1. UGENE GUI

Start UGENE:
- **Windows:** double-click `启动UGENE-OpenCloning.bat` (or use the workflow button in the launcher);
- **Linux:** run `./start-ugene-opencloning.sh` (or use the workflow button in the launcher);
- **macOS:** run `./start-ugene-opencloning.sh` in a terminal, or double-click `start-ugene-opencloning.command` (after the one-time Gatekeeper approval above).

Then go to **Run or Create Workflow** → **Samples** → filter `OpenCloning` → **10 wizard-style templates**:
- 6 original: Gibson 2/3 fragments, Golden Gate 2/3 fragments, PCR, restriction digest;
- 4 new: In-Fusion (2 fragments, default 15 bp homology), homologous recombination (template + donor/insert), Gateway (BP/LR),
  CRISPR HDR (template + donor + guide RNA).

- On the first few pages, select input fragments (examples are available in `UGENE\opencloning\examples\`);
- On the last page, enter parameters (homology length / enzyme / primers / output path, etc.) → **Run**;
- Workflow output is written by default to `workflow_output\<timestamp>\` (Windows) or `workflow_output/<timestamp>/` (Linux) in the portable
  package root (the launcher and the `启动UGENE-OpenCloning.bat` / `start-ugene-opencloning.sh` scripts automatically pass
  `-workflow-output-dir`, so the "Choose Output Directory" dialog **that would otherwise block the wizard no longer appears**);
- If you run `ugeneui` / `ugeneui.exe` manually/directly (without the launcher/script), you can choose any writable directory in the dialog, or
  set the default output directory in Settings → Preferences → Workflow Designer.
- Note: the UGENE workflow writer collects only the first output of each external tool. Multi-product reactions (e.g. Golden Gate 2 fragments,
  Gateway) therefore write their first product to the workflow output; run the `oc-bridge` CLI with `--output` or `--out-dir` to get every product file.

Note: for URL-type fields in the wizard (such as Output folder for restriction digest), after entering a value it is recommended to press Tab or click elsewhere before clicking Run;
clicking the "..." button on the right to select a folder is the most reliable. Do not run `ugenecl` / `ugenecl.exe` at the same time while the UGENE GUI is running.

## 2. Local OpenCloning web app (works offline)

How to launch (any of the following):

- Click **Open Local OpenCloning Web App** on the launcher's main screen;
- **Windows:** double-click `启动OpenCloningWeb.bat` in the root folder (or `OpenCloning Web.lnk`);
- **Linux:** run `./start-opencloning-web.sh` (or the `OpenCloning Web` `.desktop` shortcut);
- Command line/agent:
  - Windows: `UGENE\opencloning\runtime\python\python.exe UGENE\opencloning\skill\vector-design\scripts\vd.py web`
  - Linux: `UGENE/opencloning/runtime/python/bin/python3 UGENE/opencloning/skill/vector-design/scripts/vd.py web`
  (optional `--port 8000`, `--no-browser`).

Behavior:

- Starts the OpenCloning FastAPI backend using the package's standalone Python and serves the bundled OpenCloning React frontend;
- Default address `http://127.0.0.1:8000/` (if port 8000 is in use, subsequent ports are tried automatically), and the default browser opens after startup;
- Keep the command-line window open to use it; closing the window or pressing Ctrl+C stops the service;
- pLannotate automatic annotation and the experimental Assembler are disabled by default (the offline package has no external services); external imports such as Addgene/NCBI require an internet connection;
- The OpenCloning Circular Map view and feature colors have been changed to the Geneious color scheme via the built-in `geneious-theme.js`; the upstream UI has no button to export PNG/SVG directly, so for final vector/high-resolution images use UGENE (`vd.py map`);
- Can run at the same time as UGENE (does not interfere with the in-process bridge of `oc-bridge.exe`);
- Available environment variables: `OPENCLONING_WEB_PORT` (starting port), `OPENCLONING_NO_BROWSER=1` (do not open the browser automatically).

### Send a vector, region or feature directly from UGENE (right-click menu)

The bundled UGENE 53.1 includes the **OpenCloning integration** plugin
(`UGENE/plugins/opencloning.dll`). Open any nucleotide sequence in UGENE, then
right-click in the sequence view, circular view or annotations tree and choose
the **OpenCloning** submenu (the same submenu is also available under
**Actions > OpenCloning**):

- **Send vector '<name>' to OpenCloning** – sends the whole sequence with its
  annotations and circular/linear topology.
- **Send region START..END to OpenCloning** – select a region in the sequence
  view first (or use **Select sequence region...**) and send the selected
  region(s). Annotations overlapping the region are clipped to the extracted
  fragment; the extracted fragment is linear unless the selection covers the
  whole circular sequence.
- **Send feature '<label>' to OpenCloning** – select one or more features in the
  annotations tree (or click a feature in the sequence view) and send them as
  feature records. Minus-strand features are reverse-complemented and feature
  type/qualifiers are preserved.

The first send starts the bundled local OpenCloning web app automatically in the
background if it is not already running (default `127.0.0.1:8000`, next free port),
then opens the OpenCloning page. If an OpenCloning tab is already open, the new
sequence is added to its canvas automatically within about two seconds. The
plugin needs the bundled bridge at `UGENE/opencloning/bridge/oc-bridge.exe`;
the original UGENE document is never modified.

The local import API only answers requests addressed to the local machine
(`127.0.0.1`/`localhost`) and, for browsers, only pages served from there; other
websites cannot send sequences to it or read its queue. A sequence that fails to
load (for example a transient download error) stays queued and is retried
automatically.

For scripted tests, the plugin honors `OPENCLONING_NO_BROWSER=1` (do not open a
browser) and `OPENCLONING_WEB_PORT=<port>` (preferred local port). The underlying
command is also usable directly:

```text
UGENE\opencloning\bridge\oc-bridge.exe send-web --input vector.gb
UGENE\opencloning\bridge\oc-bridge.exe send-web --input vector.gb --feature St4CL1
UGENE\opencloning\bridge\oc-bridge.exe send-web --input vector.gb --region 188..1813
```

## 3. vector-design / plasmid-map skills (for AI assistants)

The skills already wrap the portable package paths, bridge commands, parameter conventions, error handling, and `plasmid-map`:

- Install to the user directory (one time only): double-click `安装vector-design技能.bat` (Windows) or run `./install-vector-design-skills.sh` (Linux)
  — this installs both `vector-design` and `plasmid-map` to `%USERPROFILE%\.agents\skills\` / `~/.agents/skills/`;
  alternatively copy the two directories under `UGENE/opencloning/skill/` manually.
- After installation, the agent can use the `vector-design` skill directly, for example:
  - "Assemble `examples\frag1.gb` and `frag2.gb` into a circular plasmid with Gibson"
  - "Run Golden Gate with BsaI and check whether the product loses the restriction sites"
  - "Run in-silico PCR on pcr_template.gb with primers ACGTACGT / GCGCGCGC"
  - "Check the EcoRI/BamHI restriction fragments of demo_vector.gb and draw a vector map"
- Skill scripts: `UGENE\opencloning\skill\vector-design\scripts\vd.py`
  - `vd.py doctor` / `templates` / `examples`
  - `vd.py bridge gibson --input ...` (passes through to `oc-bridge.exe` on Windows / `oc-bridge` on Linux)
  - `vd.py bridge in-fusion / in-vivo / homologous-recombination / gateway / crispr / cre-lox --help` (new construction methods)
  - `vd.py bridge primers --mode simple-pair|gibson|homologous-recombination ...` (primer design)
  - `vd.py info FILE.gb`
  - `vd.py map FILE.gb -o out.png` (**uses UGENE Circular View to render by default, with Geneious colors**; PNG automatically trims white margins; also supports `-o out.svg` / `-o out.pdf`; `--rotation`, `--label-font`, `--ruler-font`, `--title-font`, `--scale` are adjustable)
  - In headless mode / for linear sequences / when UGENE is unavailable, automatically falls back to `plasmid-map`'s headless `draw_plasmid_map.py`; can also be explicitly selected with `--renderer plasmid-map`. **On Linux this fallback renderer is always used** for `vd.py map` (the UGENE Circular View automation uses Windows PowerShell UI Automation; the resulting map image is still Geneious-styled)
  - `vd.py web [--port 8000] [--no-browser]` (launch the local OpenCloning web GUI)
- **Two usage modes for AI agents**:
  1. **Skills + CLI (offline/scripted)**: the agent reads `vector-design/SKILL.md` and calls `oc-bridge.exe` / `oc-bridge` via `vd.py bridge ...`
     to perform Gibson / Golden Gate / In-Fusion / homologous recombination / Gateway / CRISPR / primer design /
     PCR / restriction digest, etc., outputting GenBank + JSON + vector map; no background service required.
  2. **MCP conversation (multi-step strategies)**: after starting `启动OpenCloningMCP.bat` (Windows) / `start-opencloning-mcp.sh` (Linux) and registering it in ZCode / VS Code / Claude,
     the agent can use ~30+ MCP tools to import sequences, design primers, run Gateway, CRISPR, annotation, and export strategy JSON in the conversation
     (see Section 4).

## 4. OpenCloning MCP server (optional, AI multi-step strategy design)

More powerful conversational capabilities than the skill: 30+ MCP tools (import sequences, design cloning primers, Gateway, CRISPR HDR,
feature annotation, build strategies step by step, and export OpenCloning strategy JSON).

### Launch

**Windows:** double-click `启动OpenCloningMCP.bat` (keep the window open). **Linux:** run `./start-opencloning-mcp.sh` in a terminal and keep it open. The service address is:

```
http://localhost:8002/mcp     ← MCP endpoint (use localhost, not 127.0.0.1)
```

Available environment variables: `OPENCLONING_MCP_PORT` (default 8002), `OPENCLONING_MCP_DB_URL`
(default sqlite:///opencloning_mcp.sqlite, stored under `UGENE/opencloning/mcp/`).
Strategies are automatically cleaned up after 30 minutes of inactivity.

### Configuring in ZCode

Option A: Double-click `配置ZCode-MCP.bat` (Windows) or run `./configure-zcode-mcp.sh` (Linux) — it automatically merges into
`%USERPROFILE%\.zcode\cli\config.json` / `~/.zcode/cli/config.json`, backing up the original file first. Afterward, restart ZCode; in **Settings → MCP** you should see `opencloning` connected.

Option B: Manually add the following under `mcp.servers` in `%USERPROFILE%\.zcode\cli\config.json` (Linux: `~/.zcode/cli/config.json`):

```json
{
  "mcp": {
    "servers": {
      "opencloning": {
        "type": "http",
        "url": "http://localhost:8002/mcp",
        "timeoutMs": 60000
      }
    }
  }
}
```

### Configuring in VS Code

Option A: Double-click `配置VSCode-MCP.bat` (Windows) or run `./configure-vscode-mcp.sh` (Linux) in the root folder
(merges into `%APPDATA%\Code\User\mcp.json` / `~/.config/Code/User/mcp.json`, backing up first; preserves other existing MCP servers and inputs).

Option B: Manually run `MCP: Open User Configuration` in the VS Code command palette and write:

```json
{
  "servers": {
    "opencloning": { "type": "http", "url": "http://localhost:8002/mcp" }
  }
}
```

Option C (current project only): create `.vscode/mcp.json` in the project with the same content.

Before configuring, start the MCP server first (`启动OpenCloningMCP.bat` / `start-opencloning-mcp.sh`) so it is running on `localhost:8002`; VS Code shows the connection status,
and you can view/restart it in the command palette via `MCP: List Servers` (on this machine, it has already been registered in the user configuration via `code --add-mcp`).

### Configuring in other clients

- Claude Code: `claude mcp add --transport http -s user opencloning http://localhost:8002/mcp`
- Claude Desktop: bridge with `npx mcp-remote http://localhost:8002/mcp`

### Division of labor with the skills

- One-off/scripted assembly, PCR, restriction digest, reports, and maps → **skill + `oc-bridge.exe` / `oc-bridge`** (no service needed).
- Conversational multi-step cloning strategies ("import backbone → design primers → PCR → restriction-ligation → add annotation → export strategy JSON") → **MCP**.
- Both share the same portable runtime and OpenCloning 3.5.0; the MCP server not running does not affect UGENE or the skills.
- The MCP is currently the official experimental package `opencloning-mcp 0.1.0` (proof-of-concept); its interface may change.

## 5. Portability and troubleshooting

- The entire folder can be renamed/moved to another drive/machine on both platforms; UGENE configuration is in `UGENE/UGENE.ini`
  (the Linux launcher runs from the `UGENE/` directory and also passes `--ini-file`), and paths are resolved relative to the directory.
- The package's bundled `opencloning` (Windows `runtime\python\Lib\site-packages\opencloning`;
  Linux `UGENE/opencloning/runtime/python/lib/python3.12/site-packages/opencloning`) is a complete copy
  (not an editable install pointing to the source directory), so no original source path is needed when moving to another machine.
- If manual changes to UGENE external tool settings have made tools unfindable, you can run (then restart UGENE):
  - Windows: `UGENE\opencloning\runtime\python\python.exe UGENE\opencloning\bridge\sanitize_ugene_ini.py UGENE\UGENE.ini`
  - Linux: `UGENE/opencloning/runtime/python/bin/python3 UGENE/opencloning/bridge/sanitize_ugene_ini.py UGENE/UGENE.ini`
- `oc-bridge.exe doctor` (Windows) / `UGENE/opencloning/bridge/oc-bridge doctor` (Linux) should output OpenCloning 3.5.0 / pydna version / bundled: true.
- If the local OpenCloning web app will not open: make sure the console/terminal window of `启动OpenCloningWeb.bat` / `start-opencloning-web.sh`
  has not been closed, check its port number, and visit `http://127.0.0.1:<port>/`; port conflicts are automatically shifted (8000→8001…).
- **Linux notes**: the release `.tar.gz` preserves executable bits; if you unpack via a tool that drops them, run `chmod +x *.sh` and
  `chmod +x UGENE-OpenCloning-Launcher.sh UGENE/opencloning/bridge/oc-bridge`. The Linux GUI needs an X11/XWayland desktop with
  libGL/libX11 (the Qt 5.15.6 libraries are bundled in `UGENE/`); `ugenecl` works headless (`QT_QPA_PLATFORM=offscreen`).
  `.desktop` shortcuts store absolute paths — re-run `./create-shortcuts.sh` after moving the package.
  For Linux map rendering, `vd.py map` uses the headless `plasmid-map` renderer (see §3).
- For more design details, see `docs/design.md` and `docs/enhancement-skill-design.md` in the project repository.
