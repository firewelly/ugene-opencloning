# UGENE × OpenCloning Portable Integration

Goal: package **UGENE 53.1 portable** and **OpenCloning 3.5.0** together into a portable
application (Windows x64 and Linux x86_64) that can be copied/moved as a whole, so that UGENE Workflow Designer can invoke OpenCloning
through "external tool elements" to accomplish vector design tasks. All common workflows are provided as
**ready-made workflow templates**: users only need to select fragment files and parameters in the wizard.

> Current status (updated 2027-01-01): **Windows x64, Linux x86_64 and macOS ARM64 portable builds + 10 wizard-style workflows + local OpenCloning web UI
> + 8-language launcher + OpenCloning MCP + two AI skills + merged offline manual completed and verified**.
> - macOS ARM64 release: `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.3.0-macos-arm64.zip` (native Apple Silicon UGENE 53.1
>   built from source with the OpenCloning plugin in-tree — the first ARM64 build of UGENE 53.1; bundled Qt 5.15 arm64 frameworks;
>   `.command`/`.sh` launchers + Tkinter 8-language launcher + `create_shortcuts_macos.py`).
> - Windows release: `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.2.0.zip` (UGENE 53.1 fully rebuilt from source with the OpenCloning plugin in-tree; hardened generic local-import API; 8-language launcher exe + `.bat` scripts).
> - Linux release: `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64.tar.gz` (780.8 MiB / 818,729,853 bytes, 21,856 files,
>   sha256 `aef5f4e22b83e9c9ace576fbe67e6430d4ce3977f959cbf8b7244369fb2ecd8f`; official UGENE 53.1 Linux build +
>   python-build-standalone Linux runtime + `oc-bridge` bash wrapper + Tkinter launcher + `.sh` scripts + `.desktop` shortcuts).
> - Bundled in all packages: local OpenCloning web UI (`启动OpenCloningWeb.bat` / `start-opencloning-web.sh` / `start-opencloning-web.command`),
>   `vector-design` / `plasmid-map` skills, `opencloning-mcp 0.1.0`, workflow launcher (Windows WinForms
>   `UGENE-OpenCloning-Launcher.exe`; Linux/macOS Tkinter `UGENE-OpenCloning-Launcher.sh` / `.command`), 10 wizard workflow templates,
>   Geneious-style annotation colors, the MCP `allowed_hosts` fix, and the merged offline manual.
> - Windows verification (v1.2.0): `tests/e2e_test.py` 179/179 + `tests/e2e_gui_test.py` 24/24.
> - Linux verification: `tests/e2e_linux_test.py` 178/178 (bridge CLI, `.etc` end-to-end, workflow templates, portable
>   integrity, relocation, `ugenecl`, local web app, MCP server, release `.tar.gz`) + `tests/e2e_gui_linux_test.py`
>   68/68 GUI checks (Tkinter launcher 8 languages + all buttons + real X11 window; all 10 workflow wizards opened via
>   launcher, filled through AT-SPI and executed via Run with expected GenBank products; local web UI rendered in headless Edge).
> - macOS verification (v1.3.0): `tests/e2e_macos_test.py` **131/131** checks passed (bridge CLI, `.etc` end-to-end, workflow templates, bundle
>   integrity incl. arm64 slices / ad-hoc signatures / no Homebrew load paths, relocation, `ugenecl`, web app, MCP,
>   release zip) + `tests/e2e_gui_macos_test.py` **26/26** GUI checks passed (Tk launcher in-process 8 languages,
>   real launcher subprocess, `Actions ▸ OpenCloning` menu via the accessibility tree with the three send actions,
>   live "Send vector" click → local-import inbox round-trip, wizard launches from `start-ugene-opencloning.sh <workflow.uwl>`).
> - Upstream sources and forks (2026-12-25/28): unified repository https://github.com/firewelly/ugene-opencloning ;
>   UGENE fork https://github.com/firewelly/ugene (forked from ugeneunipro/ugene); OpenCloning fork
>   https://github.com/firewelly/OpenCloning (forked from OpenCloning/OpenCloning); all have `PORTABLE_FORK.md` added
>   noting provenance; UGENE issue https://github.com/ugeneunipro/ugene/issues/2054 .
> - Portable builds: Windows `dist/UGENE-OpenCloning-Portable/`; Linux `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64/`
> - Sources: `sources/OpenCloning/` (3.5.0) and `sources/ugene/` (tag 53.1); Linux UGENE/Python source archives are in `build/linux/` (not tracked)
> - Local OpenCloning web page verified with Playwright/Edge to render the full interface
> - Portable migration: after renaming the entire dist directory and restarting, bridge / vd.py / templates are still recognized correctly (Windows + Linux)
> - Literature reproduction report (2026-12-28): `repro/report/report.html` / `UGENE_OpenCloning_St4CL1_Report.pdf` (includes hands-on GUI and AI Agent operating instructions); skill updated with `vd.py web` and GUI/MCP docs

