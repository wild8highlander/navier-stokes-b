#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Generate the research_col_smar monographs as LaTeX (RU + EN) — the «Archive» edition.

Usage (from anywhere):
    python3 monograph/latex/generate_tex.py MONOGRAPH_RU
    python3 monograph/latex/generate_tex.py PHI_MONOGRAPH_EN
    python3 monograph/latex/generate_tex.py all

Sources of truth: the DOCX masters in monograph/research_col_smar/.
The generator converts a master into a self-contained XeLaTeX book in the same
19th-century «archive» style as research_b_bridge/monograph/generators/generate_tex.py:
title page with rules, table of contents, (sub)sections, centered display
formulas (the F1–F28 formula plates as images), booktabs tables, framed callout
boxes, figures, and a bibliography.

Compilation: tectonic (self-contained TeX) → monograph/latex/<NAME>.pdf.
If tectonic/xelatex is not available the .tex is left for manual compilation.
"""
import os
import re
import sys
import shutil
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
MASTERS = os.path.join(ROOT, "monograph", "research_col_smar")
TEX_DIR = os.path.join(ROOT, "monograph", "latex")

NAMES = ["MONOGRAPH_RU", "MONOGRAPH_EN", "PHI_MONOGRAPH_RU", "PHI_MONOGRAPH_EN"]

META = {
    "MONOGRAPH_RU": {
        "lang": "russian", "series": "МОНОГРАФИЯ · ИССЛЕДОВАТЕЛЬСКАЯ ПРОГРАММА",
        "title": "Постоянные Смагоринского\\\\ и Колмогорова",
        "subtitle": "Единая спектральная теория, замыкания и численный эксперимент",
        "author": "wild8highlander",
        "program": "navier-stokes-b · research\\_col\\_smar",
        "edition": "Русское издание · издание 96³",
        "colophon": ("Набрано в \\TeX{} и сверстано XeLaTeX (tectonic) из исходника "
                     "\\texttt{MONOGRAPH\\_RU.docx} — генератор \\texttt{monograph/latex/generate\\_tex.py}."),
    },
    "MONOGRAPH_EN": {
        "lang": "english", "series": "MONOGRAPH · RESEARCH PROGRAM",
        "title": "The Smagorinsky\\\\ and Kolmogorov Constants",
        "subtitle": "A unified spectral theory, closures and the numerical experiment",
        "author": "wild8highlander",
        "program": "navier-stokes-b · research\\_col\\_smar",
        "edition": "English edition · the 96³ edition",
        "colophon": ("Set in \\TeX{} and typeset by XeLaTeX (tectonic) from the source "
                     "\\texttt{MONOGRAPH\\_EN.docx} — generator \\texttt{monograph/latex/generate\\_tex.py}."),
    },
    "PHI_MONOGRAPH_RU": {
        "lang": "russian", "series": "МОНОГРАФИЯ · ИССЛЕДОВАТЕЛЬСКАЯ ПРОГРАММА",
        "title": "Двухслойные φ-аттракторы\\\\ в точечно-вихревой модели:",
        "subtitle": "универсальная константа Смагоринского и динамические инварианты",
        "author": "wild8highlander",
        "program": "navier-stokes-b · research\\_col\\_smar",
        "edition": "Расширенная редакция · исправленное издание",
        "colophon": ("Набрано в \\TeX{} и сверстано XeLaTeX (tectonic) из исходника "
                     "\\texttt{PHI\\_MONOGRAPH\\_RU.docx} — генератор "
                     "\\texttt{monograph/latex/generate\\_tex.py}."),
    },
    "PHI_MONOGRAPH_EN": {
        "lang": "english", "series": "MONOGRAPH · RESEARCH PROGRAM",
        "title": "Two-Layer φ-Attractors\\\\ in the Point-Vortex Model:",
        "subtitle": "the universal Smagorinsky constant and dynamical invariants",
        "author": "wild8highlander",
        "program": "navier-stokes-b · research\\_col\\_smar",
        "edition": "Extended edition · the corrected edition",
        "colophon": ("Set in \\TeX{} and typeset by XeLaTeX (tectonic) from the source "
                     "\\texttt{PHI\\_MONOGRAPH\\_EN.docx} — generator "
                     "\\texttt{monograph/latex/generate\\_tex.py}."),
    },
}

# ---------------------------------------------------------------- docx walk
def iter_blocks(doc):
    from docx.oxml.ns import qn
    from docx.table import Table
    from docx.text.paragraph import Paragraph
    body = doc.element.body
    for child in body.iterchildren():
        if child.tag == qn("w:p"):
            yield ("p", Paragraph(child, doc))
        elif child.tag == qn("w:tbl"):
            yield ("t", Table(child, doc))

def para_images(p, doc, media_dir, used_names):
    from docx.oxml.ns import qn
    blips = p._p.findall(".//" + qn("a:blip"))
    out = []
    for blip in blips:
        rid = blip.get(qn("r:embed")) or blip.get(qn("r:link"))
        if not rid:
            continue
        try:
            part = doc.part.related_parts[rid]
        except KeyError:
            continue
        base = os.path.basename(part.partname)
        target = os.path.join(media_dir, base)
        if base not in used_names:
            with open(target, "wb") as fh:
                fh.write(part.blob)
            used_names.add(base)
        out.append(base)
    return out

# ---------------------------------------------------------------- text → latex
LATEX_SPECIALS = {
    "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
    "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
    "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
}

def tex_escape(s):
    return "".join(LATEX_SPECIALS.get(ch, ch) for ch in s)

MATH_GLYPHS = [
    ("𝒥", r"$\mathcal{J}$"), ("𝒮", r"$\mathcal{S}$"), ("𝒩", r"$\mathcal{N}$"),
    ("ℒ", r"$\mathcal{L}$"), ("ℝ", r"$\mathbb{R}$"), ("ℂ", r"$\mathbb{C}$"),
    ("ℤ", r"$\mathbb{Z}$"), ("ℋ", r"$\mathcal{H}$"), ("ℙ", r"$\mathbb{P}$"),
    ("ℰ", r"$\mathcal{E}$"), ("ℱ", r"$\mathcal{F}$"),
]

def tex_body(s):
    s = tex_escape(s)
    s = re.sub(r"(?<![\\$A-Za-z0-9])([A-Za-zα-ωΑ-Ω])_([A-Za-z0-9]{1,6})(?![A-Za-z0-9])",
               lambda m: "${%s_{\\mathrm{%s}}}$" % (m.group(1), m.group(2)), s)
    for uni, tex in MATH_GLYPHS:
        s = s.replace(uni, tex)
    return s

CODE_START = re.compile(r"^(const |import |from |def |# Референсный|# Reference|computeSmagorinskyConstant\.js)")
CODE_LINE = re.compile(r"^(const |let |for \(|for \(let|if \(|return |import |from |def |    |  }|\}|\)|#|//|for _|else|while)")

def looks_code(t):
    if not t:
        return False
    if CODE_START.match(t):
        return True
    if CODE_LINE.match(t) and len(t) < 250:
        return True
    return False

# ---------------------------------------------------------------- model
def build_model(name):
    import docx
    path = os.path.join(MASTERS, name + ".docx")
    doc = docx.Document(path)
    media_dir = os.path.join(TEX_DIR, "media", name)
    os.makedirs(media_dir, exist_ok=True)
    used = set()

    blocks = []
    for kind, obj in iter_blocks(doc):
        if kind == "p":
            t = obj.text
            style = obj.style.name if obj.style else ""
            imgs = para_images(obj, doc, media_dir, used)
            if style.startswith("Heading 1") and t.strip():
                blocks.append(("h1", t.strip()))
            elif style.startswith("Heading 2") and t.strip():
                blocks.append(("h2", t.strip()))
            elif imgs and not t.strip():
                blocks.append(("img", imgs))
            elif imgs and t.strip():
                blocks.append(("p", (t.strip(), imgs)))
            elif t.strip():
                blocks.append(("p", t.strip()))
            else:
                blocks.append(("gap", None))
        else:
            if len(obj.rows) == 1 and len(obj.rows[0].cells) == 1:
                blocks.append(("box", obj.rows[0].cells[0].text.strip()))
            else:
                rows = []
                seen = set()
                for row in obj.rows:
                    cells = []
                    for c in row.cells:
                        if c._tc in seen:
                            continue
                        seen.add(c._tc)
                        cells.append(c.text.strip().replace("\n", " "))
                    if cells:
                        rows.append(cells)
                blocks.append(("tbl", rows))
    return blocks, media_dir

# ---------------------------------------------------------------- emit
def emit_latex(name, meta, blocks):
    L = meta["lang"]
    ru = (L == "russian")
    out = []
    A = out.append

    A(r"""% !TeX program = xelatex
