#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the B-BRIDGE book PDFs (EN + RU) from content JSON — «Old Bridge» edition.

Usage (from the research_b_bridge root):
    python3 monograph/generators/generate_book.py EN     # one edition
    python3 monograph/generators/generate_book.py RU
    python3 monograph/generators/generate_book.py all    # EN + RU

The book inherits the painted cover's palette (extracted by quantizing the
cover art): dark umber grounds, bronze-gold lines, warm cream paper — the
look of an old scientific folio with a bridge embossed in bronze.

Numbering scheme: cover = hidden page 1, contents = roman (i), body = arabic
reset to 1; part spreads count but show no folio.

Design system — «Old Bridge», from the user's painted covers:
  * UMBRA  #2C251F page grounds, BRONZE #B29865 ornaments, COPPER #8B704C
    secondary lines, CREAM #F4EDDE paper tint, INK #2A2118 body text
  * every body page carries a double rule frame with corner ornaments;
    the running band is a filled umbra plaque with a bronze keyline and a
    linear meander pattern; the folio sits in a bronze rosette
  * part openers: full-bleed umbra spread with a double bronze frame, the
    engraved-bridge vignette (arc + hangers + deck) drawn in bronze, and
    the part subtitle in cream italic
  * tables: bronze double frame, umbra header band with cream bold text,
    warm zebra; captions keep their plates
  * callouts («ESTABLISHED IN …»): amber-cream plate with a copper double
    border, the tag in the umbra label style
  * statement plates: cream cards with a copper double left bar
  * chapter openings: heading over a fleuron divider; appendices «Appendix X.»
    enter the contents and outline; the literature appendix is typeset as a
    real bibliography with hanging indents
  * figures: framed with a thin copper rule and corner ticks
  * contents: clickable TOC with dot leaders; parts/chapters/appendices
    level 0, subheads in the PDF outline only
  * every X_y token (κ_S, C_s, θ_b, Re_λ …) is typeset with <sub>y</sub>;
    glyphs missing from LiberationSerif fall back to FreeSerif
  * colophon page closes the book (series, edition, license, repository)

Sources:
    monograph/content/content_<ED>.json, img_sizes_<ED>.json, media/
    monograph/covers/B-BRIDGE_cover_<ED>_book.jpg — the user's painted cover
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
MONO = os.path.join(ROOT, "monograph")

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.pdfmetrics import registerFontFamily, stringWidth
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable,
                                Frame, Image, KeepTogether, NextPageTemplate,
                                PageBreak, PageTemplate, Paragraph, Spacer,
                                Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

FONT_DIR = "/usr/share/fonts/truetype"

