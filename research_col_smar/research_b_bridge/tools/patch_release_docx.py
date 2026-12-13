#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""patch_release_docx.py — insert No.20/No.21 chapters and refresh stats
into the four release monograph docx (EN/RU × A4/B5).

The chapters are inserted after Chapter 19's last paragraph; the
bibliography gains six entries; the front-matter stats are refreshed;
and the zero page margins (pgMar w=0) are corrected to 20 mm —
a real print defect of the delivered files.
"""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bb_ch20_21 import (CH20_EN, CH21_EN, CH20_RU, CH21_RU,
                         BIB_NEW_EN, BIB_NEW_RU, STATS_EN, STATS_RU)

from docx import Document
from docx.shared import Twips
from docx.enum.text import WD_BREAK

_REL = Path(__file__).resolve().parent.parent / "b_bridge_release"
FILES = {
    "EN A4": _REL / "monograph_EN" / "B-BRIDGE_monograph_EN.docx",
    "EN B5": _REL / "monograph_EN" / "B-BRIDGE_monograph_EN_B5.docx",
    "RU A4": _REL / "monograph_RU" / "B-BRIDGE_monograph_RU.docx",
    "RU B5": _REL / "monograph_RU" / "B-BRIDGE_monograph_RU_B5.docx",
}


def find_para(doc, prefix, style=None):
    for i, p in enumerate(doc.paragraphs):
        if p.text.strip().startswith(prefix) and (style is None or p.style.name == style):
            return i
    return None


def insert_chapter_before(doc, heading_idx, ch):
    """Insert heading + paras + table caption + table BEFORE the heading paragraph."""
    anchor = doc.paragraphs[heading_idx]._p
    parent = anchor.getparent()
    pos = list(parent).index(anchor)

    def add(el):
        nonlocal pos
        parent.insert(pos, el)
        pos += 1

    # heading (clone an existing H1 paragraph to inherit style)
    h1_proto = next(p for p in doc.paragraphs if p.style.name == "Heading 1")
    from docx.oxml.ns import qn
    from docx.text.paragraph import Paragraph
    new_h = copy.deepcopy(h1_proto._p)
    for r in new_h.findall(qn("w:r")):
        new_h.remove(r)
    add(new_h)
    ph = Paragraph(new_h, h1_proto._parent)
    ph.add_run(ch["title"])

    # body paragraphs (clone a normal para)
    n_proto = next(p for p in doc.paragraphs if p.style.name == "Normal" and len(p.text) > 40)
    for text in ch["paras"]:
        new_p = copy.deepcopy(n_proto._p)
        for r in new_p.findall(qn("w:r")):
            new_p.remove(r)
        add(new_p)
        pp = Paragraph(new_p, n_proto._parent)
        pp.add_run(text)

    # table caption + table: build from doc.add_table then move the element
    t = doc.add_table(rows=1 + len(ch["table_rows"]), cols=len(ch["table_head"]))
    t.style = "Table Grid" if "Table Grid" in [s.name for s in doc.styles] else t.style
    for j, h in enumerate(ch["table_head"]):
        t.rows[0].cells[j].text = h
    for i, row in enumerate(ch["table_rows"], start=1):
        for j, v in enumerate(row):
            t.rows[i].cells[j].text = v
    cap = copy.deepcopy(n_proto._p)
    for r in cap.findall(qn("w:r")):
        cap.remove(r)
    add(cap)
    cp = Paragraph(cap, n_proto._parent)
    cp.add_run(ch["table_title"])
    parent.insert(pos, t._tbl)
    pos += 1


def replace_text_everywhere(doc, subs):
    n = 0
    for p in doc.paragraphs:
        for a, b in subs:
            if a in p.text:
                for run in p.runs:
                    if a in run.text:
                        run.text = run.text.replace(a, b)
                        n += 1
                # if the phrase was split across runs, rewrite whole paragraph
                if a in p.text:
                    full = p.text.replace(a, b)
                    if p.runs:
                        p.runs[0].text = full
                        for r in p.runs[1:]:
                            r.text = ""
                    n += 1
    return n


def fix_margins(doc, mm=20):
    for sec in doc.sections:
        sec.left_margin = sec.right_margin = sec.top_margin = sec.bottom_margin = Twips(int(mm * 56.7))


def add_bib_entries(doc, entries):
    """Append entries after the last bibliography paragraph (before the
    'Repository documents' paragraph)."""
    i_repo = (find_para(doc, "Repository documents")
              or find_para(doc, "Документы репозитория"))
    anchor = doc.paragraphs[i_repo - 1]._p
    parent = anchor.getparent()
    pos = list(parent).index(anchor) + 1
    from docx.oxml.ns import qn
    from docx.text.paragraph import Paragraph
    n_proto = next(p for p in doc.paragraphs
                   if p.text.strip().startswith("[1")
                   or (p.style.name == "Bibliography" and p.text.strip()))
    for text in entries:
        new_p = copy.deepcopy(n_proto._p)
        for r in new_p.findall(qn("w:r")):
            new_p.remove(r)
        parent.insert(pos, new_p)
        pos += 1
        Paragraph(new_p, n_proto._parent).add_run(text)


for label, path in FILES.items():
    if not Path(path).exists():
        print(f"{label}: file missing, skipped")
        continue
    lang = "RU" if label.startswith("RU") else "EN"
    doc = Document(path)
    ch20, ch21 = (CH20_RU, CH21_RU) if lang == "RU" else (CH20_EN, CH21_EN)
    stats = STATS_RU if lang == "RU" else STATS_EN
    bib = BIB_NEW_RU if lang == "RU" else BIB_NEW_EN

    # 1) insert chapters right BEFORE the Appendix A heading (idempotent;
    #    detected by the stable stage wording, not the chapter number —
    #    edit_release_content.py renumbers the chapters afterwards)
    def _has_stage(*needles):
        return any(any(nd in p.text for nd in needles) for p in doc.paragraphs)
    has20 = _has_stage("R7, stage 2", "R7, этап 2")
    has21 = _has_stage("R7, stage 3", "R7, этап 3")
    if not has20:
        i_appA = find_para(doc, "Appendix A." if lang == "EN" else "Приложение A", "Heading 1")
        insert_chapter_before(doc, i_appA, ch20)
    if not has21:
        i_appA = find_para(doc, "Appendix A." if lang == "EN" else "Приложение A", "Heading 1")
        insert_chapter_before(doc, i_appA, ch21)
    print(f"{label}: chapters 20-21 present={'yes' if (has20 and has21) else 'inserted'}")

    # 2) stats refresh
    n = replace_text_everywhere(doc, stats)
    print(f"{label}: {n} stat replacements")

    # 3) bibliography
    add_bib_entries(doc, bib)
    print(f"{label}: +{len(bib)} bibliography entries")

    # 4) margins
    fix_margins(doc, 20)
    print(f"{label}: margins fixed to 20 mm")

    doc.save(path)
    print(f"{label}: SAVED\n")
