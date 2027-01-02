#!/usr/bin/env python3
"""Non-GUI end-to-end tests for the macOS ARM64 portable UGENE x OpenCloning package.

Run with the portable runtime (or any Python 3.12+ with opencloning importable):
    UGENE/opencloning/runtime/python/bin/python3 tests/e2e_macos_test.py [--dist PATH]

Covers (mirrors tests/e2e_linux_test.py on macOS paths):
  bridge CLI (classic + extended), external tool .etc cmdlines, workflow templates,
  macOS portable package integrity (bundle layout, arm64 slices, ad-hoc signatures,
  no Homebrew absolute paths), bundled runtime, ugenecl CLI, local web app,
  MCP server, release zip.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = os.environ.get("OC_MACOS_VERSION", "v1.3.0")
DIST_NAME = f"UGENE-53.1-OpenCloning-Geneious-Portable-{VERSION}-macos-arm64"
DIST = ROOT / "dist" / DIST_NAME
ZIP_PATH = ROOT / "dist" / f"{DIST_NAME}.zip"
FIXTURES = ROOT / "tests" / "fixtures"

MACOS_DIR = DIST / "UGENE" / "UGENE.app" / "Contents" / "MacOS"
DIST_BRIDGE = DIST / "UGENE" / "opencloning" / "bridge" / "oc-bridge"
DIST_PY = DIST / "UGENE" / "opencloning" / "runtime" / "python" / "bin" / "python3"
DIST_SP = DIST / "UGENE" / "opencloning" / "runtime" / "python" / "lib" / "python3.12" / "site-packages"
DIST_VD = DIST / "UGENE" / "opencloning" / "skill" / "vector-design" / "scripts" / "vd.py"
DIST_LAUNCHER = DIST / "UGENE" / "opencloning" / "launcher" / "Launcher.py"

RESULTS: list[tuple[str, bool, str]] = []


def _pick_bridge() -> Path:
    if DIST_BRIDGE.is_file():
        return DIST_BRIDGE
    return ROOT / "bridge" / "oc-bridge"


BRIDGE = _pick_bridge()

for _sp in (DIST_SP, ROOT / "build" / "macos" / "python" / "lib" / "python3.12" / "site-packages"):
    if _sp.is_dir():
        sys.path.insert(0, str(_sp))
        break

from opencloning.dna_functions import format_sequence_genbank  # noqa: E402
from pydna.dseqrecord import Dseqrecord  # noqa: E402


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
    print(f"[{mark}] {name}" + (f" -- {detail}" if detail and not cond else ""), flush=True)


def run_bridge(*args, exe: Path = BRIDGE) -> tuple[int, dict | None, dict | None, str]:
    proc = subprocess.run(
        [str(exe), *[str(a) for a in args]],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180,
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
        out = err = None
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

    xml_path = ROOT / "config" / "macos" / "CustomExternalToolConfig" / "opencloning_bridge.xml"
    root = ET.parse(xml_path).getroot()
    check(
        "macOS external tool XML id/name",
        root.findtext("id") == "opencloning_bridge" and root.findtext("executableName") == "oc-bridge",
        str(xml_path),
    )
    rel = root.findtext("executableFullPath") or ""
    check("macOS external tool XML uses bundle-relative path", rel.startswith("../../../"), rel)
    target = (MACOS_DIR / rel).resolve()
    check("macOS external tool XML path resolves in portable", target.is_file() and os.access(target, os.X_OK), str(target))
    dist_xml = DIST / "UGENE" / "CustomExternalToolConfig" / "opencloning_bridge.xml"
    check("dist ships macOS external tool XML", dist_xml.is_file() and "opencloning_bridge" in dist_xml.read_text(encoding="utf-8"), str(dist_xml))


# ---------------------------------------------------------------------------
# 4. macOS portable package integrity
# ---------------------------------------------------------------------------
def _macho(path: Path) -> bool:
    try:
        out = subprocess.run(["file", "-b", str(path)], capture_output=True, text=True, timeout=10).stdout
        return "Mach-O" in out
    except Exception:  # noqa: BLE001
        return False


def test_portable_integrity(tmp: Path) -> None:
    section("macOS portable package integrity")
    required = [
        DIST / "UGENE-OpenCloning-Launcher.command",
        DIST / "UGENE-OpenCloning-Launcher.sh",
        DIST / "start-ugene-opencloning.command",
        DIST / "start-ugene-opencloning.sh",
        DIST / "start-opencloning-web.command",
        DIST / "start-opencloning-web.sh",
        DIST / "start-opencloning-mcp.command",
        DIST / "start-opencloning-mcp.sh",
        DIST / "install-vector-design-skills.command",
        DIST / "configure-zcode-mcp.command",
        DIST / "configure-vscode-mcp.command",
        DIST / "create-shortcuts.command",
        DIST / "create_shortcuts_macos.py",
        DIST / "README-Portable.md",
        DIST / "RELEASE_NOTES.md",
        DIST / "CUSTOMIZATION_MANUAL.md",
        DIST / "icons" / "ugene.png",
        DIST / "icons" / "opencloning.png",
        DIST / "manual" / "index.html",
        MACOS_DIR / "ugeneui",
        MACOS_DIR / "ugenecl",
        MACOS_DIR / "ugenem",
        MACOS_DIR / "plugins_checker",
        MACOS_DIR / "plugins" / "libopencloning.dylib",
        MACOS_DIR / "plugins" / "opencloning.plugin",
        MACOS_DIR / "plugins" / "libworkflow_designer.dylib",
        MACOS_DIR / "libU2Core.dylib",
        MACOS_DIR / "libU2Gui.dylib",
        MACOS_DIR / "libU2View.dylib",
        DIST / "UGENE" / "UGENE.app" / "Contents" / "Info.plist",
        DIST / "UGENE" / "UGENE.app" / "Contents" / "Frameworks",
        DIST / "UGENE" / "UGENE.ini",
        DIST / "UGENE" / "CustomExternalToolConfig" / "opencloning_bridge.xml",
        DIST / "UGENE" / "ExternalToolConfig" / "oc_gibson.etc",
        DIST_BRIDGE,
        DIST / "UGENE" / "opencloning" / "bridge" / "opencloning_bridge.py",
        DIST_PY,
        DIST_SP / "opencloning" / "main.py",
        DIST / "UGENE" / "opencloning" / "web" / "opencloning_web.py",
        DIST / "UGENE" / "opencloning" / "web" / "frontend" / "index.html",
        DIST / "UGENE" / "opencloning" / "web" / "frontend" / "assets",
        DIST / "UGENE" / "opencloning" / "skill" / "vector-design" / "SKILL.md",
        DIST / "UGENE" / "opencloning" / "skill" / "plasmid-map" / "SKILL.md",
        DIST / "UGENE" / "opencloning" / "mcp" / "register_zcode_mcp.py",
        DIST_LAUNCHER,
        DIST / "UGENE" / "opencloning" / "launcher" / "languages.json",
        DIST / "UGENE" / "opencloning" / "workflows" / "10_crispr_hdr.uwl",
        MACOS_DIR / "data" / "workflow_samples" / "OpenCloning" / "01_gibson_2frag.uwl",
        DIST / "UGENE" / "opencloning" / "examples" / "frag1.gb",
    ]
    missing = [p for p in required if not p.exists()]
    check("portable required files", not missing, f"missing={missing}")

    not_exec = [p for p in (
        DIST / "UGENE-OpenCloning-Launcher.command",
        DIST / "start-ugene-opencloning.command",
        DIST / "start-ugene-opencloning.sh",
        DIST_BRIDGE,
        MACOS_DIR / "ugeneui",
        MACOS_DIR / "ugenecl",
    ) if p.is_file() and not os.access(p, os.X_OK)]
    check("portable key files are executable", not not_exec, f"not_exec={not_exec}")

    bad_syntax = []
    for script in sorted(DIST.glob("*.sh")) + [DIST / "UGENE-OpenCloning-Launcher.command"]:
        if script.is_file() and script.suffix in (".sh", ".command"):
            rc = subprocess.run(["bash", "-n", str(script)], capture_output=True)
            if rc.returncode != 0:
                bad_syntax.append(f"{script.name}: {rc.stderr.decode()[-80:]}")
    check("root shell scripts pass bash -n", not bad_syntax, str(bad_syntax))

    ini_src = DIST / "UGENE" / "UGENE.ini"
    text = ini_src.read_text(encoding="utf-8", errors="replace")
    abs_lines = [ln for ln in text.splitlines() if re.search(r"[A-Za-z]:\\|/home/|/Users/|/opt/homebrew", ln)]
    check("UGENE.ini has no machine-specific absolute paths", not abs_lines, str(abs_lines[:3]))
    m = re.search(r"\[annotation_settings\]", text)
    check("UGENE.ini keeps Geneious theme", m is not None and text.count("color=") > 50, f"colors={text.count('color=')}")

    packs = json.loads((DIST_LAUNCHER.parent / "languages.json").read_text(encoding="utf-8"))
    check("launcher has 8 UI languages", list(packs) and all(c in packs for c in
          ["en", "zh-CN", "zh-TW", "ru", "ja", "fr", "ko", "de"]), str(list(packs)))
    check("launcher language packs have 10 flow titles/descs",
          all(len(p.get("FlowTitles", [])) == 10 and len(p.get("FlowDescs", [])) == 10 for p in packs.values()))

    self_test = None
    proc = subprocess.run([str(DIST_PY), str(DIST_LAUNCHER), "--self-test", "--root", str(DIST)],
                          capture_output=True, text=True, encoding="utf-8")
    if proc.stdout.strip():
        try:
            self_test = json.loads(proc.stdout)
        except json.JSONDecodeError:
            pass
    check("launcher --self-test ok", proc.returncode == 0 and self_test and self_test.get("ok") is True,
          (proc.stdout + proc.stderr)[-300:])

    # sandboxed skills install
    home = tmp / "skills_home"
    home.mkdir()
    proc = subprocess.run(["bash", str(DIST / "install-vector-design-skills.sh")],
                          capture_output=True, text=True, env={**os.environ, "HOME": str(home)},
                          input="\n", timeout=60)
    ok_skills = all((home / ".agents" / "skills" / n / "SKILL.md").is_file() for n in ("vector-design", "plasmid-map"))
    check("install-vector-design-skills.sh installs both skills", proc.returncode == 0 and ok_skills,
          (proc.stdout + proc.stderr)[-200:])

    # create_shortcuts_macos.py creates 4 .app bundles
    apps_dir = DIST / "Apps"
    shutil.rmtree(apps_dir, ignore_errors=True)
    proc = subprocess.run([str(DIST_PY), str(DIST / "create_shortcuts_macos.py"), "--no-desktop"],
                          capture_output=True, text=True, timeout=60)
    desktops = sorted(p.name for p in apps_dir.glob("*.app")) if apps_dir.is_dir() else []
    check("create_shortcuts_macos.py creates 4 launcher bundles", proc.returncode == 0 and len(desktops) == 4,
          f"{desktops} {(proc.stdout + proc.stderr)[-200:]}")

    # arm64 slices + signatures + no Homebrew leakage
    binaries = [MACOS_DIR / "ugeneui", MACOS_DIR / "ugenecl"]
    not_arm = []
    for b in binaries:
        out = subprocess.run(["lipo", "-info", str(b)], capture_output=True, text=True).stdout
        if "arm64" not in out:
            not_arm.append(f"{b.name}: {out.strip()}")
    check("UGENE binaries are arm64", not not_arm, str(not_arm))

    unsigned = []
    for b in binaries + [MACOS_DIR / "libU2Core.dylib"]:
        rc = subprocess.run(["codesign", "--verify", str(b)], capture_output=True)
        if rc.returncode != 0:
            unsigned.append(b.name)
    check("Mach-O binaries are ad-hoc signed", not unsigned, str(unsigned))

    bad_paths = []
    for b in binaries:
        out = subprocess.run(["otool", "-l", str(b)], capture_output=True, text=True).stdout
        for ln in out.splitlines():
            ln = ln.strip()
            if ln.startswith("name ") and ("/opt/homebrew" in ln or "/usr/local/Cellar" in ln or "/Users/" in ln):
                bad_paths.append(f"{b.name}: {ln}")
    check("binaries carry no Homebrew/user-absolute load paths", not bad_paths, str(bad_paths[:4]))

    qt_frameworks = DIST / "UGENE" / "UGENE.app" / "Contents" / "Frameworks"
    fw_names = [p.name for p in qt_frameworks.iterdir()] if qt_frameworks.is_dir() else []
    need_fw = {"QtCore.framework", "QtGui.framework", "QtWidgets.framework", "QtNetwork.framework",
               "QtSvg.framework", "QtPrintSupport.framework", "QtNetworkAuth.framework", "QtWebSockets.framework"}
    check("Qt frameworks bundled in UGENE.app", need_fw <= set(fw_names), f"missing={sorted(need_fw - set(fw_names))}")


# ---------------------------------------------------------------------------
# 5. bundled runtime
# ---------------------------------------------------------------------------
def test_runtime() -> None:
    section("portable runtime")
    proc = subprocess.run([str(DIST_PY), "--version"], capture_output=True, text=True)
    check("bundled runtime is Python 3.12", "3.12" in proc.stdout, proc.stdout.strip())

    proc = subprocess.run([str(DIST_PY), "-c",
                           "import sys; sys.path.insert(0, sys.path[0]); "
                           "import opencloning.main, opencloning_mcp.server; print('ok')"],
                          capture_output=True, text=True, cwd=str(DIST / "UGENE" / "opencloning" / "runtime"))
    check("bundled runtime imports opencloning from inside dist", proc.returncode == 0 and "ok" in proc.stdout,
          (proc.stdout + proc.stderr)[-300:])

    editable = [p.name for p in DIST_SP.glob("*.pth") if "sources" in p.read_text(encoding="utf-8", errors="replace")]
    check("runtime has no editable opencloning .pth pointing at sources", not editable, str(editable))

    server_py = DIST_SP / "opencloning_mcp" / "server.py"
    check("mcp server allows localhost Host headers",
          server_py.is_file() and "local_hosts" in server_py.read_text(encoding="utf-8", errors="replace"), str(server_py))

    proc = subprocess.run([str(DIST_PY), str(DIST_VD), "doctor"], capture_output=True, text=True,
                          cwd=str(DIST), timeout=120)
    check("dist vd.py doctor resolves portable", proc.returncode == 0 and ("portable" in (proc.stdout + proc.stderr).lower() or "ok" in proc.stdout.lower()),
          (proc.stdout + proc.stderr)[-300:])

    proc = subprocess.run([str(DIST_PY), str(DIST_VD), "templates"], capture_output=True, text=True,
                          cwd=str(DIST), timeout=120)
    check("dist vd.py templates lists 10", proc.returncode == 0 and proc.stdout.count(".uwl") == 10, proc.stdout[-300:])

    # relocation: rename the package root, bridge must still work
    renamed = DIST.parent / (DIST_NAME + "-moved")
    ok, detail = False, ""
    try:
        DIST.rename(renamed)
        bridge = renamed / "UGENE" / "opencloning" / "bridge" / "oc-bridge"
        proc = subprocess.run([str(bridge), "doctor"], capture_output=True, text=True, timeout=120)
        ok = proc.returncode == 0 and '"opencloning"' in proc.stdout
        detail = (proc.stdout + proc.stderr)[-200:]
    finally:
        if renamed.is_dir() and not DIST.exists():
            renamed.rename(DIST)
    check("portable relocation (rename folder) keeps bridge/vd working", ok, detail)


# ---------------------------------------------------------------------------
# 6. UGENE CLI
# ---------------------------------------------------------------------------
def test_ugene_cli(tmp: Path) -> None:
    section("UGENE macOS CLI (ugenecl)")
    ugenecl = MACOS_DIR / "ugenecl"
    if not ugenecl.is_file():
        check("ugenecl binary present", False, str(ugenecl))
        return
    proc = subprocess.run([str(ugenecl), "--version"], capture_output=True, text=True, timeout=120,
                          env={**os.environ, "QT_QPA_PLATFORM": "offscreen"})
    check("ugenecl --version reports 53.1", proc.returncode == 0 and "53.1" in (proc.stdout + proc.stderr),
          (proc.stdout + proc.stderr)[-200:])

    ini_src = DIST / "UGENE" / "UGENE.ini"
    before = ini_src.read_bytes()
    ini_tmp = tmp / "cli_test.ini"
    shutil.copy2(ini_src, ini_tmp)
    out_gb = tmp / "cli_converted.gb"
    frag = FIXTURES / "frag1.gb"
    # Workflow name must precede options (getPureValues stops at the first
    # option) and workflow parameters use the --param=value form.
    proc = subprocess.run(
        [str(ugenecl), "convert-seq", f"--in={frag}", f"--out={out_gb}",
         "--format=genbank", f"--ini-file={ini_tmp}"],
        capture_output=True, text=True, timeout=300, cwd=str(MACOS_DIR),
        env={**os.environ, "UGENE_FORCE_INI_FORMAT": "1"},
    )
    check("ugenecl convert-seq runs headless", proc.returncode == 0 and out_gb.is_file(),
          (proc.stdout + proc.stderr)[-300:])
    check("dist UGENE.ini was not modified by CLI test", ini_src.read_bytes() == before)


# ---------------------------------------------------------------------------
# 7. local web app + MCP
# ---------------------------------------------------------------------------
def _opener() -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.ProxyHandler({}))


def test_web(tmp: Path) -> None:
    section("local OpenCloning web app")
    port = 8177
    env = os.environ.copy()
    env["OPENCLONING_WEB_PORT"] = str(port)
    env["OPENCLONING_NO_BROWSER"] = "1"
    script = DIST / "start-opencloning-web.sh"
    proc = subprocess.Popen(["bash", str(script)], cwd=str(DIST), env=env,
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    ok, detail = False, ""
    try:
        deadline = time.time() + 40
        while time.time() < deadline:
            try:
                with _opener().open(f"http://127.0.0.1:{port}/config.json", timeout=2) as resp:
                    body = resp.read().decode()
                    if resp.status == 200:
                        ok = json.loads(body).get("enableLocalImport") is True
                        detail = body[:150]
                        break
            except Exception as exc:  # noqa: BLE001
                detail = str(exc)
            time.sleep(0.5)
        check("start-opencloning-web.sh serves frontend + API", ok, detail)
        if ok:
            with _opener().open(f"http://127.0.0.1:{port}/", timeout=5) as resp:
                html = resp.read().decode(errors="replace")
            check("web frontend index served", "div" in html and "script" in html, html[:80])
    finally:
        try:
            os.kill(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass


def test_mcp(tmp: Path) -> None:
    section("OpenCloning MCP server")
    port = 8199
    env = os.environ.copy()
    env["OPENCLONING_MCP_PORT"] = str(port)
    proc = subprocess.Popen([str(DIST_PY), "-m", "opencloning_mcp.server"], cwd=str(DIST / "UGENE" / "opencloning" / "mcp"),
                            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    ok, detail = False, ""
    payload = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize",
                          "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                                     "clientInfo": {"name": "e2e-macos-test", "version": "0"}}}).encode()
    req = urllib.request.Request(f"http://127.0.0.1:{port}/mcp", data=payload, method="POST",
                                 headers={"Content-Type": "application/json", "Accept": "application/json, text/event-stream"})
    try:
        deadline = time.time() + 30
        while time.time() < deadline and not ok:
            try:
                with _opener().open(req, timeout=3) as resp:
                    ok = resp.status == 200
                    detail = f"status={resp.status}"
            except Exception as exc:  # noqa: BLE001
                detail = str(exc)
                time.sleep(0.5)
        check("MCP initialize returns HTTP 200", ok, detail)
    finally:
        try:
            os.kill(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass


# ---------------------------------------------------------------------------
# 8. release zip
# ---------------------------------------------------------------------------
def test_zip() -> None:
    section("release zip")
    if not ZIP_PATH.is_file():
        check("release zip exists", False, str(ZIP_PATH) + " (not built yet; run scripts/make_portable_macos_zip.py)")
        return
    check("release zip exists", ZIP_PATH.is_file() and ZIP_PATH.stat().st_size > 100 * 1024 * 1024,
          f"{ZIP_PATH.stat().st_size if ZIP_PATH.is_file() else 0} bytes")
    prefix = DIST_NAME + "/"
    must = [
        prefix + "start-ugene-opencloning.command",
        prefix + "UGENE/UGENE.app/Contents/MacOS/ugeneui",
        prefix + "UGENE/UGENE.app/Contents/MacOS/plugins/libopencloning.dylib",
        prefix + "UGENE/UGENE.ini",
        prefix + "UGENE/opencloning/bridge/oc-bridge",
        prefix + "UGENE/opencloning/runtime/python/bin/python3",
        prefix + "UGENE/opencloning/web/opencloning_web.py",
    ]
    bad_caches = []
    bad_modes = []
    with zipfile.ZipFile(ZIP_PATH) as zf:
        names = zf.namelist()
        files = {n for n in names if not n.endswith("/")}
        for info in zf.infolist():
            if "__pycache__" in info.filename or info.filename.endswith(".pyc"):
                bad_caches.append(info.filename)
            if info.filename in (prefix + "start-ugene-opencloning.command",
                                 prefix + "UGENE/opencloning/bridge/oc-bridge",
                                 prefix + "UGENE/UGENE.app/Contents/MacOS/ugeneui") \
                    and not (info.external_attr >> 16) & 0o111:
                bad_modes.append(f"{info.filename}:{oct(info.external_attr >> 16)}")
    check("release zip readable", len(files) > 5000, f"files={len(files)}")
    check("release zip contains key files", all(m in files for m in must), str([m for m in must if m not in files]))
    check("release zip excludes caches", not bad_caches, str(bad_caches[:3]))
    check("release zip keeps executable bits", not bad_modes, str(bad_modes))
    check("release zip uses versioned root folder",
          all(n == DIST_NAME or n.startswith(prefix) for n in names), str(names[:2]))


# ---------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dist", default=str(DIST), help="Portable package root")
    ap.add_argument("--skip-zip", action="store_true", help="Skip release zip checks")
    args = ap.parse_args()
    dist = Path(args.dist).resolve()
    if not dist.is_dir():
        print(f"ERROR: portable dist not found: {dist}", file=sys.stderr)
        return 2
    globals()["DIST"] = dist
    globals()["MACOS_DIR"] = dist / "UGENE" / "UGENE.app" / "Contents" / "MacOS"
    globals()["DIST_BRIDGE"] = dist / "UGENE" / "opencloning" / "bridge" / "oc-bridge"
    globals()["DIST_PY"] = dist / "UGENE" / "opencloning" / "runtime" / "python" / "bin" / "python3"
    globals()["DIST_SP"] = dist / "UGENE" / "opencloning" / "runtime" / "python" / "lib" / "python3.12" / "site-packages"
    globals()["DIST_VD"] = dist / "UGENE" / "opencloning" / "skill" / "vector-design" / "scripts" / "vd.py"
    globals()["DIST_LAUNCHER"] = dist / "UGENE" / "opencloning" / "launcher" / "Launcher.py"
    globals()["BRIDGE"] = globals()["DIST_BRIDGE"]
    globals()["ZIP_PATH"] = dist.parent / f"{dist.name}.zip"

    tmp = Path(tempfile.mkdtemp(prefix="oc-e2e-mac-"))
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
        if not args.skip_zip:
            test_zip()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    failed = [(n, d) for n, ok, d in RESULTS if not ok]
    print(f"\n{'=' * 60}\n{len(RESULTS) - len(failed)}/{len(RESULTS)} checks passed")
    if failed:
        print("FAILED:")
        for n, d in failed:
            print(f" - {n}: {d}")
        return 1
    print("ALL MACOS E2E TESTS PASSED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
