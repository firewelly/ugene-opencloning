#!/usr/bin/env python
"""Build the single-file self-contained UGENE x OpenCloning Portable manual HTML.

Inputs:
  config/portable/Portable_Manual_Detailed_zh.md   detailed step-by-step guide
  config/portable/manual_assets/*                  screenshots (base64 embedded)
  config/portable/UGENE_Manual_zh-CN.md            embedded Chinese UGENE manual
  config/portable/OpenCloning_Manual_zh-CN.md      embedded Chinese OpenCloning manual
  config/portable/README-Portable.md, CUSTOMIZATION_MANUAL.md, RELEASE_NOTES.md
  skill/vector-design/SKILL.md, skill/plasmid-map/SKILL.md
  manual/UGENE/**, manual/OpenCloning/**           official docs (text embedded)

Output:
  docs/UGENE-OpenCloning-Portable-Manual.html
"""
from __future__ import annotations

import base64
import html
import json
import re
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
CONF = ROOT / "config" / "portable"
ASSETS = CONF / "manual_assets"
MAIN_MD = CONF / "Portable_Manual_Detailed_zh.md"
OUT = ROOT / "docs" / "UGENE-OpenCloning-Portable-Manual.html"

CSS = r"""
:root { --blue:#2563eb; --dark:#0f2d52; --mid:#0b4f8a; --muted:#64748b; --border:#dbe2ea; }
* { box-sizing:border-box; }
html { scroll-behavior:smooth; scroll-padding-top:74px; }
body { margin:0; font-family:"Segoe UI","Microsoft YaHei","Noto Sans CJK SC",Arial,sans-serif; color:#1f2937; background:#fff; line-height:1.72; font-size:15px; }
a { color:#1d4ed8; text-decoration:none; word-break:break-word; }
a:hover { text-decoration:underline; }
code { font-family:Consolas,"Cascadia Mono",monospace; font-size:0.9em; background:#f1f5f9; padding:1px 5px; border-radius:4px; }
pre { background:#0f172a; color:#e2e8f0; padding:14px 16px; border-radius:8px; overflow:auto; white-space:pre-wrap; word-break:break-word; font-size:12.5px; line-height:1.5; }
pre code { background:transparent; color:inherit; padding:0; }
header.top { position:fixed; top:0; left:0; right:0; height:60px; z-index:50; background:#0f2d52; color:#fff; display:flex; align-items:center; gap:12px; padding:0 18px; box-shadow:0 2px 8px rgba(15,45,82,.25); }
header.top .brand { font-weight:700; font-size:15.5px; white-space:nowrap; }
header.top .brand small { font-weight:400; opacity:.8; margin-left:6px; font-size:12px; }
.searchwrap { position:relative; flex:1; max-width:520px; margin-left:auto; }
#search { width:100%; padding:8px 12px; border-radius:8px; border:1px solid #93c5fd; font-size:14px; background:#fff; color:#111827; }
#results { position:absolute; top:42px; left:0; right:0; background:#fff; color:#111827; border:1px solid #cbd5e1; border-radius:8px; box-shadow:0 10px 24px rgba(0,0,0,.2); max-height:62vh; overflow:auto; display:none; z-index:80; }
#results .res { padding:8px 12px; border-bottom:1px solid #f1f5f9; cursor:pointer; font-size:13px; }
#results .res:hover { background:#eff6ff; }
#results .res .sec { color:var(--muted); font-size:11px; margin-left:6px; }
.topbtn { border:1px solid #93c5fd; background:transparent; color:#fff; padding:6px 10px; border-radius:7px; cursor:pointer; font-size:12.5px; white-space:nowrap; }
.topbtn:hover { background:#1e40af; }
main { padding:74px 26px 70px; max-width:1080px; margin:0 auto; }
h1 { font-size:24px; color:var(--dark); border-bottom:2px solid var(--blue); padding-bottom:10px; margin:10px 0 18px; line-height:1.3; }
h2 { font-size:19px; color:var(--mid); border-left:5px solid var(--blue); padding-left:10px; margin:34px 0 12px; }
h3 { font-size:16px; color:#123f6d; margin:24px 0 9px; }
h4 { font-size:14.5px; color:#1e3a5f; margin:18px 0 7px; }
p { margin:9px 0; }
ul, ol { padding-left:24px; margin:9px 0; }
li { margin:4px 0; }
table { width:100%; border-collapse:collapse; margin:12px 0 18px; font-size:13.2px; }
th { background:#eaf2ff; color:#123f6d; text-align:left; padding:8px 10px; border:1px solid #cbd5e1; }
td { padding:7px 10px; border:1px solid var(--border); vertical-align:top; }
blockquote { margin:14px 0; padding:9px 16px; border-left:4px solid #93c5fd; background:#f8fafc; color:#334155; border-radius:0 6px 6px 0; }
.callout { background:#eff6ff; border:1px solid #bfdbfe; border-left:5px solid var(--blue); padding:12px 18px; border-radius:8px; margin:16px 0; }
.callout.quickstart { background:#ecfdf5; border-color:#a7f3d0; border-left-color:#059669; }
.callout-title { font-weight:700; color:var(--dark); margin-bottom:4px; }
hr { border:none; border-top:1px solid #e5e7eb; margin:26px 0; }
.shot { margin:18px 0 22px; padding:0; }
.shot-frame { position:relative; border:1px solid #cbd5e1; border-radius:8px; overflow:hidden; background:#fff; box-shadow:0 2px 10px rgba(15,23,42,.06); }
.shot-frame img { display:block; width:100%; height:auto; cursor:zoom-in; }
.pin { position:absolute; transform:translate(-50%,-50%); width:25px; height:25px; border-radius:50%; background:#dc2626; color:#fff; border:2px solid #fff; box-shadow:0 1px 5px rgba(0,0,0,.35); font-size:13px; font-weight:700; display:flex; align-items:center; justify-content:center; pointer-events:none; }
figcaption { font-size:13px; color:#475569; margin-top:8px; line-height:1.6; }
figure.shot figcaption b { color:#1e3a5f; }
details.embedded { border:1px solid #cbd5e1; border-radius:8px; margin:14px 0; background:#fff; }
details.embedded > summary { cursor:pointer; padding:11px 15px; background:#f1f5f9; border-radius:8px; font-weight:700; color:#123f6d; font-size:15px; }
details.embedded[open] > summary { border-bottom:1px solid #cbd5e1; border-radius:8px 8px 0 0; }
details.embedded .manual-body { padding:6px 20px 16px; }
details.page { border:1px solid #e2e8f0; border-radius:6px; margin:8px 0; background:#fcfdff; }
details.page > summary { cursor:pointer; padding:7px 12px; font-weight:600; color:#1e3a5f; font-size:13.5px; }
details.page .official-content { padding:4px 16px 10px; border-top:1px solid #eef2f7; font-size:13.5px; }
.note { font-size:12.5px; color:var(--muted); background:#f8fafc; border:1px dashed #cbd5e1; border-radius:7px; padding:10px 14px; margin:12px 0; }
.lightbox { position:fixed; inset:0; background:rgba(15,23,42,.86); display:none; align-items:center; justify-content:center; z-index:200; padding:24px; }
.lightbox.open { display:flex; }
.lightbox img { max-width:96vw; max-height:92vh; background:#fff; border-radius:6px; box-shadow:0 8px 40px rgba(0,0,0,.5); }
.lightbox .close { position:fixed; top:14px; right:24px; color:#fff; font-size:32px; cursor:pointer; line-height:1; }
.sidebar { position:fixed; top:70px; left:12px; width:230px; max-height:calc(100vh - 90px); overflow:auto; font-size:12.5px; border-right:1px solid #e5e7eb; padding-right:10px; display:none; }
.sidebar h4 { margin:6px 0; font-size:12px; color:var(--muted); text-transform:uppercase; letter-spacing:.4px; }
.sidebar a { display:block; padding:3px 4px; color:#334155; border-radius:4px; }
.sidebar a:hover { background:#eff6ff; text-decoration:none; }
.sidebar a.lvl3 { padding-left:15px; color:#64748b; }
@media (min-width:1320px) { .sidebar { display:block; } main { margin-left:265px; max-width:1080px; } }
@media (max-width:760px) { header.top .brand small { display:none; } main { padding:72px 14px 50px; } .topbtn { padding:5px 7px; } }
@media print { header.top, .sidebar, #results, .lightbox { display:none !important; } main { padding:0; margin:0; max-width:none; } .shot { break-inside:avoid; } }
"""

