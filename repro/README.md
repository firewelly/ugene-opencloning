# Survey of Vector Construction in Published Literature + Hands-On Reproduction with the UGENE × OpenCloning Portable Package

Date: 2026-12-28  
Version used: `D:\bin\ugene\ugene-opencloning\dist\UGENE-OpenCloning-Portable` (UGENE 53.1 + OpenCloning 3.5.0 portable package)

---

## 1. Published-Literature Survey: Vector/Gene Construction Methods in Paper Protocols

Search source: Europe PMC / PMC open-access full text (2026-12-28). The five papers below are all directly available in full text, and their Methods sections contain reasonably complete vector-construction workflows; paper 1 was selected as the actual reproduction target because it provides all primer, gene, and protein sequences.

| # | Paper | Open access / DOI | Key construction-method points |
|---|---|---|---|
| 1 | Kim YH, Lee SA, Kim JE, Cha M, Jo J, Lee KJ, Kim SJ. **Molecular Cloning, Biochemical Characterization, and Structural Insights into a Flavonoid-Associated Class II 4-Coumarate:CoA Ligase from *Sageretia thea***. *J Microbiol Biotechnol* 2026;36:e2604014. | [PMC13341628](https://pmc.ncbi.nlm.nih.gov/articles/PMC13341628/) · [DOI 10.4014/jmb.2604.04014](https://doi.org/10.4014/jmb.2604.04014) | **pET-28a(+) + Gibson Assembly**: The codon-optimized St4CL1 gene (Table S3, 1629 bp, 542 aa) and the vector backbone were amplified with 4 primers (Table S2), then Gibson-assembled into pET28-St4CL-His (C-terminal His tag); the primer, gene, and protein sequences are all available in the supplementary materials. |
| 2 | Weiss F, Hönikl AK, Hatzl AM, Holzschuster V, Glieder A, Rieder L. **Primer-based cloning strategies for expression plasmid modification**. *MethodsX* 2026. | [PMC13756174](https://pmc.ncbi.nlm.nih.gov/articles/PMC13756174/) · [DOI 10.1016/j.mex.2026.104227](https://doi.org/10.1016/j.mex.2026.104227) | Uses PCR-linearized plasmid + **Gibson Assembly + single-stranded oligonucleotide primers** for three types of modification: site-directed mutagenesis, replacement of ~60–70 bp regions, and gene truncation; primer Tm is ~58 °C, and mutagenesis/bridging primers can be designed; the workflow is demonstrated using a Komagataella phaffii expression plasmid. |
| 3 | Wu C. **Generation of full-length wild-type and mutated *futsch* transgenes in *Drosophila*—efficient Gibson Assembly of ultra-large cDNAs**. *Fly* 2026. | [PMC13556936](https://pmc.ncbi.nlm.nih.gov/articles/PMC13556936/) · [DOI 10.1080/19336934.2026.2719251](https://doi.org/10.1080/19336934.2026.2719251) | **Multi-fragment Gibson assembly of ultra-long cDNA**: pWU5-1 cloning vector + ~30–40 bp overlapping fragments to assemble full-length futsch cDNA, then subcloned into pUAST-attB; Table 1 lists the primers used; the paper also summarizes codon/linker design lessons for avoiding mismatches at Gibson junctions. |
| 4 | Gonzalez Somermeyer L, Perfilov MM, Gao F, et al. **pCORE, a set of open modular plasmids compatible with golden gate assembly**. *Sci Rep* 2026. | [PMC13719502](https://pmc.ncbi.nlm.nih.gov/articles/PMC13719502/) · [DOI 10.1038/s41598-026-66483-4](https://doi.org/10.1038/s41598-026-66483-4) | **Modular Golden Gate (MoClo)**: Uses SapI recognition sites and specific sticky ends (ACC/GTA, GTA/AAT, AAT/ACC) for single-tube restriction-ligation assembly of origins of replication (pUC/pBR322/p15A/pSC101), resistance cassettes (Kan/Amp/Spec/Chl/Zeo), and color-marker cassettes; Table 2 lists the PCR primers, and template plasmids are listed by Addgene number. |
| 5 | Seong MJ, Shin J, Lee DH. **Protocol for connector-enabled multigene pathway assembly using Golden Gate Assembly and yeast recombination**. *STAR Protocols* 2026. | [PMC13312114](https://pmc.ncbi.nlm.nih.gov/articles/PMC13312114/) · [DOI 10.1016/j.xpro.2026.104648](https://doi.org/10.1016/j.xpro.2026.104648) | **Golden Gate (BsaI/BsmBI) + yeast homologous recombination**: First assemble connector-bearing transcription-unit fragments by Golden Gate, then co-transform them with a NotI-linearized destination vector into yeast to complete multigene pathway assembly; includes tables of double-stranded oligos, primers, and reaction setups. |

> Reason for choosing paper 1 for reproduction: it publishes the complete gene sequence (Table S3), 4 cloning primers (Table S2), and protein sequence (Table S4); the vector is standard pET-28a(+) (5369 bp, available from a public NCBI record), so every step can be independently verified.

---

## 2. Reproduced Paper Method (Kim et al. 2026)

- Vector: **pET-28a(+)**, 5369 bp (T7 promoter → lac operator → RBS → NdeI/NheI/BamHI/EcoRI/SacI/SalI/HindIII/NotI/XhoI MCS → C-terminal His tag → T7 terminator; KanR resistance).
- Insert gene: **St4CL1** (codon-optimized, 1629 bp, including start ATG and stop TAA; translates to 542 aa, consistent with Table S4).
- 4 primers (Table S2, full sequences after joining wrapped table lines):
  - `pET28a_Vector_F` (29 nt): `GGTAGCGGTCACCACCACCACCACCACTG`
  - `pET28a_Vector_R` (30 nt): `GGTATATCTCCTTCTTAAAGTTAAACAAAA`
  - `pET28a_St4CL_F` (50 nt): `TAACTTTAAGAAGGAGATATACCATGGAACATAAACAGTATCAGCAAGAA`
  - `pET28a_St4CL_R` (40 nt): `TGGTGGTGGTGACCGCTACCGTTGCACTGACCGCTCGCCA`
- Workflow: Using circular pET-28a plasmid as template, `Vector_F/R` inverse-PCR amplify the linear vector backbone with the original MCS/tag region removed (each end carrying sequence homologous to the respective end of the gene); using St4CL1 as template, `St4CL_F/R` amplify the gene with the stop codon removed (with vector homology arms at both ends); Gibson-assemble the two fragments to obtain the C-terminally His-tagged **pET28a-St4CL1-His** circular expression plasmid.

Data sources and processing notes:
- pET-28a 5369 bp sequence: NCBI `PU624632` (identical to `PU845465` and `PU786275`; verified to contain the T7 promoter, lac operator, RBS, NdeI/NheI/BamHI/EcoRI/SacI/SalI/HindIII/NotI/XhoI sites, and the KanR ORF).
- Paper supplementary materials: `lit/jmb-36-e2604014-supple.pdf` (downloaded from Europe PMC); in the PDF table, the first base A of Table S3 was missing during text extraction. After restoring the initial `ATG` based on the Table S4 protein sequence and the open reading frame, the translation matched Table S4's 542 aa exactly (no internal stop codons).
- Primers were checked by joining wrapped lines from the PDF table; `pET28a_St4CL_R` is actually 40 nt (the junction between `...ACCGT` and `TGCACT...` contains two Ts).

---

## 3. Hands-On Construction with the Portable Package

Using the portable package's **`oc-bridge.exe`** (which calls OpenCloning 3.5.0's `/pcr` and `/gibson_assembly` endpoints; the same backend engine as the UGENE workflows and the local OpenCloning web page), run the following under `repro/st4cl1/`:

```text
# 1) Amplify the pET-28a vector backbone (circular template → linear backbone)
oc-bridge.exe pcr --template pET28a_circular.gb ^
  --forward GGTAGCGGTCACCACCACCACCACCACTG ^
  --reverse GGTATATCTCCTTCTTAAAGTTAAACAAAA ^
  --min-annealing 14 --name pET28a_backbone --output pcr_vector.gb

# 2) Amplify the St4CL1 insert
oc-bridge.exe pcr --template St4CL1_gene.gb ^
  --forward TAACTTTAAGAAGGAGATATACCATGGAACATAAACAGTATCAGCAAGAA ^
  --reverse TGGTGGTGGTGACCGCTACCGTTGCACTGACCGCTCGCCA ^
  --min-annealing 14 --name St4CL1_insert --output pcr_insert.gb

# 3) Gibson assembly
oc-bridge.exe gibson --input pcr_vector.gb --input pcr_insert.gb ^
  --min-homology 20 --circular-only true ^
  --name pET28a_St4CL1_His --output pET28a_St4CL1_His.gb
```

Actual execution results:

| Step | Result |
|---|---|
| PCR vector backbone | 5236 bp linear fragment (`pcr_vector.gb`) |
| PCR insert | 1669 bp linear fragment (`pcr_insert.gb`) |
| Homology overlap between fragments | backbone → insert 23 bp; insert → backbone 20 bp (consistent with primer design) |
| Gibson assembly | **6862 bp circular plasmid** `pET28a_St4CL1_His` (`pET28a_St4CL1_His.gb`) |
| Independent assembly check | 5236 + 1669 − 23 − 20 = 6862 bp; exactly matches the circular sequence manually assembled from the overlap sequences |

### Sequence/functional validation

- The St4CL1 CDS (1626 nt, stop codon removed) is **identical** in the final plasmid;
- Translation yields a **551 aa fusion protein**: the first **542 aa are 100% identical to paper Table S4**, followed by the C-terminal fusion linker/His tag `GSGHHHHHH` (9 aa) and then the stop codon TGA;
- Key vector elements are intact: T7 promoter, lac operator, RBS, T7 terminator, and **KanR (271 aa)**;
- An annotated GenBank file `pET28a_St4CL1_His_annotated.gb` was generated, and maps were rendered with the portable package's `plasmid-map` skill:
  - `pET28a_St4CL1_His_map.svg`
  - `pET28a_St4CL1_His_map.png`

**Conclusion: yes.** This new version can follow the published method, starting from the real pET-28a sequence and the published St4CL1 gene sequence, to complete the full vector-construction workflow “in-silico PCR → Gibson assembly → sequence/reading-frame validation → vector map rendering,” and the result agrees with the paper's published protein sequence and design. This is an in-silico validation and does not replace wet-lab validation.

---

## 4. Files in This Directory

```
repro/
├── README.md                          ← this report
├── lit/
│   ├── PMC13341628.xml and 4 other open-access full-text XML files
│   ├── jmb-36-e2604014-supple.pdf      ← St4CL1 paper supplementary materials (Table S1–S5)
│   ├── supp.txt                         ← PDF text extraction
│   └── PU624632.gb                      ← NCBI pET-28a 5369 bp sequence record
└── st4cl1/
    ├── pET28a_circular.gb               ← circularized pET-28a(+) input vector (5369 bp)
    ├── St4CL1_gene.gb                   ← St4CL1 synthetic gene input (1629 bp)
    ├── pcr_vector.gb / pcr_insert.gb    ← OpenCloning PCR products
    ├── pET28a_St4CL1_His.gb             ← Gibson assembly result (6862 bp circular)
    ├── pET28a_St4CL1_His_annotated.gb   ← result with feature annotations
    ├── pET28a_St4CL1_His_map.svg / .png ← plasmid-map renders
    ├── pcr_vector_report.json / pcr_insert_report.json / gibson_report.json
    └── validation.json                  ← automated validation summary
```

---

## 5. Report Outputs (HTML / PDF / Screenshots)

- `report/report.html`: formally typeset report (with references, method description, operation screenshots, construction results, and vector maps).
- `report/UGENE_OpenCloning_St4CL1_Report.pdf`: A4 PDF converted from HTML via Edge/Playwright (13 pages; includes GUI walkthrough and AI Agent description).
- `report/assets/`: screenshots embedded in the report
  - `05_gui_gibson_form.png`: screenshot of configuring Gibson assembly in the local OpenCloning web interface
  - `06_gui_gibson_result.png`: screenshot of the local OpenCloning web interface producing the 6862 bp circular plasmid
  - `01_launcher.png`: portable-package launcher interface
  - `02_opencloning_web.png`: importing the final construction result into the local OpenCloning web version
  - `03_bridge_operations.png`: screenshot of actual `oc-bridge.exe` terminal operations
  - `04_vector_map.png` / `04_vector_map.svg`: vector map (plasmid-map render)

> GUI validation: The local OpenCloning web version was actually driven through a browser with Playwright to complete
> pcr_vector.gb + pcr_insert.gb → Gibson assembly (min homology 20, circular only) →
> 6862 bp circular plasmid; all 6 UGENE Workflow Designer wizards open normally; the AI Agent supports
> both the `vector-design` skill (`vd.py`/`oc-bridge.exe` command line) and OpenCloning MCP conversational modes.

---

## 6. Extended Literature Search and Corresponding New Workflows (2026-12-28)

To cover more construction workflows, we performed additional open-access literature searches for In-Fusion / Gateway / CRISPR HDR / Cre-Lox and related methods, and compared the results against the endpoints implemented in OpenCloning 3.5.0; the following CLI commands, UGENE external tools, and wizard templates were added:

- **In-Fusion / seamless cloning**: Found comparative literature on seamless cloning/infectious clone construction, such as
  *Comparison and characterization of construction strategies for Getah virus infectious clones...*
  (2026, DOI: 10.1007/s00018-026-06457-x, PMC13874155) and *Functional dissection of velvet DNA-binding
  region in Aspergillus nidulans...* (2026, DOI: 10.3897/imafungus.17.204179, PMC13389560). Added:
  bridge `in-fusion` (OpenCloning `InFusionSource`, default minimum homology 15 bp), `oc_infusion.etc`,
  `07_in_fusion_2frag.uwl`; also `in-vivo` (`InVivoAssemblySource`) for in-vivo assembly.
- **Gateway BP/LR**: Referenced the Gateway cloning workflows in *Brief guide to gene cloning* (2025, DOI: 10.1016/j.mocell.2025.100234,
  PMC12302143) and Bio-protocol *TALENs and Related Technologies...* (2026, DOI: 10.21769/bioprotoc.5668,
  PMC13180707). Added: bridge `gateway --reaction-type BP|LR` (OpenCloning
  `GatewaySource`), `oc_gateway.etc`, `09_gateway.uwl` (supports BP/LR, circular-only, only-multi-site, and other parameters).
- **CRISPR HDR**: Referenced *Protocol to establish endogenous knockins in Jurkat T-ALL cells using
  CRISPR-Cas9-mediated homology-directed repair* (STAR Protocols 2026, DOI: 10.1016/j.xpro.2026.104817,
  PMC13583563). Added: bridge `crispr --input TEMPLATE --input DONOR --guide SEQ` (OpenCloning
  `/crispr` + `CRISPRSource`), `oc_crispr.etc`, `10_crispr_hdr.uwl`.
- **Cre/Lox recombination**: Referenced *Tunable low-rate genomic recombination with Cre-lox in Escherichia coli...*
  (Appl Environ Microbiol 2026, DOI: 10.1128/aem.01768-25, PMC13101479). Added: bridge `cre-lox`
  (OpenCloning `/cre_lox_recombination` + `CreLoxRecombinationSource`).
- **Homologous recombination**: OpenCloning `/homologous_recombination` (`HomologousRecombinationSource`, supports linear/circular templates),
  complements the Gibson/In-Fusion/Golden Gate homology-arm assembly in the literature; added bridge `homologous-recombination`,
  `oc_hr.etc`, `08_homologous_recombination.uwl`.
- **Primer design**: Combining the primer-based cloning approach of Weiss et al. 2026 MethodsX with OpenCloning's primer3 endpoints,
  added bridge `primers --mode simple-pair|gibson|homologous-recombination`, which can output restriction cloning, Gibson,
  and homologous recombination primer JSON (including names and sequences).

The above capabilities have been verified item by item in `tests/e2e_test.py` (bridge commands, `.etc` command chains, wizard-template consistency);
`tests/e2e_gui_test.py` verifies that all 10 launcher flow buttons can directly open the corresponding UGENE wizard.