% auto-generated by monograph/latex/generate_tex.py — edit the DOCX master, not this file
\documentclass[11pt,letterpaper,openany]{book}
\usepackage{fontspec}
\usepackage{polyglossia}
\setmainlanguage{@LANG@}
\setotherlanguage{english}
\usepackage{geometry}
\geometry{paperwidth=7in,paperheight=10in,margin=0.9in,inner=1.05in}
\usepackage{xcolor}
\definecolor{ink}{RGB}{60,48,38}
\definecolor{rule}{RGB}{120,104,86}
\definecolor{faint}{RGB}{140,124,104}
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{array}
\usepackage{framed}
\usepackage{caption}
\captionsetup{font={small,it},labelformat=empty,justification=centering}
\usepackage{enumitem}
\setlist{leftmargin=1.4em,itemsep=0.15em}
\usepackage{microtype}
\usepackage{fancyhdr}
\usepackage{titlesec}
\setmainfont{DejaVu Serif}
\setsansfont{DejaVu Sans}
\setmonofont{DejaVu Sans Mono}[Scale=0.80]
\linespread{1.16}
\setlength{\parskip}{0.35em}
\setlength{\parindent}{1.2em}
\fancypagestyle{newruled}
  {\fancyhf{}
   \fancyhead[CE]{\sffamily\scriptsize\color{faint}@SERIES@}
   \fancyhead[CO]{\sffamily\scriptsize\color{faint}\nouppercase{\leftmark}}
   \fancyfoot[CF]{\small\color{faint}\thepage}
   \renewcommand{\headrulewidth}{0.4pt}}
