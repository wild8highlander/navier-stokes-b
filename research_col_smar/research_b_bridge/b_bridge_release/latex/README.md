# LaTeX sources of the release bundle

Journal-grade sources of the four deliverables, generated from the same
content as the docx/pptx (v4.2, 2026-12-13):

- `monograph_en.tex` / `monograph_ru.tex` — the monographs, KOMA `scrartcl`,
  Times-metric fonts (Liberation Serif), `booktabs` tables, `hyperref`.
- `slides_en.tex` / `slides_ru.tex` — Beamer twins of the decks.

Build with any XeLaTeX engine (the sources use `fontspec`):

    tectonic latex/monograph_en.tex
    tectonic latex/slides_en.tex

The sources are regenerated together with the whole bundle by
`tools/build_release.py` (in the module root) — edit that script, not these
files, when the content changes.
