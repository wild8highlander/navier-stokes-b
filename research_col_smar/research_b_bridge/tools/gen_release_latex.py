#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""gen_release_latex.py (v2, layout-fix revision) — generate the LaTeX source set
of the b_bridge_release bundle:

  latex/monograph_{en,ru}.tex   — journal-grade article (KOMA scrartcl,
                                  Liberation Serif, real math, breakable claim
                                  boxes, page-breaking long tables)
  latex/slides_{en,ru}.tex      — Beamer twins of the decks
  latex/README.md

v2 fixes over the v1 generator (all layout defects reported in review):

  * real mathematics: the docx pseudo-math (C_s, κ_S, ⟨|S̄|³⟩, 10⁻¹⁴, ^{3/4},
    ω̂×u⊥ …) is converted to genuine LaTeX math by a ~60-rule battery; the
    v1 output dropped 57 glyphs per monograph (⟨⟩ ⁽⁾ ⊥ ∥ ⇒) and printed
    literal "^{3/4}" text;
  * claim boxes (theorem / numerical result / deviation / hypothesis) are
    breakable tcolorbox environments with a colored title bar — the v1 emitted
    single-cell tabularx rows (spec "l") that cannot wrap and ran far outside
    the page;
  * the claims ledger (Table B-1, 98 rows) and the protocol registry (C-1) use
    xltabular and break across pages (v1: one unbreakable float, dozens of
    overfull lines);
  * every multi-column table got ragged-right columns with sensible widths and
    \scriptsize/\small sizing; identifiers break after underscores;
  * babel main language per edition (v1 had Russian as the main language in
    BOTH editions — "Содержание" in the English book, wrong hyphenation);
  * hyperref hidelinks (v1 printed red boxes around every TOC link),
    microtype, \emergencystretch;
  * docx artifacts removed: the "TOC via field codes" note, the broken cover
    table (rendered as a proper centered colophon), orphan Plate captions
    (rendered as ruled plate lines);
  * beamer decks are rebuilt from audited content: no stray overlapping
    shapes (the v1 slides carried duplicated fragments of the "NOT PROVED"
    column on three frames and overflowed the page by 208–257 pt), no
    missing-glyph bullets (✦ ▤), no truncated titles, correct spacing
    ("seed 424242", "after +1600 steps", "census p̂ = 0.10").

