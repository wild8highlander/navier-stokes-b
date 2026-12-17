#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""Generate the B-BRIDGE monographs as LaTeX (EN + RU) — the «Archive» edition.

Usage (from the research_b_bridge root):
    python3 monograph/generators/generate_tex.py EN      # writes .tex + compiles
    python3 monograph/generators/generate_tex.py RU
    python3 monograph/generators/generate_tex.py all

The output imitates a classical scanned monograph as hosted on archive.org:
a cautious 19th-century-style scientific book — restrained title page with
rules, series line, roman-numeral preface, (sub)sections, display equations,
booktabs tables, footnotes-free sober typography, and a real bibliography.

Compilation: XeLaTeX route via tectonic (self-contained TeX). The generator
writes monograph/tex/B-BRIDGE_monograph_<ED>_archive.tex, then runs
    tectonic -o <outdir> <tex>
if a tectonic/pdflatex engine is available; otherwise it leaves the .tex.

Mapping from the content JSON:
  * PART / MAJOR headings   -> \chapter* + TOC line + \part-like spread
  * Chapter N               -> \chapter (numbered)
  * N.M. subheads           -> \section* (unnumbered, in TOC at depth 1)
  * Appendix X.             -> \appendix \chapter (A, B, C…)
  * display formulas (lines that are mostly math) -> \[ … \]
  * inline X_y tokens       -> math subscripts $X_y$
  * math-ish glyphs (⟨⟩ ↦ ∇ ∈ ∝ ⟡ →) -> LaTeX math commands
  * tables                  -> booktabs (toprule/midrule/bottomrule)
  * callouts                -> mdframed-free framed box (tcolorbox-free)
  * bibliography appendix F -> thebibography environment, \cite keys

Sources:
    monograph/content/content_<ED>.json, img_sizes_<ED>.json, media/,
    monograph/covers/B-BRIDGE_cover_<ED>_book.jpg (title page vignette art)
