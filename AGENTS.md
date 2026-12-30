# AGENTS.md — Working Notes for AI Agents

This file records the project map, environment, conventions, and the planned
"Send to OpenCloning" integration so that agents can continue work consistently.

## 1. Project Overview

Portable Windows integration of **UGENE 53.1** and **OpenCloning 3.5.0** with a
Geneious Prime-style annotation palette, aimed at vector/plasmid design and at
helping Geneious users migrate to UGENE.

Key deliverables in this workspace (`D:\bin\ugene\ugene-opencloning\`):

- `dist/UGENE-OpenCloning-Portable/` — built portable package
- `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0.zip` — Windows release ZIP
- `new-repo/` — unified public GitHub repository (`firewelly/ugene-opencloning`)
- `sources/ugene/` — UGENE 53.1 source (working tree in `D:\bin\ugene\sources\ugene` or `sources/ugene`)
- `sources/OpenCloning/` — OpenCloning 3.5.0 monorepo source
- `bridge/` — `opencloning_bridge.py`, `oc-bridge.exe` launcher, C# wrapper source
- `config/ExternalToolConfig/oc_*.etc` — 10 UGENE external-tool elements
- `config/workflows/` + `scripts/generate_workflows.py` — 10 wizard `.uwl` templates
- `config/web/` — local OpenCloning web app backend (`opencloning_web.py`) + frontend
- `config/portable/` — portable docs, manuals, manual assets, MCP/launcher configs
- `skill/vector-design/` and `skill/plasmid-map/` — local AI skills
- `manual/` — generated offline HTML manual (official UGENE/OpenCloning docs + custom docs)
- `docs/UGENE-OpenCloning-Portable-Manual.html` — detailed single-file HTML manual
  (screenshots, step-by-step cases, embedded Chinese/English manuals)
- `repro/` — pET28a–St4CL1 literature reproduction report (HTML/PDF) and data
- `tests/e2e_test.py`, `tests/e2e_gui_test.py` — Windows E2E suites

Unified repo: https://github.com/firewelly/ugene-opencloning
Upstream forks: https://github.com/firewelly/ugene (from ugeneunipro/ugene),
https://github.com/firewelly/OpenCloning (from OpenCloning/OpenCloning).

## 2. Build / Release / Validation Conventions

- **Always bump the version on every rebuild or release** (never overwrite an
  existing release asset). Semantic versioning: patch bump for fixes/docs/packaging,
  minor bump for new workflows/features. Current published release: v1.0.0
  (2026-12-28); next release must be at least v1.0.1 / v1.1.0. Update ZIP name,
  package folder name, docs, release notes, Tag/Release title, and asset consistently.
- **Do not install new software under `D:\` root.** Keep tools under `D:\bin\...`
  (e.g., `D:\bin\Qt`, `D:\bin\ugene`).
- Do not repeatedly launch UGENE or automate image exports. If the user says they
  already exported a map or performed a GUI action, stop launching GUI/export tests.
- **Docs/manuals/reports default to English**, except explicitly requested
  Chinese/bilingual manuals (`*_zh-CN.md`, `USER_MANUAL_BILINGUAL.md`, the Chinese
  manuals, and the bilingual single-file HTML). Preserve literal Chinese `.bat`/`.lnk`
  filenames in docs.
- Main E2E checks:
  - `runtime/python/python.exe tests/e2e_test.py` (non-GUI, 163/163 as of v1.0.0)
  - `runtime/python/python.exe tests/e2e_gui_test.py` (8 languages, 10 wizards, web button, 24/24)
  - After GUI tests: run `bridge/sanitize_ugene_ini.py` on `dist/UGENE-OpenCloning-Portable/UGENE/UGENE.ini`,
    remove `workflow_output/` and `launcher_language.txt` before zipping/releasing.
- Rebuild order:
  1. rebuild docs/manual (`scripts/build_manual.py`, `scripts/build_zh_manuals.py`,
     `scripts/build_portable_manual_html.py`; no PDF required for the single-HTML manual)
  2. `scripts/build_portable.py --force` (note: also copies `CUSTOMIZATION_MANUAL.md`,
     `USER_MANUAL_BILINGUAL.md`, `UGENE_Manual_zh-CN.md`, `OpenCloning_Manual_zh-CN.md`)
  3. in dist: `UGENE/opencloning/runtime/python/python.exe create_shortcuts.py --no-desktop`
  4. `scripts/make_portable_zip.py`
  5. run E2E tests, clean test state, rebuild ZIP if dist changed, verify CRC & key files
  6. push `new-repo` to GitHub and update the GitHub release asset; bump version first.
- Portable Python: `dist/UGENE-OpenCloning-Portable/UGENE/opencloning/runtime/python/python.exe`
  (bundled Python 3.12 + OpenCloning 3.5.0, no Pillow). Host Python 3.14 has pywin32/Playwright cache.

## 3. Qt / C++ Development Environment (configured 2026-12-30)

Installed under **`D:\bin\Qt`** (do not move back to `D:\Qt`):

- Qt 5.15.2 MSVC 2019 64-bit: `D:\bin\Qt\5.15.2\msvc2019_64`
  - Modules: Core, Gui, Widgets, Xml, Network, PrintSupport, Test, Svg,
    WebSockets, **Script (QtScript)**, **NetworkAuth**, LinguistTools.
  - `qmake`, `moc`, `uic`, `rcc`, `lrelease`, `lupdate`, `windeployqt` in `bin/`.
- Qt Creator 9.0.0 IDE: `D:\bin\Qt\Tools\QtCreator\bin\qtcreator.exe`
  - Optional IDE; **do not launch it automatically** (high-DPI first-run window
    caused a bad experience; the user closed it).
- OpenSSL 3 x64: `D:\bin\Qt\Tools\OpenSSLv3\Win_x64`
- MSVC: Visual Studio 2022 Build Tools at
  `C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools`
  (`cl.exe` 19.44.35224, MSVC 14.44.35207, x64)
- Windows SDK: 10.0.26100.0
- CMake 3.31.6 + Ninja 1.12.1 (inside BuildTools; also in user PATH)
- `aqtinstall` 3.3.0 in user Python 3.14 site-packages (`python -m aqt`)

Environment files / variables:

- `D:\bin\Qt\qtdev_env.bat` — calls `vcvars64.bat`, sets `QTDIR`, `Qt5_DIR`,
  `CMAKE_PREFIX_PATH`, and prepends Qt/CMake/Ninja to `PATH`.
- `D:\bin\Qt\Qt Dev Command Prompt.lnk` — cmd.exe `/k` launcher for `qtdev_env.bat`.
- User environment (persisted in HKCU\Environment):
  - `QTDIR=D:\bin\Qt\5.15.2\msvc2019_64`
  - `Qt5_DIR=D:\bin\Qt\5.15.2\msvc2019_64\lib\cmake\Qt5`
  - `CMAKE_PREFIX_PATH=D:\bin\Qt\5.15.2\msvc2019_64`
  - `PATH` includes `D:\bin\Qt\5.15.2\msvc2019_64\bin` plus CMake/Ninja.
- Verification already passed:
  - Qt test app (Core/Gui/Widgets/Xml/Network/PrintSupport/Svg/WebSockets/Script/NetworkAuth)
    compiled & ran with CMake + Ninja.
  - UGENE source CMake configure succeeds:
    `cmake -G Ninja -S sources/ugene -B D:\bin\ugene\build-ugene-test -DCMAKE_BUILD_TYPE=Release`
    with `Qt5_DIR=D:\bin\Qt\5.15.2\msvc2019_64\lib\cmake\Qt5`.
  - Full UGENE build has not been run yet; it may take a long time.

Use `D:\bin\Qt\Qt Dev Command Prompt.lnk` for all C++/Qt/UGENE builds. Do not
install software under `D:\` root.

## 4. Planned Feature: Send Vector / Feature from UGENE to OpenCloning

Goal: a scientist already has a base vector and target gene open in UGENE.
Instead of manually exporting/importing GenBank files one by one, they should be
able to send directly to the local OpenCloning web app from UGENE, including:

- send an entire opened sequence/vector to OpenCloning;
- send a selected region (selection) to OpenCloning;
- send a selected feature/annotation (e.g. ``St4CL1``) to OpenCloning;
- optionally preserve annotations / circular topology / source names.

### 4.1 OpenCloning-side receiving interface (implemented 2026-12-30)

Local web app (`UGENE/opencloning/web/opencloning_web.py`, bundled FastAPI +
built React frontend) needs a receiver API, for example:

- `POST /api/ugene/import` (multipart/form-data): GenBank/FASTA file + metadata
  (`source_name`, `topology`, `selection`, `feature_label`, etc.).
- Server converts the uploaded sequence with OpenCloning's existing
  `/read_from_file` logic into a cloning-strategy JSON and stores it in a local
  inbox queue with a short random token (bounded size, clean old entries).
- `GET /api/ugene/inbox` or SSE endpoint returns pending strategy/sequence jobs
  for an already-open OpenCloning browser tab.
- Frontend behavior: if the Cloning canvas is open, append the imported sequence
  as a new Cloning node (or ask merge/replace if state is non-empty); if no page
  is open, return a seed URL that loads via the existing URL loader.
- Existing frontend supports `?source=example&example=<filename>` via
  `packages/ui/src/hooks/useUrlParamsLoader.js` (loads JSON from
  `BASE_URL/examples/...`). A low-risk initial implementation can generate a
  strategy JSON and serve it as a seed example, without rebuilding React;
  a full live-import experience should add the inbox/SSE polling to the frontend.
- Security: bind only to `127.0.0.1`; use one-time tokens; never expose an
  arbitrary local-file-read endpoint.

### 4.2 Bridge / CLI helper (implemented 2026-12-30)

Add to `bridge/opencloning_bridge.py` (exposed through `oc-bridge.exe` and
optionally `vd.py`), e.g.:

```text
oc-bridge.exe send-web --input FILE.gb
oc-bridge.exe send-web --input FILE.gb --feature "St4CL1"
oc-bridge.exe send-web --input FILE.gb --region 188..1813
oc-bridge.exe send-web --input FILE.gb --circular true --no-browser
```

- Extract whole sequence / feature / region (1-based inclusive, OpenCloning
  `START..END` convention) into a temporary GenBank preserving relevant
  annotations/topology/name.
- Generate strategy JSON through OpenCloning backend `/read_from_file`.
- Find or start the local OpenCloning web server (default `127.0.0.1:8000`,
  auto-next port); POST to `/api/ugene/import` or seed URL; open browser;
  print JSON `{ok, url, file, length, circular}`.
- Input validation + clear errors; supports GenBank/FASTA.

**Implementation status (2026-12-30):** implemented in
  `config/web/ugene_receiver.py` (router mounted by `config/web/opencloning_web.py`),
  rebuilt frontend `config/web/frontend`, and source changes in
  `sources/OpenCloning/js` (`useUrlParamsLoader.js`, `useUgeneInbox.js`,
  `apps/opencloning/src/App.jsx`). Endpoints: `POST /api/ugene/import`,
  `GET /api/ugene/inbox`, `GET /api/ugene/job/{token}.json`,
  `GET /api/ugene/ping`, `GET /api/ugene/status`. Frontend loads seeded URL
  `/?ugene_import=<token>` and open tabs auto-import via inbox polling every 2s.
  Implemented in `bridge/send_web.py` wired into `bridge/opencloning_bridge.py`
  (`oc-bridge.exe send-web --input FILE [--feature LABEL | --region START..END]
  [--circular true|false] [--source-name NAME] [--port 8000] [--url ...]
  [--no-browser]`). Auto-starts hidden local web server on first use; tested with
  whole plasmid (6862 bp), feature St4CL1 (1626 bp), feature KanR (816 bp,
  reverse-complemented), region 188..1813, error handling, URL seed load and live
  inbox polling in headless Edge. E2E receiver check added to `tests/e2e_test.py`.

### 4.3 UGENE-side triggers

**True native right-click menu (requires C++ plugin or source patch):**

- UGENE 53.1 prebuilt configs (`.etc` external tools / `.uwl`) cannot add
  context-menu actions. A real right-click item needs a Qt plugin/.dll compiled
  with Qt 5.15.2 + MSVC x64 matching UGENE 53.1 ABI, or a UGENE source patch.
- Planned context menu actions:
  - Sequence view right-click: **Send sequence to OpenCloning**
  - Selection right-click: **Send selected region to OpenCloning**
  - Annotations tree / feature right-click: **Send feature "<label>" to OpenCloning**
  - Circular View right-click: **Send vector to OpenCloning**
  - Actions menu / toolbar fallbacks: same actions.
- Relevant source locations for patch/plugin work:
  - `src/corelibs/U2View/src/ov_sequence/AnnotatedDNAView.cpp` (`buildPopupMenu`, `buildMenu`)
  - `src/corelibs/U2View/src/ov_sequence/ADVSingleSequenceWidget.cpp` (`buildPopupMenu`, `addSelectMenu`)
  - `src/corelibs/U2View/src/ov_sequence/GSequenceLineViewAnnotated.cpp` (annotation popup)
  - `src/corelibs/U2View/src/ov_sequence/AnnotationsTreeView.cpp` (feature tree menu)
  - `src/plugins/circular_view/src/CircularView.cpp` / `CircularViewSplitter.cpp`
  - Plugin build system: `cmake/Plugin.cmake`, `cmake/PluginDescriptor.cmake`
    (`*.plugin` descriptor + `.dll` in `UGENE/plugins/`).
- Action implementation: get current `SequenceObjectContext` and selection /
  annotation, write temp GenBank, then either POST to local receiver endpoint
  via `QNetworkAccessManager` or invoke `oc-bridge.exe send-web --input ...`.

**Interim no-rebuild trigger (can be done before plugin build):**

- Add a Workflow Designer external-tool element + wizard template
  **"Send to OpenCloning Web"** that calls `oc-bridge.exe send-web --input $in1`
  on a GenBank input; expose via launcher/Workflow Designer.
- This works at file level only; native right-click on current buffer/selection
  still requires the C++ patch/plugin.

### 4.4 Testing checklist for the feature

- CLI: whole file / feature / region extraction produces correct length,
  topology, annotations; error cases (missing feature, bad region, linear).
- OpenCloning web receiver: import arrives in open canvas or seed URL; no data
  loss; multiple sends work; token/cleanup safe; localhost only.
- UGENE UI after plugin build: right-click on sequence / selection / feature /
  circular view; verify sent sequence appears in OpenCloning and original UGENE
  document is unchanged; test with `pET28a_St4CL1_His_annotated.gb`.
- Add E2E tests (non-GUI + Playwright for web receiver; GUI test for context menu
  once plugin is built).

## 5. Other Important Conventions

- Avoid broad slow filesystem scans on `D:` (large tree, slow I/O).
- Do not kill user's UGENE/other processes unless they are test processes you started.
- Official UGENE docs are English-only; project-created Chinese manuals live at
  `D:\bin\ugene\ugene-opencloning\docs\UGENE_Manual_zh-CN.*` and
  `OpenCloning_Manual_zh-CN.*`.
- Single-file HTML manual: `docs/UGENE-OpenCloning-Portable-Manual.html`
  (~3 MB, inline CSS/JS/data-URI screenshots, embeds Chinese manuals and official
  English manuals full text without official images).
- Release v1.0.0 asset: `UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0.zip`
  (622,301,507 bytes, SHA-256 `9e9e53289f2a9094537e136e28d24ad9542ccbfa8510fff1ceefdd6db1fa8a05`).
