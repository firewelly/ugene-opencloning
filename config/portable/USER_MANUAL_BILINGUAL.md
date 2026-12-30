# UGENE × OpenCloning 便携包用户手册（中英对照）
# UGENE × OpenCloning Portable — User Manual (Bilingual)

> **适用版本 / Applies to:** UGENE 53.1 + OpenCloning 3.5.0 Portable v1.0.0  
> **文档日期 / Document date:** 2026-12-30  
> **文档性质 / Document type:** 用户手册 / User guide (Chinese–English bilingual)

---

## 目录 / Table of Contents

1. [文档说明 / About This Manual](#1-文档说明--about-this-manual)
2. [系统概览与架构 / System Overview and Architecture](#2-系统概览与架构--system-overview-and-architecture)
3. [安装、启动与目录结构 / Installation, Launch, and Folder Layout](#3-安装启动与目录结构--installation-launch-and-folder-layout)
4. [快速入门 / Quick Start](#4-快速入门--quick-start)
5. [UGENE 使用指南 / UGENE User Guide](#5-ugene-使用指南--ugene-user-guide)
6. [OpenCloning 网页版使用指南 / OpenCloning Web App Guide](#6-opencloning-网页版使用指南--opencloning-web-app-guide)
7. [集成新功能详解 / Integrated Features in Detail](#7-集成新功能详解--integrated-features-in-detail)
8. [完整实例教程 / Step-by-Step Tutorials](#8-完整实例教程--step-by-step-tutorials)
9. [文件、数据与路径管理 / Files, Data, and Path Management](#9-文件数据与路径管理--files-data-and-path-management)
10. [故障排查 / Troubleshooting](#10-故障排查--troubleshooting)
11. [限制、注意事项与免责声明 / Limitations, Cautions, and Disclaimers](#11-限制注意事项与免责声明--limitations-cautions-and-disclaimers)
12. [附录 / Appendices](#12-附录--appendices)

---

## 1. 文档说明 / About This Manual

### 1.1 目的与读者 / Purpose and Audience

**中文：** 本手册面向使用 **UGENE × OpenCloning 便携包**进行载体设计与 in-silico 克隆的科研人员、学生和生物信息分析人员。它既介绍 UGENE 与 OpenCloning 各自的基本操作，也详细说明本便携包新增的连接层、工作流向导、命令行桥接（CLI）、本地 OpenCloning 网页版、AI 技能、MCP、Geneious 配色和 UGENE 载体图渲染功能。阅读本手册不要求编程经验；涉及命令行的章节会给出可直接复制的命令模板。

**English:** This manual is for researchers, students, and bioinformatics analysts who use the **UGENE × OpenCloning portable package** for vector design and in-silico cloning. It explains both the basic operation of UGENE and OpenCloning and the features added by this portable integration: the connection layer, wizard workflows, command-line bridge (CLI), local OpenCloning web app, AI skills, MCP server, Geneious color theme, and UGENE vector-map rendering. No programming experience is required; command-line sections provide copy-ready templates.

### 1.2 本手册覆盖的内容 / What This Manual Covers

| 中文 | English |
|---|---|
| UGENE 的启动、序列查看、注释、Circular View、Workflow Designer 与数据导出 | Launching UGENE, viewing sequences and annotations, Circular View, Workflow Designer, and data export |
| OpenCloning 网页版的导入、节点式克隆流程、引物、序列/图谱标签页与导出 | Importing sequences, node-based cloning workflows, primers, sequence/map tabs, and export in the OpenCloning web app |
| 便携包新增的 10 个向导式工作流 | The 10 wizard workflows added by the portable package |
| `oc-bridge.exe` / `vd.py bridge` 全部命令行能力 | All command-line capabilities of `oc-bridge.exe` / `vd.py bridge` |
| `vector-design` 与 `plasmid-map` 技能及默认 UGENE 出图 | The `vector-design` and `plasmid-map` skills and default UGENE map rendering |
| OpenCloning MCP server 的启动与客户端注册 | Starting the OpenCloning MCP server and registering it with clients |
| 本地 OpenCloning 网页版、启动器、8 种界面语言、快捷方式 | Local OpenCloning web app, launcher, 8 UI languages, and shortcuts |
| Geneious 配色、标签显示、多文档窗口、96 DPI 启动器 | Geneious palette, feature labels, multi-document windows, and the 96-DPI launcher |
| 故障排查、文件管理、限制说明 | Troubleshooting, file management, and limitations |

### 1.3 约定与排版 / Conventions

- **中文段落**与 **English paragraphs** 内容对等；表格中使用双语标题。
- `code font` 表示菜单名、按钮名、文件名、命令或参数；尖括号 `<...>` 表示需要替换的占位符。
- `[Windows]` 表示仅 Windows 平台可用的功能（本便携包仅提供 Windows x64 版本）。
- 所有操作均为 **in-silico 模拟**，不能替代湿实验验证。

- Chinese and English paragraphs are equivalent; table headers are bilingual.
- `code font` marks menu items, buttons, filenames, commands, or parameters; angle brackets `<...>` denote placeholders.
- `[Windows]` marks Windows-only features (this portable package is Windows x64 only).
- All operations are **in-silico simulations** and do not replace wet-lab verification.

**平台范围 / Platform scope:** 本手册以 **Windows x64 便携包**为主（启动器、批处理、PowerShell 自动化出图均在 Windows 下验证）。仓库同时提供 **Linux x86_64** 原生构建（`start-opencloning-web.sh`、Tkinter 版 `UGENE-OpenCloning-Launcher.sh`、bash 版 `oc-bridge` 包装器与 `.desktop` 快捷方式）；其工作流概念、CLI 参数与集成逻辑相同，Linux 端具体文件与命令以仓库 `README.md` 和 Linux 发行包为准。

**Platform scope:** This manual focuses on the **Windows x64 portable package** (the launcher, `.bat` files, and PowerShell map automation are verified on Windows). The repository also provides a **Linux x86_64** native build (`start-opencloning-web.sh`, Tkinter `UGENE-OpenCloning-Launcher.sh`, a bash `oc-bridge` wrapper, and `.desktop` shortcuts); workflow concepts, CLI options, and integration logic are the same — see the repository `README.md` and Linux package for platform-specific files/commands.

---

## 2. 系统概览与架构 / System Overview and Architecture

### 2.1 两个核心软件 / The Two Core Applications

**UGENE 53.1**
- 开源（GPL-2.0）桌面生物信息学平台，支持序列查看与编辑、注释、限制性酶分析、比对、NGS 分析、系统发育、Workflow Designer 流程设计等。
- 在本便携包中，UGENE 作为**主工作台和载体图渲染器**使用：打开 GenBank、查看特征注释、运行工作流向导、以 Circular View 显示并导出环状载体图。

**UGENE 53.1**
- Open-source (GPL-2.0) desktop bioinformatics platform for sequence viewing/editing, annotations, restriction analysis, alignments, NGS analysis, phylogenetics, Workflow Designer automation, and more.
- In this package, UGENE acts as the **main workspace and vector-map renderer**: it opens GenBank files, displays annotations, runs wizard workflows, and displays/exports circular maps through Circular View.

**OpenCloning 3.5.0**
- 开源（MIT）的分子克隆模拟工具，提供 FastAPI 后端和 React 前端。
- 支持在体外模拟分子克隆：Gibson、Golden Gate/酶切连接、PCR、Gateway、In-Fusion、同源重组、体内重组、CRISPR HDR、Cre/Lox 等，以及克隆引物设计和多步克隆策略（节点树）。
- 原本偏向网页应用；本便携包把它的后端和前端完整打包到本地，离线即可使用。

**OpenCloning 3.5.0**
- Open-source (MIT) molecular-cloning simulator with a FastAPI backend and React frontend.
- Simulates cloning methods: Gibson, Golden Gate/restriction-ligation, PCR, Gateway, In-Fusion, homologous recombination, in-vivo assembly, CRISPR HDR, Cre/Lox, etc., plus cloning primer design and multi-step strategy trees.
- Originally web-oriented; this package bundles both backend and frontend locally for offline use.

### 2.2 为什么要集成 / Why Integrate Them?

**中文：** UGENE 在序列分析、注释管理和流程自动化方面很强，但缺少原生载体设计能力：没有内置的 Gibson / Golden Gate / Gateway 组装、克隆引物设计或克隆谱系树。OpenCloning 正好补齐这些功能。本便携包通过 UGENE 现有扩展机制将两者连接，同时保留 UGENE 的所有原有功能，并为 Geneious 迁移用户提供熟悉的配色和多窗口布局。

**English:** UGENE is strong in sequence analysis, annotation management, and workflow automation, but lacks native vector-design capabilities: it has no built-in Gibson / Golden Gate / Gateway assembly, cloning primer design, or cloning lineage tree. OpenCloning fills those gaps. This package connects the two through UGENE's existing extension mechanism while preserving all original UGENE features, and adds a familiar Geneious palette and multi-window layout for Geneious users.

### 2.3 架构与数据流 / Architecture and Data Flow

```text
+--------------------------- UGENE 53.1 GUI ---------------------------+
|  Sequence View / Annotations / Circular View / Workflow Designer     |
|       |  (1) Wizard workflow (.uwl + .etc External Tool)             |
|       v                                                              |
|  oc-bridge.exe  (C# launcher, no server/port)                        |
|       |  (2) forwards CLI args                                       |
|       v                                                              |
|  opencloning_bridge.py  (runs inside bundled Python 3.12 runtime)     |
|       |  (3) in-process FastAPI TestClient                           |
|       v                                                              |
|  OpenCloning 3.5.0 backend (pydna / primer3 / biopython / ...)       |
|       |  (4) GenBank products + JSON report                          |
|       v                                                              |
|  Back to UGENE / local filesystem (workflow_output/)                 |
+----------------------------------------------------------------------+

+--------------------- Local OpenCloning web app -----------------------+
|  Browser  <->  FastAPI backend (bundled Python) + built React UI      |
|  Sequence import -> node-based cloning -> GenBank / JSON download     |
+----------------------------------------------------------------------+

+--------------------- AI Agent interfaces -----------------------------+
|  Skills (vd.py) -> oc-bridge.exe / vd.py web / vd.py map (UGENE)      |
|  MCP server (http://localhost:8002/mcp) -> conversational strategies  |
+----------------------------------------------------------------------+
```

**中文：** 所有工作流都是本地文件交换：输入和输出均为 GenBank 文件，注释随文件保留。`oc-bridge.exe` 不监听端口、不需要后台服务；OpenCloning 网页版则启动本地 Uvicorn 服务。两者可以同时运行，互不干扰。

**English:** All workflows exchange local files: inputs and outputs are GenBank files, with annotations preserved. `oc-bridge.exe` opens no port and needs no background service; the OpenCloning web app starts a local Uvicorn server. Both can run simultaneously without interfering with each other.

### 2.4 关键目录一览 / Key Folder Map

```text
<portable-root>/
├── UGENE-OpenCloning-Launcher.exe     Multilingual launcher
├── README-Portable.md                 Portable guide (English)
├── CUSTOMIZATION_MANUAL.md            Full customization manual (English)
├── RELEASE_NOTES.md                   Release notes
├── USER_MANUAL_BILINGUAL.md           This manual
├── 启动UGENE-OpenCloning.bat          Launch UGENE portable
├── 启动OpenCloningWeb.bat             Launch local OpenCloning web app
├── 启动OpenCloningMCP.bat             Launch local OpenCloning MCP server
├── 安装vector-design技能.bat           Install skills to %USERPROFILE%\.agents\skills
├── workflow_output/                   Default workflow output (created on demand)
├── manual/                            Offline HTML manual (English + official docs)
└── UGENE/
    ├── ugeneui.exe                    UGENE 53.1 GUI
    ├── UGENE.ini                      Portable settings + Geneious palette
    ├── ExternalToolConfig/oc_*.etc    10 OpenCloning external-tool elements
    ├── data/workflow_samples/OpenCloning/*.uwl  10 wizard templates
    └── opencloning/
        ├── bridge/                    oc-bridge.exe + opencloning_bridge.py
        ├── runtime/python/            Bundled Python 3.12 + opencloning 3.5.0
        ├── web/                       Local OpenCloning web app + frontend
        ├── examples/                  Demo GenBank inputs
        ├── workflows/                 Wizard template copies
        ├── skill/                     vector-design / plasmid-map skills
        └── mcp/                       MCP helpers and registration scripts
```

---

## 3. 安装、启动与目录结构 / Installation, Launch, and Folder Layout

### 3.1 系统要求 / System Requirements

| 中文 | English |
|---|---|
| Windows 10/11 x64；无需管理员权限（建议解压到有写权限的目录） | Windows 10/11 x64; no administrator rights required (use a writable folder) |
| 磁盘空间：建议预留约 2 GB 以上（含临时输出） | Disk space: ≥ 2 GB recommended including temporary outputs |
| 无需安装 Python、Node.js 或其他依赖；运行时已内置 | No Python, Node.js, or other dependencies required; all bundled |
| 完整路径建议使用英文/数字；如路径含空格，命令行中请保留引号 | ASCII paths are safest; quote paths containing spaces in CLI commands |
| 本地 OpenCloning 网页版与 MCP 需要本机 loopback 端口（默认 8000 / 8002） | The local OpenCloning web app and MCP need loopback ports (default 8000 / 8002) |

### 3.2 解压与首次启动 / Unzip and First Launch

**中文：**
1. 将发行 ZIP 解压到任意目录，例如 `D:\Apps\UGENE-OpenCloning-Portable\`；不要直接在压缩包内运行。
2. 双击根目录的 **`UGENE-OpenCloning-Launcher.exe`**（推荐），或双击 `启动UGENE-OpenCloning.bat` 直接打开 UGENE。
3. 首次运行启动器会按 Windows 显示语言自动选择界面语言（8 种）；右上角下拉框可切换，选择会保存到同目录 `launcher_language.txt`，下次启动继续使用。删除该文件可恢复系统默认。
4. 首次运行某些功能时会自动创建 `workflow_output\`、`workflow_output\<时间戳>\` 等目录；请确保便携包所在目录可写。

**English:**
1. Extract the release ZIP to any folder, e.g. `D:\Apps\UGENE-OpenCloning-Portable\`; do not run from inside the archive.
2. Double-click **`UGENE-OpenCloning-Launcher.exe`** in the package root (recommended), or `启动UGENE-OpenCloning.bat` to open UGENE directly.
3. The launcher selects its UI language automatically from the Windows display language on first run (8 languages). Use the top-right dropdown to switch; the choice is saved in `launcher_language.txt` next to the executable and restored on later launches. Delete that file to restore system-default selection.
4. Some features create `workflow_output\` and timestamped subfolders on first use; make sure the package folder is writable.

> **Note / 注意：** `启动UGENE-OpenCloning.bat` 等批处理文件名保留中文原名；实际文件名必须保持不变。 / The Chinese `.bat`/`.lnk` names are literal filenames and must remain unchanged.

### 3.3 便携包启动器 / The Portable Launcher

**主界面区域 / Main areas:**

| 区域 Region | 中文 | English |
|---|---|---|
| 顶部 Top | 标题、右上角语言下拉框（8 种） | Title and top-right language selector (8 languages) |
| 中部 Middle | 工作流列表（10 个）+ 说明 + 主按钮“打开所选流程（UGENE）”“启动空白 UGENE 工作台”“打开本地 OpenCloning 网页” | Workflow list (10) + description + main buttons: Open Selected Workflow (UGENE), Launch Blank UGENE Workbench, Open Local OpenCloning Web App |
| 下部 Tools | 启动 OpenCloning MCP、安装/更新技能、配置 ZCode MCP、配置 VS Code MCP、示例片段、离线手册、使用说明、Release Notes、修改说明 | Start OpenCloning MCP, Install/Update Skills, Configure ZCode MCP, Configure VS Code MCP, Examples, Offline Manual, Portable Guide, Release Notes, Customization Manual |

**语言列表 / UI languages (in order):** English, 简体中文, 繁體中文, Русский, 日本語, Français, 한국어, Deutsch.

**工作流打开行为 / Workflow launch behavior:** 启动器会把所选 `.uwl` 直接交给 UGENE，并自动传入 `-workflow-output-dir <portable>\workflow_output`，因此不会弹出阻塞的 “Choose Output Directory” 对话框。 / The launcher opens the selected `.uwl` in UGENE and passes `-workflow-output-dir <portable>\workflow_output`, so the blocking "Choose Output Directory" dialog is avoided.

### 3.4 相对路径快捷方式 / Relative-Path Shortcuts

**中文：** 运行根目录 `创建快捷方式.bat`（或 `create_shortcuts.py`）会在包根目录（以及桌面，若未加 `--no-desktop`）创建快捷方式：`UGENE + OpenCloning.lnk`、`OpenCloning Web.lnk`、`OpenCloning MCP.lnk`、`流程启动器.lnk`。快捷方式使用相对路径，整个文件夹改名或换盘后仍可解析（只要同一文件夹内相对位置不变）。

**English:** Running `创建快捷方式.bat` in the package root (or `create_shortcuts.py`) creates shortcuts in the package root and on the Desktop (unless `--no-desktop`): `UGENE + OpenCloning.lnk`, `OpenCloning Web.lnk`, `OpenCloning MCP.lnk`, `流程启动器.lnk`. Shortcuts use relative paths, so they keep working after the whole folder is renamed or moved as long as relative positions within the folder are unchanged.

---

## 4. 快速入门 / Quick Start

### 4.1 五分钟体验：打开一个质粒并查看环状图 / Five-Minute Tour: Open a Plasmid and View Its Circular Map

**中文：**
1. 启动 `UGENE-OpenCloning-Launcher.exe`。
2. 点击 **“启动空白 UGENE 工作台”**。
3. 在 UGENE 中 `File → Open`，打开示例文件 `UGENE\opencloning\examples\demo_vector.gb`（或你自己的环状 GenBank 文件）。
4. 对环状 DNA，UGENE 会自动在主窗口下方/侧边打开 **Circular View**。若未显示，可在视图工具栏点击 Circular View 图标，或通过 `Actions` 菜单中的 Circular View 相关动作显示。
5. 在右侧 **Circular View Settings** 面板中调整标题/标尺/注释字体、标签位置（Outside/Inside/Inside-Outside/None）与旋转角度；工具栏相机图标即 **Save circular view as image...**，可导出 PNG/SVG/PDF 等。
6. 在序列视图中可缩放、搜索、选择区域、查看和编辑注释。

**English:**
1. Start `UGENE-OpenCloning-Launcher.exe`.
2. Click **Launch Blank UGENE Workbench**.
3. In UGENE choose `File → Open` and open `UGENE\opencloning\examples\demo_vector.gb` (or your own circular GenBank file).
4. For circular DNA, UGENE opens **Circular View** automatically at the bottom/side of the main window. If it is not shown, click the Circular View toolbar icon or use the Circular View actions in the `Actions` menu.
5. In the right-hand **Circular View Settings** panel, adjust title/ruler/annotation fonts, label position (Outside/Inside/Inside-Outside/None), and rotation; the camera icon in the local toolbar is **Save circular view as image...**, exporting PNG/SVG/PDF and other formats.
6. In the sequence view you can zoom, search, select regions, and view/edit annotations.

### 4.2 五分钟体验：运行一个 Gibson 工作流向导 / Five-Minute Tour: Run a Gibson Wizard Workflow

**中文：**
1. 在启动器工作流列表选择 **OpenCloning Gibson Assembly (2 fragments)**，点击 **“打开所选流程（UGENE）”**。
2. 向导第 1 步/输入页：选择两个 GenBank 输入文件（示例 `frag1.gb`、`frag2.gb`；或你自己的带末端同源的片段）。
3. 参数页：设置 Minimal homology (bp)（默认 40）、Only circular products（建议勾选）、Product name。
4. 点击 **Run workflow**；结果写入 `workflow_output\<时间戳>\`，并在 UGENE 的 Workflow Designer / Dashboard 中显示。产物为 GenBank。
5. 在 UGENE 中打开产物即可查看序列、注释和环状图。

**English:**
1. Select **OpenCloning Gibson Assembly (2 fragments)** in the launcher workflow list and click **Open Selected Workflow (UGENE)**.
2. On the input page, choose two GenBank input files (examples `frag1.gb`, `frag2.gb`, or your own fragments with terminal homology).
3. On the parameter page, set Minimal homology (bp) (default 40), Only circular products (recommended), and Product name.
4. Click **Run workflow**; results are written to `workflow_output\<timestamp>\` and shown in UGENE's Workflow Designer / Dashboard. Products are GenBank files.
5. Open the product in UGENE to inspect sequence, annotations, and circular map.

### 4.3 五分钟体验：打开本地 OpenCloning 网页版 / Five-Minute Tour: Open the Local OpenCloning Web App

**中文：**
1. 在启动器点击绿色按钮 **“打开本地 OpenCloning 网页”**（或双击 `启动OpenCloningWeb.bat`）。
2. 保持弹出的命令行窗口开启；默认浏览器会自动打开 `http://127.0.0.1:8000/`（若 8000 被占用会自动尝试后续端口，命令行窗口会显示实际地址）。
3. 在首页点击 “Import a sequence” 的 Source type → **Submit file** → **SELECT FILE**，导入一个 `.gb` 文件。
4. 在序列卡片点击 **Use this sequence in a new step**，选择 **Gibson assembly**，选择两个输入片段、设置同源长度和 Circular assemblies only，点击 **SUBMIT**。
5. 生成的新节点即产物；点击节点上的下载按钮可导出 GenBank，或点击 “See sequence in main editor” 查看 **Circular Map**（Geneious 配色）。

**English:**
1. Click the green **Open Local OpenCloning Web App** button in the launcher (or double-click `启动OpenCloningWeb.bat`).
2. Keep the console window open; the default browser opens `http://127.0.0.1:8000/` automatically (if 8000 is busy, the next free port is used and shown in the console).
3. On the home page click "Import a sequence" → Source type → **Submit file** → **SELECT FILE**, and import a `.gb` file.
4. On the sequence card click **Use this sequence in a new step**, choose **Gibson assembly**, select the two input fragments, set the homology length and Circular assemblies only, and click **SUBMIT**.
5. The new node is the product; use its download button to export GenBank, or click "See sequence in main editor" to view the **Circular Map** (Geneious palette).

### 4.4 五分钟体验：AI 技能命令行 / Five-Minute Tour: AI Skill CLI

**中文：**
1. 双击根目录 **`安装vector-design技能.bat`**，把 `vector-design` 与 `plasmid-map` 安装到 `%USERPROFILE%\.agents\skills\`。
2. 在 ZCode / Claude Code 等支持本地 Skill 的 Agent 中用自然语言描述任务，例如：“把 frag1.gb 和 frag2.gb 用 Gibson 组装成环状质粒，输出 GenBank 并画载体图”。
3. Agent 会读取技能文档，通过 `vd.py` 调用 `oc-bridge.exe`，默认用 UGENE Circular View 出图（Geneious 配色）。

**English:**
1. Double-click **`安装vector-design技能.bat`** in the package root to install `vector-design` and `plasmid-map` into `%USERPROFILE%\.agents\skills\`.
2. In an agent that supports local skills (e.g., ZCode or Claude Code), describe the task in natural language: "Assemble frag1.gb and frag2.gb into a circular plasmid by Gibson, output GenBank, and draw a vector map".
3. The agent reads the skill documentation, calls `oc-bridge.exe` through `vd.py`, and renders maps via UGENE Circular View by default (Geneious palette).

---

## 5. UGENE 使用指南 / UGENE User Guide

### 5.1 启动与项目 / Starting UGENE and Projects

**中文：**
- 通过启动器 / `启动UGENE-OpenCloning.bat` 启动时，UGENE 使用便携包内的 `UGENE.ini`，已启用 Geneious 配色、非标签页（多文档）窗口和 96 DPI 小字体环境。
- 不要同时运行 `ugeneui.exe`（图形界面）和 `ugenecl.exe`（命令行版）；它们共享同一份 `UGENE.ini`，同时写入可能造成配置冲突。
- UGENE 的 Project 面板可管理当前打开的所有序列/注释对象；也可以直接 `File → Open` 打开单个 GenBank/FASTA/EMBL 文件。

**English:**
- When launched via the launcher / `启动UGENE-OpenCloning.bat`, UGENE uses the package's `UGENE.ini`, which enables the Geneious palette, non-tabbed (multi-document) windows, and the 96-DPI small-font environment.
- Do not run `ugeneui.exe` (GUI) and `ugenecl.exe` (command line) simultaneously; they share `UGENE.ini`, and concurrent writes can conflict.
- UGENE's Project panel manages all open sequence/annotation objects; you can also use `File → Open` for a single GenBank/FASTA/EMBL file.

### 5.2 序列视图与注释 / Sequence View and Annotations

**中文：**
1. 打开 GenBank 文件后，主视图显示注释轨道（上方）、序列（下方）以及 Overview/Details 等面板。
2. 可拖动分隔条调整各区域高度；`Zoom` 控件/快捷键可缩放；`Ctrl+F` 打开查找栏。
3. 点击注释可高亮并查看属性；在 `Annotations` 面板中可新建/编辑/删除特征，修改类型、位置、链方向和限定词（qualifiers）。
4. UGENE.ini 已为 GenBank 常见特征类型设置 **Geneious 配色**（见附录 B），新建注释或导入文件均可命中对应颜色。
5. Circular View 的标签默认读取 `/label`（若有），否则显示特征类型；便携包在 `UGENE.ini` 中为 CDS/promoter/protein_bind/RBS/terminator 设置了 `show_quals` 与 `quals=label`，使环状图显示 `St4CL1`、`KanR`、`T7 promoter` 等名称，而不是只显示 `CDS`、`terminator`。

**English:**
1. After opening a GenBank file, the main view shows the annotation track (top), sequence (bottom), and Overview/Details panels.
2. Drag splitters to resize regions; use the `Zoom` controls/shortcuts to zoom; `Ctrl+F` opens the search bar.
3. Click an annotation to highlight it and view its properties; use the `Annotations` panel to create/edit/delete features and change type, location, strand, and qualifiers.
4. `UGENE.ini` ships with **Geneious colors** for common GenBank feature types (see Appendix B), so both imported features and newly created annotations get the matching color.
5. Circular View labels read `/label` when present, otherwise the feature type. This package sets `show_quals` and `quals=label` for CDS/promoter/protein_bind/RBS/terminator in `UGENE.ini`, so circular maps show names such as `St4CL1`, `KanR`, and `T7 promoter` instead of just `CDS`/`terminator`.

### 5.3 Circular View（环状视图）详解 / Circular View in Detail

**打开 / Opening:** 对 circular DNA，打开序列后自动显示；否则可用视图工具栏的 Circular View 图标或 `Actions` 菜单中的动作打开。 / For circular DNA it opens automatically after loading; otherwise use the Circular View icon in the view toolbar or actions in the `Actions` menu.

**右侧设置面板 / Right-hand settings panel:**

| 控件 Control | 中文说明 | English Description |
|---|---|---|
| Show title / Show length | 在环中心显示序列名和长度 | Shows sequence name and length in the center |
| Title Font / Size / Bold | 标题字体、字号（7–48）与加粗 | Title font, size (7–48), bold toggle |
| Show ruler line / coordinates | 显示标尺线与刻度数字 | Toggle ruler circle and coordinate numbers |
| Ruler label font size | 标尺数字字号（7–24） | Ruler tick label font size (7–24) |
| Label position | Outside / Inside / Inside-Outside / None | Feature label placement mode |
| Annotation font size | 特征标签字号（7–24） | Feature label font size (7–24) |

**旋转 / Rotation:** Circular View 底部的水平滑条（0–360°）旋转整个视图，不改变序列坐标。若某些标签重叠，可旋转到空白角度；也可用鼠标滚轮在环上旋转（未按 Ctrl 时）。 / The horizontal slider at the bottom (0–360°) rotates the whole view without changing sequence coordinates. Rotate to avoid overlapping labels; the mouse wheel over the ring also rotates it when Ctrl is not held.

**缩放 / Zoom:** 视图工具栏的 Zoom In / Zoom Out / Fit To Full View 控制环大小；Ctrl+滚轮同样缩放。 / Use Zoom In / Zoom Out / Fit To Full View in the view toolbar; Ctrl+wheel also zooms.

**导出 / Export:** 点击视图工具栏相机图标或 `Save circular view as image...`。支持 PNG/JPG/BMP/TIFF/SVG/PDF/PS 等格式；图像导出对话框中的 Width/Height 可调导出像素大小（保持与画布比例一致可避免裁剪）。 / Use the camera icon or `Save circular view as image...`. Formats include PNG/JPG/BMP/TIFF/SVG/PDF/PS; the Width/Height fields in the dialog adjust pixel dimensions (keep the canvas aspect ratio to avoid clipping).

**中文：** 小特征（如 26–30 bp 的 His6 tag / terminator）靠近 3 点钟方向时，UGENE 的标签位置网格可能放不下外部标签而省略；将视图旋转到其他角度（例如 315°）后通常可全部显示。这是本包报告中将 pET28a–St4CL1 地图旋转至 315° 的原因。

**English:** When tiny features (e.g. a 26–30 bp His6 tag or terminator) lie near the 3 o'clock position, UGENE's label-position grid may omit an outside label; rotating the view (for example to 315°) usually shows all labels. This is why the pET28a–St4CL1 map in the project report was rotated to 315°.

**自动出图 / Automated rendering:** `vd.py map` 默认调用 `render_ugene_map.py`，自动完成打开文件、设置标签位置和字体、旋转、导出与 PNG 白边裁剪；详见第 7.6 节。 / `vd.py map` defaults to `render_ugene_map.py`, automating file opening, label/font settings, rotation, export, and PNG white-margin cropping; see Section 7.6.

### 5.4 Workflow Designer / Workflow Designer

**中文：**
- 打开方式：`Tools → Workflow Designer`，或在 UGENE 的 Start Page 点击 **Run or Create Workflow**。
- 左侧 `Samples` 面板中过滤 `OpenCloning` 可见本包的 **10 个工作流模板**；`Elements` 面板中过滤 `Custom Elements with External Tools` 可见 10 个 `oc_*` 外部工具元素。
- 打开模板后，向导会自动依次提示输入文件与参数；所有参数都有默认值，可按需要修改。
- 运行结果输出到 `workflow_output\<时间戳>\`（由启动器/批处理传入的 `-workflow-output-dir` 指定）；Dashboard 会显示输出目录链接。
- 部分字段（例如 URL/输出目录）输入后建议按 Tab 或点击别处再点 Run；输出目录用右侧 `...` 选择最稳妥。

**English:**
- Open via `Tools → Workflow Designer`, or click **Run or Create Workflow** on the UGENE Start Page.
- Filter `OpenCloning` in the left `Samples` panel to see this package's **10 workflow templates**; filter `Custom Elements with External Tools` in `Elements` to see the 10 `oc_*` external-tool elements.
- Opening a template launches a wizard that walks through input files and parameters; all parameters have defaults and can be changed.
- Results go to `workflow_output\<timestamp>\` (passed by the launcher/batch via `-workflow-output-dir`); Dashboard shows a link to the output folder.
- For certain fields (e.g. URL/output folder), press Tab or click elsewhere after typing before clicking Run; choosing the output folder with the `...` button is safest.

### 5.5 限制性酶分析 / Restriction Analysis

**中文：** 右侧 `Restriction Sites Map` 面板或 `Tools → Restriction Analysis` 可查看常见限制性内切酶的识别位点；UGENE 内置的酶数据库可用于检查载体图谱和限制性酶切设计。对于需要 OpenCloning 模拟的酶切产物，使用 `oc-bridge.exe digest` 或第 6 节的 OpenCloning 网页版（注意酶切连接的粘末端元数据不会保存在 GenBank 中，见第 11 节）。

**English:** Use the right-hand `Restriction Sites Map` panel or `Tools → Restriction Analysis` to inspect recognition sites; UGENE's built-in enzyme database supports vector inspection and restriction design. For simulated OpenCloning digests, use `oc-bridge.exe digest` or the OpenCloning web app in Section 6 (note that sticky-end metadata is not preserved in GenBank; see Section 11).

### 5.6 其它 UGENE 功能 / Other UGENE Capabilities

**中文：** UGENE 还提供序列比对（MUSCLE/Clustal/MAFFT 等外部工具）、PCR 引物验证、ORF/翻译、NGS 数据组装与变异检测、系统发育分析、通用 Workflow Designer 流程等。这些功能不属于本集成包新增内容，但均可与便携包一起使用；打开序列后可按 UGENE 官方手册（离线手册 `manual\UGENE\`）操作。

**English:** UGENE also offers alignment (MUSCLE/Clustal/MAFFT external tools), PCR primer validation, ORF/translation, NGS assembly/variant detection, phylogenetics, and general Workflow Designer pipelines. These are not added by this integration package but remain available; follow the official UGENE manual (`manual\UGENE\` in the package) after opening sequences.

---

## 6. OpenCloning 网页版使用指南 / OpenCloning Web App Guide

### 6.1 启动与访问 / Starting and Accessing

| 方式 Method | 中文 | English |
|---|---|---|
| 启动器 | 点击绿色 “打开本地 OpenCloning 网页” | Click the green "Open Local OpenCloning Web App" button |
| 批处理/快捷方式 | `启动OpenCloningWeb.bat` / `OpenCloning Web.lnk` | `启动OpenCloningWeb.bat` / `OpenCloning Web.lnk` |
| CLI | `python UGENE\opencloning\runtime\python\python.exe ...\vd.py web [--port 8000] [--no-browser]` | `python ...\vd.py web [--port 8000] [--no-browser]` |

**中文：** 默认地址 `http://127.0.0.1:8000/`；若端口占用会自动尝试 8001、8002… 并在控制台显示实际 URL。保持控制台窗口打开即可使用；关闭窗口或 Ctrl+C 停止服务。环境变量：`OPENCLONING_WEB_PORT`（起始端口）、`OPENCLONING_NO_BROWSER=1`（不自动打开浏览器）。离线包默认关闭 pLannotate 自动注释和实验性 Assembler；Addgene/NCBI 导入需要联网。

**English:** Default URL `http://127.0.0.1:8000/`; if busy, ports 8001, 8002… are tried and the actual URL is shown in the console. Keep the console window open; close it or press Ctrl+C to stop. Environment variables: `OPENCLONING_WEB_PORT` (first port), `OPENCLONING_NO_BROWSER=1` (skip auto browser). pLannotate automatic annotation and the experimental Assembler are disabled offline; Addgene/NCBI imports need internet access.

### 6.2 界面布局 / Interface Layout

| 标签页 Tab | 中文用途 | English Purpose |
|---|---|---|
| CLONING | 主克隆画布：序列节点与构建步骤节点组成的流程树 | Main cloning canvas: sequence and construction nodes forming the strategy tree |
| PRIMERS | 引物列表、导入/导出/设计引物 | Primer list, import/export, primer design |
| DESCRIPTION | 实验描述文本（可保存） | Experiment description text (saveable) |
| SEQUENCE | 当前选中序列的主编辑器；含 Linear Map / Sequence Map / Circular Map / Properties | Main editor for the selected sequence: Linear Map / Sequence Map / Circular Map / Properties |
| DATA MODEL | 当前策略的 JSON/数据模型视图 | JSON/data-model view of the current strategy |
| SETTINGS | 显示/行为设置 | Display/behavior settings |

**菜单 / Menus:** 顶部可访问 `FILE`、`ABOUT`、`DOCUMENTATION`、`EXAMPLES`、`TEMPLATES`、`FEEDBACK` 等；`EXAMPLES`/`TEMPLATES` 可快速载入示例策略。

### 6.3 导入序列 / Importing Sequences

**中文：**
1. 在 CLONING 画布点击 “Import a sequence” 卡片的 **Source type** 下拉框。
2. 选择导入方式：
   - **Submit file**：上传本地文件（支持 `.gb`, `.dna`, `.embl`, `.fasta`, `.fa`, `.ape` 等；File format 可指定或 “Guess from extension”）；可选 **Circularize**（覆盖文件拓扑为环状）、**Extract subsequence**。
   - **Enter manually**：直接粘贴序列/名称/拓扑。
   - **Genome region**：从基因组注释文件按区域提取。
   - **Oligonucleotide hybridization**：输入两条互补寡核苷酸生成双链片段（常用于短接头）。
   - **Repository**：从在线仓库（Addgene/NCBI 等，需要联网）获取。
3. 点击 **SELECT FILE** 选择文件并等待处理；画布生成 “Read from file …” 节点与序列预览卡片。
4. 若导入的是带注释 GenBank，环形图/线性图会显示特征；本包的 `geneious-theme.js` 会把特征配色映射为 Geneious 风格。

**English:**
1. Click the **Source type** dropdown on the "Import a sequence" card in the CLONING canvas.
2. Choose an import method:
   - **Submit file**: upload a local file (`.gb`, `.dna`, `.embl`, `.fasta`, `.fa`, `.ape`, etc.; specify File format or "Guess from extension"); optional **Circularize** (override topology to circular) and **Extract subsequence**.
   - **Enter manually**: paste sequence/name/topology directly.
   - **Genome region**: extract a region from a genome annotation file.
   - **Oligonucleotide hybridization**: enter two complementary oligos to create a duplex fragment (useful for short linkers).
   - **Repository**: fetch from online repositories (Addgene/NCBI, internet required).
3. Click **SELECT FILE** and wait; a "Read from file …" node and a sequence preview card appear.
4. For annotated GenBank files, features appear on the linear/circular maps; this package's `geneious-theme.js` maps feature colors to the Geneious palette.

### 6.4 节点式克隆流程 / Node-Based Cloning Workflow

**中文：**
1. 在序列卡片底部点击 **+** 或卡片上的 **Use this sequence in a new step**（向下箭头图标附近）创建下一步。
2. 在 **Source type** 中选择构建方法。OpenCloning 提供 15 类来源/步骤，包括：
   - **Gibson assembly**（2 个或多个片段，需末端同源）
   - **Restriction + ligation / Golden Gate**（限制性内切酶 + 连接）
   - **PCR**（模板 + 引物）
   - **In-Fusion assembly**（15–20 bp 同源）
   - **Homologous recombination**（模板 + 供体/插入）
   - **In vivo assembly**（体内同源重组）
   - **Gateway**（BP / LR）
   - **CRISPR**（HDR）
   - **Cre/Lox recombination**
   - **Ligation**（粘末端/平末端）
   - **Recombinase**、**Polymerase extension**、**Reverse complement** 等
3. 按表单选择输入序列（通常通过复选框选择已存在节点）、填写参数（同源长度、酶、引物、guide 等），点击 **SUBMIT**。
4. 页面生成新节点（如 “Gibson assembly of fragments”），显示产物长度/拓扑和缩略环状图；可继续点击 “Use this sequence in a new step” 或 + 进行多步策略。
5. 每个节点右上角有操作图标：查看信息/编辑名称/在序列编辑器中打开（**See sequence in main editor**）/下载序列（**Download sequence**，通常为 GenBank）/删除节点（**Delete source and children**）。
6. 在 SEQUENCE 标签页可切换 **Circular Map** 查看环状图；在 **Linear Map** 可查看线性注释；在 **Properties** 查看序列属性。

**English:**
1. Click **+** at the bottom of a sequence card or **Use this sequence in a new step** to add a step.
2. Choose the construction method in **Source type**. OpenCloning offers 15 source/step types, including:
   - **Gibson assembly** (2 or more fragments with terminal homology)
   - **Restriction + ligation / Golden Gate** (restriction enzyme + ligation)
   - **PCR** (template + primers)
   - **In-Fusion assembly** (15–20 bp homology)
   - **Homologous recombination** (template + donor/insert)
   - **In vivo assembly** (in-vivo homologous recombination)
   - **Gateway** (BP / LR)
   - **CRISPR** (HDR)
   - **Cre/Lox recombination**
   - **Ligation** (sticky/blunt)
   - **Recombinase**, **Polymerase extension**, **Reverse complement**, etc.
3. Select input sequences (usually checkboxes for existing nodes), fill parameters (homology length, enzymes, primers, guide, etc.), and click **SUBMIT**.
4. A new node (e.g., "Gibson assembly of fragments") appears with product length/topology and a circular-map thumbnail; continue with "Use this sequence in a new step" or + for multi-step strategies.
5. Node icons: verification/info, edit name, open in sequence editor (**See sequence in main editor**), download sequence (**Download sequence**, usually GenBank), and delete node and children (**Delete source and children**).
6. In the SEQUENCE tab switch to **Circular Map** for the circular map, **Linear Map** for linear annotations, and **Properties** for sequence properties.

### 6.5 引物设计与管理 / Primer Design and Management

**中文：** `PRIMERS` 标签页管理引物列表：可添加引物、从文件导入、下载引物表；在构建步骤（PCR/Gibson/Gateway 等）中引物也会被自动创建或关联。OpenCloning 的引物设计工具可设计：
- 简单引物对（simple pair，可带限制性酶切位点/尾序列）
- Gibson 组装引物（带同源臂）
- 同源重组引物
- 以及对应 Gateway/CRISPR 等步骤的引物（通过网页表单或 MCP）。

**English:** The `PRIMERS` tab manages the primer list: add primers, import from file, download primer tables; primers are also created/linked automatically in PCR/Gibson/Gateway steps. OpenCloning's primer-design tools support:
- Simple primer pairs (optionally with restriction sites/tails)
- Gibson assembly primers (with homology arms)
- Homologous recombination primers
- Step-specific primers for Gateway/CRISPR, etc. (via the web form or MCP).

### 6.6 序列编辑器与 Circular Map / Sequence Editor and Circular Map

**中文：**
- 点击任意序列节点的 **See sequence in main editor** 后进入 `SEQUENCE` 标签页。
- 顶部有 `Linear Map`、`Sequence Map`、`Circular Map`、`Properties` 子标签；对环状序列 `Circular Map` 可用。
- Circular Map 显示环状骨架、刻度、特征箭头及标签；颜色来自特征 `color` 字段。本便携包通过 `geneious-theme.js` 注入 `window.tg_featureTypeOverrides`，把默认特征类型颜色映射为 Geneious 调色板（CDS 黄、promoter 黄绿、RBS 蓝、terminator 橙、protein_bind 棕等）。如果 GenBank 中某特征自带显式 `/color` 注释，则该显式颜色优先。
- 该视图可交互查看/选择特征，但上游 OpenCloning 3.5.0 的网页界面**没有直接导出 PNG/SVG 地图的按钮**（下载菜单主要导出序列格式：GenBank/FASTA/JSON）。需要最终地图文件时，请使用 UGENE Circular View 或 `vd.py map`（见第 7.6 节）。

**English:**
- Click **See sequence in main editor** on any sequence node to enter the `SEQUENCE` tab.
- Sub-tabs: `Linear Map`, `Sequence Map`, `Circular Map`, and `Properties`; `Circular Map` is available for circular sequences.
- The Circular Map shows the ring backbone, ruler, feature arrows, and labels; colors come from each feature's `color` field. This package injects `window.tg_featureTypeOverrides` via `geneious-theme.js`, mapping default feature-type colors to the Geneious palette (CDS yellow, promoter yellow-green, RBS blue, terminator orange, protein_bind brown, etc.). Explicit GenBank `/color` notes on individual features take precedence.
- The map is interactive (view/select features), but the upstream OpenCloning 3.5.0 web UI has **no direct PNG/SVG map export button** (the download menu exports sequence formats such as GenBank/FASTA/JSON). For final map files use UGENE Circular View or `vd.py map` (Section 7.6).

### 6.7 导出与保存 / Exporting and Saving

| 操作 Operation | 中文 | English |
|---|---|---|
| 导出单个产物 | 节点上的 Download 图标 → 选择序列格式（通常 GenBank） | Download icon on the node → choose sequence format (usually GenBank) |
| 下载引物表 | PRIMERS 标签页 → Download Primers | PRIMERS tab → Download Primers |
| 描述文本 | DESCRIPTION 标签页 → Save description | DESCRIPTION tab → Save description |
| 数据模型 | DATA MODEL 标签页查看/复制策略 JSON | DATA MODEL tab to view/copy strategy JSON |
| 保存浏览器数据 | 数据保存在当前浏览器会话/本地存储；长期保存请始终下载 GenBank/策略文件 | Data lives in the current browser session/local storage; for long-term storage always download GenBank/strategy files |

**中文：** 不同项目的 OpenCloning 版本可能在浏览器刷新后保留部分策略数据；但为了可重复性和备份，建议完成每个步骤后立即下载 GenBank，并保存策略 JSON（DATA MODEL/MCP）。

**English:** Depending on the OpenCloning version, some strategy data may persist in browser storage across reloads; for reproducibility and backup, download GenBank after each step and save the strategy JSON (DATA MODEL/MCP).

---

## 7. 集成新功能详解 / Integrated Features in Detail

### 7.1 10 个向导式工作流 / Ten Wizard Workflows

**中文：** 所有模板位于 `UGENE\data\workflow_samples\OpenCloning\`，也可在 UGENE `Workflow Designer → Samples → OpenCloning` 中选择。模板通过外部工具元素调用 `oc-bridge.exe`，输入输出均为 GenBank。

**English:** All templates live in `UGENE\data\workflow_samples\OpenCloning\` and appear in UGENE `Workflow Designer → Samples → OpenCloning`. They call `oc-bridge.exe` via external-tool elements, and both inputs and outputs are GenBank.

| # | 模板 / Template | 输入 / Inputs | 关键参数（默认）/ Key parameters (default) | 输出 / Output |
|---|---|---|---|---|
| 01 | **Gibson Assembly (2 fragments)** / Gibson 组装（2 片段） | 2 个 GenBank 片段 / 2 GenBank fragments | min-homology 40; circular-only true; product-name | `gibson_product.gb` |
| 02 | **Gibson Assembly (3 fragments)** / Gibson 组装（3 片段） | 3 个片段 / 3 fragments | min-homology 40; circular-only true; product-name | `gibson3_product.gb` |
| 03 | **Golden Gate (2 fragments)** / Golden Gate（2 片段） | 2 个片段（未消化）/ 2 uncut fragments | enzymes `BsaI`; circular-only true; sort-by-recognition-sites true; product-name | `golden_gate_product.gb` |
| 04 | **Golden Gate (3 fragments)** / Golden Gate（3 片段） | 3 个片段 / 3 fragments | 同上 / same | `golden_gate3_product.gb` |
| 05 | **PCR** / 电子 PCR | 1 个模板 / 1 template | forward/reverse primer; min-annealing 14; product-name | `pcr_product.gb` |
| 06 | **Restriction Digest** / 限制性酶切 | 1 个质粒/片段 / 1 plasmid/fragment | enzymes `EcoRI`; output folder | 多个片段 GenBank 写入目录 / fragment GenBank files in folder |
| 07 | **In-Fusion Assembly (2 fragments)** / In-Fusion（2 片段） | 2 个片段 / 2 fragments | min-homology 15; circular-only true; product-name | `in_fusion_product.gb` |
| 08 | **Homologous Recombination** / 同源重组 | 模板 + 插入/供体 / template + insert/donor | min-homology 40; product-name | `hr_product.gb` |
| 09 | **Gateway (BP/LR)** / Gateway BP/LR | 2 个底物 / 2 substrates | reaction-type BP or LR; greedy; circular-only false; only-multi-site false; product-name | `gateway_product.gb` |
| 10 | **CRISPR HDR** / CRISPR 同源定向修复 | 模板 + 供体/插入 / template + donor | guide RNA spacer (required); min-homology 40; product-name | `crispr_product.gb` |

**中文说明：**
- 运行每个向导后结果默认写入 `<portable>\workflow_output\<timestamp>\`；如果同一次运行产生多个产物（如 Gateway/酶切），额外产物会按名称追加 `_2` 等后缀。
- 向导中的参数由 UGENE 传入外部工具命令行；参数名与 CLI 一致（见 7.2）。
- 若向导找不到模板、弹窗要求选择输出目录或外部工具报错，请参考第 10 节。

**English notes:**
- Each wizard writes results to `<portable>\workflow_output\<timestamp>\` by default; when a run produces multiple products (e.g., Gateway/digest), additional products get `_2`-style suffixes.
- Wizard parameters are passed to the external-tool command line; names match the CLI (Section 7.2).
- If a wizard cannot find its template, asks for an output folder, or the external tool fails, see Section 10.

### 7.2 命令行桥接 `oc-bridge.exe` / CLI Bridge

**中文：** `oc-bridge.exe` 是 C# 启动器，实际执行 `opencloning_bridge.py`（使用内置 Python 运行时，在进程内调用 OpenCloning FastAPI 端点）。它**不启动服务器、不占端口**，输出 JSON 摘要并写出 GenBank 文件。可在 `cmd`、PowerShell、批处理或 AI Agent 中调用。

**English:** `oc-bridge.exe` is a C# launcher that runs `opencloning_bridge.py` (using the bundled Python runtime, calling OpenCloning FastAPI endpoints in-process). It **starts no server and opens no port**, prints a JSON summary, and writes GenBank files. Use it from `cmd`, PowerShell, batch files, or AI agents.

**通用约定 / Common conventions:**
- 多个输入用重复的 `--input` 传递；顺序重要（例如 HR/CRISPR 为 template 后 insert，Gateway 顺序见文档）。
- 布尔参数可写 `--circular-only true|false`（不带值时通常表示 true）。
- 输出选择：`--output FILE.gb` 写单个文件；`--out-dir DIR [--prefix P]` 写目录/前缀；`--report FILE.json` 写步骤报告。
- 退出码 0 表示成功；错误以 stderr 文本或非零退出码返回。

- Pass repeated `--input` flags for multiple inputs; order matters (e.g., HR/CRISPR: template then insert; Gateway order as documented).
- Boolean flags accept `--circular-only true|false` (a bare flag usually means true).
- Outputs: `--output FILE.gb` for one file; `--out-dir DIR [--prefix P]` for directory/prefix outputs; `--report FILE.json` for a step report.
- Exit code 0 means success; errors go to stderr or return non-zero.

| 命令 Command | 中文用途与主要参数 | English Purpose and Key Options |
|---|---|---|
| `doctor` | 检查运行时与 OpenCloning API 版本 | Check runtime and OpenCloning API version |
| `info FILE` | 输出 GenBank/FASTA 摘要（长度、拓扑、特征等 JSON） | Print JSON summary of a GenBank/FASTA file (length, topology, features, etc.) |
| `digest --input F --enzymes EcoRI,BamHI [--out-dir D]` | 限制性酶切，输出每个片段 GenBank | Restriction digest; writes each fragment as GenBank |
| `gibson --input A --input B [--input C] --min-homology 40 --circular-only true --name N --output out.gb --report r.json` | Gibson 组装 | Gibson assembly |
| `restriction-ligation --input A --input B --enzymes BsaI --circular-only true --sort-by-recognition-sites true --output out.gb` | 酶切-连接 / Golden Gate | Restriction-ligation / Golden Gate |
| `in-fusion --input A --input B --min-homology 15 --circular-only true --output out.gb` | In-Fusion 组装 | In-Fusion assembly |
| `in-vivo --input A --input B --min-homology 40 --circular-only true --output out.gb` | 体内同源组装 | In-vivo assembly |
| `homologous-recombination --input TEMPLATE --input INSERT --min-homology 40 --output out.gb` | 同源重组 | Homologous recombination |
| `gateway --input A --input B --reaction-type BP\|LR [--greedy true] [--circular-only true] [--only-multi-site true] --output out.gb` | Gateway BP/LR 反应 | Gateway BP/LR reaction |
| `crispr --input TEMPLATE --input DONOR --guide GUIDE [--guide GUIDE2] --min-homology 40 --output out.gb` | CRISPR HDR 模拟 | CRISPR HDR simulation |
| `cre-lox --input A [--input B] --out-dir D` | Cre/Lox 重组 | Cre/Lox recombination |
| `ligation --input A --input B [--blunt true] [--allow-partial-overlap true] [--circular-only true] --output out.gb` | DNA 连接 | DNA ligation |
| `pcr --template T --forward SEQ --reverse SEQ [--min-annealing 14] [--allowed-mismatches N] --name N --output out.gb` | 电子 PCR | In-silico PCR |
| `primers --mode simple-pair\|gibson\|homologous-recombination ... [--output primers.json]` | 克隆引物设计（见下表） | Cloning primer design (see below) |

**`primers` 三种模式 / Three `primers` modes:**

| 模式 Mode | 关键参数 Key options | 中文说明 |
|---|---|---|
| `simple-pair` | `--template FILE --region START..END [--reverse] [--left-enzyme E] [--right-enzyme E] [--left-enzyme-inverted] [--right-enzyme-inverted] [--filler-bases SEQ] [--spacer SEQ] [--min-hybridization N] [--target-tm T]` | 简单引物对；`--region` 为 1-based 闭区间 `START..END`；可加限制性酶切位点尾巴 |
| `gibson` | `--template FILE[@START..END][!r]`（可重复） `--homology-length N --min-hybridization N --target-tm T [--circular true]` | Gibson 组装引物；支持多个模板片段及片段区域/反向标记 |
| `homologous-recombination` | `--template FILE --region START..END [--reverse] --target TARGET --target-region START..END --homology-length N --min-hybridization N --target-tm T` | 同源重组引物（插入片段/靶标区间） |

**示例 / Examples:**

```bat
REM Gibson assembly (2 fragments)
UGENE\opencloning\bridge\oc-bridge.exe gibson ^
  --input examples\frag1.gb --input examples\frag2.gb ^
  --min-homology 40 --circular-only true --name MyPlasmid ^
  --output MyPlasmid.gb --report MyPlasmid_report.json

REM Golden Gate with BsaI
UGENE\opencloning\bridge\oc-bridge.exe restriction-ligation ^
  --input partA.gb --input partB.gb --enzymes BsaI ^
  --circular-only true --sort-by-recognition-sites true ^
  --name MyGoldenGate --output MyGoldenGate.gb

REM PCR with primer pair
UGENE\opencloning\bridge\oc-bridge.exe pcr ^
  --template template.gb --forward ACGTACGTACGTACGTACGT ^
  --reverse AAAAAAAAAAAAAAAAAAAA --min-annealing 14 ^
  --name Amplicon --output Amplicon.gb

REM Primer design for a region
UGENE\opencloning\bridge\oc-bridge.exe primers --mode simple-pair ^
  --template vector.gb --region 100..800 --left-enzyme EcoRI --right-enzyme BamHI ^
  --min-hybridization 18 --target-tm 58 --output primers.json
```

**中文：** `oc-bridge.exe` 的完整选项可通过 `oc-bridge.exe <command> --help` 查看。所有命令的输出 JSON 可能包含多个产物（`products` 数组，含 `file`、`name`、`length`、`circular` 等字段）；`--report` 记录 OpenCloning 的 source/参数信息。

**English:** See `oc-bridge.exe <command> --help` for all options. Output JSON may contain multiple products (a `products` array with `file`, `name`, `length`, `circular`, etc.); `--report` records the OpenCloning source/parameters.

### 7.3 本地 OpenCloning 网页版（离线） / Local OpenCloning Web App

**中文：** 详见第 6 节。与桥接层的关系：两者共享同一份内置 OpenCloning 3.5.0 与同一个 Python 运行时，互不依赖；网页版适合手动交互/多步策略，`oc-bridge.exe` 适合脚本化/批处理。网页版通过 `config/web/opencloning_web.py` 启动 Uvicorn，`SERVE_FRONTEND=1` 托管内置前端；pLannotate 与 Assembler 默认禁用。

**English:** See Section 6. The web app and bridge share the same bundled OpenCloning 3.5.0 and Python runtime but are independent: the web app suits manual interactive/multi-step work; `oc-bridge.exe` suits scripted/batch work. The web app runs Uvicorn via `opencloning_web.py` with `SERVE_FRONTEND=1` serving the bundled frontend; pLannotate and Assembler are disabled by default.

### 7.4 启动器与 8 种语言 / Launcher and 8 UI Languages

**中文：** 启动器是 C# WinForms 程序（`Launcher.cs`），支持右上角语言下拉框（顺序：English、简体中文、繁體中文、Русский、日本語、Français、한국어、Deutsch）。首次启动根据 Windows 显示语言自动选择；切换立即生效并写入 `launcher_language.txt`；删除该文件即可恢复系统默认。主界面可打开 10 个向导之一、空白 UGENE 或本地 OpenCloning 网页；下方工具按钮启动 MCP、安装技能、配置 MCP、打开示例目录/离线手册/使用说明/Release Notes/修改说明。

**English:** The launcher is a C# WinForms app (`Launcher.cs`) with a top-right language dropdown (English, Simplified Chinese, Traditional Chinese, Russian, Japanese, French, Korean, German). On first launch it selects from the Windows display language; switching takes effect immediately and writes `launcher_language.txt`; delete it to restore the default. Main actions open one of the 10 wizards, blank UGENE, or the local OpenCloning web app; the lower tool buttons start MCP, install skills, configure MCP, open examples/offline manual/portable guide/Release Notes/customization manual.

### 7.5 AI 技能（`vector-design` 与 `plasmid-map`） / AI Skills

**安装 / Install:** 双击 `安装vector-design技能.bat`（复制到 `%USERPROFILE%\.agents\skills\vector-design\` 与 `...\plasmid-map\`），或在 Agent 中手动复制 `UGENE\opencloning\skill\` 下两个目录。 / Double-click `安装vector-design技能.bat` (copies to `%USERPROFILE%\.agents\skills\vector-design\` and `...\plasmid-map\`), or copy both folders under `UGENE\opencloning\skill\` manually.

**`vd.py` 命令 / Commands:**

| 命令 Command | 中文说明 | English Description |
|---|---|---|
| `vd.py doctor` | 检查便携包定位、bridge/运行时版本 | Check portable package location and bridge/runtime versions |
| `vd.py bridge <cmd> ...` | 透传 `oc-bridge.exe` 的所有子命令 | Pass through any `oc-bridge.exe` subcommand |
| `vd.py info FILE` | 打印输入文件摘要 JSON | Print input file summary JSON |
| `vd.py map FILE -o OUT` | **默认用 UGENE Circular View 出图**（见 7.6） | **Render with UGENE Circular View by default** (see 7.6) |
| `vd.py map FILE --renderer plasmid-map -o out.svg` | 强制使用 headless `draw_plasmid_map.py`（带酶切位点） | Force headless `draw_plasmid_map.py` (with restriction-site chips) |
| `vd.py web [--port N] [--no-browser]` | 启动本地 OpenCloning 网页版 | Start the local OpenCloning web app |
| `vd.py templates` / `vd.py examples` | 列出 10 个工作流模板 / 示例片段 | List the 10 workflow templates / example fragments |

**`vd.py map` 常用参数 / Common `vd.py map` options:**

| 参数 Option | 中文说明 | English Description |
|---|---|---|
| `-o, --out FILE` | 输出文件（默认 `<input>_ugene_map.png`；扩展名决定 PNG/SVG/PDF/JPG/BMP/TIFF/PS） | Output file (default `<input>_ugene_map.png`; extension selects PNG/SVG/PDF/JPG/BMP/TIFF/PS) |
| `--renderer ugene\|plasmid-map` | 默认 `ugene`；失败/线性序列自动回退 `plasmid-map`（除非 `--no-fallback`） | Default `ugene`; falls back to `plasmid-map` on failure/linear input unless `--no-fallback` |
| `--rotation DEG` | UGENE 环状视图旋转角度 0–360（默认 0） | UGENE Circular View rotation 0–360 (default 0) |
| `--label-font N` / `--ruler-font N` / `--title-font N` | 注释/标尺/标题字号 | Annotation/ruler/title font sizes |
| `--label-position Outside\|Inside\|Inside/Outside\|None` | 标签位置（默认 Outside） | Label position (default Outside) |
| `--scale N` | 导出相对屏幕的倍率（默认 2） | Export scale vs on-screen widget (default 2) |
| `--width N` / `--height N` | 指定导出像素尺寸（覆盖 scale） | Explicit export pixel dimensions (override scale) |
| `--no-crop` | PNG 类导出保留白边 | Keep white margins for PNG-family exports |
| `--keep-open` / `--no-maximize` / `--no-fallback` | 调试图选项 | Debugging options |

**中文：** `vd.py map` 默认调用 `plasmid-map` 技能中的 `render_ugene_map.py`（内部用 PowerShell UIAutomation 控制 UGENE GUI），需要 Windows、PowerShell 5.1、便携包内的 `ugeneui.exe`，且输入必须是环状 GenBank。运行前必须关闭已打开的 UGENE 窗口；脚本导出完成后会自动关闭自己启动的 UGENE 进程（除非 `--keep-open`）。PNG/JPG/BMP/TIFF 自动裁剪白边；SVG/PDF 按 UGENE 视口画布导出（不裁剪）。

**English:** `vd.py map` defaults to `render_ugene_map.py` in the `plasmid-map` skill (which uses PowerShell UIAutomation to drive the UGENE GUI). It requires Windows, PowerShell 5.1, the bundled `ugeneui.exe`, and a circular GenBank input. Close any running UGENE GUI window first; the script closes the UGENE process it launched after export (unless `--keep-open`). PNG/JPG/BMP/TIFF are auto-cropped to the drawing; SVG/PDF use UGENE's viewport canvas (not cropped).

**Agent 用法示例 / Agent prompt example:**

```text
请把 pcr_vector.gb 和 pcr_insert.gb 用 Gibson 组装成环状质粒（最小同源 20 bp），
输出 GenBank，并用 UGENE Circular View 导出 Geneious 配色的载体图。
/ Assemble pcr_vector.gb and pcr_insert.gb by Gibson (min homology 20 bp),
export GenBank, and render a vector map with UGENE Circular View in the Geneious palette.
```

### 7.6 UGENE 默认载体图渲染 / Default UGENE Vector-Map Rendering

**中文流程（自动化脚本实际执行）/ 中文：**
1. 启动便携 UGENE 并打开输入 GenBank（自动最大化以保证标签空间）。
2. 等待 Circular View 出现（旋转滑条最大值 360）。
3. 在右侧 `Circular View Settings` 设置标题字号、标尺字号、注释字号、标签位置（默认 Outside）和旋转角度。
4. 点击 `Save circular view as image...`，在导出对话框设置文件名、格式和尺寸（默认按屏幕 2×）。
5. 导出完成后裁剪白边（PNG 类）并关闭 UGENE。

**English:** Launch the portable UGENE with the GenBank file, set Circular View settings and rotation, trigger "Save circular view as image...", export at 2× scale, crop white margins, and close UGENE.

**配色 / Colors:** 特征颜色来自便携包 `UGENE.ini` 的 Geneious 主题（第 5.2 节、附录 B），默认 UGENE Circular View 自动读取。 / Feature colors come from the portable `UGENE.ini` Geneious theme (Section 5.2, Appendix B), read automatically by UGENE Circular View.

**回退渲染器 / Fallback renderer:** `draw_plasmid_map.py` 为纯 Python 标准库 SVG 渲染器（可选 PNG 预览依赖 Edge/Chrome），带 31 种常见酶切位点标注；适合无界面环境或线性输入（自动回退）。 / `draw_plasmid_map.py` is a stdlib-only SVG renderer (optional PNG preview via Edge/Chrome) with 31 common restriction-site chips; suitable for headless environments or linear input (automatic fallback).

### 7.7 OpenCloning MCP Server / MCP 对话模式

**中文：**
- 启动：双击 `启动OpenCloningMCP.bat`，保持控制台窗口打开；端点 `http://localhost:8002/mcp`（请使用 `localhost`，不要用 `127.0.0.1`），策略存放在本地 SQLite，30 分钟不活动自动清理。
- 环境变量：`OPENCLONING_MCP_PORT`（默认 8002）、`OPENCLONING_MCP_DB_URL`（默认包内 `mcp\opencloning_mcp.sqlite`）。
- 注册到 ZCode：双击 `配置ZCode-MCP.bat`（备份并合并写入 `%USERPROFILE%\.zcode\cli\config.json`），重启 ZCode 后在 Settings → MCP 检查 `opencloning` 已连接。
- 注册到 VS Code：双击 `配置VSCode-MCP.bat`（写入 `%APPDATA%\Code\User\mcp.json`），或 `MCP: Open User Configuration` 手动加入 `{"servers":{"opencloning":{"type":"http","url":"http://localhost:8002/mcp"}}}`。
- Claude Code：`claude mcp add --transport http -s user opencloning http://localhost:8002/mcp`。
- 能力：约 30+ MCP 工具，支持序列导入、多步克隆策略（Gibson/Golden Gate 等）、引物设计、Gateway、CRISPR HDR、注释、策略 JSON 导出等。MCP 是上游 `opencloning-mcp 0.1.0` 实验性 proof-of-concept，接口可能变化；不启动 MCP 不影响 UGENE、网页版、CLI 或技能。

**English:**
- Start: double-click `启动OpenCloningMCP.bat` and keep the console open; endpoint `http://localhost:8002/mcp` (use `localhost`, not `127.0.0.1`); strategies are stored in local SQLite and cleaned up after 30 minutes of inactivity.
- Environment: `OPENCLONING_MCP_PORT` (default 8002), `OPENCLONING_MCP_DB_URL` (default package `mcp\opencloning_mcp.sqlite`).
- ZCode registration: double-click `配置ZCode-MCP.bat` (backs up and merges into `%USERPROFILE%\.zcode\cli\config.json`); restart ZCode and confirm `opencloning` is connected in Settings → MCP.
- VS Code registration: double-click `配置VSCode-MCP.bat` (writes `%APPDATA%\Code\User\mcp.json`), or use `MCP: Open User Configuration` and add `{"servers":{"opencloning":{"type":"http","url":"http://localhost:8002/mcp"}}}`.
- Claude Code: `claude mcp add --transport http -s user opencloning http://localhost:8002/mcp`.
- Capabilities: ~30+ MCP tools for sequence import, multi-step cloning strategies (Gibson/Golden Gate, etc.), primer design, Gateway, CRISPR HDR, annotations, strategy JSON export, etc. MCP is the upstream `opencloning-mcp 0.1.0` experimental proof-of-concept; its interface may change. Not starting MCP does not affect UGENE, the web app, CLI, or skills.

### 7.8 Geneious 配色、多文档窗口与 96 DPI / Geneious Palette, Multi-Document Windows, and 96 DPI

**中文：**
- `UGENE.ini [annotation_settings]` 写入了 78 组 / 84 个特征类型的 Geneious 颜色（原始 GenBank key 与 UGENE visual name 双拼写），包括 `CDS` 黄、`promoter` 黄绿、`terminator` 橙、`RBS` 蓝、`protein_bind` 棕、`source` 基因蓝等；`source` 默认可见。
- `tabbed_windows=false`：每个序列视图独立窗口；要恢复标签页，使用 `Window → Window layout → Tabbed documents`。
- `启动UGENE-OpenCloning.bat` 设置 `QT_FONT_DPI=96`，适配 150% Windows 缩放下的字体与控件。
- 环形图标签显示 `/label`（通过 `show_quals`/`quals=label`），见第 5.2 节。

**English:**
- `UGENE.ini [annotation_settings]` contains Geneious colors for 78 groups / 84 feature types (dual spellings for raw GenBank keys and UGENE visual names), including yellow `CDS`, yellow-green `promoter`, orange `terminator`, blue `RBS`, brown `protein_bind`, blue `source`, etc.; `source` is visible by default.
- `tabbed_windows=false`: each sequence view is a separate window; restore tabs via `Window → Window layout → Tabbed documents`.
- `启动UGENE-OpenCloning.bat` sets `QT_FONT_DPI=96` for appropriate fonts/controls at 150% Windows scaling.
- Circular View labels show `/label` via `show_quals`/`quals=label` (Section 5.2).

### 7.9 离线手册与示例 / Offline Manual and Examples

**中文：** 便携包根目录 `manual\` 是完整离线 HTML 手册：UGENE 官方用户手册（740 页镜像）、OpenCloning 官方文档（32 页）、修改说明、便携指南、Release Notes 和技能文档；`manual\index.html` 提供标题搜索。`UGENE\opencloning\examples\` 提供 `frag1.gb`、`frag2.gb`、`pcr_template.gb`、`demo_vector.gb` 供练习。项目仓库另附 pET28a–St4CL1 文献复现报告（HTML/PDF）及截图。

**English:** `manual\` in the package root is a complete offline HTML manual: UGENE official user manual (740-page mirror), OpenCloning docs (32 pages), customization manual, portable guide, release notes, and skill docs; `manual\index.html` includes title search. `UGENE\opencloning\examples\` contains `frag1.gb`, `frag2.gb`, `pcr_template.gb`, and `demo_vector.gb` for practice. The project repository also includes the pET28a–St4CL1 literature reproduction report (HTML/PDF) and screenshots.

---

## 8. 完整实例教程 / Step-by-Step Tutorials

### 8.1 实例 A：pET-28a(+) + St4CL1 的 Gibson 构建（文献复现）/ Example A: pET-28a(+) + St4CL1 Gibson Build (Literature Reproduction)

**背景 / Background:** 依据 Kim et al. 2026（J Microbiol Biotechnol, PMC13341628）公开的引物与 pET-28a(+) / St4CL1 序列进行 in-silico 复现。目标：把 1629 bp St4CL1（去掉终止密码子）插入 pET-28a(+)，形成 C 端 His6 融合的 6862 bp 环状质粒。

**中文步骤：**
1. 准备输入：`pET28a_circular.gb`（5369 bp 环状）与 `St4CL1_gene.gb`（1629 bp）。
2. PCR 扩增载体骨架（使用论文 Table S2 引物 `pET28a_Vector_F/R`，min-annealing 14），得到 `pcr_vector.gb`（5236 bp）。
3. PCR 扩增 St4CL1 插入片段（引物 `pET28a_St4CL_F/R`），得到 `pcr_insert.gb`（1669 bp）。
4. Gibson 组装：`oc-bridge.exe gibson --input pcr_vector.gb --input pcr_insert.gb --min-homology 20 --circular-only true --name pET28a_St4CL1_His --output pET28a_St4CL1_His.gb`。
5. 验证：产物 6862 bp 环状；St4CL1 CDS 1626 bp 完全匹配；融合阅读框 1656 nt 编码 551 aa（542 aa St4CL1 + GSGHHHHHH），终止密码子 TGA；KanR 271 aa；启动子/终止子/RBS 完整。
6. 出图：`vd.py map pET28a_St4CL1_His_annotated.gb -o map.png --rotation 315 --scale 2`（UGENE Circular View，Geneious 配色）。

**English steps:**
1. Prepare inputs: `pET28a_circular.gb` (5369 bp circular) and `St4CL1_gene.gb` (1629 bp).
2. PCR-amplify the vector backbone with the paper's Table S2 primers `pET28a_Vector_F/R` (min-annealing 14) → `pcr_vector.gb` (5236 bp).
3. PCR-amplify the St4CL1 insert (`pET28a_St4CL_F/R`) → `pcr_insert.gb` (1669 bp).
4. Gibson assembly: `oc-bridge.exe gibson --input pcr_vector.gb --input pcr_insert.gb --min-homology 20 --circular-only true --name pET28a_St4CL1_His --output pET28a_St4CL1_His.gb`.
5. Validate: 6862 bp circular product; the 1626 bp St4CL1 CDS matches exactly; the 1656 nt fusion reading frame encodes 551 aa (542 aa St4CL1 + GSGHHHHHH) with TGA stop; KanR 271 aa; promoter/terminator/RBS intact.
6. Render: `vd.py map pET28a_St4CL1_His_annotated.gb -o map.png --rotation 315 --scale 2` (UGENE Circular View, Geneious palette).

### 8.2 实例 B：2 片段 Gibson（工作流向导）/ Example B: 2-Fragment Gibson Wizard

**中文：** 启动器选择 `OpenCloning Gibson Assembly (2 fragments)` → 输入 `frag1.gb`、`frag2.gb` → 参数 min-homology 40、circular-only 勾选、名称 `MyGibson` → Run workflow → 在 `workflow_output\<时间戳>\gibson_product.gb` 查看结果。 / Select the wizard, choose `frag1.gb`/`frag2.gb`, set min-homology 40, circular-only, name, run, and open `workflow_output\<timestamp>\gibson_product.gb`.

### 8.3 实例 C：Golden Gate 组装 / Example C: Golden Gate Assembly

**中文：**
- 输入应为**未消化的**片段，并在两端设计好与所选酶兼容的粘性末端/识别位点；不要在 Golden Gate 之前先单独用 `digest` 生成 GenBank 再连接（见第 11 节关于粘末端元数据的说明）。
- 命令：`oc-bridge.exe restriction-ligation --input part1.gb --input part2.gb --enzymes BsaI --circular-only true --sort-by-recognition-sites true --name MyGG --output MyGG.gb --report MyGG_report.json`。
- 若报 `No ligations were found` 或 `Too many possible paths`，检查酶是否真正切割输入、末端兼容性、是否接受部分重叠（`--allow-partial-overlap`）或平末端（`--blunt`），以及是否需要调整片段顺序/末端设计。

**English:**
- Inputs should be **uncut** fragments with compatible overhangs/recognition sites designed for the chosen enzyme; do not run `digest` to GenBank and then ligate for Golden Gate (see Section 11 on sticky-end metadata).
- Command: `oc-bridge.exe restriction-ligation --input part1.gb --input part2.gb --enzymes BsaI --circular-only true --sort-by-recognition-sites true --name MyGG --output MyGG.gb --report MyGG_report.json`.
- If it reports `No ligations were found` / `Too many possible paths`, check that the enzyme actually cuts the inputs, overhang compatibility, and whether partial overlaps (`--allow-partial-overlap`) or blunt ends (`--blunt`) are intended, and adjust fragment order/end design.

### 8.4 实例 D：引物设计 + PCR 验证 / Example D: Primer Design + PCR Verification

```bat
REM Design primers for a 700-bp region with restriction sites
oc-bridge.exe primers --mode simple-pair --template vector.gb --region 100..800 ^
  --left-enzyme EcoRI --right-enzyme BamHI --min-hybridization 18 ^
  --target-tm 58 --output primers.json

REM Run in-silico PCR with the designed primer sequences (replace with actual output)
oc-bridge.exe pcr --template vector.gb --forward <FORWARD_SEQ> --reverse <REVERSE_SEQ> ^
  --min-annealing 14 --name amplicon --output amplicon.gb
```

**中文：** 引物设计返回 JSON（含引物名称/序列）；先根据返回的序列检查尾序列与酶切位点是否符合设计，再进行 PCR 模拟验证产物长度与序列。 / Primer design returns JSON (names/sequences); verify the tails/sites, then run in-silico PCR to confirm product length and sequence.

### 8.5 实例 E：Gateway / CRISPR / 同源重组命令模板 / Example E: Gateway / CRISPR / HR Templates

```bat
REM Gateway BP; use LR for an entry clone -> destination reaction
oc-bridge.exe gateway --input attB_product.gb --input attP_donor.gb ^
  --reaction-type BP --circular-only true --name entry_clone --output entry_clone.gb

REM CRISPR HDR (template + donor with homology arms + guide spacer)
oc-bridge.exe crispr --input locus.gb --input donor.gb ^
  --guide GACCGTCAGGCATCGTAGCT --min-homology 40 ^
  --name edited_locus --output edited_locus.gb

REM Homologous recombination (template then insert)
oc-bridge.exe homologous-recombination --input template.gb --input insert.gb ^
  --min-homology 40 --name recombined --output recombined.gb
```

**中文：** 这些高级方法的具体输入结构（attB/attP/attL/attR 位点、guide 与 PAM 位置、同源臂设计）会影响组装结果；建议先在小体系/示例文件上验证，并参考第 6 节 OpenCloning 网页版的图形表单或官方文档（离线手册 `manual\OpenCloning\methods\`）。以上命令模板用于说明参数结构，不是特定实验的保证结果。

**English:** Input architecture for these advanced methods (attB/attP/attL/attR sites, guide/PAM placement, homology-arm design) affects assembly; validate first on small/test files and consult the OpenCloning web forms (Section 6) or official docs (`manual\OpenCloning\methods\`). The templates illustrate parameter structure, not guaranteed experimental outcomes.

---

## 9. 文件、数据与路径管理 / Files, Data, and Path Management

### 9.1 GenBank 约定 / GenBank Conventions

**中文：**
- 输入必须包含合法 `LOCUS` 行；bridge 对 UGENE/ApE 的非标准 LOCUS 行有归一化回退解析。
- 拓扑（`circular` / `linear`）影响组装与环状图：环状输入用 `circular`；需要环化产物时设置 `--circular-only true`。
- 特征注释（`/label`、`/gene`、`/note` 等）尽量在输入中保留；组装结果通常保留与片段对应的注释，具体取决于 OpenCloning 端点行为。
- 布尔值在 `.etc` 命令行中可写 `true`/`false`；工作流向导已封装好。

**English:**
- Inputs need a valid `LOCUS` line; the bridge has a normalization fallback for non-standard UGENE/ApE LOCUS lines.
- Topology (`circular` / `linear`) affects assembly and circular maps: use `circular` for circular inputs; set `--circular-only true` when circular products are required.
- Keep feature annotations (`/label`, `/gene`, `/note`, etc.) in inputs; assembly products usually carry fragment annotations, depending on OpenCloning endpoint behavior.
- Booleans in `.etc` command lines accept `true`/`false`; wizard workflows already encapsulate them.

### 9.2 输出目录与报告 / Output Folders and Reports

| 中文 | English |
|---|---|
| 工作流默认输出：`<package>\workflow_output\<timestamp>\`（每次运行一个子目录） | Default workflow output: `<package>\workflow_output\<timestamp>\` (one subfolder per run) |
| `oc-bridge.exe` 直接运行时：由 `--output` 或 `--out-dir`/`--prefix` 决定 | Direct `oc-bridge.exe` runs: controlled by `--output` or `--out-dir`/`--prefix` |
| 报告 JSON：`--report FILE.json`（记录 OpenCloning sources/参数） | Report JSON: `--report FILE.json` (records OpenCloning sources/parameters) |
| 载体图：由 `vd.py map -o` 指定；默认 `<input>_ugene_map.png` | Map: specified by `vd.py map -o`; default `<input>_ugene_map.png` |
| MCP 数据库：`UGENE\opencloning\mcp\opencloning_mcp.sqlite`（自动清理） | MCP database: `UGENE\opencloning\mcp\opencloning_mcp.sqlite` (auto-cleaned) |

### 9.3 移动、备份与清理 / Moving, Backups, and Cleanup

**中文：** 整个便携包可改名/换盘/换机器；不要只移动 `UGENE\UGENE.ini` 或部分子目录。迁移前建议关闭 UGENE/网页版/MCP；清理输出可定期删除 `workflow_output\` 下的旧时间戳目录，但不要删除 `workflow_output\` 本身。若外部工具配置损坏，可运行：
`UGENE\opencloning\runtime\python\python.exe UGENE\opencloning\bridge\sanitize_ugene_ini.py UGENE\UGENE.ini`
然后重启 UGENE。

**English:** The whole package can be renamed/moved across drives/machines; do not move only `UGENE\UGENE.ini` or partial subfolders. Close UGENE/web app/MCP before moving. Cleanup can delete old timestamp folders under `workflow_output\`, but keep `workflow_output\` itself. If external-tool settings get corrupted, run:
`UGENE\opencloning\runtime\python\python.exe UGENE\opencloning\bridge\sanitize_ugene_ini.py UGENE\UGENE.ini`
then restart UGENE.

---

## 10. 故障排查 / Troubleshooting

| 现象 Symptom | 中文原因与处理 | English Cause and Fix |
|---|---|---|
| 启动器点击流程无反应或不弹向导 | 检查便携包路径是否完整、`UGENE\opencloning\workflows\*.uwl` 是否存在；启动器已修正路径并传入 `-workflow-output-dir`。必要时直接运行 `启动UGENE-OpenCloning.bat`。 | Check package integrity and that `UGENE\opencloning\workflows\*.uwl` exists; launcher fixes paths and passes `-workflow-output-dir`. Alternatively run `启动UGENE-OpenCloning.bat`. |
| 打开向导仍弹出 “Choose Output Directory” | 使用启动器或 `启动UGENE-OpenCloning.bat`（自动传参）；或手动选一个可写目录；也可在 `Settings → Preferences → Workflow Designer` 设置默认输出目录。 | Use the launcher/`启动UGENE-OpenCloning.bat` (auto args), choose a writable folder manually, or set a default in `Settings → Preferences → Workflow Designer`. |
| 界面字体过大/错位 | 使用 `启动UGENE-OpenCloning.bat` 或 Launcher 启动（`QT_FONT_DPI=96`）。 | Start via `启动UGENE-OpenCloning.bat` or the launcher (`QT_FONT_DPI=96`). |
| 工作流报错“tool not found”或 `%UCUST_OPENCLONING_BRIDGE%` | 运行 `sanitize_ugene_ini.py` 清理配置后重启 UGENE；确认 `UGENE\opencloning\bridge\oc-bridge.exe` 存在。 | Run `sanitize_ugene_ini.py` and restart UGENE; verify `oc-bridge.exe` exists. |
| Gibson 报 `No assembly with at least N bps of homology` | 降低 `--min-homology`；检查片段末端是否真有同源；确认片段顺序/正反向；用 `info` 检查文件。 | Lower `--min-homology`; verify terminal homology, fragment order/orientation; inspect with `info`. |
| `These enzymes do not cut` | 酶名拼写错误或输入确实无该位点；检查序列/拓扑；确认酶识别序列在输入中存在。 | Misspelled enzyme or no site; check sequence/topology and site presence. |
| Golden Gate 报 `No ligations were found` / `Too many possible paths` | 检查酶切位点与粘性末端兼容性；使用未消化片段；必要时调整末端设计，谨慎使用 `--allow-partial-overlap` 或 `--blunt`。 | Check enzyme sites/overhangs; use uncut fragments; adjust end design; use `--allow-partial-overlap`/`--blunt` only when intended. |
| 引物设计报 `No pair of annealing primers was found` | 降低 `--min-hybridization` 或调整区域/Tm；检查 `--region` 的 1-based 坐标与方向；确认模板方向。 | Lower `--min-hybridization` or adjust region/Tm; check 1-based region and orientation. |
| `Could not determine molecule_type` | 输入可能是非标准 LOCUS；bridge 会尝试归一化，若仍失败，用 UGENE/工具修复 LOCUS 或提供 FASTA/标准 GenBank。 | Input may have an unusual LOCUS; bridge tries normalization; if it still fails, fix the LOCUS in UGENE/another tool or provide FASTA/standard GenBank. |
| 本地 OpenCloning 网页打不开 | 保持 `启动OpenCloningWeb.bat` 控制台窗口运行，查看控制台显示的实际端口；访问 `http://127.0.0.1:<port>/`；检查端口占用或 `OPENCLONING_NO_BROWSER`。 | Keep the `启动OpenCloningWeb.bat` console open and use the printed port; check `OPENCLONING_NO_BROWSER`/port conflicts. |
| 网页版特征颜色不是 Geneious | 确认 `UGENE\opencloning\web\frontend\geneious-theme.js` 存在且 `index.html` 在模块脚本前加载它；清除浏览器缓存/强制刷新；显式 `/color` 注释会覆盖默认映射。 | Verify `geneious-theme.js` exists and is loaded before the module script in `index.html`; hard-refresh/clear cache; explicit `/color` notes override defaults. |
| OpenCloning Circular Map 无法导出图片 | 上游 3.5.0 网页版没有直接图片导出；用 UGENE Circular View 或 `vd.py map`。 | Upstream 3.5.0 has no direct image export; use UGENE Circular View or `vd.py map`. |
| `vd.py map` 报找不到 UGENE 或 UGENE 已运行 | 确认 Windows、便携包内 `UGENE\ugeneui.exe` 存在；关闭已打开的 UGENE 窗口后再试；线性序列不支持环状视图，会自动回退 `plasmid-map`。 | Verify Windows and bundled `ugeneui.exe`; close any running UGENE window; linear inputs fall back to `plasmid-map`. |
| `vd.py map` PNG 被裁剪/缺标签 | 调整 `--rotation`（例如 315）；确认输入是环状且注释含 `/label`；增大 `--scale` 或指定 `--width/--height` 保持宽高比。 | Adjust `--rotation` (e.g. 315); ensure circular input with `/label`; increase `--scale` or set `--width/--height` with same aspect ratio. |
| MCP 客户端连接失败 | 先运行 `启动OpenCloningMCP.bat`；使用 `http://localhost:8002/mcp`（不是 127.0.0.1）；检查端口/防火墙；重启客户端。 | Start `启动OpenCloningMCP.bat` first; use `http://localhost:8002/mcp` (not 127.0.0.1); check port/firewall; restart client. |
| UGENE 与网页/CLI 同时运行异常 | 不要同时运行 `ugeneui.exe` 和 `ugenecl.exe`；网页版与 bridge 可共享运行时但避免同时写入相同输出文件。 | Never run `ugeneui.exe` and `ugenecl.exe` together; web app and bridge share the runtime but avoid writing the same outputs concurrently. |

---

## 11. 限制、注意事项与免责声明 / Limitations, Cautions, and Disclaimers

**中文：**
1. **In-silico only / 仅计算模拟：** 本工具用于设计、模拟与验证；结果需通过实际 PCR、酶切、连接/组装、转化和测序确认。
2. **GenBank 不保存粘末端元数据：** OpenCloning 的 sticky-end overhang 信息不会写入 GenBank；因此不要先把 `digest` 产生的 GenBank 文件串联到粘末端 `ligation`，限制性组装请使用 Golden Gate 工作流（原始未切片段 + 酶），或使用导出/策略 JSON 保留完整信息。
3. **CRISPR / Gateway 等高级流程：** CRISPR 仅提供 OpenCloning HDR 模拟（需用户提供 guide）；Gateway 需正确的 att 位点结构；结果依赖输入序列与参数。
4. **离线限制：** pLannotate 自动注释、Assembler、Addgene/NCBI 在线导入需要网络或外部服务，默认禁用；本地网页版仅提供离线功能。
5. **MCP 实验性：** `opencloning-mcp 0.1.0` 是上游 proof-of-concept，工具接口/行为可能变化；技能 + CLI 不依赖 MCP。
6. **外部工具与数据库：** UGENE 的比对/NGS 外部工具需单独安装；本包只内置 OpenCloning/Python 相关依赖。
7. **非官方项目：** 本包为社区构建，与 UniPro/UGENE、Geneious、OpenCloning 官方无隶属或背书关系；UGENE 为 GPL-2.0，OpenCloning 为 MIT，Geneious 为权利人商标（配色主题仅为迁移便利的近似设置）。

**English:**
1. **In-silico only:** this tool is for design, simulation, and verification; confirm results by real PCR, digestion, ligation/assembly, transformation, and sequencing.
2. **GenBank does not preserve sticky-end metadata:** OpenCloning overhang metadata is not written to GenBank, so do not chain `digest` GenBank outputs into sticky-end `ligation`; use the Golden Gate workflow (original uncut fragments + enzyme) or retain strategy JSON for full metadata.
3. **Advanced methods (CRISPR/Gateway/etc.):** CRISPR provides OpenCloning HDR simulation only (user-supplied guides); Gateway requires correct att-site architecture; results depend on input sequences and parameters.
4. **Offline limits:** pLannotate automatic annotation, Assembler, and Addgene/NCBI online imports require network/external services and are disabled by default; the local web app offers offline features only.
5. **Experimental MCP:** `opencloning-mcp 0.1.0` is an upstream proof-of-concept; tool interfaces/behavior may change. Skill + CLI does not depend on MCP.
6. **External tools/databases:** UGENE alignment/NGS external tools must be installed separately; this package bundles only OpenCloning/Python dependencies.
7. **Unofficial project:** community build, not affiliated with or endorsed by UniPro/UGENE, Geneious, or OpenCloning. UGENE is GPL-2.0, OpenCloning is MIT, and Geneious is a trademark of its owner (the color theme is a convenience approximation).

---

## 12. 附录 / Appendices

### 附录 A：常用路径与快捷方式 / Appendix A: Common Paths and Shortcuts

| 中文 | English | 路径 Path |
|---|---|---|
| 启动器 | Launcher | `UGENE-OpenCloning-Launcher.exe` |
| 启动 UGENE | Launch UGENE | `启动UGENE-OpenCloning.bat` |
| 启动本地 OpenCloning 网页 | Launch OpenCloning web app | `启动OpenCloningWeb.bat` / `OpenCloning Web.lnk` |
| 启动 MCP | Start MCP | `启动OpenCloningMCP.bat` |
| 安装技能 | Install skills | `安装vector-design技能.bat` |
| 创建快捷方式 | Create shortcuts | `创建快捷方式.bat` |
| CLI bridge | CLI bridge | `UGENE\opencloning\bridge\oc-bridge.exe` |
| 内置 Python | Bundled Python | `UGENE\opencloning\runtime\python\python.exe` |
| 示例输入 | Example inputs | `UGENE\opencloning\examples\` |
| 工作流模板 | Workflow templates | `UGENE\opencloning\workflows\` / `UGENE\data\workflow_samples\OpenCloning\` |
| 离线手册 | Offline manual | `manual\index.html` |
| 工作流输出 | Workflow output | `workflow_output\<timestamp>\` |

### 附录 B：常用 Geneious 配色（节选）/ Appendix B: Common Geneious Colors (Excerpt)

| 特征类型 Feature type | 颜色 Color | 说明 Description |
|---|---|---|
| CDS | `#FFFF00` | 黄色 / yellow |
| promoter | `#BAFF00` | 黄绿色 / yellow-green |
| terminator | `#FF5300` | 橙色 / orange |
| RBS | `#50B3FF` | 蓝色（借用 rep_origin）/ blue (borrowed from rep_origin) |
| rep_origin / oriT | `#50B3FF` | 蓝色 / blue |
| protein_bind / misc_binding | `#B46400` | 棕色 / brown |
| misc_feature / Region | `#AAAAAA` | 灰色 / gray |
| source | `#0000FF` | 蓝色，默认可见 / blue, visible by default |
| gene | `#00B200` | 绿色 / green |
| regulatory / enhancer / operon | `#0EA089` | 蓝绿 / teal |
| primer / primer_bind | `#007C00` | 深绿 / dark green |
| misc_RNA | `#FF0064` | 粉红 / magenta |
| rRNA | `#FF0000` | 红色 / red |
| TATA_signal / CAAT_signal / GC_signal | `#00CCCC` | 青色 / cyan |
| repeat_region / LTR / mobile_element / transposon | `#E7960A` | 琥珀色 / amber |

完整映射见 `skill/plasmid-map/scripts/apply_geneious_theme.py` 与 `UGENE.ini`。 / Full mapping: `apply_geneious_theme.py` and `UGENE.ini`.

### 附录 C：术语表 / Appendix C: Glossary

| 术语 Term | 中文解释 | English Meaning |
|---|---|---|
| GenBank | NCBI 序列记录格式，保存序列、拓扑与特征注释 | NCBI sequence format with sequence, topology, and feature annotations |
| in-silico | 计算机模拟（干实验） | Computer simulation |
| Gibson assembly | 利用末端同源序列将多个 DNA 片段等温组装的方法 | Isothermal assembly of fragments sharing terminal homology |
| Golden Gate | 利用 IIS 型限制性酶产生粘性末端并进行定向连接 | Type IIS restriction enzyme digestion with directional ligation |
| In-Fusion | 基于末端同源的设计/连接方法 | Homology-based fragment assembly method |
| Gateway | 基于 att 位点重组的克隆体系（BP/LR） | att-site recombination cloning system (BP/LR) |
| CRISPR HDR | CRISPR 引导的同源定向修复模拟 | CRISPR guide-directed homology-directed repair simulation |
| MCP | Model Context Protocol，供 AI 客户端调用工具的协议 | Model Context Protocol for AI tool calling |
| bridge / 桥接层 | 本包把 UGENE 外部工具与 OpenCloning 后端连接的命令行层 | Command-line layer connecting UGENE external tools to OpenCloning |
| Workflow Designer | UGENE 的可视化流程编辑器 | UGENE visual workflow editor |
| Circular View | UGENE 的环状 DNA 视图 | UGENE circular DNA view |
| .lnk | Windows 快捷方式 | Windows shortcut |

### 附录 D：相关法规、来源与许可证 / Appendix D: Provenance and Licenses

- **UGENE 53.1** — GPL-2.0；上游：<https://github.com/ugeneunipro/ugene>；fork：<https://github.com/firewelly/ugene>。
- **OpenCloning 3.5.0** — MIT；上游：<https://github.com/OpenCloning/OpenCloning>；fork：<https://github.com/firewelly/OpenCloning>。
- **本项目统一仓库 / Unified project repository:** <https://github.com/firewelly/ugene-opencloning>。
- **上游功能提案 / Upstream feature proposal:** <https://github.com/ugeneunipro/ugene/issues/2054>。
- **文献复现报告 / Literature reproduction report:** 项目仓库 `repro/report/UGENE_OpenCloning_St4CL1_Report.pdf`（英文）。
- 本手册仅作为便携包的使用说明；如与官方文档冲突，以对应版本官方文档和许可证为准。 / This manual is a usage guide for the portable package; where it conflicts with official docs, the corresponding official docs and licenses govern.

---

*文档结束 / End of document.*