pdfmetrics.registerFont(TTFont("LiberationSerif", f"{FONT_DIR}/liberation/LiberationSerif-Regular.ttf"))
pdfmetrics.registerFont(TTFont("LiberationSerif-Bold", f"{FONT_DIR}/liberation/LiberationSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("LiberationSerif-Italic", f"{FONT_DIR}/liberation/LiberationSerif-Italic.ttf"))
pdfmetrics.registerFont(TTFont("LiberationSerif-BoldItalic", f"{FONT_DIR}/liberation/LiberationSerif-BoldItalic.ttf"))
pdfmetrics.registerFont(TTFont("LiberationSans", f"{FONT_DIR}/liberation/LiberationSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("LiberationSans-Bold", f"{FONT_DIR}/liberation/LiberationSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("FreeSerif", f"{FONT_DIR}/freefont/FreeSerif.ttf"))
pdfmetrics.registerFont(TTFont("FreeSerif-Bold", f"{FONT_DIR}/freefont/FreeSerifBold.ttf"))
pdfmetrics.registerFont(TTFont("FreeSerif-Italic", f"{FONT_DIR}/freefont/FreeSerifItalic.ttf"))
registerFontFamily("LiberationSerif", normal="LiberationSerif", bold="LiberationSerif-Bold",
                   italic="LiberationSerif-Italic", boldItalic="LiberationSerif-BoldItalic")
registerFontFamily("LiberationSans", normal="LiberationSans", bold="LiberationSans-Bold")
registerFontFamily("FreeSerif", normal="FreeSerif", bold="FreeSerif-Bold",
                   italic="FreeSerif-Italic", boldItalic="FreeSerif-Bold")

# glyphs absent from LiberationSerif -> rendered via FreeSerif inside <font> tags
FALLBACK_CHARS = {chr(cp) for cp in
                  (0x2070, 0x207B, 0x207D, 0x207E, 0x21A6, 0x2207, 0x2208,
                   0x221D, 0x2225, 0x2272, 0x2273, 0x22A5, 0x27E8, 0x27E9,
                   0x27F9, 0x1D4AF, 0x1D4DB)}

# ━━ «Old Bridge» palette — quantized from the painted covers ━━
UMBRA = colors.HexColor("#2C251F")        # M tier — dark grounds, header bands
UMBRA_DEEP = colors.HexColor("#1A1512")
BRONZE = colors.HexColor("#B29865")       # XS — ornaments, keylines, rules
BRONZE_LIGHT = colors.HexColor("#CBB68A")
COPPER = colors.HexColor("#8B704C")       # S tier — secondary lines
COPPER_DARK = colors.HexColor("#6A5944")
CREAM = colors.HexColor("#F4EDDE")        # L tier — paper tint, zebra
CREAM_DARK = colors.HexColor("#EDE2CB")
AMBER_FILL = colors.HexColor("#F6EBD2")   # callout ground
INK = colors.HexColor("#2A2118")
TEXT_MUTED = colors.HexColor("#6B5D49")
PAPER = colors.HexColor("#FBF6EA")

PAGE_W, PAGE_H = A4
MARGIN = 2.2 * cm
TEXT_W = PAGE_W - 2 * MARGIN
AVAIL_H = PAGE_H - 2 * MARGIN
ROMAN = {2: "i", 3: "ii", 4: "iii", 5: "iv", 6: "v"}
FRAME_IN = 0.55 * cm      # inner ornament frame inset
FLEURON = "\u2766"        # floral ornament glyph

RE_PART = re.compile(r"^(PART|ЧАСТЬ)\s+(\S+)")
RE_MAJOR = re.compile(r"^(INTRODUCTION|CONCLUSION|APPENDICES|EPILOGUE|ВВЕДЕНИЕ|ЗАКЛЮЧЕНИЕ|ПРИЛОЖЕНИЯ|ЭПИЛОГ)$")
RE_CHAPTER = re.compile(r"^(Chapter|Глава)\s+\d")
RE_SUBHEAD = re.compile(r"^\d+\.\d+\.")
RE_APPENDIX = re.compile(r"^(Appendix|Приложение)\s+[A-H]\.")
RE_TBL_CAP = re.compile(r"^(Table|Таблица)\s+\d+")
RE_FIG_CAP = re.compile(r"^(Fig\.|Рис\.)\s*\d+")
RE_CALLOUT = re.compile(r"^(ESTABLISHED IN|УСТАНОВЛЕНО В|УТВЕРЖДЕНО В)")
RE_TOK = re.compile(r"\b([A-Za-zΑ-Ωα-ω]+(?:_[A-Za-zΑ-Ωα-ω0-9]+)+)\b")

S = {
    "EN": {"series": "THE BRIDGE OVER b \u00b7 RESEARCH B-BRIDGE",
           "toc": "CONTENTS", "part": "PART", "colophon_title": "COLOPHON",
           "biblio_head": ("Scientific sources.", "Repository documents."),
           "colophon": ("THE BRIDGE OVER b — the book edition. Set in Liberation "
                        "Serif and FreeSerif; composed with ReportLab on the "
                        "pinned protocol environment. Edition of 2026-12-17, "
                        "generated from the research_b_bridge repository.")},
    "RU": {"series": "МОСТ ЧЕРЕЗ b \u00b7 RESEARCH B-BRIDGE",
           "toc": "ОГЛАВЛЕНИЕ", "part": "ЧАСТЬ", "colophon_title": "КОЛОФОН",
           "biblio_head": ("Научные источники.", "Документы репозитория."),
           "colophon": ("МОСТ ЧЕРЕЗ b — книжное издание. Набрано Liberation Serif "
                       "и FreeSerif; свёрстано в ReportLab на закреплённой "
                       "протокольной среде. Электронное издание от 17.12.2026, "
                       "сгенерировано из репозитория research_b_bridge.")},
}


def fmt(text):
    """XML-escape, convert X_y tokens to <sub>y</sub>, wrap glyphs missing from
    LiberationSerif in <font name="FreeSerif"> and protect em dashes from
    starting a line (non-breaking space before them)."""
    s = text.replace("&", "&").replace("<", "<").replace(">", ">")
    s = RE_TOK.sub(lambda m: m.group(1).replace("_", "<sub>", 1) + "</sub>", s)
    s = s.replace(" \u2014", "\u00a0\u2014").replace(" \u2013", "\u00a0\u2013")
    out = []
    for ch in s:
        if ch in FALLBACK_CHARS:
            out.append(f'<font name="FreeSerif">{ch}</font>')
        else:
            out.append(ch)
    return "".join(out)


def runs_markup(runs):
    parts = []
    for r in runs:
        t = fmt(r["t"])
        if r.get("b"):
            t = f"<b>{t}</b>"
        if r.get("i"):
            t = f"<i>{t}</i>"
        parts.append(t)
    return "".join(parts)


def plain_text(text):
    """TOC/outline label with subscript tokens flattened (C_s -> Cs)."""
    return RE_TOK.sub(lambda m: m.group(1).replace("_", "", 1), text)


# ---------------------------------------------------------------- styles
BODY = ParagraphStyle("Body", fontName="LiberationSerif", fontSize=10,
                      leading=14.8, alignment=TA_JUSTIFY, textColor=INK,
                      spaceAfter=7)
CHAPTER = ParagraphStyle("Chapter", fontName="LiberationSans-Bold", fontSize=14.5,
                         leading=19, textColor=UMBRA, spaceBefore=14, spaceAfter=6)
SUBHEAD = ParagraphStyle("Subhead", fontName="LiberationSans-Bold", fontSize=11.5,
                         leading=15, textColor=COPPER_DARK, spaceBefore=11,
                         spaceAfter=5)
APPENDIX = ParagraphStyle("Appendix", fontName="LiberationSans-Bold", fontSize=13,
                          leading=17, textColor=UMBRA, spaceBefore=13, spaceAfter=6)
TBL_CAP = ParagraphStyle("TblCap", fontName="LiberationSans-Bold", fontSize=9.5,
                         leading=13, alignment=TA_CENTER, textColor=UMBRA,
                         spaceBefore=10, spaceAfter=4)
FIG_CAP = ParagraphStyle("FigCap", fontName="LiberationSerif-Italic", fontSize=9,
                         leading=12.5, alignment=TA_CENTER, textColor=TEXT_MUTED,
                         spaceAfter=10)
TOC_TITLE = ParagraphStyle("TocTitle", fontName="LiberationSans-Bold",
                           fontSize=20, leading=26, alignment=TA_CENTER,
                           textColor=UMBRA, spaceAfter=14)
TOC_L0 = ParagraphStyle("TocL0", fontName="LiberationSans-Bold", fontSize=10.5,
                        leading=16, textColor=UMBRA, spaceBefore=5)
CELL = ParagraphStyle("Cell", fontName="LiberationSerif", fontSize=8,
                      leading=10.6, textColor=INK)
CELL_H = ParagraphStyle("CellH", fontName="LiberationSans-Bold", fontSize=8,
                        leading=10.6, alignment=TA_CENTER, textColor=CREAM)
CALL_TAG = ParagraphStyle("CallTag", fontName="LiberationSans-Bold", fontSize=9,
                          leading=12, textColor=UMBRA)
CALL_BODY = ParagraphStyle("CallBody", fontName="LiberationSerif", fontSize=9,
                           leading=12.5, textColor=INK)
PLATE_TAG = ParagraphStyle("PlateTag", fontName="LiberationSans-Bold", fontSize=8.5,
                           leading=11.5, textColor=UMBRA)
PLATE_BODY = ParagraphStyle("PlateBody", fontName="LiberationSerif", fontSize=9,
                            leading=12.5, textColor=INK)
BIBLIO = ParagraphStyle("Biblio", fontName="LiberationSerif", fontSize=9.3,
                        leading=13.5, textColor=INK, leftIndent=16,
                        firstLineIndent=-16, spaceAfter=6)
BIBLIO_HEAD = ParagraphStyle("BiblioHead", fontName="LiberationSans-Bold", fontSize=10,
                             leading=14, textColor=COPPER_DARK, spaceBefore=10,
                             spaceAfter=6)
COLOPHON = ParagraphStyle("Colophon", fontName="LiberationSerif", fontSize=9.5,
                          leading=14.5, alignment=TA_CENTER, textColor=INK)
COLOPHON_TITLE = ParagraphStyle("ColophonTitle", fontName="LiberationSans-Bold",
                                fontSize=16, leading=22, alignment=TA_CENTER,
                                textColor=UMBRA, spaceAfter=10)


def is_caps_label(line):
    letters = [c for c in line if c.isalpha()]
    return len(line) >= 10 and letters and all(c.isupper() for c in letters)


# ---------------------------------------------------------------- ornaments
def draw_corner(canvas, x, y, dx, dy, r=7):
    """Ornamental corner: two bronze strokes plus a diamond dot."""
    canvas.setStrokeColor(BRONZE)
    canvas.setLineWidth(1.1)
    canvas.line(x, y, x + dx * r, y)
    canvas.line(x, y, x, y + dy * r)
    canvas.setFillColor(BRONZE)
    mid = r * 0.62
    canvas.circle(x + dx * mid, y + dy * mid, 1.6, fill=1, stroke=0)


def draw_page_frame(canvas):
    """Warm paper tint + double rule frame with corner ornaments."""
    x0, y0 = MARGIN - FRAME_IN, MARGIN - FRAME_IN
    x1, y1 = PAGE_W - MARGIN + FRAME_IN, PAGE_H - MARGIN + FRAME_IN
    canvas.setFillColor(PAPER)
    canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    canvas.setStrokeColor(BRONZE)
    canvas.setLineWidth(1.3)
    canvas.rect(x0, y0, x1 - x0, y1 - y0)
    canvas.setStrokeColor(COPPER)
    canvas.setLineWidth(0.5)
    off = 3.2
    canvas.rect(x0 + off, y0 + off, x1 - x0 - 2 * off, y1 - y0 - 2 * off)
    draw_corner(canvas, x0, y0, 1, 1)
    draw_corner(canvas, x1, y0, -1, 1)
    draw_corner(canvas, x0, y1, 1, -1)
    draw_corner(canvas, x1, y1, -1, -1)


def draw_meander(canvas, x, y, width, seg=4, color=BRONZE_LIGHT):
    """Linear meander (Greek key) inside the running band."""
    canvas.setStrokeColor(color)
    canvas.setLineWidth(0.5)
    h = seg / 2
    n = int(width / (seg * 2))
    cx = x
    for _ in range(n):
        canvas.rect(cx, y, seg, h, fill=0, stroke=1)
        canvas.line(cx + seg, y, cx + seg, y + h)
        cx += seg * 2


def draw_fleuron(canvas, cx, cy, color=BRONZE, size=7):
    """Fleuron divider: line — ornament — line."""
    half = 46
    canvas.setStrokeColor(color)
    canvas.setLineWidth(0.7)
    canvas.line(cx - half, cy, cx - 12, cy)
    canvas.line(cx + 12, cy, cx + half, cy)
    canvas.setFillColor(color)
    canvas.circle(cx - 6, cy, 0.9, fill=1, stroke=0)
    canvas.circle(cx + 6, cy, 0.9, fill=1, stroke=0)
    canvas.setFont("FreeSerif", size)
    canvas.drawCentredString(cx, cy - size * 0.62, FLEURON)


def draw_bridge_vignette(canvas, cx, cy, scale=1.0, color=BRONZE):
    """Engraved bridge vignette: deck, arc, hangers, pylons, water strokes."""
    w = 66 * scale
    h = 26 * scale
    canvas.saveState()
    canvas.setStrokeColor(color)
    canvas.setLineWidth(1.4)
    canvas.line(cx - w, cy, cx + w, cy)                       # deck
    canvas.setLineWidth(1.1)
    canvas.bezier(cx - w, cy, cx - w * 0.5, cy + h,           # arc
                  cx + w * 0.5, cy + h, cx + w, cy)
    canvas.setLineWidth(0.6)
    for k in (-3, -2, -1, 1, 2, 3):                          # hangers
        xk = cx + w * k / 4.0
        t = (k / 4.0) ** 2
        ytop = cy + h * (1 - t) * 0.92
        canvas.line(xk, ytop, xk, cy)
    canvas.setLineWidth(1.6)
    canvas.line(cx - w, cy - 6 * scale, cx - w, cy + 8 * scale)   # pylons
    canvas.line(cx + w, cy - 6 * scale, cx + w, cy + 8 * scale)
    canvas.setLineWidth(0.55)
    for i, k in enumerate((-2, 0, 2)):                       # water strokes
        yw = cy - 8 * scale - i * 3
        canvas.line(cx + k * 8 * scale - 7, yw, cx + k * 8 * scale + 7, yw)
    canvas.restoreState()


def draw_folio_rosette(canvas, num):
    """Folio in a bronze rosette at the bottom center."""
    cx, cy = PAGE_W / 2, MARGIN - 26
    canvas.setFillColor(CREAM)
    canvas.setStrokeColor(BRONZE)
    canvas.setLineWidth(0.9)
    canvas.circle(cx, cy, 9.6, fill=1, stroke=1)
    canvas.setStrokeColor(COPPER)
    canvas.setLineWidth(0.5)
    canvas.circle(cx, cy, 7.4, fill=0, stroke=1)
    canvas.setFillColor(UMBRA)
    canvas.setFont("LiberationSerif", 8.6)
    canvas.drawCentredString(cx, cy - 3, str(num))


def draw_running_band(canvas, series):
    """Filled umbra band with the series line, bronze keyline and meander."""
    y = PAGE_H - MARGIN + 6
    h = 16
    canvas.setFillColor(UMBRA)
    canvas.setStrokeColor(BRONZE)
    canvas.setLineWidth(0.8)
    canvas.roundRect(MARGIN - FRAME_IN, y, TEXT_W + 2 * FRAME_IN, h, 3,
                     fill=1, stroke=1)
    canvas.setFillColor(BRONZE_LIGHT)
    canvas.setFont("LiberationSans", 7.4)
    canvas.drawString(MARGIN + 4, y + 5.2, series)
    draw_meander(canvas, PAGE_W - MARGIN - FRAME_IN - 84, y + 5, 78)


# ---------------------------------------------------------------- painters
class ChapterBadge(Flowable):
    """Bronze chapter medallion («button») above the chapter heading: a
    double-stroked pill carrying the chapter number in umbra."""
    def __init__(self, number, space_before=12, space_after=7):
        super().__init__()
        self.number = number
        self.sb = space_before
        self.sa = space_after

    def wrap(self, aw, ah):
        self.aw = aw
        w = stringWidth(self.number, "LiberationSans-Bold", 9.5) + 30
        self.bw = w
        self.bh = 17
        return aw, self.sb + self.bh + self.sa

    def draw(self):
        cx = self.aw / 2
        y = self.sb
        c = self.canv
        c.setFillColor(CREAM)
        c.setStrokeColor(COPPER)
        c.setLineWidth(1.2)
        c.roundRect(cx - self.bw / 2, y, self.bw, self.bh, self.bh / 2,
                    fill=1, stroke=1)
        c.setStrokeColor(BRONZE)
        c.setLineWidth(0.5)
        c.roundRect(cx - self.bw / 2 + 2, y + 2, self.bw - 4, self.bh - 4,
                    (self.bh - 4) / 2, fill=0, stroke=1)
        c.setFillColor(UMBRA)
        c.setFont("LiberationSans-Bold", 9.5)
        c.drawCentredString(cx, y + 4.6, self.number)


def make_toc_painter(series):
    def painter(canvas, doc):
        canvas.saveState()
        draw_page_frame(canvas)
        draw_running_band(canvas, series)
        draw_fleuron(canvas, PAGE_W / 2, MARGIN - 26)
        canvas.restoreState()
    return painter


def make_body_painter(series):
    def painter(canvas, doc):
        canvas.saveState()
        draw_page_frame(canvas)
        draw_running_band(canvas, series)
        draw_folio_rosette(canvas, doc.page - getattr(doc, "_body_start", 3) + 1)
        canvas.restoreState()
    return painter


def make_cover_painter(path):
    def painter(canvas, doc):
        canvas.saveState()
        canvas.drawImage(path, 0, 0, PAGE_W, PAGE_H)
        canvas.restoreState()
    return painter


def make_spread_painter(title, subtitle, anchor=None):
    def painter(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(UMBRA)
        canvas.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
        canvas.setFillColor(UMBRA_DEEP)
        canvas.rect(0, PAGE_H * 0.28, PAGE_W, PAGE_H * 0.50, fill=1, stroke=0)
        # double bronze frame
        canvas.setStrokeColor(BRONZE)
        canvas.setLineWidth(1.6)
        canvas.rect(MARGIN, MARGIN, TEXT_W, AVAIL_H)
        canvas.setLineWidth(0.6)
        off = 5
        canvas.rect(MARGIN + off, MARGIN + off, TEXT_W - 2 * off, AVAIL_H - 2 * off)
        draw_corner(canvas, MARGIN, MARGIN, 1, 1)
        draw_corner(canvas, PAGE_W - MARGIN, MARGIN, -1, 1)
        draw_corner(canvas, MARGIN, PAGE_H - MARGIN, 1, -1)
        draw_corner(canvas, PAGE_W - MARGIN, PAGE_H - MARGIN, -1, -1)
        # title block
        draw_fleuron(canvas, PAGE_W / 2, PAGE_H * 0.735, color=BRONZE_LIGHT)
        canvas.setFillColor(CREAM)
        canvas.setFont("LiberationSans-Bold", 17)
        canvas.drawCentredString(PAGE_W / 2, PAGE_H * 0.60, title)
        canvas.setFillColor(BRONZE_LIGHT)
        canvas.setFont("LiberationSerif-Italic", 10)
        for i, ln in enumerate(simpleSplit(subtitle, "LiberationSerif-Italic",
                                            10, TEXT_W - 3 * cm)[:3]):
            canvas.drawCentredString(PAGE_W / 2, PAGE_H * 0.60 - 26 - 15 * i, ln)
        # engraved bridge vignette
        draw_bridge_vignette(canvas, PAGE_W / 2, PAGE_H * 0.30, scale=1.15)
        draw_fleuron(canvas, PAGE_W / 2, PAGE_H * 0.16, color=BRONZE_LIGHT)
        canvas.setFillColor(BRONZE)
        canvas.setFont("LiberationSans", 8)
        canvas.drawCentredString(PAGE_W / 2, PAGE_H * 0.115, "RESEARCH B-BRIDGE")
        if anchor:
            canvas.bookmarkPage(anchor)
        canvas.restoreState()
    return painter


def make_colophon_painter(series):
    def painter(canvas, doc):
        canvas.saveState()
        draw_page_frame(canvas)
        draw_bridge_vignette(canvas, PAGE_W / 2, PAGE_H * 0.30, scale=1.3)
        draw_fleuron(canvas, PAGE_W / 2, PAGE_H * 0.22, color=BRONZE)
        canvas.restoreState()
    return painter


# ---------------------------------------------------------------- flowables
class BodyStartMarker(Spacer):
    """Records the first physical body page, so the arabic folio =
    doc.page - doc._body_start + 1 regardless of contents length."""
    def __init__(self):
        super().__init__(1, 0.01)

    def draw(self):
        self.canv._doctemplate._body_start = self.canv.getPageNumber()


class FleuronDivider(Flowable):
    """Horizontal fleuron divider between heading and body text."""
    def __init__(self, space_before=2, space_after=9):
        super().__init__()
        self.sb = space_before
        self.sa = space_after

    def wrap(self, aw, ah):
        return aw, self.sb + 12 + self.sa

    def draw(self):
        draw_fleuron(self.canv, self.width / 2, self.sb, color=COPPER)


class PartEntry(Spacer):
    """Zero-size flowable notifying the TOC + outline for a part spread."""
    def __init__(self, level, text, key):
        super().__init__(1, 0.01)
        self._e = (level, text, key)

    def draw(self):
        d = self.canv._doctemplate
        d.notify("TOCEntry", (self._e[0], self._e[1],
                              d.page - d._body_start + 1, self._e[2]))
        d.canv.addOutlineEntry(self._e[1], self._e[2], 0, False)


class BookDoc(BaseDocTemplate):
    def afterFlowable(self, flowable):
        if hasattr(flowable, "bookmark_name"):
            self.notify("TOCEntry", (flowable.bookmark_level,
                                     flowable.bookmark_text,
                                     self.page - getattr(self, "_body_start", 2) + 1,
                                     flowable.bookmark_key))
        if hasattr(flowable, "outline_entry"):
            level, text, key = flowable.outline_entry
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level, False)


def heading(text, style, level, toc=True, outline=True):
    key = "h_" + hashlib.md5((text + str(level)).encode()).hexdigest()[:10]
    p = Paragraph(f'<a name="{key}"/>{fmt(text)}', style)
    plain = plain_text(text)
    if toc:
        p.bookmark_name = key
        p.bookmark_level = level
        p.bookmark_text = plain
        p.bookmark_key = key
    if outline:
        p.outline_entry = (level, plain, key)
    return p


# ---------------------------------------------------------------- tables
def col_widths_for(rows, nmax):
    weights = [30.0] * nmax
    for row in rows:
        for ci in range(min(nmax, len(row))):
            for ln in str(row[ci]).split("\n"):
                w = stringWidth(ln[:80], "LiberationSerif", 8) + 10
                weights[ci] = max(weights[ci], min(w, TEXT_W * 0.75))
    total = sum(weights)
    if total <= TEXT_W:
        extra = TEXT_W - total
        return [w + extra * (w / total) for w in weights]
    return [TEXT_W * (w / total) for w in weights]


def make_table(item):
    rows = item["rows"]
    nmax = max(len(r) for r in rows)
    callout = len(rows) == 1 and RE_CALLOUT.match(rows[0][0].strip().split("\n")[0])
    col_w = col_widths_for(rows, nmax)
    data = []
    for ri, row in enumerate(rows):
        cells = []
        for ci in range(nmax):
            txt = row[ci] if ci < len(row) else ""
            paras = []
            for li, ln in enumerate(txt.split("\n")):
                if callout:
                    st = CALL_TAG if (li == 0 and RE_CALLOUT.match(ln.strip())) else CALL_BODY
                else:
                    st = CELL_H if ri == 0 else CELL
                paras.append(Paragraph(fmt(ln), st))
            cells.append(paras)
        data.append(cells)
    t = Table(data, colWidths=col_w, repeatRows=0 if callout else 1, hAlign="CENTER")
    if callout:
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), AMBER_FILL),
            ("BOX", (0, 0), (-1, -1), 1.3, COPPER),
            ("BOX", (0, 0), (-1, -1), 0.5, BRONZE),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 12),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))
    else:
        zebra = [("BACKGROUND", (0, ri), (-1, ri),
                  CREAM_DARK if ri % 2 == 0 else colors.white)
                 for ri in range(1, len(rows))]
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), UMBRA),
            ("LINEBELOW", (0, 0), (-1, 0), 1, BRONZE),
            ("GRID", (0, 0), (-1, -1), 0.4, BRONZE_LIGHT),
            ("BOX", (0, 0), (-1, -1), 1.4, UMBRA),
            ("BOX", (0, 0), (-1, -1), 0.6, COPPER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ] + zebra))
    return t


