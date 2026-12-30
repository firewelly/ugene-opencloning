#!/usr/bin/env python
"""OpenCloning bridge for UGENE Workflow Designer.

Runs OpenCloning's FastAPI endpoints in-process (FastAPI TestClient, no
network server needed) and exposes them as a small CLI that UGENE's
"External Process" workflow elements can call.

All paths passed on the command line are resolved relative to the current
working directory (UGENE spawns external tools with its own working dir).
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
import warnings
from pathlib import Path

warnings.filterwarnings("ignore")

# Make sure the bundled runtime can print non-ASCII paths/values safely.
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def _str2bool(value) -> bool:
    if isinstance(value, bool):
        return value
    v = str(value).strip().lower()
    if v in ("1", "true", "yes", "y", "on"):
        return True
    if v in ("0", "false", "no", "n", "off", ""):
        return False
    raise argparse.ArgumentTypeError(f"Invalid boolean value: {value!r}")


class BridgeError(RuntimeError):
    """User-facing error with a non-zero exit code."""

    def __init__(self, message: str, status: int | None = None):
        super().__init__(message)
        self.status = status


def _client():
    # Imported lazily: OpenCloning pulls in pydna, biopython, primer3 etc.,
    # which takes a few seconds on first import.
    from fastapi.testclient import TestClient
    from opencloning.main import app

    return TestClient(app)


def _normalize_genbank_locus(text: str) -> tuple[str, bool]:
    """Rewrite a non-standard LOCUS line into the canonical Biopython layout.

    UGENE's GenBank writer emits e.g.
        LOCUS       pcr_template  31 bp    template linear  DNA 25-DEC-2026
    which Biopython rejects ("Could not determine molecule_type for seq_type
    template"). We rewrite it to
        LOCUS       pcr_template  31 bp    DNA     linear   UNK 01-JAN-1980
    and return (normalized_text, circular).
    """
    lines = text.splitlines()
    if not lines or not lines[0].lstrip().upper().startswith("LOCUS"):
        return text, "circular" in text[:300].lower()
    first = lines[0]
    tokens = first.split()
    name = tokens[1] if len(tokens) > 1 else "seq"
    length = next((int(t) for t in tokens[2:] if t.isdigit()), None)
    if length is None:
        origin = text.split("ORIGIN", 1)[1] if "ORIGIN" in text else ""
        length = len(re.sub(r"[^A-Za-z]", "", origin.split("//")[0]))
    circular = "circular" in first.lower()
    topology = "circular" if circular else "linear"
    clean = re.sub(r"[^A-Za-z0-9_.-]", "_", name)[:20] or "seq"
    locus = f"LOCUS       {clean:<16} {length} bp    DNA     {topology}   UNK 01-JAN-1980"
    return chr(10).join([locus] + lines[1:]), circular


def _fallback_parse(text: str, seq_format: str):
    """Permissive fallback for GenBank files that pydna's parser rejects.

    Real UGENE/ApE exports often have a non-standard LOCUS line; we normalize
    the LOCUS line and recover topology from it before handing it to Biopython.
    """
    import warnings

    from Bio import SeqIO
    from pydna.dseqrecord import Dseqrecord

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        if seq_format == "genbank":
            text, circular = _normalize_genbank_locus(text)
            records = list(SeqIO.parse(io.StringIO(text), "genbank"))
            if not circular:
                circular = "circular" in (text.splitlines() or [""])[0].lower()
            out = []
            for rec in records:
                if not rec.annotations.get("molecule_type"):
                    rec.annotations["molecule_type"] = "DNA"
                out.append(Dseqrecord(rec, circular=circular))
            return out
        records = list(SeqIO.parse(io.StringIO(text), "fasta"))
        out = []
        for rec in records:
            rec.annotations.setdefault("molecule_type", "DNA")
            out.append(Dseqrecord(rec, circular=False))
        return out


def _load_records(path: str, seq_format: str | None = None):
    """Parse a sequence file into pydna Dseqrecords."""
    from opencloning.dna_functions import custom_file_parser

    p = Path(path)
    if not p.is_file():
        raise BridgeError(f"Input file not found: {path}")
    if seq_format is None:
        ext = p.suffix.lower()
        if ext in (".fa", ".fasta", ".fna", ".fas"):
            seq_format = "fasta"
        else:
            seq_format = "genbank"
    text = p.read_text(encoding="utf-8", errors="replace")
    records = []
    try:
        records = custom_file_parser(io.StringIO(text), seq_format)
    except Exception:  # noqa: BLE001 - try the permissive fallback below
        records = []
    if not records:
        try:
            records = _fallback_parse(text, seq_format)
        except Exception as e:  # noqa: BLE001
            raise BridgeError(f"Cannot parse {path} as {seq_format}: {e}") from e
    if not records:
        raise BridgeError(f"No sequences found in {path}")
    return records


def _load_genbank(path: str):
    """Return (Dseqrecord, TextFileSequence) for the first record in *path*."""
    from opencloning.dna_functions import format_sequence_genbank

    records = _load_records(path)
    ds = records[0]
    tfs = format_sequence_genbank(ds)
    return ds, tfs


def _load_inputs(paths: list[str]):
    """Load one input file per path, assigning stable ids 1..N."""
    tfs_list = []
    for i, path in enumerate(paths, start=1):
        _, tfs = _load_genbank(path)
        tfs.id = i
        tfs_list.append(tfs)
    return tfs_list


def _post(path: str, body: dict, params: dict | None = None) -> dict:
    client = _client()
    response = client.post(path, json=body, params=params or {})
    if response.status_code != 200:
        try:
            detail = response.json().get("detail")
        except Exception:  # noqa: BLE001
            detail = response.text
        raise BridgeError(
            f"OpenCloning {path} failed (HTTP {response.status_code}): {detail}",
            status=response.status_code,
        )
    payload = response.json()
    if not isinstance(payload, dict):
        raise BridgeError(f"Unexpected response from OpenCloning {path}: {payload!r}")
    return payload


def _write_products(
    payload: dict,
    output: str | None = None,
    out_dir: str | None = None,
    prefix: str | None = None,
) -> list[dict]:
    """Write GenBank products from an OpenCloning payload to disk.

    Returns a summary list suitable for JSON output.
    """
    sequences = payload.get("sequences") or []
    if not sequences:
        raise BridgeError("OpenCloning returned no sequences")

    written: list[Path] = []
    if output:
        out_path = Path(output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        for i, seq in enumerate(sequences):
            if i == 0:
                target = out_path
            else:
                target = out_path.with_name(f"{out_path.stem}_{i + 1}{out_path.suffix or '.gb'}")
            target.write_text(seq.get("file_content") or "", encoding="utf-8")
            written.append(target)
    elif out_dir:
        od = Path(out_dir)
        od.mkdir(parents=True, exist_ok=True)
        base = prefix or "product"
        for i, seq in enumerate(sequences):
            target = od / f"{base}_{i + 1}.gb"
            target.write_text(seq.get("file_content") or "", encoding="utf-8")
            written.append(target)
    else:
        raise BridgeError("No output target: pass --output FILE or --out-dir DIR")

    from opencloning.dna_functions import read_dsrecord_from_json
    from opencloning_linkml.datamodel import TextFileSequence

    result = []
    for target, seq in zip(written, sequences):
        try:
            ds = read_dsrecord_from_json(TextFileSequence.model_validate(seq))
            name, length, circular = ds.name, len(ds), bool(ds.circular)
        except Exception:  # noqa: BLE001
            name, length, circular = None, None, None
        result.append(
            {
                "file": str(target),
                "name": name,
                "length": length,
                "circular": circular,
                "id": seq.get("id"),
            }
        )
    return result


def _dump_report(payload: dict, path: str | None):
    if not path:
        return
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")


def _summarize(payload: dict, products: list[dict], extra: dict | None = None) -> dict:
    sources = payload.get("sources") or []
    summary = {
        "ok": True,
        "products": products,
        "sources": [s.get("type") for s in sources if isinstance(s, dict)],
    }
    if extra:
        summary.update(extra)
    return summary


def cmd_doctor(_args) -> int:
    import platform

    from opencloning._version import __version__ as oc_version

    try:
        import pydna

        pydna_version = getattr(pydna, "__version__", "unknown")
    except Exception:  # noqa: BLE001
        pydna_version = None

    exe_path = Path(sys.executable).resolve()
    bundled = "runtime" in exe_path.parts and "opencloning" in exe_path.parts
    info = {
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "executable": sys.executable,
        "opencloning": oc_version,
        "pydna": pydna_version,
        "bundled": bundled,
    }
    client = _client()
    r = client.get("/version")
    info["api_version"] = r.json() if r.status_code == 200 else {"error": r.text}
    print(json.dumps(info, indent=2, ensure_ascii=False))
    return 0


def cmd_info(args) -> int:
    ds, _ = _load_genbank(args.input)
    features = []
    for f in ds.features:
        label = None
        try:
            q = f.qualifiers
            label = (q.get("label") or q.get("gene") or q.get("product") or [None])[0]
            if label is None:
                label = (q.get("note") or [None])[0]
        except Exception:  # noqa: BLE001
            pass
        loc = f.location
        features.append(
            {
                "type": f.type,
                "start": int(loc.start),
                "end": int(loc.end),
                "strand": loc.strand,
                "label": label,
            }
        )
    out = {
        "file": str(Path(args.input).resolve()),
        "name": ds.name,
        "length": len(ds),
        "circular": bool(ds.circular),
        "topology": "circular" if ds.circular else "linear",
        "features": features,
    }
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


def cmd_digest(args) -> int:
    from opencloning_linkml.datamodel import RestrictionEnzymeDigestionSource

    ds, tfs = _load_genbank(args.input)
    tfs.id = 1
    enzymes = [e.strip() for e in args.enzymes.split(",") if e.strip()]
    if not enzymes:
        raise BridgeError("--enzymes is required (comma-separated, e.g. EcoRI,BamHI)")
    source = RestrictionEnzymeDigestionSource(id=0)
    body = {"source": source.model_dump(), "sequences": [tfs.model_dump()]}
    payload = _post("/restriction", body, {"restriction_enzymes": enzymes})
    base_name = re.sub(r"[^A-Za-z0-9_.-]", "_", ds.name or Path(args.input).stem)
    prefix = args.prefix or f"{base_name}_digest"
    products = _write_products(payload, output=args.output, out_dir=args.out_dir, prefix=prefix)
    _dump_report(payload, args.report)
    extra = {"enzyme": enzymes}
    if args.report:
        extra["report"] = str(Path(args.report).resolve())
    print(json.dumps(_summarize(payload, products, extra), indent=2, ensure_ascii=False))
    return 0


def cmd_gibson(args) -> int:
    from opencloning_linkml.datamodel import GibsonAssemblySource

    tfs_list = _load_inputs(args.input)
    kwargs = {"id": 0}
    if args.name:
        kwargs["output_name"] = args.name
    source = GibsonAssemblySource(**kwargs)
    body = {"source": source.model_dump(), "sequences": [t.model_dump() for t in tfs_list]}
    params = {"minimal_homology": args.min_homology, "circular_only": bool(args.circular_only)}
    payload = _post("/gibson_assembly", body, params)
    prefix = args.prefix or (args.name or "gibson_product")
    products = _write_products(payload, output=args.output, out_dir=args.out_dir, prefix=prefix)
    _dump_report(payload, args.report)
    extra = {"method": "gibson", "inputs": [str(Path(p).resolve()) for p in args.input]}
    if args.report:
        extra["report"] = str(Path(args.report).resolve())
    print(json.dumps(_summarize(payload, products, extra), indent=2, ensure_ascii=False))
    return 0


def cmd_restriction_ligation(args) -> int:
    from opencloning_linkml.datamodel import RestrictionAndLigationSource

    tfs_list = _load_inputs(args.input)
    enzymes = [e.strip() for e in args.enzymes.split(",") if e.strip()]
    if not enzymes:
        raise BridgeError("--enzymes is required (comma-separated, e.g. BsaI)")
    kwargs = {"id": 0, "restriction_enzymes": enzymes}
    if args.name:
        kwargs["output_name"] = args.name
    source = RestrictionAndLigationSource(**kwargs)
    body = {"source": source.model_dump(), "sequences": [t.model_dump() for t in tfs_list]}
    params = {
        "circular_only": bool(args.circular_only),
        "sort_by_recognition_sites": bool(args.sort_by_recognition_sites),
    }
    payload = _post("/restriction_and_ligation", body, params)
    prefix = args.prefix or (args.name or "golden_gate_product")
    products = _write_products(payload, output=args.output, out_dir=args.out_dir, prefix=prefix)
    _dump_report(payload, args.report)
    extra = {"method": "restriction_and_ligation", "enzymes": enzymes}
    if args.report:
        extra["report"] = str(Path(args.report).resolve())
    print(json.dumps(_summarize(payload, products, extra), indent=2, ensure_ascii=False))
    return 0


def cmd_ligation(args) -> int:
    from opencloning_linkml.datamodel import LigationSource

    tfs_list = _load_inputs(args.input)
    kwargs = {"id": 0}
    if args.name:
        kwargs["output_name"] = args.name
    source = LigationSource(**kwargs)
    body = {"source": source.model_dump(), "sequences": [t.model_dump() for t in tfs_list]}
    params = {
        "blunt": bool(args.blunt),
        "allow_partial_overlap": bool(args.allow_partial_overlap),
        "circular_only": bool(args.circular_only),
    }
    payload = _post("/ligation", body, params)
    prefix = args.prefix or (args.name or "ligation_product")
    products = _write_products(payload, output=args.output, out_dir=args.out_dir, prefix=prefix)
    _dump_report(payload, args.report)
    extra = {"method": "ligation"}
    if args.report:
        extra["report"] = str(Path(args.report).resolve())
    print(json.dumps(_summarize(payload, products, extra), indent=2, ensure_ascii=False))
    return 0


def cmd_pcr(args) -> int:
    from opencloning.pydantic_models import PrimerModel
    from opencloning_linkml.datamodel import PCRSource

    _, tfs = _load_genbank(args.template)
    tfs.id = 1
    fwd = PrimerModel(sequence=args.forward, id=2, name=args.forward_name)
    rev = PrimerModel(sequence=args.reverse, id=3, name=args.reverse_name)
    kwargs = {"id": 0}
    if args.name:
        kwargs["output_name"] = args.name
    source = PCRSource(**kwargs)
    body = {
        "source": source.model_dump(),
        "sequences": [tfs.model_dump()],
        "primers": [fwd.model_dump(), rev.model_dump()],
    }
    params = {"minimal_annealing": args.min_annealing, "allowed_mismatches": args.allowed_mismatches}
    payload = _post("/pcr", body, params)
    prefix = args.prefix or "pcr_product"
    products = _write_products(payload, output=args.output, out_dir=args.out_dir, prefix=prefix)
    _dump_report(payload, args.report)
    extra = {"method": "pcr"}
    if args.report:
        extra["report"] = str(Path(args.report).resolve())
    print(json.dumps(_summarize(payload, products, extra), indent=2, ensure_ascii=False))
    return 0


def _assembly_from_source(args, source_cls, endpoint, params, method, default_prefix):
    tfs_list = _load_inputs(args.input)
    kwargs = {"id": 0}
    if getattr(args, "name", None):
        kwargs["output_name"] = args.name
    source = source_cls(**kwargs)
    body = {"source": source.model_dump(), "sequences": [t.model_dump() for t in tfs_list]}
    payload = _post(endpoint, body, params)
    prefix = args.prefix or (args.name or default_prefix)
    products = _write_products(payload, output=args.output, out_dir=args.out_dir, prefix=prefix)
    _dump_report(payload, args.report)
    extra = {"method": method, "inputs": [str(Path(p).resolve()) for p in args.input]}
    if args.report:
        extra["report"] = str(Path(args.report).resolve())
    print(json.dumps(_summarize(payload, products, extra), indent=2, ensure_ascii=False))
    return 0


def cmd_homologous_recombination(args) -> int:
    from opencloning_linkml.datamodel import HomologousRecombinationSource

    if len(args.input) != 2:
        raise BridgeError("homologous-recombination requires exactly two --input files: template then insert")
    return _assembly_from_source(
        args,
        HomologousRecombinationSource,
        "/homologous_recombination",
        {"minimal_homology": args.min_homology},
        "homologous_recombination",
        "hr_product",
    )


def cmd_in_fusion(args) -> int:
    from opencloning_linkml.datamodel import InFusionSource

    return _assembly_from_source(
        args,
        InFusionSource,
        "/gibson_assembly",
        {"minimal_homology": args.min_homology, "circular_only": bool(args.circular_only)},
        "in_fusion",
        "in_fusion_product",
    )


def cmd_in_vivo(args) -> int:
    from opencloning_linkml.datamodel import InVivoAssemblySource

    return _assembly_from_source(
        args,
        InVivoAssemblySource,
        "/gibson_assembly",
        {"minimal_homology": args.min_homology, "circular_only": bool(args.circular_only)},
        "in_vivo_assembly",
        "in_vivo_product",
    )


def cmd_gateway(args) -> int:
    from opencloning_linkml.datamodel import GatewaySource

    tfs_list = _load_inputs(args.input)
    kwargs = {"id": 0, "reaction_type": args.reaction_type, "greedy": bool(args.greedy)}
    if args.name:
        kwargs["output_name"] = args.name
    source = GatewaySource(**kwargs)
    body = {"source": source.model_dump(), "sequences": [t.model_dump() for t in tfs_list]}
    params = {"circular_only": bool(args.circular_only), "only_multi_site": bool(args.only_multi_site)}
    payload = _post("/gateway", body, params)
    prefix = args.prefix or (args.name or f"gateway_{args.reaction_type.lower()}_product")
    products = _write_products(payload, output=args.output, out_dir=args.out_dir, prefix=prefix)
    _dump_report(payload, args.report)
    extra = {
        "method": f"gateway_{args.reaction_type}",
        "inputs": [str(Path(p).resolve()) for p in args.input],
    }
    if args.report:
        extra["report"] = str(Path(args.report).resolve())
    print(json.dumps(_summarize(payload, products, extra), indent=2, ensure_ascii=False))
    return 0


def cmd_crispr(args) -> int:
    from opencloning.pydantic_models import PrimerModel
    from opencloning_linkml.datamodel import CRISPRSource

    if len(args.input) != 2:
        raise BridgeError("crispr requires exactly two --input files: template then insert")
    tfs_list = _load_inputs(args.input)
    kwargs = {"id": 0}
    if args.name:
        kwargs["output_name"] = args.name
    source = CRISPRSource(**kwargs)
    guides = [
        PrimerModel(sequence=g, id=100 + i, name=f"guide_{i + 1}").model_dump()
        for i, g in enumerate(args.guide)
    ]
    body = {"source": source.model_dump(), "sequences": [t.model_dump() for t in tfs_list], "guides": guides}
    payload = _post("/crispr", body, {"minimal_homology": args.min_homology})
    prefix = args.prefix or (args.name or "crispr_product")
    products = _write_products(payload, output=args.output, out_dir=args.out_dir, prefix=prefix)
    _dump_report(payload, args.report)
    extra = {
        "method": "crispr_hdr",
        "guides": list(args.guide),
        "inputs": [str(Path(p).resolve()) for p in args.input],
    }
    if args.report:
        extra["report"] = str(Path(args.report).resolve())
    print(json.dumps(_summarize(payload, products, extra), indent=2, ensure_ascii=False))
    return 0


def cmd_cre_lox(args) -> int:
    from opencloning_linkml.datamodel import CreLoxRecombinationSource

    tfs_list = _load_inputs(args.input)
    kwargs = {"id": 0}
    if args.name:
        kwargs["output_name"] = args.name
    source = CreLoxRecombinationSource(**kwargs)
    body = {"source": source.model_dump(), "sequences": [t.model_dump() for t in tfs_list]}
    payload = _post("/cre_lox_recombination", body)
    prefix = args.prefix or (args.name or "cre_lox_product")
    products = _write_products(payload, output=args.output, out_dir=args.out_dir, prefix=prefix)
    _dump_report(payload, args.report)
    extra = {"method": "cre_lox", "inputs": [str(Path(p).resolve()) for p in args.input]}
    if args.report:
        extra["report"] = str(Path(args.report).resolve())
    print(json.dumps(_summarize(payload, products, extra), indent=2, ensure_ascii=False))
    return 0


def _load_query(path: str, seq_id: int, location: str | None = None, forward: bool = True) -> dict:
    ds, tfs = _load_genbank(path)
    tfs.id = seq_id
    if not location:
        location = f"1..{len(ds)}"
    elif ".." not in location and "-" in location:
        a, b = location.split("-", 1)
        location = f"{a}..{b}"
    return {"sequence": tfs.model_dump(), "location": location, "forward_orientation": bool(forward)}


def _split_part_spec(spec: str) -> tuple[str, str | None, bool]:
    rev = spec.endswith("!r")
    if rev:
        spec = spec[:-2]
    if "@" in spec:
        path, loc = spec.rsplit("@", 1)
    else:
        path, loc = spec, None
    return path, loc, not rev


def cmd_primers(args) -> int:
    mode = args.mode
    nc = {"simple-pair": "simple_pair", "gibson": "gibson_assembly", "homologous-recombination": "homologous_recombination"}[mode]
    body: dict = {}
    params: dict = {"minimal_hybridization_length": args.min_hybridization, "target_tm": args.target_tm}
    homology_length = args.homology_length
    if mode == "simple-pair":
        if len(args.template) != 1 or not args.region:
            raise BridgeError("primers --mode simple-pair requires exactly one --template FILE and --region START..END")
        query = _load_query(args.template[0], 1, args.region, forward=not args.reverse)
        body = {"pcr_template": query, "spacers": args.spacer or None}
        if args.left_enzyme:
            params["left_enzyme"] = args.left_enzyme
        if args.right_enzyme:
            params["right_enzyme"] = args.right_enzyme
        if args.left_enzyme_inverted:
            params["left_enzyme_inverted"] = True
        if args.right_enzyme_inverted:
            params["right_enzyme_inverted"] = True
        if args.filler_bases:
            params["filler_bases"] = args.filler_bases
    elif mode == "gibson":
        if not args.template:
            raise BridgeError("primers --mode gibson requires at least one --template FILE[@START..END][!r]")
        queries = []
        for i, spec in enumerate(args.template, start=1):
            path, loc, forward = _split_part_spec(spec)
            queries.append(_load_query(path, i, loc, forward=forward))
        if homology_length is None:
            homology_length = 40
        body = {"pcr_templates": queries, "spacers": args.spacer or None}
        params.update({"homology_length": homology_length, "circular": bool(args.circular)})
    else:  # homologous-recombination
        if len(args.template) != 1 or not args.target:
            raise BridgeError(
                "primers --mode homologous-recombination requires --template FILE --target FILE "
                "(plus optional --region / --target-region)"
            )
        if homology_length is None:
            homology_length = 40
        q1 = _load_query(args.template[0], 1, args.region, forward=not args.reverse)
        q2 = _load_query(args.target, 2, args.target_region, forward=True)
        body = {"pcr_template": q1, "homologous_recombination_target": q2, "spacers": args.spacer or None}
        params.update({"homology_length": homology_length})

    payload = _post(f"/primer_design/{nc}", body, params)
    primers = []
    for p in payload.get("primers", []):
        if isinstance(p, dict):
            primers.append({"id": p.get("id"), "name": p.get("name"), "sequence": p.get("sequence")})
        else:
            primers.append(None)
    out = {"ok": True, "method": f"primer_design_{nc}", "primers": primers}
    if args.output:
        p = Path(args.output)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
        out["output"] = str(p.resolve())
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="oc-bridge",
        description="OpenCloning bridge for UGENE (runs OpenCloning endpoints in-process).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("doctor", help="Check bundled runtime and OpenCloning API")
    p.set_defaults(func=cmd_doctor)

    p = sub.add_parser("info", help="Print a JSON summary of a GenBank/FASTA file")
    p.add_argument("input")
    p.set_defaults(func=cmd_info)

    p = sub.add_parser("digest", help="Restriction digest")
    p.add_argument("--input", required=True)
    p.add_argument("--enzymes", required=True, help="Comma-separated enzyme names, e.g. EcoRI,BamHI")
    p.add_argument("--output")
    p.add_argument("--out-dir")
    p.add_argument("--prefix")
    p.add_argument("--report")
    p.set_defaults(func=cmd_digest)

    p = sub.add_parser("gibson", help="Gibson assembly")
    p.add_argument("--input", action="append", required=True)
    p.add_argument("--output")
    p.add_argument("--out-dir")
    p.add_argument("--prefix")
    p.add_argument("--name", help="Output sequence name")
    p.add_argument("--min-homology", type=int, default=40)
    p.add_argument("--circular-only", nargs="?", const=True, default=False, type=_str2bool)
    p.add_argument("--report")
    p.set_defaults(func=cmd_gibson)

    p = sub.add_parser("restriction-ligation", help="Restriction + ligation (Golden Gate)")
    p.add_argument("--input", action="append", required=True)
    p.add_argument("--enzymes", required=True)
    p.add_argument("--output")
    p.add_argument("--out-dir")
    p.add_argument("--prefix")
    p.add_argument("--name")
    p.add_argument("--circular-only", nargs="?", const=True, default=False, type=_str2bool)
    p.add_argument("--sort-by-recognition-sites", nargs="?", const=True, default=False, type=_str2bool)
    p.add_argument("--report")
    p.set_defaults(func=cmd_restriction_ligation)

    p = sub.add_parser("ligation", help="Ligation")
    p.add_argument("--input", action="append", required=True)
    p.add_argument("--output")
    p.add_argument("--out-dir")
    p.add_argument("--prefix")
    p.add_argument("--name")
    p.add_argument("--blunt", nargs="?", const=True, default=False, type=_str2bool)
    p.add_argument("--allow-partial-overlap", nargs="?", const=True, default=False, type=_str2bool)
    p.add_argument("--circular-only", nargs="?", const=True, default=False, type=_str2bool)
    p.add_argument("--report")
    p.set_defaults(func=cmd_ligation)

    p = sub.add_parser("pcr", help="In-silico PCR")
    p.add_argument("--template", required=True)
    p.add_argument("--forward", required=True)
    p.add_argument("--reverse", required=True)
    p.add_argument("--forward-name", default="forward")
    p.add_argument("--reverse-name", default="reverse")
    p.add_argument("--min-annealing", type=int, default=14)
    p.add_argument("--allowed-mismatches", type=int, default=0)
    p.add_argument("--name")
    p.add_argument("--output")
    p.add_argument("--out-dir")
    p.add_argument("--prefix")
    p.add_argument("--report")
    p.set_defaults(func=cmd_pcr)

    p = sub.add_parser("homologous-recombination", help="Homologous recombination (template + insert)")
    p.add_argument("--input", action="append", required=True, help="Two inputs: template then insert")
    p.add_argument("--output")
    p.add_argument("--out-dir")
    p.add_argument("--prefix")
    p.add_argument("--name")
    p.add_argument("--min-homology", type=int, default=40)
    p.add_argument("--report")
    p.set_defaults(func=cmd_homologous_recombination)

    p = sub.add_parser("in-fusion", help="In-Fusion assembly")
    p.add_argument("--input", action="append", required=True)
    p.add_argument("--output")
    p.add_argument("--out-dir")
    p.add_argument("--prefix")
    p.add_argument("--name")
    p.add_argument("--min-homology", type=int, default=15)
    p.add_argument("--circular-only", nargs="?", const=True, default=False, type=_str2bool)
    p.add_argument("--report")
    p.set_defaults(func=cmd_in_fusion)

    p = sub.add_parser("in-vivo", help="In vivo assembly")
    p.add_argument("--input", action="append", required=True)
    p.add_argument("--output")
    p.add_argument("--out-dir")
    p.add_argument("--prefix")
    p.add_argument("--name")
    p.add_argument("--min-homology", type=int, default=40)
    p.add_argument("--circular-only", nargs="?", const=True, default=False, type=_str2bool)
    p.add_argument("--report")
    p.set_defaults(func=cmd_in_vivo)

    p = sub.add_parser("gateway", help="Gateway BP/LR reaction")
    p.add_argument("--input", action="append", required=True)
    p.add_argument("--reaction-type", choices=["BP", "LR"], default="BP")
    p.add_argument("--greedy", nargs="?", const=True, default=False, type=_str2bool)
    p.add_argument("--circular-only", nargs="?", const=True, default=False, type=_str2bool)
    p.add_argument("--only-multi-site", nargs="?", const=True, default=False, type=_str2bool)
    p.add_argument("--output")
    p.add_argument("--out-dir")
    p.add_argument("--prefix")
    p.add_argument("--name")
    p.add_argument("--report")
    p.set_defaults(func=cmd_gateway)

    p = sub.add_parser("crispr", help="CRISPR homology-directed repair (template + insert + guide)")
    p.add_argument("--input", action="append", required=True, help="Two inputs: template then insert")
    p.add_argument("--guide", action="append", required=True, help="Guide RNA sequence (repeat for multiple guides)")
    p.add_argument("--min-homology", type=int, default=40)
    p.add_argument("--output")
    p.add_argument("--out-dir")
    p.add_argument("--prefix")
    p.add_argument("--name")
    p.add_argument("--report")
    p.set_defaults(func=cmd_crispr)

    p = sub.add_parser("cre-lox", help="Cre/Lox recombination")
    p.add_argument("--input", action="append", required=True)
    p.add_argument("--output")
    p.add_argument("--out-dir")
    p.add_argument("--prefix")
    p.add_argument("--name")
    p.add_argument("--report")
    p.set_defaults(func=cmd_cre_lox)

    p = sub.add_parser("primers", help="Design cloning primers (simple-pair / gibson / homologous-recombination)")
    p.add_argument("--mode", choices=["simple-pair", "gibson", "homologous-recombination"], required=True)
    p.add_argument("--template", action="append", default=[], help="simple-pair: FILE; gibson: FILE[@START..END][!r] repeated; HR: template FILE")
    p.add_argument("--region", default=None, help="Region in OpenCloning format, e.g. 5..44 (simple-pair / HR template)")
    p.add_argument("--target", default=None, help="HR target file")
    p.add_argument("--target-region", default=None)
    p.add_argument("--reverse", action="store_true", help="simple-pair / HR template reverse orientation")
    p.add_argument("--left-enzyme", default=None)
    p.add_argument("--right-enzyme", default=None)
    p.add_argument("--left-enzyme-inverted", action="store_true")
    p.add_argument("--right-enzyme-inverted", action="store_true")
    p.add_argument("--filler-bases", default="TTT")
    p.add_argument("--spacer", action="append", default=None)
    p.add_argument("--homology-length", type=int, default=None)
    p.add_argument("--min-hybridization", type=int, default=18)
    p.add_argument("--target-tm", type=float, default=60)
    p.add_argument("--circular", nargs="?", const=True, default=False, type=_str2bool)
    p.add_argument("--output", help="Write primers JSON to this file")
    p.set_defaults(func=cmd_primers)

    from send_web import add_send_web_parser

    add_send_web_parser(sub)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except BridgeError as e:
        print(json.dumps({"ok": False, "error": str(e)}, ensure_ascii=False), file=sys.stderr)
        return 2 if e.status is None else 1
    except Exception as e:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": f"{type(e).__name__}: {e}"}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
