---
name: vector-design
description: >
  Design and build plasmid/vector constructs (载体设计 / 质粒构建 / 克隆方案) with the
  portable UGENE 53.1 + OpenCloning 3.5.0 package. Use when the user asks to design a
  vector or construct, plan a cloning strategy, simulate Gibson / Golden Gate /
  restriction-ligation / PCR / restriction digest, inspect or verify GenBank vectors,
  render plasmid maps, or open the bundled OpenCloning web GUI / MCP integration.
  Works offline via the bundled oc-bridge.exe, local OpenCloning web app and plasmid-map renderer.
license: MIT (skill text); bundled tools keep their own licenses
metadata:
  skill-author: created for the ugene-opencloning project, 2026-12-25; updated 2026-12-28
---

# Vector Design (UGENE portable + OpenCloning)

## What this skill covers

The user's portable package combines **UGENE 53.1** (sequence viewer / analysis / Workflow
Designer) with **OpenCloning 3.5.0** (in-silico cloning). It provides:

- **CLI bridge** (`oc-bridge.exe` / `vd.py bridge`): Gibson, Golden Gate /
  restriction-ligation, PCR, digests (plus info/map/report) — offline, scriptable.
- **Local OpenCloning web GUI** (`vd.py web` / `启动OpenCloningWeb.bat`): full interactive
  OpenCloning interface — import sequences, Gibson, Golden Gate, PCR, restriction-ligation,
  Gateway, CRISPR, homologous recombination, In-Fusion, In-vivo assembly, ligation,
  primer tools, annotations, strategy tree and GenBank download.
- **UGENE Workflow Designer wizards**: 6 predefined click-through GUI workflows.
- **OpenCloning MCP server** (optional, experimental): 30+ MCP tools for conversational
  multi-step strategies, primer design, Gateway, CRISPR HDR, annotations and strategy JSON.

The portable root (resolved by `scripts/vd.py`, override with env `UGENE_OPENCLONING_PORTABLE`):

```
<UGENE-OpenCloning-Portable>\
└── UGENE\
    ├── opencloning\bridge\oc-bridge.exe        ← bridge CLI
    ├── opencloning\runtime\python\             ← bundled Python 3.12 + opencloning 3.5.0
    ├── opencloning\web\                        ← local OpenCloning web GUI (FastAPI + frontend)
    ├── opencloning\workflows\*.uwl             ← wizard workflow templates
    ├── opencloning\examples\                   ← frag1/frag2/pcr_template/demo_vector
    ├── CustomExternalToolConfig/opencloning_bridge.xml
    └── ExternalToolConfig\oc_*.etc             ← external tool elements for Workflow Designer
```

Always start by checking the environment:

```bash
python <skill_dir>/scripts/vd.py doctor      # prints bundled Python/OpenCloning/API versions
python <skill_dir>/scripts/vd.py templates   # lists ready .uwl templates and their folder
```

`vd.py` locates the portable folder from `UGENE_OPENCLONING_PORTABLE`, then the usual local
portable path (`D:\bin\ugene\ugene-opencloning\dist\UGENE-OpenCloning-Portable`), then walks up
from the cwd. Its subcommands: `doctor`, `bridge <args...>` (pass-through to oc-bridge.exe),
`info FILE`, `map FILE [-o OUT] [--no-png]`, `web [--port N] [--no-browser]`, `templates`,
`examples`.

## Golden rules

- **Never modify the user's input GenBank/FASTA files.** Write products to a fresh output
  directory (default `./vector_design_out/` in the working folder) unless the user gave a path.
- If you are about to overwrite an existing output file, tell the user first.
- Tails, spacers, linkers or restriction-site additions change the construct: explain them and
  get explicit confirmation before including them; do not silently add sequence.
- Do not invent biological facts (sequences, features, enzyme sites, homologies). Inspect the
  actual files with `vd.py info` / `vd.py map` first.
- **GenBank does not carry OpenCloning's sticky-end overhang metadata.** Do not chain `digest`
  output GenBank files into sticky-end `ligation`; for restriction-based assembly use the
  Golden Gate (`restriction-ligation`) path with the original (uncut) fragments + enzyme(s).
- Never run UGENE GUI and `ugenecl.exe` at the same time (shared UGENE.ini).
- This is in-silico design only; say so and list what still needs wet-lab verification.
- **Only open the local web GUI (`vd.py web`) when the user asks for interactive/GUI use**;
  for automation prefer the CLI bridge (deterministic, no browser/port needed). When starting
  the web app for a test, `--no-browser` avoids popping a browser window; default port is 8000
  and auto-advances when busy.

## SOP

### 1. Brief (only ask what is truly missing)

