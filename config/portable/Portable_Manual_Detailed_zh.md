# UGENE × OpenCloning Portable 详细用户手册

> **适用版本：** UGENE 53.1 + OpenCloning 3.5.0 Portable v1.2.0  
> **文档类型：** 单文件 HTML 用户手册（含截图案例、分步操作、嵌入式现有手册）  
> **更新日期：** 2026-12-30

<div class="callout quickstart">
  <div class="callout-title">先看这里 / Start here</div>
  <ul>
    <li><b>第一次使用？</b> 从第 2 章「安装与启动」开始，照着图 1 的编号点击启动器。</li>
    <li><b>想快速做一次 Gibson？</b> 直接看第 5 章「工作流向导」或第 7 章「OpenCloning 网页版 Gibson 案例」。</li>
    <li><b>想用命令行/Agent？</b> 看第 6 章「命令桥接」和第 9 章「AI 技能与 MCP」。</li>
    <li><b>需要查完整理论/方法？</b> 第 11 章起内嵌了 UGENE 中文手册、OpenCloning 中文手册、便携说明以及两个软件的官方英文手册全文。</li>
  </ul>
</div>

## 1. 便携包概览与架构

### 1.1 这个包是什么

UGENE × OpenCloning Portable 是一个 Windows 便携整合包，把两个开源项目连接在一起：

- **UGENE 53.1**：序列查看、注释编辑、限制性酶分析、比对、系统发育、NGS 数据浏览、Workflow Designer 流程设计、环状图（Circular View）显示与导出；
- **OpenCloning 3.5.0**：in-silico 分子克隆模拟（Gibson、Golden Gate/酶切连接、PCR、In-Fusion、同源重组、In vivo、Gateway、CRISPR-HDR、Cre/Lox 等）、多步克隆策略、引物设计、序列/注释管理。

本便携包增加的内容：

1. **10 个 UGENE Workflow Designer 向导流程**：启动器一键打开；
2. **本地 OpenCloning 网页版**：完整 React 前端 + FastAPI 后端，离线可用；
3. **`oc-bridge.exe` 命令行桥接层**：在 UGENE 外部工具/脚本/工作流中直接调用 OpenCloning；
4. **AI 技能**：`vector-design`（克隆流程）与 `plasmid-map`（默认 UGENE Circular View 出图）；
5. **OpenCloning MCP server**：对话式多步策略、引物设计、Gateway/CRISPR 等；
6. **Geneious 配色**：UGENE 注释颜色 + OpenCloning 网页环状图颜色；
7. **8 语言启动器**、相对路径快捷方式、离线手册。

### 1.2 两种使用入口的关系

```text
┌──────────────────────────────────────────────────────────────┐
│                     UGENE-OpenCloning-Launcher.exe           │
│   10 个向导 / 空白 UGENE / 本地 OpenCloning 网页 / 工具按钮   │
└───────────────┬───────────────────────────┬──────────────────┘
                │                           │
                ▼                           ▼
      UGENE 53.1 GUI               本地 OpenCloning 网页版
   （序列/注释/Circular View/       （节点式克隆策略 UI；
     Workflow Designer）              浏览器 http://127.0.0.1:8000/）
                │                           │
      外部工具 .etc + oc-bridge.exe         │ 可选 MCP / CLI
                ▼                           ▼
      OpenCloning 3.5.0 后端 (bundled Python 3.12 + FastAPI)
                │
                ▼
        GenBank 产物 / JSON 报告 / 克隆历史 JSON/ZIP
```

**什么时候用哪个？**

| 场景 | 推荐入口 | 原因 |
|---|---|---|
| 手动一步步搭克隆策略、查看每一步产物 | 本地 OpenCloning 网页版 | 完整图形界面、节点树、引物/注释/下载 |
| 在 UGENE 内运行固定流程（Gibson、Golden Gate、PCR、Gateway、CRISPR 等） | 启动器 → 工作流向导，或 UGENE → Workflow Designer → Samples → OpenCloning | 向导式参数填写、结果写回 UGENE |
| 批量、脚本、AI Agent 自动化 | `vd.py` / `oc-bridge.exe` / MCP | 确定性命令、无需后台服务或端口 |
| 查看/编辑 GenBank 注释、出高质量环状载体图 | UGENE 或 `vd.py map` | UGENE Circular View + Geneious 配色 |
| 最终报告/论文用的环状图 | UGENE Circular View / `vd.py map` | 可导出 PNG/SVG/PDF，自动裁剪稳定 |

### 1.3 目录速查

```text
UGENE-OpenCloning-Portable\
├── UGENE-OpenCloning-Launcher.exe    ← 主启动器（图 1）
├── 启动UGENE-OpenCloning.bat         ← 直接启动 UGENE
├── 启动OpenCloningWeb.bat            ← 启动本地 OpenCloning 网页版
├── 启动OpenCloningMCP.bat            ← 启动 OpenCloning MCP server
├── 安装vector-design技能.bat         ← 安装两个 AI 技能到用户目录
├── 配置ZCode-MCP.bat / 配置VSCode-MCP.bat
├── create_shortcuts.py / 创建快捷方式.bat
├── README-Portable.md / CUSTOMIZATION_MANUAL.md / RELEASE_NOTES.md
├── USER_MANUAL_BILINGUAL.md
├── UGENE_Manual_zh-CN.md / OpenCloning_Manual_zh-CN.md
├── UGENE-OpenCloning-Portable-Manual.html  ← 本单文件手册
├── manual\                           ← 离线手册（官方英文手册 + 中文手册）
├── workflow_output\                  ← 工作流默认输出目录（首次运行自动创建）
└── UGENE\
    ├── ugeneui.exe                   ← UGENE 53.1
    ├── UGENE.ini                     ← Geneious 配色、标签设置等
    ├── ExternalToolConfig\oc_*.etc   ← 10 个 OpenCloning 外部工具元素
    ├── data\workflow_samples\OpenCloning\*.uwl  ← 10 个向导模板
    └── opencloning\
        ├── bridge\oc-bridge.exe + opencloning_bridge.py
        ├── runtime\python\           ← 内置 Python 3.12 + OpenCloning 3.5.0
        ├── web\                      ← 本地 OpenCloning 网页版
        ├── examples\                 ← 示例 GenBank
        ├── skill\vector-design\ / plasmid-map\
        └── mcp\
```

