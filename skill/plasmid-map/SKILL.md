---
name: plasmid-map
description: >
  Render circular plasmid/vector maps (载体图) from GenBank files. Default renderer
  uses the bundled UGENE 53.1 Circular View with the Geneious Prime color palette
  and exports PNG/SVG/PDF via UGENE's "Save circular view as image". A headless
  Geneious-style fallback renderer (draw_plasmid_map.py, with restriction-site
  chips) is available when UGENE/GUI cannot be used. Use whenever the user asks
  to draw, render or export a plasmid/vector map or visualize GenBank annotations.
license: GPL-2 (UGENE project scripts); skill text free to reuse
metadata:
  skill-author: compiled from the ugene-geneious-compat project, 2026-12-11; updated 2026-12-28
---

# Plasmid Map Renderer (UGENE Circular View default; Geneious palette)

## Default: UGENE Circular View (recommended)

`render_ugene_map.py` opens the bundled **UGENE 53.1** with the GenBank file, configures
Circular View settings (label position/fonts, rotation), triggers
**Save circular view as image...**, and crops the exported image to its drawing bounds.
Feature colors come from the portable `UGENE.ini` Geneious palette (CDS yellow,
promoter yellow-green, RBS blue, terminator orange, etc.).

```bash
python <skill_dir>/scripts/render_ugene_map.py input.gb -o out.png
# or via the vector-design wrapper (default renderer = UGENE):
python <vector-design-skill>/scripts/vd.py map input.gb -o out.png
```

Requirements: Windows, PowerShell 5.1 (UIAutomation), bundled portable UGENE
(`UGENE/ugeneui.exe`), and a **circular** GenBank input. The script launches UGENE,
exports, and closes that UGENE process afterwards (unless `--keep-open`).

| Option | Meaning |
|---|---|
| `-o, --out FILE` | output file (default `<input>_ugene_map.png`); extension `.png/.svg/.pdf/.jpg/.bmp/.tiff/.ps` selects format |
| `--rotation DEG` | Circular View rotation 0–360 (default 0; e.g. 315 to spread labels on a 6.8 kb plasmid) |
| `--label-font N` | annotation label font size 7–24 (default 15) |
| `--ruler-font N` | ruler tick label font size 7–24 (default 16) |
| `--title-font N` | center title font size 7–48 (default 20) |
| `--label-position MODE` | `Outside` (default), `Inside`, `Inside/Outside`, `None` |
| `--scale N` | export scale vs on-screen widget (default 2 → high-res) |
| `--width N`, `--height N` | explicit export pixel dimensions (override scale) |
| `--no-crop` | keep white margins (PNG/JPG/BMP/TIFF default is auto-crop) |
| `--keep-open` | keep UGENE open after export |
| `--no-maximize` | do not maximize UGENE before rendering |

Notes:
- UGENE's circular view only appears for circular DNA; a linear GenBank should use the
  fallback renderer or be circularized first.
- If the rotation places tiny features at 3 o'clock, their labels may be omitted by
  UGENE's label-position grid; adjust `--rotation` (e.g. 315° worked for pET28a–St4CL1).
- SVG/PDF are exported as vector images on UGENE's viewport canvas (not auto-cropped).

## Headless fallback: draw_plasmid_map.py

When UGENE cannot run (linear input, no GUI/Windows, batch/headless), use
`draw_plasmid_map.py`. It writes a Geneious-style SVG from stdlib Python and optionally
a PNG preview via headless Edge/Chrome:

```bash
python <skill_dir>/scripts/draw_plasmid_map.py input.gb [-o out.svg] [options]
```

| Option | Meaning |
|---|---|
| `-o, --out FILE.svg` | output path (default `<input>_map.svg`; PNG next to it) |
| `--enzymes LIST\|FILE` | comma-separated names or a txt file, one enzyme per line |
| `--max-cuts N` | hide enzymes cutting more than N times (default 6) |
| `--coords` | append `(start..end)` to feature labels |
| `--no-png` | skip PNG preview |

Features: thin dark-blue backbone; chunky rounded feature blocks with direction
arrowheads; **Geneious Prime colors** (`apply_geneious_theme.py` mapping); restriction
sites as `Name (position)` chips inside the ring (31 common enzymes, default 26); labels
outside with leader lines; center name/length/topology. Zero third-party Python deps.

## OpenCloning palette

The local OpenCloning web app's **Circular Map** tab and node previews use the same
Geneious palette via the bundled `geneious-theme.js` override
(`window.tg_featureTypeOverrides`, derived from `apply_geneious_theme.py`). OpenCloning
can display circular maps and feature colors, but the upstream 3.5.0 UI has no direct
PNG/SVG map export — use UGENE (`render_ugene_map.py` / `vd.py map`) for final map files.

## Canonical source

Maintained in the UGENE×OpenCloning project repo:
`skill/plasmid-map/scripts/render_ugene_map.py`, `render_ugene_map.ps1`,
`draw_plasmid_map.py`, `apply_geneious_theme.py` (bundled into the portable package at
`UGENE/opencloning/skill/plasmid-map/scripts/`). Update source and package together.