JS = r"""
(function(){
  const details = Array.from(document.querySelectorAll('details'));
  const btnOpen = document.getElementById('openAll');
  const btnClose = document.getElementById('closeAll');
  if (btnOpen) btnOpen.addEventListener('click', ()=>details.forEach(d=>d.open=true));
  if (btnClose) btnClose.addEventListener('click', ()=>details.forEach(d=>d.open=false));
  const idx = window.__MANUAL_SEARCH__ || [];
  const input = document.getElementById('search');
  const box = document.getElementById('results');
  function escapeHtml(s){ return String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c])); }
  function openAncestors(el){ let p=el; while(p){ if(p.tagName==='DETAILS') p.open=true; p=p.parentElement; } }
  function go(entry){
    const el = document.getElementById(entry.id);
    if(!el) return;
    openAncestors(el);
    el.scrollIntoView({behavior:'smooth', block:'start'});
    box.style.display='none';
  }
  function render(q){
    q=q.trim().toLowerCase();
    if(!q){ box.style.display='none'; box.innerHTML=''; return; }
    const terms=q.split(/\s+/).filter(Boolean);
    const hits=[];
    for(const e of idx){
      const hay=(e.title+' '+e.text+' '+e.section).toLowerCase();
      if(terms.every(t=>hay.includes(t))) hits.push(e);
      if(hits.length>=60) break;
    }
    if(!hits.length){ box.innerHTML='<div class="res">没有匹配结果 / No matches</div>'; box.style.display='block'; return; }
    box.innerHTML='';
    hits.forEach(e=>{
      const d=document.createElement('div'); d.className='res';
      d.innerHTML=escapeHtml(e.title)+'<span class="sec">'+escapeHtml(e.section)+'</span>';
      d.addEventListener('click',()=>go(e)); box.appendChild(d);
    });
    box.style.display='block';
  }
  if(input){ input.addEventListener('input',()=>render(input.value)); input.addEventListener('focus',()=>{ if(input.value.trim()) render(input.value); }); }
  document.addEventListener('click', e=>{ if(box && !e.target.closest('.searchwrap')) box.style.display='none'; });
  const lb=document.getElementById('lightbox'), lbImg=document.getElementById('lightboxImg');
  document.querySelectorAll('.shot-frame img').forEach(img=>{
    img.addEventListener('click',()=>{ lbImg.src=img.src; lb.classList.add('open'); });
  });
  if(lb){ lb.addEventListener('click', e=>{ if(e.target!==lbImg) lb.classList.remove('open'); }); }
  document.addEventListener('keydown', e=>{ if(e.key==='Escape' && lb) lb.classList.remove('open'); });
})();
"""


