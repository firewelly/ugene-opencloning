#!/usr/bin/env python
"""Generate the OpenCloning workflow templates (.uwl) under config/workflows/.

The generated workflows are wired to the external-tool workers defined in
config/ExternalToolConfig/*.etc. Each workflow declares a wizard so users only
need to pick input fragment file(s) and parameters and hit Run.

Usage: runtime/python/python.exe scripts/generate_workflows.py
"""

from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "config" / "workflows"


def lit(v) -> str:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    return '"' + str(v).replace('"', "'") + '"'


def render_workflow(spec: dict) -> str:
    n = spec["n_inputs"]
    actor = spec["actor_id"]
    read_ids = [f"read-frag{i}" for i in range(1, n + 1)]
    writer = spec.get("writer", True)
    lines: list[str] = []
    lines.append("#@UGENE_WORKFLOW")
    lines.append(f"#{spec['summary']}")
    lines.append("")
    lines.append(f'workflow "{spec["title"]}" {{')

    # read actors
    for i, rid in enumerate(read_ids, start=1):
        lines += [
            f"    {rid} {{",
            "        type:read-sequence;",
            f'        name:"Read {"fragment" if spec["kind"] != "pcr" else "template"} {i}";',
            "        merge-gap:10;",
            "        mode:0;",
            "    }",
        ]
    # worker actor
    lines += [
        f"    {actor} {{",
        f"        type:{spec['worker_type']};",
        f'        name:"{spec["worker_name"]}";',
    ]
    for k, v in spec.get("params", []):
        lines.append(f"        {k}:{lit(v)};")
    lines.append("    }")
    if writer:
        lines += [
            "    write-product {",
            "        type:write-sequence;",
            '        name:"Write product";',
            "        document-format:genbank;",
            "        write-mode:2;",
            "        accumulate:false;",
            f"        url-out:{spec['default_out']};",
            "    }",
        ]

    # dataflow links
    lines.append("")
    for i, rid in enumerate(read_ids, start=1):
        lines.append(f"    {rid}.sequence->{actor}.in{i}.sequence")
        lines.append(f"    {rid}.annotations->{actor}.in{i}.annotations")
    if writer:
        lines.append(f"    {actor}.sequence->write-product.in-sequence.sequence")
        lines.append(f"    {actor}.annotations->write-product.in-sequence.annotations")

    # metadata
    lines.append("")
    lines.append("    .meta {")
    lines.append("        visual {")
    y0 = -645
    for i, rid in enumerate(read_ids, start=1):
        lines += [
            f"            {rid} {{",
            f'                pos:"-720 {y0 + (i - 1) * 180}";',
            "                style:ext;",
            '                bg-color-ext:"0 128 128 64";',
            "                out-sequence.angle:360;",
            "            }",
        ]
    cy = y0 + ((n - 1) * 180) // 2
    lines += [
        f"            {actor} {{",
        f'                pos:"-360 {cy}";',
        "                style:ext;",
        '                bg-color-ext:"0 96 128 64";',
    ]
    for i in range(1, n + 1):
        lines.append(f"                in{i}.angle:180;")
    lines += ["            }"]
    if writer:
        lines += [
            "            write-product {",
            f'                pos:"-60 {cy}";',
            "                style:ext;",
            '                bg-color-ext:"0 128 128 64";',
            "                in-sequence.angle:180;",
            "            }",
        ]
    lines.append("        }")

    # wizard
    lines += [
        "        wizard {",
        f'            name:"{spec["wizard_name"]}";',
        "            auto-run: true;",
    ]
    page_id = 1
    for i, rid in enumerate(read_ids, start=1):
        lines += [
            "            page {",
            f"                id:{page_id};",
            f"                next:{page_id + 1};",
            f'                title:"{spec["input_titles"][i - 1]}";',
            "                parameters-area {",
            f"                    {rid}.url-in {{",
            "                        type:datasets;",
            "                    }",
            "                }",
            "            }",
        ]
        page_id += 1
    # params/output page
    lines += [
        "            page {",
        f"                id:{page_id};",
        f'                title:"{"Parameters & output" if writer else "Parameters"}";',
        "                parameters-area {",
        "                    group {",
        f'                        title:"OpenCloning settings";',
        "                        label-size:160;",
    ]
    for param_ref, label in spec["wizard_params"]:
        lines += [
            f"                        {param_ref} {{",
            f'                            label:"{label}";',
            "                        }",
        ]
    if writer:
        lines += [
            "                        write-product.url-out {",
            f'                            label:"{spec["output_label"]}";',
            "                        }",
        ]
    lines += [
        "                    }",
        "                }",
        "            }",
        "        }",
        "    }",
        "}",
        "",
    ]
    return "\n".join(lines)


