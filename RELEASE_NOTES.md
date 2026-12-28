# UGENE 53.1 + OpenCloning + Geneious-style Portable — Release Notes v1.0.0

Release date: 2026-12-25
Baseline: UGENE 53.1 official Windows portable (GPL-2.0) + OpenCloning 3.5.0 (MIT)

## What is this package?

A portable, enhanced UGENE edition for vector design / plasmid construction:
UGENE 53.1 + OpenCloning 3.5.0 (bridge + local web app) + standalone in-silico cloning bridge layer + 6 wizard-style workflows
+ Geneious Prime-style color scheme and settings for users unfamiliar with UGENE + `vector-design` / `plasmid-map` skills + optional MCP server
+ 8-language graphical launcher.

The problem it addresses: UGENE is strong in sequence analysis, alignment, NGS, phylogenetics, and shared-library features, but its **vector design / cloning simulation
capabilities are weak** (lacking Gibson, Golden Gate, Gateway, cloning primer design, cloning lineage/history, etc.); at the same time, when Geneious users migrate to UGENE, the default annotation colors and tabbed layout are unfamiliar. This package fills both gaps:

1. **Integrate OpenCloning 3.5.0** (MIT, open-source in-silico cloning backend) as a UGENE Workflow Designer
   external tool, supporting Gibson assembly, Golden Gate / restriction-ligation, PCR, and restriction digest;
   inputs and outputs are all GenBank, with annotations preserved.
2. **Add a Geneious Prime color theme** (organized from the Geneious default color table into 78 groups / 84 types with dual spellings)
   and window settings suited to Geneious migrant users (multi-document non-tabbed windows, 96 DPI small-font launcher).

## Package contents

```
UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0/
├── UGENE-OpenCloning-Launcher.exe   Graphical launcher (6 workflows / local web app / tools / manual; 8 UI languages)
├── 启动UGENE-OpenCloning.bat        Launch UGENE (QT_FONT_DPI=96, multi-document window mode, automatically sets workflow_output)
├── 启动OpenCloningWeb.bat          Launch the local OpenCloning web app (FastAPI + bundled React frontend, opens browser automatically)
├── 启动OpenCloningMCP.bat          Launch the OpenCloning MCP server (http://localhost:8002/mcp)
├── 安装vector-design技能.bat       Install vector-design + plasmid-map skills to the user directory
├── 配置ZCode-MCP.bat              Write the OpenCloning MCP into the ZCode user configuration (backup first)
├── 配置VSCode-MCP.bat             Write the OpenCloning MCP into the VS Code user mcp.json (backup first)
├── 创建快捷方式.bat                Generate relative-path shortcuts: UGENE + OpenCloning / OpenCloning MCP / OpenCloning Web / workflow launcher
├── workflow_output/                Default workflow output directory (created automatically by the launcher/bat; one subdirectory per run)
├── manual/                        Offline manual (UGENE User Manual 740 pages + OpenCloning docs + modification notes + skills)
├── README-Portable.md              User guide
├── RELEASE_NOTES.md                This file
├── THIRD_PARTY_LICENSES/           OpenCloning MIT license and others
├── icons/                           ugene.ico, opencloning.ico (shortcut icons)
└── UGENE/                          UGENE 53.1 portable (re-skinned)
    ├── UGENE.ini                   Geneious colors + non-tabbed windows + other portable customizations
    ├── CustomExternalToolConfig/opencloning_bridge.xml
    ├── ExternalToolConfig/oc_*.etc 6 OpenCloning external tool elements
    ├── data/workflow_samples/OpenCloning/*.uwl  6 wizard-style workflow templates
    └── opencloning/
        ├── bridge/                 oc-bridge.exe + opencloning_bridge.py
        ├── runtime/python/         Standalone Python 3.12.16 + complete bundled opencloning 3.5.0 (non-editable) + opencloning-mcp
        ├── web/                    Local OpenCloning web app (opencloning_web.py + frontend/ build artifacts)
        ├── workflows/              Template copies
        ├── examples/               frag1.gb, frag2.gb, pcr_template.gb, demo_vector.gb
        ├── skill/
        │   ├── vector-design/      Vector design skill (SKILL.md + scripts/vd.py)
        │   └── plasmid-map/        Geneious-style vector map renderer skill
        └── mcp/                    MCP configuration examples, registration scripts, docs
```