def add_heading_ids(html_text: str, prefix: str):
    heads = []
    counter = [0]
    def repl(m):
        level = int(m.group(1))
        inner = m.group(2)
        text = html.unescape(re.sub(r"<[^>]+>", "", inner)).strip()
        hid = f"{prefix}-h{counter[0]}"
        counter[0] += 1
        heads.append({"id": hid, "level": level, "title": text})
        return f'<h{level} id="{hid}">{inner}</h{level}>'
    return re.sub(r"<h([1-4])>(.*?)</h\1>", repl, html_text, flags=re.S), heads


def render_md(text: str, prefix: str):
    md = markdown.Markdown(extensions=["extra", "sane_lists", "tables"])
    body = md.convert(text)
    return add_heading_ids(body, prefix)


def clean_official(body: str, prefix: str, page_idx: int):
    body = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", "", body, flags=re.S | re.I)
    body = re.sub(r"<img\b[^>]*>", "", body, flags=re.I)
    body = re.sub(r'<a\b[^>]*href="(https?://[^"]+)"[^>]*>(.*?)</a>',
                  r'<a href="\1" target="_blank" rel="noopener">\2</a>', body, flags=re.S | re.I)
    body = re.sub(r"<a\b[^>]*>(.*?)</a>", r'<span class="xref">\1</span>', body, flags=re.S | re.I)
    c = [0]
    def repl(m):
        level = int(m.group(1)); inner = m.group(2)
        hid = f"{prefix}-p{page_idx}-h{c[0]}"; c[0] += 1
        return f'<h{level} id="{hid}">{inner}</h{level}>'
    return re.sub(r"<h([1-4])>(.*?)</h\1>", repl, body, flags=re.S)