Capture: backbone vector file(s), insert/part file(s) (or sequences), desired method (or let
you recommend), expected topology (circular/linear), and constraints (forbidden sites,
orientation, reading frame, exact junctions). If something essential cannot be inferred
(e.g. which file is the backbone, exact region to amplify), ask one concise question.

### 2. Inspect inputs

```bash
python <skill_dir>/scripts/vd.py info path/to/vector.gb
python <skill_dir>/scripts/vd.py map  path/to/vector.gb -o vector_design_out/input_map.svg
```

Record: name, length, circular/linear, features near junctions, relevant enzyme sites.

### 3. Choose a method

| Situation | Recommended path | Command (via `vd.py bridge ...`) / template |
|---|---|---|
| 2–3 fragments with 30–40 bp terminal homology | Gibson | `gibson --input A --input B [--input C] --min-homology 40 --circular-only true --name NAME --output out.gb --report out_report.json` / templates 01, 02 |
| Type IIS (BsaI etc.) domesticated parts, standardized assembly | Golden Gate | `restriction-ligation --input ... --enzymes BsaI --circular-only true --sort-by-recognition-sites true --name NAME --output out.gb` / templates 03, 04 |
| Amplify/verify with a primer pair (tails allowed) | PCR | `pcr --template T.gb --forward SEQ --reverse SEQ --min-annealing 14 --name NAME --output out.gb` / template 05 |
| Site analysis / fragment sizes | Digest | `digest --input V.gb --enzymes EcoRI,BamHI --out-dir DIR` → `<name>_digest_1.gb...` / template 06 |
| Interactive manual design / operations not in CLI (primer design, Gateway, CRISPR, annotations, strategy tree) | Local OpenCloning web GUI | `python vd.py web [--port 8000]` or `启动OpenCloningWeb.bat` / launcher “打开本地 OpenCloning 网页”; browser `http://127.0.0.1:8000/` |
| Conversational multi-step strategy / primer design / Gateway / CRISPR / strategy JSON | OpenCloning MCP (optional) | Start `启动OpenCloningMCP.bat` → `http://localhost:8002/mcp`; register in ZCode/VS Code/Claude; experimental |

Example (2-fragment Gibson):

```bash
python <skill_dir>/scripts/vd.py bridge gibson \
  --input vector_design_out/backbone.gb --input vector_design_out/insert.gb \
  --min-homology 40 --circular-only true \
  --name pMyConstruct --output vector_design_out/pMyConstruct.gb \
  --report vector_design_out/pMyConstruct_report.json
```

Output JSON on stdout lists products (`file`, `name`, `length`, `circular`) and `ok`.

### 4. Validate the result

```bash
python <skill_dir>/scripts/vd.py info vector_design_out/pMyConstruct.gb
python <skill_dir>/scripts/vd.py map  vector_design_out/pMyConstruct.gb -o vector_design_out/pMyConstruct_map.svg
```

Check: expected topology and length, presence/order of features (note: synthetic fragments
without features produce empty feature lists; that is expected), Golden Gate product lost the
enzyme recognition sites, PCR product contains both primer tails.

### 5. Report back to the user

Give a compact table: method, inputs (resolved paths), key parameters (homology length,
enzymes, primers, annealing), output file paths (GenBank + report JSON + map SVG/PNG), and
unverified items / next wet-lab checks. Mention the report JSON holds the OpenCloning
`sources` lineage for this step.

## Local OpenCloning web GUI (full interactive GUI)

The portable package includes the complete OpenCloning React frontend served by the bundled
FastAPI backend. Start it with:

```bash
python <skill_dir>/scripts/vd.py web              # default http://127.0.0.1:8000, opens browser
python <skill_dir>/scripts/vd.py web --port 8010  # choose start port (auto-advances if busy)
python <skill_dir>/scripts/vd.py web --no-browser # headless/automation
```

or double-click `启动OpenCloningWeb.bat` / launcher “打开本地 OpenCloning 网页”.

Capabilities (verified in browser): import sequences (`Submit file`, Genome region,
Oligonucleotide hybridization, Repository), then click **“Use this sequence in a new step”**
and choose Source type: **Gibson assembly**, Restriction + ligation / Golden Gate, PCR,
Ligation (sticky/blunt), Gateway, CRISPR, Homologous recombination, In vivo assembly,
In-Fusion, Cre/Lox recombination, Recombinase, Polymerase extension, Reverse complement, etc.
Also includes PRIMERS / DESCRIPTION / SEQUENCE / DATA MODEL tabs, feature annotations and
GenBank downloads.

Example GUI flow (2-fragment Gibson, verified 2026-12-28):
1. `Submit file` → import `pcr_vector.gb` (5236 bp); `Add a new sequence` → `Submit file` →
   import `pcr_insert.gb` (1669 bp).
2. On the insert sequence click `Use this sequence in a new step` → Source type =
   **Gibson assembly**.