"""
import json
import os
import re
import shutil
import subprocess
import unicodedata
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
MONO = os.path.join(ROOT, "monograph")
TEX_DIR = os.path.join(MONO, "tex")

RE_PART = re.compile(r"^(PART|ЧАСТЬ)\s+(\S+)")
RE_MAJOR = re.compile(r"^(INTRODUCTION|CONCLUSION|APPENDICES|EPILOGUE|ВВЕДЕНИЕ|ЗАКЛЮЧЕНИЕ|ПРИЛОЖЕНИЯ|ЭПИЛОГ)$")
# chapter numbers may be multi-part ("Глава 0.1."); the number is kept VERBATIM in
# the heading, because the prose cross-references chapters by these source numbers
RE_CHAPTER = re.compile(r"^(Chapter|Глава)\s+(\d+(?:\.\d+)*).?\s*(.*)")
RE_SUBHEAD = re.compile(r"^(\d+)\.(\d+)\.?\s+(.*)")
RE_APPENDIX = re.compile(r"^(Appendix|Приложение)\s+([A-H])\.\s*(.*)")
RE_TBL_CAP = re.compile(r"^(Table|Таблица)\s+(\d+)")
RE_FIG_CAP = re.compile(r"^(Fig\.|Рис\.)\s*(\d+)")
RE_CALLOUT = re.compile(r"^(ESTABLISHED IN|УСТАНОВЛЕНО В|УТВЕРЖДЕНО В)")
RE_TOK = re.compile(r"\b([A-Za-zΑ-Ωα-ω]+(?:_[A-Za-zΑ-Ωα-ω0-9]+)+)\b")
RE_MATHISH = re.compile(r"[=≈⟨⟩∑√×·^_∇∈∝⟡↦→]")
# a paragraph is a display formula if it is short and mostly math symbols
RE_DISPLAY = re.compile(r"^[^a-zA-Zа-яА-Я]{0,6}.*[=≈⟨⟩∑√×·^_∇∈∝⟡↦→].*$")

S = {
    "EN": {
        "lang": "english",
        "title": "The Bridge over $b$",
        "subtitle": ("Geometric closure of the Smagorinsky and Kolmogorov "
                     "constants of turbulence"),
        "series": "RESEARCH COL SMAR · MONOGRAPH SERIES B",
        "author": "Iskhak K. Isaev",
        "publisher": "b-bridge repository edition",
        "toc": "CONTENTS",
        "preface": "PREFACE",
        "biblio_title": "BIBLIOGRAPHY",
        "repo_docs": "Repository documents.",
        "colophon": ("Set by \\TeX{} and compiled with XeLaTeX (tectonic) from the "
                     "pinned protocol environment of the research\\_b\\_bridge "
                     "repository. Electronic edition of 2026-12-18."),
        "part": "PART",
        "appx": "APPENDIX",
        "preface_text": (
            "This volume collects the b-bridge research programme in one place: "
            "a single geometric constant, $b = 1/(4\\pi + 2\\sqrt{3}) \\approx 0.06238$, "
            "set by the build of the rotation operator, and the attempt to read the two "
            "empirical constants of turbulence out of it. The Smagorinsky constant is "
            "reached by the amplitude route, the Kolmogorov constant by the sign-bearing "
            "route, and the whole derivation is arranged as a ladder of studies, each "
            "closed by a pre-registered protocol with machine-checked gates. Nothing in "
            "the book is asserted from taste: every printed number is either a theorem "
            "with a machine proof or a measurement with a pinned protocol, and the "
            "claims ledger of the repository re-derives all of them on demand.",
            "The reading discipline is the same as the working discipline of the "
            "module. Theorems and measurements are typographically distinct; every "
            "deviation from a registered band is filed and printed, not erased; the "
            "state of the flow travels with every number as a passport. Three honest "
            "negative outcomes — the viscosity ladder, the resolved $96^3$ budget and "
            "the first-order R7 balance — are kept in the text precisely because they "
            "carry the diagnosis forward and define the next designs.",
            "The electronic edition is reproducible end to end: the protocols carry "
            "the SHA-256 of the sources that produced them, reruns are bitwise "
            "identical, and the repository engine re-verifies every claim in minutes "
            "on one machine. The reader who wishes to check a single number of this "
            "book may do so without trusting the authors; the web laboratory that "
            "ships with the module makes the same machinery usable from a browser."),
    },
    "RU": {
        "lang": "russian",
        "title": "Мост через $b$",
        "subtitle": ("Геометрическое замыкание констант Смагоринского "
                     "и Колмогорова турбулентности"),
        "series": "RESEARCH COL SMAR · СЕРИЯ МОНОГРАФИЙ B",
        "author": "И.~К. Исаев",
        "publisher": "издание репозитория b-bridge",
        "toc": "СОДЕРЖАНИЕ",
        "preface": "ПРЕДИСЛОВИЕ",
        "biblio_title": "СПИСОК ЛИТЕРАТУРЫ",
        "repo_docs": "Документы репозитория.",
        "colophon": ("Набрано в \\TeX{} и сверстано XeLaTeX (tectonic) на закреплённой "
                     "протокольной среде репозитория research\\_b\\_bridge. "
                     "Электронное издание от 18.12.2026."),
        "part": "ЧАСТЬ",
        "appx": "ПРИЛОЖЕНИЕ",
        "preface_text": (
            "Этот том собирает исследовательскую программу b-bridge под одной "
            "обложкой: единственная геометрическая константа "
            "$b = 1/(4\\pi + 2\\sqrt{3}) \\approx 0{,}06238$, заданная строением "
            "оператора вращения, и попытка прочесть из неё два эмпирических числа "
            "турбулентности. Константа Смагоринского достигается амплитудным "
            "маршрутом, константа Колмогорова — знаковым маршрутом, и весь вывод "
            "устроен лестницей исследований, каждое из которых закрыто "
            "предрегистрированным протоколом с машинной проверкой ворот. Ничто в "
            "книге не утверждается по вкусу: каждое напечатанное число — теорема с "
            "машинной проверкой или измерение с закреплённым протоколом, и реестр "
            "утверждений репозитория выводит их заново по требованию.",
            "Дисциплина чтения здесь совпадает с дисциплиной работы модуля. "
            "Теоремы и измерения различаются наборно; каждое отклонение от "
            "зарегистрированной полосы подшивается и печатается, а не стирается; "
            "состояние потока путешествует вместе с числом как паспорт. Три честных "
            "отрицательных итога — лестница вязкости, бюджет разрешённой $96^3$ "
            "сетки и баланс первого порядка R7 — оставлены в тексте именно потому, "
            "что они несут диагноз вперёд и определяют следующие дизайны.",
            "Электронное издание воспроизводимо от конца до конца: протоколы несут "
            "SHA-256 источников, их породивших, перезапуски побитово идентичны, и "
            "движок репозитория перепроверяет каждое утверждение за минуты на одной "
            "машине. Читатель, желающий проверить отдельное число этой книги, может "
            "сделать это, не доверяя авторам; веб-лаборатория, идущая с модулем, "
            "делает ту же механику доступной из браузера."),
    },
}

# ordered bibliography entries (Appendix F), with cite keys
BIBLIO = [
    ("lilly1967",
     "Lilly, D.~K. The representation of small-scale turbulence in numerical "
     "simulation experiments // Proc. IBM Scientific Computing Symposium on "
     "Environmental Sciences. — 1967. — P. 195--210."),
    ("smagorinsky1963",
     "Smagorinsky, J. General circulation experiments with the primitive "
     "equations. I. The basic experiment // Mon. Wea. Rev. — 1963. — Vol.~91. "
     "— P. 99--164."),
    ("germano1991",
     "Germano, M., Piomelli, U., Moin, P., Cabot, W.~H. A dynamic subgrid-scale "
     "eddy viscosity model // Phys. Fluids A. — 1991. — Vol.~3. — P. 1760--1765."),
    ("clark1979",
     "Clark, R.~A., Ferziger, J.~H., Reynolds, W.~C. Evaluation of subgrid-scale "
     "models using an accurately simulated turbulent flow // J. Fluid Mech. — "
     "1979. — Vol.~91. — P. 1--16."),
    ("betchov1956",
     "Betchov, R. An inequality concerning the production of vorticity in "
     "isotropic turbulence // J. Fluid Mech. — 1956. — Vol.~1. — P. 497--504."),
    ("kolmogorov1941",
     "Kolmogorov, A.~N. The local structure of turbulence in incompressible "
     "viscous fluid for very large Reynolds numbers // Dokl. Akad. Nauk SSSR. — "
     "1941. — Vol.~30. — P. 299--303."),
    ("obukhov1941",
     "Obukhov, A.~M. On the distribution of energy in the spectrum of turbulent "
     "flow // Dokl. Akad. Nauk SSSR. — 1941. — Vol.~32. — P. 22--26."),
    ("millionshchikov1941",
     "Millionshchikov, M.~D. On the theory of homogeneous isotropic turbulence "
     "// Dokl. Akad. Nauk SSSR. — 1941. — Vol.~32. — P. 615--618."),
    ("pope2000",
     "Pope, S.~B. Turbulent Flows. — Cambridge: Cambridge University Press, "
     "2000."),
    ("sagaut2006",
     "Sagaut, P. Large Eddy Simulation for Incompressible Flows. — Berlin: "
     "Springer, 2006."),
    ("meneveau2000",
     "Meneveau, C., Katz, J. Scale-invariance and turbulence models for "
     "large-eddy simulation // Annu. Rev. Fluid Mech. — 2000. — Vol.~32. — "
     "P. 1--32."),
    ("monin1975",
     "Monin, A.~S., Yaglom, A.~M. Statistical Fluid Mechanics: Mechanics of "
     "Turbulence. — Cambridge: MIT Press, 1975."),
    ("landau1987",
     "Landau, L.~D., Lifshitz, E.~M. Fluid Mechanics. — Oxford: Pergamon "
     "Press, 1987."),
    ("frisch1995",
     "Frisch, U. Turbulence: The Legacy of A.~N. Kolmogorov. — Cambridge: "
     "Cambridge University Press, 1995."),
]


def tex_escape(s):
    """Escape literal text for LaTeX (before math pass)."""
    repl = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
            "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
            "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    # escape backslash first via split to avoid double-escaping
    s = s.replace("\\", "\x00")
    for k, v in repl.items():
        if k != "\\":
            s = s.replace(k, v)
    return s.replace("\x00", r"\textbackslash{}")


MATH_MAP = {
    "⟨": r"\langle ", "⟩": r"\rangle ", "∑": r"\sum ", "√": r"\sqrt ",
    "×": r"\times ", "·": r"\cdot ", "∇": r"\nabla ", "∈": r"\in ",
    "∝": r"\propto ", "⟡": r"\ballotx ", "→": r"\rightarrow ",
    "≈": r"\approx ", "−": "-", "–": "--", "—": "---",
    "⁰": "^0", "¹": "^1", "²": "^2", "³": "^3", "⁴": "^4", "⁵": "^5",
    "⁶": "^6", "⁷": "^7", "⁸": "^8", "⁹": "^9",
    "⁻": "^-", "⁺": "^+", "₀": "_0", "₁": "_1", "₂": "_2", "₃": "_3",
    "θ": r"\theta ", "κ": r"\kappa ", "ν": r"\nu ", "ε": r"\varepsilon ",
    "Δ": r"\Delta ", "Σ": r"\Sigma ", "λ": r"\lambda ", "π": r"\pi ",
    "α": r"\alpha ", "β": r"\beta ", "γ": r"\gamma ", "ω": r"\omega ",
    "⟪": r"\langle\!\langle ", "⟫": r"\rangle\!\rangle ",
}


def mathify(s):
    """Convert a mostly-math fragment into LaTeX math body (no $)."""
    s = tex_escape(s)
    # unicode math -> commands
    for k, v in MATH_MAP.items():
        s = s.replace(k, v)
    # X_y tokens -> X_y
    s = RE_TOK.sub(lambda m: m.group(1).replace("_", "_"), s)
    # bare ^abc after digits stays; protect asterisks
    s = s.replace("^(?!", "^")  # literal, no-op to keep regex explicit
    return s


# ---------------------------------------------------------------- textify
# One clean pipeline. Invariants:
#   1) every $...$ group is well-formed LaTeX math (balanced braces, \sqrt{..})
#   2) prose is never inside math
#   3) no \textasciicircum / raw ^ / unicode minus survive in math

SUPER = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "0123456789+-")
SUPER_P = str.maketrans("⁽⁾⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻", "()0123456789+-")
SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉₊₋", "0123456789+-")
SIMPLE_OPS = {"=": "=", "≈": "\\approx", "≤": "\\le", "≥": "\\ge",
              "→": "\\to", "∈": "\\in", "∝": "\\propto", "∑": "\\sum",
              "∇": "\\nabla", "×": "\\times", "·": "\\cdot", "⟡": "\\ballotx"}
GREEK_MAP = {"θ": "\\theta", "κ": "\\kappa", "ν": "\\nu", "ε": "\\varepsilon",
             "Δ": "\\Delta", "Σ": "\\Sigma", "λ": "\\lambda", "π": "\\pi",
             "α": "\\alpha", "β": "\\beta", "γ": "\\gamma", "ω": "\\omega"}

# Whole-formula patterns: compact glyph-anchored; sorted longest-first.
FORMULAS = [
    # 1/(4π + 2√3)
    (re.compile(r"1/\(4π ?\+ ?2√3\)"),
     lambda m: "\\frac{1}{4\\pi + 2\\sqrt{3}}"),
    # X^(exp) or X(s)^(exp) or X_y(s)^(exp) — token with paren power
    (re.compile(r"([A-Za-zΑ-Ωα-ω][A-Za-zΑ-Ωα-ω0-9_]{0,10}"
                r"(?:\([A-Za-z0-9_, ]{0,8}\))?)"
                r"\^\(([−+0-9./eE]{1,12})\)"),
     lambda m: _frag(m.group(1)) + "^{" + m.group(2).translate(SUPER).replace("−", "-") + "}"),
    # X^Token (caret + bare token, not paren): b^2, kappa^G, κ^DNS
    (re.compile(r"([A-Za-zΑ-Ωα-ω][A-Za-zΑ-Ωα-ω0-9_]{0,10})"
                r"\^([A-Za-zΑ-Ωα-ω0-9]{1,12})"
                r"(?![\w(])"),
     lambda m: _frag(m.group(1)) + "^{" + m.group(2) + "}"),
    # ⟨…⟩^(exp) — braket with power, BEFORE the plain braket pass
    (re.compile(r"⟨([^⟨⟩]{1,50})⟩\^\(([−+0-9./eE]{1,12})\)"),
     lambda m: "\\langle " + _frag(m.group(1)) + "\\rangle^{"
              + m.group(2).translate(SUPER).replace("−", "-") + "}"),
    # ⟨…⟩ and ⟪…⟫
    (re.compile(r"⟨([^⟨⟩]{1,50})⟩"),
     lambda m: "\\langle " + _frag(m.group(1)) + "\\rangle"),
    (re.compile(r"⟪([^⟪⟫]{1,50})⟫"),
     lambda m: "\\langle\\!\\langle " + _frag(m.group(1)) + "\\rangle\\!\\rangle"),
    # √X / √X(s) / √(…)
    (re.compile(r"√\(([−0-9A-Za-zb.+ ]{1,16})\)"),
     lambda m: "\\sqrt{" + m.group(1).replace("−", "-") + "}"),
    (re.compile(r"√([A-Za-zΑ-Ωα-ω0-9_]{1,12}(?:\([A-Za-z0-9_, ]{0,10}\))?)"),
     lambda m: "\\sqrt{" + m.group(1) + "}"),
    # 10⁻¹⁴ style: digits with unicode superscript cluster
    (re.compile(r"(\d+(?:\.\d+)?)([⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]{1,6})"),
     lambda m: m.group(1) + "^{" + m.group(2).translate(SUPER) + "}"),
    # π² etc: greek + unicode superscript
    (re.compile(r"([θκνεΔΣλπλαβγω])([⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]{1,4})"),
     lambda m: GREEK_MAP[m.group(1)] + "^{" + m.group(2).translate(SUPER) + "}"),
    # X_y tokens
    (re.compile(r"\b([A-Za-zΑ-Ωα-ω][A-Za-zΑ-Ωα-ω0-9]*_[A-Za-zΑ-Ωα-ω0-9]{1,8})\b"),
     lambda m: _frag(m.group(1))),
    # closing bracket / ) or ] / followed by ^(exp):  ⟩^(3/2), B(s)]^(−2/3)
    (re.compile(r"([A-Za-z0-9_)\]]|\rangle|\})\^\(([−+0-9./eE]{1,12})\)"),
     lambda m: _frag(m.group(1)) + "^{" + m.group(2).translate(SUPER).replace("−", "-") + "}"),
    # single greek letter
    (re.compile(r"([θκνεΔΣλπλαβγω])(?![a-zA-Z])"),
     lambda m: GREEK_MAP[m.group(1)]),
]

# tiny fragments appended to formula groups: =, ≈, number, greek…
REL = re.compile(r"^(=|≈|≤|≥|→|∈|∝|-?\d+(?:\.\d+)?(?:\s*·\s*10\^\{-?[0-9]+\})?|"
                 r"[θκνεΔΣλπλαβγω]|\\bar\{S\}|\{[^{}]*\}|\\[a-zA-Z]+)$")


def _frag(x):
    """Compact math fragment -> LaTeX body (no spaces injected)."""
    s = x.replace("S̄", "\\bar{S}")
    s = s.translate(SUPER)  # unicode superscripts -> ^{d}
    s = re.sub(r"\^([0-9])(?![0-9}])", r"^{\1}", s)
    for gk, gv in GREEK_MAP.items():
        s = s.replace(gk, gv + " ")
    s = s.replace("·", "\\cdot ").replace("×", "\\times ").replace("−", "-")
    s = re.sub(r"\\cdot([A-Za-z\\])", r"\\cdot \\1", s)
    s = re.sub(r"([A-Za-z])_([A-Za-z0-9]{1,8})\b", r"\1_{\2}", s)
    return s


def _is_mathish(segment):
    """A segment (between two $ groups) qualifies as glue if it is a relation,
    a number, or a single math word — else it stays literal."""
    t = segment.strip()
    return bool(t) and bool(REL.match(t))


def textify(text):
    """Deterministic two-phase conversion.
    Phase 1: extract whole formulas (glyph-anchored patterns) to placeholders.
    Phase 2: scan the remaining text char-by-char; attach short mathish glue
    (=, ≈, numbers, lone greek) to neighboring formula placeholders; escape
    everything else literally."""
    s = text
    slots = []

    # ---- phase 1: formulas
    for pat, fn in FORMULAS:
        out, last = [], 0
        for m in pat.finditer(s):
            body = fn(m)
            if not body:
                continue
            out.append(s[last:m.start()])
            slots.append("$" + body.strip() + "$")
            out.append("\x02%d\x03" % (len(slots) - 1))
            last = m.end()
        out.append(s[last:])
        s = "".join(out)

    # ---- phase 2: literal residue with mathish glue
    res, i, n = [], 0, len(s)
    lit = []
    def flush():
        if lit:
            res.append(tex_escape("".join(lit)))
            lit.clear()
    while i < n:
        ch = s[i]
        # placeholder?
        if ch == "\x02":
            m = re.match(r"\x02(\d+)\x03", s[i:])
            flush()
            res.append(slots[int(m.group(1))])
            i += m.end()
            continue
        # mathish glue: relation op or compact number, alone between prose
        if ch in SIMPLE_OPS:
            flush()
            res.append("$" + SIMPLE_OPS[ch] + "$")
            i += 1
            continue
        m = re.match(r"[-+]?\d+(?:[.,]\d+)?(?:[ \u00a0]?\d{1,3})*"
                     r"(?:\s*·\s*10\^\{-?[0-9]+\})?", s[i:])
        if m and (i == 0 or s[i-1] in " \x02\x03(—–-"):
            # number, but only standalone-ish numbers become math glue if a
            # formula sits adjacent; else keep literal (years, counts, ids)
            end = i + m.end()
            nxt = s[end:end+1]
            if nxt in "\x02\x03":
                flush()
                res.append("$" + m.group(0).replace("·", "\\cdot ").strip() + "$")
                i += m.end()
                continue
        lit.append(ch)
        i += 1
    flush()
    s = "".join(res)

    # ---- phase 3: merge $a$$b$ and absorb glue $=$ between two formulas
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"\$([^$]*)\$\$([^$]*)\$", r"$\1\2$", s)
        s = re.sub(r"\$([^$]*)\$\s*(=|\\approx|\\le|\\ge|\\to|\\in|\\propto|"
                   r"\\cdot|\\times)\s*\$([^$]*)\$",
                   r"$\1 \2 \3$", s)
    # unicode minus inside math groups + \cdot spacing normalization
    def _norm_math(m):
        body = m.group(1).replace("−", "-")
        body = re.sub(r"\\cdot(?=[A-Za-z\\\[]) ", "", body) or body
        body = re.sub(r"\\cdot(?=[A-Za-z\\\[])", r"\\cdot ", body)
        body = re.sub(r"\\sqrt(?![A-Za-z{])", r"\\sqrt{\\,}", body)
        return "$" + body + "$"
    s = re.sub(r"\$([^$]*)\$", _norm_math, s)

    # ---- phase 4 (sweeper): stray math glyphs in literal text -> tiny $..$ groups.
    # Split on $, process only literal (even) parts. Safe because each mapped
    # glyph renders correctly alone in math mode.
    parts = s.split("$")
    for i in range(0, len(parts), 2):
        lit = parts[i]
        # π², ε³ — greek+superscript
        lit = re.sub(r"([θκνεΔΣλπλαβγω])([⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]{1,4})",
                     lambda m: "$" + GREEK_MAP[m.group(1)] + "^{"
                     + m.group(2).translate(SUPER) + "}$", lit)
        # lone greek letters
        lit = re.sub(r"[θκνεΔΣλπλαβγω]",
                     lambda m: "$" + GREEK_MAP[m.group(0)] + "$", lit)
        # unicode superscript/subscript digits after word chars: X², Xₖ
        lit = re.sub(r"([^\s⁽¹²³⁴⁵⁶⁷⁸⁹⁺⁻])([⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]{1,4})",
                     lambda m: m.group(1) + "$^{" + m.group(2).translate(SUPER) + "}$", lit)
        # subscript digit clusters after a char: X₀, u₂, S̄_ij etc.
        lit = re.sub(r"([^\s₀₁₂₃₄₅₆₇₈₉])([₀₁₂₃₄₅₆₇₈₉]{1,4})",
                     lambda m: m.group(1) + "$_{" + m.group(2).translate(SUB) + "}$", lit)
        # superscript parens/digits: X⁽⁾, X²
        lit = re.sub(r"([^\s⁽¹²³⁴⁵⁶⁷⁸⁹⁺⁻])([⁽⁾⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]{1,6})",
                     lambda m: m.group(1) + "$^{" + m.group(2).translate(SUPER_P) + "}$", lit)
        # wide char map: single glyphs with unambiguous LaTeX
        GM = {"⟨": "\\langle ", "⟩": "\\rangle ", "∑": "\\sum ", "√": "\\sqrt ",
              "×": "\\times ", "·": "\\cdot ", "∇": "\\nabla ", "∈": "\\in ",
              "∝": "\\propto ", "⟡": "\\ballotx ", "↦": "\\mapsto ", "→": "\\to ",
              "≈": "\\approx ", "≤": "\\le ", "≥": "\\ge ", "±": "\\pm ",
              "⊥": "\\perp ", "∂": "\\partial ", "∫": "\\int ", "′": "'",
              "≳": "\\gtrsim ", "⟹": "\\Longrightarrow ", "∥": "\\parallel ",
              "Λ": "\\Lambda ", "Ω": "\\Omega ", "Γ": "\\Gamma ", "η": "\\eta ",
              "ū": "\\bar{u}", "·": "\\cdot "}
        lit = re.sub(r"[⟨⟩∑√×·∇∈∝⟡↦→≈≤≥±⊥∂∫′≳⟹∥ΛΩΓηū]",
                     lambda m: "$" + GM[m.group(0)] + "$", lit)
        # script bold letters (U+1D4D5..U+1D508 etc.) -> \mathcal
        lit = re.sub(r"[𝓐-𝓩]", lambda m: "$\\mathcal{" + chr(ord(m.group(0))-0x1D438) + "}$", lit) if False else lit
        for src, dst in (("𝓛", "$\\mathcal{L}$"), ("𝓖", "$\\mathcal{G}$"),
                         ("𝒮", "$\\mathcal{S}$"), ("ℒ", "$\\mathcal{L}$"),
                         ("ℱ", "$\\mathcal{F}$"), ("ℬ", "$\\mathcal{B}$"),
                         ("ℋ", "$\\mathcal{H}$"), ("ℛ", "$\\mathcal{R}$"),
                         ("ℰ", "$\\mathcal{E}$"), ("ℳ", "$\\mathcal{M}$"),
                         ("ℜ", "$\\Re$"), ("ℑ", "$\\Im$"),
                         ("×", "$\\times$")):
            lit = lit.replace(src, dst)
        # combining tilde over a letter: X̃ -> \tilde{X}
        lit = re.sub(r"(\S)\u0303", lambda m: "$\\tilde{" + m.group(1) + "}$", lit)
        # combining hat: X̂ -> \hat{X}
        lit = re.sub(r"(\S)\u0302", lambda m: "$\\hat{" + m.group(1) + "}$", lit)
        parts[i] = lit
    s = "$".join(parts)
    # final re-merge pass (glue may now sit between formulas)
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"\$([^$]*)\$\$([^$]*)\$", r"$\1\2$", s)
    # bare commands in LITERAL parts -> wrap in math; walk with escape-aware
    # toggling so escaped \$ does not shift parity
    out = []
    lit = []
    in_math = False
    k = 0
    while k < len(s):
        ch = s[k]
        if ch == "\\" and k + 1 < len(s):
            lit.append(s[k:k+2]); k += 2; continue
        if ch == "$":
            out.append("".join(lit) if not in_math else "$"+"".join(lit)+"$")
            lit = []
            in_math = not in_math
            out.append("$" if in_math else "$")
            k += 1
            # simpler: rebuild below
            lit = []
            continue
        lit.append(ch); k += 1
    # cleaner rebuild: escape-aware segmentation
    buf = []
    segs = []
    i2 = 0
    in_math = False
    while i2 < len(s):
        ch = s[i2]
        if ch == "\\" and i2 + 1 < len(s):
            buf.append(s[i2:i2+2]); i2 += 2; continue
        if ch == "$":
            segs.append((in_math, "".join(buf))); buf = []
            in_math = not in_math
            i2 += 1; continue
        buf.append(ch); i2 += 1
    segs.append((in_math, "".join(buf)))
    fixed = []
    for is_math, seg in segs:
        if is_math:
            fixed.append("$" + seg + "$")
        else:
            for cmd in ("\\cdot", "\\times", "\\ge", "\\le", "\\approx", "\\to",
                        "\\in", "\\propto", "\\langle", "\\rangle", "\\sqrt",
                        "\\sum", "\\nabla", "\\pm", "\\perp", "\\partial",
                        "\\int", "\\gtrsim", "\\parallel"):
                seg = re.sub(re.escape(cmd) + r"(?![a-zA-Z])",
                             lambda m, cmd=cmd: "$" + cmd + "$", seg)
            seg = seg.replace("\u2212", "-")
            fixed.append(seg)
    s = "".join(fixed)
    prev = None
    while prev != s:
        prev = s
        s = re.sub(r"\$([^$]*)\$\$([^$]*)\$", r"$\1\2$", s)
    # final normalization INSIDE math groups: sqrt brace guard, cdot spacing,
    # unicode minus
    def _final_math(m):
        body = m.group(1).replace("−", "-")
        body = re.sub(r"\\sqrt\s*(?![A-Za-z{])", r"\\sqrt{\\,}", body)
        body = re.sub(r"\\cdot(?=[A-Za-z\\[])", r"\\cdot ", body)
        body = re.sub(r"\\times(?=[A-Za-z])", r"\\times ", body)
        body = re.sub(r"[𝓐-𝓩]", lambda m: "\\mathcal{" + chr(ord(m.group(0))-0x1D4D0+ord("A")) + "}", body)
        for src, dst in (("\u2202", "\\partial "), ("\u2212", "-"),
                         ("\u210f", "\\hbar ")):
            body = body.replace(src, dst)
        body = re.sub(r"([A-Za-z0-9)\]])\s*([⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁽⁾]{1,6})",
                     lambda m: m.group(1) + "^{" + m.group(2).translate(SUPER_P) + "}", body)
        body = re.sub(r"([A-Za-z0-9)\]])\s*([₀₁₂₃₄₅₆₇₈₉]{1,6})",
                     lambda m: m.group(1) + "_{" + m.group(2).translate(SUB) + "}", body)
        # bare clusters anywhere
        body = re.sub(r"[₀₁₂₃₄₅₆₇₈₉]{1,6}",
                     lambda m: "_{" + m.group(0).translate(SUB) + "}", body)
        body = re.sub(r"[⁽⁾⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻]{1,6}",
                     lambda m: "^{" + m.group(0).translate(SUPER_P) + "}", body)
        # NFKD last resort for exotic chars inside math
        body = "".join(c if ord(c) < 0x2000 else unicodedata.normalize("NFKD", c)
                       for c in body)
        return "$" + body + "$"
    s = re.sub(r"\$([^$]*)\$", _final_math, s)
    # literal-side NFKD safety net
    parts = s.split("$")
    for i in range(0, len(parts), 2):
        parts[i] = "".join(c if ord(c) < 0x2000 else unicodedata.normalize("NFKD", c)
                           for c in parts[i])
        parts[i] = re.sub(r"\S[\u0300-\u036f]", lambda m: m.group(0)[0], parts[i])
        parts[i] = re.sub(r"[\u0300-\u036f]", "", parts[i])
    s = "$".join(parts)
    # safety net: resolve any leftover placeholders (embedded captures)
    s = re.sub(r"\x02(\d+)\x03",
               lambda mm: slots[int(mm.group(1))][1:-1] if int(mm.group(1)) < len(slots) else "",
               s)
    s = s.replace("\x02", "").replace("\x03", "")
    return s


def is_display(text):
    """Display formula if short and math-heavy."""
    t = text.strip()
    if len(t) > 220:
        return False
    if "\n" in t.strip():
        return False
    letters = len(re.findall(r"[a-zA-Zа-яА-Я]", t))
    symbols = len(re.findall(r"[=≈⟨⟩∑√×·^_∇∈∝⟡↦→]", t))
    return symbols >= 3 and letters <= len(t) * 0.55


def display_math(text):
    body = mathify(text.strip())
    return "\\begin{equation*}\n" + body + "\n\\end{equation*}\n"


# --------------------------------------------------------------- tables
def table_to_booktabs(item):
    rows = item["rows"]
    ncol = max(len(r) for r in rows)
    cw = 0.92 / max(ncol, 1)
    colspec = "".join("p{%.2f\\linewidth}" % cw for _ in range(ncol))
    out = ["\\begin{center}\\small",
           "\\begin{tabular}{" + colspec + "}",
           "\\toprule"]
    for ri, row in enumerate(rows):
        cells = [textify(str(c)) if c else "" for c in row]
        cells += [""] * (ncol - len(cells))
        out.append(" & ".join(cells) + " \\\\")
        # \midrule only after a header row when more rows follow
        if ri == 0 and len(rows) > 1:
            out.append("\\midrule")
    out.append("\\bottomrule")
    out.append("\\end{tabular}\\end{center}\n")
    return "\n".join(out)


def callout_to_fbox(text):
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    body = " \\\\\n".join(textify(l) for l in lines)
    return ("\\begin{center}\n\\fbox{\\parbox{0.92\\linewidth}{\\small\\sffamily\n"
            + body + "\n}}\n\\end{center}\n")


def cell_single_block(item, ed):
    """A 1x1 plate: part opener, major heading, callout, or statement."""
    cell = item["rows"][0][0]
    lines = [l.strip() for l in cell.split("\n") if l.strip()]
    return lines


# --------------------------------------------------------------- preamble
def preamble(ed):
    L = S[ed]
    ru = "true" if ed == "RU" else "false"
    fonts = """