def extract_official_pages(base: Path, prefix: str, html_id_prefix: str, section_name: str):
    pages = []
    search = []
    for i, p in enumerate(sorted(base.rglob("*.html"))):
        raw = p.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"<main[^>]*>(.*?)</main>", raw, flags=re.S | re.I)
        if not m:
            continue
        tm = re.search(r"<title>(.*?)</title>", raw, flags=re.S | re.I)
        title = html.unescape(tm.group(1)).strip() if tm else p.stem
        title = re.sub(r"\s*·.*$", "", title).strip() or p.stem
        body = clean_official(m.group(1), prefix, i)
        text_snippet = html.unescape(re.sub(r"<[^>]+>", " ", body))
        text_snippet = re.sub(r"\s+", " ", text_snippet).strip()[:260]
        hid = f"{html_id_prefix}-{i}"
        pages.append({"title": title, "body": body, "path": p, "html_id": hid})
        search.append({"id": hid, "title": title, "section": section_name, "text": text_snippet})
    return pages, search


def build_official_group(pages, outer_id, title, intro):
    groups = {}
    for pg in pages:
        rel = pg["path"].relative_to(ROOT / "manual")
        parts = rel.parts
        group = parts[1] if len(parts) > 2 else "Overview"
        groups.setdefault(group, []).append(pg)
    body = [f'<div class="note">{intro}</div>']
    for g in sorted(groups, key=lambda x: x.lower()):
        inner = []
        for pg in groups[g]:
            inner.append(
                f'<details class="page" id="{pg["html_id"]}"><summary>{html.escape(pg["title"])}</summary>'
                f'<div class="official-content">{pg["body"]}</div></details>'
            )
        body.append(
            f'<details class="page"><summary>{html.escape(g)} ({len(groups[g])} 页)</summary>'
            + "".join(inner) + "</details>"
        )
    return (
        f'<details class="embedded" id="{outer_id}"><summary>{html.escape(title)}</summary>'
        f'<div class="manual-body">{"".join(body)}</div></details>'
    )


def img_data_uri(name: str) -> str:
    p = ASSETS / name
    if not p.is_file():
        return ""
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    ext = p.suffix.lower().lstrip(".") or "png"
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    return f"data:{mime};base64,{b64}"