3. `Assembly inputs`: select both sequences; `Minimal homology length` = 20; check
   `Circular assemblies only`; click **SUBMIT**.
4. The new “Gibson assembly of fragments” node shows the 6862 bp circular product; click the
   download icon to export GenBank.

Notes: pLannotate automatic annotation and experimental Assembler are disabled by default
(no offline services); Addgene/NCBI external imports need internet. This GUI is the best
choice for manual/interactive work and for OpenCloning features not exposed by the CLI.

## Ready-made UGENE Workflow Designer templates

Inside the portable app: **Workflow Designer → Samples → filter "OpenCloning"**:

1. `01_gibson_2frag.uwl` — Gibson, 2 fragments
2. `02_gibson_3frag.uwl` — Gibson, 3 fragments
3. `03_golden_gate_2frag.uwl` — Golden Gate, 2 fragments (enzyme, circular-only, site-loss preference)
4. `04_golden_gate_3frag.uwl` — Golden Gate, 3 fragments
5. `05_pcr.uwl` — PCR (template + forward/reverse primer + annealing length)
6. `06_restriction_digest.uwl` — Digest (enzymes + output folder; Dashboard shows the folder)

Use the GUI templates when the user wants to click through a wizard or save a reproducible
workflow; use `vd.py bridge` for scripted/agent-driven work. Same `oc-bridge.exe` engine.
The launcher's flow buttons open these `.uwl` wizards directly (workflow output directory is
set automatically to `<portable>\workflow_output`).

## Composition with other skills & MCP

- **plasmid-map**: `vd.py map` calls its `draw_plasmid_map.py`; use it for Geneious-style SVG/PNG
  maps. Canonical renderer source lives in the project repo `skill/plasmid-map/scripts/`.
- **ugene-cli**: for headless UGENE tasks (convert-seq, etc.) when no UGENE GUI is open. Never
  run concurrently with `ugeneui.exe`.
- **MCP (optional, bundled, experimental)**: start `启动OpenCloningMCP.bat` (keep window open)
  → endpoint `http://localhost:8002/mcp`. Register in ZCode (`配置ZCode-MCP.bat`) or VS Code
  (`配置VSCode-MCP.bat`, or `code --add-mcp` / `.vscode/mcp.json`); Claude Code:
  `claude mcp add --transport http -s user opencloning http://localhost:8002/mcp`.
  It exposes ~30+ tools for conversational multi-step cloning strategies, primer design,
  Gateway, CRISPR HDR, annotations and strategy JSON export. It is the upstream
  proof-of-concept `opencloning-mcp 0.1.0` (experimental, interface may change); CLI/skill does
  not depend on it. Use CLI first for simple one-shot Gibson/Golden Gate/PCR/digest; use MCP or
  the local web GUI when the user needs capabilities not in the CLI.

## Error handling

| Bridge error (stderr JSON / exit code) | What to do |
|---|---|
| `No assembly with at least N bps of homology was found` / `No circular assembly ...` | Lower `--min-homology`, check fragments truly share terminal homology (use `info`, inspect ends), or allow linear |
| `No ligations were found` / `Too many possible paths` | Check enzyme compatibility/ends; prefer Golden Gate (`restriction-ligation`) with original fragments; try `--allow-partial-overlap`/`--blunt` only when intended |
| `These enzymes do not cut: ...` | Verify site names and that the enzyme cuts the input; check topology |
| `No pair of annealing primers was found` | Lower `--min-annealing` toward the primer's matching length (default 14); check primer orientation (reverse primer is the reverse complement of the 3' end of the target region) |
| `Could not determine molecule_type ...` | Should not occur (bridge normalizes UGENE-style LOCUS lines); report the offending file if it does |
| Tool not found in palette / `%UCUST_OPENCLONING_BRIDGE%` unresolved | Rebuild package: `runtime\python\python.exe scripts\build_portable.py --force` |
| Local web app not found / port busy | Run `vd.py web --port 8010`; ensure `UGENE\opencloning\web\opencloning_web.py` and `frontend\index.html` exist; stop the process holding the port |

## Known limits in CLI v0.1 (updated 2026-12-28)

The `oc-bridge.exe` CLI/`vd.py bridge` currently covers: `doctor`, `info`, `digest`,
`gibson`, `restriction-ligation`, `ligation`, `pcr`, plus `map`, `templates`, `examples`, and
`web` (start GUI). Not yet exposed in the CLI: primer design (`primer_design/*`), Gateway,
homologous recombination / In-Fusion / In-vivo assembly, CRISPR HDR, feature annotation
helpers, and multi-step strategy JSON export. Those operations are available in the **local
OpenCloning web GUI** (and partly through the bundled **OpenCloning MCP** server); the CLI
scope is covered by 6 UGENE wizard templates for Gibson (2/3), Golden Gate (2/3), PCR and
digest.