SPECS = [
    dict(
        filename="01_gibson_2frag.uwl",
        title="OpenCloning Gibson Assembly (2 fragments)",
        summary="Assemble two GenBank fragments with OpenCloning Gibson assembly. Pick two fragments sharing terminal homology, set homology length / circular-only / product name, and get a GenBank product.",
        kind="gibson",
        n_inputs=2,
        input_titles=["Fragment 1 (GenBank)", "Fragment 2 (GenBank)"],
        worker_type="oc_gibson",
        actor_id="oc-gibson",
        worker_name="OpenCloning Gibson Assembly",
        params=[("min-homology", 40), ("circular-only", True), ("product-name", "OpenCloning_Gibson_product")],
        wizard_params=[
            ("oc-gibson.min-homology", "Minimal homology (bp)"),
            ("oc-gibson.circular-only", "Only circular products"),
            ("oc-gibson.product-name", "Product name"),
        ],
        writer=True,
        output_label="Assembled plasmid (GenBank)",
        default_out="gibson_product.gb",
        wizard_name="OpenCloning Gibson Assembly Wizard",
    ),
    dict(
        filename="02_gibson_3frag.uwl",
        title="OpenCloning Gibson Assembly (3 fragments)",
        summary="Assemble three GenBank fragments with OpenCloning Gibson assembly (in the order Fragment 1 -> 2 -> 3).",
        kind="gibson",
        n_inputs=3,
        input_titles=["Fragment 1 (GenBank)", "Fragment 2 (GenBank)", "Fragment 3 (GenBank)"],
        worker_type="oc_gibson3",
        actor_id="oc-gibson",
        worker_name="OpenCloning Gibson Assembly (3 fragments)",
        params=[("min-homology", 40), ("circular-only", True), ("product-name", "OpenCloning_Gibson3_product")],
        wizard_params=[
            ("oc-gibson.min-homology", "Minimal homology (bp)"),
            ("oc-gibson.circular-only", "Only circular products"),
            ("oc-gibson.product-name", "Product name"),
        ],
        writer=True,
        output_label="Assembled plasmid (GenBank)",
        default_out="gibson3_product.gb",
        wizard_name="OpenCloning Gibson Assembly (3 fragments) Wizard",
    ),
    dict(
        filename="03_golden_gate_2frag.uwl",
        title="OpenCloning Golden Gate (2 fragments)",
        summary="Assemble two GenBank fragments with OpenCloning restriction-ligation (Golden Gate). Set enzyme(s), circular-only, preference for loss of recognition sites and product name.",
        kind="golden_gate",
        n_inputs=2,
        input_titles=["Fragment 1 (GenBank)", "Fragment 2 (GenBank)"],
        worker_type="oc_golden_gate",
        actor_id="oc-gg",
        worker_name="OpenCloning Golden Gate",
        params=[
            ("enzymes", "BsaI"),
            ("circular-only", True),
            ("sort-by-recognition-sites", True),
            ("product-name", "OpenCloning_GoldenGate_product"),
        ],
        wizard_params=[
            ("oc-gg.enzymes", "Enzymes (comma-separated)"),
            ("oc-gg.circular-only", "Only circular products"),
            ("oc-gg.sort-by-recognition-sites", "Prefer products without enzyme sites"),
            ("oc-gg.product-name", "Product name"),
        ],
        writer=True,
        output_label="Assembled plasmid (GenBank)",
        default_out="golden_gate_product.gb",
        wizard_name="OpenCloning Golden Gate Wizard",
    ),
    dict(
        filename="04_golden_gate_3frag.uwl",
        title="OpenCloning Golden Gate (3 fragments)",
        summary="Assemble three GenBank fragments with OpenCloning restriction-ligation (Golden Gate).",
        kind="golden_gate",
        n_inputs=3,
        input_titles=["Fragment 1 (GenBank)", "Fragment 2 (GenBank)", "Fragment 3 (GenBank)"],
        worker_type="oc_golden_gate3",
        actor_id="oc-gg",
        worker_name="OpenCloning Golden Gate (3 fragments)",
        params=[
            ("enzymes", "BsaI"),
            ("circular-only", True),
            ("sort-by-recognition-sites", True),
            ("product-name", "OpenCloning_GoldenGate3_product"),
        ],
        wizard_params=[
            ("oc-gg.enzymes", "Enzymes (comma-separated)"),
            ("oc-gg.circular-only", "Only circular products"),
            ("oc-gg.sort-by-recognition-sites", "Prefer products without enzyme sites"),
            ("oc-gg.product-name", "Product name"),
        ],
        writer=True,
        output_label="Assembled plasmid (GenBank)",
        default_out="golden_gate3_product.gb",
        wizard_name="OpenCloning Golden Gate (3 fragments) Wizard",
    ),
    dict(
        filename="05_pcr.uwl",
        title="OpenCloning PCR",
        summary="Run in-silico PCR with OpenCloning. Pick a GenBank template, enter forward/reverse primers (5'->3'), annealing length and product name.",
        kind="pcr",
        n_inputs=1,
        input_titles=["Template (GenBank)"],
        worker_type="oc_pcr",
        actor_id="oc-pcr",
        worker_name="OpenCloning PCR",
        params=[("min-annealing", 14), ("product-name", "OpenCloning_PCR_product")],
        wizard_params=[
            ("oc-pcr.forward", "Forward primer (5'->3')"),
            ("oc-pcr.reverse", "Reverse primer (5'->3')"),
            ("oc-pcr.min-annealing", "Minimal annealing (bp)"),
            ("oc-pcr.product-name", "Product name"),
        ],
        writer=True,
        output_label="PCR product (GenBank)",
        default_out="pcr_product.gb",
        wizard_name="OpenCloning PCR Wizard",
    ),
    dict(
        filename="06_restriction_digest.uwl",
        title="OpenCloning Restriction Digest",
        summary="Digest a GenBank plasmid/fragment with OpenCloning and write every fragment as GenBank into an output folder.",
        kind="digest",
        n_inputs=1,
        input_titles=["Input plasmid / fragment (GenBank)"],
        worker_type="oc_digest",
        actor_id="oc-digest",
        worker_name="OpenCloning Restriction Digest",
        params=[("enzymes", "EcoRI")],
        wizard_params=[
            ("oc-digest.enzymes", "Enzymes (comma-separated)"),
            ("oc-digest.out-dir", "Output folder"),
        ],
        writer=False,
        default_out="",
        output_label="",
        wizard_name="OpenCloning Restriction Digest Wizard",
    ),
    dict(
        filename="07_in_fusion_2frag.uwl",
        title="OpenCloning In-Fusion Assembly (2 fragments)",
        summary="Assemble two GenBank fragments with OpenCloning In-Fusion assembly. Pick two fragments sharing terminal homology (default 15 bp), set homology length / circular-only / product name, and get a GenBank product.",
        kind="in_fusion",
        n_inputs=2,
        input_titles=["Fragment 1 (GenBank)", "Fragment 2 (GenBank)"],
        worker_type="oc_infusion",
        actor_id="oc-infusion",
        worker_name="OpenCloning In-Fusion Assembly",
        params=[("min-homology", 15), ("circular-only", True), ("product-name", "OpenCloning_InFusion_product")],
        wizard_params=[
            ("oc-infusion.min-homology", "Minimal homology (bp)"),
            ("oc-infusion.circular-only", "Only circular products"),
            ("oc-infusion.product-name", "Product name"),
        ],
        writer=True,
        output_label="Assembled plasmid (GenBank)",
        default_out="in_fusion_product.gb",
        wizard_name="OpenCloning In-Fusion Assembly Wizard",
    ),
    dict(
        filename="08_homologous_recombination.uwl",
        title="OpenCloning Homologous Recombination",
        summary="Insert a donor sequence into a linear/circular template by OpenCloning homologous recombination. Pick template and insert/donor files sharing homology arms, set minimal homology length / product name, and get a GenBank product.",
        kind="homologous_recombination",
        n_inputs=2,
        input_titles=["Template / flanking sequence (GenBank)", "Insert / donor (GenBank)"],
        worker_type="oc_hr",
        actor_id="oc-hr",
        worker_name="OpenCloning Homologous Recombination",
        params=[("min-homology", 40), ("product-name", "OpenCloning_HR_product")],
        wizard_params=[
            ("oc-hr.min-homology", "Minimal homology (bp)"),
            ("oc-hr.product-name", "Product name"),
        ],
        writer=True,
        output_label="Recombined product (GenBank)",
        default_out="hr_product.gb",
        wizard_name="OpenCloning Homologous Recombination Wizard",
    ),
    dict(
        filename="09_gateway.uwl",
        title="OpenCloning Gateway (BP/LR)",
        summary="Run an OpenCloning Gateway BP or LR reaction. Pick the two substrate GenBank files, set reaction type (BP or LR), circular-only / only-multi-site filters and product name.",
        kind="gateway",
        n_inputs=2,
        input_titles=["Input 1: attB PCR product / attL entry clone (GenBank)", "Input 2: attP donor / attR destination (GenBank)"],
        worker_type="oc_gateway",
        actor_id="oc-gateway",
        worker_name="OpenCloning Gateway (BP/LR)",
        params=[
            ("reaction-type", "BP"),
            ("circular-only", False),
            ("only-multi-site", False),
            ("product-name", "OpenCloning_Gateway_product"),
        ],
        wizard_params=[
            ("oc-gateway.reaction-type", "Gateway reaction (BP or LR)"),
            ("oc-gateway.circular-only", "Only circular products"),
            ("oc-gateway.only-multi-site", "Only multi-site products"),
            ("oc-gateway.product-name", "Product name"),
        ],
        writer=True,
        output_label="Gateway product (GenBank)",
        default_out="gateway_product.gb",
        wizard_name="OpenCloning Gateway Wizard",
    ),
    dict(
        filename="10_crispr_hdr.uwl",
        title="OpenCloning CRISPR HDR",
        summary="Perform CRISPR homology-directed repair in silico with OpenCloning. Pick a linear template locus and a donor/insert with homology arms, enter the guide RNA spacer sequence and minimal homology length.",
        kind="crispr_hdr",
        n_inputs=2,
        input_titles=["Template / genome locus (GenBank)", "Donor / insert with homology arms (GenBank)"],
        worker_type="oc_crispr",
        actor_id="oc-crispr",
        worker_name="OpenCloning CRISPR HDR",
        params=[("guide", ""), ("min-homology", 40), ("product-name", "OpenCloning_CRISPR_product")],
        wizard_params=[
            ("oc-crispr.guide", "Guide RNA spacer (5'->3')"),
            ("oc-crispr.min-homology", "Minimal homology (bp)"),
            ("oc-crispr.product-name", "Product name"),
        ],
        writer=True,
        output_label="Edited product (GenBank)",
        default_out="crispr_product.gb",
        wizard_name="OpenCloning CRISPR HDR Wizard",
    ),
]


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for old in OUT_DIR.glob("*.uwl"):
        old.unlink()
    for spec in SPECS:
        path = OUT_DIR / spec["filename"]
        path.write_text(render_workflow(spec), encoding="utf-8", newline="\n")
        print("generated", path.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
