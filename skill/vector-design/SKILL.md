---
name: vector-design
description: >
  Design and build plasmid/vector constructs (vector design / plasmid construction / cloning strategy) with the
  portable UGENE 53.1 + OpenCloning 3.5.0 package. Use when the user asks to design a
  vector or construct, plan a cloning strategy, simulate Gibson / Golden Gate /
  restriction-ligation / PCR / restriction digest, inspect or verify GenBank vectors,
  render plasmid maps, or open the bundled OpenCloning web GUI / MCP integration.
  Works offline via the bundled oc-bridge.exe, local OpenCloning web app and UGENE Circular View
  map renderer (Geneious palette; headless plasmid-map fallback).
license: MIT (skill text); bundled tools keep their own licenses
metadata:
  skill-author: created for the ugene-opencloning project, 2026-12-25; updated 2026-12-28
---

# Vector Design (UGENE portable + OpenCloning)

## What this skill covers

The user's portable package combines **UGENE 53.1** (sequence viewer / analysis / Workflow
Designer) with **OpenCloning 3.5.0** (in-silico cloning). It provides:

- **CLI bridge** (`oc-bridge.exe` / `vd.py bridge`): Gibson, Golden Gate /
  restriction-ligation, In-Fusion, In-vivo assembly, homologous recombination, Gateway BP/LR,
  CRISPR HDR, Cre/Lox recombination, ligation, PCR, digests, cloning primer design, plus
  info/map/report — offline, scriptable.
- **Local OpenCloning web GUI** (`vd.py web` / `启动OpenCloningWeb.bat`): full interactive
  OpenCloning interface — import sequences, Gibson, Golden Gate, PCR, restriction-ligation,
  Gateway, CRISPR, homologous recombination, In-Fusion, In-vivo assembly, ligation,
  primer tools, annotations, strategy tree and GenBank download.
- **UGENE Workflow Designer wizards**: 10 predefined click-through GUI workflows (Gibson 2/3,
  Golden Gate 2/3, PCR, restriction digest, In-Fusion 2, homologous recombination, Gateway BP/LR,
  CRISPR HDR).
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
`info FILE`, `map FILE [-o OUT] [--renderer ugene|plasmid-map]`, `web [--port N] [--no-browser]`,
`templates`, `examples`. **`map` defaults to the UGENE Circular View renderer** (Geneious
palette, uses the bundled UGENE GUI); if UGENE cannot run (linear input, non-Windows/headless)
it automatically falls back to the headless `plasmid-map` renderer unless `--no-fallback`.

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
python <skill_dir>/scripts/vd.py map  path/to/vector.gb -o vector_design_out/input_map.png
```

Record: name, length, circular/linear, features near junctions, relevant enzyme sites.

### 3. Choose a method

| Situation | Recommended path | Command (via `vd.py bridge ...`) / template |
|---|---|---|
| 2–3 fragments with 30–40 bp terminal homology | Gibson | `gibson --input A --input B [--input C] --min-homology 40 --circular-only true --name NAME --output out.gb --report out_report.json` / templates 01, 02 |
| Type IIS (BsaI etc.) domesticated parts, standardized assembly | Golden Gate | `restriction-ligation --input ... --enzymes BsaI --circular-only true --sort-by-recognition-sites true --name NAME --output out.gb` / templates 03, 04 |
| Amplify/verify with a primer pair (tails allowed) | PCR | `pcr --template T.gb --forward SEQ --reverse SEQ --min-annealing 14 --name NAME --output out.gb` / template 05 |
| 2 fragments with 15–20 bp terminal homology (In-Fusion) | In-Fusion | `in-fusion --input A --input B --min-homology 15 --circular-only true --name NAME --output out.gb` / template 07 |
| In-vivo assembly (yeast/bacteria, Gibson-like) | In-vivo assembly | `in-vivo --input A --input B --min-homology 40 --circular-only true --name NAME --output out.gb` |
| Insert donor into linear/circular template by homology arms | Homologous recombination | `homologous-recombination --input TEMPLATE.gb --input INSERT.gb --min-homology 40 --name NAME --output out.gb` / template 08 |
| Gateway BP or LR reaction (att sites) | Gateway | `gateway --input A.gb --input B.gb --reaction-type BP --out-dir DIR` (or `--reaction-type LR`) / template 09 |
| CRISPR homology-directed repair | CRISPR HDR | `crispr --input TEMPLATE.gb --input DONOR.gb --guide GUIDE_SEQ --min-homology 40 --name NAME --output out.gb` / template 10 |
| Cre/Lox recombination | Cre-Lox | `cre-lox --input A.gb [--input B.gb] --out-dir DIR` |
| Site analysis / fragment sizes | Digest | `digest --input V.gb --enzymes EcoRI,BamHI --out-dir DIR` → `<name>_digest_1.gb...` / template 06 |
| Cloning primers (restriction tails / Gibson / HR) | Primer design (CLI) | `primers --mode simple-pair --template T.gb --region 4..24 --left-enzyme EcoRI --right-enzyme BamHI ...`; `primers --mode gibson --template PART.gb@1..N ...`; `primers --mode homologous-recombination --template T.gb --region 5..44 --target TARGET.gb --target-region 4..5 ...` |
| Interactive manual design / arbitrary OpenCloning operations | Local OpenCloning web GUI | `python vd.py web [--port 8000]` or `启动OpenCloningWeb.bat` / launcher “Open local OpenCloning web page”; browser `http://127.0.0.1:8000/` |
| Conversational multi-step strategy / annotations / strategy JSON | OpenCloning MCP (optional) | Start `启动OpenCloningMCP.bat` → `http://localhost:8002/mcp`; register in ZCode/VS Code/Claude; experimental |