\\usepackage{fontspec}
\\usepackage{polyglossia}
\\setmainlanguage{%s}
\\setotherlanguage{english}
\\setmainfont{Liberation Serif}[Ligatures=TeX]
\\setsansfont{Liberation Sans}[Ligatures=TeX]
\\setmonofont{Liberation Mono}[Ligatures=TeX]
""" % L["lang"]
    return r"""\documentclass[11pt,a4paper,oneside]{book}
""" + fonts + r"""
\usepackage{amsmath,amssymb}
\usepackage{geometry}
\geometry{a4paper,margin=2.6cm}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{graphicx}
\usepackage[page]{appendix}
\usepackage{fancyhdr}
\usepackage[hidelinks]{hyperref}
\usepackage{microtype}

\newcommand{\ballotx}{\ensuremath{\rotatebox[origin=c]{45}{$\square$}}}

\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0.4pt}
\fancyhead[LE,RO]{\small\itshape """ + L["series"].replace("·", r"\textperiodcentered{}") + r"""}
\fancyfoot[C]{\small\thepage}

\title{""" + L["title"] + r"""}
\author{""" + L["author"] + r"""}
\date{2026}

\begin{document}
"""


def title_page(ed):
    L = S[ed]
    return (
        "\n\\begin{titlepage}\n"
        "\\centering\n"
        "{\\small\\scshape " + L["series"].replace("·", "\\textperiodcentered{}") + "\\par}\n"
        "\\vspace{1.2cm}\n"
        "\\rule{0.72\\linewidth}{0.4pt}\\par\n"
        "\\vspace{0.9cm}\n"
        "{\\LARGE\\bfseries " + L["title"] + "\\par}\n"
        "\\vspace{0.55cm}\n"
        "{\\large\\itshape " + L["subtitle"].replace("_", "\\_") + "\\par}\n"
        "\\vspace{0.9cm}\n"
        "\\rule{0.72\\linewidth}{0.4pt}\\par\n"
        "\\vspace{2.0cm}\n"
        "{\\normalsize " + L["author"] + "\\par}\n"
        "\\vfill\n"
        "{\\small " + L["publisher"].replace("_", "\\_") + ", 2026\\par}\n"
        "\\end{titlepage}\n"
    )


def build(ed):
    items = json.load(open(os.path.join(MONO, "content", f"content_{ed}.json"),
                           encoding="utf-8"))
    L = S[ed]
    os.makedirs(TEX_DIR, exist_ok=True)

    pbs = [i for i, it in enumerate(items) if it["k"] == "p" and it.get("pb")]
    cover_end = pbs[0]
    toc_end = pbs[1] if len(pbs) > 1 else cover_end

    tex = [preamble(ed), title_page(ed)]

    # frontmatter: roman pages
    tex.append("\n\\frontmatter\n")
    tex.append("\\tableofcontents\n")
    tex.append("\n\\cleardoublepage\n\\chapter*{" + L["preface"] + "}\n")
    for para in L["preface_text"]:
        tex.append(textify(para) + "\n\n")

    # find the preface/intro paragraphs between TOC marker and first part
    # mainmatter
    tex.append("\n\\mainmatter\n")

    appendix_letters = "ABCDEFGH"
    appx_idx = 0
    biblio_zone = False
    seen_body = False

    for it in items[toc_end + 1:]:
        if it["k"] == "t":
            rows = it["rows"]
            if len(rows) == 1 and len(rows[0]) == 1:
                lines = cell_single_block(it, ed)
                first = lines[0] if lines else ""
                m = RE_PART.match(first)
                if m:
                    num = m.group(2).rstrip(".")
                    sub = first[m.end():].strip(" .")
                    sub = sub if len(sub) < 100 else ""
                    # starred part: the source numbering is kept verbatim, no
                    # automatic "Part I" counter and no doubled dot
                    pt = textify(f"{L['part']} {num}. {sub}".rstrip())
                    tex.append("\n\\part*{" + pt + "}\n"
                               "\\phantomsection\n"
                               "\\addcontentsline{toc}{part}{" + pt + "}\n")
                    for ln in lines[1:]:
                        tex.append(textify(ln) + "\n\n")
                    continue
                if RE_MAJOR.match(first):
                    tex.append("\n\\chapter*{" + textify(first) + "}\n"
                                "\\phantomsection\n"
                                "\\addcontentsline{toc}{chapter}{" + textify(first) + "}\n")
                    for ln in lines[1:]:
                        tex.append(textify(ln) + "\n\n")
                    continue
                if RE_CALLOUT.match(first):
                    tex.append(callout_to_fbox(cell := rows[0][0]))
                    continue
                # statement plate -> a plain indented block
                for ln in lines:
                    tex.append(textify(ln) + "\n\n")
                continue
            # callout table?
            if len(rows) == 1 and RE_CALLOUT.match(rows[0][0].strip().split("\n")[0]):
                tex.append(callout_to_fbox(rows[0][0]))
                continue
            tex.append(table_to_booktabs(it))
            continue

        text = it["text"]
        t = text.strip()
        if not t:
            continue
        if it.get("pb"):
            tex.append("\\clearpage\n")

        m = RE_CHAPTER.match(t)
        a = RE_APPENDIX.match(t)
        s2 = RE_SUBHEAD.match(t)

        if a:
            letter = a.group(2)
            rest = a.group(3) if a.group(3) else ""
            # appendix F becomes the bibliography chapter
            if "Literature" in t or "Литератур" in t:
                tex.append("\n\\clearpage\n\\chapter*{" + textify(L["biblio_title"]) + "}\n"
                           "\\phantomsection\n"
                           "\\addcontentsline{toc}{chapter}{" + textify(L["biblio_title"]) + "}\n")
                tex.append(bibliography_block(ed, items))
                biblio_zone = True
                continue
            biblio_zone = False
            tex.append("\n\\clearpage\n\\chapter*{" + textify(f"{L['appx']} {letter}. {rest}") + "}\n"
                       "\\phantomsection\n"
                       "\\addcontentsline{toc}{chapter}{" + textify(f"{L['appx']} {letter}. {rest}") + "}\n")
            continue
        if biblio_zone:
            continue  # bibliography printed as a block above
        if m:
            # starred chapter: the source number is kept verbatim ("Глава 0.1.",
            # "Глава 1.", …) because the prose cross-references chapters by these
            # numbers; the automatic counter would shift all of them by four
            ct = textify(t.rstrip())
            tex.append("\n\\chapter*{" + ct + "}\n"
                       "\\phantomsection\n"
                       "\\addcontentsline{toc}{chapter}{" + ct + "}\n")
            continue
        if s2:
            tex.append("\n\\section*{" + textify(t) + "}\n"
                       "\\phantomsection\n"
                       "\\addcontentsline{toc}{section}{" + textify(t) + "}\n")
            continue
        if RE_TBL_CAP.match(t):
            tex.append("\\begin{center}\\small\\bfseries " + textify(t) + "\\end{center}\n")
            continue
        if RE_FIG_CAP.match(t):
            tex.append("\\begin{center}\\small\\itshape " + textify(t) + "\\end{center}\n")
            continue
        if RE_CALLOUT.match(t):
            tex.append(callout_to_fbox(t))
            continue
        if is_display(t):
            tex.append(display_math(t))
            continue
        if it.get("img"):
            name = it["img"].split("/")[-1]
            src = os.path.join(MONO, "media", name)
            if os.path.exists(src):
                dst = os.path.join(TEX_DIR, name)
                if not os.path.exists(dst):
                    shutil.copy(src, dst)
                tex.append("\\begin{center}\\includegraphics[width=0.82\\linewidth]{"
                           + name + "}\\end{center}\n")
            if t and not RE_FIG_CAP.match(t):
                tex.append("\\begin{center}\\small\\itshape " + textify(t) + "\\end{center}\n")
            continue
        # regular paragraph
        tex.append(textify(t) + "\n\n")

    # colophon
    tex.append("\n\\clearpage\n\\begin{center}\\rule{0.4\\linewidth}{0.4pt}\\end{center}\n")
    tex.append("\\begin{center}\\small " + L["colophon"] + "\\end{center}\n")
    tex.append("\n\\end{document}\n")

    out_tex = os.path.join(TEX_DIR, f"B-BRIDGE_monograph_{ed}_archive.tex")
    with open(out_tex, "w", encoding="utf-8") as f:
        f.write("".join(tex))
    print(f"TeX written: {out_tex} ({os.path.getsize(out_tex)//1024} KiB)")
    return out_tex


def bibliography_block(ed, items):
    """Manual bibliography list — a single heading comes from the chapter above,
    so no thebibliography environment (it would print its own second title)."""
    L = S[ed]
    out = ["\\begingroup\\small\n",
           "\\setlength{\\parindent}{0pt}\n"]
    for n, (key, entry) in enumerate(BIBLIO, 1):
        out.append("\\hangindent=1.8em\\hangafter=1 "
                   f"[{n}] {entry}\n\\par\\smallskip\n")
    out.append("\\medskip\n\\textbf{" + textify(L["repo_docs"]).rstrip(".") + ".}\n\n")
    out.append(textify("theory/01--26 — the theoretical documents of the studies; "
                       "docs/DERIVATIONS.md — the derivations D1--D8; "
                       "docs/GLOSSARY.md — the glossary; docs/NUMBERSGUIDE.md — "
                       "the numbers guide; code/ — the pinned engines; data/ — "
                       "the protocols (JSON).") + "\n")
    out.append("\\endgroup\n")
    return "\n".join(out)


def compile_tex(tex_path):
    """Compile with tectonic if present, else pdflatex/xelatex."""
    engines = [e for e in (os.environ.get("TECTONIC", "/tmp/tectonic"),)
               if os.path.exists(e)]
    engines += ["tectonic", "xelatex"]
    outdir = os.path.dirname(tex_path)
    for eng in engines:
        if shutil.which(eng) or os.path.exists(eng):
            cmd = [eng, "-o", outdir, tex_path] if "tectonic" in eng \
                else [eng, "-interaction=nonstopmode", "-output-directory", outdir, tex_path]
            try:
                r = subprocess.run(cmd, capture_output=True, text=True, timeout=900)
                pdf = tex_path.replace(".tex", ".pdf")
                if os.path.exists(pdf) and os.path.getsize(pdf) > 40000:
                    print(f"compiled OK via {eng}: {pdf}")
                    return pdf
                print(f"{eng} failed:\n", r.stdout[-1200:], "\n", r.stderr[-2500:])
            except Exception as e:
                print(f"{eng} error: {e}")
    print("no working LaTeX engine — .tex left for the user")
    return None


def main():
    eds = sys.argv[1:] or ["all"]
    if eds == ["all"]:
        eds = ["EN", "RU"]
    for ed in eds:
        tex_path = build(ed)
        compile_tex(tex_path)


if __name__ == "__main__":
    main()