## Changes from official UGENE 53.1

### A. Geneious-style colors and UI adaptation (from the geneious-compat project)
- `UGENE.ini [annotation_settings]`: annotation colors for 84 types (78 display groups), writing both GenBank original keys
  (`promoter`, `terminator`, `TATA_signal`, etc.) and UGENE internal visual names
  (`Promoter Eukaryotic`, `TATA Signal`, etc.), so annotations created by file import and those created inside UGENE both match;
  `source` is visible by default and shown in Geneious blue.
- Known borrowed colors: `RBS`/`oriT` use the `rep_origin` blue `#50B3FF`; `-10/-35 Signal` use the
  `misc_signal` pink `#FF7396`; `insertion_seq`/`mobile_element` use amber `#E7960A`;
  6 visual name groups that differ only in letter case are intentionally omitted because Windows QSettings is case-insensitive
  (file import uses the lowercase key groups, so coverage is complete).
- Multi-document windows: `tabbed_windows=false`; each view gets its own MDI window, making it easy to place "circular map + sequence" side by side;
  to restore tabs: Window → Window layout → Tabbed documents.
- Small-font launcher: `启动UGENE-OpenCloning.bat` in the root folder (and `UGENE/launcher_smallfont.bat`)
  sets `QT_FONT_DPI=96`, adapted to 150% Windows scaling.
- `UGENE/README-CHANGES.txt` retains the previous modification notes.