Build:  python3 tools/gen_release_latex.py
Then:   tectonic b_bridge_release/latex/monograph_en.tex   (XeLaTeX engine)
"""
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent          # .../research_b_bridge/tools
ROOT = HERE.parent                              # .../research_b_bridge
ROOT = Path(os.environ.get("BBR_ROOT", str(ROOT)))
REL = ROOT / "b_bridge_release"
OUT = REL / "latex"

# ----------------------------------------------------------------------
# 1. LaTeX escaping (only genuine text specials; greek/sup/sub stay unicode
#    and are handled by the math battery below)
# ----------------------------------------------------------------------
TEX_ESC = {
    "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
    "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
}


def esc(s: str) -> str:
    return "".join(TEX_ESC.get(ch, ch) for ch in s)


# ----------------------------------------------------------------------
# 2. math battery: docx pseudo-math -> LaTeX math (runs on ESCAPED text)
# ----------------------------------------------------------------------
SUP = {"⁰": "0", "¹": "1", "²": "2", "³": "3", "⁴": "4", "⁵": "5",
       "⁶": "6", "⁷": "7", "⁸": "8", "⁹": "9", "⁺": "+", "⁻": "-"}
SUB = {"₀": "0", "₁": "1", "₂": "2", "₃": "3", "₄": "4", "₅": "5",
       "₆": "6", "₇": "7", "₈": "8", "₉": "9"}
SUP_CLS = "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻"
SUB_CLS = "₀₁₂₃₄₅₆₇₈₉"


def supmap(run: str) -> str:
    return "".join(SUP.get(c, "") for c in run)


def submap(run: str) -> str:
    return "".join(SUB.get(c, "") for c in run)


def n2m(num: str) -> str:
    """decimal comma (RU) -> {,} so it stays inside math mode."""
    return num.replace(",", "{,}")


GREEK = {"π": r"\pi", "θ": r"\theta", "κ": r"\kappa", "λ": r"\lambda",
         "ω": r"\omega", "ν": r"\nu", "ε": r"\varepsilon", "Δ": r"\Delta",
         "η": r"\eta", "β": r"\beta", "χ": r"\chi", "μ": r"\mu",
         "τ": r"\tau", "Σ": r"\Sigma", "Λ": r"\Lambda", "α": r"\alpha",
         "γ": r"\gamma"}


def R(pat):
    return re.compile(pat)


def _coef10(m):
    sign, coef, expo = m.group(1), m.group(2), supmap(m.group(3))
    coef = n2m(coef)
    if sign:
        sign = "-" if sign in "−-" else "+"
        return f"${sign}{coef} \\cdot 10^{{{expo}}}$"
    return f"${coef} \\cdot 10^{{{expo}}}$"


def _greek_ensure(m):
    return r"\ensuremath{" + GREEK[m.group(0)] + "}"


def _gen_sup(m):
    base, run = m.group(1), supmap(m.group(2))
    if ord(m.group(1)[0]) > 0x0400:          # cyrillic base -> text superscript
        return f"{base}\\textsuperscript{{{run}}}"
    base = GREEK.get(base, base)
    return f"${base}^{{{run}}}$"


def _gen_sub(m):
    base, run = m.group(1), submap(m.group(2))
    if ord(m.group(1)[0]) > 0x0400:
        return f"{base}\\textsubscript{{{run}}}"
    base = GREEK.get(base, base)
    return f"${base}_{{{run}}}$"


RULES = [
    # --- restore literal ^{...} from the escaped form -------------------
    (R(r"\\textasciicircum\{\}\\(\{)([^{}\\]*)\\\}"), lambda m: "^{" + m.group(2) + "}"),
    (R(r"\\textasciicircum\{\}"), "^"),
    # --- wholesale display formulas (longest / most specific first) -----
    (R(r"C\\_s\s*=\s*1\s*/\s*\(\s*π\s*·\s*\(3C\\_K/2\)\^\{3/4\}\s*·\s*√κ\\_S\(Δ\)\s*\)"),
     r"$C_s = 1/\bigl(\pi\,(3C_K/2)^{3/4}\,\sqrt{\kappa_S(\Delta)}\,\bigr)$"),
    (R(r"C\\_s\s*=\s*1/\(π·\(3C\\_K/2\)\^\{3/4\}·√κ\\_S\)"),
     r"$C_s = 1/(\pi\,(3C_K/2)^{3/4}\,\sqrt{\kappa_S})$"),
    (R(r"B\\_θ\[u\]\s*=\s*u∥\s*\+\s*cos\s*θ·u⊥\s*\+\s*sin\s*θ·\(ω̂×u⊥\)"),
     r"$B_\theta[u] = u_{\parallel} + \cos\theta\,u_{\perp} + \sin\theta\,(\hat{\omega}\times u_{\perp})$"),
    (R(r"C\\_s²\s*=\s*1/\(π²·\(3C\\_K/2\)\^\{3/2\}·κ\\_S\(Δ\)\)"),
     r"$C_s^2 = 1/(\pi^2\,(3C_K/2)^{3/2}\,\kappa_S(\Delta))$"),
    (R(r"C\\_s²\s*=\s*N\\_G/\(Δ²⟨\|S̄\|³⟩\)"),
     r"$C_s^2 = N_G/(\Delta^2\,\langle|\bar{S}|^3\rangle)$"),
    (R(r"N\\_G\s*=\s*−⟨L\\_ij\s*S̄\\_ij⟩"),
     r"$N_G = -\langle L_{ij}\,\bar{S}_{ij}\rangle$"),
    (R(r"κ\\_S\(Δ\)\s*=\s*⟨\|S̄\|³⟩/⟨\|S̄\|²⟩\^\{3/2\}"),
     r"$\kappa_S(\Delta) = \langle|\bar{S}|^3\rangle/\langle|\bar{S}|^2\rangle^{3/2}$"),
    (R(r"dC\s*=\s*\(A₁D\s*−\s*AD₁\)/D²"),
     r"$\mathrm{d}C = (A_1 D - A D_1)/D^2$"),
    (R(r"−⟨L:S̄⟩/\(Δ²⟨\|S̄\|³⟩\)\s*≈\s*1/\(π²\(3C\\_K/2\)\^\{3/2\}κ\\_S\)"),
     r"$-\langle L:\bar{S}\rangle/(\Delta^2\,\langle|\bar{S}|^3\rangle) \approx 1/(\pi^2\,(3C_K/2)^{3/2}\,\kappa_S)$"),
    (R(r"−⟨L:S̄⟩/\(Δ²⟨\|S̄\|³⟩\)"),
     r"$-\langle L:\bar{S}\rangle/(\Delta^2\,\langle|\bar{S}|^3\rangle)$"),
    (R(r"C\\_s\(s\)\s*=\s*√B\(s\)"),
     r"$C_s(s) = \sqrt{B(s)}$"),
    (R(r"r\(Δ\)\s*=\s*b·N⁽¹⁾\(Δ\)/N\\_G\(Δ\)"),
     r"$r(\Delta) = b\,N^{(1)}(\Delta)/N_G(\Delta)$"),
    (R(r"r\(c\)\s*=\s*c·N⁽¹⁾/N\\_G\(0\)\s*=\s*c/c\*"),
     r"$r(c) = c\,N^{(1)}/N_G(0) = c/c^{*}$"),
    (R(r"c·N⁽¹⁾/N\\_G\(0\)"), r"$c\,N^{(1)}/N_G(0)$"),
    (R(r"r\(c\)\s*=\s*c/c\*"), r"$r(c) = c/c^{*}$"),
    (R(r"c\*\s*=\s*N\\_G\(0\)/N⁽¹⁾"), r"$c^{*} = N_G(0)/N^{(1)}$"),
    (R(r"dE/dt\s*=\s*−(\d[\d.,]*)·ε\\_visc"),
     lambda m: rf"$\mathrm{{d}}E/\mathrm{{d}}t = -{n2m(m.group(1))}\,\varepsilon_{{\mathrm{{visc}}}}$"),
    (R(r"dE/dt"), r"$\mathrm{d}E/\mathrm{d}t$"),
    (R(r"dt²·P/2"), r"$\mathrm{d}t^2 \cdot P/2$"),
    (R(r"0\.25·dt²·⟨\|f₁\+f₂\|²⟩"),
     r"$0.25\,\mathrm{d}t^2\,\langle|f_1+f_2|^2\rangle$"),
    (R(r"b·N⁽¹⁾/N\\_G\(0\)"), r"$b\,N^{(1)}/N_G(0)$"),
    (R(r"N⁽¹⁾\(Δ\)"), r"$N^{(1)}(\Delta)$"),
    (R(r"M3⁽¹⁾"), r"$M_3^{(1)}$"),
    (R(r"([A-Za-z])⁽([" + SUP_CLS + r"]+⁾)"),
     lambda m: f"${m.group(1)}^{{({supmap(m.group(2))})}}$"),
    (R(r"C\\_s\^B/C\\_s,A"), r"$C_s^{\mathrm{B}}/C_{s,A}$"),
    (R(r"([cC]\\_s\^\{?inj\}?)/C\\_s,A"), r"$C_{s}^{\mathrm{inj}}/C_{s,A}$"),
    (R(r"C\\_s\^\{?inj\}?"), r"$C_s^{\mathrm{inj}}$"),
    (R(r"c\\_s\^\{?inj\}?"), r"$c_s^{\mathrm{inj}}$"),
    (R(r"Δκ\\_S/κ\\_S"), r"$\Delta\kappa_S/\kappa_S$"),
    (R(r"ΔC\\_s/C\\_s"), r"$\Delta C_s/C_s$"),
    (R(r"b\s*=\s*1/\(4π\s*\+\s*2√3\)\s*=\s*0\.0623811941"),
     r"$b = 1/(4\pi + 2\sqrt{3}) = 0.0623811941$"),
    (R(r"b\s*=\s*1/\(4π\s*\+\s*2√3\)"), r"$b = 1/(4\pi + 2\sqrt{3})$"),
    (R(r"θ\\_b\s*=\s*arcsin\(b\)\s*=\s*0\.0624217236\s*rad"),
     r"$\theta_b = \arcsin(b) = 0.0624217236$ rad"),
    (R(r"θ\\_b\s*=\s*arcsin\s*b?"), r"$\theta_b = \arcsin b$"),
    (R(r"θ\\_b\s*=\s*arcsin\(b\)"), r"$\theta_b = \arcsin(b)$"),
    (R(r"P\s*∈\s*\\\{10, 20, 30, 45, 60\\\}"),
     r"$P \in \{10, 20, 30, 45, 60\}$"),
    (R(r"Δ/dx\s*∈\s*\\\{1, 2, 3, 4, 6\\\}"),
     r"$\Delta/\mathrm{dx} \in \{1, 2, 3, 4, 6\}$"),
    (R(r"\\\{sharp, Gaussian\\\}"), r"$\{$sharp, Gaussian$\}$"),
    (R(r"k∈\[4,9\]"), r"$k\in[4,9]$"),
    (R(r"k\^\{−5/3\}"), r"$k^{-5/3}$"),
    (R(r"P\\_in/eps\s*=\s*−(\d[\d.,]*)"),
     lambda m: rf"$P_{{\mathrm{{in}}}}/\varepsilon = -{n2m(m.group(1))}$"),
    (R(r"std\(m\)\s*=\s*(\d[\d.]*)"),
     lambda m: rf"$\mathrm{{std}}(m) = {m.group(1)}$"),
    (R(r"k·η\s*=\s*(\d[\d.,]*)–(\d[\d.,]*)"),
     lambda m: rf"$k\cdot\eta = {n2m(m.group(1))}$–${n2m(m.group(2))}$"),
    (R(r"⟨\|S̄\|³⟩"), r"$\langle|\bar{S}|^3\rangle$"),
    (R(r"⟨\|S̄\|²⟩"), r"$\langle|\bar{S}|^2\rangle$"),
    # --- identifiers -------------------------------------------------------
    (R(r"C\\_s²"), r"$C_s^2$"),
    (R(r"N\\_G\(0\)"), r"$N_G(0)$"),
    (R(r"N\\_G\(Δ\)"), r"$N_G(\Delta)$"),
    (R(r"N\\_G(?![0-9A-Za-z])"), r"$N_G$"),
    (R(r"C\\_s\^B"), r"$C_s^{\mathrm{B}}$"),
    (R(r"C\\_s(?![0-9A-Za-z])"), r"$C_s$"),
    (R(r"c\\_s(?![0-9A-Za-z])"), r"$c_s$"),
    (R(r"C\\_K(?![0-9A-Za-z])"), r"$C_K$"),
    (R(r"dC·b\s*≈\s*−10([" + SUP_CLS + r"]+)"),
     lambda m: rf"$\mathrm{{d}}C\cdot b \approx -10^{{{supmap(m.group(1))}}}$"),
    (R(r"\bdC\b(?![A-Za-z])"), r"$\mathrm{d}C$"),
    (R(r"\bdt\b(?![A-Za-z])"), r"$\mathrm{d}t$"),
    # --- token-level -----------------------------------------------------
    (R(r"k\\_max/k\\_η"), r"$k_{\max}/k_{\eta}$"),
    (R(r"k\\_max"), r"$k_{\max}$"),
    (R(r"k\\_η"), r"$k_{\eta}$"),
    (R(r"Re\\_λ"), r"$Re_\lambda$"),
    (R(r"Re\\_lambda"), r"$Re_{\lambda}$"),
    (R(r"B\\_θ"), r"$B_\theta$"),
    (R(r"Bθ"), r"$B_\theta$"),
    (R(r"θ\\_b"), r"$\theta_b$"),
    (R(r"θb"), r"$\theta_b$"),
    (R(r"κ\\_S"), r"$\kappa_S$"),
    (R(r"κS"), r"$\kappa_S$"),
    (R(r"kappa\\_S"), r"$\kappa_S$"),
    (R(r"C\\_dyn²"), r"$C_{\mathrm{dyn}}^2$"),
    (R(r"C\\_dyn"), r"$C_{\mathrm{dyn}}$"),
    (R(r"ε\\_visc"), r"$\varepsilon_{\mathrm{visc}}$"),
    (R(r"E\\_large"), r"$E_{\mathrm{large}}$"),
    (R(r"U\\_large"), r"$U_{\mathrm{large}}$"),
    (R(r"S\\_large"), r"$S_{\mathrm{large}}$"),
    (R(r"η2"), r"$\eta^2$"),
    (R(r"β\\_1"), r"$\beta_1$"),
    (R(r"(?<![\\A-Za-z])Delta\b"), r"$\Delta$"),
    (R(r"(?<![\\A-Za-z])nu\b"), r"$\nu$"),
    (R(r"b/c\*"), r"$b/c^{*}$"),
    (R(r"s\*"), r"$s^{*}$"),
    (R(r"c\*"), r"$c^{*}$"),
    (R(r"w\^3"), r"$w^{3}$"),
    (R(r"\\textasciitilde\{\}"), r"$\sim$"),
    (R(r"ω̂"), r"$\hat{\omega}$"),
    (R(r"p̂"), r"$\hat{p}$"),
    (R(r"S̄"), r"$\bar{S}$"),
    (R(r"u∥"), r"$u_{\parallel}$"),
    (R(r"u⊥"), r"$u_{\perp}$"),
    # --- χ²₅ decomposition (specific, before generic sup) ----------------
    (R(r"χ²₅"), r"$\chi^2_5$"),
    (R(r"0[.,]25·dt²·⟨\|f₁\+f₂\|²⟩"),
     r"$0.25\,\mathrm{d}t^2\,\langle|f_1+f_2|^2\rangle$"),
    (R(r"0\.25·dt²·⟨\|f₁\+f₂\|²⟩"),
     r"$0.25\,\mathrm{d}t^2\,\langle|f_1+f_2|^2\rangle$"),
    # --- numeric · 10^x ---------------------------------------------------
    (R(r"([+−-]?)(\d[\d.,]*)·10([" + SUP_CLS + r"]+)"), _coef10),
    # --- generic super/subscript runs (greek & cyrillic included) ----------
    (R(r"(\d+|[A-Za-zα-ωΑ-Ωа-яА-ЯЁё])([" + SUP_CLS + r"]+)"), _gen_sup),
    (R(r"([A-Za-zα-ωΑ-Ωа-яА-ЯЁё])([" + SUB_CLS + r"]+)"), _gen_sub),
    # --- leftovers: brackets / relations -----------------------------------
    (R(r"∈"), r"\ensuremath{\in}"),
    (R(r"↦"), r"\ensuremath{\mapsto}"),
    (R(r"⟨"), r"\ensuremath{\langle}"),
    (R(r"⟩"), r"\ensuremath{\rangle}"),
    (R(r"∥"), r"\ensuremath{\parallel}"),
    (R(r"⊥"), r"\ensuremath{\perp}"),
    (R(r"⇒"), r"\ensuremath{\Rightarrow}"),
    (R(r"√"), r"\ensuremath{\sqrt{}}"),
    # --- standalone greek ---------------------------------------------------
    (R("[" + "".join(GREEK) + "]"), _greek_ensure),
]


def mathify(s: str) -> str:
    for rx, repl in RULES:
        if callable(repl):
            s = rx.sub(repl, s)
        else:
            s = rx.sub(lambda m, r=repl: r, s)
    return s

# ----------------------------------------------------------------------
# 3. claim boxes, tables, docx -> tex
# ----------------------------------------------------------------------
BOX_KINDS = [
    ("THEOREM", "thm"), ("ТЕОРЕМА", "thm"),
    ("NUMERICAL RESULT", "res"), ("ЧИСЛЕННЫЙ РЕЗУЛЬТАТ", "res"),
    ("REGISTERED DEVIATION", "dev"), ("ЗАРЕГИСТРИРОВАННОЕ ОТКЛОНЕНИЕ", "dev"),
    ("ЗАРЕГИСТРИРОВАННЫЕ ОТКЛОНЕНИЯ", "dev"),
    ("HYPOTHESIS", "hyp"), ("ГИПОТЕЗА", "hyp"),
    ("ENVIRONMENT QUALIFIER", "qual"), ("КВАЛИФИКАТОР ОКРУЖЕНИЯ", "qual"),
]

BOX_ENV = {"thm": "claimthm", "res": "claimres", "dev": "claimdev",
           "hyp": "claimhyp", "qual": "claimqual"}

TABLE_SPECS = [
    # header signature -> (colspec, size, breakable?)
    # B-1: claims ledger (5 cols, ~99 rows; Expected needs ~0.20 width)
    (("ID", "Label", "Protocol", "Expected", "Tolerance"),
     r"{@{}>{\raggedright\arraybackslash}p{0.16\linewidth}>{}X"
     r">{\raggedright\arraybackslash}p{0.20\linewidth}"
     r">{\raggedright\arraybackslash}p{0.21\linewidth}"
     r">{\raggedright\arraybackslash}p{0.09\linewidth}@{}}",
     "scriptsize", True),
    (("Tag", "File", "Gates", "Gate identifiers", "all_pass"),
     r"{@{}>{\raggedright\arraybackslash}p{0.19\linewidth}"
     r">{\raggedright\arraybackslash}p{0.23\linewidth}>{\raggedright\arraybackslash}X"
     r">{\raggedright\arraybackslash}X>{\raggedright\arraybackslash}p{0.06\linewidth}@{}}",
     "scriptsize", True),
    (("profile", "literature anchor", "Re"),
     r"{@{}>{\raggedright\arraybackslash}p{0.17\linewidth}>{\raggedright\arraybackslash}X"
     r">{\raggedright\arraybackslash}p{0.09\linewidth}"
     r">{\raggedright\arraybackslash}p{0.15\linewidth}"
     r">{\raggedright\arraybackslash}p{0.11\linewidth}@{}}",
     "scriptsize", False),
    (("Not proved", "What is actually measured", "Source"),
     r"{@{}>{\raggedright\arraybackslash}p{0.30\linewidth}>{\raggedright\arraybackslash}X"
     r">{\raggedright\arraybackslash}p{0.13\linewidth}@{}}",
     "small", False),
    (("Не доказано", "Что измерено на самом деле", "Источник"),
     r"{@{}>{\raggedright\arraybackslash}p{0.30\linewidth}>{\raggedright\arraybackslash}X"
     r">{\raggedright\arraybackslash}p{0.13\linewidth}@{}}",
     "small", False),
    (("№", "Check", "What it catches"),
     r"{@{}p{0.04\linewidth}>{\raggedright\arraybackslash}p{0.30\linewidth}"
     r">{\raggedright\arraybackslash}X@{}}",
     "small", False),
    (("№", "Проверка", "Что ловит"),
     r"{@{}p{0.04\linewidth}>{\raggedright\arraybackslash}p{0.30\linewidth}"
     r">{\raggedright\arraybackslash}X@{}}",
     "small", False),
    (("P_inject", "Re", "status"),
     r"{@{}>{\raggedright\arraybackslash}p{0.14\linewidth}>{\raggedright\arraybackslash}X"
     r">{\raggedright\arraybackslash}p{0.36\linewidth}@{}}",
     "small", False),
]


def table_kind(header, nrows=0):
    sig = tuple(c.split()[0].rstrip('_λλ').strip('№') for c in header)
    ncol = len(header)
    for keys, spec, size, brk in TABLE_SPECS:
        if sig == tuple(k.split()[0].strip('№') for k in keys):
            return spec, size, brk
    flat = " | ".join(header)
    # structural rules (language-independent): 5-col tables are B-1 / C-1 / 21-1
    if ncol == 5:
        if nrows >= 30:
            return TABLE_SPECS[0][1], TABLE_SPECS[0][2], True      # claims ledger
        if nrows >= 12:
            return TABLE_SPECS[1][1], TABLE_SPECS[1][2], True      # protocol registry
        return TABLE_SPECS[2][1], TABLE_SPECS[2][2], False         # natural profiles
    if "literature anchor" in flat or "литературная привязка" in flat:
        return TABLE_SPECS[2][1], TABLE_SPECS[2][2], False
    if "P_inject" in flat or "P\\_inject" in flat:
        return TABLE_SPECS[7][1], TABLE_SPECS[7][2], False
    if "Not proved" in flat or "Не доказано" in flat:
        return TABLE_SPECS[3][1], TABLE_SPECS[3][2], False
    if "Check" in flat or "Проверка" in flat:
        return TABLE_SPECS[5][1], TABLE_SPECS[5][2], False
    if "ID" in flat and "Protocol" in flat:
        return TABLE_SPECS[0][1], TABLE_SPECS[0][2], True
    if "all_pass" in flat or "all\\_pass" in flat:
        return TABLE_SPECS[1][1], TABLE_SPECS[1][2], True
    return None, "small", False


def fmt_box(cell_text):
    """1x1 box table -> tcolorbox. Returns latex or None for the cover."""
    paras = [p.strip() for p in cell_text.split("\n") if p.strip()]
    if not paras:
        return None
    first = paras[0]
    if first.startswith("B   -   B") or first.startswith("B · B"):
        return cover_block(paras)
    kind = "res"
    for prefix, k in BOX_KINDS:
        if first.startswith(prefix):
            kind = k
            break
    title = mathify(esc(first))
    body = paras[1:]
    env = BOX_ENV[kind]
    out = [f"\\begin{{{env}}}[{{{title}}}]"]
    if len(body) > 1:
        sub = mathify(esc(body[0]))
        rest = "\n\n".join(mathify(esc(p)) for p in body[1:])
        out.append("\\textit{" + sub + "}\\par\\smallskip")
        out.append(rest)
    elif body:
        out.append(mathify(esc(body[0])))
    out.append(f"\\end{{{env}}}")
    return "\n".join(out)


def cover_block(paras):
    """The decorative cover table -> a clean centered colophon."""
    lines = [r"\begin{center}"]
    for i, p in enumerate(paras):
        t = mathify(esc(p))
        if i == 0:
            lines.append("{\\footnotesize\\bfseries " + t.replace("B   -   B", "B · B").replace("   ", "\\,\\,") + "}\\\\[1.4em]")
        elif i == 1:
            lines.append("{\\LARGE\\bfseries " + t + "}\\\\[0.9em]")
        elif i == 2:
            lines.append("{\\large " + t + "}\\\\[0.9em]")
        else:
            lines.append(t + "\\\\[0.35em]")
    lines.append("\\end{center}")
    return "\n".join(lines)


def fmt_table(rows, lang):
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    header = rows[0]
    spec, size, breakable = table_kind(header, nrows=len(rows))
    cells = [[mathify(esc(c.replace("\n", " ")).strip()) for c in r] for r in rows]
    head_cells = [c for c in cells[0]]
    body = cells[1:]
    if spec is None:
        spec = ("{@{}>{\\raggedright\\arraybackslash}p{0.22\\linewidth}"
                + ">{\\raggedright\\arraybackslash}X" * (ncol - 1) + "@{}}")
    size_cmd = {"scriptsize": "\\scriptsize", "small": "\\small",
                "footnotesize": "\\footnotesize"}.get(size, "\\small")
    if breakable:
        out = ["{" + size_cmd,
                "\\begin{xltabular}{\\linewidth}{" + spec + "}", "\\toprule"]
        out.append(" & ".join("\\textbf{" + c + "}" for c in head_cells) + " \\\\")
        out.append("\\midrule")
        out.append("\\endhead")
        for r in body:
            out.append(" & ".join(r) + " \\\\")
        out.append("\\bottomrule")
        out.append("\\end{xltabular}")
        out.append("}")
    else:
        out = ["\\noindent{" + size_cmd + "%",
                "\\begin{tabularx}{\\linewidth}{" + spec + "}", "\\toprule"]
        out.append(" & ".join("\\textbf{" + c + "}" for c in head_cells) + " \\\\")
        out.append("\\midrule")
        for r in body:
            out.append(" & ".join(r) + " \\\\")
        out.append("\\bottomrule")
        out.append("\\end{tabularx}")
        out.append("}")
    return "\n".join(out)


def docx_to_tex(docx_path, lang):
    from docx import Document
    from docx.oxml.ns import qn
    doc = Document(str(docx_path))
    par_map = {p._p: p for p in doc.paragraphs}
    tbl_map = {t._tbl: t for t in doc.tables}
    body = []
    for el in doc.element.body:
        if el.tag == qn("w:p") and el in par_map:
            p = par_map[el]
            st, t = p.style.name, p.text.strip()
            if not t:
                continue
            if st.startswith("toc"):
                continue
            if st.split(" ")[0] in ("Heading", "Заголовок") and st.endswith("1"):
                m = re.match(r"(?:Chapter|Глава)\s+(\d+)\.\s*(.+)", t)
                if m:
                    body.append(f"\\section{{{mathify(esc(m.group(2)))}}}\\label{{ch:{m.group(1)}}}\n")
                    continue
                m2 = re.match(r"Appendix\s+([A-E])\.\s*(.+)|Приложение\s+([A-E])\.\s*(.+)", t)
                if m2:
                    letter = m2.group(1) or m2.group(3)
                    title = m2.group(2) or m2.group(4)
                    body.append(f"\\section{{{letter}. {mathify(esc(title))}}}\n")
                    continue
                body.append(f"\\section{{{mathify(esc(t))}}}\n")
            else:
                # docx artifacts and decorations
                if t.startswith("Note: this Table of Contents") or \
                   t.startswith("Примечание: оглавление"):
                    continue
                if re.match(r"^(Plate|Плашка|Плата)\s+C-\d+\s*·", t):
                    body.append("\\plate{" + mathify(esc(t)) + "}\n")
                    continue
                mtab = re.match(r"^(Table|Таблица)\s+(\d+-\d+)\.\s*(.+)", t)
                if mtab:
                    label = "Table" if mtab.group(1) == "Table" else "Таблица"
                    body.append("\\medskip\\noindent\\textbf{" + label + " "
                                + mtab.group(2) + ".} "
                                + mathify(esc(mtab.group(3))) + "\\par\\smallskip\n")
                    continue
                if re.match(r"^Part\s+[IVX]+\.", t) or re.match(r"^Часть\s+[IV]+\.", t):
                    body.append("\\bigskip\\noindent{\\Large\\bfseries "
                                + mathify(esc(t)) + "}\\par\\smallskip\n")
                    continue
                if re.match(r"^(chapter|глава)\s+\d+\s+—", t):
                    body.append("\\noindent{\\small\\itshape "
                                + mathify(esc(t)) + "}\\par\\bigskip\n")
                    continue
                body.append(mathify(esc(t)) + "\n\n")
        elif el.tag == qn("w:tbl") and el in tbl_map:
            tbl = tbl_map[el]
            rows = [[c.text.strip() for c in row.cells] for row in tbl.rows]
            if not rows or not any("".join(r) for r in rows):
                continue
            ncol = max(len(r) for r in rows)
            if ncol == 1:
                block = fmt_box(rows[0][0])
                if block:
                    body.append(block + "\n")
            else:
                body.append(fmt_table(rows, lang) + "\n")
    return "\n".join(body)
}
