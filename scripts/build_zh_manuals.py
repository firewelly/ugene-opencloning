#!/usr/bin/env python
"""Render the standalone Chinese UGENE and OpenCloning manuals to docs/*.html."""
from __future__ import annotations
from pathlib import Path
import markdown

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "config" / "portable"
OUT = ROOT / "docs"

CSS = """
@page { size: A4; margin: 16mm 14mm 18mm; }
* { box-sizing: border-box; }
body { font-family: "Segoe UI", "Microsoft YaHei", "Noto Sans CJK SC", Arial, sans-serif; color: #1f2937; line-height: 1.7; font-size: 10pt; margin: 0; padding: 0; }
.content { max-width: 980px; margin: 0 auto; padding: 22px 26px 48px; }
h1 { font-size: 22pt; color: #0f2d52; border-bottom: 2px solid #2563eb; padding-bottom: 4mm; margin: 0 0 5mm; line-height: 1.3; }
h2 { font-size: 15pt; color: #0b4f8a; border-left: 4px solid #2563eb; padding-left: 3mm; margin: 8mm 0 3mm; page-break-after: avoid; }
h3 { font-size: 11.8pt; color: #123f6d; margin: 5mm 0 2mm; page-break-after: avoid; }
h4 { font-size: 10.6pt; color: #1e3a5f; margin: 4mm 0 1.5mm; page-break-after: avoid; }
p { margin: 1.5mm 0; text-align: justify; }
ul, ol { margin: 1.5mm 0 2.5mm; padding-left: 5.5mm; }
li { margin: 0.8mm 0; }
code { font-family: Consolas, "Cascadia Mono", monospace; font-size: 8.8pt; background: #f3f4f6; padding: 1px 4px; border-radius: 3px; }
pre { background: #f3f4f6; border: 1px solid #e5e7eb; border-radius: 6px; padding: 3mm 3.5mm; overflow: auto; white-space: pre-wrap; word-break: break-word; page-break-inside: avoid; }
pre code { background: none; padding: 0; }
table { width: 100%; border-collapse: collapse; margin: 2.5mm 0 4mm; font-size: 8.8pt; }
th { background: #eaf2ff; color: #123f6d; text-align: left; padding: 2mm; border: 1px solid #cbd5e1; font-weight: 600; }
td { padding: 1.7mm 2mm; border: 1px solid #dbe2ea; vertical-align: top; }
tr { page-break-inside: avoid; }
blockquote { margin: 3mm 0; padding: 2mm 4mm; border-left: 4px solid #93c5fd; background: #f8fafc; color: #374151; page-break-inside: avoid; }
a { color: #1d4ed8; text-decoration: none; word-break: break-word; }
hr { border: none; border-top: 1px solid #e5e7eb; margin: 6mm 0; }
"""

JOBS = [
    ("UGENE_Manual_zh-CN.md", "UGENE_Manual_zh-CN.html", "UGENE 53.1 中文用户手册"),
    ("OpenCloning_Manual_zh-CN.md", "OpenCloning_Manual_zh-CN.html", "OpenCloning 3.5.0 中文用户手册"),
]

def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    for src_name, out_name, title in JOBS:
        text = (SRC / src_name).read_text(encoding="utf-8")
        body = markdown.Markdown(extensions=["extra", "sane_lists", "toc"]).convert(text)
        html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}</style></head>
<body><div class="content">{body}</div></body></html>
"""
        out = OUT / out_name
        out.write_text(html, encoding="utf-8")
        print("wrote", out, out.stat().st_size, "bytes")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
