#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""upgrade_release_docx.py — v4 visual and editorial upgrade of the release docx.

Runs AFTER gen_release_latex.py (which reads the pre-upgrade docx), so the
LaTeX pipeline keeps its underscore notation. Idempotent.

Steps:
 1. cover  — the full-page cover row fits the content area again
             (trHeight 14174 exact exceeded the 11906-twip text column, so
             Word/Google Docs split the cover into an empty dark page plus
             the leftovers); image resized into the column; vertical
             centring; gold top/bottom cell rules; stale version line drop;
 2. math   — ASCII pseudo-math becomes real typography: X_y -> true
             subscript, ^{...} and Unicode super/subscript characters ->
             real super/subscript runs, Latin variables italicised;
 3. versions — running-head "· v4.2" dropped, cover version line dropped,
             inline "(v4.2)" / v4.1 prose artifacts removed (bibliography
             citations like "[14] ... v4.1 (commit f63f814)" are kept);
 4. extras — claim boxes get a thick left accent bar, data tables get
             booktabs rules with a navy header row, chapter headings get a
             navy hairline, core properties gain keywords.

    python3 tools/upgrade_release_docx.py
"""
import copy
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Emu

REL = Path(__file__).resolve().parent.parent / "b_bridge_release"

NAVY = "0B1F3A"
GOLD = "E0A030"
HAIR = "D9DEE7"
INK = "1F2937"

# ------------------------------------------------------------------ helpers
TCPR_ORDER = ("cnfStyle", "tcW", "gridSpan", "hMerge", "vMerge", "tcBorders",
              "shd", "noWrap", "tcMar", "textDirection", "tcFitText",
              "vAlign", "hideMark")
PPR_ORDER = ("pStyle", "keepNext", "keepLines", "pageBreakBefore", "framePr",
             "widowControl", "numPr", "suppressLineNumbers", "pBdr", "shd",
             "tabs", "spacing", "ind", "jc", "outlineLvl", "rPr", "sectPr")
RPR_ORDER = ("rStyle", "rFonts", "b", "bCs", "i", "iCs", "caps", "smallCaps",
             "strike", "dstrike", "outline", "shadow", "emboss", "imprint",
             "noProof", "snapToGrid", "vanish", "webHidden", "color",
             "spacing", "w", "kern", "position", "sz", "szCs", "highlight",
             "u", "effect", "bdr", "shd", "fitText", "vertAlign", "rtl",
             "cs", "em", "lang", "eastAsianLayout", "specVanish", "oMath")


def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn(k), v)
    return e


def _ordered_insert(parent, el, order):
    """Insert el into parent respecting the OOXML child sequence."""
    name = el.tag.split("}")[1]
    try:
        idx = order.index(name)
    except ValueError:
        parent.append(el)
        return
    for child in parent:
        cname = child.tag.split("}")[1]
        if cname in order and order.index(cname) > idx:
            child.addprevious(el)
            return
    parent.append(el)


def _drop_ordered(parent, name):
    for child in parent.findall(qn("w:" + name)):
        parent.remove(child)


def iter_all_paragraphs(doc):
    """Every w:p in the body, including tables and the TOC content block."""
    return doc.element.body.iter(qn("w:p"))


# ------------------------------------------------------------------- cover
COVER_ROW_H = "11880"          # twips; text column is 11906 high
COVER_IMG_CX = 4846320         # 5.30 in  — column is 5.355 in wide
COVER_IMG_CY = 2770480         # 3.03 in, same aspect as the original plate


def fix_cover(doc):
    """Make the full-page cover row fit one page and frame it in gold."""
    tbl = doc.element.body.find(qn("w:tbl"))
    if tbl is None:
        return "no table"
    tr = tbl.find(qn("w:tr"))
    trPr = tr.find(qn("w:trPr"))
    if trPr is None:
        trPr = _el("w:trPr")
        tr.insert(0, trPr)
    h = trPr.find(qn("w:trHeight"))
    if h is None:
        h = _el("w:trHeight")
        trPr.append(h)
    h.set(qn("w:val"), COVER_ROW_H)
    h.set(qn("w:hRule"), "exact")

    tc = tr.find(qn("w:tc"))
    tcPr = tc.find(qn("w:tcPr"))
    if tcPr is None:
        tcPr = _el("w:tcPr")
        tc.insert(0, tcPr)
    # gold top/bottom rules on the navy band
    _drop_ordered(tcPr, "tcBorders")
    tb = _el("w:tcBorders")
    for side, sz in (("top", "18"), ("bottom", "18")):
        tb.append(_el("w:" + side, **{"w:val": "single", "w:sz": sz,
                                      "w:space": "0", "w:color": GOLD}))
    _ordered_insert(tcPr, tb, TCPR_ORDER)
    # vertical centring
    _drop_ordered(tcPr, "vAlign")
    _ordered_insert(tcPr, _el("w:vAlign", **{"w:val": "center"}), TCPR_ORDER)

    # resize the plate image into the text column (extent + transform)
    n = 0
    for ext in tr.iter(qn("wp:extent")):
        ext.set("cx", str(COVER_IMG_CX))
        ext.set("cy", str(COVER_IMG_CY))
        n += 1
    for ext in tr.iter(qn("a:ext")):
        ext.set("cx", str(COVER_IMG_CX))
        ext.set("cy", str(COVER_IMG_CY))
        n += 1

    # drop the stale version line on the cover
    dropped = 0
    for p in tc.findall(".//" + qn("w:p")):
        text = "".join(t.text or "" for t in p.findall(".//" + qn("w:t")))
        if text.strip() in (
                "Версия репозитория v4.2 · состояние на 13.12.2026",
                "Repository version v4.2 · state as of 2026-12-13"):
            p.getparent().remove(p)
            dropped += 1
    return "row=%s img=%s dropped=%d" % (COVER_ROW_H, n, dropped)


# -------------------------------------------------------------------- math
SUP_MAP = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5",
           "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "⁻": "−", "⁺": "+"}
SUB_MAP = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
           "₆": "6", "₇": "7", "₈": "8", "₉": "9"}

SUPS = "⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺"
SUBS = "₀₁₂₃₄₅₆₇₈₉"
GREEK = "ΓΔΘΛΞΠΣΦΨΩαβγδεζηθικλμνξπρστυφχψω"

MATH_PAT = re.compile(
    r"(?P<brace>\^\{[^}]*\})"
    r"|(?P<supu>[" + SUPS + r"]+)"
    r"|(?P<subu>[" + SUBS + r"]+)"
    r"|(?P<subid>(?<![A-Za-z_])(?:Δ?[A-Za-z][\u0300-\u036F]{0,2}"
    r"|[" + GREEK + r"]{1,2})_(?P<stxt>[0-9A-Za-z" + GREEK + r"]{1,3}))"
    r"(?![0-9A-Za-z_" + GREEK + r"])"
)
COMBINING = re.compile(r"[\u0300-\u036F]")


def _is_latin(ch):
    return bool(re.match(r"[A-Za-z]", ch))


def _tokenize_math(text):
    """Split text into (text, vertAlign, italic) segments."""
    segs = []
    pos = 0
    for m in MATH_PAT.finditer(text):
        if m.start() > pos:
            segs.append((text[pos:m.start()], None, False))
        kind = m.lastgroup
        if kind == "brace":
            inner = m.group(0)[2:-1]
            ital = any(_is_latin(c) for c in inner)
            segs.append((inner, "superscript", ital))
            prev = text[:m.start()]
            if prev and _is_latin(prev[-1]) and segs:
                # italicise the base variable: merge into the previous segment
                t, va, _ = segs[-2]
                segs[-2] = (t, None, True)
        elif kind == "supu":
            segs.append(("".join(SUP_MAP[c] for c in m.group(0)),
                         "superscript", False))
        elif kind == "subu":
            segs.append(("".join(SUB_MAP[c] for c in m.group(0)),
                         "subscript", False))
        else:  # subid (stxt nested group)
            whole = m.group("subid")
            base, sub = whole.rsplit("_", 1)
            # per-character base segments: Latin letters italic, marks attached
            for c in base:
                if COMBINING.match(c) and segs:
                    t, va, it = segs[-1]
                    segs[-1] = (t + c, va, it)
                else:
                    segs.append((c, None, _is_latin(c)))
            s_ital = all(_is_latin(c) for c in sub)
            segs.append((sub, "subscript", s_ital))
        pos = m.end()
    if pos < len(text):
        segs.append((text[pos:], None, False))
    return segs


def _set_rpr_flag(rPr, tag, on, val=None):
    if on:
        _drop_ordered(rPr, tag.split(":")[1])
        el = _el("w:" + tag.split(":")[1])
        if val:
            el.set(qn("w:val"), val)
        _ordered_insert(rPr, el, RPR_ORDER)
    else:
        _drop_ordered(rPr, tag.split(":")[1])


def mathify_paragraph(p_el):
    """Rewrite runs of one w:p with real sub/superscript typography."""
    changed = 0
    for r_el in list(p_el.findall(qn("w:r"))):
        # runs with fields, tabs or breaks stay untouched
        if r_el.findall(qn("w:fldChar")) or r_el.findall(qn("w:instrText")) \
                or r_el.findall(qn("w:tab")) or r_el.findall(qn("w:br")):
            continue
        t_el = r_el.find(qn("w:t"))
        if t_el is None or not t_el.text:
            continue
        text = t_el.text
        if not any(ch in text for ch in ("^", "_")) \
                and not any(ch in text for ch in SUPS + SUBS):
            continue
        segs = _tokenize_math(text)
        if len(segs) == 1 and segs[0][1] is None and not segs[0][2]:
            continue
        for seg_text, va, ital in segs:
            if not seg_text:
                continue
            new_r = copy.deepcopy(r_el)
            nt = new_r.find(qn("w:t"))
            nt.text = seg_text
            nt.set(qn("xml:space"), "preserve")
            rPr = new_r.find(qn("w:rPr"))
            if rPr is None:
                rPr = _el("w:rPr")
                new_r.insert(0, rPr)
            if va:
                _set_rpr_flag(rPr, "w:vertAlign", True, va)
            else:
                _set_rpr_flag(rPr, "w:vertAlign", False)
            _set_rpr_flag(rPr, "w:i", ital)
            _set_rpr_flag(rPr, "w:iCs", ital)
            r_el.addprevious(new_r)
        r_el.getparent().remove(r_el)
        changed += 1
    return changed


# ----------------------------------------------------------- version sweep
SWEEP_RU = [
    ("версия v4.2 (2026-12-13), аддендум R7 завершён",
     "состояние на 2026-12-13, аддендум R7 завершён"),
    ("в исходном состоянии v4.1 протокол", "в исходном состоянии протокол"),
    ("по состоянию v4.2", "по состоянию на 13.12.2026"),
    ("замороженная таблица v4.1 (98) + главы 19–21 "
     "(№19–№21, 27 записей; в v4.2 проверено 125)",
     "замороженная таблица (98 записей) + главы 19–21 "
     "(№19–№21, 27 записей; всего проверено 125)"),
    ("замороженный снимок v4.1 из 98", "замороженный снимок из 98 записей"),
    ("в состоянии v4.1 была устаревшей", "в исходном состоянии была устаревшей"),
    ("(v4.2, 2026-12-13)", "(2026-12-13)"),
]
SWEEP_EN = [
    ("version v4.2 (2026-12-13), the R7 addendum complete",
     "state as of 2026-12-13, the R7 addendum complete"),
    ("in the original v4.1 state", "in the original state"),
    ("the frozen v4.1 table below prints 98",
     "the frozen ledger table below prints 98"),
    ("the frozen v4.1 snapshot of 98", "the frozen snapshot of 98 entries"),
    ("125 verified in v4.2", "125 verified in total"),
    ("as of v4.2", "as of 2026-12-13"),
    ("was stale in the v4.1 state", "was stale in the original state"),
    ("the frozen v4.1 table (98)", "the frozen ledger table (98 entries)"),
    ("(v4.2, ", "("),
    ("(v4.2, 2026-12-13)", "(2026-12-13)"),
]
SWEEP_GEN = [(" (v4.2)", ""), ("(v4.2)", ""), (" (v4.1)", "")]

BIB_RE = re.compile(r"^\[\d+\]")


def sweep_versions(doc, lang):
    """Remove visible version stamps; keep bibliographic citations."""
    rules = (SWEEP_RU if lang == "ru" else SWEEP_EN) + SWEEP_GEN
    n = 0

    def apply(text):
        for a, b in rules:
            if a in text:
                text = text.replace(a, b)
        return text

    for p_el in list(iter_all_paragraphs(doc)):
        ts = list(p_el.findall(".//" + qn("w:t")))
        if not ts:
            continue
        full = "".join(t.text or "" for t in ts)
        if BIB_RE.match(full.strip()):
            continue
        new = apply(full)
        if new != full:
            if new.strip() == "" or not new.strip():
                p_el.getparent().remove(p_el)
            else:
                # single-run rewrite keeps the first run's formatting
                ts[0].text = new
                ts[0].set(qn("xml:space"), "preserve")
                for t in ts[1:]:
                    t.text = ""
            n += 1

    # running heads: "B-BRIDGE · Монография · русское издание · v4.2"
    for sec in doc.sections:
        for hf in (sec.header, sec.footer, sec.first_page_header,
                   sec.first_page_footer, sec.even_page_header,
                   sec.even_page_footer):
            for p in hf.paragraphs:
                if "v4." not in p.text:
                    continue
                runs = p.runs
                if not runs:
                    continue
                cleaned = re.sub(r"\s*·\s*v4\.\d+\s*$", "", p.text)
                if cleaned != p.text:
                    runs[0].text = cleaned
                    for r in runs[1:]:
                        r.text = ""
                    n += 1
    return n


# ------------------------------------------------------------------ extras
def accent_claim_boxes(doc):
    """Thick left accent bar on the colour-coded claim boxes."""
    from polish_release_docx import kind_color, set_cell_margins
    n = 0
    for tbl in doc.tables:
        if len(tbl.columns) != 1:
            continue
        cell = tbl.rows[0].cells[0]
        paras = [p for p in cell.paragraphs if p.text.strip()]
        if not paras:
            continue
        color = kind_color(paras[0].text)
        if color is None:
            continue
        pr = tbl._tbl.tblPr
        for old in pr.findall(qn("w:tblBorders")):
            pr.remove(old)
        b = _el("w:tblBorders")
        for side in ("top", "bottom", "right", "insideH", "insideV"):
            b.append(_el("w:" + side, **{"w:val": "single", "w:sz": "8",
                                         "w:space": "0", "w:color": color}))
        b.append(_el("w:left", **{"w:val": "single", "w:sz": "24",
                                  "w:space": "0", "w:color": color}))
        pr.append(b)
        set_cell_margins(tbl, top=64, bottom=72, left=140, right=110)
        n += 1
    return n


def booktabs_data_tables(doc):
    """Booktabs rules + navy header row for every data table."""
    n = 0
    for tbl in doc.tables:
        if len(tbl.columns) < 2:
            continue
        pr = tbl._tbl.tblPr
        for old in pr.findall(qn("w:tblBorders")):
            pr.remove(old)
        b = _el("w:tblBorders")
        for side, sz, col in (("top", "12", NAVY), ("bottom", "12", NAVY),
                              ("insideH", "4", HAIR),
                              ("left", "0", "auto"), ("right", "0", "auto"),
                              ("insideV", "0", "auto")):
            val = "none" if sz == "0" else "single"
            b.append(_el("w:" + side, **{"w:val": val, "w:sz": sz,
                                         "w:space": "0", "w:color": col}))
        pr.append(b)
        rows = tbl.rows
        if len(rows) > 1:
            for cell in rows[0].cells:
                tcPr = cell._tc.get_or_add_tcPr()
                for old in tcPr.findall(qn("w:shd")):
                    tcPr.remove(old)
                _ordered_insert(tcPr, _el("w:shd", **{
                    "w:val": "clear", "w:color": "auto", "w:fill": NAVY}),
                    TCPR_ORDER)
                for p in cell.paragraphs:
                    p.paragraph_format.space_before = Pt(1)
                    p.paragraph_format.space_after = Pt(1)
                    for run in p.runs:
                        run.font.bold = True
                        rPr = run._r.get_or_add_rPr()
                        for old in rPr.findall(qn("w:color")):
                            rPr.remove(old)
                        rPr.append(_el("w:color", **{"w:val": "FFFFFF"}))
        n += 1
    return n


CHAPTER_RE = re.compile(
    "^(Глава|Chapter|Приложение|Appendix|Литература|References|"
    "Глоссарий|Glossary|Список)")


def rule_under_headings(doc):
    """Navy hairline under chapter-level headings (parts keep their gold)."""
    n = 0
    for p in doc.paragraphs:
        if p.style is None or p.style.name != "Heading 1":
            continue
        t = p.text.strip()
        if not t or not CHAPTER_RE.match(t):
            continue
        pPr = p._p.get_or_add_pPr()
        for old in pPr.findall(qn("w:pBdr")):
            pPr.remove(old)
        pBdr = _el("w:pBdr")
        pBdr.append(_el("w:bottom", **{"w:val": "single", "w:sz": "8",
                                       "w:space": "6", "w:color": NAVY}))
        _ordered_insert(pPr, pBdr, PPR_ORDER)
        n += 1
    return n


def polish_keywords(doc, lang):
    cp = doc.core_properties
    if lang == "ru":
        cp.keywords = ("турбулентность; LES-замыкание; константа Смагоринского; "
                       "когерентный канал; DNS; предрегистрация")
    else:
        cp.keywords = ("turbulence; LES closure; Smagorinsky constant; "
                       "coherence channel; DNS; preregistration")


# ------------------------------------------------------------------- main
def upgrade(path: Path, lang: str):
    doc = Document(str(path))
    cover = fix_cover(doc)
    math_n = sum(mathify_paragraph(p) for p in iter_all_paragraphs(doc))
    ver_n = sweep_versions(doc, lang)
    boxes = accent_claim_boxes(doc)
    tables = booktabs_data_tables(doc)
    heads = rule_under_headings(doc)
    polish_keywords(doc, lang)
    doc.save(str(path))
    print("  %s: cover[%s] math_runs=%d version=%d boxes=%d "
          "tables=%d head_rules=%d" % (path.name, cover, math_n, ver_n,
                                       boxes, tables, heads))


def main():
    upgrade(REL / "monograph_RU" / "B-BRIDGE_monograph_RU.docx", "ru")
    upgrade(REL / "monograph_EN" / "B-BRIDGE_monograph_EN.docx", "en")
    print("docx v4 upgrade complete")


if __name__ == "__main__":
    main()