---

## 2. 安装与首次启动（图 1 分步说明）

### 2.1 解压与启动

**步骤：**

1. 把发行 ZIP 解压到英文路径更佳的可写目录，例如 `D:\Apps\UGENE-OpenCloning-Portable\`。不要在压缩包预览窗口中直接运行。
2. 双击根目录的 **`UGENE-OpenCloning-Launcher.exe`**（推荐）。首次启动会显示图 1 的界面。
3. 若系统提示 Windows 防火墙/网络访问，本地使用选择允许/取消联网均可（网页版只监听 127.0.0.1）；离线模式不需要互联网。

<figure class="shot">
  <div class="shot-frame">
    <img data-asset="01_launcher.png" alt="便携包启动器界面">
    <span class="pin" style="left:92%;top:7%">1</span>
    <span class="pin" style="left:48%;top:24%">2</span>
    <span class="pin" style="left:46%;top:53%">3</span>
    <span class="pin" style="left:4%;top:63%">4</span>
  </div>
  <figcaption><b>图 1　便携包启动器（中文界面）。</b>
    编号：① 语言切换下拉框（8 种语言，自动记忆）；② 10 个载体设计流程列表；③ 主操作按钮（打开所选流程 / 启动空白 UGENE / 打开本地 OpenCloning 网页）；④ 工具区（MCP、安装/更新技能、配置 MCP、示例、离线手册、使用说明、Release Notes、修改说明）。</figcaption>
</figure>

### 2.2 启动器编号说明

| 编号 | 控件 | 作用 | 注意事项 |
|---|---|---|---|
| ① | 界面语言下拉框 | 切换 English / 简体中文 / 繁體中文 / Русский / 日本語 / Français / 한국어 / Deutsch | 首次按系统语言自动选择；切换后保存到同目录 `launcher_language.txt`，下次启动沿用 |
| ② | 流程列表（10 项） | 选择要打开的向导流程 | 第 1 项 Gibson(2 片段) 到第 10 项 CRISPR HDR；选中后下方显示说明 |
| ③ | 打开所选流程（UGENE） | 启动 UGENE 并直接打开所选向导 | 自动传入 `-workflow-output-dir <包>\workflow_output`，不会弹出 Choose Output Directory |
| ③ | 启动空白 UGENE 工作台 | 打开空白 UGENE（查看/编辑自己的 GenBank） | 适合只用 UGENE 看图/编辑 |
| ③ | 打开本地 OpenCloning 网页 | 启动本地网页版并打开浏览器 | 保持弹出命令行窗口开启；默认端口 8000 |
| ④ | 启动 OpenCloning MCP 服务 | 启动本地 MCP（`http://localhost:8002/mcp`） | 供 ZCode/VS Code/Claude 等客户端连接 |
| ④ | 安装/更新技能 | 把 `vector-design` 与 `plasmid-map` 安装到 `%USERPROFILE%\.agents\skills\` | 已安装会覆盖更新；安装后重启 Agent |
| ④ | 配置 ZCode MCP / VS Code MCP | 把 MCP 写入客户端配置（先备份） | 配置前先启动 MCP 服务；配完重启客户端 |
| ④ | 打开示例片段文件夹 | 打开 `UGENE\opencloning\examples\` | 包含 `frag1.gb`、`frag2.gb`、`pcr_template.gb`、`demo_vector.gb` |
| ④ | 打开离线手册/使用说明/Release Notes/修改说明 | 打开对应文档 | 修改说明含全部定制项（Geneious 配色、技能、启动器等） |

### 2.3 快捷方式与移动便携包

1. 双击根目录 `创建快捷方式.bat`（或运行 `create_shortcuts.py`）会生成相对路径快捷方式：`UGENE + OpenCloning.lnk`、`OpenCloning Web.lnk`、`OpenCloning MCP.lnk`、`流程启动器.lnk`。
2. 快捷方式使用相对路径；整个文件夹改名/换盘/复制到另一台 Windows 机器后仍可用，只要包内相对结构不变。
3. 移动或删除前请先关闭 UGENE、本地网页命令行窗口和 MCP 服务。

---

## 3. UGENE 53.1 分步操作指南（图 6）

### 3.1 启动与打开 GenBank

**步骤：**

1. 在启动器点击 **“启动空白 UGENE 工作台”**（或双击 `启动UGENE-OpenCloning.bat`）。
2. 进入 UGENE 后，选择 `File → Open`，打开一个 `.gb` / `.gbk` 文件（或把文件拖到窗口）。
   - 本次示例使用复现得到的 `pET28a_St4CL1_His_annotated.gb`（6862 bp 环状质粒）；
   - 示例输入也可用 `UGENE\opencloning\examples\demo_vector.gb`。
3. 打开后，主窗口左侧 Project 面板出现对象；上方是序列视图（Overview/Zoom/Details），下方是注释表与序列；右侧可显示 `Restriction Sites Map` 与 `Circular View Settings` 选项面板。

### 3.2 查看序列与注释

1. **拖动分隔条**调整环状视图、序列区和注释表的高度；右侧面板可通过竖向图标切换。
2. 点击序列区域可定位碱基；`Ctrl+F` 打开查找栏搜索序列/注释文本。
3. 在序列上拖动可选中区域；右键选区可复制、提取子序列、翻译、反向互补等。
4. 下方 **Annotations** 表格会列出所有特征；双击某行可在序列上编辑特征类型、位置、链方向、`/label`、`/note` 等 qualifier。
5. 若要新建特征：选中区域 → 右键 → Create annotation（或 Annotations 面板 `+`），选择类型并填写 label。

### 3.3 Circular View（环状图）设置与导出

图 6 展示了 UGENE 主窗口：中间是 Circular View，右侧是 `Restriction Sites Map` 和 `Circular View Settings`，下方是序列与注释面板。

<figure class="shot">
  <div class="shot-frame">
    <img data-asset="06_ugene_circular_view.png" alt="UGENE 主窗口与 Circular View 设置">
    <span class="pin" style="left:48%;top:31%">1</span>
    <span class="pin" style="left:92%;top:15%">2</span>
    <span class="pin" style="left:73%;top:15%">3</span>
    <span class="pin" style="left:40%;top:84%">4</span>
  </div>
  <figcaption><b>图 6　UGENE 53.1 主窗口：Circular View 与设置面板。</b>
    ① 环状视图（当前显示 pET28a–St4CL1，6862 bp，Geneious 配色：CDS 黄色）；② 右侧 Circular View Settings（标题/标尺/标签位置/字号）；③ Restriction Sites Map（限制性位点列表）；④ 下方序列视图与注释表。</figcaption>
</figure>

**设置步骤：**

1. 在右侧竖排图标中选择 **Circular View Settings**（圆形图标）打开设置面板（图 6 ②）。
2. 建议填写：
   - Title：勾选 Show title 与 Show length；Size 填 **20**（图 6 显示默认 11，可按需调整）。
   - Ruler：勾选 Show ruler line / Show coordinates；Label font size 填 **16**。
   - Annotations：Label position 选 **Outside**；Font size 填 **15**。
3. 旋转视图：拖动 Circular View 底部水平滑条到合适角度（本案例用 **315°**，可让 T7 promoter/lac operator/RBS、St4CL1、His6 tag、T7 terminator、KanR 全部显示且不重叠）；也可在环上滚动鼠标滚轮旋转。
4. 检查所有特征标签都已显示（若小特征标签丢失，换一个旋转角度或减小注释字号）。

**导出图片步骤：**

1. 点击环状视图本地工具栏的 **相机图标**（`Save circular view as image...`），或在 `Actions` 菜单中执行相同动作。
2. 在 `Export Image` 对话框：
   - `File name`：填写输出路径；
   - `Format`：选择 PNG / SVG / PDF 等；
   - `Width` / `Height`：按当前画布比例设置更大的像素（例如 2×）可得到高清图；
   - 点击 `Export`。
3. 也可以使用自动化命令（无需手动点击界面）：

```bat
UGENE\opencloning\runtime\python\python.exe ^
  UGENE\opencloning\skill\vector-design\scripts\vd.py map ^
  pET28a_St4CL1_His_annotated.gb -o pET28a_St4CL1_His_map.png ^
  --rotation 315 --label-font 15 --ruler-font 16 --title-font 20 --label-position Outside --scale 2
