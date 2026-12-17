#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the B-BRIDGE monograph DOCX (+ PDF) from content JSON — designed edition.

Usage (from the research_b_bridge root):
    python3 monograph/generators/generate_monograph.py EN      # one edition
    python3 monograph/generators/generate_monograph.py RU
    python3 monograph/generators/generate_monograph.py all     # EN + RU

Design system (v5, "Crystal"):
  * palette: navy #1F3864 / deep #14264A, gold #D4AF37 & #BF9000,
    light-blue fills #EEF2F8 / #DEEBF7, border blue #B4C6E7, grays
  * cover page: gold hairline, series line, hero banner (monograph/media/banner.png),
    title 24pt navy, subtitle italic, constants in a tinted box, goal block on
    amber ground with a gold left bar, author/date/repository/copyright block
  * TOC: 20pt navy title with gold rule; part lines bold navy sans, chapters indented
  * body: PART banners (navy band, white text, gold rules), chapter heads 15pt navy
    with blue bottom rule, subheads 12.5pt #2E74B5, appendix heads 13pt navy
  * tables: navy header row with white bold text, zebra striping #EEF2F8,
    1pt navy outer / 0.5pt blue inner borders, padded cells, header row repeats
    across pages, full-width centered; multi-line cells split into paragraphs
  * callout tables («ESTABLISHED IN …» / «УСТАНОВЛЕНО В …»): amber ground, gold frame
  * captions: table captions navy bold above the table, figure captions gray italic
  * running header (small-caps series title over a gold hairline) and centered
    «— page —» footer fields; the cover page is clean (different first page)
  * PDF metadata (title/author/subject) carried into the exported PDF

Sources (edit these to change the book, then re-run — never edit the DOCX by hand):
    monograph/content/content_<ED>.json   items in body order:
        {'k':'p','text':...,'runs':[{t,b,i,sz}...],'img':'/word/media/imageN.png'|None,
         'align':'JUSTIFY (3)'|'CENTER (1)'|'LEFT (0)'|'None','pb':bool}
        {'k':'t','rows':[[cell,...],...]}
    monograph/content/img_sizes_<ED>.json  display size (inches) per media file
    monograph/media/                       figures + banner.png
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
MONO = os.path.join(ROOT, "monograph")

import docx
from docx import Document
from docx.shared import Pt, Cm, Inches, Emu, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

SANS = "DejaVu Sans"
SERIF = "Liberation Serif"

NAVY = "1F3864"
NAVY_DARK = "14264A"
GOLD = "D4AF37"
GOLD_DARK = "BF9000"
BLUE_FILL = "EEF2F8"
BLUE_FILL_2 = "DEEBF7"
AMBER_FILL = "FFF7E0"
BORDER_BLUE = "B4C6E7"
GRAY = "595959"
GRAY_LIGHT = "808080"
INK = "262626"
ACCENT = "2E74B5"

ALIGN = {"CENTER (1)": WD_ALIGN_PARAGRAPH.CENTER,
         "LEFT (0)": WD_ALIGN_PARAGRAPH.LEFT,
         "JUSTIFY (3)": WD_ALIGN_PARAGRAPH.JUSTIFY,
         "None": None}

STR = {
    "EN": {"series_hdr": "The Bridge over b \u00b7 Research B-BRIDGE",
           "toc": "Table of Contents"},
    "RU": {"series_hdr": "\u041c\u043e\u0441\u0442 \u0447\u0435\u0440\u0435\u0437 b \u00b7 Research B-BRIDGE",
           "toc": "\u041e\u0433\u043b\u0430\u0432\u043b\u0435\u043d\u0438\u0435"},
}

RE_PART = re.compile(r"^(PART|ЧАСТЬ)\s+\S")
RE_MAJOR = re.compile(r"^(INTRODUCTION|CONCLUSION|APPENDICES|EPILOGUE|ВВЕДЕНИЕ|ЗАКЛЮЧЕНИЕ|ПРИЛОЖЕНИЯ|ЭПИЛОГ)$")
RE_CHAPTER = re.compile(r"^(Chapter|Глава)\s+\d")
RE_SUBHEAD = re.compile(r"^\d+\.\d+\.")
RE_APPENDIX = re.compile(r"^(?:[A-H]\.\s|(?:Appendix|Приложение)\s+[A-H]\.)")
RE_TBL_CAP = re.compile(r"^(Table|Таблица)\s+\d+")
RE_FIG_CAP = re.compile(r"^(Fig\.|Рис\.)\s*\d+")
RE_CALLOUT = re.compile(r"^(ESTABLISHED IN|УСТАНОВЛЕНО В|УТВЕРЖДЕНО В)")
RE_TOC_PART = re.compile(r"^(PART|ЧАСТЬ)\b|^(INTRODUCTION|APPENDICES|CONCLUSION|EPILOGUE|ВВЕДЕНИЕ|ПРИЛОЖЕНИЯ|ЗАКЛЮЧЕНИЕ|ЭПИЛОГ)$")