def make_plate(item):
    """1x1 statement plates: cream card with a copper double left bar.
    Returns None for openers and callouts (handled elsewhere)."""
    cell = item["rows"][0][0]
    lines = [l.strip() for l in cell.split("\n") if l.strip()]
    if not lines or RE_PART.match(lines[0]) or RE_MAJOR.match(lines[0]) \
            or RE_CALLOUT.match(lines[0]):
        return None
    inner = []
    for ln in lines:
        inner.append(Paragraph(fmt(ln), PLATE_TAG if is_caps_label(ln) else PLATE_BODY))
    t = Table([[inner]], colWidths=[TEXT_W - 8])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CREAM),
        ("LINEBEFORE", (0, 0), (0, -1), 3.2, COPPER),
        ("LINEBEFORE", (0, 0), (0, -1), 1.0, UMBRA),
        ("LINEABOVE", (0, 0), (-1, 0), 0.5, BRONZE),
        ("LINEBELOW", (0, -1), (-1, -1), 0.5, BRONZE),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def make_callout_para(text):
    """A callout encountered as a plain paragraph (bibliography zone)."""
    lines = [l for l in text.split("\n") if l.strip()]
    inner = [Paragraph(fmt(lines[0]), CALL_TAG)]
    inner += [Paragraph(fmt(l), CALL_BODY) for l in lines[1:]]
    t = Table([[inner]], colWidths=[TEXT_W - 8])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), AMBER_FILL),
        ("BOX", (0, 0), (-1, -1), 1.3, COPPER),
        ("BOX", (0, 0), (-1, -1), 0.5, BRONZE),
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))
    return t