```

导出结果如图 10（7 个特征标注在环外，中心显示名称和长度，Geneious 配色）。

### 3.4 导出序列/项目

- `File → Export` 或项目面板右键：把序列导出为 GenBank/FASTA/EMBL 等；
- `File → Save Project` 保存 `.uprj` 项目文件；
- 关闭 UGENE 前确认修改已保存。

---

## 4. 本地 OpenCloning 网页版分步操作（图 2–5）

### 4.1 启动本地网页版

1. 在启动器点击绿色按钮 **“打开本地 OpenCloning 网页”**（或双击 `启动OpenCloningWeb.bat`）。
2. 保持弹出的命令行窗口开启（会显示 `URL: http://127.0.0.1:8000/` 或自动顺延的端口）。
3. 浏览器自动打开页面。若未自动打开，手动访问控制台显示的 URL。
4. 页面顶部标签：`CLONING` / `PRIMERS` / `DESCRIPTION` / `SEQUENCE` / `DATA MODEL` / `SETTINGS`；右上角为 `FILE`、`ABOUT`、`EXAMPLES`、`TEMPLATES` 等菜单。

### 4.2 导入并查看一个带注释质粒（图 2–4）

**步骤：**

1. 在 `CLONING` 页点击 **Import a sequence** 卡片的 `Source type` 下拉框，出现图 2 的菜单：`Enter manually`、`Genome region`、`Oligonucleotide hybridization`、`Repository`、`Submit file`。

<figure class="shot">
  <div class="shot-frame">
    <img data-asset="02_oc_import_options.png" alt="OpenCloning 导入来源下拉菜单">
    <span class="pin" style="left:46%;top:21%">1</span>
    <span class="pin" style="left:39%;top:47%">2</span>
  </div>
  <figcaption><b>图 2　OpenCloning 本地网页版：选择导入来源。</b>
    ① Source type 下拉框；② 选择 <b>Submit file</b> 上传本地 GenBank/FASTA 等文件（其它选项见下）。</figcaption>
</figure>

2. 点击 **Submit file**。可选：
   - `Circularize`：强制设为环状（FASTA 没有拓扑信息时用）；
   - `Extract subsequence`：按坐标截取子序列；
   - `File format`：`Guess from extension` 或指定格式。
3. 点击 **SELECT FILE**，选择 `pET28a_St4CL1_His_annotated.gb`，等待加载完成。页面生成 `Read from file ...` 节点和序列卡片（图 3）。卡片右上角有一排操作图标（验证文件、注释、重命名、在序列编辑器打开、下载、删除）。

