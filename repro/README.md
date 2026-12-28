# 公开文献载体构建调研 + 使用 UGENE×OpenCloning 便携包实操复现

日期：2026-12-28  
使用版本：`D:\bin\ugene\ugene-opencloning\dist\UGENE-OpenCloning-Portable`（UGENE 53.1 + OpenCloning 3.5.0 便携包）

---

## 1. 公开文献调研：论文方法里的载体/基因构建方式

检索来源：Europe PMC / PMC 开放获取全文（2026-12-28）。下面 5 篇都能直接获取全文，方法部分包含较完整的载体构建流程；其中第 1 篇提供全部引物序列、基因序列和蛋白序列，因此被选为实际复现对象。

| # | 文献 | 开放获取 / DOI | 构建方式要点 |
|---|---|---|---|
| 1 | Kim YH, Lee SA, Kim JE, Cha M, Jo J, Lee KJ, Kim SJ. **Molecular Cloning, Biochemical Characterization, and Structural Insights into a Flavonoid-Associated Class II 4-Coumarate:CoA Ligase from *Sageretia thea***. *J Microbiol Biotechnol* 2026;36:e2604014. | [PMC13341628](https://pmc.ncbi.nlm.nih.gov/articles/PMC13341628/) · [DOI 10.4014/jmb.2604.04014](https://doi.org/10.4014/jmb.2604.04014) | **pET-28a(+) + Gibson Assembly**：将密码子优化的 St4CL1 基因（Table S3，1629 bp，542 aa）用 4 条引物（Table S2）分别扩增载体骨架与基因，再 Gibson 组装为 pET28-St4CL-His（C 端 His 标签）；引物、基因、蛋白序列都在补充材料中公开。 |
| 2 | Weiss F, Hönikl AK, Hatzl AM, Holzschuster V, Glieder A, Rieder L. **Primer-based cloning strategies for expression plasmid modification**. *MethodsX* 2026. | [PMC13756174](https://pmc.ncbi.nlm.nih.gov/articles/PMC13756174/) · [DOI 10.1016/j.mex.2026.104227](https://doi.org/10.1016/j.mex.2026.104227) | 以 PCR 线性化质粒 + **Gibson Assembly + 单链寡核苷酸引物** 完成三类改造：定点突变、约 60–70 bp 区域替换、基因截短；引物 Tm 约 58 °C，可设计 mutagenesis/bridging primer；流程以 Komagataella phaffii 表达质粒为例。 |
| 3 | Wu C. **Generation of full-length wild-type and mutated *futsch* transgenes in *Drosophila*—efficient Gibson Assembly of ultra-large cDNAs**. *Fly* 2026. | [PMC13556936](https://pmc.ncbi.nlm.nih.gov/articles/PMC13556936/) · [DOI 10.1080/19336934.2026.2719251](https://doi.org/10.1080/19336934.2026.2719251) | **超长 cDNA 的多片段 Gibson 组装**：pWU5-1 克隆载体 + 约 30–40 bp 重叠片段，组装 full-length futsch cDNA，再亚克隆到 pUAST-attB；Table 1 给出所用引物；文中还总结避免 Gibson 连接处错配的密码子/接头设计经验。 |
| 4 | Gonzalez Somermeyer L, Perfilov MM, Gao F, et al. **pCORE, a set of open modular plasmids compatible with golden gate assembly**. *Sci Rep* 2026. | [PMC13719502](https://pmc.ncbi.nlm.nih.gov/articles/PMC13719502/) · [DOI 10.1038/s41598-026-66483-4](https://doi.org/10.1038/s41598-026-66483-4) | **模块化 Golden Gate (MoClo)**：以 SapI 识别位点及特定粘性末端（ACC/GTA、GTA/AAT、AAT/ACC）将复制起点（pUC/pBR322/p15A/pSC101）、抗性盒（Kan/Amp/Spec/Chl/Zeo）与颜色标记盒进行单管酶切-连接组装；Table 2 给出 PCR 引物，模板质粒列为 Addgene 编号。 |
| 5 | Seong MJ, Shin J, Lee DH. **Protocol for connector-enabled multigene pathway assembly using Golden Gate Assembly and yeast recombination**. *STAR Protocols* 2026. | [PMC13312114](https://pmc.ncbi.nlm.nih.gov/articles/PMC13312114/) · [DOI 10.1016/j.xpro.2026.104648](https://doi.org/10.1016/j.xpro.2026.104648) | **Golden Gate（BsaI/BsmBI）+ 酵母同源重组**：先用 Golden Gate 组装带 connector 的转录单元片段，再与 NotI 线性化 destination vector 一起转化酵母完成多基因途径组装；给出双链 oligo、引物及反应体系表。 |

> 复现选择第 1 篇的原因：公开了完整基因序列（Table S3）、4 条克隆引物（Table S2）和蛋白序列（Table S4），载体是标准 pET-28a(+)（5369 bp，NCBI 公开记录可获取），可以完全独立复核每一步。

---

## 2. 复现的论文方法（Kim et al. 2026）

- 载体：**pET-28a(+)**，5369 bp（T7 promoter → lac operator → RBS → NdeI/NheI/BamHI/EcoRI/SacI/SalI/HindIII/NotI/XhoI MCS → C 端 His 标签 → T7 terminator；KanR 抗性）。
- 插入基因：**St4CL1**（密码子优化后 1629 bp，含起始 ATG 与终止 TAA；翻译 542 aa，与 Table S4 一致）。
- 4 条引物（Table S2，按表格换行拼接后的完整序列）：
  - `pET28a_Vector_F`（29 nt）：`GGTAGCGGTCACCACCACCACCACCACTG`
  - `pET28a_Vector_R`（30 nt）：`GGTATATCTCCTTCTTAAAGTTAAACAAAA`
  - `pET28a_St4CL_F`（50 nt）：`TAACTTTAAGAAGGAGATATACCATGGAACATAAACAGTATCAGCAAGAA`
  - `pET28a_St4CL_R`（40 nt）：`TGGTGGTGGTGACCGCTACCGTTGCACTGACCGCTCGCCA`
- 流程：以 pET-28a 环状质粒为模板，`Vector_F/R` 反向 PCR 扩增出去除原 MCS/标签区域的线性载体骨架（两端分别带上与基因两端同源的序列）；以 St4CL1 为模板，`St4CL_F/R` 扩增出去除终止密码子的基因（两端带载体同源臂）；两片段做 Gibson Assembly，得到 C 端融合 His 标签的 **pET28a-St4CL1-His** 环状表达质粒。

数据来源与处理说明：
- pET-28a 5369 bp 序列：NCBI `PU624632`（与 `PU845465`、`PU786275` 完全一致；核查含 T7 promoter、lac operator、RBS、NdeI/NheI/BamHI/EcoRI/SacI/SalI/HindIII/NotI/XhoI 位点及 KanR ORF）。
- 论文补充材料：`lit/jmb-36-e2604014-supple.pdf`（Europe PMC 下载）；PDF 表格中 Table S3 首碱基 A 在文本抽取时缺失，根据 Table S4 蛋白序列和可读框补回起始 `ATG` 后，翻译结果与 Table S4 542 aa 完全一致（无内部终止密码子）。
- 引物按 PDF 表格换行拼接核对；`pET28a_St4CL_R` 实际为 40 nt（`...ACCGT` + `TGCACT...` 连接处为两个 T）。

---

## 3. 使用便携包实操构建

使用便携包内的 **`oc-bridge.exe`**（调用 OpenCloning 3.5.0 的 `/pcr`、`/gibson_assembly` 端点；与 UGENE 工作流、本地 OpenCloning 网页同一后端引擎），在 `repro/st4cl1/` 下运行：

```text
# 1) 扩增 pET-28a 载体骨架（环状模板 → 线性骨架）
oc-bridge.exe pcr --template pET28a_circular.gb ^
  --forward GGTAGCGGTCACCACCACCACCACCACTG ^
  --reverse GGTATATCTCCTTCTTAAAGTTAAACAAAA ^
  --min-annealing 14 --name pET28a_backbone --output pcr_vector.gb

# 2) 扩增 St4CL1 插入片段
oc-bridge.exe pcr --template St4CL1_gene.gb ^
  --forward TAACTTTAAGAAGGAGATATACCATGGAACATAAACAGTATCAGCAAGAA ^
  --reverse TGGTGGTGGTGACCGCTACCGTTGCACTGACCGCTCGCCA ^
  --min-annealing 14 --name St4CL1_insert --output pcr_insert.gb

# 3) Gibson 组装
oc-bridge.exe gibson --input pcr_vector.gb --input pcr_insert.gb ^
  --min-homology 20 --circular-only true ^
  --name pET28a_St4CL1_His --output pET28a_St4CL1_His.gb
```

实际执行结果：

| 步骤 | 结果 |
|---|---|
| PCR 载体骨架 | 5236 bp 线性片段（`pcr_vector.gb`） |
| PCR 插入片段 | 1669 bp 线性片段（`pcr_insert.gb`） |
| 片段间同源重叠 | 载体→插入 23 bp；插入→载体 20 bp（与引物设计一致） |
| Gibson 组装 | **6862 bp 环状质粒** `pET28a_St4CL1_His`（`pET28a_St4CL1_His.gb`） |
| 独立拼接校验 | 5236 + 1669 − 23 − 20 = 6862 bp；与按重叠序列手工拼接的环状序列完全一致 |

### 序列/功能验证

- St4CL1 CDS（1626 nt，去终止密码子）在最终质粒中**完全一致**；
- 翻译得到 **551 aa 融合蛋白**：前 **542 aa 与论文 Table S4 100% 一致**，C 端融合接头/His 标签 `GSGHHHHHH`（9 aa），随后终止密码子 TGA；
- 载体关键元件完整：T7 promoter、lac operator、RBS、T7 terminator，以及 **KanR（271 aa）**；
- 已生成带注释 GenBank `pET28a_St4CL1_His_annotated.gb`，并用便携包 `plasmid-map` 技能渲染图谱：
  - `pET28a_St4CL1_His_map.svg`
  - `pET28a_St4CL1_His_map.png`

**结论：可以。** 这个新版本能够按照公开文献的方法，从真实 pET-28a 序列和已发表 St4CL1 基因序列出发，完成「in-silico PCR → Gibson 组装 → 序列/阅读框验证 → 载体图渲染」的完整载体构建流程，结果与论文已发表的蛋白序列和设计一致。本次为 in-silico 验证，不替代湿实验验证。

---

## 4. 本目录文件

```
repro/
├── README.md                          ← 本报告
├── lit/
│   ├── PMC13341628.xml 等 5 篇开放全文 XML
│   ├── jmb-36-e2604014-supple.pdf      ← St4CL1 论文补充材料（Table S1–S5）
│   ├── supp.txt                         ← PDF 文本抽取
│   └── PU624632.gb                      ← NCBI pET-28a 5369 bp 序列记录
└── st4cl1/
    ├── pET28a_circular.gb               ← 环状化 pET-28a(+) 输入载体（5369 bp）
    ├── St4CL1_gene.gb                   ← St4CL1 合成基因输入（1629 bp）
    ├── pcr_vector.gb / pcr_insert.gb    ← OpenCloning PCR 产物
    ├── pET28a_St4CL1_His.gb             ← Gibson 组装结果（6862 bp circular）
    ├── pET28a_St4CL1_His_annotated.gb   ← 带特征注释的结果
    ├── pET28a_St4CL1_His_map.svg / .png ← plasmid-map 渲染图
    ├── pcr_vector_report.json / pcr_insert_report.json / gibson_report.json
    └── validation.json                  ← 自动验证汇总
```

---

## 5. 报告输出（HTML / PDF / 截图）

- `report/report.html`：正式排版报告（含参考文献、方法说明、操作截图、构建结果与载体图）。
- `report/UGENE_OpenCloning_St4CL1_Report.pdf`：由 HTML 经 Edge/Playwright 转出的 A4 PDF（13 页；含 GUI 实操与 AI Agent 说明）。
- `report/assets/`：报告内嵌截图
  - `05_gui_gibson_form.png`：本地 OpenCloning 网页界面中配置 Gibson assembly 的实操截图
  - `06_gui_gibson_result.png`：本地 OpenCloning 网页界面生成 6862 bp 环状质粒的结果截图
  - `01_launcher.png`：便携包启动器界面
  - `02_opencloning_web.png`：本地 OpenCloning 网页版导入最终构建结果
  - `03_bridge_operations.png`：`oc-bridge.exe` 实际操作终端截图
  - `04_vector_map.png` / `04_vector_map.svg`：载体图（plasmid-map 渲染）

> 图形界面验证：本地 OpenCloning 网页版已通过 Playwright 驱动浏览器实际完成
> pcr_vector.gb + pcr_insert.gb → Gibson assembly（min homology 20，circular only）→
> 6862 bp 环状质粒；UGENE Workflow Designer 6 个向导可正常打开；AI Agent 支持
> `vector-design` 技能（`vd.py`/`oc-bridge.exe` 命令行）与 OpenCloning MCP 对话两种模式。

---

## 6. 扩展文献检索与新增工作流对应（2026-12-28）

为了补充更多构建流程，对 In-Fusion / Gateway / CRISPR HDR / Cre-Lox 等方向追加检索了开放获取文献，并对照
OpenCloning 3.5.0 已实现的端点，新增了下列 CLI 命令、UGENE 外部工具与向导模板：

- **In-Fusion / seamless cloning**：检索到无缝克隆/infectious clone 构建比较类文献，例如
  *Comparison and characterization of construction strategies for Getah virus infectious clones...*
  (2026, DOI: 10.1007/s00018-026-06457-x, PMC13874155) 以及 *Functional dissection of velvet DNA-binding
  region in Aspergillus nidulans...* (2026, DOI: 10.3897/imafungus.17.204179, PMC13389560)。对应新增：
  bridge `in-fusion`（OpenCloning `InFusionSource`，默认最小同源 15 bp）、`oc_infusion.etc`、
  `07_in_fusion_2frag.uwl`；另有 `in-vivo`（`InVivoAssemblySource`）用于体内组装。
- **Gateway BP/LR**：参考 *Brief guide to gene cloning* (2025, DOI: 10.1016/j.mocell.2025.100234,
  PMC12302143) 与 Bio-protocol *TALENs and Related Technologies...* (2026, DOI: 10.21769/bioprotoc.5668,
  PMC13180707) 中的 Gateway 克隆流程。对应新增：bridge `gateway --reaction-type BP|LR`（OpenCloning
  `GatewaySource`）、`oc_gateway.etc`、`09_gateway.uwl`（支持 BP/LR、circular-only、only-multi-site 等参数）。
- **CRISPR HDR**：参考 *Protocol to establish endogenous knockins in Jurkat T-ALL cells using
  CRISPR-Cas9-mediated homology-directed repair* (STAR Protocols 2026, DOI: 10.1016/j.xpro.2026.104817,
  PMC13583563)。对应新增：bridge `crispr --input TEMPLATE --input DONOR --guide SEQ`（OpenCloning
  `/crispr` + `CRISPRSource`）、`oc_crispr.etc`、`10_crispr_hdr.uwl`。
- **Cre/Lox 重组**：参考 *Tunable low-rate genomic recombination with Cre-lox in Escherichia coli...*
  (Appl Environ Microbiol 2026, DOI: 10.1128/aem.01768-25, PMC13101479)。对应新增：bridge `cre-lox`
  （OpenCloning `/cre_lox_recombination` + `CreLoxRecombinationSource`）。
- **同源重组**：OpenCloning `/homologous_recombination`（`HomologousRecombinationSource`，支持线性/环状模板），
  与文献中的 Gibson/In-Fusion/Golden Gate 同源臂组装互补；对应新增 bridge `homologous-recombination`、
  `oc_hr.etc`、`08_homologous_recombination.uwl`。
- **引物设计**：结合 Weiss et al. 2026 MethodsX 的 primer-based cloning 思路和 OpenCloning primer3 端点，
  新增 bridge `primers --mode simple-pair|gibson|homologous-recombination`，可输出限制性克隆、Gibson、
  同源重组引物 JSON（含名称与序列）。

上述能力已在 `tests/e2e_test.py` 中逐项验证（bridge 命令、`.etc` 命令链、向导模板一致性）；
`tests/e2e_gui_test.py` 验证启动器 10 个流程按钮均能直接打开对应 UGENE 向导。