def main() -> int:
    main_md = MAIN_MD.read_text(encoding="utf-8")
    main_html, main_heads = render_md(main_md, "main")
    missing_assets = []
    def repl_asset(m):
        name = m.group(1)
        uri = img_data_uri(name)
        if not uri:
            missing_assets.append(name)
            return 'src=""'
        return f'src="{uri}"'
    main_html = re.sub(r'data-asset="([^"]+)"', repl_asset, main_html)
    main_html = re.sub(r'(<h2 id="main-h\d+">)11\. 嵌入式现有手册与操作说明(</h2>)',
                       r'<h2 id="embedded-manuals">11. 嵌入式现有手册与操作说明</h2>', main_html)

    search = []
    for h in main_heads:
        if h["level"] in (2, 3):
            search.append({"id": h["id"], "title": h["title"], "section": "详细用户手册", "text": ""})

    side = ['<h4>主手册目录</h4>']
    for h in main_heads:
        if h["level"] == 2:
            side.append(f'<a href="#{h["id"]}">{html.escape(h["title"])}</a>')
        elif h["level"] == 3:
            side.append(f'<a class="lvl3" href="#{h["id"]}">{html.escape(h["title"])}</a>')
    side.append('<h4>嵌入式现有手册</h4>')
    for aid, label in [
        ("embedded-ugene-zh", "UGENE 53.1 中文手册"),
        ("embedded-opencloning-zh", "OpenCloning 3.5.0 中文手册"),
        ("embedded-portable-docs", "便携包操作说明"),
        ("embedded-ugene-official", "UGENE 官方英文手册"),
        ("embedded-opencloning-official", "OpenCloning 官方英文文档"),
    ]:
        side.append(f'<a href="#{aid}">{html.escape(label)}</a>')

    embedded = []
    ug_html, ug_heads = render_md((CONF / "UGENE_Manual_zh-CN.md").read_text(encoding="utf-8"), "zhug")
    embedded.append(f'<details class="embedded" id="embedded-ugene-zh"><summary>UGENE 53.1 中文用户手册（全文嵌入）</summary><div class="manual-body">{ug_html}</div></details>')
    for h in ug_heads:
        if h["level"] <= 3:
            search.append({"id": h["id"], "title": h["title"], "section": "UGENE 中文手册", "text": ""})

    oc_html, oc_heads = render_md((CONF / "OpenCloning_Manual_zh-CN.md").read_text(encoding="utf-8"), "zhoc")
    embedded.append(f'<details class="embedded" id="embedded-opencloning-zh"><summary>OpenCloning 3.5.0 中文用户手册（全文嵌入）</summary><div class="manual-body">{oc_html}</div></details>')
    for h in oc_heads:
        if h["level"] <= 3:
            search.append({"id": h["id"], "title": h["title"], "section": "OpenCloning 中文手册", "text": ""})

    doc_items = []
    doc_specs = [
        (CONF / "README-Portable.md", "README-Portable（便携包使用说明）", "doc-readme"),
        (CONF / "CUSTOMIZATION_MANUAL.md", "CUSTOMIZATION_MANUAL（全部修改说明）", "doc-custom"),
        (CONF / "RELEASE_NOTES.md", "RELEASE_NOTES（版本说明）", "doc-release"),
        (ROOT / "skill" / "vector-design" / "SKILL.md", "vector-design 技能说明", "doc-vd-skill"),
        (ROOT / "skill" / "plasmid-map" / "SKILL.md", "plasmid-map 技能说明", "doc-pm-skill"),
    ]
    for path, title, pref in doc_specs:
        if not path.is_file():
            continue
        dh, dheads = render_md(path.read_text(encoding="utf-8"), pref)
        doc_items.append(f'<details class="embedded page" id="{pref}"><summary>{html.escape(title)}</summary><div class="manual-body">{dh}</div></details>')
        for h in dheads:
            if h["level"] <= 2:
                search.append({"id": h["id"], "title": h["title"], "section": "便携包文档", "text": ""})
    embedded.append('<details class="embedded" id="embedded-portable-docs"><summary>便携包自带操作说明（README / 修改说明 / Release Notes / 技能文档 全文嵌入）</summary><div class="manual-body">' + "".join(doc_items) + "</div></details>")

    ug_pages, ug_search = extract_official_pages(ROOT / "manual" / "UGENE", "ugoff", "ugpage", "UGENE 官方英文手册")
    oc_pages, oc_search = extract_official_pages(ROOT / "manual" / "OpenCloning", "ocoff", "ocpage", "OpenCloning 官方英文文档")
    search += ug_search + oc_search
    embedded.append(build_official_group(
        ug_pages, "embedded-ugene-official",
        f"UGENE 官方英文用户手册全文（文本嵌入，{len(ug_pages)} 页）",
        "以下是便携包内 UGENE 官方用户手册（英文）的全文文本嵌入。为控制单一 HTML 文件体积，原书插图未重复嵌入；需要看图请打开包内 manual/UGENE 的完整图文镜像。"
    ))
    embedded.append(build_official_group(
        oc_pages, "embedded-opencloning-official",
        f"OpenCloning 官方英文文档全文（文本嵌入，{len(oc_pages)} 页）",
        "以下是便携包内 OpenCloning 官方文档（英文）的全文文本嵌入；完整图文版见包内 manual/OpenCloning。"
    ))

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>UGENE × OpenCloning Portable 详细用户手册（单文件 HTML）</title>
<style>{CSS}</style>
</head>
<body>
<header class="top">
  <div class="brand">UGENE × OpenCloning Portable <small>详细用户手册 · 单文件 HTML</small></div>
  <div class="searchwrap">
    <input id="search" type="search" placeholder="搜索本手册…（Gibson、Gateway、引物、Circular View、启动器、错误码等）">
    <div id="results"></div>
  </div>
  <button class="topbtn" id="openAll" type="button">展开全部</button>
  <button class="topbtn" id="closeAll" type="button">收起全部</button>
</header>
<aside class="sidebar">{''.join(side)}</aside>
<main>
{main_html}
{''.join(embedded)}
</main>
<div class="lightbox" id="lightbox"><span class="close">×</span><img id="lightboxImg" alt="大图预览"></div>
<script>window.__MANUAL_SEARCH__ = {json.dumps(search, ensure_ascii=False)};</script>
<script>{JS}</script>
</body>
</html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(doc, encoding="utf-8")
    print(f"wrote {OUT} ({OUT.stat().st_size/1024/1024:.2f} MB), missing assets={missing_assets}, main heads={len(main_heads)}, ug pages={len(ug_pages)}, oc pages={len(oc_pages)}, search={len(search)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