<figure class="shot">
  <div class="shot-frame">
    <img data-asset="03_oc_imported.png" alt="OpenCloning 导入带注释质粒">
    <span class="pin" style="left:43%;top:14%">1</span>
    <span class="pin" style="left:58%;top:35%">2</span>
  </div>
  <figcaption><b>图 3　导入带注释的质粒后。</b>
    ① “Read from file pET28a_St4CL1_His_annotated.gb” 来源节点；② 序列卡片，显示 6862 bp 环状预览及 Geneious 特征配色（CDS 黄等）。</figcaption>
</figure>

4. 点击序列卡片右上角的 **眼睛图标（See sequence in main editor）** 进入 `SEQUENCE` 标签页。
5. 点击 `SEQUENCE` 下方的 **Circular Map** 子标签，查看环状质粒图（图 4）。此时可看到 Geneious 配色后的 CDS（黄色）、promoter（黄绿）、RBS（蓝色）、terminator（橙色）、protein_bind（棕色）等特征，以及 7 个特征标签。

<figure class="shot">
  <div class="shot-frame">
    <img data-asset="04_oc_circular_map.png" alt="OpenCloning Circular Map 视图">
    <span class="pin" style="left:33%;top:22%">1</span>
    <span class="pin" style="left:58%;top:47%">2</span>
  </div>
  <figcaption><b>图 4　OpenCloning 的 Circular Map 视图（Geneious 配色已生效）。</b>
    ① Circular Map 子标签；② 环状图及特征标签（St4CL1、KanR、His6 tag、T7 terminator、T7 promoter、lac operator、RBS）。</figcaption>
</figure>

> **注意：** OpenCloning 的序列编辑器主要用于**查看序列和编辑注释**，不能任意改写碱基序列；若需要修改碱基，请回到 UGENE 或外部工具。OpenCloning 网页版的 Circular Map 是交互查看用途，**没有直接导出圆形质粒图 PNG/SVG 的按钮**；最终质粒图请用 UGENE 导出（见第 3.3 节 / 第 8 章）。

### 4.3 保存克隆历史和导出策略流程图（图 5）

1. 点击页面左上角 **FILE** 菜单（图 5），可用：
   - **Save cloning history to file**：保存当前所有序列和策略为 `.json` / `.zip`；
   - **Load cloning history from file**：载入策略文件；
   - **Print cloning history to svg**：把整个克隆策略树（节点流程图）导出为 SVG（不是环状质粒图）。
2. 单个序列的下载：点击序列卡片右上角下载图标，选择 GenBank 或 FASTA。
3. 策略会保存在浏览器会话/本地存储中，但**强烈建议每个关键步骤完成后立即下载 GenBank 和克隆历史 JSON/ZIP**，防止浏览器清理/刷新丢失。

<figure class="shot">
  <div class="shot-frame">
    <img data-asset="05_oc_export_menu.png" alt="OpenCloning 文件菜单导出选项">
    <span class="pin" style="left:17%;top:17%">1</span>
    <span class="pin" style="left:26%;top:19%">2</span>
    <span class="pin" style="left:26%;top:27%">3</span>
  </div>
  <figcaption><b>图 5　OpenCloning 的 FILE 导出菜单。</b>
    ① FILE 菜单；② Save/Load cloning history；③ Print cloning history to svg（导出策略流程图）。</figcaption>
</figure>

### 4.4 引物、注释和其它标签页

- `PRIMERS`：点击 `Add Primer` 新建（名称唯一、仅 DNA 碱基）；`Import from file` 上传 CSV/TSV（必须含 `name`、`sequence` 列）；`Download Primers` 导出；表格中可看长度、Tm、GC、二聚体/发夹提示。
- `DESCRIPTION`：填写实验描述并点击 **Save description**。
- `DATA MODEL`：查看策略 JSON 数据模型。
- `SETTINGS`：设置引物浓度（默认 50 nM）、一价离子（50 mM）、二价离子（1.5 mM），影响 Tm 计算和引物设计。
- 注释：在序列编辑器选中区域 → 右键 `Create` → `New Feature`；保存后可在环状图显示；右键已有特征可编辑/删除。自动注释 pLannotate 在离线包中默认禁用。

---

## 5. 工作流向导分步操作（10 个模板）

### 5.1 打开与运行通用步骤

1. 在启动器（图 1 ②）选择目标流程，点击 **“打开所选流程（UGENE）”**。
   - 或打开 UGENE → `Tools → Workflow Designer` → 左侧 `Samples` 过滤 `OpenCloning`；
   - 或 `Elements` 过滤 `Custom Elements with External Tools` 使用单个外部工具元素。
