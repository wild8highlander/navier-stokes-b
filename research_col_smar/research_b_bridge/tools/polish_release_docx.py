#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""polish_release_docx.py — editorial and metadata polish of the release docx.

Idempotent; run any time before the soffice PDF step:

    python3 tools/polish_release_docx.py

Steps:
 1. core properties — author wild8highlander, last_modified_by cleared,
    created/modified aligned to the v4.2 date, revision bumped;
 2. running heads — the stale "v4.1" edition stamp becomes "v4.2";
 3. claim boxes (1x1 tables) — colour-coded title bar on the first
    paragraph, matching border colour, real cell margins;
 4. data tables — autofit layout, 100% width, repeating header row,
    rows that never split across pages, zebra striping on long tables;
 5. body paragraphs — justified with a classic first-line indent;
 6. text hygiene — Word TOC notes dropped, stale cover stamps updated.
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

REL = Path(__file__).resolve().parent.parent / "b_bridge_release"

KINDS = [
    (("ТЕОРЕМА", "THEOREM"), "16324F"),
    (("ЧИСЛЕННЫЙ РЕЗУЛЬТАТ", "NUMERICAL RESULT"), "0E6E6E"),
    (("ЗАРЕГИСТРИРОВАННОЕ ОТКЛОНЕНИЕ", "ЗАРЕГИСТРИРОВАННЫЕ ОТКЛОНЕНИЯ",
      "REGISTERED DEVIATION", "REGISTERED DEVIATIONS"), "8A4B08"),
    (("ГИПОТЕЗА", "HYPOTHESIS"), "54318C"),
    (("КВАЛИФИКАТОР ОКРУЖЕНИЯ", "ENVIRONMENT QUALIFIER"), "555555"),
]
ZEBRA_FILL = "F2F5F9"
STAMP_PAIRS = [
    ("Repository version v4.1 · commit f63f814 · state as of 2026-12-12",
     "Repository version v4.2 · state as of 2026-12-13"),
    ("Версия репозитория v4.1 · commit f63f814 · состояние на 2026-12-12",
     "Версия репозитория v4.2 · состояние на 2026-12-13"),
    ("v4.1 · commit f63f814 · состояние на 2026-12-12",
     "v4.2 · состояние на 2026-12-13"),
    ("Версия репозитория v4.1 · коммит f63f814 · состояние на 12.12.2026",
     "Версия репозитория v4.2 · состояние на 13.12.2026"),
    ("Repository version v4.1 · commit f63f814 · state as of 12.12.2026",
     "Repository version v4.2 · state as of 13.12.2026"),
    ("v4.1 · commit f63f814 · state as of 2026-12-12",
     "v4.2 · state as of 2026-12-13"),
]
DROP_PREFIXES = (
    "Note: this Table of Contents", "Note: Table of Contents",
    "Примечание: оглавление", "Примечание: Оглавление",
)
INDENT_SKIP_PREFIXES = (
    "Table of Contents", "Оглавление", "Abstract", "Аннотация",
    "keywords", "Keywords", "ключевые слова", "Ключевые слова",
    "Note", "Примечание", "Table", "Таблица", "Plate", "Плита",
    "Part", "Часть", "chapter", "глава",
)
from datetime import datetime, timezone
V42_DATE = datetime(2026, 12, 13, 12, 0, 0, tzinfo=timezone.utc)


def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), v)
    return e


def kind_color(text: str):
    head = text.strip().upper()
    for keys, color in KINDS:
        for k in keys:
            if head.startswith(k.upper()):
                return color
    return None


# ---------------------------------------------------------------- props
def polish_core(doc: Document) -> None:
    cp = doc.core_properties
    cp.author = "wild8highlander"
    cp.last_modified_by = ""
    cp.revision = 2
    cp.created = V42_DATE
    cp.modified = V42_DATE
    cp.category = "Research monograph"
    cp.comments = ""


# ------------------------------------------------------- running heads
def polish_headers(doc: Document) -> int:
    n = 0
    for sec in doc.sections:
        for hf in (sec.header, sec.footer,
                   sec.first_page_header, sec.first_page_footer,
                   sec.even_page_header, sec.even_page_footer):
            for p in hf.paragraphs:
                for run in p.runs:
                    if "v4.1" in run.text:
                        run.text = run.text.replace("v4.1", "v4.2")
                        n += 1
    return n


# -------------------------------------------------------- claim boxes
def set_cell_margins(tbl, top=64, bottom=72, left=110, right=110):
    pr = tbl._tbl.tblPr
    for old in pr.findall(qn("w:tblCellMar")):
        pr.remove(old)
    mar = _el("w:tblCellMar")
    for tag, val in (("w:top", top), ("w:left", left),
                     ("w:bottom", bottom), ("w:right", right)):
        mar.append(_el(tag, **{"w:w": str(val), "w:type": "dxa"}))
    pr.append(mar)