### B. OpenCloning 3.5.0 integration (new)
- `oc-bridge.exe` (C# launcher) + `opencloning_bridge.py`: calls OpenCloning FastAPI
  endpoints in-process (`fastapi.testclient.TestClient`), with no persistent service or port required; includes a GenBank LOCUS line normalization
  fallback parser (compatible with non-standard LOCUS lines from UGENE/ApE).
- 6 UGENE external tool elements (Elements → Custom Elements with External Tools):
  OpenCloning Gibson Assembly, Gibson Assembly (3 fragments), Golden Gate, Golden Gate
  (3 fragments), PCR, Restriction Digest.
- 6 wizard-style workflows (Samples → OpenCloning): 2/3-fragment Gibson, 2/3-fragment Golden Gate, PCR,
  restriction digest; the wizard lets you select fragment files, parameters, and output, and results are written as GenBank back to UGENE.
- Bundles a standalone Python 3.12.16 runtime (python-build-standalone) and OpenCloning 3.5.0 dependencies
  (pydna, primer3-py, biopython, etc.), with no reliance on a preinstalled Python on the target machine.
- **Portability fix**: `opencloning` in the runtime is now a complete bundled package (copied to `Lib/site-packages/opencloning`,
  removing the editable `.pth` that pointed to the source directory); moving to another machine/directory no longer depends on `sources/OpenCloning`.

### C. Local OpenCloning web app, multilingual launcher, and UI fixes (this update)
- **Local OpenCloning web app**: React frontend built from source (~13 MB) and backend packaged; the launcher adds an
  "Open Local OpenCloning Web App" button, and the root folder adds `启动OpenCloningWeb.bat` and `OpenCloning Web.lnk`.
  Default `http://127.0.0.1:8000/` (ports shift automatically if occupied), opens the browser automatically; pLannotate/Assembler disabled by default.
- **8 launcher UI languages**: dropdown in the upper-right corner, in the order `English`, `Simplified Chinese`, `Traditional Chinese`, `Russian`,
  `Japanese`, `French`, `Korean`, `German` (titles/workflows/descriptions/buttons/status/errors all localized);
  on first launch the language is selected automatically from the Windows UI language; switching writes to `launcher_language.txt` and is used on the next launch.
- **Workflow "UI not found" fix (two places)**:
  1. Fixed the missing `UGENE\` prefix in the launcher `flowFiles` path (`opencloning\workflows\...` →
     `UGENE\opencloning\workflows\...`), which previously caused "workflow template does not exist" when clicking the button;
  2. The launcher/`启动UGENE-OpenCloning.bat` passes `-workflow-output-dir <package>\workflow_output` and sets
     `UGENE_WORKFLOW_OUTPUT_DIR`, eliminating the `Choose Output Directory` modal dialog that blocked the wizard when opening a workflow.
- Shortcuts add `OpenCloning Web.lnk`; all remain relative-path (still resolvable if the whole package is moved).
- Launcher main buttons rearranged, adding the local OpenCloning button and shortening button text in all languages to avoid truncation.

### D. Automation and AI assistance (new)
- `vector-design` skill (project source `skill/vector-design/`): SOP, command quick reference, error handling;
  `scripts/vd.py` automatically locates the portable package and calls the bridge / `plasmid-map`.
- `plasmid-map` skill (Geneious-style vector map SVG+PNG rendering, pure Python standard library) bundled with the package.
- Optional OpenCloning MCP server (`opencloning-mcp 0.1.0` + `mcp 2.3.0`, SQLite storage for strategies):
  `启动OpenCloningMCP.bat` starts `http://localhost:8002/mcp`; includes `register_zcode_mcp.py`
  and `register_vscode_mcp.py` one-click registration scripts; includes a built-in local patch fixing the
  `POST /mcp` 421 Invalid Host header issue under mcp 2.3/2.4.
- Tested: MCP initialize returns 200; `vector-design`/`vd.py doctor` works; after unzipping the ZIP to a new directory,
  the bridge and vd.py work normally.

## Verification summary

- `tests/smoke_test.py`: doctor / info / digest / Gibson / golden gate / PCR all pass.
- UGENE GUI end-to-end: Gibson 2 fragments (140 bp circular, ~4 s), PCR (22 bp, primer parameters take effect),
  Restriction Digest (EcoRI+BamHI → 2 fragments written to the output folder).
- Samples panel lists 6 OpenCloning templates; Elements panel lists 6 external tool elements; after renaming the whole package,
  it is still recognized on restart (relative paths and UGENE.ini cleanup).
- `tests/e2e_gui_test.py`: 8-language order/switch/save/persist-after-restart/reset-to-default all pass; all 6 workflow buttons open
  the corresponding wizard window directly within 3.7–4.5 seconds (no Choose Output Directory block, no missing-template popup); the local OpenCloning
  button starts the web service and returns 200.
- `tests/e2e_test.py`: new checks that the runtime imports opencloning from dist, that the launcher exe embeds 8 languages and
  `-workflow-output-dir`, and that the local web frontend/`config.json`/enzyme list/version API work — all pass.
- The local OpenCloning web app was tested with Playwright (Edge): the full UI renders with no console errors.
- Release ZIP: CRC verification passes; after unzipping to a brand-new directory, `oc-bridge.exe doctor` and `vd.py doctor` work normally.

## Known limitations

- Sequences are passed between nodes as GenBank; OpenCloning's sticky-end overhang metadata is not written to GenBank;
  for restriction-ligation assembly use the Golden Gate workflow (input uncut fragments + enzyme) rather than chaining Digest output directly into
  sticky-end Ligation.
- The MCP server is the official experimental package (proof-of-concept); its interface may change; start
  `启动OpenCloningMCP.bat` before use, and use the address `http://localhost:8002/mcp`.
- pLannotate automatic annotation requires external services and is not included in the offline package; pLannotate and the experimental
  Assembler in the local OpenCloning web app are disabled by default; external Addgene/NCBI imports require internet access. CRISPR currently only has OpenCloning HDR simulation
  (requires a given guide), with no guide design/scoring; AutoBuild, cloud collaboration/audit are not supported.
- This package is an in-silico design aid and does not replace wet-lab validation.
- Future plans (P1): add cloning primer design, Gateway, homologous recombination, etc. commands to the bridge and corresponding wizard templates.

## Licenses and acknowledgments

- UGENE 53.1: GPL-2.0 (see `UGENE/LICENSE.txt`, `UGENE/LICENSE.3rd_party.txt`); this package is
  a community-modified edition based on official UGENE 53.1 Windows portable, not an official UniPro release.
- OpenCloning 3.5.0: MIT (see `THIRD_PARTY_LICENSES/OpenCloning-LICENSE.txt`).
- Python 3.12.16 runtime: PSF License; the remaining dependencies (pydna, biopython, primer3-py, fastapi,
  mcp, etc.) each follow their own open-source licenses.
- The Geneious Prime trademark belongs to its respective owner; the color table was compiled from public information and everyday usage impressions, and is only an
  approximate theme to ease migration, with no affiliation with Geneious official.