# ---------------------------------------------------------------- xml helpers
def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), v)
    return e


def p_shade(par, fill):
    par._p.get_or_add_pPr().append(_el("w:shd", val="clear", fill=fill))


def p_borders(par, **sides):
    """sides: top/bottom/left/right = (sz, color)."""
    pPr = par._p.get_or_add_pPr()
    bdr = OxmlElement("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        spec = sides.get(side)
        if spec:
            sz, color = spec
            bdr.append(_el("w:" + side, val="single", sz=str(sz), space="4", color=color))
    pPr.append(bdr)


def char_spacing(run, val):
    run._r.get_or_add_rPr().append(_el("w:spacing", val=str(val)))


def small_caps(run):
    run._r.get_or_add_rPr().append(_el("w:smallCaps", val="1"))


def shade_cell(cell, fill):
    cell._tc.get_or_add_tcPr().append(_el("w:shd", val="clear", fill=fill))


def table_frame(table, outer_sz=8, outer_color=NAVY, inner_sz=4, inner_color=BORDER_BLUE):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right"):
        borders.append(_el("w:" + side, val="single", sz=str(outer_sz), space="0", color=outer_color))
    for side in ("insideH", "insideV"):
        borders.append(_el("w:" + side, val="single", sz=str(inner_sz), space="0", color=inner_color))
    tblPr.append(borders)
    margins = OxmlElement("w:tblCellMar")
    for side, w in (("top", 40), ("left", 100), ("bottom", 40), ("right", 100)):
        margins.append(_el("w:" + side, w=str(w), type="dxa"))
    tblPr.append(margins)
    width = OxmlElement("w:tblW")
    width.set(qn("w:w"), "5000")
    width.set(qn("w:type"), "pct")
    tblPr.append(width)


def repeat_header(row):
    row._tr.get_or_add_trPr().append(_el("w:tblHeader", val="1"))


def vcenter(cell):
    cell._tc.get_or_add_tcPr().append(_el("w:vAlign", val="center"))


def page_field(par, fmt_runs):
    """Append '— N —' with a live PAGE field."""
    for kind, text in fmt_runs:
        if kind == "lit":
            r = par.add_run(text)
            r.font.size = Pt(9)
            r.font.name = SANS
            r.font.color.rgb = RGBColor.from_string(GRAY)
        else:
            fld = OxmlElement("w:fldSimple")
            fld.set(qn("w:instr"), " PAGE ")
            r = OxmlElement("w:r")
            rPr = OxmlElement("w:rPr")
            rf = OxmlElement("w:rFonts")
            rf.set(qn("w:ascii"), SANS); rf.set(qn("w:hAnsi"), SANS)
            rPr.append(rf)
            szv = OxmlElement("w:sz"); szv.set(qn("w:val"), "18")
            rPr.append(szv)
            cv = OxmlElement("w:color"); cv.set(qn("w:val"), GRAY)
            rPr.append(cv)
            r.append(rPr)
            t = OxmlElement("w:t"); t.text = "1"
            r.append(t)
            fld.append(r)
            par._p.append(fld)


def styled_run(par, text, font=SERIF, size=10.5, bold=False, italic=False,
               color=None, caps=False, spacing=None):
    r = par.add_run(text)
    r.font.name = font
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    if color:
        r.font.color.rgb = RGBColor.from_string(color)
    if caps:
        small_caps(r)
    if spacing:
        char_spacing(r, spacing)
    return r


# ---------------------------------------------------------------- cover
def parse_cover(items):
    """Pull the cover texts out of the leading 1x1 tables + paragraphs."""
    cover = {"series": "", "title": "", "subtitle": "", "consts": [], "goal": [],
             "author": "", "date": "", "repo": "", "copy": ""}
    for it in items:
        if it["k"] == "t":
            cell = it["rows"][0][0]
            lines = [l.strip() for l in cell.split("\n") if l.strip()]
            if any(l.startswith("b =") or re.search(r"θ_b\s*=", l) for l in lines):
                cover["consts"] = lines
            elif any(l.startswith("RESEARCH COL") or l.startswith("RESEARCH") for l in lines):
                cover["series"] = lines[0] if lines else ""
                cover["title"] = lines[1] if len(lines) > 1 else ""
                cover["subtitle"] = lines[2] if len(lines) > 2 else ""
            else:
                cover["goal"] = lines
        elif it["k"] == "p" and it["text"].strip():
            t = it["text"].strip()
            if t.startswith("Isaev") or t.startswith("Исаев"):
                cover["author"] = t
            elif "research_col_smar /" in t:
                cover["date"] = t
            elif t.startswith("Repository") or t.startswith("Репозиторий"):
                cover["repo"] = t
            elif t.startswith("©"):
                cover["copy"] = t
            elif not cover["author"]:
                cover["author"] = t
    return cover


def build_cover(doc, cover, ed, sizes, media):
    banner = os.path.join(media, "banner.png")
    C = WD_ALIGN_PARAGRAPH.CENTER

    par = doc.add_paragraph(); par.alignment = C
    p_borders(par, bottom=(6, GOLD))
    par.paragraph_format.space_after = Pt(10)

    par = doc.add_paragraph(); par.alignment = C
    styled_run(par, cover["series"], font=SANS, size=9.5, color="9FB6D9", caps=True, spacing=30)
    par.paragraph_format.space_after = Pt(12)

    if os.path.exists(banner):
        doc.add_picture(banner, width=Inches(6.42))
        doc.paragraphs[-1].alignment = C
        doc.paragraphs[-1].paragraph_format.space_after = Pt(14)

    par = doc.add_paragraph(); par.alignment = C
    styled_run(par, cover["title"], font=SANS, size=24, bold=True, color=NAVY)
    par.paragraph_format.space_after = Pt(6)

    par = doc.add_paragraph(); par.alignment = C
    styled_run(par, cover["subtitle"], font=SERIF, size=12, italic=True, color=GRAY)
    par.paragraph_format.space_after = Pt(16)

    for line in cover["consts"][:2]:
        par = doc.add_paragraph(); par.alignment = C
        styled_run(par, line, font=SANS, size=12.5, bold=True, color=NAVY)
        p_shade(par, BLUE_FILL)
        p_borders(par, left=(8, BORDER_BLUE), top=(8, BORDER_BLUE),
                  right=(8, BORDER_BLUE), bottom=(8, BORDER_BLUE))
        par.paragraph_format.space_after = Pt(0)
        par.paragraph_format.left_indent = Cm(1.6)
        par.paragraph_format.right_indent = Cm(1.6)
    doc.add_paragraph()

    if cover["goal"]:
        par = doc.add_paragraph(); par.alignment = C
        styled_run(par, cover["goal"][0], font=SANS, size=9, bold=True,
                   color=GOLD_DARK, spacing=24)
        par.paragraph_format.space_after = Pt(4)
        par = doc.add_paragraph()
        styled_run(par, " ".join(cover["goal"][1:]), font=SERIF, size=9.5, italic=True,
                   color="404040")
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_shade(par, AMBER_FILL)
        p_borders(par, left=(18, GOLD_DARK))
        par.paragraph_format.left_indent = Cm(0.5)
        par.paragraph_format.right_indent = Cm(0.5)
        par.paragraph_format.space_after = Pt(10)

    par = doc.add_paragraph(); par.alignment = C
    styled_run(par, cover["author"], font=SANS, size=11, bold=True, color=NAVY)
    par.paragraph_format.space_before = Pt(30)
    par.paragraph_format.space_after = Pt(4)

    for key in ("date", "repo"):
        if cover[key]:
            par = doc.add_paragraph(); par.alignment = C
            styled_run(par, cover[key], font=SANS, size=9, color=GRAY)
            par.paragraph_format.space_after = Pt(2)

    if cover["copy"]:
        par = doc.add_paragraph(); par.alignment = C
        styled_run(par, cover["copy"], font=SANS, size=8, color=GRAY_LIGHT)
        par.paragraph_format.space_before = Pt(46)


# ---------------------------------------------------------------- blocks
def is_caps_label(line):
    letters = [c for c in line if c.isalpha()]
    return len(line) >= 10 and letters and all(c.isupper() for c in letters)


def add_block(doc, item, ed):
    """1x1 tables: section openers (PART/INTRODUCTION banner + text) and
    statement cards (light-blue ground, navy left bar). Callouts and regular
    tables return False and are rendered by add_table."""
    if len(item["rows"]) != 1 or len(item["rows"][0]) != 1:
        return False
    cell = item["rows"][0][0]
    lines = [l.strip() for l in cell.split("\n") if l.strip()]
    if not lines:
        return False
    first = lines[0]

    if RE_PART.match(first) or RE_MAJOR.match(first):
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        styled_run(par, first, font=SANS, size=15, bold=True, color="FFFFFF", spacing=16)
        p_shade(par, NAVY)
        p_borders(par, top=(10, GOLD), bottom=(10, GOLD))
        par.paragraph_format.space_before = Pt(4)
        par.paragraph_format.space_after = Pt(16)
        for line in lines[1:]:
            p = doc.add_paragraph()
            styled_run(p, line, font=SERIF, size=10.5, color=INK)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_after = Pt(8)
        return True

    if RE_CALLOUT.match(first):
        return False

    for li, line in enumerate(lines):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(0.5)
        p.paragraph_format.right_indent = Cm(0.5)
        p.paragraph_format.space_before = Pt(10 if li == 0 else 0)
        p.paragraph_format.space_after = Pt(8 if li == len(lines) - 1 else 2)
        if is_caps_label(line):
            styled_run(p, line, font=SANS, size=9.5, bold=True, color=NAVY, spacing=16)
        else:
            styled_run(p, line, font=SERIF, size=10, color=INK)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p_shade(p, BLUE_FILL)
        p_borders(p, left=(12, NAVY))
    return True


# ---------------------------------------------------------------- tables
def add_table(doc, item, ed):
    rows = item["rows"]
    if not rows:
        return
    nmax = max(len(r) for r in rows)
    callout = len(rows) == 1 and RE_CALLOUT.match(rows[0][0].strip().split("\n")[0])

    table = doc.add_table(rows=len(rows), cols=nmax)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    table_frame(table)

    for ri, row in enumerate(rows):
        header = (ri == 0) and not callout
        for ci in range(nmax):
            cell = table.rows[ri].cells[ci]
            text = row[ci] if ci < len(row) else ""
            lines = text.split("\n")
            cell.text = ""
            first = True
            for li, line in enumerate(lines):
                p = cell.paragraphs[0] if first else cell.add_paragraph()
                first = False
                p.paragraph_format.space_after = Pt(1)
                p.paragraph_format.space_before = Pt(0)
                if callout:
                    if li == 0 and RE_CALLOUT.match(line):
                        styled_run(p, line, font=SANS, size=9.5, bold=True, color=NAVY)
                    else:
                        styled_run(p, line, font=SERIF, size=9, color=INK)
                elif header:
                    styled_run(p, line, font=SANS, size=9, bold=True, color="FFFFFF")
                else:
                    styled_run(p, line, font=SERIF, size=9, color=INK)
            if callout:
                shade_cell(cell, AMBER_FILL)
                vcenter(cell)
            elif header:
                shade_cell(cell, NAVY)
                vcenter(cell)
            else:
                shade_cell(cell, BLUE_FILL if ri % 2 == 0 else "FFFFFF")
    if callout:
        tblPr = table._tbl.tblPr
        for b in tblPr.findall(qn("w:tblBorders")):
            tblPr.remove(b)
        borders = OxmlElement("w:tblBorders")
        for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
            borders.append(_el("w:" + side, val="single", sz="8", space="0", color=GOLD_DARK))
        tblPr.append(borders)
    elif len(rows) > 6:
        repeat_header(table.rows[0])


# ---------------------------------------------------------------- document
def cover_title(items):
    for it in items[:12]:
        if it["k"] == "t":
            lines = it["rows"][0][0].split("\n")
            if len(lines) > 1:
                return lines[1].strip()
    return "The Bridge over b"


def build(ed):
    items = json.load(open(os.path.join(MONO, "content", f"content_{ed}.json"), encoding="utf-8"))
    sizes = json.load(open(os.path.join(MONO, "content", f"img_sizes_{ed}.json"), encoding="utf-8"))
    media = os.path.join(MONO, "media")
    S = STR[ed]

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Emu(7560310)
    sec.page_height = Emu(10692130)
    sec.left_margin = Emu(720090)
    sec.right_margin = Emu(720090)
    sec.top_margin = Emu(647700)
    sec.bottom_margin = Emu(647700)
    sec.different_first_page_header_footer = True

    st = doc.styles["Normal"]
    st.font.name = SERIF
    st.font.size = Pt(10.5)
    st.paragraph_format.space_before = Pt(0)
    st.paragraph_format.space_after = Pt(8)
    st.paragraph_format.line_spacing = 1.3
    st.paragraph_format.widow_control = True

    hp = sec.header.paragraphs[0]
    r = hp.add_run(S["series_hdr"])
    r.font.name = SANS; r.font.size = Pt(8.5)
    r.font.color.rgb = RGBColor.from_string(NAVY)
    small_caps(r); char_spacing(r, 10)
    p_borders(hp, bottom=(4, GOLD))

    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    page_field(fp, [("lit", "\u2014 "), ("fld", ""), ("lit", " \u2014")])

    cp = doc.core_properties
    cp.title = cover_title(items)
    cp.author = "Isaev Iskhak Khamzatovich (wild8highlander)"
    cp.subject = "research_col_smar / research_b_bridge"
    cp.keywords = "turbulence, Kolmogorov constant, Smagorinsky, Beltrami, geometry"

    # --- split regions: cover | toc | body ---
    pbs = [i for i, it in enumerate(items) if it["k"] == "p" and it.get("pb")]
    cover_end = pbs[0] if pbs else 0
    toc_end = pbs[1] if len(pbs) > 1 else cover_end

    build_cover(doc, parse_cover(items[:cover_end]), ed, sizes, media)

    pending_break = True  # TOC starts on a fresh page after the cover

    def flush_break(par=None):
        nonlocal pending_break
        if pending_break:
            if par is not None:
                par.paragraph_format.page_break_before = True
            pending_break = False
            return True
        return False

    def spacer_before_table():
        nonlocal pending_break
        if pending_break:
            sp = doc.add_paragraph()
            sp.paragraph_format.page_break_before = True
            sp.paragraph_format.space_after = Pt(0)
            rr = sp.add_run(""); rr.font.size = Pt(2)
            pending_break = False

    # ---- TOC region: items between the cover break and the next break ----
    toc_title_seen = False
    for it in items[cover_end + 1:toc_end]:
        if it["k"] == "t":
            spacer_before_table()
            add_table(doc, it, ed)
            continue
        t = it["text"].strip()
        if not t:
            continue
        par = doc.add_paragraph()
        flush_break(par)
        if not toc_title_seen:
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            styled_run(par, t, font=SANS, size=20, bold=True, color=NAVY)
            p_borders(par, bottom=(6, GOLD))
            par.paragraph_format.space_after = Pt(14)
            toc_title_seen = True
            continue
        if RE_TOC_PART.match(t):
            styled_run(par, t, font=SANS, size=10.5, bold=True, color=NAVY)
            par.paragraph_format.space_before = Pt(8)
        elif RE_CHAPTER.match(t):
            par.paragraph_format.left_indent = Cm(0.45)
            styled_run(par, t, font=SERIF, size=10, color=INK)
        elif RE_APPENDIX.match(t):
            par.paragraph_format.left_indent = Cm(0.45)
            styled_run(par, t, font=SANS, size=10, bold=True, color=ACCENT)
        elif re.match(r"^[A-H]\d", t):
            par.paragraph_format.left_indent = Cm(0.9)
            styled_run(par, t, font=SERIF, size=10, color=INK)
        else:
            styled_run(par, t, font=SERIF, size=10, color=INK)

    biblio_zone = False
    # ---- body ----
    pending_break = True  # the page break that closed the TOC
    for it in items[toc_end + 1:]:
        if it["k"] == "t":
            spacer_before_table()
            if not add_block(doc, it, ed):
                add_table(doc, it, ed)
                sp = doc.add_paragraph()
                sp.paragraph_format.space_after = Pt(2)
                sp.paragraph_format.space_before = Pt(0)
                rr = sp.add_run(""); rr.font.size = Pt(5)
            continue

        text = it["text"]
        has_img = bool(it.get("img"))
        empty = not text.strip() and not has_img

        if empty:
            if it.get("pb"):
                pending_break = True
                continue
            sp = doc.add_paragraph()
            rr = sp.add_run(""); rr.font.size = Pt(6)
            sp.paragraph_format.space_after = Pt(2)
            continue

        t = text.strip()

        # ---- body ----
        if has_img:
            par = doc.add_paragraph()
            flush_break(par)
            name = it["img"].split("/")[-1]
            path = os.path.join(media, name)
            w, h = sizes.get(name, (6.4, 3.0))
            try:
                doc.add_picture(path, width=Inches(min(w, 6.42)))
                pic_p = doc.paragraphs[-1]
                pic_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pic_p.paragraph_format.keep_with_next = True
                pic_p.paragraph_format.space_before = Pt(8)
                if t:
                    cap = doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for r_ in it["runs"]:
                        if r_["t"].strip():
                            styled_run(cap, r_["t"], font=SERIF, size=9, italic=True, color=GRAY)
                    cap.paragraph_format.space_after = Pt(12)
            except Exception:
                styled_run(par, t or f"[figure {name} missing]", font=SERIF, size=9,
                           italic=True, color=GRAY)
            continue

        par = doc.add_paragraph()
        flush_break(par)
        al = ALIGN.get(it.get("align") or "None")

        if RE_PART.match(t) or RE_MAJOR.match(t):
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            styled_run(par, t, font=SANS, size=15, bold=True, color="FFFFFF", spacing=16)
            p_shade(par, NAVY)
            p_borders(par, top=(10, GOLD), bottom=(10, GOLD))
            par.paragraph_format.space_before = Pt(4)
            par.paragraph_format.space_after = Pt(16)
            continue
        if RE_CHAPTER.match(t):
            styled_run(par, t, font=SANS, size=15, bold=True, color=NAVY)
            p_borders(par, bottom=(6, BORDER_BLUE))
            par.paragraph_format.space_before = Pt(18)
            par.paragraph_format.space_after = Pt(10)
            par.paragraph_format.keep_with_next = True
            continue
        if RE_SUBHEAD.match(t):
            styled_run(par, t, font=SANS, size=12.5, bold=True, color=ACCENT)
            par.paragraph_format.space_before = Pt(12)
            par.paragraph_format.space_after = Pt(6)
            par.paragraph_format.keep_with_next = True
            continue
        if RE_APPENDIX.match(t) and ("Literature" in t or "Литератур" in t):
            biblio_zone = True
        elif RE_APPENDIX.match(t):
            biblio_zone = False
        if RE_APPENDIX.match(t) and not RE_TBL_CAP.match(t):
            styled_run(par, t, font=SANS, size=13, bold=True, color=NAVY)
            p_borders(par, bottom=(6, BORDER_BLUE))
            par.paragraph_format.space_before = Pt(16)
            par.paragraph_format.space_after = Pt(8)
            par.paragraph_format.keep_with_next = True
            continue
        if RE_TBL_CAP.match(t):
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            styled_run(par, t, font=SANS, size=10, bold=True, color=NAVY)
            par.paragraph_format.space_before = Pt(10)
            par.paragraph_format.space_after = Pt(5)
            par.paragraph_format.keep_with_next = True
            continue
        if RE_FIG_CAP.match(t):
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            styled_run(par, t, font=SERIF, size=9, italic=True, color=GRAY)
            par.paragraph_format.space_after = Pt(12)
            continue

        if biblio_zone and len(t) > 40:
            par.paragraph_format.left_indent = Cm(0.6)
            par.paragraph_format.first_line_indent = Cm(-0.6)
            par.paragraph_format.space_after = Pt(4)

        runs = it.get("runs") or [{"t": text, "b": False, "i": False}]
        for r_ in runs:
            if not r_["t"]:
                continue
            styled_run(par, r_["t"], font=SERIF, size=10.5,
                       bold=bool(r_.get("b")), italic=bool(r_.get("i")), color=INK)
        if al is not None:
            par.alignment = al
        else:
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    out_dir = os.path.join(MONO, f"B-BRIDGE_monograph_{ed}")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f"B-BRIDGE_monograph_{ed}.docx")
    doc.save(out)
    print("DOCX written:", out)
    return out


def to_pdf(docx_path):
    subprocess.run(
        ["soffice", "--headless", "--convert-to", "pdf", "--outdir",
         os.path.dirname(docx_path), docx_path],
        check=True, capture_output=True, timeout=900)
    pdf = docx_path[:-5] + ".pdf"
    if not os.path.exists(pdf):
        raise RuntimeError("PDF not produced for " + docx_path)
    print("PDF written:", pdf)
    return pdf


def main():
    eds = sys.argv[1:] or ["all"]
    if eds == ["all"]:
        eds = ["EN", "RU"]
    for ed in eds:
        out = build(ed)
        to_pdf(out)


if __name__ == "__main__":
    main()
