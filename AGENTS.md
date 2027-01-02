# AGENTS.md — Working Notes for AI Agents

This file records the project map, environment, conventions, and the planned
"Send to OpenCloning" integration so that agents can continue work consistently.

## 1. Project Overview

Portable Windows integration of **UGENE 53.1** and **OpenCloning 3.5.0** with a
Geneious Prime-style annotation palette, aimed at vector/plasmid design and at
helping Geneious users migrate to UGENE.

Key deliverables in this workspace (`D:\bin\ugene\ugene-opencloning\`):

- `dist/UGENE-OpenCloning-Portable/` — built portable package
- `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.2.0.zip` — Windows release ZIP (v1.2.0, 2026-12-31)
- Unified public GitHub repository: **this repo** (`firewelly/ugene-opencloning`,
  branch `main`). The legacy publication repo `firewelly/ugene-opencloning-portable`
  (v1.0.0 era) was fully superseded and **archived on 2027-01-01** — do not push there.
- `sources/ugene/` — UGENE 53.1 source, **pinned git submodule** → `firewelly/ugene`
  branch `53.1-opencloning-plugin` @ `7e9c2366db` (tag `53.1` + plugin; exact source
  of the v1.2.0 Windows binaries). Cloned with `--depth 1`; unshallow before rebasing.
- `sources/OpenCloning/` — OpenCloning 3.5.0 monorepo source, **pinned git submodule**
  → `firewelly/OpenCloning` branch `portable-geneious-theme` @ `0c16119` (= the
  hardened `feat/local-import-api` + the portable Geneious theme overlay).
  Both forks must stay alive while upstream PRs ugeneunipro/ugene#2072 and
  OpenCloning/OpenCloning#359 are open; never delete/repurpose those branches.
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
- `scripts/build_ugene_source.cmd` — clean full rebuild of UGENE 53.1 from source (plugin in-tree)

Unified repo: https://github.com/firewelly/ugene-opencloning
Upstream forks: https://github.com/firewelly/ugene (from ugeneunipro/ugene),
https://github.com/firewelly/OpenCloning (from OpenCloning/OpenCloning).

## 2. Build / Release / Validation Conventions

- **Always bump the version on every rebuild or release** (never overwrite an
  existing release asset). Semantic versioning: patch bump for fixes/docs/packaging,
  minor bump for new workflows/features. Current published release: v1.3.0
  (2027-01-01, macOS ARM64); the Windows x64 v1.2.0 asset and Linux x86_64 v1.0.0
  asset stay on their own releases. Update ZIP name, package folder name, docs,
  release notes, Tag/Release title, and asset consistently.
- **Do not install new software under `D:\` root.** Keep tools under `D:\bin\...`
  (e.g., `D:\bin\Qt`, `D:\bin\ugene`).
- Do not repeatedly launch UGENE or automate image exports. If the user says they
  already exported a map or performed a GUI action, stop launching GUI/export tests.
- **Docs/manuals/reports default to English**, except explicitly requested
  Chinese/bilingual manuals (`*_zh-CN.md`, `USER_MANUAL_BILINGUAL.md`, the Chinese
  manuals, and the bilingual single-file HTML). Preserve literal Chinese `.bat`/`.lnk`
  filenames in docs.
- Main E2E checks:
  - `runtime/python/python.exe tests/e2e_test.py` (non-GUI, 179/179 as of v1.2.0)
  - `runtime/python/python.exe tests/e2e_gui_test.py` (8 languages, 10 wizards, web button, 24/24)
  - `python tests/plugin_gui_check.py` (optional; host Python + pywinauto via
    `PYWINAUTO_PATH`, drives right-click ▸ OpenCloning ▸ Send vector inside the
    packaged UGENE and checks the local import job; 10/10 on v1.2.0)
  - `node tests/local_import_browser_check.cjs <base-url> <fixture.gb>` (optional;
    headless Edge/Chromium via `PLAYWRIGHT_MODULE` against a running local web app;
    seed retry / no-duplicate import behaviour; 14/14 on v1.2.0)
  - After GUI tests: run `bridge/sanitize_ugene_ini.py` on `dist/UGENE-OpenCloning-Portable/UGENE/UGENE.ini`,
    remove `workflow_output/` and `launcher_language.txt` before zipping/releasing.
- Rebuild order:
  1. rebuild docs/manual (`scripts/build_manual.py`, `scripts/build_zh_manuals.py`,
     `scripts/build_portable_manual_html.py`; no PDF required for the single-HTML manual)
  2. rebuild UGENE from source when its sources/plugin changed:
     `scripts\build_ugene_source.cmd` (clean build of all 2,984 targets into
     `D:\bin\ugene\build-full-53.1`, ~25 min on 16 cores)
  3. `scripts/build_portable.py --force --ugene-build D:/bin/ugene/build-full-53.1/dist`
     (the `--ugene-build` overlay installs the built executables/libraries/plugins and
     writes `UGENE-BUILD-INFO.txt`; without it the prebuilt official binaries plus
     `config/ugene_plugins/` are used). It also copies `CUSTOMIZATION_MANUAL.md`,
     `USER_MANUAL_BILINGUAL.md`, `UGENE_Manual_zh-CN.md`, `OpenCloning_Manual_zh-CN.md`
  4. in dist: `UGENE/opencloning/runtime/python/python.exe create_shortcuts.py --no-desktop`
  5. `scripts/make_portable_zip.py`
  6. run E2E tests, clean test state, rebuild ZIP if dist changed, verify CRC & key files
  7. push `new-repo` to GitHub and update the GitHub release asset; bump version first.
- Syncing OpenCloning source changes into the package: copy the changed files from
  `sources/OpenCloning/python/packages/opencloning/src/opencloning/` to
  `runtime/python/Lib/site-packages/opencloning/` (keep the two trees identical), and
  rebuild the frontend with `cd sources/OpenCloning/js/apps/opencloning && npx vite build`,
  then replace `config/web/frontend/` with the `build/` output (it includes
  `geneious-theme.js` from the untracked `public/` file and its `index.html` script tag).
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
  - UGENE source configures with CMake/Ninja when `Qt5_DIR` is set
    (`Qt5_DIR=D:\bin\Qt\5.15.2\msvc2019_64\lib\cmake\Qt5`; a configure-only test
    directory is not kept, the full build below covers it).
  - Full UGENE build from source: `scripts\build_ugene_source.cmd` (clean rebuild,
    2,984/2,984 targets, exit 0 on 2026-12-31, ~25 minutes with `-j 16`). Outputs in
    `D:\bin\ugene\build-full-53.1\dist` (`ugeneui.exe`, `ugenecl.exe`, `ugenem.exe`,
    `U2*.dll`, `QSpec.dll`, `qtscript.dll`, `ugenedb.dll`, `breakpad.dll`, `plugins\*`).
    The build also produces developer-only plugins (`CoreTests`, `GUITestBase`,
    `api_tests`, `perf_monitor`, `test_runner`) that the packaging script skips.

Use `D:\bin\Qt\Qt Dev Command Prompt.lnk` for all C++/Qt/UGENE builds. Do not
install software under `D:\` root.

## 3b. macOS ARM64 build environment (configured 2027-01-01)

Host: Apple Silicon Mac (16 GB RAM, 8 cores), macOS 26 / Xcode 21 toolchain,
workspace `~/bin/ugene-opencloning/` (this repo; sources via submodules).
GitHub needs the proxy `socks5://127.0.0.1:1080` for git/gh; PyPI works direct;
Homebrew bottles are fastest via `HOMEBREW_BOTTLE_DOMAIN=https://mirrors.tuna.tsinghua.edu.cn/homebrew-bottles`.

- Qt 5.15.19 **arm64**: `brew install qt@5` → `/opt/homebrew/opt/qt@5`
  (official Qt 5.15 mac binaries are x86_64-only; the Homebrew bottle is a native
  arm64 build. Deprecated upstream — disabled on 2027-05-19, still fine for now).
  Includes macdeployqt and every module UGENE needs (Core/Gui/Widgets/Xml/Network/
  Svg/PrintSupport/Test/WebSockets/NetworkAuth/LinguistTools); WebEngine excluded.
- Build tools: `brew install cmake ninja`.
- Build: `scripts/build_ugene_source_macos.sh` (clean configure+build into
  `build/macos-arm64/dist`, ~25 min for ~2,850 targets). Source patches on the
  `53.1-opencloning-plugin-mac` branch of the fork (4 commits on top of
  `53.1-opencloning-plugin`; see sources/ugene submodule / AGENTS.md §3b):
  1. top `CMakeLists.txt`: honour `-DCMAKE_OSX_ARCHITECTURES`, default arm64 +
     deployment target 11.0 on Apple Silicon;
  2. `src/libs_3rdparty/samtools`: `-DHTSCODECS_DISABLE_NEON` on Apple arm64
     (vendored htscodecs lacks `rANS_static32x16pr_neon.c` → U2Algorithm link fix);
  3. OpenCloning plugin `findBridgePath()`: cross-platform `oc-bridge` search
     upward from the executable dir (mac bundle layout);
  4. `src/plugins/smith_waterman` + `src/plugins_3rdparty/hmm2`: uncomment the
     non-x86 SSE source exclusion (their SSE2/SSE realizations don't compile on
     arm64; the consumers are already guarded with `Q_PROCESSOR_X86`);
  5. `src/corelibs/U2Private/src/SettingsImpl.cpp`: `UGENE_FORCE_INI_FORMAT=1`
     forces `QSettings::IniFormat` on macOS — without it UGENE reads/writes the
     ini path in the native XML plist format and the shared plain-text
     `UGENE.ini` (Geneious theme etc.) is ignored. The launchers and
     `Launcher.py` export this env var on macOS.
- macOS package notes: `config/macos/UGENE.ini` = the Linux Geneious ini plus a
  `[shtirlitz] not_first_launch=true` / `not_first_launch\53.1=true` seed so the
  first-run "UGENE color theme" modal dialog does not block automation (it
  otherwise blocks document loading and the plugin menu). `build_portable_macos.py`
  also copies missing second-level Homebrew dylibs macdeployqt skips
  (`libbrotlicommon.1.dylib`, `libsharpyuv.0.dylib`; helper
  `_copy_missing_framework_deps`) and re-signs the whole bundle with
  `codesign --force --deep --sign -` after all install_name_tool rewrites.
- GUI test environment caveats: on a locked/headless display the AX window list
  can be empty while the menu bar AX still works; `e2e_gui_macos_test.py` is
  menu/process based for that reason and falls back to a direct
  `oc-bridge send-web` call when no view is created. Tests require Accessibility
  permission for the invoking terminal (System Events). After GUI tests clean
  `workflow_output/` and `launcher_language.txt` (same rule as Windows/Linux).
- Package: `python3 scripts/build_portable_macos.py --force` assembles
  `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.3.0-macos-arm64/` from
  `build/macos-arm64/dist` + `build/macos/python` (python-build-standalone
  CPython 3.12.16 aarch64 + opencloning 3.5.0 + opencloning-mcp 0.1.0, prepared
  once; UGENE.app per the official `etc/script/mac/bundle.sh` recipe: MacOS dir =
  binaries/libs/plugins/data, macdeployqt puts Qt into Frameworks, all Mach-O
  re-signed ad hoc). Zip: `scripts/make_portable_macos_zip.py`.
- Tests: `python3 tests/e2e_macos_test.py` (non-GUI) and
  `python3 tests/e2e_gui_macos_test.py` (GUI; needs Accessibility permission for
  the invoking terminal; drives the real UGENE menu via osascript/System Events).
  After GUI tests: sanitize `UGENE/UGENE.ini`, remove `workflow_output/` and
  `launcher_language.txt` before zipping (same rule as Windows).
- The Python runtime under `build/macos/python` is created with
  `python-build-standalone` `cpython-3.12.16+<tag>-aarch64-apple-darwin-install_only.tar.gz`,
  then `pip install <sources>/OpenCloning/python/packages/opencloning
  <sources>/OpenCloning/python/packages/opencloning-mcp` (unset SOCKS proxies for
  pip; PyPI is reachable directly).

## 4. Feature: Send Vector / Feature from UGENE to OpenCloning (implemented)

Goal: a scientist already has a base vector and target gene open in UGENE.
Instead of manually exporting/importing GenBank files one by one, they should be
able to send directly to the local OpenCloning web app from UGENE, including:

- send an entire opened sequence/vector to OpenCloning;
- send a selected region (selection) to OpenCloning;
- send a selected feature/annotation (e.g. ``St4CL1``) to OpenCloning;
- optionally preserve annotations / circular topology / source names.

### 4.1 OpenCloning-side receiving interface (implemented 2026-12-30, upstream PR)

The receiving interface is a **generic local-import API** inside the OpenCloning
package itself, not a portable-only wrapper:

- Source: `sources/OpenCloning/python/packages/opencloning/src/opencloning/endpoints/local_import.py`
  (router prefix `/local_import`), wired in `main.py` and `app_settings.py`.
- Endpoints: `GET /local_import/ping`, `POST /local_import/import` (multipart
  `file` + optional `source_name`, `file_format`, `circularize`, `metadata`),
  `GET /local_import/inbox`, `GET /local_import/job/{token}.json`,
  `POST /local_import/ack/{token}`, `GET /local_import/status`.
- Jobs are kept in memory for 10 minutes (max 32 newest); uploads use the normal
  OpenCloning sequence size limit; IDs are assigned as positive integers.
- Disabled by default upstream (`ENABLE_LOCAL_IMPORT`, default False); the portable
  `config/web/opencloning_web.py` sets `ENABLE_LOCAL_IMPORT=1`. Frontend receives
  `enableLocalImport: true` in `/config.json` and polls the inbox every 2 seconds;
  `/?local_import=<token>` seeds an import directly.
- Frontend source changes: `sources/OpenCloning/js/packages/ui/src/hooks/useLocalImportInbox.js`,
  `useUrlParamsLoader.js`, `apps/opencloning/src/App.jsx`, `ConfigProvider.jsx`.
- Tests/docs: `sources/OpenCloning/python/packages/opencloning/tests/test_endpoints_local_import.py`,
  `sources/OpenCloning/docs/docs/local_import.md`; opened upstream PR
  https://github.com/OpenCloning/OpenCloning/pull/359 (base `master`).
- Also fixed a parser bug in `opencloning/dna_functions.py::custom_file_parser`
  where the first circular GenBank record forced all following records circular
  (affects multi-record imports from the plugin); source + bundled runtime copies updated.
- **Hardening after upstream review** (two CodeRabbit rounds on PR #359; commits
  `019be12` and `b46ec4d`, both pushed to `firewelly/OpenCloning` branch
  `feat/local-import-api`):
  - every `/local_import/*` request must carry a loopback `Host` (`localhost`,
    `127.0.0.1`, `::1`; malformed hosts rejected too) and browsers a loopback
    `Origin`, otherwise 403 — checked in an early HTTP middleware before the
    multipart body is parsed (DNS-rebinding / cross-site protection);
  - `GET /job/{token}.json` is read-only; the frontend acks with
    `POST /ack/{token}` after applying the strategy;
  - a failed seed import clears the seed exclusion so inbox polling retries the
    job (backoff, max 5); a successful apply keeps it even if the ack fails;
  - inbox/job/ack/seed requests use `useBackendHttpClient` (`backendUrl`);
    polling is paused during initial URL loads; merge keeps primers/description;
  - `LOCAL_IMPORT_FRONTEND_URL` (new setting) builds job links for split
    frontend/backend deployments; gunicorn forces one worker when enabled.
  - Runtime/frontend in this workspace are synced to commit `b46ec4d`.
  - `sources/OpenCloning` worktree is on fork branch `portable-geneious-theme`
    (`0c16119` = `feat/local-import-api` + the portable Geneious theme overlay
    `public/geneious-theme.js` and its `index.html` script tag). The upstream PR head
    is `feat/local-import-api` (`b46ec4d`): never push the overlay there; new PR work
    goes on `feat/local-import-api` and is then merged/rebased into the overlay branch.
    The fork has no named remote — push with
    `git push https://github.com/firewelly/OpenCloning.git <branch>`.

### 4.2 Bridge / CLI helper (implemented 2026-12-30)

`bridge/send_web.py` is wired into `bridge/opencloning_bridge.py` as
`oc-bridge send-web`:

```text
oc-bridge.exe send-web --input FILE.gb
oc-bridge.exe send-web --input FILE.gb --feature "St4CL1"
oc-bridge.exe send-web --input FILE.gb --region 188..1813
oc-bridge.exe send-web --input FILE.gb --circular true --no-browser
```

- Supports whole file, `--feature LABEL` (label/gene/product/note/type; reverse
  complemented on minus strand), `--region START..END` (1-based inclusive),
  topology override, source name, port/url, `--no-browser`, JSON output.
- Finds a running local receiver on ports 8000..8019 or starts the bundled local
  web app hidden (`opencloning_web.py` with `ENABLE_LOCAL_IMPORT=1`); POSTs to
  `/local_import/import`; opens the returned `/?local_import=<token>` URL unless
  `--no-browser`. Verified whole plasmid, St4CL1/KanR features, regions, error cases,
  seed URL and live inbox import in headless Edge.

### 4.3 UGENE-side triggers (implemented 2026-12-30)

Implemented as a real UGENE 53.1 C++ plugin (not just an `.etc` tool):

- Source: `sources/ugene/src/plugins/opencloning/` (`OpenCloningPlugin.cpp/.h`,
  `OpenCloningGenBank.cpp/.h`, `CMakeLists.txt`, `opencloning.license`); registered
  in `sources/ugene/CMakeLists.txt` via `add_subdirectory(src/plugins/opencloning)`.
- It subclasses `GObjectViewWindowContext` for `AnnotatedDNAView`, creates
  `GObjectViewAction`s and adds an **OpenCloning** submenu to both the static
  Actions menu and the right-click context menu (sequence view, circular view and
  annotations tree all use `AnnotatedDNAView`'s context menu). Actions update
  dynamically on annotation/sequence selection changes and active sequence switch:
  - **Send vector '<name>' to OpenCloning** — whole sequence with all annotations
    and circular/linear topology preserved.
  - **Send region START..END to OpenCloning** (or selected region when none) —
    selected sequence region(s), linear, with overlapping annotations clipped to
    local coordinates.
  - **Send feature '<label>' to OpenCloning** (or "Send N features...") —
    selected annotation(s); uses `U2FeatureTypes` to preserve feature key and
    qualifiers, extracts subsequence, reverse-complements minus-strand features,
    multi-region annotations concatenate in location order.
- Generated GenBank uses fixed 80-column LOCUS formatting accepted by pydna/
  Biopython; temporary file is deleted after bridge completion.
- Invokes the bundled `UGENE/opencloning/bridge/oc-bridge.exe send-web --input ... --source-name ...`
  via `QProcess` with `CREATE_NO_WINDOW`; shows success as a UGENE notification
  and errors in a warning dialog. Optional env: `OPENCLONING_NO_BROWSER=1`,
  `OPENCLONING_WEB_PORT=<port>`, `OPENCLONING_BRIDGE=<path>`.
- Packaging: the plugin is built in-tree by the UGENE source build
  (`scripts\build_ugene_source.cmd`) and installed with
  `scripts/build_portable.py --ugene-build D:/bin/ugene/build-full-53.1/dist`.
  `config/ugene_plugins/` (`opencloning.dll`, `opencloning.plugin`,
  `opencloning.license`, compiled separately against the prebuilt DLLs) is the
  fallback used when `--ugene-build` is not given (v1.1.0 behaviour).
- Built 2026-12-30 against the prebuilt UGENE 53.1 Qt 5.15.2/MSVC x64 ABI
  (import libs generated from prebuilt `U2Core/U2Gui/U2View.dll`; loads in
  `ugeneui.exe`). In-UGENE tests: demo vector (73 bp, circular), annotated vector
  feature `RevCDS` (71 bp linear CDS, qualifiers preserved, reverse-complemented)
  and region 30..90 (61 bp linear with clipped feature); both Actions menu and
  right-click context menu show the OpenCloning submenu; auto-start of local
  OpenCloning server and `/local_import` job retrieval verified. The full UGENE
  53.1 source build (with the plugin in-tree) has since been completed and is what
  v1.2.0 packages.

### 4.4 Testing checklist status

- [x] CLI whole/feature/region extraction, topology, annotations, error cases.
- [x] Local import API/inbox/ack/job + frontend seed URL and inbox polling.
- [x] Multi-record GenBank circular topology bug fixed.
- [x] UGENE plugin loads, Actions menu + context menu, vector/region/feature sends
      via bundled bridge into local OpenCloning API; original document unchanged.
- [x] Host/Origin rejection, read-only job GET + ack, seed retry / no-duplicate
      import (backend tests 32 passed; 14 headless-Edge checks).
- [x] In-UGENE GUI check of the plugin menu: `tests/plugin_gui_check.py`
      (Windows UI Automation via pywinauto on the host Python, optional dependency;
      validated on the v1.2.0 source-built package).
- [x] UGENE plugin submitted upstream: https://github.com/ugeneunipro/ugene/pull/2072
      (`feat/opencloning-plugin` → `master`; upstream master needs Qt 6, not built locally).
      The built variant is branch `53.1-opencloning-plugin` on `firewelly/ugene`
      (`7e9c2366db`, tag `53.1` + plugin; push with
      `git push https://github.com/firewelly/ugene.git 53.1-opencloning-plugin`).

## 5. Other Important Conventions

- Avoid broad slow filesystem scans on `D:` (large tree, slow I/O).
- Do not kill user's UGENE/other processes unless they are test processes you started.
- Official UGENE docs are English-only; project-created Chinese manuals live at
  `D:\bin\ugene\ugene-opencloning\docs\UGENE_Manual_zh-CN.*` and
  `OpenCloning_Manual_zh-CN.*`.
- Single-file HTML manual: `docs/UGENE-OpenCloning-Portable-Manual.html`
  (~3 MB, inline CSS/JS/data-URI screenshots, embeds Chinese manuals and official
  English manuals full text without official images).
- Release v1.2.0 asset: `UGENE-53.1-OpenCloning-Geneious-Portable-v1.2.0.zip`
  (627,091,409 bytes, 24,114 files, SHA-256
  `f424017a589780c16bcb5bd282044a54f642fa29cb2eaa1472ca1743e776abff`; UGENE built from
  source + hardened local import API).
  Previous v1.1.0 and v1.0.0 assets remain on their releases (v1.0.0 also has the Linux tar.gz).
