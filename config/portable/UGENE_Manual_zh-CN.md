# UGENE 53.1 中文用户手册

> **适用版本：** UGENE 53.1（Windows 便携版；同时适用于官方其它平台版本的基本操作）  
> **文档性质：** 非官方中文使用指南，基于 UGENE 官方英文用户手册与当前便携包的实际配置整理  
> **更新日期：** 2026-12-30

---

## 目录

1. [文档说明](#1-文档说明)
2. [UGENE 概述](#2-ugene-概述)
3. [安装、启动与便携包配置](#3-安装启动与便携包配置)
4. [主界面、项目与文档](#4-主界面项目与文档)
5. [序列视图（Sequence View）](#5-序列视图sequence-view)
6. [注释编辑与 Geneious 配色](#6-注释编辑与-geneious-配色)
7. [环状视图（Circular Viewer）与载体图导出](#7-环状视图circular-viewer与载体图导出)
8. [序列操作与常用分析工具](#8-序列操作与常用分析工具)
9. [序列比对、系统发育与测序数据分析](#9-序列比对系统发育与测序数据分析)
10. [Workflow Designer 与 OpenCloning 工作流](#10-workflow-designer-与-opencloning-工作流)
11. [命令行界面与外部工具](#11-命令行界面与外部工具)
12. [设置、文件管理与便携性](#12-设置文件管理与便携性)
13. [常见问题与故障排查](#13-常见问题与故障排查)
14. [附录](#14-附录)

---

## 1. 文档说明

### 1.1 关于本手册

UGENE（Unipro UGENE）是开源、跨平台的基因组与序列分析套件，覆盖序列查看与编辑、注释管理、限制性酶分析、PCR 模拟、分子克隆、比对、系统发育、NGS 数据浏览和 Workflow Designer 流程自动化。本手册面向中文用户，按实际使用顺序介绍 UGENE 53.1 的主要功能，并特别说明当前 **UGENE × OpenCloning 便携包**中与 UGENE 相关的设置和增强功能。

> **官方中文手册情况：** UGENE 官方目前只提供英文用户手册（本项目离线手册已镜像官方英文版：`manual\UGENE\`），没有官方中文版。本手册是项目自行整理的非官方中文指南，专有名词在首次出现时保留英文，便于与软件界面和官方文档对照。

### 1.2 本手册覆盖范围

- UGENE 的启动、项目、文档、序列视图和注释编辑；
- Circular Viewer 环状图显示、设置和图片导出；
- UGENE 自带的限制性酶分析、分子克隆、电子 PCR、比对、系统发育、NGS/Sanger 查看等模块；
- Workflow Designer 的基本概念，以及本便携包提供的 10 个 OpenCloning 向导工作流；
- 与 OpenCloning 的集成关系、命令行工具和常见问题。

UGENE 的功能非常多，本手册属于实用导向的完整入门与常用功能参考，不是官方手册的逐字翻译；更细的每个按钮/参数说明可查阅便携包内的官方英文离线手册 `manual\UGENE\`。

### 1.3 排版约定

- `菜单 → 项目` 表示依次点击的菜单路径；
- `code` 表示文件名、命令、参数或界面控件名；
- 涉及本便携包特有的功能会明确标注“便携包”；
- 仅做计算模拟的结果不能替代湿实验验证。

---

## 2. UGENE 概述

### 2.1 UGENE 是什么

UGENE 是一款免费、开源的生物信息学桌面软件（GPL-2.0），可在 Windows、macOS 和 Linux 上运行。它将序列查看、注释编辑、数据库检索、分析工具和流程设计集成在同一个工作区中。主要模块包括：

| 模块 | 用途 |
|---|---|
| Sequence View（序列视图） | 查看/编辑 DNA、RNA、蛋白质序列及注释；缩放、搜索、选择、翻译、反向互补 |
| Circular Viewer（环状视图） | 环状 DNA 的环状图谱显示、旋转、缩放、导出图片 |
| Annotations Editor（注释编辑器） | 新建、编辑、删除、筛选、导入/导出特征注释 |
| Restriction Analysis（限制性酶分析） | 查找限制性酶切位点、显示酶切位点图、模拟酶切 |
| Molecular Cloning in silico（计算机模拟分子克隆） | 酶切片段、从序列区段创建片段、片段连接（UGENE 内置的小型克隆工具） |
| In Silico PCR（电子 PCR） | 用引物在序列中预测 PCR 产物 |
| Alignment Editor（比对编辑器） | 多序列比对查看、编辑、统计与系统发育树构建 |
| Phylogenetic Tree Viewer（系统发育树查看器） | 查看/编辑/导出系统发育树 |
| Assembly Browser / Sanger Reads Editor | NGS 组装结果浏览、Sanger 测序峰图查看 |
| Workflow Designer（流程设计器） | 可视化创建、运行、调试和保存生物信息分析工作流 |
| Query Designer（查询设计器） | 针对基因组数据库的查询设计与可视化 |

### 2.2 本便携包对 UGENE 的定制

在不修改 UGENE 源码的前提下，本便携包通过配置文件提供以下改动：

1. **Geneious 风格配色**：`UGENE.ini` 的 `[annotation_settings]` 为 78 组 / 84 个特征类型写入 Geneious Prime 常用颜色，同时覆盖原始 GenBank key（如 `promoter`、`terminator`）和 UGENE 内部显示名（如 `Promoter Eukaryotic`、`TATA Signal`），`source` 默认可见。
2. **非标签页多文档窗口**：`tabbed_windows=false`，每个序列视图独立窗口，方便“环状图 + 序列 + 注释”并排查看。可在 `Window → Window layout → Tabbed documents` 恢复标签页。
3. **96 DPI 小字体启动**：`启动UGENE-OpenCloning.bat` 设置 `QT_FONT_DPI=96`，适配 150% Windows 缩放下的界面。
4. **环状图标签显示**：`CDS/promoter/protein_bind/RBS/terminator` 的 `show_quals=true` 与 `quals=label...`，使环状图显示 `St4CL1`、`KanR`、`T7 promoter` 等真实特征名。
5. **OpenCloning 集成**：新增 10 个外部工具元素和 10 个向导模板（见第 10 章），并内置 `oc-bridge.exe` 桥接层。

---

## 3. 安装、启动与便携包配置

### 3.1 系统要求与安装方式

- **操作系统：** Windows 10/11 x64（本便携包目标平台）；UGENE 官方版也支持 macOS/Linux。
- **安装：** 便携包无需安装，解压 ZIP 到任意可写目录（避免只读目录）即可使用。官方安装版则按安装向导正常安装。
- **依赖：** 序列查看、注释、环状图、Workflow Designer 等核心功能不需要额外依赖；部分分析功能（如 BLAST、MAFFT、primer3 等外部工具）需要另行安装并配置路径。

### 3.2 启动方式

| 方式 | 操作 | 说明 |
|---|---|---|
| 启动器 | 运行 `UGENE-OpenCloning-Launcher.exe` | 可选择 10 个工作流向导、空白 UGENE 工作台、本地 OpenCloning 网页等 |
| 批处理 | 双击 `启动UGENE-OpenCloning.bat` | 自动设置 `QT_FONT_DPI=96` 和 `-workflow-output-dir`，适合图形界面日常使用 |
| 直接启动 | 运行 `UGENE\ugeneui.exe` | 直接启动；若手动启动且首次运行向导，可能弹出输出目录选择框 |
| 命令行版 | `UGENE\ugenecl.exe` 或 `ugene` 命令 | 无图形界面的任务执行；**不要与 `ugeneui.exe` 同时运行** |

### 3.3 启动后的初始界面

首次启动会显示 Start Page，包括 Open File(s)、Create Sequence、Run or Create Workflow、Quick Start Guide、最近文件等入口。Start Page 可通过关闭标签或打开文件后自动隐藏；也可在设置中调整。

### 3.4 便携包目录与配置文件

- 便携配置在 `UGENE\UGENE.ini`；整个便携包目录可整体移动/复制。
- 不要只移动 `UGENE\UGENE.ini` 或只复制部分子目录，否则外部工具路径和模板可能失效。
- 如果 UGENE 配置被修改导致外部工具异常，可运行：
  `UGENE\opencloning\runtime\python\python.exe UGENE\opencloning\bridge\sanitize_ugene_ini.py UGENE\UGENE.ini`
  然后重启 UGENE。

---

## 4. 主界面、项目与文档

### 4.1 主窗口组成

| 区域 | 说明 |
|---|---|
| 菜单栏 | `File`、`Actions`、`Settings`、`Tools`、`Window`、`Help` 等 |
| 主工具栏 | 新建/打开/保存项目、打开文件、视图缩放、工作流等快捷按钮 |
| Project View（项目视图） | 显示当前项目中的文档、序列对象、注释表等；可右键执行操作 |
| 序列视图区 | 打开序列后显示的 Overview / Zoom / Details / Annotations / Sequence 等区域 |
| Task View / Log View | 后台任务队列和日志信息（窗口底部） |
| Notifications | 提示消息与错误通知 |
| Options / 插件面板 | 右侧可显示限制性位点、Circular View Settings 等选项面板 |

### 4.2 项目（Project）与文档（Document）

- **文档（Document）** 是打开的文件（序列文件、比对文件、项目文件等）；打开后即记录在当前 **项目（Project）** 中。
- `File → New Project` 创建新项目；`File → Open` / `Open Project` 打开文件或已有项目；`File → Save Project` 保存当前项目（通常为 `.uprj` 文件）。
- 项目文件保存了文档列表、对象状态和部分视图设置；原始序列文件仍需保留，除非导出或另存。
- `File → Open from Clipboard` 可直接从剪贴板粘贴序列。
- 多文档窗口模式下，每个打开的序列视图是独立子窗口，可在 `Window` 菜单中切换/排列。

### 4.3 支持的常见文件格式

UGENE 支持大量格式，常用包括：

- 序列/注释：GenBank (`.gb`, `.gbk`)、FASTA (`.fa`, `.fasta`, `.fna`, `.faa`)、EMBL、GFF/GTF、BED、Clustal/ Stockholm/ MSF 等比对格式；
- 测序数据：Sanger (`.ab1`/`.scf` 等)、SAM/BAM、FASTQ 等；
- 项目/工作流：`.uprj`、`.uwl`（Workflow Designer 模板）；
- 参考数据库/外部工具输入输出格式。

可通过 `File → Open` 或直接拖拽文件到窗口打开。具体格式支持见官方文档附录 A（离线手册 `manual\UGENE\appendixes\appendix-a-supported-file-formats\`）。

### 4.4 导出序列与对象

- `File → Export → Export Sequences`（或项目视图右键导出）可导出为 FASTA、GenBank、EMBL 等格式。
- 可导出当前选区、注释关联序列、翻译后的氨基酸序列、比对为序列格式等。
- 图形/图表（如 Circular View、比对图等）可通过各自面板的导出功能保存为 PNG/SVG/PDF 等。

---

## 5. 序列视图（Sequence View）

### 5.1 视图结构

打开一个 DNA/RNA/蛋白序列后，Sequence View 通常包含：

- **Sequence Overview（概览）**：整条序列的缩略图与当前可见范围；
- **Sequence Zoom View（缩放视图）**：可滚动的详细序列/翻译区域；
- **Sequence Details View（细节视图）**：碱基级或氨基酸级信息；
- **Annotations Editor / Annotations 面板**：注释列表与编辑；
- **Options 面板**：限制性位点图、Circular View Settings 等（可切换）。

### 5.2 浏览与选择

- 使用鼠标滚轮、水平滚动条或 `Zoom In` / `Zoom Out` 调整缩放级别；
- 在序列上拖动可选择区域；按住 `Ctrl` 再选择可追加/反转选区（具体取决于操作）；
- 可使用 `Ctrl+F` 打开查找栏搜索序列或注释中的文本/模式；
- 右键序列或选区可打开上下文菜单（复制、翻译、反向互补、提取子序列、转换为 RNA/DNA、创建注释等）。

### 5.3 序列编辑

- **直接编辑：** 在 Sequence 区双击碱基可直接修改（若文档可编辑且格式支持）；编辑后保存或导出。
- **反向互补 / 互补：** 右键或对应操作菜单可生成反向互补/互补序列。
- **翻译：** 可切换显示密码子翻译/氨基酸轨道，选择阅读框（+1/+2/+3 或 -1/-2/-3）。
- **提取子序列：** 选择区域后右键或 `Actions` 菜单提取为新的序列对象。
- **修改序列名称/属性：** 在 Project 或序列标题处右键重命名；可设置序列为环状（`Mark as circular`）或线性。
- **撤销/重做：** `Edit → Undo/Redo` 支持序列和注释编辑历史（受文档状态限制）。

### 5.4 序列信息与统计

- 在状态栏或 `Actions → Statistics` / 上下文菜单查看长度、GC 含量、碱基组成、翻译、分子量等（具体菜单随版本/格式略有差异）。
- 蛋白质序列支持查看氨基酸组成、理化性质等（部分统计可在 Alignment/Sequence 菜单中找到）。

---

## 6. 注释编辑与 Geneious 配色

### 6.1 注释（Annotation）的概念

注释是附加在序列位置上的特征记录，包括类型（如 `CDS`、`promoter`）、位置（`start..end`，可跨原点、互补链）、名称、限定词（`/label`、`/gene`、`/note`、`/product` 等）。GenBank 文件中常见：

```text
     CDS             188..1813
                     /label="St4CL1"
                     /gene="St4CL1"
```

### 6.2 创建、编辑与删除注释

**创建：**
1. 在 Sequence View 中选中目标区域；
2. 右键选择创建注释/`Create annotation`（或点击 Annotations 面板的 `+`）；
3. 选择注释类型，填写名称、位置、链方向、限定词；
4. 保存后可在 Annotations 面板和环状图中看到。

**编辑：**
- 在序列或注释列表中双击注释，打开编辑对话框；可修改类型、起止位置、链方向、label/gene/note 等；
- 拖动注释边界可调整位置（视视图模式支持情况）；
- 可对注释分组/筛选/按类型显示或隐藏。

**删除/复制：**
- 选中注释后右键删除或复制；支持多选批量操作。

### 6.3 导入/导出注释

- GenBank/EMBL/GFF 等文件导入时自动加载注释；
- 可导出为 GenBank/EMBL、GFF、BED 等格式（`File → Export` 或在项目对象右键导出）；
- 注释颜色/可见性由 `[annotation_settings]` 控制。

### 6.4 本便携包的 Geneious 配色

UGENE 默认注释配色与 Geneious 不同。本便携包已在 `UGENE.ini` 写入 Geneious Prime 风格颜色表（78 组 / 84 个类型）：

| 特征类型 | 颜色 | 备注 |
|---|---|---|
| `CDS` | 黄 `#FFFF00` | 编码区 |
| `promoter` | 黄绿 `#BAFF00` | 启动子 |
| `terminator` | 橙 `#FF5300` | 终止子 |
| `RBS` | 蓝 `#50B3FF` | 借用 rep_origin 蓝 |
| `rep_origin` / `oriT` | 蓝 `#50B3FF` | 复制起点 |
| `protein_bind` / `misc_binding` | 棕 `#B46400` | 蛋白结合位点 |
| `misc_feature` / `Region` | 灰 `#AAAAAA` | 其它特征 |
| `source` | 蓝 `#0000FF` | 默认可见 |
| `gene` | 绿 `#00B200` | 基因 |
| `regulatory` / `enhancer` / `operon` | 蓝绿 `#0EA089` | 调控区 |
| `primer` / `primer_bind` | 深绿 `#007C00` | 引物 |
| `rRNA` | 红 `#FF0000` | rRNA |
| `TATA_signal` / `CAAT_signal` / `GC_signal` | 青 `#00CCCC` | 信号序列 |

完整映射见 `skill\plasmid-map\scripts\apply_geneious_theme.py` 与 `UGENE.ini`。如果需要在官方 UGENE 中使用该主题，可参考该脚本生成的 `[annotation_settings]` 配置（注意 QSettings 对空格/引号转义，且需重启 UGENE 生效）。

### 6.5 注释标签在环状图中的显示

默认情况下，环状图标签可能只显示注释类型（`CDS`、`terminator`），导致多个 CDS 无法区分。本便携包设置了：

- `CDS\show_quals=true`、`CDS\quals=label,gene`
- `promoter\show_quals=true`、`promoter\quals=label`
- `protein_bind\show_quals=true`、`protein_bind\quals=label`
- `RBS\show_quals=true`、`RBS\quals=label`
- `terminator\show_quals=true`、`terminator\quals=label`

因此环状图会优先显示 `/label` 或 `/gene`（例如 `St4CL1`、`KanR`、`T7 promoter`）。如需自定义，可在 UGENE 设置或 `UGENE.ini` 中添加对应类型的 `show_quals`/`quals`。

---

## 7. 环状视图（Circular Viewer）与载体图导出

### 7.1 打开环状视图

- 对 **circular** 拓扑的 DNA 序列，打开 Sequence View 时会自动显示 Circular View；
- 也可点击序列视图工具栏的 **Show circular view** 按钮；
- 若序列是 linear 但实际为环状质粒，可在序列/Project 右键选择 **Mark as circular**，随后环状视图可用；
- 环状视图右侧会自动显示 **Restriction Sites Map**（限制性位点图）面板，可勾选要显示的酶或隐藏面板。

### 7.2 环状图显示规则

- 内圈表示序列（顺时针），刻度显示碱基位置；
- 注释显示为环外侧（或内侧，取决于标签设置）的彩色弧形/箭头区域；
- 点击环状图中的注释会同步高亮 Sequence View 中的对应区域；在环上选择区域也会同步到序列视图；
- 支持 Ctrl 选择反向/追加选区；
- 调整 Circular View 面板大小会自动缩放环；`Zoom In/Out`、`Fit To Full View` 控制显示大小；
- 鼠标滚轮在环上可旋转视图；`Ctrl + 滚轮` 缩放；
- **Set new sequence origin...** 可更改环状序列的起始原点（注意：这会修改序列原点/坐标表示，报告中需谨慎使用；仅旋转显示请用底部旋转滑条）。

### 7.3 Circular View Settings 设置

打开右侧 **Circular View Settings** 选项面板（可在右侧竖向标签栏选择圆形图标），可设置：

| 设置项 | 作用 |
|---|---|
| Title → Show title | 在环中心显示序列名称 |
| Show length | 在中心显示序列长度 |
| Font / Size / Bold | 标题字体、字号（7–48）与加粗 |
| Ruler → Show ruler line | 显示刻度环线 |
| Show coordinates | 显示刻度数字 |
| Ruler label font size | 刻度数字字号（7–24） |
| Annotations → Label position | `Inside` / `Outside` / `Inside/Outside` / `None` |
| Annotation font size | 注释标签字号（7–24） |

**实用建议：**
- 载体图报告推荐 `Label position = Outside`、注释字号 15、标题字号 20、标尺字号 16；
- 当小特征（例如 26–30 bp 的 His6 tag/terminator）位于 3 点钟方向而标签丢失时，旋转环状图到其它角度（例如 315°）通常可让全部标签显示；
- 若标签太多，可适当减小注释字号、增加旋转角度，或使用 `Inside/Outside` 混合模式。

### 7.4 导出环状图图片

**方式一（手动）：**
1. 点击环状视图本地工具栏的相机图标 **Save circular view as image...**（或 `Actions` 菜单、右键 `Export → Save circular view as image`）；
2. 在 `Export Image` 对话框选择文件名、格式（SVG/BMP/JPG/PNG/PDF/PS/TIFF）、尺寸（Width/Height）以及是否包含位置标记/选区；
3. 设置完成后点击 `Export`。

**方式二（自动）：**
- 本便携包的 `vd.py map` 脚本默认调用 UGENE 自动完成打开文件、设置标签字体/位置/旋转、导出与 PNG 白边裁剪：
  ```bat
  python UGENE\opencloning\runtime\python\python.exe ^
    UGENE\opencloning\skill\vector-design\scripts\vd.py map ^
    plasmid.gb -o plasmid_map.png --rotation 315 --scale 2
  ```
- 更多参数（`--label-font`、`--ruler-font`、`--title-font`、`--label-position`、`--width`、`--height`、`--no-crop` 等）见 `vd.py map --help`；
- 需要在关闭其它 UGENE 窗口后运行脚本（脚本启动自己的 UGENE 进程）；
- 线性序列不会显示环状视图；没有 OpenCloning/UGENE 标签时仍可查看原始注释。

---

## 8. 序列操作与常用分析工具

### 8.1 限制性酶分析

- 右侧 `Restriction Sites Map` 面板列出常用限制性酶及识别位点，可勾选/取消；
- `Tools` 菜单中的 Restriction Analysis 相关功能可查找酶切位点、显示位点、计算片段长度；
- 可在序列/环状图上查看位点分布；部分功能支持按酶筛选和导出；
- **注意：** UGENE 的限制性分析用于查看/分析，和 OpenCloning 的模拟酶切/连接不同；需要组装/克隆模拟请使用 OpenCloning（见《OpenCloning 3.5.0 中文用户手册》）。

### 8.2 计算机模拟分子克隆（Molecular Cloning in silico）

UGENE 自带一个轻量级的分子克隆工具集（`Tools → Molecular Cloning` 相关）：
- **Digest**：按限制性酶将序列切成片段；
- **Create fragment**：从序列区域创建新片段；
- **Ligate**：将片段连接为新分子。

它适合简单的酶切/连接演示。复杂的多片段组装、同源重组、Gateway、CRISPR 等请使用本便携包集成的 **OpenCloning** 工作流或本地网页版。

### 8.3 电子 PCR（In Silico PCR）

UGENE 提供 In Silico PCR 扩展（`Tools → In Silico PCR` 或相关菜单）：
- 输入模板序列、正向/反向引物，设置错配/退火参数；
- 预测 PCR 产物位置、长度与序列；
- 适用于引物验证和 PCR 产物模拟。OpenCloning 网页版/CLI 也提供 `pcr` 命令，二者可按场景选择。

### 8.4 ORF、翻译与序列转换

- 在 Sequence View 中可显示/隐藏翻译轨道，选择阅读框；
- 右键选区可翻译为氨基酸、反向互补、提取子序列、生成新序列对象；
- 可改变大小写、转为 RNA/DNA、去 gap 等（视格式和操作菜单）。

### 8.5 外部工具集成

UGENE 的许多分析功能通过 **External Tools** 插件调用外部程序（BLAST、BWA、Bowtie、MAFFT、Clustal、HMMER、spades 等）。安装外部工具后在 `Settings → Preferences → External Tools` 配置可执行文件路径；便携包默认不包含这些外部分析程序（只内置 OpenCloning/Python 相关依赖）。

---

## 9. 序列比对、系统发育与测序数据分析

以下模块在 UGENE 中可用，具体操作可查阅官方离线手册对应章节：

### 9.1 多序列比对

- 打开/创建比对文件（ClustalW、Stockholm、FASTA 多序列等）；
- Alignment Editor 支持查看、编辑、着色、统计（一致性、保守性等）；
- 可调用外部比对工具（ClustalO/ClustalW/MUSCLE/MAFFT 等，需安装并配置）。

### 9.2 系统发育树

- 从比对结果或距离矩阵构建系统发育树；
- Phylogenetic Tree Viewer 支持树形布局、分支颜色、标签编辑、统计、导出图片/SVG/Newick 等；
- 可调用外部建树工具（PhyML、MrBayes 等，需配置）。

### 9.3 NGS 数据与 Assembly Browser

- 打开 SAM/BAM/FASTQ/参考序列，使用 Assembly Browser 查看比对覆盖度、变异、读段；
- 支持与外部比对/组装工具协同（BWA、Bowtie2、spades 等，需安装）；
- 适合查看和验证测序结果，不直接参与 OpenCloning 的克隆模拟。

### 9.4 Sanger 测序读段

- Sanger Reads Editor 可查看 `.ab1` 等色谱峰图、质量值与碱基调用；
- 可用于验证克隆构建后的 Sanger 测序结果（例如检查拼接位点）。

---

## 10. Workflow Designer 与 OpenCloning 工作流

### 10.1 Workflow Designer 基础

Workflow Designer 是 UGENE 的可视化流程编辑器：
- 左侧 `Elements` 面板包含内置元素、外部工具元素、脚本元素等；
- 中间画布通过连线连接元素，构成有向工作流；
- 每个元素可配置输入/输出/参数；`Run workflow` 可运行，`Dashboard` 查看结果/输出；
- 可保存为 `.uwl` 文件并在 `Samples` 中复用；
- 支持命令行、外部工具和自定义脚本元素。

### 10.2 本便携包提供的 10 个向导工作流

打开方式：启动器选择流程，或 UGENE → `Tools → Workflow Designer → Samples → OpenCloning`。

| # | 模板文件 | 流程 | 主要参数（默认值） |
|---|---|---|---|
| 01 | `01_gibson_2frag.uwl` | Gibson 组装（2 片段） | 最小同源 40 bp；仅环状产物（true）；产物名称 |
| 02 | `02_gibson_3frag.uwl` | Gibson 组装（3 片段） | 同上；按 Fragment 1→2→3 顺序 |
| 03 | `03_golden_gate_2frag.uwl` | Golden Gate（2 片段） | 酶 `BsaI`；仅环状产物（true）；优先无可切酶位点产物；产物名称 |
| 04 | `04_golden_gate_3frag.uwl` | Golden Gate（3 片段） | 同上 |
| 05 | `05_pcr.uwl` | PCR | 正向/反向引物；最小退火长度 14 bp；产物名称 |
| 06 | `06_restriction_digest.uwl` | 限制性酶切 | 酶（默认 `EcoRI`）；输出文件夹 |
| 07 | `07_in_fusion_2frag.uwl` | In-Fusion（2 片段） | 最小同源 15 bp；仅环状产物（true）；产物名称 |
| 08 | `08_homologous_recombination.uwl` | 同源重组 | 最小同源 40 bp；产物名称 |
| 09 | `09_gateway.uwl` | Gateway（BP/LR） | 反应类型 BP/LR（默认 BP）；greedy；仅环状（false）；仅多位点（false）；产物名称 |
| 10 | `10_crispr_hdr.uwl` | CRISPR HDR | guide RNA spacer（必填）；最小同源 40 bp；产物名称 |

**运行说明：**
- 每个向导按页面提示选择 1–3 个 GenBank 输入文件并填写参数，点击 `Run workflow`；
- 结果写入 `<便携包>\workflow_output\<时间戳>\`；若一次产生多个产物，后续文件会带 `_2` 等后缀；
- 向导底层通过 `oc-bridge.exe` 调用 OpenCloning 3.5.0，输入输出均为 GenBank，并保留可保留的注释；
- 更详细的方法说明和 CLI 参数见《OpenCloning 3.5.0 中文用户手册》和《UGENE × OpenCloning 便携包用户手册（中英对照）》。

### 10.3 外部工具元素

`Elements` 过滤 `Custom Elements with External Tools` 可见 10 个 `oc_*` 外部工具元素（`oc_gibson`、`oc_gibson3`、`oc_golden_gate`、`oc_golden_gate3`、`oc_pcr`、`oc_digest`、`oc_infusion`、`oc_hr`、`oc_gateway`、`oc_crispr`）。这些元素可直接拖入自定义工作流，与 UGENE 自带元素组合使用（例如先酶切再交给 OpenCloning 分析）。

### 10.4 命令行运行工作流

UGENE 支持在安装目录使用 `ugenecl.exe`（或 `ugene`）执行工作流/任务，例如：

```text
ugene --task=... --in=<输入文件> --out=<输出文件>
```

具体任务参数可用 `ugenecl.exe --help` 查看官方 CLI 文档（离线手册 `manual\UGENE\ugene-command-line-interface\`）。**注意：** 运行命令行任务前请关闭 UGENE 图形界面，避免共用 `UGENE.ini` 冲突。

---

## 11. 命令行界面与外部工具

### 11.1 UGENE 命令行（ugenecl）

- 可执行文件：`UGENE\ugenecl.exe`（Windows 便携版）或安装目录中的 `ugene`/`ugenecl`；
- 支持预定义任务（转换格式、比对、PCR、统计等）和自定义工作流/脚本；
- 基本形式：
  ```text
  ugenecl --help
  ugenecl --task=<task_name> --in=<file> --out=<file> [其他参数]
  ```
- 常用任务包括序列格式转换、比对、系统发育、Restriction 等；不同版本的参数名可能略有差异，请以 `ugenecl --help` 和离线手册为准。

### 11.2 外部工具配置

- `Settings → Preferences → External Tools` 可添加/检查外部程序路径（如 BLAST、MAFFT、primers）；
- 在便携包中路径应尽量使用相对路径或确保迁移后重新配置，否则移动目录后可能失效；
- 本便携包的外部工具元素（OpenCloning）由 `UGENE\ExternalToolConfig\oc_*.etc` 定义，通过 `%UCUST_OPENCLONING_BRIDGE%` 指向内置 `oc-bridge.exe`，不需要用户单独安装 OpenCloning。

---

## 12. 设置、文件管理与便携性

### 12.1 设置（Preferences）

`Settings → Preferences` 包含：
- General（常规）；
- Visualization（序列/注释显示、颜色等）；
- Directories（数据库、临时文件等）；
- External Tools（外部工具）；
- Workflow Designer（工作流输出目录、设置等）；
- Network、Logging、Resources 等。

便携包的 `UGENE.ini` 已包含便携设置；直接编辑 ini 前请先关闭 UGENE。常见可选配置：
- `Window → Window layout → Tabbed documents` 可切换标签页/多窗口；
- 外部工具异常时运行 `sanitize_ugene_ini.py` 清理机器相关路径。

### 12.2 项目与文件保存建议

- 经常 `Save Project`；项目文件与源序列文件分开保存；
- 输出的 GenBank/图片等写入单独目录，例如便携包 `workflow_output\<时间戳>\`；
- 关闭前确认所有修改已保存；不要把整个便携包放在只读位置运行。

### 12.3 迁移/复制便携包

- 将整个 `UGENE-OpenCloning-Portable`（或官方 UGENE 便携目录）作为整体复制/移动；
- 若在 UGENE 中修改过 `UGENE.ini` 的绝对路径，迁移后运行 `sanitize_ugene_ini.py` 或改为相对路径/重新设置；
- 便携包在其它机器上使用不需要安装 Python（内置 OpenCloning 运行时只用于 OpenCloning 相关功能）。

---

## 13. 常见问题与故障排查

| 问题 | 原因与解决办法 |
|---|---|
| 打开向导弹出 `Choose Output Directory` | 使用启动器或 `启动UGENE-OpenCloning.bat` 启动（会自动传入 `-workflow-output-dir`）；或在弹窗选择目录；或在 `Settings → Preferences → Workflow Designer` 设置默认输出目录 |
| 点击启动器工作流无反应/报找不到模板 | 检查 `UGENE\data\workflow_samples\OpenCloning\*.uwl` 是否存在、便携包路径是否完整；启动器需要相对路径完整 |
| 界面字体太大/重叠 | 用 `启动UGENE-OpenCloning.bat` 或启动器（`QT_FONT_DPI=96`）；在 Windows 显示缩放 150% 时尤其明显 |
| 环状图不显示 | 确认序列拓扑为 circular；若是 linear 可在序列对象右键 `Mark as circular`；或点击序列工具栏 `Show circular view`；确认不是线性片段 |
| 环状图标签不显示/只显示类型 | 检查 `UGENE.ini` 中对应特征类型的 `show_quals`/`quals` 设置；标签可能在 3 点钟方向因碰撞被省略，尝试旋转视图（例如 315°）或减小字号 |
| 环状图导出图片被截断 | 导出对话框的 Width/Height 需与当前环状视图画布比例协调；增加尺寸保持一致比例；或使用 `vd.py map` 自动裁剪 |
| 外部工具找不到/`%UCUST_OPENCLONING_BRIDGE%` 错误 | 关闭 UGENE，运行 `sanitize_ugene_ini.py UGENE\UGENE.ini`，检查 `UGENE\opencloning\bridge\oc-bridge.exe` 是否存在，重启 UGENE |
| 打开一个序列后另一个序列被替换 | 检查 `Window` 菜单、是否处于标签页模式；本便携默认多文档窗口；可用 `Window → Window layout → Tabbed documents` 切换 |
| UGENE 启动很慢/卡顿 | 关闭不必要的项目、NGS 大文件；确认磁盘 I/O；不要在 D 盘慢速存储上同时运行大型分析；关闭其它占用 Python/外置工具的进程 |
| 命令行任务报错或与 GUI 配置冲突 | 先关闭 `ugeneui.exe` 再运行 `ugenecl.exe`；检查 `--help` 参数格式；确认输入路径存在 |
| 想恢复默认设置 | 重命名/备份 `UGENE\UGENE.ini` 后重启，UGENE 会重建默认配置；注意会丢失 Geneious 主题和自定义外部工具设置（可从便携包原版复制恢复） |

---

## 14. 附录

### 附录 A：常用菜单/功能速查

| 需求 | 菜单/位置 |
|---|---|
| 打开文件 | `File → Open` 或拖拽文件到窗口 |
| 保存项目 | `File → Save Project` |
| 序列查找 | Sequence View 中 `Ctrl+F` 或 `Actions → Find` |
| 新建注释 | 选中区域右键 → 创建注释 / Annotations 面板 `+` |
| 编辑注释 | 双击注释或 Annotations 面板编辑 |
| 设置环状图 | 右侧 `Circular View Settings` 面板（圆形图标） |
| 环状图导出 | 相机图标 `Save circular view as image...` |
| 限制性位点图 | 右侧 `Restriction Sites Map` 面板 |
| Workflow Designer | `Tools → Workflow Designer` 或 Start Page |
| 外部工具设置 | `Settings → Preferences → External Tools` |
| 显示/切换窗口布局 | `Window → Window layout` |

### 附录 B：常用文件格式速查

| 格式 | 扩展名 | 用途 |
|---|---|---|
| GenBank | `.gb` / `.gbk` | 序列 + 注释（OpenCloning 桥接输入/输出标准） |
| FASTA | `.fa` / `.fasta` / `.fna` / `.faa` | 序列（无注释） |
| EMBL | `.embl` / `.dat` | 序列 + 注释 |
| GFF/GTF | `.gff` / `.gtf` | 基因组注释 |
| Clustal/FASTA 比对 | `.aln` / `.fasta` 等 | 多序列比对 |
| AB1 | `.ab1` | Sanger 测序峰图 |
| SAM/BAM/FASTQ | `.sam` / `.bam` / `.fq` / `.fastq` | NGS 比对/原始读段 |
| Workflow | `.uwl` | Workflow Designer 模板 |
| Project | `.uprj` | UGENE 项目 |

### 附录 C：术语表

| 术语 | 说明 |
|---|---|
| Document / Project | UGENE 中的打开文件与当前项目集合（`.uprj`） |
| Annotation | 附在序列上的特征注释（类型、位置、链、qualifier） |
| Circular View / Circular Viewer | 环状 DNA 的环形图谱视图 |
| Workflow Designer | UGENE 可视化流程设计工具 |
| External Tool | 通过 Workflow Designer 调用的外部命令行工具 |
| ORF | 开放阅读框 |
| CDS | 编码序列 |
| MSA | 多序列比对 |
| Sanger Reads Editor | 查看 Sanger 测序峰图的编辑器 |
| Assembly Browser | 查看 NGS reads 比对/组装的浏览器 |

### 附录 D：与 OpenCloning 的关系

本便携包将 UGENE 与 OpenCloning 3.5.0 连接起来：
- **UGENE 负责：** 序列与注释查看/编辑、环状图显示与导出、工作流向导界面、项目与文件管理；
- **OpenCloning 负责：** 克隆方法模拟（Gibson、Golden Gate、PCR、In-Fusion、同源重组、Gateway、CRISPR HDR、Cre/Lox 等）、多步克隆策略、引物设计与分析；
- **桥接层：** `oc-bridge.exe` 把 UGENE 工作流外部工具参数转成 OpenCloning API 调用；本地 OpenCloning 网页版提供独立完整 GUI；
- 需要 OpenCloning 的详细中文说明，请阅读同目录的《OpenCloning 3.5.0 中文用户手册》；需要合并操作指南请阅读《UGENE × OpenCloning 便携包用户手册（中英对照）》。

### 附录 E：相关资源

- 官方 UGENE 网站：<https://ugene.net/>
- 官方 UGENE 文档：<https://ugene.net/docs/>
- 官方 UGENE 源码：<https://github.com/ugeneunipro/ugene>
- 本便携包离线官方手册镜像：`manual\UGENE\index.html`
- 本项目的 UGENE fork：<https://github.com/firewelly/ugene>
- 统一项目仓库：<https://github.com/firewelly/ugene-opencloning>

---

*本手册为非官方中文使用指南；UGENE 软件及官方文档版权归 UniPro 及其贡献者所有（GPL-2.0）。*