2. 向导会依次要求选择输入 GenBank 文件（1–3 个，按模板不同）。
3. 在参数页填写/确认参数（都有默认值，见下表）。
4. 点击 **Run workflow**。
5. 等待运行完成；结果默认写入：
   `workflow_output\<时间戳>\`
   （由启动器自动传入 `-workflow-output-dir <包>\workflow_output`）。
6. 在 UGENE 中打开产物 GenBank 查看环状图/注释；若一次产生多个产物，额外文件按 `_2` 等后缀保存。

### 5.2 10 个工作流模板参数表

| # | 模板 | 输入文件 | 参数（默认值） | 默认输出名 |
|---|---|---|---|---|
| 1 | Gibson 组装（2 片段） | Fragment 1、Fragment 2（GenBank） | Minimal homology `40`；Only circular products `true`；Product name | `gibson_product.gb` |
| 2 | Gibson 组装（3 片段） | Fragment 1、2、3 | Minimal homology `40`；Only circular `true`；Product name | `gibson3_product.gb` |
| 3 | Golden Gate（2 片段） | Fragment 1、Fragment 2（未消化） | Enzymes `BsaI`；Only circular `true`；Prefer products without enzyme sites `true`；Product name | `golden_gate_product.gb` |
| 4 | Golden Gate（3 片段） | Fragment 1、2、3 | 同上 | `golden_gate3_product.gb` |
| 5 | PCR | Template | Forward primer、Reverse primer、Minimal annealing `14`、Product name | `pcr_product.gb` |
| 6 | 限制性酶切 | Input plasmid/fragment | Enzymes `EcoRI`、Output folder | 每片段一个 GenBank 文件 |
| 7 | In-Fusion（2 片段） | Fragment 1、Fragment 2 | Minimal homology `15`；Only circular `true`；Product name | `in_fusion_product.gb` |
| 8 | 同源重组 | Template、Insert/donor | Minimal homology `40`；Product name | `hr_product.gb` |
| 9 | Gateway（BP/LR） | Input 1（attB PCR/attL Entry）、Input 2（attP/attR） | Reaction type `BP`；Only circular `false`；Only multi-site `false`；Product name | `gateway_product.gb` |
| 10 | CRISPR HDR | Template/genome、Donor/insert | Guide RNA spacer（必填）；Minimal homology `40`；Product name | `crispr_product.gb` |

### 5.3 向导使用技巧与排错

- 如果打开向导时弹出 **Choose Output Directory**：说明没有通过启动器/`启动UGENE-OpenCloning.bat` 启动；直接选任意可写目录即可，或关闭后改用启动器。启动器会自动设置 `workflow_output`。
- 向导输出字段（如输出文件夹）建议点右侧 `...` 选择，避免路径输入未生效。
- 如果提示找不到模板/外部工具：检查便携包目录完整；关闭 UGENE 后运行 `sanitize_ugene_ini.py UGENE\UGENE.ini` 再重启。
- Golden Gate 输入请用**未消化片段**，不要在向导前先单独 digest 生成 GenBank 再连接（粘末端元数据不会保存在 GenBank 中）。
- CRISPR HDR 必须先准备好 guide RNA spacer 序列；Gateway 需要正确的 att 位点输入。

---

## 6. 命令行桥接 `oc-bridge.exe` 分步操作（图 7）

### 6.1 最快的验证方式

打开 `cmd` 或 Windows Terminal，进入便携包根目录，先运行：

```bat
UGENE\opencloning\bridge\oc-bridge.exe doctor
```

应返回 JSON，包含 OpenCloning 3.5.0、pydna 与 bundled/runtime 路径信息。随后可运行 `oc-bridge.exe <command> --help` 查看每个子命令参数。

### 6.2 完整案例：从两个 PCR 片段到 6862 bp 质粒（图 7）

下列命令**均在 Windows cmd 中执行**（`^` 是 cmd 换行符；路径请按实际位置调整）。运行输出与图 7 类似：

```bat
cd /d D:\Apps\UGENE-OpenCloning-Portable\work\pET28a_St4CL1

REM 1) PCR 扩增 pET-28a 骨架（5236 bp）
UGENE\opencloning\bridge\oc-bridge.exe pcr ^
  --template pET28a_circular.gb ^
  --forward GGTAGCGGTCACCACCACCACCACCACTG ^
  --reverse GGTATATCTCCTTCTTAAAGTTAAACAAAA ^
  --min-annealing 14 --name pET28a_backbone --output pcr_vector.gb

REM 2) PCR 扩增 St4CL1 插入片段（1669 bp）
UGENE\opencloning\bridge\oc-bridge.exe pcr ^
  --template St4CL1_gene.gb ^
  --forward TAACTTTAAGAAGGAGATATACCATGGAACATAAACAGTATCAGCAAGAA ^
  --reverse TGGTGGTGGTGACCGCTACCGTTGCACTGACCGCTCGCCA ^
  --min-annealing 14 --name St4CL1_insert --output pcr_insert.gb

REM 3) Gibson 组装（最小同源 20 bp，仅环状产物）
UGENE\opencloning\bridge\oc-bridge.exe gibson ^
  --input pcr_vector.gb --input pcr_insert.gb ^
  --min-homology 20 --circular-only true ^
  --name pET28a_St4CL1_His --output pET28a_St4CL1_His.gb ^
  --report pET28a_St4CL1_His_report.json
