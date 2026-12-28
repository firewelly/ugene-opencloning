# UGENE 53.1 + OpenCloning 3.5.0 + Geneious-style Portable — Release Notes v1.0.0

Release date: 2026-12-28
Baseline: UGENE 53.1 official Windows portable (GPL-2.0) + OpenCloning 3.5.0 (MIT)
Platform: Windows x64, no installation required

## What this package is

A portable integration that extends UGENE 53.1 with OpenCloning 3.5.0 for in-silico vector and
plasmid construction, together with a Geneious Prime-style annotation theme and English documentation:

- **10 UGENE Workflow Designer wizards**:
  Gibson Assembly (2 / 3 fragments), Golden Gate / restriction-ligation (2 / 3 fragments), PCR,
  Restriction Digest, In-Fusion Assembly (2 fragments), Homologous Recombination, Gateway (BP/LR),
  and CRISPR HDR.
- **`oc-bridge.exe` / `vd.py bridge` CLI** (offline, in-process OpenCloning calls):
  `doctor`, `info`, `digest`, `gibson`, `restriction-ligation`, `in-fusion`, `in-vivo`,
  `homologous-recombination`, `gateway`, `crispr`, `cre-lox`, `ligation`, `pcr`, `primers`
  (simple-pair / gibson / homologous-recombination).
- **Local OpenCloning web app**: bundled FastAPI backend and built React frontend, launched by
  `启动OpenCloningWeb.bat`, `OpenCloning Web.lnk`, or the launcher button. Default address
  `http://127.0.0.1:8000/` (next free port if busy), opens the browser automatically; pLannotate and
  experimental Assembler are disabled offline. Circular Map and feature colors use the Geneious
  palette via bundled `geneious-theme.js`.
- **UGENE Circular View map rendering**: `vd.py map` defaults to the bundled UGENE 53.1 Circular
  View renderer (`render_ugene_map.py` / `.ps1`) with the Geneious palette, exporting PNG / SVG / PDF
  and auto-cropping PNG margins. If UGENE cannot run or the input is linear, it falls back to the
  headless Geneious-style `draw_plasmid_map.py` (`--renderer plasmid-map` selects it explicitly).
- **8-language graphical launcher** (`UGENE-OpenCloning-Launcher.exe`): English, Simplified Chinese,
  Traditional Chinese, Russian, Japanese, French, Korean, German; defaults to the Windows display
  language and persists the user's selection in `launcher_language.txt`.
- **Optional OpenCloning MCP server** (`opencloning-mcp 0.1.0`): `启动OpenCloningMCP.bat` starts
  `http://localhost:8002/mcp`; registration helpers for ZCode and VS Code are included.
- **Offline manual**: rebuilt from the English documentation set (UGENE User Manual, OpenCloning docs,
  customization manual, portable guide, release notes, and skills).

## Package contents

```
UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0/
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
    └── opencloning/
        ├── bridge/                  oc-bridge.exe + opencloning_bridge.py
        ├── runtime/python/          Bundled Python 3.12 + opencloning 3.5.0 + opencloning-mcp
        ├── web/                     Local OpenCloning web app (backend + built React frontend)
        ├── workflows/               Wizard template copies
        ├── examples/                Example GenBank inputs
        ├── skill/                   vector-design and plasmid-map skills
        └── mcp/                     MCP configuration and registration scripts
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
   - `tests/e2e_test.py`: 163/163 checks passed (bridge CLI, workflows, runtime, relocation, web app,
     MCP, release ZIP CRC/key files).
   - `tests/e2e_gui_test.py`: 24/24 GUI checks passed (8 languages, 10 workflow wizards, local
     OpenCloning web button).
6. **Reproduction report**: the repository includes an English HTML/PDF report reproducing the
   pET28a–St4CL1 Gibson build (6862 bp circular plasmid) with CLI and GUI screenshots and a UGENE
   Circular View map in the Geneious palette.

## Known limitations

- In-silico design aid only; not a substitute for wet-lab verification.
- GenBank files do not preserve OpenCloning sticky-end overhang metadata; use the Golden Gate
  workflow with original fragments + enzyme for restriction-based assembly.
- CRISPR covers OpenCloning HDR simulation with user-provided guides; pLannotate automatic
  annotation and the experimental Assembler are disabled offline.
- OpenCloning MCP is the upstream experimental proof-of-concept package; its interface may change.
- Unofficial community build; not affiliated with or endorsed by UniPro/UGENE, Geneious, or OpenCloning.

## Licenses

- UGENE 53.1 — GPL-2.0.
- OpenCloning 3.5.0 — MIT.
- Bundled Python runtime and dependencies — their respective open-source licenses.
