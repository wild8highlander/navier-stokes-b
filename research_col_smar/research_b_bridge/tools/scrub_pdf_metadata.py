#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scrub_pdf_metadata.py — uniform, neutral PDF metadata for the release.

Run after every PDF rebuild (soffice and tectonic):

    python3 tools/scrub_pdf_metadata.py

DocInfo and XMP are both rewritten: author wild8highlander, proper title,
neutral creator/producer, creation/modification aligned to the release
date. Tool traces (LibreOffice, xdvipdfmx, PptxGenJS artefacts) disappear.
"""
import datetime
from pathlib import Path

import pikepdf

REL = Path(__file__).resolve().parent.parent / "b_bridge_release"

STAMP = "D:20261213120000Z"
PRODUCER = "b-bridge release v4.2 (2026-12-13)"
CREATOR = "b-bridge release toolchain"

TITLES = {
    "monograph_EN/B-BRIDGE_monograph_EN.pdf":
        "The b-Bridge: A Unified Functional, Two Closure Routes, and the "
        "Coherence Channel — monograph (EN)",
    "monograph_RU/B-BRIDGE_monograph_RU.pdf":
        "Мост через b: единый функционал, два маршрута замыкания и "
        "когерентный канал — монография (RU)",
    "presentation_EN/B-BRIDGE_presentation_EN.pdf":
        "The b-Bridge: A Unified Functional, Two Closure Routes, and the "
        "Coherence Channel — presentation (EN)",
    "presentation_RU/B-BRIDGE_presentation_RU.pdf":
        "Мост через b: единый функционал, два маршрута замыкания и "
        "когерентный канал — презентация (RU)",
    "latex/monograph_en.pdf":
        "The b-Bridge: A Unified Functional, Two Closure Routes, and the "
        "Coherence Channel — monograph (EN)",
    "latex/monograph_ru.pdf":
        "Мост через b: единый функционал, два маршрута замыкания и "
        "когерентный канал — монография (RU)",
    "latex/slides_en.pdf":
        "The b-Bridge — presentation (EN)",
    "latex/slides_ru.pdf":
        "Мост через b — презентация (RU)",
}

SUBJECTS = {
    "latex/monograph_en.pdf": "Turbulent closures, the b-bridge research "
                              "program, pre-registered DNS studies",
    "latex/monograph_ru.pdf": "Замыкания турбулентности, программа "
                              "исследований b-bridge, предрегистрированные "
                              "DNS-исследования",
}


def scrub(path: Path):
    rel = str(path.relative_to(REL))
    title = TITLES.get(rel, path.stem)
    pdf = pikepdf.open(str(path), allow_overwriting_input=True)
    with pdf.open_metadata(set_pikepdf_as_editor=False) as m:
        m["dc:title"] = title
        m["dc:creator"] = ["wild8highlander"]
        m["dc:description"] = SUBJECTS.get(rel, "")
        m["pdf:Producer"] = PRODUCER
        m["xmp:CreatorTool"] = CREATOR
        m["xmp:CreateDate"] = datetime.datetime(2026, 12, 13, 12, 0, 0)
        m["xmp:ModifyDate"] = datetime.datetime(2026, 12, 13, 12, 0, 0)
        m["pdf:Keywords"] = ("turbulence, LES closure, pre-registration, "
                             "reproducibility")
    di = pdf.docinfo
    di["/Title"] = title
    di["/Author"] = "wild8highlander"
    di["/Producer"] = PRODUCER
    di["/Creator"] = CREATOR
    di["/CreationDate"] = STAMP
    di["/ModDate"] = STAMP
    if "/Keywords" in di:
        del di["/Keywords"]
    pdf.save(str(path))
    pdf.close()
    print(f"  {rel}: metadata neutralised")


def main():
    for rel in TITLES:
        p = REL / rel
        if p.exists():
            scrub(p)
    print("pdf metadata scrub complete")


if __name__ == "__main__":
    main()