```

<figure class="shot">
  <div class="shot-frame">
    <img data-asset="07_bridge_terminal.png" alt="oc-bridge 命令行运行输出">
    <span class="pin" style="left:18%;top:10%">1</span>
    <span class="pin" style="left:18%;top:53%">2</span>
    <span class="pin" style="left:24%;top:82%">3</span>
  </div>
  <figcaption><b>图 7　oc-bridge.exe 命令行运行结果。</b>
    ① 载体骨架 PCR 产物 5236 bp；② Gibson 组装输出 6862 bp、<code>circular: true</code>；③ 验证通过提示（St4CL1 CDS 精确、542 aa 与 Table S4 一致、C 端 GSGHHHHHH 标签）。</figcaption>
</figure>

### 6.3 所有子命令速查

| 子命令 | 主要参数 | 输出/说明 |
|---|---|---|
| `doctor` | 无 | 检查运行时与 OpenCloning API |
| `info FILE` | GenBank/FASTA | 输出长度、拓扑、特征摘要 JSON |
| `pcr` | `--template --forward --reverse [--forward-name --reverse-name --min-annealing --allowed-mismatches --name --output --report]` | PCR 产物 GenBank |
| `gibson` | `--input`（重复）`[--min-homology 40] [--circular-only true] [--name --output --out-dir --prefix --report]` | Gibson 组装产物 |
| `restriction-ligation` | `--input`（重复）`--enzymes BsaI[,E2] [--circular-only] [--sort-by-recognition-sites] ...` | Golden Gate/酶切连接产物 |
| `in-fusion` | `--input`（重复）`[--min-homology 15] [--circular-only] ...` | In-Fusion 组装产物 |
| `in-vivo` | `--input`（重复）`[--min-homology 40] [--circular-only] ...` | 体内组装产物 |
| `homologous-recombination` | `--input TEMPLATE --input INSERT [--min-homology 40] ...` | 同源重组产物 |
| `gateway` | `--input A --input B [--reaction-type BP\|LR] [--greedy] [--circular-only] [--only-multi-site] ...` | Gateway 产物 |
| `crispr` | `--input TEMPLATE --input DONOR --guide GUIDE [--guide ...] [--min-homology 40] ...` | CRISPR HDR 产物 |
| `cre-lox` | `--input A [--input B] [--out-dir ... --prefix ...]` | Cre/Lox 重组产物 |
| `ligation` | `--input A --input B [--blunt] [--allow-partial-overlap] [--circular-only] ...` | 连接产物 |
| `digest` | `--input FILE --enzymes EcoRI,BamHI [--out-dir DIR]` | 每个酶切片段一个 GenBank |
| `primers` | `--mode simple-pair\|gibson\|homologous-recombination ...` | 引物设计结果 JSON |

**常用输出参数：**
- `--output FILE.gb`：输出单个产物；
- `--out-dir DIR --prefix P`：输出到目录并加前缀；
- `--report FILE.json`：保存 OpenCloning 来源/参数报告；
- 布尔参数支持 `--xxx true|false`（部分可省略值表示 true）；
- 带空格的路径要加引号；错误信息输出到 stderr，退出码非 0 表示失败。

### 6.4 各方法命令示例

```bat
REM In-Fusion（最小同源 15 bp）
oc-bridge.exe in-fusion --input A.gb --input B.gb --min-homology 15 ^
  --circular-only true --name InFusionProduct --output in_fusion.gb

REM 同源重组（模板在前，供体在后）
oc-bridge.exe homologous-recombination --input template.gb --input donor.gb ^
  --min-homology 40 --name HRProduct --output recombined.gb

REM Gateway BP 或 LR
oc-bridge.exe gateway --input attB_product.gb --input attP_donor.gb ^
  --reaction-type BP --circular-only true --name entry_clone --output entry_clone.gb

REM CRISPR HDR（guide 为 protospacer 序列，可重复 --guide）
oc-bridge.exe crispr --input locus.gb --input donor.gb ^
  --guide GACCGTCAGGCATCGTAGCT --min-homology 40 --name edited --output edited.gb

REM 电子 PCR / 简单引物设计
oc-bridge.exe primers --mode simple-pair --template vector.gb --region 100..800 ^
  --left-enzyme EcoRI --right-enzyme BamHI --min-hybridization 18 --output primers.json
```

### 6.5 常见错误与处理

| 错误/现象 | 处理 |
|---|---|
| `No assembly with at least N bps of homology was found` | 降低 `--min-homology`；检查片段末端同源、顺序/方向 |
| `No ligations were found` / `Too many possible paths` | 检查酶是否切输入、粘性末端兼容性；必要时用 `--allow-partial-overlap`/`--blunt`（谨慎） |
| `These enzymes do not cut: ...` | 检查酶名拼写及输入中是否存在识别位点 |
| `No pair of annealing primers was found` | 降低 `--min-annealing`；检查引物方向（反向引物是 3' 端的反向互补）与模板 |
| `Could not determine molecule_type ...` | LOCUS 行异常；bridge 会尝试归一化；仍失败则用 UGENE/工具修复 LOCUS 或转 FASTA |
| 找不到 `oc-bridge.exe` | 确认在便携包根目录运行，或使用完整相对路径 `UGENE\opencloning\bridge\oc-bridge.exe` |

---

## 7. OpenCloning 网页版 Gibson 实操案例（图 8、图 9）

本案例与图 7 的命令行案例相同，但在图形界面中完成，用于证明 GUI 可真实操作。

**步骤：**

1. 启动本地 OpenCloning 网页版（默认 `http://127.0.0.1:8000/`）。
2. 在 `CLONING` 页面导入第一个文件 `pcr_vector.gb`：Source type → **Submit file** → SELECT FILE。
3. 点击页面上的 **Add a new sequence (+)**，再次选择 Source type → **Submit file** 导入 `pcr_insert.gb`（1669 bp）。
4. 在 `pcr_insert.gb` 序列卡片上点击 **Use this sequence in a new step**（或卡片上的 +），在 **Source type** 下拉框选 **Gibson assembly**。
5. 填写图 8 所示表单：
   - `Assembly inputs`：同时选择 `1 - pET28a_backbone` 和 `2 - St4CL1_insert`（点选后成为灰色标签）；
   - `Minimal homology length`：**20** bp；
   - 勾选 **Circular assemblies only**；
   - 检查 `Source type` 为 Gibson assembly。

<figure class="shot">
  <div class="shot-frame">
    <img data-asset="08_oc_gibson_form.png" alt="OpenCloning Gibson assembly 表单">
    <span class="pin" style="left:50%;top:48%">1</span>
    <span class="pin" style="left:46%;top:66%">2</span>
    <span class="pin" style="left:46%;top:76%">3</span>
    <span class="pin" style="left:46%;top:84%">4</span>
    <span class="pin" style="left:46%;top:90%">5</span>
  </div>
  <figcaption><b>图 8　OpenCloning 网页版 Gibson assembly 参数表单。</b>
    ① Source type = Gibson assembly；② Assembly inputs 选择两个输入；③ Minimal homology length = 20 bp；④ 勾选 Circular assemblies only；⑤ 点击 SUBMIT。</figcaption>
