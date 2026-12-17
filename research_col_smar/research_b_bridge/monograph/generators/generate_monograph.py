#!/usr/bin/env python3
"""Generate the B-BRIDGE monograph DOCX (+ PDF) from content JSON.

Usage (from the research_b_bridge root):
    python3 monograph/generators/generate_monograph.py EN
    python3 monograph/generators/generate_monograph.py RU
    python3 monograph/generators/generate_monograph.py all

Sources:
    monograph/content/content_<ED>.json   — items in body order:
        {'k':'p','text':...,'runs':[{t,b,i,sz}...],'img':'/word/media/image1.png'|None,
         'align':'JUSTIFY (3)'|'CENTER (1)'|'LEFT (0)'|'None','pb':bool}
        {'k':'t','rows':[[cell,...],...]}
    monograph/content/img_sizes_<ED>.json — display size in inches per media file
    monograph/media/*                      — the 18 figures

The generator reproduces the original layout: DejaVu Sans for cover/headings,
Liberation Serif 10pt for body, 9pt italic captions, 11pt body default,
justified body paragraphs, centered covers/figures, page breaks where flagged,
tables with a header row and light grid. To edit the book, edit the JSON (or
this script) and re-run; do not edit the DOCX by hand.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
MONO = os.path.join(ROOT, "monograph")

SANS = "DejaVu Sans"
SERIF = "Liberation Serif"

ALIGN = {
    "CENTER (1)": 1,
    "LEFT (0)": 0,
    "JUSTIFY (3)": 3,
    "None": None,
}


def add_runs(p, item):
    """Add runs with their captured formatting (font follows size/role)."""
    runs = item.get("runs") or []
    if not runs and item.get("text"):
        runs = [{"t": item["text"], "b": False, "i": False, "sz": 11.0}]
    for r in runs:
        if not r["t"]:
            continue
        run = p.add_run(r["t"])
        sz = r.get("sz") or 11.0
        run.font.size = None if sz is None else __import__("docx").shared.Pt(sz)
        run.font.name = SANS if sz in (16.0, 12.5, 10.5) else SERIF
        run.bold = bool(r.get("b"))
        run.italic = bool(r.get("i"))


def add_image(doc, item, sizes, media):
    name = item["img"].split("/")[-1]
    path = os.path.join(media, name)
    w, h = sizes.get(name, (6.4, 3.0))
    doc.add_picture(path, width=__import__("docx").shared.Inches(w))
    # height is implied by the aspect; re-scale explicitly to the captured box
    pic = doc.paragraphs[-1]
    pic.alignment = 1
    return pic


def build(ed):
    import docx
    from docx.shared import Pt, Inches
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    items = json.load(open(os.path.join(MONO, "content", f"content_{ed}.json"), encoding="utf-8"))
    sizes = json.load(open(os.path.join(MONO, "content", f"img_sizes_{ed}.json"), encoding="utf-8"))
    media = os.path.join(MONO, "media")

    doc = docx.Document()
    sec = doc.sections[0]
    # A4-ish page of the original (values in EMU captured from the source book)
    from docx.shared import Emu
    sec.page_width = Emu(7560310)
    sec.page_height = Emu(10692130)
    sec.left_margin = Emu(720090)
    sec.right_margin = Emu(720090)
    sec.top_margin = Emu(647700)
    sec.bottom_margin = Emu(647700)

    style = doc.styles["Normal"]
    style.font.name = SERIF
    style.font.size = Pt(10.0)
    pf = style.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(8)

    first = True
    for it in items:
        if it["k"] == "t":
            rows = it["rows"]
            if not rows:
                continue
            t = doc.add_table(rows=len(rows), cols=len(rows[0]))
            t.style = "Table Grid"
            for ri, row in enumerate(rows):
                for ci, cell in enumerate(row):
                    if ci >= len(t.rows[ri].cells):
                        break
                    c = t.rows[ri].cells[ci]
                    c.text = ""
                    p = c.paragraphs[0]
                    p.paragraph_format.space_after = Pt(2)
                    run = p.add_run(cell)
                    run.font.size = Pt(9.0)
                    run.font.name = SANS if ri == 0 else SERIF
                    if ri == 0:
                        run.bold = True
            doc.add_paragraph("")  # spacer after each table
            continue

        # paragraph
        if it.get("pb") and not first:
            doc.add_page_break()
        first = False
        p = doc.add_paragraph()
        al = ALIGN.get(it.get("align") or "None")
        if al is not None:
            p.alignment = al
        if it.get("img"):
            p2 = add_image(doc, it, sizes, media)
            # caption paragraph continues below; the image sits in its own paragraph
            if it.get("text"):
                pass
        if it.get("runs") or it.get("text"):
            add_runs(p, it)
        # body paragraphs justified per captured alignment; default Normal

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
        check=True, capture_output=True, timeout=600)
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