Example (2-fragment Gibson):

```bash
python <skill_dir>/scripts/vd.py bridge gibson \
  --input vector_design_out/backbone.gb --input vector_design_out/insert.gb \
  --min-homology 40 --circular-only true \
  --name pMyConstruct --output vector_design_out/pMyConstruct.gb \
  --report vector_design_out/pMyConstruct_report.json
```

Output JSON on stdout lists products (`file`, `name`, `length`, `circular`) and `ok`.

### Primer design (CLI)

Print the designed primers as JSON (optionally `--output primers.json`):

```bash
# Restriction cloning primers (left/right enzyme sites optional)
python <skill_dir>/scripts/vd.py bridge primers --mode simple-pair \
  --template T.gb --region 4..24 --left-enzyme EcoRI --right-enzyme BamHI \
  --min-hybridization 18 --target-tm 58 --filler-bases GC

# Gibson primers for one or more parts (FILE, FILE@START..END, or FILE@START..END!r for reverse)
python <skill_dir>/scripts/vd.py bridge primers --mode gibson \
  --template part1.gb@1..60 --template part2.gb@1..60 --homology-length 40 \
  --min-hybridization 20 --target-tm 60 --circular true

# Homologous recombination primers (insert into target)
python <skill_dir>/scripts/vd.py bridge primers --mode homologous-recombination \
  --template insert.gb --region 5..44 --target genome.gb --target-region 1000..2000 \
  --homology-length 40 --min-hybridization 20 --target-tm 60
```

Positions use OpenCloning's 1-based inclusive format `START..END`; add `--spacer SEQ`
to prepend spacer bases where the API supports them. Primer design returns sequences/names,
not a GenBank product; verify designed primers by running `pcr` / assembly as needed.

### 4. Validate the result

```bash
python <skill_dir>/scripts/vd.py info vector_design_out/pMyConstruct.gb
python <skill_dir>/scripts/vd.py map  vector_design_out/pMyConstruct.gb -o vector_design_out/pMyConstruct_map.png
```

Check: expected topology and length, presence/order of features (note: synthetic fragments
without features produce empty feature lists; that is expected), Golden Gate product lost the
enzyme recognition sites, PCR product contains both primer tails.

Map rendering options (UGENE default):
```bash
python <skill_dir>/scripts/vd.py map plasmid.gb -o map.png --rotation 315 --label-font 15 --ruler-font 16 --title-font 20 --label-position Outside --scale 2
# vector outputs also work: -o map.svg / -o map.pdf (no cropping)
# force the old headless renderer (restriction-site chips): --renderer plasmid-map
```
`--rotation DEG` (0–360) rotates the circular view to avoid label collisions; `--scale 2`
exports at 2× the on-screen widget size and PNGs are auto-cropped to the drawing.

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

or double-click `启动OpenCloningWeb.bat` / launcher “Open local OpenCloning web page”.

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
7. `07_in_fusion_2frag.uwl` — In-Fusion assembly, 2 fragments (default 15 bp homology)
8. `08_homologous_recombination.uwl` — Homologous recombination (template + insert/donor)
9. `09_gateway.uwl` — Gateway BP/LR (two substrates; reaction type, filters, product name)
10. `10_crispr_hdr.uwl` — CRISPR homology-directed repair (template + donor + guide RNA)

Use the GUI templates when the user wants to click through a wizard or save a reproducible
workflow; use `vd.py bridge` for scripted/agent-driven work. Same `oc-bridge.exe` engine.
The launcher's flow buttons open all 10 `.uwl` wizards directly (workflow output directory is
set automatically to `<portable>\workflow_output`).

## Composition with other skills & MCP

- **plasmid-map**: canonical renderer source lives in the repo `skill/plasmid-map/scripts/`.
  `vd.py map` defaults to its `render_ugene_map.py` (UGENE Circular View, Geneious palette, PNG/
  SVG/PDF). `draw_plasmid_map.py` remains the headless fallback with no GUI dependency (and
  restriction-site chips) selectable with `--renderer plasmid-map` or automatically on failure.
  OpenCloning's own Circular Map tab uses the same Geneious palette via its bundled frontend
  `geneious-theme.js` (window.tg_featureTypeOverrides), but OpenCloning does not provide a
  built-in image/SVG export for maps — use UGENE (`vd.py map`) for final map files.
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

The `oc-bridge.exe` CLI/`vd.py bridge` covers: `doctor`, `info`, `digest`, `gibson`,
`restriction-ligation`, `in-fusion`, `in-vivo`, `homologous-recombination`, `gateway` (BP/LR),
`crispr` (HDR), `cre-lox`, `ligation`, `pcr`, `primers` (simple-pair / gibson /
homologous-recombination), plus `map`, `templates`, `examples`, and `web` (start GUI).

Still not exposed as dedicated CLI commands (available in the local OpenCloning web GUI, and
partly through the bundled MCP server): Overlap extension PCR ligation, Recombinase (e.g.
Bxb1/phiC31) reactions, batch cloning/domestication, CRISPR NHEJ, pLannotate annotation,
direct NCBI/Addgene import and cloning-strategy JSON export/import. For these, use the local
OpenCloning web GUI or MCP. The UGENE wizard templates cover Gibson (2/3), Golden Gate (2/3),
PCR, digest, In-Fusion (2), homologous recombination, Gateway BP/LR and CRISPR HDR.