</figure>

6. 点击 **SUBMIT**。页面生成新节点 **Gibson assembly of fragments**，产物为 **6862 bps** 环状质粒（图 9），与命令行 6862 bp 结果一致。
7. 可点击新节点的眼睛图标在 Sequence → Circular Map 查看产物图谱；点击下载图标选择 GenBank 导出产物。

<figure class="shot">
  <div class="shot-frame">
    <img data-asset="09_oc_gibson_result.png" alt="OpenCloning Gibson 组装结果节点">
    <span class="pin" style="left:46%;top:46%">1</span>
    <span class="pin" style="left:47%;top:53%">2</span>
    <span class="pin" style="left:54%;top:56%">3</span>
  </div>
  <figcaption><b>图 9　Gibson 组装结果节点。</b>
    ① 新节点 “Gibson assembly of fragments”；② 产物显示 6862 bps 且带环状图预览；③ 节点右上角可继续添加步骤或下载 GenBank（本图为旧版截图，当前界面配色以本地网页版为准）。</figcaption>
</figure>

---

## 8. 最终载体图导出与结果验证（图 10）

### 8.1 导出最终环状载体图

**手动（UGENE）：** 按第 3.3 节打开 `pET28a_St4CL1_His_annotated.gb`，在 Circular View Settings 中设置 Label position=Outside、字号和旋转 315°，点击相机图标导出 PNG/SVG/PDF。

**自动（技能/脚本）：**

```bat
UGENE\opencloning\runtime\python\python.exe ^
  UGENE\opencloning\skill\vector-design\scripts\vd.py map ^
  pET28a_St4CL1_His_annotated.gb -o pET28a_St4CL1_His_map.png ^
  --rotation 315 --scale 2
```

脚本会启动便携 UGENE、自动设置标签/旋转、导出 2× PNG 并裁剪白边后关闭 UGENE；运行前请关闭已打开的 UGENE 窗口。

<figure class="shot">
  <div class="shot-frame">
    <img data-asset="10_ugene_exported_map.png" alt="UGENE 导出的 pET28a-St4CL1-His 环状载体图">
    <span class="pin" style="left:74%;top:18%">1</span>
    <span class="pin" style="left:76%;top:52%">2</span>
    <span class="pin" style="left:47%;top:45%">3</span>
  </div>
  <figcaption><b>图 10　UGENE Circular View 导出的 Geneious 配色环状载体图。</b>
    ① 环外特征标签（T7 promoter、lac operator、RBS、St4CL1、His6 tag、T7 terminator、KanR）；② Geneious 配色（CDS 黄、promoter 黄绿、RBS 蓝、terminator 橙、protein_bind 棕）；③ 中心显示序列名与 6862 bp。</figcaption>
</figure>

### 8.2 结果验证清单

| 验证项 | 预期结果 |
|---|---|
| 质粒长度/拓扑 | 6862 bp，circular |
| St4CL1 CDS | 188–1813（1626 bp，去终止密码子），与输入基因 100% 一致 |
| 融合蛋白阅读框 | ATG 到终止 TGA 共 1656 nt，编码 551 aa（542 aa St4CL1 + GSGHHHHHH），前 542 aa 与 Table S4 100% 一致 |
| 载体元件 | T7 promoter、lac operator、RBS、T7 terminator 完整；KanR CDS 完整（271 aa） |
| 组装公式 | 5236 + 1669 − 23 − 20 = 6862 bp |
| 溯源 | `validation.json`、`*_report.json` 记录来源与验证结果 |

### 8.3 其它功能验证（自动化脚本）

非 GUI 端到端测试 `tests\e2e_test.py` 覆盖 163 项检查（bridge 各命令、10 个 `.etc` 与 10 个 `.uwl`、本地网页端点、MCP、便携迁移等）；GUI 测试 `tests\e2e_gui_test.py` 覆盖 24 项（8 种语言、10 个工作流向导、本地网页按钮）。普通用户无需手动运行测试，但可据此了解已覆盖的功能范围。

---

## 9. AI 技能、命令行与 MCP 分步操作

### 9.1 安装技能

1. 双击根目录 **`安装vector-design技能.bat`**（启动器工具区也可相关操作），或在 ZCode/Claude Code 等 Agent 中手动把 `UGENE\opencloning\skill\vector-design` 与 `plasmid-map` 复制到 `%USERPROFILE%\.agents\skills\`。
2. 重启 Agent，使其加载两个技能：
   - `vector-design`：克隆流程规范、`vd.py` 命令、错误处理；
   - `plasmid-map`：载体图渲染（默认 UGENE Circular View + Geneious 配色）。

### 9.2 `vd.py` 常用命令

| 命令 | 作用 |
|---|---|
| `vd.py doctor` | 检查运行时/版本 |
| `vd.py info FILE.gb` | 打印文件摘要 |
| `vd.py bridge gibson ...` | 透传 `oc-bridge.exe` 任意子命令 |
| `vd.py map FILE.gb -o out.png` | 默认 UGENE Circular View 出图（自动裁剪 PNG） |
| `vd.py map FILE.gb --renderer plasmid-map -o out.svg` | 强制无界面渲染器（带酶切位点标注） |
| `vd.py web [--port N] [--no-browser]` | 启动本地 OpenCloning 网页版 |
| `vd.py templates` / `examples` | 列出模板/示例 |

### 9.3 在对话中使用 Agent（示例提示词）

```text
中文：把 pcr_vector.gb 和 pcr_insert.gb 用 Gibson 组装成环状质粒（最小同源 20 bp），
输出 GenBank 报告，并用 UGENE Circular View 导出 315° 旋转、Geneious 配色的载体图 PNG。