def set_tbl_borders(tbl, color):
    pr = tbl._tbl.tblPr
    for old in pr.findall(qn("w:tblBorders")):
        pr.remove(old)
    b = _el("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b.append(_el("w:" + side, **{"w:val": "single", "w:sz": "8",
                                     "w:space": "0", "w:color": color}))
    pr.append(b)


def shade(el_pr, fill):
    for old in el_pr.findall(qn("w:shd")):
        el_pr.remove(old)
    el_pr.append(_el("w:shd", **{"w:val": "clear", "w:color": "auto",
                                 "w:fill": fill}))


def polish_box(tbl) -> bool:
    cell = tbl.rows[0].cells[0]
    paras = [p for p in cell.paragraphs if p.text.strip()]
    if not paras:
        return False
    color = kind_color(paras[0].text)
    if color is None:
        return False
    set_tbl_borders(tbl, color)
    set_cell_margins(tbl)
    title = paras[0]
    shade(title._p.get_or_add_pPr(), color)
    title.paragraph_format.space_after = Pt(4)
    for run in title.runs:
        run.font.bold = True
        run.font.color.rgb = None
        rPr = run._r.get_or_add_rPr()
        for old in rPr.findall(qn("w:color")):
            rPr.remove(old)
        rPr.append(_el("w:color", **{"w:val": "FFFFFF"}))
    return True


# -------------------------------------------------------- data tables
def polish_data_table(tbl):
    ncol = len(tbl.columns)
    pr = tbl._tbl.tblPr
    for old in pr.findall(qn("w:tblLayout")):
        pr.remove(old)
    pr.append(_el("w:tblLayout", **{"w:type": "autofit"}))
    for old in pr.findall(qn("w:tblW")):
        pr.remove(old)
    pr.append(_el("w:tblW", **{"w:w": "5000", "w:type": "pct"}))
    set_cell_margins(tbl)
    # drop fixed cell widths so autofit sizes columns by content
    for tcw in tbl._tbl.iter(qn("w:tcW")):
        tcw.getparent().remove(tcw)
    nrow = len(tbl.rows)
    for ri, row in enumerate(tbl.rows):
        trPr = row._tr.get_or_add_trPr()
        if not trPr.findall(qn("w:cantSplit")):
            trPr.append(_el("w:cantSplit"))
        if ri == 0 and nrow > 1:
            if not trPr.findall(qn("w:tblHeader")):
                trPr.append(_el("w:tblHeader"))
        if nrow > 6 and ri > 0 and (ri % 2) == 0:
            for tc in row._tr.iter(qn("w:tc")):
                tcPr = tc.find(qn("w:tcPr"))
                if tcPr is None:
                    tcPr = _el("w:tcPr")
                    tc.insert(0, tcPr)
                shade(tcPr, ZEBRA_FILL)
    # 8.5 pt in data tables: long identifiers stop tearing mid-word
    for row in tbl.rows:
        for cell in row.cells:
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.size = Pt(8.5)


# --------------------------------------------------------- body text
def drop_and_clean_paragraphs(doc: Document) -> int:
    dropped = 0
    for p in list(doc.paragraphs):
        t = p.text.strip()
        if not t:
            continue
        if t.startswith(DROP_PREFIXES):
            p._p.getparent().remove(p._p)
            dropped += 1
            continue
        for a, b in STAMP_PAIRS:
            if a in t:
                whole = p.text.replace(a, b)
                if p.runs:
                    p.runs[0].text = whole
                    for r in p.runs[1:]:
                        r.text = ""
                dropped += 1
                break
    return dropped


def polish_body_paragraphs(doc: Document):
    for p in doc.paragraphs:
        t = p.text.strip()
        if len(t) < 120:
            continue
        if t.startswith(INDENT_SKIP_PREFIXES):
            continue
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.first_line_indent = Cm(0.7)


def clean_table_text(doc: Document) -> int:
    n = 0
    for tbl in doc.tables:
        for row in tbl.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    t = p.text
                    hit = False
                    for a, b in STAMP_PAIRS:
                        if a in t:
                            t = t.replace(a, b)
                            hit = True
                    if hit and p.runs:
                        p.runs[0].text = t
                        for r in p.runs[1:]:
                            r.text = ""
                        n += 1
    return n


def polish(path: Path):
    doc = Document(str(path))
    polish_core(doc)
    heads = polish_headers(doc)
    boxes = sum(polish_box(t) for t in doc.tables if len(t.columns) == 1)
    data = [t for t in doc.tables if len(t.columns) > 1]
    for t in data:
        polish_data_table(t)
    artifacts = drop_and_clean_paragraphs(doc)
    artifacts += clean_table_text(doc)
    polish_body_paragraphs(doc)
    doc.save(str(path))
    print(f"  {path.name}: boxes={boxes} data_tables={len(data)} "
          f"head_fixes={heads} text_fixes={artifacts}")


def main():
    for sub in ("monograph_EN", "monograph_RU"):
        for f in sorted((REL / sub).glob("*.docx")):
            polish(f)
    print("docx polish complete")


if __name__ == "__main__":
    main()
