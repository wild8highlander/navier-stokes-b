<div align="center">

# 🔧 `tools/` — external-reference anchors

**Russian version:** [README.ru.md](README.ru.md)

### **The bridge to data this module does not produce: JHTDB comparators, offline by default**

[⬆ parent README](../README.md) · **English** · [Russian](README.ru.md) · [roadmap →](../docs/ROADMAP.md)

[![Scripts](https://img.shields.io/badge/scripts-1-3776AB?style=flat-square&labelColor=0B0F1A)](#jhtdb_comparepy)
[![Network](https://img.shields.io/badge/network-offline_by_default-3FB950?style=flat-square&labelColor=0B0F1A)](#jhtdb_comparepy)
[![Protocols](https://img.shields.io/badge/protocols-never_modified-3FB950?style=flat-square&labelColor=0B0F1A)](#jhtdb_comparepy)

</div>

---

## `jhtdb_compare.py` — the external-reference anchor (ROADMAP R9)

Compares the module's measured spectra/statistics against a **JHTDB-derived**
reference set (the Johns Hopkins Turbulence Database).

**The tool never embeds or requests a JHTDB token.** The user exports the
reference data themselves (e.g. the `isotropic1024coarse` energy spectrum and
gradient statistics) into a CSV:

```text
k,E_k            the shell spectrum (k in box units, E(k) per mass)
```

plus, optionally: `Re_lambda`, `skewness_dudx`, `kholmyanskaya` …

```bash
# with a reference set
python tools/jhtdb_compare.py --ref path/to/jhtdb_spectrum.csv

# offline-report mode (no arguments): prints the module's own measured
# curve and the comparison recipe, exits 0
python tools/jhtdb_compare.py
```

**Honesty rules of this folder:**

* it reads `data/p13m_resolution_96.json` and `data/p12l_stream_extension.json`
  — read-only;
* it **never** modifies a pinned protocol — the comparison is a report;
* it never touches the network; the token-based JHTDB download is the
  user's own step, outside this module.

---

## `build_release.py` — the one-command bundle pipeline (v4.2+)

```bash
python3 tools/build_release.py            # all steps, in order
python3 tools/build_release.py --only latex
```

Order: `verify → docx → pptx → edit_content → polish_docx → polish_pptx → latex → tectonic → upgrade_docx → upgrade_pptx → pdf → scrub → verify_final`. The LaTeX pass reads the docx masters *before* the math-typography upgrade, because `gen_release_latex.py` expects the underscore notation.
Requirements: `python-docx`, `python-pptx`, `pikepdf`, LibreOffice (`soffice`), `tectonic` for the four LaTeX PDFs.

### Pipeline scripts

| Script | Role |
|---|---|
| `patch_release_docx.py` | inserts chapters No.20/No.21 + v4.2 stats (idempotent) |
| `patch_release_pptx.py` | inserts the two R7 slides + v4.2 colophon (idempotent) |
| `polish_release_docx.py` | **v3** — editorial/metadata polish of the docx: colour-coded claim-box title bars, table autofit + zebra + repeat headers + no mid-row splits, running-head `v4.2`, body first-line indents, Word-artifact drop, stale cover stamps updated |
| `polish_release_pptx.py` | **v3** — deck document properties: author `wild8highlander`, proper titles, no tool traces |
| `scrub_pdf_metadata.py` | **v3** — neutral DocInfo + XMP on every PDF of the bundle |
| `gen_release_latex.py` | **v3** — rebuilds `latex/*.tex` from the polished masters: academic title page (double rule frame, repository link, IPL-RP-1.0 license note), running heads (chapter left / page right), five colour-coded breakable `tcolorbox` claim environments, colour square list markers, `xltabular` long tables, real display math, beamer decks with title/colophon frames |

| `upgrade_release_docx.py` | **v4** — one-page cover (the full-height cover row now fits the text column, gold rules, vertical centring), real sub/superscript math (X_y, ^{...}, Unicode super/subscript chars -> true Word runs, Latin variables italicised), version-history sweep (running heads, cover stamp, inline "(v4.2)"; bibliographic citations kept), thick left accent bars on claim boxes, booktabs data tables with navy header rows, navy hairlines under chapter headings, core keywords |
| `upgrade_release_pptx.py` | **v4** — version-stamp sweep on the deck texts (title slide, colophon slide) |
All polish/scrub steps are idempotent and safe to re-run at any time.

### LaTeX rebuild after regenerating the sources

The pipeline step `latex` regenerates the sources and `tectonic` compiles
them; to redo a single document by hand:

```bash
python3 tools/gen_release_latex.py
tectonic b_bridge_release/latex/monograph_en.tex
tectonic b_bridge_release/latex/monograph_ru.tex
tectonic b_bridge_release/latex/slides_en.tex
tectonic b_bridge_release/latex/slides_ru.tex
python3 tools/upgrade_release_docx.py
python3 tools/upgrade_release_pptx.py
python3 tools/build_release.py --only pdf
python3 tools/scrub_pdf_metadata.py
```