中文（多步）：从 NCBI 导入一个基因，设计引物并在 pET-28a 中用 Gibson 克隆，
组装后导出 GenBank 和策略 JSON，最后给出引物表和载体图。
```

Agent 会读取技能文档，调用 `vd.py info/bridge/map` 等命令并把产物路径整理返回。

### 9.4 MCP 对话模式

1. 双击 **`启动OpenCloningMCP.bat`**，保持命令行窗口开启；服务地址 `http://localhost:8002/mcp`。
2. 注册到客户端：
   - ZCode：双击 `配置ZCode-MCP.bat`（备份并合并写入用户配置），重启 ZCode，在 Settings → MCP 确认 `opencloning` 已连接；
   - VS Code：双击 `配置VSCode-MCP.bat`，或命令面板 `MCP: Open User Configuration` / `code --add-mcp`；项目级可写 `.vscode/mcp.json`；
   - Claude Code：`claude mcp add --transport http -s user opencloning http://localhost:8002/mcp`。
3. 在客户端对话中直接描述目标；MCP 提供约 30+ 工具（策略设计、引物、Gateway、CRISPR、注释、策略 JSON 等）。
4. 注意：MCP 是上游 `opencloning-mcp 0.1.0` 实验性 proof-of-concept；不启动 MCP 不影响技能/CLI/网页版；MCP 未启动时客户端连接会失败，重新启动即可。

---

## 10. 故障排查总表

| 现象 | 可能原因 | 解决方法 |
|---|---|---|
| 启动器点击工作流没反应/报找不到模板 | 包目录不完整或工作流模板被移走 | 确认 `UGENE\data\workflow_samples\OpenCloning\*.uwl` 和 `UGENE\opencloning\workflows\*.uwl` 存在；重新解压原始包 |
| 向导弹出 Choose Output Directory | 直接运行了 `ugeneui.exe` / 未传输出目录 | 改用启动器或 `启动UGENE-OpenCloning.bat`；或手动选可写目录；也可在 `Settings → Preferences → Workflow Designer` 设置默认输出目录 |
| UGENE 界面字体过大/重叠 | 系统缩放 150% | 使用 `启动UGENE-OpenCloning.bat` / 启动器（自动 `QT_FONT_DPI=96`） |
| 外部工具报错/找不到 `%UCUST_OPENCLONING_BRIDGE%` | `UGENE.ini` 含机器路径或路径损坏 | 关闭 UGENE，运行 `UGENE\opencloning\runtime\python\python.exe UGENE\opencloning\bridge\sanitize_ugene_ini.py UGENE\UGENE.ini`，确认 `oc-bridge.exe` 存在后重启 |
| 环状图不显示 | 序列拓扑是 linear；或视图未打开 | 右键序列 `Mark as circular`；点击序列工具栏 `Show circular view`；确认文件确为环状 |
| 环状图标签只有 `CDS`/`terminator` | 标签读取 `show_quals` 设置缺失；或小特征标签被布局省略 | 确认用的是便携包 `UGENE.ini`；在 Circular View Settings 把 Label position 设为 Outside、适当减小字号、改变旋转角度（如 315°） |
| 环状图导出被裁剪/缺白边 | 导出 Width/Height 与原画布比例不一致 | 保持比例 2× 导出；或直接用 `vd.py map --scale 2` 自动裁剪 |
| 本地 OpenCloning 网页打不开 | 服务窗口已关；端口被占；浏览器缓存 | 看控制台输出 URL/端口；保持窗口开启；换端口或强刷页面 |
| 网页中特征颜色不是 Geneious | 缓存/主题文件缺失；特征自带 `/color` | 确认 `UGENE\opencloning\web\frontend\geneious-theme.js` 存在并强刷；显式 `/color` 会覆盖默认色 |
| OpenCloning 不能导出圆形质粒图 | 上游网页版无此按钮 | 用 UGENE Circular View / `vd.py map`；OpenCloning 可导出策略流程图 SVG（File → Print cloning history to svg） |
| Gibson/Golden Gate/In-Fusion 无产物 | 同源/末端设计不符，或参数过严 | 检查片段方向/顺序/末端同源；降低最小同源长度；Golden Gate 用未消化片段与匹配酶 |
| 引物设计无结果 | 区域/方向不对或最小结合长度过高 | 检查 1-based `START..END`、正反向引物；降低 min-hybridization/min-annealing；检查模板 |
| `vd.py map` 失败或提示已有 UGENE | UGENE 正在运行；输入为线性；非 Windows | 关闭已打开的 UGENE；确认环状输入；Windows 环境下重试；线性/无界面可用 `--renderer plasmid-map` |
| MCP 连不上 | 服务未启动；用了 127.0.0.1；端口被占 | 先启动 `启动OpenCloningMCP.bat`；地址用 `http://localhost:8002/mcp`；检查端口/重启客户端 |
| 浏览器刷新后策略丢失 | 浏览器本地会话被清 | 始终及时下载 GenBank 和克隆历史 JSON/ZIP；File → Save Cloning History |

---

## 11. 嵌入式现有手册与操作说明

以下内容已全部嵌入本单文件 HTML，无需联网或打开其它文件即可查阅：

- **UGENE 53.1 中文用户手册（全文）**：点击展开见后文；
- **OpenCloning 3.5.0 中文用户手册（全文）**：点击展开见后文；
- **便携包自带操作说明（全文）**：README-Portable、Customization Manual、Release Notes、vector-design 与 plasmid-map 技能说明；
- **官方英文手册全文（文本嵌入）**：UGENE 官方用户手册 740 页与 OpenCloning 官方文档 38 页（为控制单文件体积，官方原书插图未重复嵌入；完整图文版在便携包 `manual\UGENE` 与 `manual\OpenCloning` 中）。
