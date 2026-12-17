# `research_col_smar/monograph/latex/` — the LaTeX editions and the generator

> **Navigation:** [repository root](../../../README.md) › [research_col_smar](../../README.md) › [monograph](../README.md) › **`latex`**

![Engine](https://img.shields.io/badge/Engine-XeLaTeX_(tectonic)-2B579A?style=flat-square)
![Sources](https://img.shields.io/badge/Sources-DOCX_masters-2EA043?style=flat-square)
![Languages](https://img.shields.io/badge/Languages-RU_·_EN-1284BA?style=flat-square)

---

The LaTeX («archive») editions of the four research_col_smar monographs,
rebuilt from the same DOCX masters that produce the Word/PDF editions:

| LaTeX source | Compiled PDF | Master (source of truth) |
|---|---|---|
| `MONOGRAPH_RU.tex` | `MONOGRAPH_RU.pdf` | `../research_col_smar/MONOGRAPH_RU.docx` |
| `MONOGRAPH_EN.tex` | `MONOGRAPH_EN.pdf` | `../research_col_smar/MONOGRAPH_EN.docx` |
| `PHI_MONOGRAPH_RU.tex` | `PHI_MONOGRAPH_RU.pdf` | `../research_col_smar/PHI_MONOGRAPH_RU.docx` |
| `PHI_MONOGRAPH_EN.tex` | `PHI_MONOGRAPH_EN.pdf` | `../research_col_smar/PHI_MONOGRAPH_EN.docx` |

The layout repeats the classical «archive.org» book style of the sister
generator `research_b_bridge/monograph/generators/generate_tex.py`: a
restrained title page with rules, table of contents, (sub)sections, centered
display formulas (the F1–F28 formula plates), booktabs tables, framed
callout boxes, figures, running heads and a sober colophon.

## How to edit and rebuild

The DOCX masters are the **single source of truth**. To change the text:
edit the DOCX master, then regenerate the LaTeX edition:

```bash
# one edition (RU or EN), compiled to PDF if tectonic/xelatex is present
python3 monograph/latex/generate_tex.py MONOGRAPH_RU

# all four editions
python3 monograph/latex/generate_tex.py all

# without compilation (only .tex + media/)
python3 monograph/latex/generate_tex.py all --no-compile
```

or simply

```bash
make -C monograph/latex          # all four, compiled
make -C monograph/latex clean    # remove PDFs and aux files
```

If a TeX engine is absent, the generator still writes the self-contained
`.tex` sources (XeLaTeX, DejaVu fonts, polyglossia for RU/EN); compile them
manually with `tectonic <name>.tex` or `xelatex <name>.tex`.

## Files

* `generate_tex.py` — the generator (DOCX → `.tex`, tectonic/xelatex build);
* `Makefile` — `make`, `make <NAME>`, `make clean`;
* `media/<NAME>/` — images extracted from the masters (formula plates,
  figures) referenced by the generated `.tex`;
* `*.tex`, `*.pdf` — the LaTeX editions and their compiled PDFs.

## License

Part of **navier-stokes-b**, license IPL-RP-1.0 ([LICENSE](../../../LICENSE.md)).
