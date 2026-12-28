#!/usr/bin/env python3
"""End-to-end tests for the UGENE x OpenCloning Linux portable package.

Run with the bundled Linux Python runtime:
    dist/UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64/UGENE/opencloning/runtime/python/bin/python3 tests/e2e_linux_test.py

Covers:
  1. oc-bridge CLI: doctor / info / digest / gibson(2,3) / restriction-ligation(2,3) / ligation / pcr
     + In-Fusion / HR / Gateway / CRISPR + primers + errors
  2. External-tool .etc command lines -> bridge -> output files (the exact commands UGENE runs)
  3. Workflow templates: generator reproducibility, actor/attribute/wizard consistency
  4. Linux portable package integrity: required files, executable bits, configs, ini, launcher, scripts
  5. Bundled runtime: relocation-safe doctor/vd.py, no editable installs
  6. Local OpenCloning web app + MCP server
  7. UGENE Linux CLI headless check (ugenecl convert-seq with a temp copy of UGENE.ini)
  8. Release tar.gz integrity
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import socket
import stat
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST_NAME = "UGENE-53.1-OpenCloning-Geneious-Portable-v1.0.0-linux-x86_64"
DIST = ROOT / "dist" / DIST_NAME
TAR_PATH = ROOT / "dist" / f"{DIST_NAME}.tar.gz"
FIXTURES = ROOT / "tests" / "fixtures"

DIST_BRIDGE = DIST / "UGENE" / "opencloning" / "bridge" / "oc-bridge"
DIST_PY = DIST / "UGENE" / "opencloning" / "runtime" / "python" / "bin" / "python3"
DIST_SP = DIST / "UGENE" / "opencloning" / "runtime" / "python" / "lib" / "python3.12" / "site-packages"
DIST_VD = DIST / "UGENE" / "opencloning" / "skill" / "vector-design" / "scripts" / "vd.py"
DIST_LAUNCHER = DIST / "UGENE" / "opencloning" / "launcher" / "Launcher.py"


def _pick_bridge() -> Path:
    if (ROOT / "runtime" / "python" / "bin" / "python3").is_file():
        return ROOT / "bridge" / "oc-bridge"
    if DIST_BRIDGE.is_file():
        return DIST_BRIDGE
    return ROOT / "bridge" / "oc-bridge"


BRIDGE = _pick_bridge()

# Make sure OpenCloning can be imported even before the dist exists.
for _sp in (DIST_SP, ROOT / "build" / "linux" / "python" / "lib" / "python3.12" / "site-packages"):
    if _sp.is_dir():
        sys.path.insert(0, str(_sp))
        break

from opencloning.dna_functions import format_sequence_genbank  # noqa: E402
from pydna.dseqrecord import Dseqrecord  # noqa: E402

RESULTS: list[tuple[str, bool, str]] = []


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------
def write_gb(ds, name: str, path: Path) -> None:
    tfs = format_sequence_genbank(ds, name)
    path.write_text(tfs.file_content, encoding="utf-8")


def section(title: str) -> None:
    print(f"\n=== {title} ===")


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, bool(cond), detail))
    mark = "PASS" if cond else "FAIL"
    print(f"[{mark}] {name}" + (f" -- {detail}" if detail and not cond else ""))


def run_bridge(*args, exe: Path = BRIDGE) -> tuple[int, dict | None, dict | None, str]:
    proc = subprocess.run(
        [str(exe), *[str(a) for a in args]],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=180,
    )
    out = None
    err = None
    if proc.stdout.strip():
        try:
            out = json.loads(proc.stdout)
        except json.JSONDecodeError:
            out = {"_raw": proc.stdout}
    if proc.stderr.strip():
        try:
            err = json.loads(proc.stderr.strip().splitlines()[-1])
        except json.JSONDecodeError:
            err = {"_raw": proc.stderr}
    return proc.returncode, out, err, proc.stderr


def block_after(text: str, marker: str) -> str:
    i = text.find(marker)
    if i < 0:
        return ""
    j = text.find("{", i + len(marker))
    if j < 0:
        return ""
    depth = 0
    for k in range(j, len(text)):
        if text[k] == "{":
            depth += 1
        elif text[k] == "}":
            depth -= 1
            if depth == 0:
                return text[j + 1:k]
    return ""


def parse_etc(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    attrs_block = block_after(text, ".attributes")
    inputs_block = block_after(text, ".inputs")
    outputs_block = block_after(text, ".outputs")
    attrs = set(re.findall(r"^\s{8}([A-Za-z0-9_-]+)\s*\{", attrs_block, re.M))
    inputs = set(re.findall(r"^\s{8}([A-Za-z0-9_-]+)\s*\{", inputs_block, re.M))
    outputs = set(re.findall(r"^\s{8}([A-Za-z0-9_-]+)\s*\{", outputs_block, re.M))
    cmd = re.search(r'cmdline:\s*"([^"]+)"', text)
    cmdline = cmd.group(1) if cmd else ""
    return {"text": text, "attrs": attrs, "inputs": inputs, "outputs": outputs, "cmdline": cmdline}


def expand_etc_cmdline(cmdline: str, values: dict[str, str], bridge_exe: Path) -> list[str]:
    cmd = cmdline.replace("%UCUST_OPENCLONING_BRIDGE%", str(bridge_exe))
    args: list[str] = []
    for tok in cmd.split():
        if tok.startswith("$"):
            key = tok[1:]
            if key not in values:
                raise KeyError(f"unresolved {tok}")
            args.append(values[key])
        else:
            args.append(tok)
    return args


def load_generator():
    spec = importlib.util.spec_from_file_location("oc_generate_workflows", ROOT / "scripts" / "generate_workflows.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def annotation_color_count(text: str) -> int:
    m = re.search(r"\[annotation_settings\]\n(.*?)(?=\n\[|\Z)", text, re.S)
    return len([ln for ln in m.group(1).splitlines() if "=" in ln]) if m else 0


def build_fixtures(tmp: Path) -> dict:
    files = {}
    files["frag1"] = FIXTURES / "frag1.gb"
    files["frag2"] = FIXTURES / "frag2.gb"
    x = "ATGCGTACGTTAGCTAGCTAGCTACGATCGATCGTAGCTA"
    y = "TTGACCGGTTAACGATCGATCGGCTAGCTAGCATCGATCA"
    z = "GCTACGATCGTAGCTAGCTAACGTTGGCTAGCTAGCATCG"
    a, b, c = "AAAAAAAAAA", "CCCCCCCCCC", "GGGGGGGGGG"
    g3 = [x + a + y, y + b + z, z + c + x]
    files["g3"] = []
    for i, seq in enumerate(g3, 1):
        p = tmp / f"g3_{i}.gb"
        write_gb(Dseqrecord(seq), f"g3_{i}", p)
        files["g3"].append(p)
    gg2 = [
        "AAggtctcaACGTagagtcacacaggactactaCGTAagagaccAA",
        "AAggtctcaCGTAagagtcacacaggactactaACGTagagaccAA",
    ]
    files["gg2"] = []
    for i, seq in enumerate(gg2, 1):
        p = tmp / f"gg2_{i}.gb"
        write_gb(Dseqrecord(seq, circular=True), f"gg2_{i}", p)
        files["gg2"].append(p)
    gg3 = [
        "GGTCTCAattaAAAAAttaaAGAGACC",
        "GGTCTCAttaaCCCCCatatAGAGACC",
        "GGTCTCAatatGGGGGattaAGAGACC",
    ]
    files["gg3"] = []
    for i, seq in enumerate(gg3, 1):
        p = tmp / f"gg3_{i}.gb"
        write_gb(Dseqrecord(seq), f"gg3_{i}", p)
        files["gg3"].append(p)
    for i, seq in enumerate(["ATCGATCG", "GCTAGCTA"], 1):
        p = tmp / f"lig_{i}.gb"
        write_gb(Dseqrecord(seq), f"lig_{i}", p)
        files[f"lig{i}"] = p
    files["pcr_template"] = FIXTURES / "pcr_template.gb"
    files["demo_vector"] = FIXTURES / "demo_vector.gb"
    return files


# ---------------------------------------------------------------------------
# 1. bridge CLI
# ---------------------------------------------------------------------------
def test_bridge(tmp: Path, fx: dict) -> None:
    section("bridge CLI")
    rc, out, err, _ = run_bridge("doctor")
    check("bridge doctor", rc == 0 and out and out.get("opencloning") == "3.5.0" and out.get("bundled") is True, str(out or err))

    rc, out, err, _ = run_bridge("info", fx["frag1"])
    check("bridge info frag1", rc == 0 and out and out.get("length") == 110 and out.get("circular") is False, str(out or err))

    dig_dir = tmp / "digest_out"
    rc, out, err, _ = run_bridge("digest", "--input", fx["demo_vector"], "--enzymes", "EcoRI,BamHI", "--out-dir", dig_dir)
    sizes = sorted(p["length"] for p in (out or {}).get("products", []))
    names = sorted(p.name for p in dig_dir.glob("*.gb")) if dig_dir.is_dir() else []
    check("bridge digest EcoRI,BamHI", rc == 0 and out and out.get("ok") and sizes == [30, 51] and len(names) == 2, f"{sizes} {names} {err}")

    dig1 = tmp / "digest1_out"
    rc, out, err, _ = run_bridge("digest", "--input", fx["demo_vector"], "--enzymes", "EcoRI", "--out-dir", dig1)
    sizes = [p["length"] for p in (out or {}).get("products", [])]
    check("bridge digest EcoRI", rc == 0 and out and out.get("ok") and sizes == [77], f"{sizes} {err}")

    g2 = tmp / "gibson2.gb"
    rc, out, err, _ = run_bridge(
        "gibson", "--input", fx["frag1"], "--input", fx["frag2"],
        "--min-homology", "40", "--circular-only", "true", "--name", "Gibson_2", "--output", g2,
    )
    prods = (out or {}).get("products", [])
    check(
        "bridge gibson 2 fragments",
        rc == 0 and out and out.get("ok") and len(prods) == 1 and prods[0]["length"] == 140
        and prods[0]["circular"] is True and prods[0]["name"] == "Gibson_2" and g2.is_file(),
        str(out or err),
    )

    g3 = tmp / "gibson3.gb"
    rc, out, err, _ = run_bridge(
        "gibson", "--input", fx["g3"][0], "--input", fx["g3"][1], "--input", fx["g3"][2],
        "--min-homology", "40", "--circular-only", "true", "--name", "Gibson_3", "--output", g3,
    )
    prods = (out or {}).get("products", [])
    check(
        "bridge gibson 3 fragments",
        rc == 0 and out and out.get("ok") and len(prods) == 1 and prods[0]["length"] == 150 and prods[0]["circular"] is True,
        str(out or err),
    )

    gg2 = tmp / "gg2.gb"
    rc, out, err, _ = run_bridge(
        "restriction-ligation", "--input", fx["gg2"][0], "--input", fx["gg2"][1],
        "--enzymes", "BsaI", "--circular-only", "true", "--sort-by-recognition-sites", "true",
        "--name", "GG2", "--output", gg2,
    )
    prods = (out or {}).get("products", [])
    check(
        "bridge golden gate 2 fragments",
        rc == 0 and out and out.get("ok") and len(prods) >= 1 and all(p["circular"] for p in prods) and gg2.is_file(),
        str(out or err),
    )

    gg3 = tmp / "gg3.gb"
    rc, out, err, _ = run_bridge(
        "restriction-ligation", "--input", fx["gg3"][0], "--input", fx["gg3"][1], "--input", fx["gg3"][2],
        "--enzymes", "BsaI", "--circular-only", "true", "--sort-by-recognition-sites", "true",
        "--name", "GG3", "--output", gg3,
    )
    prods = (out or {}).get("products", [])
    check(
        "bridge golden gate 3 fragments",
        rc == 0 and out and out.get("ok") and len(prods) == 1 and prods[0]["length"] == 27 and prods[0]["circular"] is True,
        str(out or err),
    )

    pcr = tmp / "pcr.gb"
    rc, out, err, _ = run_bridge(
        "pcr", "--template", fx["pcr_template"], "--forward", "ACGTACGT", "--reverse", "GCGCGCGC",
        "--min-annealing", "8", "--name", "PCR_product", "--output", pcr,
    )
    prods = (out or {}).get("products", [])
    check(
        "bridge pcr",
        rc == 0 and out and out.get("ok") and len(prods) == 1 and prods[0]["length"] == 22 and prods[0]["name"] == "PCR_product",
        str(out or err),
    )

    lig = tmp / "lig.gb"
    rc, out, err, _ = run_bridge("ligation", "--input", fx["lig1"], "--input", fx["lig2"], "--blunt", "true", "--output", lig)
    prods = (out or {}).get("products", [])
    check(
        "bridge ligation blunt",
        rc == 0 and out and out.get("ok") and len(prods) == 2 and all(p["length"] == 16 for p in prods),
        str(out or err),
    )

    rc, out, err, _ = run_bridge("info", tmp / "does_not_exist.gb")
    check("bridge error: missing input", rc != 0 and err and err.get("ok") is False and "not found" in err.get("error", ""), str(err))

    rc, out, err, _ = run_bridge("digest", "--input", fx["demo_vector"], "--enzymes", "NotAnEnzyme", "--out-dir", tmp / "bad")
    check("bridge error: invalid enzyme", rc != 0 and err and err.get("ok") is False and "NotAnEnzyme" in err.get("error", ""), str(err))

    rc, out, err, _ = run_bridge(
        "pcr", "--template", fx["pcr_template"], "--forward", "AAAAAAAA", "--reverse", "CCCCCCCC",
        "--min-annealing", "8", "--output", tmp / "badpcr.gb",
    )
    check("bridge error: no primer binding", rc != 0 and err and err.get("ok") is False, str(err))


def test_extended_bridge(tmp: Path, fx: dict) -> None:
    section("extended bridge workflows (In-Fusion / HR / Gateway / CRISPR / primers)")
    rc, out, err, _ = run_bridge(
        "in-fusion", "--input", fx["frag1"], "--input", fx["frag2"], "--min-homology", "15",
        "--circular-only", "true", "--name", "Ext_InFusion", "--output", tmp / "ext_infusion.gb",
    )
    prods = (out or {}).get("products", [])
    check("bridge in-fusion", rc == 0 and out and out.get("ok") and len(prods) == 1 and prods[0]["length"] == 140 and prods[0]["circular"], str(out or err))

    hr_t = tmp / "hr_template.gb"; write_gb(Dseqrecord("TTTTacgatAAtgctccCCCC"), "hr_template", hr_t)
    hr_i = tmp / "hr_insert.gb"; write_gb(Dseqrecord("acgatCCCtgctcc"), "hr_insert", hr_i)
    rc, out, err, _ = run_bridge(
        "homologous-recombination", "--input", hr_t, "--input", hr_i, "--min-homology", "5",
        "--name", "Ext_HR", "--output", tmp / "ext_hr.gb",
    )
    prods = (out or {}).get("products", [])
    check("bridge homologous-recombination", rc == 0 and out and out.get("ok") and len(prods) == 1 and prods[0]["length"] == 22, str(out or err))

    attB1 = "ACAACTTTGTACAAAAAAGCAGAAG"
    attP1 = (
        "AAAATAATGATTTTATTTGACTGATAGTGACCTGTTCGTTGCAACAAATTGATGAGCAATGCTTTTTTATAATGCCAACTTTGTACAAAAAAGCTGAACGAGAAG"
        "CGTAAAATGATATAAATATCAATATATTAAATTAGATTTTGCATAAAAAACAGACTACATAATACTGTAAAACACAACATATCCAGTCACTATGAATCAACTACTTAGATGGTATTAGTGACCTGTA"
    )
    gw1 = tmp / "gw_attB1.gb"; write_gb(Dseqrecord("aaa" + attB1 + "ccc"), "gw_attB1", gw1)
    gw2 = tmp / "gw_attP1.gb"; write_gb(Dseqrecord("aaa" + attP1 + "ccc"), "gw_attP1", gw2)
    rc, out, err, _ = run_bridge("gateway", "--input", gw1, "--input", gw2, "--reaction-type", "BP", "--out-dir", tmp / "gw_out")
    prods = (out or {}).get("products", [])
    check("bridge gateway BP", rc == 0 and out and out.get("ok") and len(prods) == 2 and (out or {}).get("method") == "gateway_BP", str(out or err))

    cr_t = tmp / "crispr_template.gb"
    write_gb(Dseqrecord("aaccggttcaatgcaaacagtaatgatggatgacattcaaagcac"), "crispr_template", cr_t)
    cr_i = tmp / "crispr_insert.gb"
    write_gb(Dseqrecord("aaccggttAAAAAAAAAttcaaagcac"), "crispr_insert", cr_i)
    rc, out, err, _ = run_bridge(
        "crispr", "--input", cr_t, "--input", cr_i, "--guide", "ttcaatgcaaacagtaatga",
        "--min-homology", "8", "--name", "Ext_CRISPR", "--output", tmp / "ext_crispr.gb",
    )
    prods = (out or {}).get("products", [])
    check("bridge crispr HDR", rc == 0 and out and out.get("ok") and len(prods) == 1 and prods[0]["length"] == 27, str(out or err))

    pr_t = tmp / "primer_tpl.gb"; write_gb(Dseqrecord("aaaGGCTTCACCAAGTCCTTGGAACAGccc"), "primer_tpl", pr_t)
    rc, out, err, _ = run_bridge(
        "primers", "--mode", "simple-pair", "--template", pr_t, "--region", "4..24",
        "--left-enzyme", "EcoRI", "--right-enzyme", "BamHI", "--filler-bases", "GC",
        "--min-hybridization", "7", "--target-tm", "30",
    )
    primers = (out or {}).get("primers", [])
    check(
        "bridge primers simple-pair",
        rc == 0 and out and out.get("ok") and len(primers) == 2
        and primers[0]["sequence"].startswith("GCGAATTC") and primers[1]["sequence"].startswith("GCGGATCC"),
        str(out or err),
    )


# ---------------------------------------------------------------------------
# 2. external tool .etc cmdlines
# ---------------------------------------------------------------------------
def test_etc_e2e(tmp: Path, fx: dict) -> None:
    section("external tool .etc end-to-end")
    etc_dir = ROOT / "config" / "ExternalToolConfig"
    configs = {p.stem: parse_etc(p) for p in sorted(etc_dir.glob("*.etc"))}
    check("external tool .etc configs", set(configs) == {
        "oc_gibson", "oc_gibson3", "oc_golden_gate", "oc_golden_gate3", "oc_pcr", "oc_digest",
        "oc_infusion", "oc_hr", "oc_gateway", "oc_crispr",
    }, str(sorted(configs)))

    for name, cfg in configs.items():
        vars_used = set(re.findall(r"\$([A-Za-z0-9_-]+)", cfg["cmdline"]))
        unknown = vars_used - cfg["attrs"] - cfg["inputs"] - cfg["outputs"]
        check(f".etc {name} cmdline vars declared", cfg["cmdline"] and not unknown, f"unknown={unknown}")

    def run_etc(name: str, values: dict[str, str]):
        argv = expand_etc_cmdline(configs[name]["cmdline"], values, BRIDGE)
        proc = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
        out = json.loads(proc.stdout) if proc.stdout.strip() else None
        err = json.loads(proc.stderr.strip().splitlines()[-1]) if proc.stderr.strip() else None
        return proc.returncode, out, err, proc.stderr

    rc, out, err, _ = run_etc("oc_gibson", {
        "in1": str(fx["frag1"]), "in2": str(fx["frag2"]), "out": str(tmp / "etc_gibson.gb"),
        "min-homology": "40", "circular-only": "true", "product-name": "ETC_Gibson",
    })
    check(".etc oc_gibson cmdline runs", rc == 0 and out and out.get("ok") and (out["products"][0]["length"] == 140), str(out or err))

    rc, out, err, _ = run_etc("oc_gibson3", {
        "in1": str(fx["g3"][0]), "in2": str(fx["g3"][1]), "in3": str(fx["g3"][2]), "out": str(tmp / "etc_gibson3.gb"),
        "min-homology": "40", "circular-only": "true", "product-name": "ETC_Gibson3",
    })
    check(".etc oc_gibson3 cmdline runs", rc == 0 and out and out.get("ok") and (out["products"][0]["length"] == 150), str(out or err))

    rc, out, err, _ = run_etc("oc_golden_gate", {
        "in1": str(fx["gg2"][0]), "in2": str(fx["gg2"][1]), "enzymes": "BsaI",
        "circular-only": "true", "sort-by-recognition-sites": "true", "product-name": "ETC_GG2",
        "out": str(tmp / "etc_gg2.gb"),
    })
    check(".etc oc_golden_gate cmdline runs", rc == 0 and out and out.get("ok") and len(out.get("products", [])) >= 1, str(out or err))

    rc, out, err, _ = run_etc("oc_golden_gate3", {
        "in1": str(fx["gg3"][0]), "in2": str(fx["gg3"][1]), "in3": str(fx["gg3"][2]), "enzymes": "BsaI",
        "circular-only": "true", "sort-by-recognition-sites": "true", "product-name": "ETC_GG3",
        "out": str(tmp / "etc_gg3.gb"),
    })
    check(".etc oc_golden_gate3 cmdline runs", rc == 0 and out and out.get("ok") and out["products"][0]["length"] == 27, str(out or err))

    rc, out, err, _ = run_etc("oc_pcr", {
        "in1": str(fx["pcr_template"]), "forward": "ACGTACGT", "reverse": "GCGCGCGC",
        "min-annealing": "8", "product-name": "ETC_PCR", "out": str(tmp / "etc_pcr.gb"),
    })
    check(".etc oc_pcr cmdline runs", rc == 0 and out and out.get("ok") and out["products"][0]["length"] == 22, str(out or err))

    outdir = tmp / "etc_digest"
    rc, out, err, _ = run_etc("oc_digest", {"in1": str(fx["demo_vector"]), "enzymes": "EcoRI,BamHI", "out-dir": str(outdir)})
    check(".etc oc_digest cmdline runs", rc == 0 and out and out.get("ok") and len(list(outdir.glob("*.gb"))) == 2, str(out or err))

    rc, out, err, _ = run_etc("oc_infusion", {
        "in1": str(fx["frag1"]), "in2": str(fx["frag2"]), "min-homology": "15",
        "circular-only": "true", "product-name": "ETC_InFusion", "out": str(tmp / "etc_infusion.gb"),
    })
    check(".etc oc_infusion cmdline runs", rc == 0 and out and out.get("ok") and out["products"][0]["length"] == 140, str(out or err))

    hr_t = tmp / "etc_hr_template.gb"; write_gb(Dseqrecord("TTTTacgatAAtgctccCCCC"), "hr_template", hr_t)
    hr_i = tmp / "etc_hr_insert.gb"; write_gb(Dseqrecord("acgatCCCtgctcc"), "hr_insert", hr_i)
    rc, out, err, _ = run_etc("oc_hr", {
        "in1": str(hr_t), "in2": str(hr_i), "min-homology": "5", "product-name": "ETC_HR",
        "out": str(tmp / "etc_hr.gb"),
    })
    check(".etc oc_hr cmdline runs", rc == 0 and out and out.get("ok") and out["products"][0]["length"] == 22, str(out or err))

    attB1 = "ACAACTTTGTACAAAAAAGCAGAAG"
    attP1 = (
        "AAAATAATGATTTTATTTGACTGATAGTGACCTGTTCGTTGCAACAAATTGATGAGCAATGCTTTTTTATAATGCCAACTTTGTACAAAAAAGCTGAACGAGAAG"
        "CGTAAAATGATATAAATATCAATATATTAAATTAGATTTTGCATAAAAAACAGACTACATAATACTGTAAAACACAACATATCCAGTCACTATGAATCAACTACTTAGATGGTATTAGTGACCTGTA"
    )
    gw1 = tmp / "etc_gw_attB1.gb"; write_gb(Dseqrecord("aaa" + attB1 + "ccc"), "gw_attB1", gw1)
    gw2 = tmp / "etc_gw_attP1.gb"; write_gb(Dseqrecord("aaa" + attP1 + "ccc"), "gw_attP1", gw2)
    rc, out, err, _ = run_etc("oc_gateway", {
        "in1": str(gw1), "in2": str(gw2), "reaction-type": "BP", "circular-only": "false",
        "only-multi-site": "false", "product-name": "ETC_Gateway", "out": str(tmp / "etc_gateway.gb"),
    })
    check(".etc oc_gateway cmdline runs", rc == 0 and out and out.get("ok") and len(out.get("products", [])) >= 1, str(out or err))

    cr_t = tmp / "etc_crispr_template.gb"
    write_gb(Dseqrecord("aaccggttcaatgcaaacagtaatgatggatgacattcaaagcac"), "crispr_template", cr_t)
    cr_i = tmp / "etc_crispr_insert.gb"
    write_gb(Dseqrecord("aaccggttAAAAAAAAAttcaaagcac"), "crispr_insert", cr_i)
    rc, out, err, _ = run_etc("oc_crispr", {
        "in1": str(cr_t), "in2": str(cr_i), "guide": "ttcaatgcaaacagtaatga", "min-homology": "8",
        "product-name": "ETC_CRISPR", "out": str(tmp / "etc_crispr.gb"),
    })
    check(".etc oc_crispr cmdline runs", rc == 0 and out and out.get("ok") and out["products"][0]["length"] == 27, str(out or err))


# ---------------------------------------------------------------------------
# 3. workflow templates
# ---------------------------------------------------------------------------
def test_workflows() -> None:
    section("workflow templates")
    gen = load_generator()
    wf_dir = ROOT / "config" / "workflows"
    expected = {s["filename"] for s in gen.SPECS}
    actual = {p.name for p in wf_dir.glob("*.uwl")}
    check("workflow templates exist", actual == expected, f"actual={sorted(actual)}")

    for spec in gen.SPECS:
        path = wf_dir / spec["filename"]
        if not path.is_file():
            check(f"workflow {spec['filename']} generated content matches", False, "missing")
            continue
        rendered = gen.render_workflow(spec)
        current = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        check(f"workflow {spec['filename']} reproducible by generator", current == rendered)
        text = current
        etc_path = ROOT / "config" / "ExternalToolConfig" / f"{spec['worker_type']}.etc"
        check(f"workflow {spec['filename']} worker .etc exists", etc_path.is_file())
        check(
            f"workflow {spec['filename']} declares wizard",
            f'type:{spec["worker_type"]};' in text and ".meta" in text and "wizard {" in text,
        )
        check(f"workflow {spec['filename']} title", f'workflow "{spec["title"]}"' in text)
        refs = set(re.findall(r"^\s+([a-z0-9-]+)\.([a-z0-9-]+)\s*\{", text, re.M))
        actor_ids = {"read-frag1", "read-frag2", "read-frag3", spec["actor_id"], "write-product"}
        bad = [f"{a}.{b}" for a, b in refs if a not in actor_ids]
        check(f"workflow {spec['filename']} wizard refs actors", not bad, str(bad))
        if etc_path.is_file():
            etc = parse_etc(etc_path)
            attrs = etc["attrs"]
            param_refs = {b for a, b in refs if a == spec["actor_id"]}
            check(
                f"workflow {spec['filename']} wizard params declared in .etc",
                param_refs <= (attrs | {"url-out"}),
                f"missing={param_refs - attrs}",
            )

    xml_path = ROOT / "config" / "linux" / "CustomExternalToolConfig" / "opencloning_bridge.xml"
    root = ET.parse(xml_path).getroot()
    check(
        "Linux external tool XML id/name",
        root.findtext("id") == "opencloning_bridge" and root.findtext("executableName") == "oc-bridge",
        str(xml_path),
    )
    rel = root.findtext("executableFullPath") or ""
    check("Linux external tool XML uses relative path", rel.startswith("../"), rel)
    target = (DIST / "UGENE" / "CustomExternalToolConfig" / rel).resolve()
    check("Linux external tool XML path resolves in portable", target.is_file() and os.access(target, os.X_OK), str(target))


# ---------------------------------------------------------------------------
# 4. Linux portable package integrity
# ---------------------------------------------------------------------------
def test_portable_integrity(tmp: Path) -> None:
    section("Linux portable package integrity")
    required = [
        DIST / "UGENE-OpenCloning-Launcher.sh",
        DIST / "start-ugene-opencloning.sh",
        DIST / "start-opencloning-web.sh",
        DIST / "start-opencloning-mcp.sh",
        DIST / "install-vector-design-skills.sh",
        DIST / "configure-zcode-mcp.sh",
        DIST / "configure-vscode-mcp.sh",
        DIST / "create-shortcuts.sh",
        DIST / "create_shortcuts_linux.py",
        DIST / "README-Portable.md",
        DIST / "RELEASE_NOTES.md",
        DIST / "CUSTOMIZATION_MANUAL.md",
        DIST / "icons" / "ugene.png",
        DIST / "icons" / "opencloning.png",
        DIST / "manual" / "index.html",
        DIST / "UGENE" / "ugeneui",
        DIST / "UGENE" / "ugenecl",
        DIST / "UGENE" / "UGENE.ini",
        DIST / "UGENE" / "CustomExternalToolConfig" / "opencloning_bridge.xml",
        DIST / "UGENE" / "ExternalToolConfig" / "oc_gibson.etc",
        DIST / "UGENE" / "opencloning" / "bridge" / "oc-bridge",
        DIST / "UGENE" / "opencloning" / "bridge" / "opencloning_bridge.py",
        DIST / "UGENE" / "opencloning" / "runtime" / "python" / "bin" / "python3",
        DIST / "UGENE" / "opencloning" / "runtime" / "python" / "lib" / "python3.12" / "site-packages" / "opencloning" / "main.py",
        DIST / "UGENE" / "opencloning" / "web" / "opencloning_web.py",
        DIST / "UGENE" / "opencloning" / "web" / "frontend" / "index.html",
        DIST / "UGENE" / "opencloning" / "web" / "frontend" / "assets",
        DIST / "UGENE" / "opencloning" / "skill" / "vector-design" / "SKILL.md",
        DIST / "UGENE" / "opencloning" / "skill" / "plasmid-map" / "SKILL.md",
        DIST / "UGENE" / "opencloning" / "mcp" / "register_zcode_mcp.py",
        DIST / "UGENE" / "opencloning" / "launcher" / "Launcher.py",
        DIST / "UGENE" / "opencloning" / "launcher" / "languages.json",
        DIST / "UGENE" / "opencloning" / "workflows" / "10_crispr_hdr.uwl",
        DIST / "UGENE" / "data" / "workflow_samples" / "OpenCloning" / "01_gibson_2frag.uwl",
        DIST / "UGENE" / "opencloning" / "examples" / "frag1.gb",
    ]
    missing = [str(p.relative_to(DIST)) for p in required if not p.exists()]
    check("portable required files", not missing, f"missing={missing}")

    exec_files = [
        DIST / "start-ugene-opencloning.sh",
        DIST / "start-opencloning-web.sh",
        DIST / "start-opencloning-mcp.sh",
        DIST / "install-vector-design-skills.sh",
        DIST / "configure-zcode-mcp.sh",
        DIST / "configure-vscode-mcp.sh",
        DIST / "create-shortcuts.sh",
        DIST / "UGENE-OpenCloning-Launcher.sh",
        DIST / "create_shortcuts_linux.py",
        DIST / "UGENE" / "ugeneui",
        DIST / "UGENE" / "ugenecl",
        DIST / "UGENE" / "opencloning" / "bridge" / "oc-bridge",
        DIST / "UGENE" / "opencloning" / "runtime" / "python" / "bin" / "python3",
        DIST / "UGENE" / "opencloning" / "launcher" / "Launcher.py",
    ]
    not_exec = [str(p.relative_to(DIST)) for p in exec_files if not (p.is_file() and os.access(p, os.X_OK))]
    check("portable key files are executable", not not_exec, f"not_exec={not_exec}")

    bad_syntax = []
    for p in sorted(DIST.glob("*.sh")):
        proc = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
        if proc.returncode != 0:
            bad_syntax.append(p.name)
    check("root shell scripts pass bash -n", not bad_syntax, str(bad_syntax))

    cfg_pairs = []
    for p in sorted((ROOT / "config" / "ExternalToolConfig").glob("*.etc")):
        cfg_pairs.append((p, DIST / "UGENE" / "ExternalToolConfig" / p.name))
    for p in sorted((ROOT / "config" / "workflows").glob("*.uwl")):
        cfg_pairs.append((p, DIST / "UGENE" / "opencloning" / "workflows" / p.name))
        cfg_pairs.append((p, DIST / "UGENE" / "data" / "workflow_samples" / "OpenCloning" / p.name))
    cfg_pairs.append((ROOT / "config" / "linux" / "CustomExternalToolConfig" / "opencloning_bridge.xml",
                      DIST / "UGENE" / "CustomExternalToolConfig" / "opencloning_bridge.xml"))
    cfg_pairs.append((ROOT / "bridge" / "oc-bridge", DIST / "UGENE" / "opencloning" / "bridge" / "oc-bridge"))
    cfg_pairs.append((ROOT / "bridge" / "opencloning_bridge.py", DIST / "UGENE" / "opencloning" / "bridge" / "opencloning_bridge.py"))
    cfg_pairs.append((ROOT / "launcher" / "Launcher.py", DIST / "UGENE" / "opencloning" / "launcher" / "Launcher.py"))
    cfg_pairs.append((ROOT / "launcher" / "languages.json", DIST / "UGENE" / "opencloning" / "launcher" / "languages.json"))
    cfg_pairs.append((ROOT / "config" / "portable" / "create_shortcuts_linux.py", DIST / "create_shortcuts_linux.py"))
    for src, dst in cfg_pairs:
        ok = dst.is_file() and src.read_bytes() == dst.read_bytes()
        check(f"portable copy matches {src.name}", ok, str(dst))

    for p in sorted(FIXTURES.glob("*.gb")):
        dst = DIST / "UGENE" / "opencloning" / "examples" / p.name
        check(f"example {p.name} present", dst.is_file() and dst.read_bytes() == p.read_bytes())

    ini = (DIST / "UGENE" / "UGENE.ini").read_text(encoding="utf-8", errors="replace")
    abs_lines = [ln for ln in ini.splitlines() if re.search(r"[A-Za-z]:[\\/]", ln) or "/Users/" in ln or "/home/" in ln or "/run/media/" in ln]
    check("UGENE.ini has no machine-specific absolute paths", not abs_lines, str(abs_lines[:3]))
    colors = annotation_color_count(ini)
    check("UGENE.ini keeps Geneious theme + non-tabbed windows",
          "tabbed_windows=false" in ini and colors >= 150 and "[annotation_settings]" in ini, f"colors={colors}")

    # launcher: language data + self-test
    packs = json.loads((DIST / "UGENE" / "opencloning" / "launcher" / "languages.json").read_text(encoding="utf-8"))
    check("launcher has 8 UI languages", list(packs) and all(c in packs for c in
          ["en", "zh-CN", "zh-TW", "ru", "ja", "fr", "ko", "de"]) and len(packs) == 8, str(list(packs)))
    check("launcher language packs have 10 flow titles/descs",
          all(len(p.get("FlowTitles", [])) == 10 and len(p.get("FlowDescs", [])) == 10 for p in packs.values()))
    launcher_py = (DIST / "UGENE" / "opencloning" / "launcher" / "Launcher.py").read_text(encoding="utf-8")
    flow_entries = re.findall(r'"UGENE/opencloning/workflows/[^"]+\.uwl"', launcher_py)
    check("launcher uses POSIX relative flow paths",
          len(flow_entries) == 10 and "UGENE\\opencloning\\workflows" not in launcher_py, str(len(flow_entries)))
    proc = subprocess.run([str(DIST_PY), str(DIST_LAUNCHER), "--root", str(DIST), "--self-test"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    self_test = None
    try:
        self_test = json.loads(proc.stdout)
    except Exception:  # noqa: BLE001
        pass
    check("launcher --self-test ok", proc.returncode == 0 and self_test and self_test.get("ok") is True
          and self_test.get("flow_count") == 10 and not self_test.get("problems"), (proc.stdout + proc.stderr)[-300:])

    for lang, expected in (("zh_CN.UTF-8", "zh-CN"), ("ru_RU.UTF-8", "ru"), ("de_DE.UTF-8", "de")):
        env = os.environ.copy()
        env.pop("LC_ALL", None)
        env.pop("LC_MESSAGES", None)
        env["LANG"] = lang
        proc = subprocess.run([str(DIST_PY), str(DIST_LAUNCHER), "--root", str(DIST), "--self-test"],
                              capture_output=True, text=True, encoding="utf-8", errors="replace", env=env, timeout=60)
        try:
            det = json.loads(proc.stdout).get("detected_language")
        except Exception:  # noqa: BLE001
            det = None
        check(f"launcher detects {lang} -> {expected}", det == expected, str(det))

    # helper scripts (dry-run / sandboxed)
    for script, cfg_name in (("configure-zcode-mcp.sh", "zcode.json"), ("configure-vscode-mcp.sh", "vscode.json")):
        cfg_path = tmp / cfg_name
        proc = subprocess.run([str(DIST / script), "--config", str(cfg_path), "--dry-run"],
                              capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        check(f"{script} --dry-run runs", proc.returncode == 0 and "dry run" in proc.stdout.lower(),
              (proc.stdout + proc.stderr)[-200:])

    fake_home = tmp / "fake_home"
    fake_home.mkdir()
    env = os.environ.copy()
    env["HOME"] = str(fake_home)
    proc = subprocess.run([str(DIST / "install-vector-design-skills.sh")], env=env, stdin=subprocess.DEVNULL,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    ok_skills = ((fake_home / ".agents" / "skills" / "vector-design" / "SKILL.md").is_file()
                 and (fake_home / ".agents" / "skills" / "plasmid-map" / "SKILL.md").is_file())
    check("install-vector-design-skills.sh installs both skills", proc.returncode == 0 and ok_skills,
          (proc.stdout + proc.stderr)[-200:])

    # create_shortcuts_linux.py in a sandbox copy
    sb = tmp / "shortcuts_sandbox"
    (sb / "icons").mkdir(parents=True)
    shutil.copy2(DIST / "create_shortcuts_linux.py", sb / "create_shortcuts_linux.py")
    for nm in ("start-ugene-opencloning.sh", "start-opencloning-web.sh", "start-opencloning-mcp.sh",
               "UGENE-OpenCloning-Launcher.sh"):
        (sb / nm).write_text("#!/bin/sh\n", encoding="utf-8")
    for nm in ("ugene.png", "opencloning.png"):
        (sb / "icons" / nm).write_bytes(b"")
    proc = subprocess.run([str(DIST_PY), str(sb / "create_shortcuts_linux.py"), "--no-desktop"],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    desktops = sorted(p.name for p in sb.glob("*.desktop"))
    ok_desktop = (proc.returncode == 0 and len(desktops) == 4
                  and any("start-ugene-opencloning.sh" in p.read_text(encoding="utf-8")
                          for p in sb.glob("*.desktop")))
    check("create_shortcuts_linux.py creates 4 .desktop files", ok_desktop, f"{desktops} {(proc.stdout + proc.stderr)[-200:]}")


# ---------------------------------------------------------------------------
# 5. portable runtime + relocation
# ---------------------------------------------------------------------------
def test_runtime() -> None:
    section("portable runtime")
    rc, out, err, stderr = run_bridge("doctor", exe=DIST_BRIDGE)
    exe_path = (out or {}).get("executable", "")
    check(
        "dist oc-bridge doctor uses bundled runtime",
        rc == 0 and out and out.get("bundled") is True and out.get("opencloning") == "3.5.0"
        and str(DIST).lower() in exe_path.lower(),
        f"{out or err or stderr}",
    )

    proc = subprocess.run([str(DIST_PY), "-c", "import opencloning.main as m; print(m.__file__)"],
                          cwd=str(DIST_SP), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    check("bundled runtime imports opencloning from inside dist",
          proc.returncode == 0 and str(DIST).lower() in proc.stdout.lower(), (proc.stdout + proc.stderr)[-300:])
    editable = [p.name for p in DIST_SP.glob("*.pth") if "opencloning" in p.name.lower()]
    check("runtime has no editable opencloning .pth pointing at sources", not editable, str(editable))
    mcp_server = DIST_SP / "opencloning_mcp" / "server.py"
    check("mcp server allows localhost Host headers",
          mcp_server.is_file() and "local_hosts" in mcp_server.read_text(encoding="utf-8"), str(mcp_server))

    proc = subprocess.run([str(DIST_PY), str(DIST_VD), "doctor"], cwd=str(DIST.parent), capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=120)
    check("dist vd.py doctor resolves portable",
          proc.returncode == 0 and "workflows" in proc.stdout and str(DIST.name) in proc.stdout,
          (proc.stdout + proc.stderr)[-400:])
    proc = subprocess.run([str(DIST_PY), str(DIST_VD), "templates"], cwd=str(DIST.parent), capture_output=True,
                          text=True, encoding="utf-8", errors="replace", timeout=120)
    check("dist vd.py templates lists 10", proc.returncode == 0 and proc.stdout.count(".uwl") == 10, proc.stdout[-300:])

    moved = DIST.with_name(DIST.name + "-moved-e2e")
    if moved.exists():
        shutil.rmtree(moved)
    ok = False
    detail = ""
    try:
        DIST.rename(moved)
        moved_bridge = moved / "UGENE" / "opencloning" / "bridge" / "oc-bridge"
        rc, out, err, stderr = run_bridge("doctor", exe=moved_bridge)
        moved_py = moved / "UGENE" / "opencloning" / "runtime" / "python" / "bin" / "python3"
        moved_vd = moved / "UGENE" / "opencloning" / "skill" / "vector-design" / "scripts" / "vd.py"
        proc = subprocess.run([str(moved_py), str(moved_vd), "doctor"], cwd=str(moved.parent),
                              capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
        ok = (
            rc == 0 and out and out.get("bundled") is True
            and str(moved).lower() in (out.get("executable", "")).lower()
            and proc.returncode == 0 and str(moved.name) in proc.stdout
        )
        detail = proc.stdout[-300:] or stderr
    except Exception as exc:  # noqa: BLE001
        detail = f"{type(exc).__name__}: {exc}"
    finally:
        if moved.exists() and not DIST.exists():
            moved.rename(DIST)
        elif moved.exists() and DIST.exists():
            shutil.rmtree(moved)
    check("portable relocation (rename folder) keeps bridge/vd working", ok, detail)


# ---------------------------------------------------------------------------
# 6. UGENE Linux CLI
# ---------------------------------------------------------------------------
def test_ugene_cli(tmp: Path) -> None:
    section("UGENE Linux CLI (ugenecl)")
    ini_src = DIST / "UGENE" / "UGENE.ini"
    before = ini_src.read_bytes()

    env = os.environ.copy()
    env["QT_QPA_PLATFORM"] = "offscreen"
    proc = subprocess.run([str(DIST / "UGENE" / "ugenecl"), "--version"], cwd=str(tmp), env=env,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    check("ugenecl --version reports 53.1", proc.returncode == 0 and "53.1" in (proc.stdout + proc.stderr),
          (proc.stdout + proc.stderr)[-200:])

    work = tmp / "ugene_cli"
    work.mkdir()
    shutil.copy2(ini_src, work / "UGENE.ini")
    shutil.copy2(FIXTURES / "demo_vector.gb", work / "demo_vector.gb")
    in_gb = work / "demo_vector.gb"
    out_fa = work / "out.fa"
    proc = subprocess.run(
        [str(DIST / "UGENE" / "ugenecl"), "--task=convert-seq", f"--in={in_gb}",
         "--format=fasta", f"--out={out_fa}", "--log-no-task-progress"],
        cwd=str(work), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120,
    )
    check("ugenecl convert-seq runs headless",
          proc.returncode == 0 and out_fa.is_file() and out_fa.read_text(encoding="utf-8").lstrip().startswith(">"),
          (proc.stdout + proc.stderr)[-300:])
    written = (work / "UGENE.ini").read_text(encoding="utf-8", errors="replace") if (work / "UGENE.ini").is_file() else ""
    check("temp UGENE.ini keeps Geneious theme + tabbed_windows=false after ugenecl",
          "tabbed_windows=false" in written and annotation_color_count(written) >= 150,
          f"colors={annotation_color_count(written)}")
    check("dist UGENE.ini was not modified by CLI test", ini_src.read_bytes() == before)


# ---------------------------------------------------------------------------
# 7. local OpenCloning web app + MCP server
# ---------------------------------------------------------------------------
def test_web(tmp: Path) -> None:
    section("local OpenCloning web app")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = os.environ.copy()
    env.update({"OPENCLONING_WEB_PORT": str(port), "OPENCLONING_NO_BROWSER": "1"})
    log_path = tmp / "opencloning_web.log"
    log = open(log_path, "w", encoding="utf-8")
    proc = subprocess.Popen([str(DIST / "start-opencloning-web.sh")], cwd=str(tmp), env=env,
                            stdout=log, stderr=subprocess.STDOUT)
    base = f"http://127.0.0.1:{port}"
    ok = False
    detail = ""
    try:
        deadline = time.time() + 120
        status = None
        body = ""
        while time.time() < deadline:
            if proc.poll() is not None:
                break
            try:
                with urllib.request.urlopen(base + "/", timeout=3) as r:
                    status = r.status
                    body = r.read().decode("utf-8", errors="replace")
                if status == 200:
                    break
            except Exception:
                time.sleep(0.5)
        detail = f"status={status} logtail={log_path.read_text(encoding='utf-8', errors='replace')[-300:]}"
        if status == 200:
            asset_match = re.search(r'src="(/assets/[^"]+\.js)"', body)
            cfg = json.loads(urllib.request.urlopen(base + "/config.json", timeout=5).read().decode("utf-8"))
            enzymes = urllib.request.urlopen(base + "/restriction_enzyme_list", timeout=15).read().decode("utf-8")
            ver = json.loads(urllib.request.urlopen(base + "/version", timeout=5).read().decode("utf-8"))
            asset_bytes = urllib.request.urlopen(base + asset_match.group(1), timeout=15).read() if asset_match else b""
            ok = (
                '<div id="root">' in body and asset_match and len(asset_bytes) > 1_000_000
                and cfg.get("backendUrl") == "/" and cfg.get("enablePlannotate") is False
                and "BsaI" in enzymes and ver.get("backend_version") == "3.5.0"
            )
            detail = f"asset={asset_match.group(1) if asset_match else None} ver={ver}"
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
        log.close()
    check("start-opencloning-web.sh serves frontend + API", ok, detail)


def test_mcp(tmp: Path) -> None:
    section("OpenCloning MCP server")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    env = os.environ.copy()
    env["OPENCLONING_MCP_PORT"] = str(port)
    env["OPENCLONING_MCP_BASE_URL"] = f"http://localhost:{port}"
    env["OPENCLONING_MCP_DB_URL"] = f"sqlite:///{(tmp / 'mcp.sqlite').as_posix()}"
    log = open(tmp / "mcp.log", "w", encoding="utf-8")
    proc = subprocess.Popen([str(DIST / "start-opencloning-mcp.sh")], cwd=str(tmp), env=env,
                            stdout=log, stderr=subprocess.STDOUT)
    ok = False
    detail = ""
    try:
        url = f"http://localhost:{port}/mcp"
        body = json.dumps({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-03-26", "capabilities": {},
                       "clientInfo": {"name": "e2e-test", "version": "1.0"}},
        }).encode("utf-8")
        deadline = time.time() + 60
        status = None
        while time.time() < deadline:
            if proc.poll() is not None:
                break
            try:
                req = urllib.request.Request(
                    url, data=body, method="POST",
                    headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"},
                )
                with urllib.request.urlopen(req, timeout=5) as resp:
                    status = resp.status
                    resp.read()
                break
            except Exception:
                time.sleep(0.5)
        detail = f"status={status}"
        ok = status == 200
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
        log.close()
        if not ok and (tmp / "mcp.log").is_file():
            detail += " log=" + (tmp / "mcp.log").read_text(encoding="utf-8", errors="replace")[-400:]
    check("MCP initialize returns HTTP 200", ok, detail)


# ---------------------------------------------------------------------------
# 8. release tar.gz
# ---------------------------------------------------------------------------
def test_tar() -> None:
    section("release tar.gz")
    check("release tarball exists", TAR_PATH.is_file() and TAR_PATH.stat().st_size > 100 * 1024 * 1024, str(TAR_PATH))
    if not TAR_PATH.is_file():
        return
    prefix = DIST_NAME + "/"
    must = [
        prefix + "UGENE-OpenCloning-Launcher.sh",
        prefix + "start-ugene-opencloning.sh",
        prefix + "UGENE/ugeneui",
        prefix + "UGENE/ugenecl",
        prefix + "UGENE/opencloning/workflows/06_restriction_digest.uwl",
        prefix + "UGENE/CustomExternalToolConfig/opencloning_bridge.xml",
        prefix + "UGENE/opencloning/bridge/oc-bridge",
        prefix + "UGENE/opencloning/runtime/python/bin/python3",
        prefix + "manual/index.html",
    ]
    names = []
    bad_caches = []
    bad_modes = []
    try:
        with tarfile.open(TAR_PATH, "r:gz") as tf:
            for m in tf:
                names.append(m.name)
                if "__pycache__" in m.name or m.name.endswith(".pyc"):
                    bad_caches.append(m.name)
                if m.name in (
                    prefix + "start-ugene-opencloning.sh",
                    prefix + "UGENE/opencloning/bridge/oc-bridge",
                    prefix + "UGENE/ugeneui",
                    prefix + "UGENE/ugenecl",
                ) and not (m.mode & 0o111):
                    bad_modes.append(f"{m.name}:{oct(m.mode)}")
    except Exception as exc:  # noqa: BLE001
        check("release tarball readable", False, f"{type(exc).__name__}: {exc}")
        return
    files = {n for n in names if not n.endswith("/")}
    check("release tarball readable", len(files) > 10000, f"files={len(files)}")
    check("release tarball contains key files", all(m in files for m in must), str([m for m in must if m not in files]))
    check("release tarball excludes caches", not bad_caches, str(bad_caches[:3]))
    check("release tarball keeps executable bits", not bad_modes, str(bad_modes))
    check("release tarball uses versioned root folder",
          all(n == DIST_NAME or n.startswith(prefix) for n in names), names[:2].__str__())


# ---------------------------------------------------------------------------
def main() -> int:
    tmp = Path(tempfile.mkdtemp(prefix="oc-e2e-linux-"))
    try:
        fx = build_fixtures(tmp)
        test_bridge(tmp, fx)
        test_extended_bridge(tmp, fx)
        test_etc_e2e(tmp, fx)
        test_workflows()
        test_portable_integrity(tmp)
        test_runtime()
        test_ugene_cli(tmp)
        test_web(tmp)
        test_mcp(tmp)
        test_tar()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    failed = [(n, d) for n, ok, d in RESULTS if not ok]
    print(f"\n{'=' * 60}\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    if failed:
        print("FAILED:")
        for n, d in failed:
            print(f" - {n}: {d}")
        return 1
    print("ALL LINUX E2E TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