---

## Project Layout — one project, pinned components

This repository is **the single project hub** for the UGENE × OpenCloning portable
integration (docs, scripts, configs, tests, releases). The customized upstream
sources are vendored as **pinned git submodules**, so `git clone --recurse-submodules`
brings down everything needed to rebuild the packages:

| Path | What it is | Pinned at |
|---|---|---|
| `sources/ugene` | submodule → [firewelly/ugene](https://github.com/firewelly/ugene) branch `53.1-opencloning-plugin-mac` (UGENE 53.1 + OpenCloning plugin; the macOS ARM64 branch builds on `53.1-opencloning-plugin` @ `7e9c2366db`, the source of the v1.2.0 Windows binaries) | `3fa4973e` |
| `sources/OpenCloning` | submodule → [firewelly/OpenCloning](https://github.com/firewelly/OpenCloning) branch `portable-geneious-theme` (local-import API + Geneious theme overlay) | `0c16119` |

Both forks are kept alive because they carry the branches behind the open upstream
PRs ([ugeneunipro/ugene#2072](https://github.com/ugeneunipro/ugene/pull/2072),
[OpenCloning/OpenCloning#359](https://github.com/OpenCloning/OpenCloning/pull/359));
do not delete or repurpose those branches.

Legacy note: the former publication repository
[ugene-opencloning-portable](https://github.com/firewelly/ugene-opencloning-portable)
(v1.0.0 era) is fully superseded by this repo and its releases; it is archived for
provenance only.

## Documentation

- **Detailed single-file HTML manual (Chinese, screenshots + step-by-step + embedded manuals, 2026-12-30):**
  [UGENE-OpenCloning-Portable-Manual.html](UGENE-OpenCloning-Portable-Manual.html) — self-contained
  (inline CSS/JS, embedded screenshots, embedded UGENE/OpenCloning Chinese manuals, portable docs,
  and full text of the official English manuals); searchable, offline-ready.
- **Bilingual User Manual (Chinese–English, 2026-12-30):**
  [PDF](docs/USER_MANUAL_BILINGUAL.pdf) · [HTML](docs/USER_MANUAL_BILINGUAL.html) ·
  [Markdown](docs/USER_MANUAL_BILINGUAL.md) — a detailed guide to UGENE, OpenCloning, their
  integration, all 10 wizard workflows, the CLI bridge, local web app, skills, MCP, Geneious
  palette, UGENE vector-map rendering, tutorials, and troubleshooting.
- **Chinese project manuals (中文项目手册):**
  - **UGENE 53.1 中文用户手册:** [PDF](docs/UGENE_Manual_zh-CN.pdf) · [HTML](docs/UGENE_Manual_zh-CN.html) · [Markdown](docs/UGENE_Manual_zh-CN.md)
  - **OpenCloning 3.5.0 中文用户手册:** [PDF](docs/OpenCloning_Manual_zh-CN.pdf) · [HTML](docs/OpenCloning_Manual_zh-CN.html) · [Markdown](docs/OpenCloning_Manual_zh-CN.md)
- **Reproduction report:** `repro/report/report.html` · `UGENE_OpenCloning_St4CL1_Report.pdf`

---

> - **New (2026-12-30):** bundled **UGENE OpenCloning plugin** adds **Actions ▸ OpenCloning** and right-click actions in sequence / circular / annotations views to send the whole vector, a selected region or selected feature(s) directly to the local OpenCloning web app (via `oc-bridge send-web` and the generic `/local_import` API). See `README-Portable.md` §2 and `integrations/ugene-plugin/`.

> - **New (2026-12-31, v1.2.0):** UGENE is **rebuilt from source** — `scripts/build_ugene_source.cmd` performs a clean
>   rebuild of all 2,984 targets of the UGENE 53.1 source tag with the plugin in-tree (Qt 5.15.2 + MSVC 2022) and
>   `scripts/build_portable.py --ugene-build <build>/dist` packages the built executables, libraries and plugins
>   (`UGENE-BUILD-INFO.txt` records what was replaced). The local import API was hardened after two upstream review
>   rounds on [OpenCloning/OpenCloning#359](https://github.com/OpenCloning/OpenCloning/pull/359): loopback `Host`/`Origin`
>   checks (403), read-only job GET + explicit ack, retry of failed seed imports, backend-client aware requests,
>   `LOCAL_IMPORT_FRONTEND_URL` (patch: `integrations/opencloning-local-import/`).

## 1. Key Research Finding (read this first)

The repo's `opencloning-cli` is **not** a vector design CLI: it only provides database management commands such as
`db migrate/seed/stubs` and `admin ...` (depends on `opencloning-db` + `typer`).
The actual in-silico cloning/primer design capability is in the `opencloning` package (FastAPI backend), provided by 49 HTTP endpoints
(`/gibson_assembly`, `/restriction_and_ligation`, `/pcr`, `/primer_design/...`, `/gateway`,
`/crispr`, etc.) and the underlying `pydna`. The bridge layer uses `fastapi.testclient.TestClient` to send requests directly to
`opencloning.main:app`: no uvicorn started, no port occupied, no background daemon.

---

## 2. Directory Structure

```
D:\bin\ugene\ugene-opencloning\
├── README.md                       ← this file
├── docs/design.md                  ← extension design doc (architecture, UGENE mechanisms, extension roadmap)
├── sources/                        ← source code for research (not included in the portable package)
│   ├── OpenCloning/                ← git master (3.5.0)
│   └── ugene/                      ← copy of UGENE tag 53.1
├── runtime/python/                 ← standalone Python 3.12.16 (python-build-standalone) + opencloning 3.5.0
├── bridge/
│   ├── opencloning_bridge.py       ← CLI: doctor/info/digest/gibson/restriction-ligation/ligation/pcr
│   ├── oc-bridge.exe               ← small C# launcher (forwards arguments to runtime\python\python.exe)
│   ├── oc-bridge.cmd / OcBridgeLauncher.cs
│   └── sanitize_ugene_ini.py       ← cleans machine-specific absolute paths from UGENE.ini at packaging time
├── config/
│   ├── CustomExternalToolConfig/opencloning_bridge.xml
│   ├── ExternalToolConfig/         ← 10 external tool element definitions (*.etc)
│   │   ├── oc_gibson.etc / oc_gibson3.etc
│   │   ├── oc_golden_gate.etc / oc_golden_gate3.etc
│   │   ├── oc_pcr.etc
│   │   └── oc_digest.etc
│   └── workflows/                  ← 10 wizard-style workflow templates (generated by scripts/generate_workflows.py)
├── tests/
│   ├── smoke_test.py               ← smoke test for all bridge commands
│   └── fixtures/                   ← sample fragments (frag1/frag2/pcr_template/demo_vector)
├── scripts/
│   ├── generate_workflows.py       ← generates .uwl templates
│   └── build_portable.py           ← regenerates dist/
└── dist/UGENE-OpenCloning-Portable/
    ├── 启动UGENE-OpenCloning.bat
    └── UGENE/
        ├── CustomExternalToolConfig/opencloning_bridge.xml
        ├── ExternalToolConfig/oc_*.etc
        ├── data/workflow_samples/OpenCloning/   ← OpenCloning category in the Samples panel
        │   └── 01_gibson_2frag.uwl ... 06_restriction_digest.uwl
        └── opencloning/
            ├── bridge/oc-bridge.exe + opencloning_bridge.py
            ├── runtime/python/                   ← standalone Python + opencloning
            ├── workflows/                        ← copies of templates
            └── examples/                         ← sample fragments
```

All references inside the portable package are **relative paths**: `opencloning_bridge.xml`'s
`../opencloning/bridge/oc-bridge.exe` (Windows) or `../opencloning/bridge/oc-bridge` (Linux) resolves relative to the XML
directory; the `.etc` cmdline uses the `%UCUST_OPENCLONING_BRIDGE%` variable to reference the registered tool;
`oc-bridge.exe` / `oc-bridge` finds `../runtime/python` relative to its own location. `build_portable.py` and
`build_portable_linux.py` call `sanitize_ugene_ini.py` to clear machine-specific items in UGENE.ini such as the `exTool*`
cache, `externalToolWorkerPath`, and `workflowOutputPath`.

Linux portable additions (same repository):

```
├── bridge/oc-bridge                     ← Linux bash wrapper (forwards args to ../runtime/python/bin/python3)
├── config/linux/
│   ├── UGENE.ini                        ← Geneious theme + tabbed_windows=false, sanitized for Linux
│   └── CustomExternalToolConfig/opencloning_bridge.xml  ← executableName `oc-bridge`
├── launcher/Launcher.py                 ← Tkinter 8-language launcher (Linux port of Launcher.cs)
├── launcher/languages.json              ← shared 8-language UI strings (10 workflow titles/descriptions)
├── config/portable/create_shortcuts_linux.py  ← .desktop shortcut generator
├── scripts/build_portable_linux.py      ← builds dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64/
├── scripts/make_portable_linux_tarball.py  ← release .tar.gz builder
├── tests/e2e_linux_test.py              ← 178-check Linux end-to-end test suite
├── tests/e2e_gui_linux_test.py          ← 67-check Linux GUI test (AT-SPI: Tk launcher + all 10 workflow wizards run)
├── tests/gui_fixtures/                  ← extra GenBank fixtures used by the GUI workflow tests
└── dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64/
    ├── UGENE-OpenCloning-Launcher.sh / start-ugene-opencloning.sh / start-opencloning-web.sh
    ├── start-opencloning-mcp.sh / install-vector-design-skills.sh
    ├── configure-zcode-mcp.sh / configure-vscode-mcp.sh / create-shortcuts.sh
    └── UGENE/                           ← official UGENE 53.1 Linux build + opencloning/ (runtime/python/bin/python3 …)
```

---

## 3. Using the Portable Build: Just Select Fragments and Parameters to Run

### 3.1 Launch

- **Windows:** double-click `dist\UGENE-OpenCloning-Portable\启动UGENE-OpenCloning.bat` (internally runs `cd UGENE` and sets `QT_FONT_DPI=96`).
- **Linux:** run `dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64/start-ugene-opencloning.sh`
  (it runs `cd UGENE`, sets `QT_FONT_DPI=96`, passes `--ini-file` and `-workflow-output-dir "$HERE/workflow_output"`).
  You can also start the Tkinter launcher with `./UGENE-OpenCloning-Launcher.sh` or double-click the `.desktop` file
  created by `./create-shortcuts.sh`.

### 3.2 The 10 Ready-Made Workflow Templates (Recommended Entry Point)

Go to **Run or Create Workflow** → switch the left side to the **Samples** tab → type `OpenCloning` to filter,
and you will see the `OpenCloning` category and 10 templates (on first use it asks for the Workflow Output Directory; click OK):

| Template | Fragments to select in the wizard | Parameters adjustable in the wizard | Output |
|---|---|---|---|
| `OpenCloning Gibson Assembly (2 fragments)` | Fragment 1, Fragment 2 (GenBank, with homology arms at the ends) | Minimal homology (bp)=40, Only circular products=true, Product name | Circular/linear assembled plasmid GenBank |
| `OpenCloning Gibson Assembly (3 fragments)` | Fragment 1, 2, 3 | Same as above | Same as above |
| `OpenCloning Golden Gate (2 fragments)` | Fragment 1, Fragment 2 | Enzymes=`BsaI`, Only circular products, Prefer products without enzyme sites, Product name | Assembled plasmid GenBank |
| `OpenCloning Golden Gate (3 fragments)` | Fragment 1, 2, 3 | Same as above | Same as above |
| `OpenCloning PCR` | Template (GenBank) | Forward primer, Reverse primer, Minimal annealing (bp)=14, Product name | PCR product GenBank |
| `OpenCloning Restriction Digest` | Input plasmid/fragment | Enzymes (comma-separated, default `EcoRI`), Output folder (choose folder) | One `.gb` per digested fragment written to the output folder (Dashboard shows the folder) |

Each template automatically opens a wizard: the first few pages select fragment files, the last page fills in parameters and the output filename; then click **Run**.
Output defaults to `C:\Users\<you>\workflow_output\<timestamp>\` on Windows and `<package>/workflow_output/<timestamp>/` on Linux
(the output path on the template's last page can be modified as needed).
Sample fragments are in `UGENE/opencloning/examples/`:
- `frag1.gb` + `frag2.gb` → Gibson (40 bp homology, 140 bp circular product)
- `pcr_template.gb` → PCR (primers `ACGTACGT` / `GCGCGCGC`, annealing 8 → 22 bp product)
- `demo_vector.gb` → Digest (`EcoRI,BamHI` → 2 fragments)

### 3.3 Building Your Own in Workflow Designer

Switch the left side to the **Elements** tab and filter `OpenCloning` to see 10 external tool elements:
`OpenCloning Gibson Assembly`, `... Gibson Assembly (3 fragments)`, `OpenCloning Golden Gate`,
`... Golden Gate (3 fragments)`, `OpenCloning PCR`, `OpenCloning Restriction Digest`.
Data flow wiring (refer to any `.uwl` template):

```
read-frag1.sequence->oc-gibson.in1.sequence
read-frag1.annotations->oc-gibson.in1.annotations
read-frag2.sequence->oc-gibson.in2.sequence
read-frag2.annotations->oc-gibson.in2.annotations
oc-gibson.sequence->write-product.in-sequence.sequence
oc-gibson.annotations->write-product.in-sequence.annotations
```

All port types are `Sequence_with_annotations` (GenBank in/out, annotations preserved). You can also use the toolbar
**Create element with external tool** wizard to create new elements, or edit `config/ExternalToolConfig/*.etc`
and then rebuild the portable package.

### 3.4 Combining / Customizing Workflows

- Adding an operation: add a subcommand in `bridge/opencloning_bridge.py` → add the corresponding `.etc` in
  `config/ExternalToolConfig/` → add a spec in `scripts/generate_workflows.py` → run the generator and rebuild the portable package.
- Note 1: What is passed between UGENE workflow nodes is GenBank files. The **sticky-end overhang metadata
  in OpenCloning JSON is not written into GenBank**, so chaining "Digest first, then Ligation/Golden Gate" loses
  sticky-end information. For restriction-ligation assembly, use the **Golden Gate template** directly (input the original uncut plasmid + enzymes;
  OpenCloning handles restriction+ligation internally). The `oc-bridge ligation` command is kept for script/JSON-level use.
- Note 2: If you need to pass more than 3 fragments between workflows, you can extend `oc_gibson4.etc` and the like; just add one spec line in the generator.
- Note 3: UGENE's write-sequence actor collects only the first output (`$out`) of an external tool. For multi-product reactions
  (Golden Gate 2 fragments, Gateway), the workflow writes the first product; use the `oc-bridge` CLI (`--output out.gb` / `--out-dir DIR`)
  to obtain all product files (`out_2.gb`, …).

---

## 4. Bridge Command Line (oc-bridge.exe / oc-bridge)

stdout outputs a JSON summary; on failure the exit code is non-zero and stderr is `{"ok":false,"error":...}`.
Input supports GenBank (`.gb/.gbk`, including automatic normalization of non-standard UGENE/ApE LOCUS lines) and FASTA.

| Command | Purpose | Main parameters |
|---|---|---|
| `doctor` | Prints built-in Python / OpenCloning / pydna / API versions | — |
| `info <file>` | Sequence summary JSON (name, length, topology, features) | — |
| `digest` | Restriction digest | `--input --enzymes EcoRI,BamHI --out-dir DIR [--prefix P] [--report f.json]` |
| `gibson` | Gibson assembly | `--input f1 --input f2 ... --output out.gb [--min-homology 40] [--circular-only true] [--name NAME]` |
| `restriction-ligation` | Restriction-ligation / Golden Gate | `--input ... --enzymes BsaI --output out.gb [--sort-by-recognition-sites true] [--circular-only true]` |
| `ligation` | Ligation (script/JSON-level use) | `--input ... --output out.gb [--blunt] [--allow-partial-overlap] [--circular-only]` |
| `pcr` | In-silico PCR | `--template t.gb --forward SEQ --reverse SEQ --output out.gb [--min-annealing 14] [--name NAME]` |

`digest` output filenames are taken from the input sequence name: `<name>_digest_1.gb`, `_2.gb`…

```powershell
# Windows (PowerShell)
runtime\python\python.exe tests\smoke_test.py
bridge\oc-bridge.exe doctor
.\bridge\oc-bridge.exe info D:\bioinfo\map_cleaner\24580prCMPFwd_copy1.gb
```

```bash
# Linux (inside the Linux portable root)
UGENE/opencloning/runtime/python/bin/python3 tests/smoke_test.py
UGENE/opencloning/bridge/oc-bridge doctor
UGENE/opencloning/skill/vector-design/scripts/vd.py bridge info examples/demo_vector.gb
```

---

## 5. Repackaging / Development

```powershell
# Regenerate templates after changing the bridge or .etc (optional)
runtime\python\python.exe scripts\generate_workflows.py

# Regenerate dist (deletes the old dist first)
runtime\python\python.exe scripts\build_portable.py --force

# Full-command smoke test
runtime\python\python.exe tests\smoke_test.py
```

Linux build / development:

```bash
# One-time staging (not tracked in git):
#   build/linux/ugene-53.1  <- extracted from ugene-53.1-linux-x86-64.tar.gz
#   build/linux/python      <- python-build-standalone 3.12.16 (Linux x86_64) + the same pinned
#                              opencloning 3.5.0 / opencloning-mcp 0.1.0 dependency set as Windows

# Regenerate templates (optional)
python3 scripts/generate_workflows.py

# Rebuild the Linux portable directory
python3 scripts/build_portable_linux.py --force

# Create the release .tar.gz
python3 scripts/make_portable_linux_tarball.py

# Full Linux end-to-end test suite
dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64/UGENE/opencloning/runtime/python/bin/python3 \
  tests/e2e_linux_test.py
```

Linux notes:
- The Linux build uses the official **UGENE 53.1 Linux x86_64** package (bundled Qt 5.15.6 libraries) and the same
  Geneious `[annotation_settings]` + `tabbed_windows=false` settings as Windows, stored in `config/linux/UGENE.ini`.
- The Linux launcher is Tkinter (`launcher/Launcher.py` + `languages.json`), the Linux bridge wrapper is
  `bridge/oc-bridge`; both read the same relative paths as the Windows scripts.
- `vd.py map` uses the UGENE Circular View automation only on Windows (PowerShell UI Automation); on Linux it
  automatically falls back to `plasmid-map`'s headless `draw_plasmid_map.py` renderer.
- Linux requires a desktop session with X11/XWayland and libGL/libX11 for the GUI; `ugenecl` works headless
  (`QT_QPA_PLATFORM=offscreen`). The bundled runtime and `oc-bridge` need no system Python.

Recompile the launcher (when OcBridgeLauncher.cs has been changed):
```
C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe /nologo /target:exe /out:bridge\oc-bridge.exe bridge\OcBridgeLauncher.cs
```

Notes:
- **Do not run `ugeneui` and `ugenecl` at the same time** (they share `UGENE.ini`; the main project already has a recorded incident).
- Renaming/moving the portable package requires no config changes; if UGENE external tool paths have been edited manually, you can run
  `bridge\sanitize_ugene_ini.py <UGENE.ini>` to clean them up.
- After filling in the output folder in the wizard, it is recommended to press Tab or click another field before clicking Run (Qt commits line edits on focus loss);
  selecting the folder with the "..." button is the most reliable.
- 3-fragment/2-fragment Golden Gate and 3-fragment Gibson use the same code path as the 2-fragment templates; verified
  by Samples/Elements loading and bridge command-level tests.

For more design details and the future extension roadmap, see [docs/design.md](docs/design.md).

---

The UGENE vector design enhancement roadmap (compared with the selection report) and the `vector-design` skill design are in [docs/enhancement-skill-design.md](docs/enhancement-skill-design.md); the companion skill is installed at `C:/Users/mengl/.agents/skills/vector-design/` (v0.1, includes `scripts/vd.py`).