# ---------------------------------------------------------------- build
def build(ed):
    items = json.load(open(os.path.join(MONO, "content", f"content_{ed}.json"),
                           encoding="utf-8"))
    sizes = json.load(open(os.path.join(MONO, "content", f"img_sizes_{ed}.json"),
                           encoding="utf-8"))
    media = os.path.join(MONO, "media")
    STR = S[ed]

    out_dir = os.path.join(MONO, f"B-BRIDGE_book_{ed}")
    os.makedirs(out_dir, exist_ok=True)
    out_pdf = os.path.join(out_dir, f"B-BRIDGE_monograph_{ed}_book.pdf")

    cover_img = os.path.join(MONO, "covers", f"B-BRIDGE_cover_{ed}_book.jpg")
    title = "The Bridge over b"
    if items[0]["k"] == "t":
        lines0 = items[0]["rows"][0][0].split("\n")
        if len(lines0) > 1:
            title = lines0[1].strip()

    doc = BookDoc(out_pdf, pagesize=A4,
                  leftMargin=MARGIN, rightMargin=MARGIN,
                  topMargin=MARGIN, bottomMargin=MARGIN,
                  title=title, author="Isaev Iskhak Khamzatovich (wild8highlander)",
                  subject="research_col_smar / research_b_bridge", creator="Z.ai")
    frame = Frame(MARGIN, MARGIN, TEXT_W, AVAIL_H, id="main",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[frame], onPage=make_cover_painter(cover_img)),
        PageTemplate(id="toc", frames=[frame], onPage=make_toc_painter(STR["series"])),
        PageTemplate(id="body", frames=[frame], onPage=make_body_painter(STR["series"])),
    ])

    story = []

    # ---- page 1: the painted cover (counts, no folio) ----
    story.append(Spacer(1, 1))

    # ---- page 2: contents (roman i) ----
    story.append(NextPageTemplate("toc"))
    story.append(PageBreak())
    story.append(Paragraph(STR["toc"], TOC_TITLE))
    toc = TableOfContents()
    toc.levelStyles = [TOC_L0]
    toc.dotsMinLevel = 0
    story.append(toc)

    # ---- body (arabic from 1, dynamic offset recorded by the marker) ----
    story.append(NextPageTemplate("body"))
    story.append(PageBreak())
    story.append(BodyStartMarker())

    pbs = [i for i, it in enumerate(items) if it["k"] == "p" and it.get("pb")]
    cover_end = pbs[0]
    toc_end = pbs[1] if len(pbs) > 1 else cover_end

    n_spreads = 0
    biblio_zone = False
    body_story = []
    for it in items[toc_end + 1:]:
        if it["k"] == "t":
            rows = it["rows"]
            if len(rows) == 1 and len(rows[0]) == 1:
                cell = rows[0][0]
                lines = [l.strip() for l in cell.split("\n") if l.strip()]
                first = lines[0] if lines else ""
                if RE_PART.match(first) or RE_MAJOR.match(first):
                    m = RE_PART.match(first)
                    if m:
                        spread_title = f"{STR['part']} {m.group(2)}"
                        spread_sub = first[m.end():].strip(" .")
                    else:
                        spread_title = first
                        spread_sub = ""
                    if len(lines) > 1 and len(lines[1]) < 220:
                        if spread_sub:
                            spread_sub += ". " + lines[1]
                        else:
                            spread_sub = lines[1]
                        body_lines = lines[2:]
                    else:
                        body_lines = lines[1:]
                    part_key = "h_" + hashlib.md5(
                        (first + "spread").encode()).hexdigest()[:10]
                    spread = PageTemplate(
                        id=f"spread{n_spreads}",
                        frames=[Frame(MARGIN, MARGIN, TEXT_W, AVAIL_H, id="sp",
                                      leftPadding=0, rightPadding=0,
                                      topPadding=0, bottomPadding=0)],
                        onPage=make_spread_painter(spread_title, spread_sub,
                                                   anchor=part_key))
                    doc.addPageTemplates([spread])
                    body_story.append(NextPageTemplate(f"spread{n_spreads}"))
                    body_story.append(PageBreak())
                    body_story.append(Spacer(1, AVAIL_H - 2))
                    body_story.append(NextPageTemplate("body"))
                    n_spreads += 1
                    body_story.append(PartEntry(0, plain_text(first), part_key))
                    for ln in body_lines:
                        body_story.append(Paragraph(fmt(ln), BODY))
                    continue
                plate = make_plate(it)
                if plate is not None:
                    body_story.append(Spacer(1, 4))
                    body_story.append(plate)
                    body_story.append(Spacer(1, 6))
                    continue
            body_story.append(Spacer(1, 8))
            body_story.append(make_table(it))
            body_story.append(Spacer(1, 8))
            continue

        text = it["text"]
        t = text.strip()
        has_img = bool(it.get("img"))
        if it.get("pb"):
            body_story.append(PageBreak())

        if has_img:
            name = it["img"].split("/")[-1]
            path = os.path.join(media, name)
            w, h = sizes.get(name, (6.4, 3.0))
            img_w = min(w * 72, TEXT_W - 24)
            img = Image(path, width=img_w, height=img_w * h / w)
            if t:
                body_story.append(KeepTogether([img, Paragraph(fmt(t), FIG_CAP)]))
            else:
                body_story.append(KeepTogether([img]))
            continue

        if not t:
            continue

        # appendices: «Appendix X.» enters TOC; the literature appendix
        # switches the paragraph styles to real bibliography formatting
        if RE_APPENDIX.match(t):
            biblio_zone = ("Literature" in t) or ("Литератур" in t)
            body_story.append(CondPageBreak(AVAIL_H * 0.16))
            body_story.append(heading(t, APPENDIX, 0))
            continue
        if biblio_zone:
            heads = STR["biblio_head"]
            if t.rstrip(". ").endswith(tuple(h.strip(".") for h in heads)):
                body_story.append(Paragraph(fmt(t), BIBLIO_HEAD))
            elif RE_CALLOUT.match(t):
                body_story.append(make_callout_para(t))
            else:
                body_story.append(Paragraph(fmt(t), BIBLIO))
            continue

        if RE_CHAPTER.match(t):
            body_story.append(CondPageBreak(AVAIL_H * 0.22))
            m = RE_CHAPTER.match(t)
            body_story.append(ChapterBadge(m.group(0).rstrip(".")))
            body_story.append(heading(t, CHAPTER, 0))
            body_story.append(FleuronDivider(space_before=0))
        elif RE_SUBHEAD.match(t):
            body_story.append(CondPageBreak(AVAIL_H * 0.10))
            body_story.append(heading(t, SUBHEAD, 1, toc=False))
        elif RE_TBL_CAP.match(t):
            body_story.append(Paragraph(fmt(t), TBL_CAP))
        elif RE_FIG_CAP.match(t):
            body_story.append(Paragraph(fmt(t), FIG_CAP))
        else:
            runs = it.get("runs")
            body_story.append(Paragraph(runs_markup(runs) if runs else fmt(text), BODY))

    # drop trailing spacers/pages so the book never ends on a blank page
    while body_story and isinstance(body_story[-1], (Spacer, PageBreak,
                                                     NextPageTemplate)):
        body_story.pop()

    # ---- colophon page ----
    body_story.append(NextPageTemplate("colophon"))
    body_story.append(PageBreak())
    body_story.append(Spacer(1, AVAIL_H * 0.40))
    body_story.append(Paragraph(STR["colophon_title"], COLOPHON_TITLE))
    body_story.append(Paragraph(fmt(STR["colophon"]), COLOPHON))

    story.extend(body_story)

    doc.addPageTemplates([PageTemplate(
        id="colophon", frames=[Frame(MARGIN, MARGIN, TEXT_W, AVAIL_H, id="col",
                                     leftPadding=0, rightPadding=0,
                                     topPadding=0, bottomPadding=0)],
        onPage=make_colophon_painter(STR["series"]))])

    doc.multiBuild(story)
    if getattr(doc, "_body_start", None) is None:
        raise RuntimeError("body start page was never recorded")
    print(f"PDF written: {out_pdf}  (body starts at physical page {doc._body_start})")
    return out_pdf


def main():
    eds = sys.argv[1:] or ["all"]
    if eds == ["all"]:
        eds = ["EN", "RU"]
    for ed in eds:
        build(ed)


if __name__ == "__main__":
    main()
