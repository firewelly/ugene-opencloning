# UGENE × OpenCloning + Geneious Color Scheme — Complete Customization Manual

Version: v1.2.0 (2026-12-31)  
Baseline: UGENE 53.1 (GPL-2.0; the Windows binaries are compiled from the official 53.1 source tag with the OpenCloning plugin, see §3.3) + OpenCloning 3.5.0 (MIT)  
Platforms: Windows x64 portable + Linux x86_64 portable (same Geneious theme and OpenCloning integration; Linux details in §9)  
Nature: Unofficial community-enhanced portable package; UGENE core sources are not modified (the OpenCloning integration is a separate
plugin built in-tree); everything else is implemented through configuration, external tools, standalone bridge programs, scripts, and documentation.

---

## 1. Modification Overview

This release package combines the results of two earlier projects:

| Source | Content | Location in this package |
|---|---|---|
| `geneious-compat` project | Geneious Prime color theme, multi-document windows, small-font launcher, plasmid map renderer, restriction enzyme analysis | `UGENE/UGENE.ini`, `UGENE/launcher_smallfont.bat`, `skill/plasmid-map/` |
| `ugene-opencloning` project | OpenCloning 3.5.0 integration, native UGENE OpenCloning plugin (Actions/right-click send vector/region/feature), generic local-import API, bridge CLI, 10 wizard-style workflows, standalone Python runtime, vector-design skill, OpenCloning MCP, local OpenCloning web app, multilingual launcher and shortcuts | `UGENE/plugins/opencloning.*`, `UGENE/opencloning/`, `UGENE/ExternalToolConfig/`, `UGENE/data/workflow_samples/OpenCloning/`, `skill/vector-design/`, `UGENE-OpenCloning-Launcher.exe` |
| Official upstream | UGENE 53.1 portable, OpenCloning 3.5.0, UGENE User Manual (ugeneunipro/docs), OpenCloning documentation | `UGENE/`, `manual/UGENE/`, `manual/OpenCloning/` |

All paths are relative: the entire folder can be renamed, moved to another drive, or copied to other Windows machines
(the `UGENE.ini` in the portable package has had machine-specific paths/history cleaned up after renaming, and external tool paths use relative resolution).

---

## 2. Geneious Compatibility Customization (configuration-level, no source changes)