\fancypagestyle{plain}
  {\fancyhf{}
   \fancyfoot[CF]{\small\color{faint}\thepage}
   \renewcommand{\headrulewidth}{0pt}}
\pagestyle{newruled}
\titleformat{\chapter}[display]
  {\sffamily\bfseries\color{ink}\filcenter}
  {}{0pt}{\LARGE}[{\vspace{6pt}\color{rule}\rule{0.35\textwidth}{0.6pt}}]
\titlespacing*{\chapter}{0pt}{18pt}{30pt}
\titleformat{\section}[hang]
  {\sffamily\bfseries\large\color{ink}}
  {}{0pt}{}
\titlespacing*{\section}{0pt}{16pt}{8pt}
\newcommand{\callout}[1]{{\par\medskip\noindent\begin{framed}\small\itshape #1\end{framed}\medskip\par}}
\newcommand{\codeblock}[1]{{\par\medskip\noindent\begin{framed}\ttfamily\scriptsize #1\end{framed}\medskip\par}}
\begin{document}
""".replace("@LANG@", L).replace("@SERIES@", meta["series"].replace("&", r"\&")))

    title_page = r"""\thispagestyle{empty}
\begingroup
\centering
{\color{rule}\rule{\textwidth}{1.2pt}}\\[1.2em]
{\sffamily\scriptsize\color{faint} @SERIES@}\\[3.2em]
{\sffamily\bfseries\fontsize{25}{33}\selectfont\color{ink} @TITLE@}\\[1.4em]
{\itshape\large @SUBTITLE@}\\[2.6em]
{\color{rule}\rule{\textwidth}{0.6pt}}\\[2.8em]
{\large @AUTHOR@}\\[0.5em]
{\small @PROGRAM@}\\[0.4em]
{\small @EDITION@}\\[3.4em]
{\small\itshape @COLOPHON@}\\[1.2em]
{\color{rule}\rule{\textwidth}{1.2pt}}
\endgroup
\clearpage
"""
    for k, v in (("@SERIES@", meta["series"]), ("@TITLE@", meta["title"]),
                 ("@SUBTITLE@", meta["subtitle"]), ("@AUTHOR@", meta["author"]),
                 ("@PROGRAM@", meta["program"]), ("@EDITION@", meta["edition"]),
                 ("@COLOPHON@", meta["colophon"])):
        title_page = title_page.replace(k, v)
    A(title_page)

    A(r"""\clearpage
\tableofcontents
\clearpage
""")

    code_buf = []

    def flush_code():
        nonlocal code_buf
        if code_buf:
            body = "\\newline ".join(
                tex_escape(line).replace("  ", "\\;\\;") for line in code_buf)
            A("\\codeblock{%s}" % body)
            code_buf = []

    for kind, payload in blocks:
        if kind == "h1":
            flush_code()
            t = payload
            A("\\chapter*{%s}\\addcontentsline{toc}{chapter}{%s}" % (tex_escape(t), tex_escape(t)))
            A("\\markboth{%s}{}" % tex_escape(t))
        elif kind == "h2":
            flush_code()
            t = payload
            A("\\section*{%s}\\addcontentsline{toc}{section}{%s}" % (tex_escape(t), tex_escape(t)))
        elif kind == "p":
            if isinstance(payload, tuple):
                txt, imgs = payload
                flush_code()
                for base in imgs:
                    A("\\begin{center}\\includegraphics[width=0.86\\textwidth]{media/%s/%s}\\end{center}"
                      % (name, base))
                A(tex_body(txt))
                continue
            t = payload
            if looks_code(t):
                code_buf.append(t)
                continue
            flush_code()
            A(tex_body(t))
        elif kind == "img":
            flush_code()
            for base in payload:
                A("\\begin{center}\\includegraphics[width=0.9\\textwidth]{media/%s/%s}\\end{center}"
                  % (name, base))
        elif kind == "tbl":
            flush_code()
            rows = payload
            ncol = max(len(r) for r in rows)
            A("\\begin{center}\\small")
            A("\\begin{tabular}{" + "l" * ncol + "}")
            A("\\toprule")
            for ri, r in enumerate(rows):
                cells = [tex_body(c) for c in r] + [""] * (ncol - len(r))
                A(" & ".join(cells) + r" \\")
                if ri == 0:
                    A("\\midrule")
            A("\\bottomrule")
            A("\\end{tabular}\\end{center}")
        elif kind == "box":
            flush_code()
            A("\\callout{%s}" % tex_body(payload))
        elif kind == "gap":
            pass

    flush_code()
    A("\\end{document}")
    return "\n".join(out)

# ---------------------------------------------------------------- main
def compile_pdf(tex_path):
    for eng in ("tectonic", "xelatex"):
        if shutil.which(eng) is None:
            continue
        outdir = os.path.dirname(tex_path)
        if eng == "tectonic":
            cmd = [eng, "-X", "compile", "-o", outdir, tex_path]
        else:
            cmd = [eng, "-interaction=nonstopmode", "-output-directory", outdir, tex_path]
        print("compiling with", eng, "...")
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=1200, cwd=outdir)
        except subprocess.TimeoutExpired:
            print("  timeout")
            return False
        pdf = tex_path[:-4] + ".pdf"
        if os.path.exists(pdf):
            print(f"  OK -> {pdf} ({os.path.getsize(pdf):,} bytes)")
            return True
        tail = (r.stdout or "") + (r.stderr or "")
        print("  failed:", tail[-1500:])
        return False
    print("  no TeX engine found — the .tex is left for manual compilation")
    return False

def gen(name, compile_=True):
    blocks, media_dir = build_model(name)
    tex = emit_latex(name, META[name], blocks)
    os.makedirs(TEX_DIR, exist_ok=True)
    out = os.path.join(TEX_DIR, name + ".tex")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(tex)
    print(f"wrote {out} ({len(tex):,} chars)")
    if compile_:
        compile_pdf(out)

def main():
    argv = [a for a in sys.argv[1:] if a != "--no-compile"]
    compile_ = "--no-compile" not in sys.argv[1:]
    args = argv or ["all"]
    names = NAMES if args == ["all"] else args
    for n in names:
        if n not in NAMES:
            print("unknown edition:", n)
            sys.exit(2)
        gen(n, compile_=compile_)

if __name__ == "__main__":
    main()
