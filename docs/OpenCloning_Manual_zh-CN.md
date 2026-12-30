# OpenCloning 3.5.0 中文用户手册

> **适用版本：** OpenCloning 3.5.0（官方网页版及本项目本地便携网页版）  
> **文档性质：** 非官方中文使用指南，基于 OpenCloning 官方英文文档与本项目 OpenCloning 3.5.0 便携版整理  
> **更新日期：** 2026-12-30

---

## 目录

1. [文档说明](#1-文档说明)
2. [OpenCloning 概述](#2-opencloning-概述)
3. [启动与访问](#3-启动与访问)
4. [界面导览](#4-界面导览)
5. [导入序列与策略](#5-导入序列与策略)
6. [通用克隆操作流程](#6-通用克隆操作流程)
7. [支持的构建方法详解](#7-支持的构建方法详解)
8. [引物管理与引物设计](#8-引物管理与引物设计)
9. [序列注释与 pLannotate](#9-序列注释与-plannotate)
10. [序列编辑器与图谱视图](#10-序列编辑器与图谱视图)
11. [导出、保存与分享](#11-导出保存与分享)
12. [设置与模板](#12-设置与模板)
13. [便携包中的 OpenCloning 增强功能](#13-便携包中的-opencloning-增强功能)
14. [常见问题与故障排查](#14-常见问题与故障排查)
15. [附录](#15-附录)

---

## 1. 文档说明

### 1.1 关于本手册

OpenCloning 是一个开源的分子克隆实验设计与记录网页应用，支持从序列导入、引物设计、多种克隆方法模拟到策略树记录和导出。官方文档为英文（Doc MkDocs，在线地址 <https://opencloning.org>），目前**没有官方中文手册**。本手册是为中文用户整理的非官方中文使用指南，适用于 OpenCloning 3.5.0 以及本项目的本地便携网页版。

> 英文界面按钮/字段在中文说明中以 `code` 或括号保留，便于在软件中对应。

### 1.2 覆盖内容

- 本地与在线 OpenCloning 的启动/访问方式；
- 六个标签页界面、导入序列/策略；
- 15 类构建方法（Gibson、Golden Gate、PCR、In-Fusion、同源重组、Gateway、CRISPR HDR、Cre/Lox 等）；
- 引物表、引物设计、注释编辑、序列/环状图查看；
- 导出 GenBank/FASTA、克隆历史 JSON/ZIP、策略图 SVG；
- 本项目便携包附加的 Geneious 配色、命令行桥接、MCP 与离线限制。

### 1.3 重要前提

OpenCloning 是 **in-silico（计算机模拟）** 设计工具，不能替代实际 PCR、酶切、连接、转化和测序验证。模拟结果依赖输入序列、酶/引物/同源臂和参数设置，设计完成后仍需湿实验确认。

---

## 2. OpenCloning 概述

### 2.1 它解决什么问题

OpenCloning 用节点式流程把分子克隆策略可视化并记录：
- 导入质粒、基因、片段等序列（支持 GenBank/FASTA/SnapGene/ApE 等）；
- 选择克隆方法，自动计算可行组装路径并生成产物序列；
- 保留从输入到每一步产物的克隆谱系，便于复现和记录；
- 导出产物序列和克隆历史，分享给合作者或在浏览器中重新打开。

### 2.2 技术架构

- **前端：** React + Redux；序列查看/编辑底层使用 OVE（Open Vector Editor / `@opencloning/tg-oss-ove`）。
- **后端：** Python FastAPI，底层依赖 `pydna`、`primer3-py`、Biopython 等实现克隆模拟和引物计算。
- **策略模型：** 节点与 source 组成的树/图，每个节点记录操作类型、输入序列、参数和结果序列。
- **本地便携版：** 后端和构建好的前端一起打包在便携包 `UGENE\opencloning\web\`，由内置 Python 启动本地 Uvicorn 服务。

### 2.3 15 类操作/来源类型（Source types）

OpenCloning 的构建步骤包括（不同版本界面文字略有差异）：
Gibson Assembly、Restriction + Ligation / Golden Gate、PCR、Ligation、Gateway、CRISPR、Homologous Recombination、In Vivo Assembly、In-Fusion、Cre/Lox recombination、Recombinase（噬菌体重组酶）、Polymerase extension、Reverse complement、Oligonucleotide hybridization、Overlap extension PCR ligation 等；此外导入序列本身有多种来源类型（本地文件、手动输入、Genome Region、Repository 等）。

---

## 3. 启动与访问

### 3.1 官方在线版

在浏览器访问 <https://opencloning.org>（或 `app.opencloning.org`）即可使用官方托管版本。在线版支持从 Addgene/NCBI 等在线仓库加载序列、部分自动注释等联网功能；数据保存在浏览器会话/本地，不上传到服务器（以官方隐私说明为准）。

### 3.2 本地便携网页版（离线）

本项目的便携包内置离线 OpenCloning 网页版：

| 启动方式 | 操作 |
|---|---|
| 启动器 | 打开 `UGENE-OpenCloning-Launcher.exe` → 点击绿色 **“打开本地 OpenCloning 网页”** 按钮 |
| 批处理/快捷方式 | 双击 `启动OpenCloningWeb.bat` 或 `OpenCloning Web.lnk` |
| 命令行/技能 | 运行 `UGENE\opencloning\runtime\python\python.exe` 执行 `vd.py web [--port 8000] [--no-browser]` |

**默认地址：** `http://127.0.0.1:8000/`；若 8000 被占用会自动尝试 8001、8002…，实际端口显示在启动它的命令行窗口中。保持该窗口开启即可使用；关闭窗口或按 `Ctrl+C` 停止服务。  
**环境变量：** `OPENCLONING_WEB_PORT`（起始端口）、`OPENCLONING_NO_BROWSER=1`（不自动打开浏览器）。  
**离线限制：** pLannotate 自动注释和实验性 Assembler 默认关闭；Addgene/NCBI 在线导入、在线服务（如 pLannotate）需要联网；本地网页版只提供离线可用的功能。

### 3.3 浏览器与数据保存

- 推荐最新版 Chrome / Edge / Firefox；本地版由 Edge/Playwright 测试通过。
- 当前克隆策略保存在浏览器内存/本地存储中；刷新或关闭浏览器不一定永久保存。**重要策略请及时下载克隆历史 JSON/ZIP 和 GenBank，避免丢失。**

---

## 4. 界面导览

### 4.1 顶部标签页（Tabs）

| 标签页 | 主要功能 |
|---|---|
| `Cloning` | 主画布：导入序列、序列卡片、克隆步骤节点、策略树 |
| `Primers` | 引物列表、添加/导入/导出引物、查看 Tm/GC/二聚体/发夹等信息 |
| `Description` | 编写/保存当前克隆策略的实验描述（纯文本） |
| `Sequence` | 序列查看器：显示已打开序列、注释；提供 Linear Map / Sequence Map / Circular Map / Properties |
| `Data model` | 查看/下载策略数据模型的 JSON 片段 |
| `Settings` | 全局设置（引物 Tm 计算参数等） |

顶部左侧还有 `File` 菜单；右侧有 `About`、`Documentation`、`Examples`、`Templates`、`Feedback` 等链接。示例（Examples）和模板（Templates）会替换当前策略，请先保存已有工作。

### 4.2 Cloning 画布与节点图标

- 每个导入/构建步骤占据一个节点或卡片，通过连线表示来源关系；
- 序列卡片右上角图标通常包括：
  - **See sequence in main editor（眼睛图标）**：在 `Sequence` 标签页打开序列；
  - **Change name（铅笔）**：重命名；
  - **Annotate sequence（魔棒）**：注释工具；
  - **Verification files**：验证文件（测序等）；
  - **Download sequence（下载）**：导出 GenBank/FASTA 或克隆历史；
  - **Delete source and children（垃圾桶）**：删除该来源及其下游节点（若被引用会先确认）。
- 节点顶部/侧边有 **隐藏祖先（眼睛带斜线）**，用于在复杂策略中收起上游节点；
- 序列卡片底部/侧边有 **+** 或 **Use this sequence in a new step**，用于把当前序列作为下一步输入。

### 4.3 Sequence 标签页

打开序列后，编辑器提供多个子标签：
- **Linear Map**：线性注释图；
- **Sequence Map**：带碱基序列与注释的序列视图；
- **Circular Map**：环状图（环状序列可用）；
- **Properties**：序列属性、酶切位点列表、特征列表等。

> 官方文档提示：序列编辑器主要用于**查看序列和编辑注释**，不能直接改动碱基序列（`Sequence` 不是任意文本编辑器）。自动注释/手动注释产生的特征更新会保存回该序列。

### 4.4 文件菜单（File）

常见菜单项：
- **Load cloning history from file**：载入 `.json` / `.zip` 克隆历史（可替换或追加到当前策略）；
- **Save Cloning History to file**：保存当前全部序列/克隆历史（JSON/ZIP）；
- **Print cloning history to svg**：把整个策略树（克隆流程图）导出为 SVG；
- 其它导入/导出相关项。

---

## 5. 导入序列与策略

### 5.1 直接拖拽文件

将文件拖到 Cloning 页面即可：
- **多序列文件：** FASTA（`.fasta`、`.fa`）、GenBank（`.gb`、`.gbk`）、SnapGene（`.dna`）、ApE（`.ape`）；FASTA/GenBank 含多条序列时会全部导入；
- **克隆历史文件：** 单个 `.json` 或 `.zip`（含策略/测序数据）。如果已有策略，会询问替换（Replace existing）或追加（Add to existing）；从 Examples/Templates 打开会替换当前策略；
- **SnapGene `.dna`：** 尝试解析 SnapGene 克隆历史（若无手工编辑可还原流程）。

### 5.2 使用 Submit file 导入

1. 在 “Import a sequence” 卡片的 `Source type` 选择 **Submit file**；
2. 在 `File format` 中选择格式或 `Guess from extension`；
3. 可选：
   - **Circularize**：强制将序列设为环状（FASTA 无拓扑时很有用，或 GenBank 拓扑元数据错误时修正）；
   - **Extract subsequence**：按起止位置截取序列子区（适合从基因组/染色体文件提取片段）；
4. 点击 **SELECT FILE** 选择文件；若文件含多条序列，选择要载入的一条；
5. 等待生成 “Read from file …” 节点和序列卡片。

### 5.3 其它导入方式

- **Enter manually**：手动输入序列名称/序列/拓扑；
- **Genome region**：按物种/参考基因组、组装 accession 或位点（Locus）从 NCBI 获取基因组区域（需要联网）；
- **Repository**：从 Addgene（输入 plasmid id，如页面 URL 中的数字）、SEVA 等仓库加载（需要联网，部分仓库有下拉选择）；
- **Oligonucleotide hybridization**：输入两条互补寡核苷酸生成双链片段，常用于短接头/双链 DNA；
- **Use an existing sequence**：在新增的导入行中复制已有序列；
- **File → Load cloning history from file**：载入完整策略 JSON/ZIP。

### 5.4 多序列/多步策略

- 可在导入表单点击 **+** 增加多个输入行，一次导入多条序列；
- 导入后序列卡片会显示名称（默认常为 `name`，可点击铅笔重命名）、长度、拓扑和特征缩略图；
- 拓扑显示 `circular` 或 `linear`，可在 `Properties` 或导入时确认。

---

## 6. 通用克隆操作流程

1. 导入所需输入序列（骨架/片段/模板/供体等）；
2. 点击某个序列下方的 **+** 或 **Use this sequence in a new step**；
3. 在 **Source type** 选择构建方法（如 Gibson Assembly）；
4. 在表单中：
   - 选择输入序列（Assembly inputs / Template Sequence / Insert Sequence 等）；
   - 填写参数（最小同源长度、酶、引物、guide、是否仅环状产物等）；
   - 按需要命名产物；
5. 点击 **SUBMIT**（某些步骤是 Design primers/Choose product/Annotate 等按钮）；
6. 页面生成新节点和产物序列；若存在多个可行产物/路径，会出现选择界面，请按需要选择；
7. 核对产物长度/拓扑/序列/注释；点击下载图标导出 GenBank 或继续下一步；
8. 重复以上步骤可构建多步克隆策略（如 PCR → Gibson → 酶切 → 连接等）；
9. 最后保存克隆历史（JSON/ZIP）、导出产物 GenBank 和策略 SVG 图。

**通用排错提示：** 出现“无结果”通常是同源长度/参数过严、片段方向/顺序不对或缺少同源臂；出现“结果太多”通常是同源长度过小、序列重复/存在多处同源，可提高最小同源长度或检查输入。

---

## 7. 支持的构建方法详解

> 以下“最小同源长度”默认值以 OpenCloning 3.5.0 界面/本地命令为准；不同版本的默认值可能略有差异，可在表单中修改。

### 7.1 Gibson Assembly（吉布森组装）

**原理：** 利用外切酶在片段末端产生单链突出、同源序列退火、聚合酶补平、连接酶封口，将带有末端同源序列的多个 DNA 片段（或单个片段自环化）组装。

**操作：**
- 在 Cloning 画布选择一个序列 → **Use this sequence in a new step** → **Gibson Assembly**；
- 在 `Assembly inputs` 选择要拼接的片段（顺序可调整；OpenCloning 会检查相邻片段末端同源）；
- 设置 `Minimal homology length`（常用 20–40 bp，界面默认可能为 40）；
- 需要环状产物时勾选 `Circular assemblies only`；
- **单片段环化：** 不选其它输入片段，直接 Submit（并确保片段两端有同源）；
- 需要先通过 PCR 加同源臂：使用 Primer design → Gibson Assembly（见第 8 章）。

**提示：** 若片段之间没有足够末端同源，Gibson 会报无可行组装；检查序列方向（反向互补）与同源长度。

### 7.2 Restriction / Ligation 与 Golden Gate

**限制性酶切 + 连接（分步）：**
- 选择 **Restriction**，勾选输入序列与一种或多种酶；
- 若产生多个片段，会显示选择界面：可切换产物、查看亲本/子片段预览，点击 **Choose product** 选定片段；
- 连接步骤：选择 **Ligation**，输入带兼容末端的片段（粘末端/平末端可设置），生成连接产物。

**一步法 Restriction + Ligation / Golden Gate：**
- 选择一个序列 → **Restriction + Ligation / Golden Gate**；
- 在 `Assembly inputs` 选输入序列，并选择酶（可多种）；
- 勾选 `Circular assemblies only` 可排除线性组装；
- OpenCloning 会枚举可行组装路径并返回候选产物；对于 Golden Gate/MoClo，输入通常应带匹配的 IIS 型酶位点与指定粘性末端；
- 若使用 MoClo/GoldenPiCS 等试剂盒，可从 Templates 载入对应模板（需联网模板或本地 JSON）。

**提示：**
- 若报无连接产物，检查酶是否切割输入、粘性末端是否互补、片段顺序与方向；
- Golden Gate 通常期望产物丢失酶识别位点，可用“仅环状产物”缩小候选；
- GenBank 不保存粘末端 overhang 元数据：若需分步酶切/连接，建议使用 OpenCloning 的策略/JSON 保留完整信息，或直接采用一步法 Golden Gate。

### 7.3 PCR

**原理：** 用 DNA 聚合酶和一对引物扩增模板上的目标区段；引物 5' 端可带尾序列（同源臂、限制性位点等）。

**操作：**
- 选择模板序列 → **PCR**；
- 选择已有引物或点击 **Design primers** 使用引物设计器；
- 填写正向/反向引物（5'→3'）；引物可包含与模板不配对的 5' 尾序列；
- 在序列编辑器中可查看引物结合位置（模板与产物中显示）；
- 结果产物为扩增后的序列；引物尾序列会进入产物两端。

**提示：** 若找不到结合位点，检查引物方向（反向引物应为目标区段 3' 端的反向互补）、模板链方向、退火长度；必要时降低最小结合长度或允许错配（视界面选项）。引物 Tm/GC 与二聚体信息见 `Primers` 表。

### 7.4 In-Fusion Assembly

**原理：** 与 Gibson 类似的同源末端组装，通常需要 ≥15 bp 末端同源；常用于商品化 In-Fusion 试剂盒模拟。

**操作：**
- 选择一个片段 → **In-Fusion**；
- 在 `Assembly inputs` 选择片段；
- 设置 `Minimal homology length`：默认通常为 20 bp，若同源臂只有 15 bp 请手动降低到 15；
- 勾选 `Circular assemblies only` 可限制为环状产物；
- Submit 获得产物。需要加同源臂时用 Gibson 引物设计器（末端同源设计类似）。

### 7.5 In Vivo Assembly（IVA，体内组装）

**原理：** 利用宿主细胞（酵母/细菌）的同源重组机制将带末端同源的多个片段在体内拼接；酵母常用 20–60 bp 同源。

**操作：**
- 选择片段 → **In Vivo Assembly**；
- 选择 `Assembly inputs`，设置最小同源长度（常用 40–60 bp，按宿主体系调整）；
- Submit。OpenCloning 会按相邻片段末端同源性推断可行组装；
- 若结果太多，提高最小同源长度；若没有结果，降低最小同源长度并检查末端方向/同源性。

### 7.6 Homologous Recombination（同源重组 / 基因组整合）

**原理：** 供体 DNA（质粒或线性 DNA）通过同源臂整合到模板（基因组）中，用于基因组整合/编辑模拟。

**操作：**
- 选择模板/基因组序列 → **Homologous recombination**；
- 选择 `Template Sequence`（基因组/宿主模板）与 `Insert Sequence`（供体/插入序列）；
- 设置 `Minimal homology length`（默认通常 40 bp；根据同源臂长度调整）；
- Submit；若产生多个结果，通常是同源臂内部存在错配/多处小同源，可提高同源长度；
- 需要设计同源臂引物：Primer design → Homologous Recombination。

### 7.7 Gateway（BP / LR）

**原理：** 基于噬菌体 att 位点重组的模块化克隆：BP 反应将带 attB 的 PCR 产物/序列整合到含 attP 的供体载体形成 Entry Clone（attL/attR 侧翼）；LR 反应将 Entry Clone 与含 attR 的目的载体（Destination Vector）重组成 Expression Clone。

**操作：**
- 选择一个输入 → **Gateway**；
- 选择两个输入序列（第一个通常为 attB PCR 产物 / attL Entry Clone；第二个为 attP 供体 / attR 目的载体）；
- 选择 `Reaction type`：**BP** 或 **LR**；
- 按需勾选 `Circular only` / `Only multi-site`（多位点 Gateway）；
- Submit；若返回多个产物，按产物长度/拓扑和 att 位点方向选择正确克隆；
- 引物设计：Primer design → Gateway（BP）可为序列添加 attB 位点。

**提示：** att 位点编号需匹配（attB1 ↔ attP1 等）；输入序列方向与位点完整性决定反应是否成立。

### 7.8 CRISPR-HDR（CRISPR 同源定向修复）

**原理：** Cas9 在 guide RNA（protospacer）引导下切割基因组，供体 DNA 通过同源臂修复并替换目标区域。

**操作：**
1. **先设计 gRNA：** OpenCloning **不提供 gRNA 设计**，请用其它工具设计；将 **protospacer 序列**作为 primer 添加到 `Primers`（不要输入完整 gRNA 序列）；
2. 选择模板/基因组序列 → **CRISPR**；
3. 选择 `Template Sequence`（基因组）与 `Insert Sequence`（供体/插入）；
4. 选择至少一条 gRNA（可多选）；
5. 设置 `Minimal homology length`（默认通常 40 bp）；Submit；
6. 需要给供体加同源臂时，可用 Primer design → CRISPR-HDR（同源重组风格引物设计）。

**提示：** OpenCloning 只检查 gRNA 是否切割位于“将被供体替换的基因组区域内”，不检查脱靶；gRNA/PAM 设计与效率需用专门工具评估。

### 7.9 Cre/Lox Recombination

**原理：** Cre 重组酶识别 LoxP 位点，介导 DNA 切除（同向位点）、倒位（反向位点）或整合/染色体易位。

**操作：**
- 选择含 LoxP 位点的序列 → **Cre/Lox recombination**；
- 在 `Assembly inputs` 选择参与重组的序列（环状/线性，线性序列在 OpenCloning 中按基因组模板处理，用于整合/切除）；
- Submit 查看产物。

**提示：** 线性输入通常不能像质粒那样被合并成环；LoxP 位点方向/位置决定产物。

### 7.10 其它方法

- **Oligonucleotide hybridization（寡核苷酸杂交）：** 输入两条互补 oligo 生成双链 DNA 片段，用于接头/短片段；
- **Overlap Extension PCR Ligation：** 将带重叠的 PCR 片段通过重叠延伸 PCR 连接（引物设计可先用 Gibson 引物设计，再在步骤类型里改为 overlap extension）；具体操作以当前版本表单为准；
- **Polymerase Extension：** 在粘性末端补平/延伸（如 5' 突出经聚合酶补平）；
- **Reverse Complement：** 将序列反向互补为新的序列对象；
- **Phage Recombinases / Recombinase：** 模拟噬菌体重组酶介导的重组（如 Bxb1/phiC31 等，视版本支持）；
- **Templateless PCR：** 无模板 PCR/引物二聚体等情况下的产物的模拟（如引物自带完整序列）；
- **Assembler / Syntax Builder：** 上游实验性模块，用于自动选择 MoClo 部件/组装方案；便携包默认禁用，需在线或自行配置；
- **Domesticate（实验性）：** 在序列编辑器中对特征右键可 Domesticate，用于去除内部 MoClo 位点的辅助流程（实验性）；
- **测序数据（Sequencing data）：** 可关联测序文件/色谱图验证构建（见官方文档 sequencing_data）；本地离线版可用基本查看功能。

---

## 8. 引物管理与引物设计

### 8.1 引物表（Primers 标签页）

- **创建：** 点击 `Add Primer`，输入唯一名称和合法 DNA 序列；
- **批量导入：** `Import from file` 上传 `.csv` / `.tsv`，必须包含 `name` 和 `sequence` 列；
- **导出：** `Download Primers` 导出 CSV/TSV；
- **属性：** 表格显示长度（结合部分/总长度）、Tm、GC 含量、二聚体/发夹/异二聚体警示；
- **编辑/删除：** 左侧铅笔/垃圾桶；如果引物已用于 PCR/杂交，只能改名字，需先删除使用步骤才能改序列或删除引物；
- **从序列编辑器创建：** 在序列编辑器中选中区域 → 右键 `Create` → primer。

### 8.2 引物设计（Primer designer）

在 PCR/Gibson/In-Fusion/In vivo/HR/CRISPR 等表单中点击 **Design primers**，或在引物设计入口选择设计类型：

| 设计类型 | 说明 |
|---|---|
| Simple pair | 简单引物对，可为两端添加限制性酶位点/尾序列/填充碱基 |
| Gibson Assembly | 设计带末端同源臂的引物；可选择多个片段/区域；支持单片段环化（不选其它片段，circular assembly 默认勾选） |
| In-Fusion | 与 Gibson 类似的同源臂引物设计 |
| In vivo Assembly | 与 Gibson 类似，选择 In vivo Assembly 设计类型 |
| Homologous Recombination | 为插入/替换设计带同源臂的引物，指定模板区段/靶标区段 |
| CRISPR-HDR | 为供体扩增设计同源臂引物（与 HR 类似） |
| Gateway | 设计带 attB 位点的引物（BP 反应） |
| Overlap Extension PCR | 使用 Gibson 引物设计（不勾选环状），再在 Cloning 中把步骤类型改为 overlap extension PCR |
| Golden Gate | 官方标记为即将推出（Coming soon），可按 MoClo 语法手动设计 |

**热力学参数：** 在 `Settings` 中可设置引物浓度（默认 50 nM）、一价阳离子浓度（默认 50 mM）、二价阳离子浓度（默认 1.5 mM）；用于 Tm 和引物设计计算。

---

## 9. 序列注释与 pLannotate

### 9.1 手动注释

1. 在 Cloning 页点击序列的 **See sequence in main editor**（眼睛图标）进入 Sequence 标签页；
2. 选择序列区域，右键 `Create` / `New Feature`；
3. 填写名称、描述、类型等，点击 Save；
4. 可右键已有特征进行编辑/删除；支持 Undo/Redo；
5. 创建 primer 时也会同时进入 Primers 标签页。

### 9.2 自动注释 pLannotate

- 在 Cloning 页点击序列的魔棒图标 **Annotate sequence**；
- 在 `Annotation tool` 选择 `pLannotate`；
- 选择替换或保留当前特征，点击 **Annotate**；
- 注释会写回当前序列（不产生新序列），并显示摘要；
- **便携包离线版默认禁用 pLannotate**（它依赖外部 pLannotate 服务/程序）；联网官方版或自行配置服务后可使用。

### 9.3 注释颜色

- 特征颜色来自特征自身的 `color` 属性（GenBank 中可带 `/color` note 或解析器默认按类型着色）；
- 本项目的便携版通过 `geneious-theme.js` 将默认类型颜色映射为 Geneious 调色板（CDS 黄、promoter 黄绿、RBS 蓝、terminator 橙、protein_bind 棕等）；如特征有显式颜色则优先使用显式颜色。

---

## 10. 序列编辑器与图谱视图

### 10.1 打开序列

在 Cloning 页点击序列右上角眼睛图标（See sequence in main editor），进入 `Sequence` 标签页查看该序列。

### 10.2 视图

- **Linear Map：** 线性显示特征注释与刻度；适用于线性片段或质粒线性视图；
- **Sequence Map：** 碱基序列与注释/翻译轨道；可缩放、查找；
- **Circular Map：** 环状图谱（环状 DNA 默认激活/可选）；显示环状骨架、刻度、特征箭头和标签；可旋转/缩放/选择特征；
- **Properties：** 显示序列长度/拓扑、酶切位点列表（cutsites）、特征列表等属性。

### 10.3 Circular Map 说明与配色

- 环状图由 OVE 编辑器提供，默认按特征 `color` 着色；
- 本便携包的 `geneious-theme.js` 通过 `window.tg_featureTypeOverrides` 让默认特征颜色使用 Geneious 色板；
- 上游 OpenCloning 3.5.0 的网页界面**没有直接导出圆形质粒图 PNG/SVG 的按钮**；可导出整个克隆策略的 SVG（`File → Print cloning history to svg`），或用浏览器截图；
- 需要高质量环状载体图请使用 UGENE Circular View（`vd.py map` 或 UGENE 手动导出），参见《UGENE 53.1 中文用户手册》第 7 章。

### 10.4 序列编辑器操作限制

- 可以查看序列、缩放、右键创建特征/引物、编辑已有特征；
- 不能像文本编辑器一样任意修改碱基（官方明确提示只能查看，注释可编辑）；需要改序列/拓扑用导入时的 Circularize/Extract subsequence 或外部工具/UGENE。

---

## 11. 导出、保存与分享

### 11.1 导出序列

- 点击某个序列卡片右上角下载图标 → 选择 **GenBank** 或 **FASTA**；
- 可按需下载完整克隆历史：`File → Save Cloning History to file` 保存 `.json` 或包含测序数据的 `.zip`；
- 单节点下载图标也可能提供 `.json` / `.zip`（该序列及其历史）。

### 11.2 导出策略/流程树

- **克隆历史 JSON/ZIP：** 可重新载入（`File → Load cloning history from file` 或拖拽）在浏览器中还原整个策略；
- **策略图 SVG：** `File → Print cloning history to svg` 将整个克隆流程图（节点+连线）导出为 SVG，可用于报告/演示；
- **Data model 标签页：** 查看当前数据模型 JSON 结构，方便开发者/集成使用。

### 11.3 描述与引物

- `Description` 标签页可编写并保存实验描述（Save description）；
- `Primers` 标签页可导出 CSV/TSV 引物表。

### 11.4 注意

- OpenCloning 不在服务器保存你的策略（在线官方版数据在本地浏览器；以官方隐私文档为准）；
- 下载 GenBank 时，特征注释会尽量保留，但**不会保存 OpenCloning 的粘末端 overhang 等克隆历史元数据**；要保留完整可复现信息请同时保存策略 JSON/ZIP；
- **本便携版的克隆历史文件**（JSON/ZIP）与官方 3.5.0 格式兼容；具体字段以版本更新为准。

---

## 12. 设置与模板

### 12.1 Settings 标签页

- **引物热力学参数：** 引物浓度（50 nM）、一价离子（50 mM）、二价离子（1.5 mM）；影响 Tm 计算和引物设计；
- 设置会用于 Primer 表显示和 Primer designer。

### 12.2 Examples 与 Templates

- `Examples`：载入官方示例策略，快速熟悉界面；
- `Templates`：载入试剂盒/语法模板（如 MoClo/GoldenPiCS/语法构建模板）；会替换当前策略，请先保存当前工作；
- 部分模板/示例在 `apps/opencloning/public` 或模板 JSON 中提供，离线版可用的模板以内置资源为准。

### 12.3 上游实验功能

- **Assembler：** 实验性自动组装选择/语法解析工具；便携包默认禁用；
- **Syntax Builder：** 语法构建/登记工具（如 MoClo syntax）；需要在线或额外配置；
- **OpenCloningDB / eLabFTW 集成：** 上游项目另有实验记录/数据库部署方式（PostgreSQL/OIDC 等），本便携版不包含。

---

## 13. 便携包中的 OpenCloning 增强功能

本项目的便携版不仅提供本地网页版，还集成了多项 OpenCloning 增强功能：

### 13.1 Geneious 配色

- 前端 `config/web/frontend/geneious-theme.js` 加载 `window.tg_featureTypeOverrides`（映射表来自 `apply_geneious_theme.py`）；
- Circular Map、线性图、特征颜色自动使用 Geneious 调色板；
- 显式 `/color` 注释优先于默认类型色。

### 13.2 离线可用性

- 本地 FastAPI 后端 + 构建好的 React 前端全部在包内，无需 Node/Python 安装；
- 默认禁用 pLannotate/Assembler（无外部服务）；Addgene/NCBI 导入需联网；
- 与 UGENE 可同时运行，互不干扰。

### 13.3 命令行桥接 `oc-bridge.exe`

通过便携包 `UGENE\opencloning\bridge\oc-bridge.exe` 可在命令行/脚本/工作流中调用 OpenCloning 的克隆能力（进程内 FastAPI，无端口）：
- `gibson`、`restriction-ligation`、`pcr`、`digest`、`ligation`
- `in-fusion`、`in-vivo`、`homologous-recombination`、`gateway`、`crispr`、`cre-lox`
- `primers`（simple-pair / gibson / homologous-recombination）
- `info`、`doctor`
输入输出均为 GenBank，JSON 输出产物/报告；详细参数见《UGENE × OpenCloning 便携包用户手册（中英对照）》或 `oc-bridge.exe <command> --help`。

### 13.4 OpenCloning MCP Server

- `启动OpenCloningMCP.bat` 启动本地 MCP server：`http://localhost:8002/mcp`；
- 注册到 ZCode（`配置ZCode-MCP.bat`）/VS Code（`配置VSCode-MCP.bat`）后，可在对话中调用 30+ MCP 工具进行多步策略、引物设计、Gateway/CRISPR、注释与策略 JSON 操作；
- 上游 `opencloning-mcp 0.1.0` 为实验性 proof-of-concept，接口可能变化；MCP 未启动不影响网页版/CLI。

### 13.5 与 UGENE 的配合

- OpenCloning 负责克隆设计与模拟，UGENE 负责序列/注释查看和高质量环状载体图渲染；
- 桥接/工作流详见《UGENE 53.1 中文用户手册》与合并版中英对照手册。

---

## 14. 常见问题与故障排查

| 问题 | 原因与处理 |
|---|---|
| 本地网页打不开 | 确认 `启动OpenCloningWeb.bat` 控制台窗口仍打开；查看控制台显示的实际端口；尝试 `http://127.0.0.1:<port>/`；检查端口冲突/防火墙 |
| 网页空白/样式异常 | 使用现代 Chrome/Edge；强刷缓存（Ctrl+F5）；确认 `UGENE\opencloning\web\frontend\index.html` 和 `assets\` 完整 |
| 找不到 pLannotate / Assembler | 便携离线版默认禁用（无外部服务）；使用联网官方版或自行配置 |
| 无法从 Addgene/NCBI 导入 | 需要联网；检查网络/代理；可先下载 GenBank/FASTA 再本地 Submit file |
| Gibson 无产物 | 检查片段末端同源长度、方向、顺序；降低 Minimal homology length；确认输入是线性片段或正确拓扑 |
| In-Fusion 无产物 | 同源臂可能只有 15 bp，手动把 Minimal homology length 从 20 调到 15；检查方向 |
| Golden Gate 无产物 | 检查酶是否切输入、末端兼容性、MoClo 语法；尝试仅环状产物；检查酶名拼写 |
| 引物设计失败 | 降低最小结合长度/调整目标区域/Tm 参数；检查区域坐标（1-based）与方向；试用 Settings 调整热力学参数 |
| 序列无法编辑 | OpenCloning 序列编辑器只读序列碱基，注释可编辑；修改序列请导回 UGENE/其它工具或重新导入 |
| 刷新页面策略丢失 | 数据可能在浏览器会话中；完成后立即下载克隆历史 JSON/ZIP 与 GenBank |
| CRISPR 报错 | 确认已把 guide **protospacer** 作为 primer 添加，gRNA 需切割位于被供体替换区域内；检查供体同源臂 |
| 圆环图颜色不对 | 确认 `geneious-theme.js` 已加载；显式 `/color` 注释会覆盖默认色；强刷缓存 |
| 想要环状质粒图 PNG/SVG | OpenCloning 网页版无直接圆形质粒图导出；用 `File → Print cloning history to svg` 导出流程图，或用 UGENE Circular View / `vd.py map` 导出环状图 |
| MCP 客户端连不上 | 启动 `启动OpenCloningMCP.bat`；地址用 `http://localhost:8002/mcp`（不要 127.0.0.1）；检查端口/客户端配置 |
| 本地服务端口被占用 | 自动尝试下一个端口；也可用 `--port 8010` 或环境变量 `OPENCLONING_WEB_PORT` 指定 |

---

## 15. 附录

### 附录 A：术语表

| 术语 | 说明 |
|---|---|
| in-silico cloning | 计算机模拟克隆 |
| Source / Node / Step | OpenCloning 中记录一次操作/来源的节点 |
| Assembly inputs | 组装步骤的输入序列列表 |
| Homology arm / overlap | 同源臂/同源重叠序列 |
| Minimal homology length | 最小同源长度（bp） |
| Overhang | 粘性末端突出序列 |
| Protospacer / PAM | CRISPR guide 对应的靶序列 / 邻近基序 |
| Entry Clone / Expression Clone | Gateway BP 产物 / LR 产物 |
| Cloning history | 克隆策略历史（JSON/ZIP） |
| Data model | 策略数据模型 |
| Tm / GC | 解链温度 / GC 含量 |
| pLannotate | 自动注释工具（离线版禁用） |

### 附录 B：常见界面操作速查

| 需求 | 操作 |
|---|---|
| 导入本地序列 | 拖拽文件；或 Source type → Submit file → SELECT FILE |
| 一次性导入多条 | 导入表单点 + 增加行；或拖入包含多条序列的 FASTA/GenBank |
| 导入策略 JSON/ZIP | 拖入文件；或 File → Load cloning history from file |
| 打开序列查看器 | 点击序列卡片右上角眼睛图标（See sequence in main editor） |
| 新建克隆步骤 | 序列下方 + / Use this sequence in a new step → 选 Source type |
| 重命名序列 | 点击铅笔图标（Change name） |
| 删除序列/分支 | 点击垃圾桶（Delete source and children） |
| 隐藏上游节点 | 点击序列上方的带斜线眼睛图标 |
| 导出序列 | 点击下载图标 → GenBank / FASTA |
| 导出完整策略 | File → Save Cloning History to file（JSON/ZIP） |
| 导出策略流程图 SVG | File → Print cloning history to svg |
| 管理引物 | Primers 标签页（Add Primer / Import from file / Download Primers） |
| 查看环状图 | 序列编辑器 Sequence 标签页 → Circular Map |
| 设置 Tm 参数 | Settings 标签页 |

### 附录 C：相关资源

- OpenCloning 官网/在线版：<https://opencloning.org>
- OpenCloning 官方文档：<https://opencloning.org>（英文）
- OpenCloning 源码：<https://github.com/OpenCloning/OpenCloning>
- 本便携包离线官方文档镜像：`manual\OpenCloning\index.html`
- 本项目 OpenCloning fork：<https://github.com/firewelly/OpenCloning>
- 统一项目仓库：<https://github.com/firewelly/ugene-opencloning>

---

*本手册为非官方中文使用指南；OpenCloning 软件及官方文档版权归 OpenCloning 项目及贡献者所有（MIT）。*
