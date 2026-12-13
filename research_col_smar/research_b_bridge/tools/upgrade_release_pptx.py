#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""upgrade_release_pptx.py — drop visible version stamps from the decks.

Slides carry edition stamps like
  "research_col_smar/research_b_bridge · v4.2 · коммит f63f814 · 12.12.2026"
on the title slide and "(v4.2)" parentheticals on the colophon slide.
They are replaced with clean date-only wording. Idempotent; run after
gen_release_latex.py so the LaTeX decks keep their own sweep.

    python3 tools/upgrade_release_pptx.py
"""
import re
from pathlib import Path

from pptx import Presentation

REL = Path(__file__).resolve().parent.parent / "b_bridge_release"

RULES = [
    # title slide: repo line keeps repo + month, loses version + commit
    (" · v4.2 · коммит f63f814 · 12.12.2026", " · декабрь 2026"),
    (" · v4.2 · commit f63f814 · 2026-12-12", " · December 2026"),
    # colophon slide
    (" · v4.2 · 2026-12-13 · R7 complete", " · 2026-12-13 · R7 complete"),
    # parentheticals
    (" (v4.2)", ""),
    ("(v4.2)", ""),
]


def sweep_deck(path: Path):
    prs = Presentation(str(path))
    n = 0
    for slide in prs.slides:
        for shape in slide.shapes:
            if not shape.has_text_frame:
                continue
            for para in shape.text_frame.paragraphs:
                for run in para.runs:
                    t = run.text
                    for a, b in RULES:
                        if a in t:
                            t = t.replace(a, b)
                    if t != run.text:
                        run.text = t
                        n += 1
    prs.save(str(path))
    return n


def main():
    for tag in ("RU", "EN"):
        f = REL / ("presentation_" + tag) / ("B-BRIDGE_presentation_" + tag + ".pptx")
        n = sweep_deck(f)
        print("  %s: %d stamps removed" % (f.name, n))
    print("pptx v4 upgrade complete")


if __name__ == "__main__":
    main()