### 2.1 Annotation Color Theme
- Colors are organized from the Geneious Prime 2027.0.2 default color table (127 types) into **84 types / 78 display groups**;
  both are written to the `[annotation_settings]` section of `UGENE/UGENE.ini`, with two entries per type:
  `color` (light background) and `color_dark` (dark background, automatically derived using UGENE's HSV formula).
- **Dual spelling**: UGENE looks up colors by the annotation name string (case-sensitive):
  - Annotations loaded from GenBank files use the original keys (`promoter`, `terminator`, `TATA_signal`,
    `-10_signal`, `insertion_seq`, `CAAT_singal`, etc.);
  - Annotations created inside UGENE use visual names (`Promoter Eukaryotic`, `TATA Signal`,
    `-10 Signal`, etc.).
  Both sets are written, so both file-loaded and newly created annotations get colored.
- 156 lines of valid `color/color_dark` settings in total; line-by-line identical to the source `D:\bin\ugene\app\UGENE.ini`.
- **Borrowed colors** (where Geneious has no dedicated color or the type is not listed in the color table):
  - `RBS` / `oriT` → `rep_origin` blue `#50B3FF`
  - `-10_signal` / `-35_signal` → `misc_signal` pink `#FF7396`
  - `insertion_seq` / `mobile_element` → amber `#E7960A`
- **Case folding**: Windows QSettings ini keys are case-insensitive, so 6 visual names that differ only by case
  (Promoter/Terminator/Enhancer/Primer/Attenuator/Conflict) would merge and be lost when UGENE exits;
  they are therefore intentionally omitted. File loading uses the lowercase GenBank key set (fully preserved).
- `source` annotations are visible by default (UGENE hides them by default), with Geneious blue `#0000FF`.

### 2.2 Interface and Windows
- `[user_apps] tabbed_windows=false`: multi-document window mode (each view gets its own MDI window);
  combined with Window → Tile windows, you can place "circular map + sequence" side by side. To restore the default: Window → Window layout → Tabbed documents.
- **96 DPI small font**: `启动UGENE-OpenCloning.bat` and `UGENE/launcher_smallfont.bat` set
  `QT_FONT_DPI=96` to accommodate Windows 150% scaling (UGENE has no separate font size setting).
- Other retained items: `UGENE/README-CHANGES.txt` records earlier changes; the remaining portable settings in `UGENE.ini`
  (history, paths, etc. were cleaned up during packaging).

---

## 3. OpenCloning 3.5.0 Integration (new in this release)

### 3.1 Architecture
```
UGENE Workflow Designer external tool (.etc)
  → %UCUST_OPENCLONING_BRIDGE%  →  oc-bridge.exe
  → bundled Python 3.12 (runtime\python)
  →  opencloning_bridge.py
  →  fastapi.testclient.TestClient(opencloning.main:app)  ← in-process call, no port/no service
  → writes GenBank + optional JSON report
```
- `oc-bridge.exe`: small C# (.NET Framework 4) launcher that locates bundled Python and scripts relative to its own location and passes through arguments and exit codes.
- Standalone Python 3.12.16 (python-build-standalone) + opencloning 3.5.0 (pydna, primer3-py, biopython, fastapi, etc. preinstalled). No Python required on the target machine.
- **Portability fix**: In the early runtime, `opencloning` was installed as an editable `.pth` pointing to the `sources/OpenCloning/...`
  source directory (it stopped working when moved to another machine or when the sources were deleted); the complete `opencloning` package (about 1.3 MB) has now been copied into
  `runtime\python\Lib\site-packages\opencloning\` and the editable `.pth` removed, so `opencloning.main` imports from within the portable package.
- Supported commands (extended 2026-12-28): `doctor`, `info`, `digest`, `gibson`, `restriction-ligation`, `in-fusion`,
  `in-vivo`, `homologous-recombination`, `gateway` (BP/LR), `crispr` (HDR), `cre-lox`, `ligation`, `pcr`,
  `primers` (simple-pair / gibson / homologous-recombination); the `skill` side also has `vd.py map` and `vd.py web`.
- Key fix: The temporary GenBank files passed between UGENE nodes have a LOCUS line of the form
  `LOCUS name 31 bp    template linear  DNA ...`, causing Biopython/pydna to report
  `Could not determine molecule_type for seq_type template`; the bridge first normalizes the LOCUS line
  (`_normalize_genbank_locus`) and then falls back to Biopython parsing.

### 3.2 UGENE External Tools and Wizard-Style Workflows
- `UGENE/CustomExternalToolConfig/opencloning_bridge.xml`: custom external tool `opencloning_bridge`
  (`executableFullPath` relative to the XML directory: `../opencloning/bridge/oc-bridge.exe`).
- 10 `.etc` files (`UGENE/ExternalToolConfig/`) → Elements → Custom Elements with External Tools:
  - `oc_gibson`, `oc_gibson3`: Gibson assembly (2/3 fragments)
  - `oc_golden_gate`, `oc_golden_gate3`: Golden Gate / restriction-ligation (2/3 fragments)
  - `oc_pcr`: in silico PCR
  - `oc_digest`: restriction digest (`Output_dir_URL` output folder; Dashboard shows a folder entry)
  - `oc_infusion`: In-Fusion assembly (2 fragments, 15 bp homology by default)
  - `oc_hr`: homologous recombination (template + insert/donor)
  - `oc_gateway`: Gateway BP/LR (two att substrates; reaction type can be BP/LR)
  - `oc_crispr`: CRISPR HDR (template + donor + guide RNA spacer)
- 10 wizard-style `.uwl` workflows (`UGENE/data/workflow_samples/OpenCloning/`, Samples → OpenCloning):
  01_gibson_2frag, 02_gibson_3frag, 03_golden_gate_2frag, 04_golden_gate_3frag,
  05_pcr, 06_restriction_digest, 07_in_fusion_2frag, 08_homologous_recombination,
  09_gateway, 10_crispr_hdr. The wizard pages guide you through selecting fragment files, entering parameters, and setting output.
- Example fragments: `UGENE/opencloning/examples/` (frag1/frag2 for Gibson, pcr_template for PCR,
  demo_vector for restriction digest).

### 3.3 Native UGENE Plugin, Local Import API and UGENE Source Build

- **Plugin source**: `integrations/ugene-plugin/` in the project repository (`src/plugins/opencloning` inside the UGENE tree):
  `OpenCloningPlugin.{h,cpp}` (view context, actions, menu integration, bridge invocation) and `OpenCloningGenBank.{h,cpp}`
  (fixed-column GenBank writer, IUPAC reverse complement). UGENE core sources are not modified; the plugin is registered with a
  single `add_subdirectory(src/plugins/opencloning)` line in the root `CMakeLists.txt`.
- **Actions** (Actions menu and the right-click menus of sequence, circular and annotations views → **OpenCloning**):
  *Send vector '<name>' to OpenCloning* (whole sequence, annotations and topology), *Send region START..END to OpenCloning*
  (selected regions, linear, annotations clipped to the region) and *Send feature '<label>' to OpenCloning* (selected annotations,
  feature key and qualifiers preserved, minus-strand features reverse-complemented). Each action writes a temporary GenBank file and
  runs `UGENE/opencloning/bridge/oc-bridge.exe send-web --input <temp> --source-name <name>`; the environment variables
  `OPENCLONING_NO_BROWSER=1`, `OPENCLONING_WEB_PORT` and `OPENCLONING_BRIDGE` are honoured for automation.
- **Local import API** (generic, inside the OpenCloning package; upstream PR https://github.com/OpenCloning/OpenCloning/pull/359),
  prefix `/local_import`: `ping`, `import`, `inbox`, `job/{token}.json` (read-only), `ack/{token}`, `status`; enabled with
  `ENABLE_LOCAL_IMPORT=1`. Security model: every request must carry a loopback `Host` header and browser requests a loopback
  `Origin`, otherwise HTTP 403 is returned before the upload is parsed; a job is acknowledged only after the frontend applied it, so
  failed downloads stay retryable (backoff, at most 5 attempts); jobs live 10 minutes in memory (max 32), which is why the gunicorn
  configuration forces a single worker while local import is enabled. `LOCAL_IMPORT_FRONTEND_URL` overrides the address used in
  `/?local_import=<token>` links when frontend and backend run on separate origins.
- **Frontend changes** (`js/packages/ui/src/hooks/`): `useLocalImportInbox.js` (2-second inbox polling, paused during initial URL
  loads, merge or replace strategy), `localImportApi.js`, `useUrlParamsLoader.js` (seed URL; a failed seed is handed back to
  polling) and `useCloningHistoryLoader.js` (`applyLocalImportStrategy`, backend client parameter). The portable build additionally
  loads `geneious-theme.js` from `index.html`.
- **UGENE source build (v1.2.0)**: `scripts/build_ugene_source.cmd [build-dir]` performs a clean rebuild of all 2,984 targets of the
  UGENE 53.1 source tag (https://github.com/ugeneunipro/ugene, tag `53.1`) with the plugin in-tree, using Qt 5.15.2 msvc2019_64 +
  MSVC 2022 (Release, Ninja; about 25 minutes on 16 cores). `scripts/build_portable.py --force --ugene-build <build-dir>\dist`
  copies every built executable, library and plugin over the official UGENE folder (import libraries, symbol files and the
  developer test plugins are skipped) and writes `UGENE-BUILD-INFO.txt` with the list of replaced files. Without `--ugene-build`,
  the prebuilt official binaries plus the separately compiled plugin from `config/ugene_plugins/` are used (v1.1.0 behaviour).
  Qt runtime DLLs, sample data and the bundled third-party tools always come from the official UGENE 53.1 package.

### 3.4 Local OpenCloning Web App (new)
- A React frontend was built from the OpenCloning 3.5.0 monorepo (Yarn 4 / Vite 8; production build output about 13 MB, located in
  `UGENE\opencloning\web\frontend\`: index.html, assets, examples, favicon/logo, etc.).
- `UGENE\opencloning\web\opencloning_web.py`: launches the FastAPI app `opencloning.main:app` using the bundled Python
  (uvicorn, bound to 127.0.0.1, port 8000 by default, automatically advancing if occupied), with cwd set to
  `web\` to serve `frontend\`, and opens the browser automatically; environment variables force `SERVE_FRONTEND=1`,
  `BACKEND_URL=/`, `SHOW_APP_BAR=true`, `ENABLE_PLANNOTATE=false`, `ENABLE_ASSEMBLER=false`.
- Entry points: the green "Open Local OpenCloning Web App" button on the launcher main screen, `启动OpenCloningWeb.bat` in the root directory, and
  `OpenCloning Web.lnk`. Optional environment variables: `OPENCLONING_WEB_PORT`, `OPENCLONING_NO_BROWSER=1`.
- Does not interfere with UGENE's in-process `oc-bridge.exe` calls; the local web app is the complete OpenCloning design interface,
  supporting import/assembly/primers, etc.; pLannotate automatic annotation and the experimental Assembler require external services and are disabled by default.

### 3.5 Known Limitations
- Sequences are passed between nodes as GenBank files, and OpenCloning's sticky-end overhang metadata is not stored in GenBank:
  for restriction-ligation assembly, use the Golden Gate template (input uncut fragments + enzyme); do not chain Digest output directly into
  sticky-end Ligation; the `ligation` command is kept only for CLI/script-level use.
- pLannotate automatic annotation requires an external network service; CRISPR currently uses OpenCloning HDR simulation (the user must supply the guide),
  with no guide design/scoring; AutoBuild, interactive map editing, and cloud collaboration/auditing are not supported.
- External imports such as Addgene/NCBI in the local OpenCloning web app require internet access; the offline package does not include the pLannotate service.
- Not yet exposed as dedicated CLI commands (available in the web GUI and partially via MCP): Overlap extension PCR ligation,
  Recombinase (Bxb1/phiC31, etc.), batch cloning/domestication, CRISPR NHEJ, pLannotate annotation,
  direct NCBI/Addgene import, strategy JSON import/export; when Gateway and similar operations return multiple products,
  the bridge CLI (`oc-bridge ... --output out.gb`, or `--out-dir DIR`) writes the first product to `out.gb` and extra products
  alongside as `out_2.gb`, `out_3.gb`, ... (or `prefix_1.gb`, `prefix_2.gb`, ... in a directory); in a UGENE Workflow Designer
  workflow, the write-sequence actor only collects the first product (`$out`), so run `oc-bridge` directly to obtain every product file.

---

## 4. Skills, MCP, and AI Assistance

- `skill/vector-design/`: vector design skill SOP + `scripts/vd.py` (automatically locates the portable package, bridge pass-through,
  `info`, invokes plasmid-map rendering, templates/examples, `web` to launch the local OpenCloning web GUI).
  After installation the skill name is `vector-design`; updated 2026-12-28 to document the local web GUI, UGENE wizard, and MCP chat modes together.
- `skill/plasmid-map/`: plasmid map skill. By default `render_ugene_map.py` / `render_ugene_map.ps1` drive
  portable UGENE 53.1 Circular View to export PNG/SVG/PDF with Geneious colors; `draw_plasmid_map.py`
  (pure Python standard library, with restriction site annotations) serves as the headless/linear-sequence fallback renderer. `vd.py map` calls the former by default,
  falling back to the latter when `--renderer plasmid-map` is given or when the former fails.
- The local OpenCloning frontend `web/frontend/geneious-theme.js` uses `window.tg_featureTypeOverrides`
  to synchronize Circular Map / annotation colors with the Geneious palette (the same mapping as `apply_geneious_theme.py`).
- `UGENE/opencloning/mcp/`: bundled `opencloning-mcp 0.1.0` + `mcp 2.3.0` (SQLite stores strategies);
  `启动OpenCloningMCP.bat` runs in the foreground at `http://localhost:8002/mcp`; locally fixed the issue in mcp 2.3/2.4
  where `allowed_hosts` being empty caused `POST /mcp` to return 421 Invalid Host header.
  `配置ZCode-MCP.bat` / `配置VSCode-MCP.bat` merge into ZCode (with backup first) and VS Code user configuration respectively.
- **Two operating modes for AI agents**:
  - Skill + CLI: `安装vector-design技能.bat` → agent reads SKILL.md → `vd.py bridge ...` / `vd.py map ...`,
    fully offline with no service required; covers CLI commands such as Gibson / Golden Gate / PCR / restriction digest.
  - Conversational MCP: `启动OpenCloningMCP.bat` + registration with ZCode/VS Code/Claude → about 30+ MCP tools, supporting natural-language
    multi-step strategies, primer design, Gateway, CRISPR, annotation, and strategy JSON export.
- Note: the skill and CLI do not depend on MCP; MCP is an optional enhancement (an official experimental package whose interface may change).

---

## 5. Launcher, Icons, and Shortcuts

- **Workflow launcher** `UGENE-OpenCloning-Launcher.exe` (C# WinForms, source `launcher/Launcher.cs`):
  - UI language: dropdown in the upper-right corner, in the order `English`, `Simplified Chinese`, `Traditional Chinese`, `Russian`, `Japanese`,
    `French`, `Korean`, `German` — 8 languages total (ordered as specified by the user; fully translates titles/flow list/descriptions/buttons/status/error messages);
    on first launch it selects automatically based on the Windows installed UI language (zh-Hant/HK/MO → Traditional Chinese, other zh → Simplified Chinese; ja/fr/ko/de/ru correspond),
    switching refreshes immediately and writes `launcher_language.txt` in the same directory as the exe, which is read on subsequent launches (deleting it restores the system default).
  - Main buttons: `Open Selected Workflow (UGENE)`, `Launch Blank UGENE Workbench`, `Open Local OpenCloning Web App`;
  - Flow list with 10 vector design workflows (opens the corresponding `.uwl` wizard in UGENE Workflow Designer).
  - **Fixes for missing UI (two places)**:
    1. Early `flowFiles` were written as `opencloning\workflows\...`, missing the `UGENE\` prefix; the actual templates are in
       `<package>\UGENE\opencloning\workflows\`, causing the launcher to pop up "workflow template not found"; changed to
       `UGENE\opencloning\workflows\...` and recompiled.
    2. On first opening a workflow, UGENE displays a blocking modal dialog `Choose Output Directory`
       because `workflowOutputPath` is not set, blocking the wizard behind it; the launcher now creates
       `<package>\workflow_output\` before starting UGENE, sets `UGENE_WORKFLOW_OUTPUT_DIR`, and passes the argument
       `-workflow-output-dir "<package>\workflow_output"` (`启动UGENE-OpenCloning.bat` does the same);
       UGENE sets the output directory before opening the view, and all 10 wizards appear directly (about 3.7–4.5 seconds).
  - Tool buttons: start OpenCloning MCP service, install/update skill, configure ZCode MCP, configure VS Code MCP,
    open examples folder, offline manual, usage guide, Release Notes, complete customization manual.
- **Icons**: `icons/ugene.ico` (official UGENE icon), `icons/opencloning.ico` (converted from the OpenCloning
  logo512, multi-size 256/128/64/48/32/24/16), `icons/opencloning.png`.
- **Relative-path shortcuts**: `create_shortcuts.py` + `创建快捷方式.bat` (run by bundled Python,
  generated via WScript.Shell, then `RELATIVE_PATH` is written and the HasRelativePath flag is set):
  - `UGENE + OpenCloning.lnk` → `启动UGENE-OpenCloning.bat` (UGENE icon)
  - `OpenCloning MCP.lnk` → `启动OpenCloningMCP.bat` (OpenCloning icon)
  - `OpenCloning Web.lnk` → `启动OpenCloningWeb.bat` (OpenCloning icon)
  - `流程启动器.lnk` → `UGENE-OpenCloning-Launcher.exe` (UGENE icon)
  Shortcuts in the portable package root use purely relative paths and remain usable after the whole package is moved; desktop shortcuts are generated by the script at the current
  location (after moving the package, rerun `创建快捷方式.bat` to refresh).

---

## 6. Offline Manual (`manual/`)

- `manual/index.html`: unified portal + title search (`search-index.js`, 782 page entries).
- `manual/UGENE/`: official UGENE user manual (ugeneunipro/docs source, 740 pages of Markdown rendered to HTML,
  images bundled).
- `manual/OpenCloning/`: official OpenCloning documentation (32 pages + assets images/GIFs) and 6 source-package READMEs
  (opencloning / opencloning-mcp / opencloning-cli / opencloning-db / python backend / project README).
- `manual/customizations/index.html`: this document (complete customization manual).
- `manual/release-notes/index.html`, `manual/portable-guide/index.html`, `manual/skills/`:
  Release Notes, portable usage guide, and descriptions of the two skills.
- Build script: `scripts/build_manual.py` (rendering with Python-Markdown, cleaning/rewriting internal links).

---

## 7. Verification Record

- `tests/smoke_test.py`: doctor/info/digest/gibson/restriction-ligation/pcr all passed.
- UGENE GUI end-to-end:
  - Gibson 2 fragments → 140 bp circular plasmid, Dashboard success;
  - PCR → 22 bp product (wizard primer parameters took effect);
  - Restriction Digest (EcoRI+BamHI) → 2 fragments written to the output folder, Dashboard shows the folder.
- Panels: Samples→OpenCloning lists 10 templates; Elements lists 10 external tool elements.
- Renaming the portable package and restarting still recognizes it; relative-path shortcuts still resolve after the directory is renamed (verified by tests).
- MCP server: `POST /mcp` initialize returns 200; `启动OpenCloningMCP.bat` starts successfully.
- Release ZIP: CRC check passed; after extracting to a new directory, bridge / vd.py work normally.
- Launcher multilingual GUI E2E (`tests/e2e_gui_test.py`): 8-language order, system default zh-CN, per-item switch and save,
  zh-TW persistence after restart, restoring default after deleting the language file — all passed.
- Launcher→UGENE 10-flow GUI E2E: after clicking a flow button, the corresponding wizard window opens directly within 3.7–4.5 seconds
  (including the new In-Fusion / Homologous Recombination / Gateway / CRISPR HDR Wizards), with no "Choose Output Directory" blocking dialog and no missing-template pop-up.
- Local OpenCloning web app E2E: the launcher's "Open Local OpenCloning Web App" button starts the service and returns 200;
  `/config.json` returns `backendUrl=/`, `enablePlannotate=false`; `/restriction_enzyme_list` contains BsaI;
  `/version` returns `backend_version=3.5.0`; Playwright (Edge) loads the page and shows the full OpenCloning interface (no console errors).
- `tests/e2e_test.py`: in addition to bridge/external tools/templates/portability/MCP, newly verifies that OpenCloning inside the runtime imports from within the
  dist (no editable .pth), that the launcher exe embeds 8 languages and `-workflow-output-dir`, and the local web API.
- v1.2.0 (2026-12-31, UGENE source build + hardened local import API): `tests/e2e_test.py` 179/179 checks — adds
  source-build provenance (`UGENE-BUILD-INFO.txt`), byte parity of the shipped UGENE binaries/plugins with the build
  directory, PE file version 53.1 for `ugeneui/ugenecl/ugenem`, absence of developer test plugins, and local import
  Host/Origin rejection + read-only job GET + ack; `tests/e2e_gui_test.py` 24/24; in-UGENE check with the rebuilt
  binaries (right-click ▸ OpenCloning ▸ *Send vector* → 6862 bp circular job with annotations in `/local_import`);
  OpenCloning backend tests 32 passed, JS unit tests 344 passed, 14 headless-Edge checks for seed retry / no duplicate
  import behaviour.
- Linux `tests/e2e_linux_test.py`: 178/178 checks passed (bridge CLI, all 10 `.etc` cmdlines, workflow templates, portable
  integrity/permissions, relocation, `ugenecl` headless convert, local web app, MCP server, release `.tar.gz`).
- Linux GUI `tests/e2e_gui_linux_test.py` (AT-SPI + Tkinter, run with `/usr/bin/python3`): **68/68 checks passed** —
  Tkinter launcher 8-language live switching/persistence, all tool buttons (skills/ZCode/VS Code/web/MCP/open-path),
  real X11 launcher window; all 10 workflow buttons open the matching wizard without the output-dir blocker, fill every
  wizard page (file chooser, spin boxes, text fields), press Run and produce the expected GenBank products; `start-ugene-opencloning.sh`
  argument order; local OpenCloning web UI renders in headless Edge (DOM check).

---

## 8. Upstream Sources, Forks, and Submissions

- Public source repository (merged unified project):
  https://github.com/firewelly/ugene-opencloning
- Release v1.2.0 (Windows: UGENE built from source, hardened local import API):
  https://github.com/firewelly/ugene-opencloning/releases/tag/v1.2.0
- Release v1.1.0 (Windows: first package with the native plugin and the local import API):
  https://github.com/firewelly/ugene-opencloning/releases/tag/v1.1.0
- Previous release v1.0.0:
  https://github.com/firewelly/ugene-opencloning/releases/tag/v1.0.0
- Upstream submissions: UGENE plugin https://github.com/ugeneunipro/ugene/pull/2072 and
  OpenCloning local import API https://github.com/OpenCloning/OpenCloning/pull/359 (both open, awaiting maintainer review).
- **Upstream forks and source attribution** (GitHub does not support a single repository forking two upstreams at once, so the forks are created under `firewelly` separately,
  then merged and integrated in the unified repository; each fork's default branch has a `PORTABLE_FORK.md` added to mark its source):
  - UGENE fork: https://github.com/firewelly/ugene (forked from https://github.com/ugeneunipro/ugene)
  - OpenCloning fork: https://github.com/firewelly/OpenCloning (forked from https://github.com/OpenCloning/OpenCloning)
- UGENE upstream issue (feature proposal explaining that vector design is weak → integrate OpenCloning + Geneious color scheme):
  https://github.com/ugeneunipro/ugene/issues/2054
- Licenses: UGENE GPL-2.0; OpenCloning MIT; Python and its dependencies under their respective open-source licenses; Geneious is a trademark of its owner,
  and the color theme is an approximate theme for migration convenience that is not affiliated with Geneious.

---

## 9. Linux Portable Adaptation (x86_64)

A second portable build reuses the same UGENE + OpenCloning content on Linux. Output directory:
`dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64/` (release `.tar.gz`).

### 9.1 Sources and Runtime
- **UGENE**: official `ugene-53.1-linux-x86-64.tar.gz` (GitHub release 53.1; bundled Qt 5.15.6 and `tools/`).
- **Python runtime**: python-build-standalone CPython 3.12.16 (Linux x86_64) with the same pinned package set
  as the Windows runtime (`opencloning 3.5.0`, `opencloning-mcp 0.1.0`, pydna 5.5.17b2, biopython 1.89,
  primer3-py 2.4.0, etc.). The runtime lives at `UGENE/opencloning/runtime/python/bin/python3`
  (site-packages: `lib/python3.12/site-packages`). No system Python is required.
- **MCP host-header fix**: the bundled `opencloning_mcp/server.py` enables DNS-rebinding protection with an
  explicit localhost `allowed_hosts` list (`localhost`, `localhost:*`, `127.0.0.1`, `127.0.0.1:*`) so
  `POST /mcp` returns 200 instead of 421; applied on both platforms and reproduced by
  `patch_opencloning_mcp()` in `scripts/build_portable_linux.py`.

### 9.2 Bridge and Config
- `bridge/oc-bridge`: bash wrapper that resolves its own directory (symlink-safe) and runs
  `../runtime/python/bin/python3 opencloning_bridge.py "$@"`.
- `config/linux/CustomExternalToolConfig/opencloning_bridge.xml`: same schema as Windows but
  `executableName=oc-bridge` and `executableFullPath=../opencloning/bridge/oc-bridge`.
- The 10 `config/ExternalToolConfig/*.etc` files and 10 workflow `.uwl` templates are shared unchanged
  between Windows and Linux (`%UCUST_OPENCLONING_BRIDGE%` resolves platform-specifically).
- `config/linux/UGENE.ini`: built from the same sanitized Geneious-themed ini (`[annotation_settings]`
  167 key lines, `[user_apps] tabbed_windows=false`, enzyme/sequence view defaults) without
  Windows-specific sections (`shtirlitz`, `app_resource`, geometry, tool path caches).
  Portable discovery: the Linux scripts `cd UGENE` (so `UGENE.ini` in the working directory is used)
  and additionally pass `--ini-file "$HERE/UGENE/UGENE.ini"`.

### 9.3 Launcher and Scripts
- `launcher/Launcher.py`: Tkinter port of the Windows WinForms `launcher/Launcher.cs`; UI strings come from
  `launcher/languages.json` (extracted 1:1 from the C# `BuildPacks`, 8 languages × 10 workflow titles/descriptions).
  Language defaults from `LANG`/`LC_ALL` (zh-Hant/HK/MO → zh-TW, other zh → zh-CN, ru/ja/fr/ko/de; else en) and
  persists in `launcher_language.txt`. Same flow list/buttons/tool buttons; launches `UGENE/ugeneui` with
  `QT_FONT_DPI=96`, `UGENE_WORKFLOW_OUTPUT_DIR`, `-workflow-output-dir`; long-running helpers open in a terminal
  emulator when available. `Launcher.py --self-test` validates paths/languages headlessly.
- Root shell scripts generated by `scripts/build_portable_linux.py` (all executable, LF endings):

| Windows | Linux |
|---|---|
| `UGENE-OpenCloning-Launcher.exe` | `UGENE-OpenCloning-Launcher.sh` (runs Tkinter launcher) |
| `启动UGENE-OpenCloning.bat` | `start-ugene-opencloning.sh` |
| `启动OpenCloningWeb.bat` | `start-opencloning-web.sh` |
| `启动OpenCloningMCP.bat` | `start-opencloning-mcp.sh` |
| `安装vector-design技能.bat` | `install-vector-design-skills.sh` (`~/.agents/skills/`) |
| `配置ZCode-MCP.bat` | `configure-zcode-mcp.sh` (`~/.zcode/cli/config.json`) |
| `配置VSCode-MCP.bat` | `configure-vscode-mcp.sh` (`~/.config/Code/User/mcp.json`) |
| `创建快捷方式.bat` + `create_shortcuts.py` | `create-shortcuts.sh` + `create_shortcuts_linux.py` (`.desktop` files with absolute `Exec`/`Icon`; re-run after moving) |

### 9.4 Tooling, Build and Verification
- `scripts/build_portable_linux.py --force`: copies UGENE/Python/configs/skills/web/mcp/launcher/manual into dist,
  writes root scripts, sanitizes `UGENE.ini`, applies the MCP patch, fixes executable bits.
- `scripts/make_portable_linux_tarball.py`: creates `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64.tar.gz`
  (excludes `__pycache__`, `.pyc`, logs, `launcher_language.txt`) and checks the archive root.
- `skill/vector-design/scripts/vd.py`: platform-aware bridge discovery (`oc-bridge.exe` vs `oc-bridge`) and
  Linux portable candidates. On Linux `vd.py map` falls back to the headless `draw_plasmid_map.py` renderer
  (the UGENE Circular View automation is Windows PowerShell UI Automation only).
- `tests/smoke_test.py` is cross-platform (selects bundled runtime site-packages and bridge per OS);
  `tests/e2e_linux_test.py` covers bridge CLI, all 10 `.etc` cmdlines, workflow generator consistency,
  portable integrity/permissions/ini, launcher self-test/language detection, helper scripts, relocation,
  `ugenecl` headless convert, local web app, MCP initialize, and `.tar.gz` integrity/structure.
- Verification result (2026-12-28): `tests/e2e_linux_test.py` **178/178 passed**; `tests/e2e_gui_linux_test.py`
  **68/68 GUI checks passed** (Tkinter launcher 8 languages + buttons + real X11 window; 10 workflow wizards opened via
  launcher, filled through AT-SPI and executed via Run with expected GenBank products; `start-ugene-opencloning.sh` argument
  order; OpenCloning web UI rendered in headless Edge); `ugenecl --version` reports 53.1 and `ugenecl --task=convert-seq`
  runs headless with `QT_QPA_PLATFORM=offscreen`.
