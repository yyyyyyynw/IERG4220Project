"""Convert a demo-script Markdown file into a printable DOCX.

    .\\.venv\\Scripts\\python.exe demo\\tools\\build_script_docx.py
    .\\.venv\\Scripts\\python.exe demo\\tools\\build_script_docx.py docs\\DEMO_SCRIPT_en.md docs\\DEMO_SCRIPT_en.docx
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs" / "DEMO_SCRIPT_zh.md"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "docs" / "DEMO_SCRIPT_zh.docx"

FONT = "Microsoft JhengHei"
MONO = "Consolas"
ACCENT = RGBColor(0x0F, 0x76, 0x6E)
INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x5B, 0x6B, 0x7C)


def set_east_asian(run, font=FONT):
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), font)
    rfonts.set(qn("w:ascii"), font)
    rfonts.set(qn("w:hAnsi"), font)


def add_runs(paragraph, text, size=11, color=INK, base_bold=False,
             font=FONT):
    parts = re.split(r"(\*\*.*?\*\*|`.*?`)", text)
    for part in parts:
        if not part:
            continue
        bold = base_bold
        code = False
        value = part
        if part.startswith("**") and part.endswith("**"):
            value = part[2:-2]
            bold = True
        elif part.startswith("`") and part.endswith("`"):
            value = part[1:-1]
            code = True
        run = paragraph.add_run(value)
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = MONO if code else font
        set_east_asian(run, MONO if code else font)


def shade(paragraph, fill="F1F5F9"):
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)


def left_border(paragraph, color="0F766E"):
    ppr = paragraph._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "18")
    left.set(qn("w:space"), "8")
    left.set(qn("w:color"), color)
    pbdr.append(left)
    ppr.append(pbdr)


def build() -> None:
    lines = SRC.read_text(encoding="utf-8").splitlines()
    doc = Document()

    section = doc.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)

    normal = doc.styles["Normal"]
    normal.font.name = FONT
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.3

    footer = section.footer.paragraphs[0]
    footer.text = "AuthLab · Beyond TOTP · Demo Script"
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    for run in footer.runs:
        run.font.size = Pt(8)
        run.font.color.rgb = MUTED
        set_east_asian(run)

    in_code = False
    code_buffer: list[str] = []
    table_buffer: list[list[str]] = []
    i = 0

    def flush_table():
        nonlocal table_buffer
        if not table_buffer:
            return
        rows = [r for r in table_buffer if not all(set(c) <= {"-", ":", " "}
                                                   for c in r)]
        if rows:
            cols = max(len(r) for r in rows)
            table = doc.add_table(rows=len(rows), cols=cols)
            table.style = "Table Grid"
            for r_idx, row in enumerate(rows):
                for c_idx in range(cols):
                    cell = table.cell(r_idx, c_idx)
                    cell.text = ""
                    p = cell.paragraphs[0]
                    value = row[c_idx] if c_idx < len(row) else ""
                    add_runs(p, value, size=9.5,
                             color=ACCENT if r_idx == 0 else INK,
                             base_bold=(r_idx == 0))
            doc.add_paragraph()
        table_buffer = []

    while i < len(lines):
        line = lines[i].rstrip()

        if line.startswith("```"):
            if in_code:
                for code_line in code_buffer:
                    p = doc.add_paragraph()
                    p.paragraph_format.left_indent = Cm(0.45)
                    p.paragraph_format.space_after = Pt(0)
                    p.paragraph_format.line_spacing = 1.05
                    run = p.add_run(code_line or " ")
                    run.font.name = MONO
                    run.font.size = Pt(9.5)
                    set_east_asian(run, MONO)
                    shade(p)
                doc.add_paragraph()
                code_buffer = []
                in_code = False
            else:
                flush_table()
                in_code = True
            i += 1
            continue

        if in_code:
            code_buffer.append(line)
            i += 1
            continue

        if line.startswith("|"):
            table_buffer.append([c.strip() for c in line.strip("|").split("|")])
            i += 1
            continue
        else:
            flush_table()

        if not line.strip():
            i += 1
            continue

        if line.startswith("# "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run(line[2:].strip().replace("`", ""))
            run.font.size = Pt(24)
            run.font.bold = True
            run.font.color.rgb = ACCENT
            run.font.name = FONT
            set_east_asian(run)
        elif line.startswith("## "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(16)
            p.paragraph_format.space_after = Pt(6)
            run = p.add_run(line[3:].strip())
            run.font.size = Pt(15)
            run.font.bold = True
            run.font.color.rgb = ACCENT
            run.font.name = FONT
            set_east_asian(run)
            left_border(p)
        elif line.startswith("### "):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            add_runs(p, line[4:].strip(), size=12.5, color=INK, base_bold=True)
        elif line.startswith("> "):
            parts = [line[2:].strip()]
            j = i + 1
            while j < len(lines) and lines[j].startswith("> "):
                parts.append(lines[j][2:].strip())
                j += 1
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.space_after = Pt(6)
            add_runs(p, " ".join(parts), size=10.5, color=MUTED)
            for run in p.runs:
                run.italic = True
            left_border(p, color="94A3B8")
            i = j - 1
        elif line.startswith("- "):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.7)
            p.paragraph_format.first_line_indent = Cm(-0.35)
            p.paragraph_format.space_after = Pt(3)
            add_runs(p, "•  " + line[2:].strip())
        elif re.match(r"^\d+\.\s", line):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.7)
            p.paragraph_format.first_line_indent = Cm(-0.45)
            p.paragraph_format.space_after = Pt(3)
            add_runs(p, line)
        elif line.strip() == "---":
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(2)
            ppr = p._p.get_or_add_pPr()
            pbdr = OxmlElement("w:pBdr")
            bottom = OxmlElement("w:bottom")
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "6")
            bottom.set(qn("w:space"), "4")
            bottom.set(qn("w:color"), "CBD5E1")
            pbdr.append(bottom)
            ppr.append(pbdr)
        else:
            p = doc.add_paragraph()
            add_runs(p, line.strip())

        i += 1

    flush_table()
    doc.save(OUT)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
