#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""gen_release_latex.py (v3, editorial rebuild) — generate the LaTeX source set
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

v3 (editorial rebuild, this revision):

  * the generator was repaired: v2 lost its main() in a truncated commit and
    the shipped .tex files were stale v1 output (39 malformed
    "\begin{table}tbp]" environments, no frames, no running heads);
  * classic academic title page: double typographic rule frame, repository
    link and the IPL-RP-1.0 license note (required on the title page);
  * running heads via scrlayer-scrpage: chapter mark left, page number right,
    hairline rule, plain pages numbered bottom-centre;
  * five colour-coded breakable tcolorbox claim environments with full-width
    title bars (theorem navy / result teal / deviation amber / hypothesis
    violet / qualifier grey);
  * enumitem lists with colour-coded square markers and coloured numbers;
  * editorial text pass: docx artifacts dropped ("Note: this Table of
    Contents", stale v4.1 cover stamps), connective stamps tightened,
    real display equations, e-notation and simple a/b fractions;
  * beamer decks rebuilt from the pptx masters with the same visual system,
    dedicated title/colophon frames with repository + license;
  * hyperref metadata: author wild8highlander, neutral creator/producer.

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
    # --- v5: generic braced superscript from run reconstruction ----------
    (R(r"(?<!\$)([A-Za-z](?:\\_[0-9A-Za-z]{1,3})?)\^\{([^{}$\\]{1,12})\}(?!\$)"),
     lambda m: "$" + m.group(1).replace("\\_", "_") + "^{" + m.group(2) + "}$"),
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


def fmt_box(cell_text, lang="en"):
    """1x1 box table -> colour-coded tcolorbox. None for the cover block."""
    paras = [pre_clean(p.strip()) for p in cell_text.split("\n") if p.strip()]
    if not paras:
        return None
    first = paras[0]
    if re.match(r"^B\s*[\u00b7-]\s*B\b", first):
        return None  # the decorative cover is replaced by the title page
    kind = "res"
    for prefix, k in BOX_KINDS:
        if first.startswith(prefix):
            kind = k
            break
    title = texify_head(first)
    body = paras[1:]
    env = BOX_ENV[kind]
    out = [f"\\begin{{{env}}}[{{{title}}}]"]
    if len(body) > 1:
        sub = texify(body[0], lang)
        rest = "\n\n".join(texify(p, lang) for p in body[1:])
        out.append("\\textit{" + sub + "}\\par\\smallskip")
        out.append(rest)
    elif body:
        out.append(texify(body[0], lang))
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
    cells = [[post_math(mathify(esc(clean_para(c.replace("\n", " ")))).strip())
             for c in r] for r in rows]
    head_cells = [texify_head(c) for c in rows[0]]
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


# --- notation reconstruction (v5) -------------------------------------
# The math-typography upgrade (upgrade_release_docx.py) rewrites the
# legacy notation (N_G(0), 10^-4) into real super/subscript runs; the
# LaTeX pass may run on an already-upgraded master. Reconstruct the
# legacy notation from the run formatting before the rule battery.
_SUPMAP = str.maketrans("0123456789+-", "\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079\u207a\u207b")
_SUBMAP = str.maketrans("0123456789", "\u2080\u2081\u2082\u2083\u2084\u2085\u2086\u2087\u2088\u2089")


def _sup_emit(t):
    if "/" in t:                       # 3/2, 3/4, -5/3 -> braced form
        return "^{" + t + "}"
    if all(ch in "0123456789+-" for ch in t):
        return t.translate(_SUPMAP)    # 2 -> unicode superscript
    return "^{" + t + "}"              # letters (inj, ...) -> generic rule


def para_notation(p):
    """Flatten paragraph runs, restoring legacy super/subscript notation."""
    parts = []
    for r in p.runs:
        t = r.text
        if not t:
            continue
        try:
            is_sup = bool(r.font.superscript)
            is_sub = bool(r.font.subscript)
        except Exception:
            is_sup = is_sub = False
        if is_sup:
            parts.append(_sup_emit(t))
        elif is_sub:
            if all(ch in "0123456789" for ch in t):
                parts.append(t.translate(_SUBMAP))
            else:
                parts.append("_" + t)
        else:
            parts.append(t)
    return "".join(parts)


def cell_notation(c):
    return "\n".join(para_notation(p) for p in c.paragraphs)


def docx_to_tex(docx_path, lang):
    """docx body -> (body_tex, abstract). Editorial pass applied."""
    from docx import Document
    from docx.oxml.ns import qn
    doc = Document(str(docx_path))
    par_map = {p._p: p for p in doc.paragraphs}
    tbl_map = {t._tbl: t for t in doc.tables}
    body, abstract = [], []
    mode = "body"
    for el in doc.element.body:
        if el.tag == qn("w:p") and el in par_map:
            p = par_map[el]
            st, t = p.style.name, pre_clean(para_notation(p).strip())
            if not t:
                continue
            if st.startswith("toc"):
                continue
            if t.startswith(DROP_PREFIXES):
                continue
            if mode == "body" and t in ("Abstract", "Аннотация"):
                mode = "abstract"
                continue
            if mode == "abstract":
                if re.match(r"^(keywords?|ключевые слова)\s*:", t, re.I):
                    abstract.append(("kw", t))
                    mode = "tail"
                    continue
                if st.split(" ")[0] in ("Heading", "Заголовок") or \
                        t in ("Table of Contents", "Оглавление"):
                    mode = "tail"
                else:
                    abstract.append(("p", t))
                    continue
            if t in ("Table of Contents", "Оглавление"):
                body.append("\\section*{" +
                            ("Contents" if lang == "EN" else "Оглавление") +
                            "}\n")
                continue
            if st.split(" ")[0] in ("Heading", "Заголовок") and st.endswith("1"):
                m = re.match(r"(?:Chapter|Глава)\s+(\d+)\.\s*(.+)", t)
                if m:
                    body.append(f"\\section{{{texify_head(m.group(2))}}}\\label{{ch:{m.group(1)}}}\n")
                    continue
                m2 = re.match(r"Appendix\s+([A-E])\.\s*(.+)|Приложение\s+([A-E])\.\s*(.+)", t)
                if m2:
                    letter = m2.group(1) or m2.group(3)
                    ttl = m2.group(2) or m2.group(4)
                    body.append(f"\\section{{{letter}. {texify_head(ttl)}}}\n")
                    continue
                body.append(f"\\section{{{texify_head(t)}}}\n")
            else:
                if re.match(r"^(Plate|Плита)\s+C-\d+\s*·", t):
                    body.append("\\plate{" + texify_head(t) + "}\n")
                    continue
                mtab = re.match(r"^(Table|Таблица)\s+(\d+-\d+)\.\s*(.+)", t)
                if mtab:
                    label = "Table" if mtab.group(1) == "Table" else "Таблица"
                    body.append("\\medskip\\noindent\\textbf{" + label + " "
                                + mtab.group(2) + ".} "
                                + texify_head(mtab.group(3)) + "\\par\\smallskip\n")
                    continue
                if re.match(r"^Part\s+[IVX]+\.", t) or re.match(r"^Часть\s+[IV]+\.", t):
                    body.append("\\bbpart{" + texify_head(t) + "}\n")
                    continue
                if re.match(r"^(chapter|глава)\s+\d+\s+—", t):
                    body.append("\\noindent{\\small\\itshape\\color{BBGray} "
                                + texify_head(t) + "}\\par\\bigskip\n")
                    continue
                body.append(texify(t, lang) + "\n\n")
        elif el.tag == qn("w:tbl") and el in tbl_map:
            tbl = tbl_map[el]
            rows = [[pre_clean(cell_notation(c).strip()) for c in row.cells] for row in tbl.rows]
            if not rows or not any("".join(r) for r in rows):
                continue
            ncol = max(len(r) for r in rows)
            if ncol == 1:
                block = fmt_box(rows[0][0], lang)
                if block:
                    body.append(block + "\n")
            else:
                body.append(fmt_table(rows, lang) + "\n")
    return "\n".join(body), abstract

# ======================================================================
# 4. text hygiene (editorial pass v3: artifacts, stamps, stale versions)
# ======================================================================
# Word-artifact paragraphs that must never reach print.
DROP_PREFIXES = (
    "Note: this Table of Contents",
    "Note: Table of Contents",
    "Примечание: оглавление",
    "Примечание: Оглавление",
)
# factual provenance of the release; version stamps are folded into a
# plain "state as of" date (the remove-version-history pass of v4)
STALE_STAMPS = [
    ("Repository version v4.1 · commit f63f814 · state as of 2026-12-12",
     "Repository state as of 2026-12-13"),
    ("Repository version v4.2 · state as of 2026-12-13",
     "Repository state as of 2026-12-13"),
    ("Версия репозитория v4.1 · commit f63f814 · состояние на 2026-12-12",
     "Состояние репозитория на 13.12.2026"),
    ("Версия репозитория v4.2 · состояние на 13.12.2026",
     "Состояние репозитория на 13.12.2026"),
    ("v4.1 · commit f63f814 · состояние на 2026-12-12",
     "Состояние на 13.12.2026"),
    ("v4.2 · состояние на 13.12.2026", "Состояние на 13.12.2026"),
    ("Версия репозитория v4.1 · коммит f63f814 · состояние на 12.12.2026",
     "Состояние репозитория на 13.12.2026"),
    ("Repository version v4.1 · commit f63f814 · state as of 12.12.2026",
     "Repository state as of 13.12.2026"),
]
# version-history wording -> clean date-only variants (meaning kept)
VERSION_SWEEP = [
    ("версия v4.2 (2026-12-13), аддендум R7 завершён",
     "состояние на 2026-12-13, аддендум R7 завершён"),
    ("в исходном состоянии v4.1 протокол", "в исходном состоянии протокол"),
    ("по состоянию v4.2", "по состоянию на 13.12.2026"),
    ("замороженная таблица v4.1 (98) + главы 19–21 "
     "(№19–№21, 27 записей; в v4.2 проверено 125)",
     "замороженная таблица (98 записей) + главы 19–21 "
     "(№19–№21, 27 записей; всего проверено 125)"),
    ("version v4.2 (2026-12-13), the R7 addendum complete",
     "state as of 2026-12-13, the R7 addendum complete"),
    ("in the original v4.1 state", "in the original state"),
    ("the frozen v4.1 table below prints 98",
     "the frozen ledger table below prints 98"),
    ("125 verified in v4.2", "125 verified in total"),
    ("замороженный снимок v4.1 из 98", "замороженный снимок из 98 записей"),
    ("в состоянии v4.1 была устаревшей", "в исходном состоянии была устаревшей"),
    ("the frozen v4.1 snapshot of 98", "the frozen snapshot of 98 entries"),
    ("was stale in the v4.1 state", "was stale in the original state"),
    ("as of v4.2", "as of 2026-12-13"),
    ("the frozen v4.1 table (98)", "the frozen ledger table (98 entries)"),
    ("(v4.2, ", "("),
    ("(v4.2, 2026-12-13)", "(2026-12-13)"),
    (" (v4.2)", ""),
    ("(v4.2)", ""),
]
# slide stamps (pptx decks) -> clean variants
SLIDE_STAMPS = [
    (" · v4.2 · коммит f63f814 · 12.12.2026", " · декабрь 2026"),
    (" · v4.2 · commit f63f814 · 2026-12-12", " · December 2026"),
    (" · v4.2 · 2026-12-13 · R7 complete", " · 2026-12-13 · R7 complete"),
    (" (v4.2)", ""),
    ("(v4.2)", ""),
]
# repetitive connective stamps -> tighter editorial variants (meaning kept)
STAMPS_EN = [
    (r"\bIt is worth noting that\s*", "Notably, "),
    (r"\bIt should be noted that\s*", "Notably, "),
    (r"\bIt is important to note that\s*", "Importantly, "),
    (r"\bIt must be emphasized that\s*", "Emphatically, "),
    (r"\bas has been mentioned above\b\s*", "as noted above, "),
]
STAMPS_RU = [
    (r"\bСтоит отметить, что\s*", "Примечательно, что "),
    (r"\bСледует отметить, что\s*", "Примечательно, что "),
    (r"\bВажно отметить, что\s*", "Важно, что "),
    (r"\bНеобходимо подчеркнуть, что\s*", "Подчеркнём: "),
    (r"\bкак было сказано выше\b\s*", "как отмечено выше, "),
]
# raw docx pseudo-notation -> greek, so the math battery can catch it
PSEUDO_TOKENS = [
    ("theta_b", "θ_b"), ("B_theta", "B_θ"), ("Re_lambda", "Re_λ"),
    ("kappa_S", "κ_S"),
]


def pre_clean(t: str) -> str:
    """Clean a raw docx paragraph string (before esc/mathify)."""
    for a, b in STALE_STAMPS:
        t = t.replace(a, b)
    for a, b in VERSION_SWEEP:
        t = t.replace(a, b)
    for a, b in PSEUDO_TOKENS:
        t = re.sub(r"\b" + re.escape(a) + r"\b", b, t)
    for rx, rep in STAMPS_EN + STAMPS_RU:
        t = re.sub(rx, rep, t)
    t = re.sub(r"[ \t]{2,}", " ", t)          # collapse run-on spaces
    t = re.sub(r"\b(\d[\d.,]*)\s*e([-+]?\d+)\b",
               lambda m: f"{m.group(1)}·10^{{{m.group(2)}}}", t)
    return t.strip()


def clean_para(t: str) -> str:
    """Paragraph-level editorial cleanup (used for body text)."""
    bib = re.compile("^" + chr(92) + chr(91) + chr(92) + chr(92) +
                     "d+" + chr(92) + chr(93))
    if bib.match(t.strip()):
        # bibliographic citation: keep version/commit identifiers
        return t
    return pre_clean(t)


def _fix_math_seg(inner: str) -> str:
    inner = inner.replace("−", "-").replace("–", "-")
    inner = inner.replace("→", r"\to ").replace("←", r"\gets ")
    inner = re.sub(r"(?<!\\)~", r"\\sim ", inner)
    # e-notation that survived into math
    inner = re.sub(r"(\d[\d.,]*)e([-+]?\d+)",
                   lambda m: n2m(m.group(1)) + r"\times10^{" + m.group(2) + "}",
                   inner)
    # simple a/b -> \frac{a}{b} (single-token sides only, conservative)
    inner = re.sub(r"(?<![\\w\)])\b([A-Za-z][\w^{}]{0,12})/([A-Za-z][\w^{}]{0,12})\b(?![\w(])",
                   r"\\frac{\1}{\2}", inner)
    return inner


POST_TEXT_SUBS = [
    ("⟨", r"$\langle$"), ("⟩", r"$\rangle$"),
    ("⇒", r"$\Rightarrow$"), ("∥", r"$\parallel$"), ("⊥", r"$\perp$"),
    ("≈", r"$\approx$"), ("≤", r"$\le$"), ("≥", r"$\ge$"),
]


def post_math(s: str) -> str:
    """Post-pass over mathified text: fix signs, fractions, leftovers."""
    # fix math segments (stash them so text-mode rules cannot touch them)
    spans = []
    def _stash(m):
        spans.append(_fix_math_seg(m.group(1)))
        return "\x00" + str(len(spans) - 1) + "\x00"
    s = re.sub(r"\$([^$]+)\$", _stash, s)
    # escaped caret left by the battery: (expr)\textasciicircum{}\{x\} -> math
    s = re.sub(r"([A-Za-z0-9_\)\]\\]+)\\textasciicircum\{\}\\\{([^{}\\]+)\\\}",
               lambda m: "$" + m.group(1) + "^{" + m.group(2) + "}$", s)
    # bare text-mode powers: 1·10^{-8}, 10^{-8}
    s = re.sub(r"(\d[\d.,]*)\s*·\s*10\^\{([^{}]+)\}",
               lambda m: "$" + n2m(m.group(1)) + r"\cdot10^{" + m.group(2) + "}$", s)
    s = re.sub(r"(?<![\w$])10\^\{([^{}]+)\}", r"$10^{\1}$", s)
    # glyphs missing from Liberation Serif -> math macros (text mode only)
    for a, b in POST_TEXT_SUBS:
        s = s.replace(a, b)
    # battery emitted \ensuremath{\sqrt{}} before the operand math: merge
    s = re.sub(r"\\ensuremath\{\\sqrt\{\}\}\$([^$]+)\$",
               lambda m: r"$\sqrt{" + m.group(1) + "}$", s)
    # break opportunities inside long identifiers (space = cs terminator)
    s = s.replace("\\_", "\\_\\allowbreak ")
    # v5: any caret left in text mode prints literally, never as math
    s = s.replace("^", r"\textasciicircum{}")
    # restore math segments
    s = re.sub(r"\x00(\d+)\x00",
               lambda m: "$" + spans[int(m.group(1))] + "$", s)
    return s


def display_wrap(s: str) -> str:
    """Standalone formula paragraphs -> unnumbered display equations."""
    if s.count("$") == 2 and len(s) < 260 and "=" in s:
        inner = s.strip()
        if inner.startswith("$") and inner.endswith("$"):
            core = inner[1:-1]
            if "$" not in core and "=" in core and len(core) < 240:
                residue = re.sub(r"\$[^$]*\$", "", s)
                if not re.search(r"[A-Za-z]{3,}", residue):
                    core = core.rstrip(".").strip()
                    return ("\n\\begin{equation*}\n" + core + "\n\\end{equation*}\n")
    return s


def texify(t: str, lang: str) -> str:
    """Full body-text pipeline: clean -> escape -> math -> display."""
    s = mathify(esc(clean_para(t)))
    s = post_math(s)
    return display_wrap(s)


def texify_head(t: str) -> str:
    """Heading/title pipeline (no display equations)."""
    s = mathify(esc(clean_para(t)))
    return post_math(s)


# ======================================================================
# 5. palette, preamble, title page
# ======================================================================
PALETTE = {
    "deep":  "16324F",   # navy — theorems, structure
    "teal":  "0E6E6E",   # numerical results
    "amb":   "8A4B08",   # registered deviations
    "vio":   "54318C",   # hypotheses
    "gray":  "555555",   # qualifiers, service text
    "thm_bg": "EEF3F9", "res_bg": "EDF5F4", "dev_bg": "FAF2E8",
    "hyp_bg": "F3EFF9", "qual_bg": "F2F2F2",
}

REPO_URL = "https://github.com/wild8highlander/navier-stokes-b"
REPO_SHORT = "github.com/wild8highlander/navier-stokes-b"
LICENSE_ID = "IPL-RP-1.0"
LICENSE_NOTE_EN = ("IPL-RP-1.0 — Research Papers Individual Proprietary License "
                   "(see LICENSE.md)")
LICENSE_NOTE_RU = ("IPL-RP-1.0 — индивидуальная проприетарная лицензия для "
                   "научных работ (см. LICENSE.md)")
AUTHOR_LEGAL = "Isaev Iskhak Khamzatovich (wild8highlander)"
VERSION = "2026-12-13"

META = {
    "en": {
        "kicker": "RESEARCH COL·SMAR  |  RESEARCH B-BRIDGE",
        "title": "The b-Bridge: A Unified Functional, Two Closure Routes, and the Coherence Channel",
        "title1": "The b-Bridge:",
        "title2": "A Unified Functional, Two Closure Routes, and the Coherence Channel",
        "subtitle": "A monograph based on the research module research\\_b\\_bridge",
        "author": "wild8highlander",
        "affil": "research\\_col\\_smar / research\\_b\\_bridge",
        "version_line": VERSION + " · R7 complete (No.19--No.21)",
        "abstract_word": "Abstract",
        "keywords_word": "Keywords",
        "doc_lang": "english",
        "other_lang": "russian",
        "toc_note": "Contents",
        "license_note": LICENSE_NOTE_EN,
        "subject": "Turbulent closures, the b-bridge research program, pre-registered DNS studies",
        "pdfkeywords": ("turbulence, LES closure, Smagorinsky constant, polarization "
                        "rotation, Germano a priori, coherence channel, pre-registration, "
                        "reproducibility"),
        "edition": "Monograph, English edition",
        "colophon_build": "XeLaTeX (tectonic)",
    },
    "ru": {
        "kicker": "RESEARCH COL·SMAR  |  RESEARCH B-BRIDGE",
        "title": "Мост через b: единый функционал, два маршрута замыкания и когерентный канал",
        "title1": "Мост через b:",
        "title2": "единый функционал, два маршрута замыкания и когерентный канал",
        "subtitle": "Монография по материалам исследовательского модуля research\\_b\\_bridge",
        "author": "wild8highlander",
        "affil": "research\\_col\\_smar / research\\_b\\_bridge",
        "version_line": VERSION + " · R7 завершён (№19--№21)",
        "abstract_word": "Аннотация",
        "keywords_word": "Ключевые слова",
        "doc_lang": "russian",
        "other_lang": "english",
        "toc_note": "Содержание",
        "license_note": LICENSE_NOTE_RU,
        "subject": "Замыкания турбулентности, программа исследований b-bridge, предрегистрированные DNS-исследования",
        "pdfkeywords": ("турбулентность, LES-замыкание, константа Смагоринского, вращение "
                        "поляризации, Germano a priori, когерентный канал, "
                        "предрегистрация, воспроизводимость"),
        "edition": "Монография, русское издание",
        "colophon_build": "XeLaTeX (tectonic)",
    },
}


def monograph_preamble(lang: str, meta: dict) -> str:
    p = PALETTE
    return r"""%% generated by gen_release_latex.py v3 (editorial rebuild) — do not edit by hand
\documentclass[11pt,a4paper,DIV=9,headings=small]{scrartcl}
\usepackage{fontspec}
\usepackage[""" + meta["other_lang"] + r""",""" + meta["doc_lang"] + r"""]{babel}
\usepackage[table]{xcolor}
\definecolor{BBDeep}{HTML}{""" + p["deep"] + r"""}
\definecolor{BBTeal}{HTML}{""" + p["teal"] + r"""}
\definecolor{BBAmb}{HTML}{""" + p["amb"] + r"""}
\definecolor{BBVio}{HTML}{""" + p["vio"] + r"""}
\definecolor{BBGray}{HTML}{""" + p["gray"] + r"""}
\definecolor{THMbg}{HTML}{""" + p["thm_bg"] + r"""}
\definecolor{RESbg}{HTML}{""" + p["res_bg"] + r"""}
\definecolor{DEVbg}{HTML}{""" + p["dev_bg"] + r"""}
\definecolor{HYPbg}{HTML}{""" + p["hyp_bg"] + r"""}
\definecolor{QUALbg}{HTML}{""" + p["qual_bg"] + r"""}
\usepackage{booktabs,tabularx,xltabular,array}
\usepackage{amsmath,amssymb}
\usepackage{graphicx}
\usepackage{enumitem}
\usepackage[most]{tcolorbox}
\usepackage{tikz}
\usetikzlibrary{calc}
\usepackage{microtype}
\usepackage[automark,headsepline=0.4pt]{scrlayer-scrpage}
\usepackage{hyperref}
\setmainfont{Liberation Serif}
\setsansfont{Liberation Sans}
\setmonofont{Liberation Mono}
% ---- claim boxes: framed, colour-coded, page-breakable ----------------
\newtcolorbox{claimthm}[1]{breakable,enhanced jigsaw,pad at break*=2.5mm,
  colback=THMbg,colframe=BBDeep,boxrule=0.55pt,arc=1.3mm,
  colbacktitle=BBDeep,coltitle=white,fonttitle=\bfseries\footnotesize,
  title={#1},left=3mm,right=3mm,top=2.6mm,bottom=2.6mm,
  before skip=11pt,after skip=13pt}
\newtcolorbox{claimres}[1]{breakable,enhanced jigsaw,pad at break*=2.5mm,
  colback=RESbg,colframe=BBTeal,boxrule=0.55pt,arc=1.3mm,
  colbacktitle=BBTeal,coltitle=white,fonttitle=\bfseries\footnotesize,
  title={#1},left=3mm,right=3mm,top=2.6mm,bottom=2.6mm,
  before skip=11pt,after skip=13pt}
\newtcolorbox{claimdev}[1]{breakable,enhanced jigsaw,pad at break*=2.5mm,
  colback=DEVbg,colframe=BBAmb,boxrule=0.55pt,arc=1.3mm,
  colbacktitle=BBAmb,coltitle=white,fonttitle=\bfseries\footnotesize,
  title={#1},left=3mm,right=3mm,top=2.6mm,bottom=2.6mm,
  before skip=11pt,after skip=13pt}
\newtcolorbox{claimhyp}[1]{breakable,enhanced jigsaw,pad at break*=2.5mm,
  colback=HYPbg,colframe=BBVio,boxrule=0.55pt,arc=1.3mm,
  colbacktitle=BBVio,coltitle=white,fonttitle=\bfseries\footnotesize,
  title={#1},left=3mm,right=3mm,top=2.6mm,bottom=2.6mm,
  before skip=11pt,after skip=13pt}
\newtcolorbox{claimqual}[1]{breakable,enhanced jigsaw,pad at break*=2.5mm,
  colback=QUALbg,colframe=BBGray,boxrule=0.55pt,arc=1.3mm,
  colbacktitle=BBGray,coltitle=white,fonttitle=\bfseries\footnotesize,
  title={#1},left=3mm,right=3mm,top=2.6mm,bottom=2.6mm,
  before skip=11pt,after skip=13pt}
% ---- lists with colour-coded square markers ---------------------------
\setlist[itemize,1]{label=\textcolor{BBDeep}{\rule[0.2ex]{0.58em}{0.58em}},
  leftmargin=1.5em,itemsep=2pt,topsep=4pt,parsep=0pt}
\setlist[itemize,2]{label=\textcolor{BBTeal}{\rule[0.2ex]{0.44em}{0.44em}},
  leftmargin=1.6em,itemsep=1.5pt,topsep=3pt}
\setlist[enumerate,1]{label=\textcolor{BBDeep}{\bfseries\arabic*.},
  leftmargin=1.7em,itemsep=2pt,topsep=4pt}
\setlist[enumerate,2]{label=\textcolor{BBTeal}{\bfseries\alph*)},
  leftmargin=1.9em,itemsep=1.5pt}
% ---- running heads: chapter left, page number right, hairline rule ----
\clearpairofpagestyles
\ihead{\headmark}
\ohead{\pagemark}
\setkomafont{pagehead}{\footnotesize\color{BBGray}}
\setkomafont{pagenumber}{\footnotesize\color{BBGray}}
% ---- typography discipline -------------------------------------------
\KOMAoptions{parskip=half-}
\widowpenalty=10000
\clubpenalty=10000
\displaywidowpenalty=10000
\emergencystretch=3em
\renewcommand{\arraystretch}{1.18}
\addtokomafont{section}{\color{BBDeep}}
\addtokomafont{subsection}{\color{BBDeep}}
\setcounter{tocdepth}{1}
\newcommand{\plate}[1]{\par\bigskip\noindent{\footnotesize\itshape\color{BBGray}#1}\par\medskip}
\newcommand{\bbpart}[1]{\par\bigskip\noindent{\large\bfseries\color{BBDeep}#1}\par\nobreak
  \smallskip\noindent{\color{BBDeep}\rule{\linewidth}{0.4pt}}\par\medskip}
\hypersetup{hidelinks,
  pdftitle={""" + meta["title"] + r"""},
  pdfauthor={wild8highlander},
  pdfsubject={""" + meta["subject"] + r"""},
  pdfkeywords={""" + meta["pdfkeywords"] + r"""},
  pdfcreator={b-bridge release generator v3},
  pdfproducer={XeLaTeX via tectonic}}
\begin{document}
"""

def titlepage_tex(lang: str, meta: dict) -> str:
    return r"""\begin{titlepage}
\thispagestyle{empty}
\begin{tikzpicture}[remember picture, overlay]
  \draw[BBDeep, line width=1.8pt]
    ([xshift=13mm,yshift=-13mm]current page.north west) rectangle
    ([xshift=-13mm,yshift=13mm]current page.south east);
  \draw[BBDeep, line width=0.6pt]
    ([xshift=16.5mm,yshift=-16.5mm]current page.north west) rectangle
    ([xshift=-16.5mm,yshift=16.5mm]current page.south east);
\end{tikzpicture}%
\centering
\vspace*{20mm}
{\footnotesize\scshape\color{BBDeep}""" + meta["kicker"] + r"""}\\[16mm]
{\Huge\bfseries\color{BBDeep}""" + meta["title1"] + r"""}\\[7mm]
{\huge """ + meta["title2"] + r"""}\\[9mm]
{\color{BBDeep}\rule{0.62\textwidth}{0.9pt}}\\[8mm]
{\large\itshape """ + meta["subtitle"] + r"""}\\[26mm]
{\large\scshape """ + meta["author"] + r"""}\\[3mm]
{\small """ + meta["affil"] + r"""}\\[4mm]
{\small\color{BBGray}""" + meta["version_line"] + r"""}
\vfill
{\footnotesize
\begin{tabular}{@{}r@{\hspace{1em}}l@{}}
Repository & \color{BBDeep}\href{""" + REPO_URL + r"""}{""" + REPO_SHORT + r"""}\\
Release    & \texttt{research\_col\_smar/\allowbreak research\_b\_bridge/\allowbreak b\_bridge\_release}\\
Source     & \texttt{latex/monograph\_""" + lang + r""".tex} (this document)\\
License    & \color{BBDeep}\href{""" + REPO_URL + r"""/blob/main/LICENSE.md}{""" + meta["license_note"] + r"""}\\
Copyright  & © 2026 """ + AUTHOR_LEGAL + r""". All rights reserved.\\
Build      & """ + meta["colophon_build"] + r""" · """ + VERSION + r"""\\
\end{tabular}}
\vspace*{16mm}
\end{titlepage}
"""


# ======================================================================
# 6. assembly: monograph tex
# ======================================================================
def assemble_monograph(lang: str, body: str, abstract) -> str:
    meta = META[lang]
    tex = [monograph_preamble(lang, meta)]
    tex.append(titlepage_tex(lang, meta))
    tex.append(r"\pagenumbering{roman}")
    if abstract:
        tex.append(r"\begin{center}{\large\bfseries\color{BBDeep} "
                   + meta["abstract_word"] + r"}\end{center}")
        tex.append(r"\medskip")
        for kind, t in abstract:
            if kind == "p":
                tex.append(texify(t, lang) + "\n")
            else:
                t = re.sub(r"^(keywords?|ключевые слова)\s*:\s*", "", t,
                           flags=re.I)
                tex.append(r"\bigskip\noindent\textbf{" + meta["keywords_word"]
                           + r":} " + texify(t, lang))
        tex.append(r"\clearpage")
    tex.append(r"\tableofcontents")
    tex.append(r"\clearpage")
    tex.append(r"\pagenumbering{arabic}")
    tex.append(body)
    tex.append(r"\end{document}")
    return "\n".join(tex)


# ======================================================================
# 7. beamer driver: pptx -> slides_{en,ru}.tex
# ======================================================================
SLIDE_TEXT_FIXES = [
    # the pptx run-splitting flattened the D1 exponent and subscripts
    ("Cs = 1 / ( π · (3CK/2)3/4 · √κS(Δ) )",
     "C_s = 1 / ( π · (3C_K/2)^{3/4} · √κ_S(Δ) )"),
    ("Cs = 1 / ( π · (3CK/2)3/4 · √κ_S(Δ) )",
     "C_s = 1 / ( π · (3C_K/2)^{3/4} · √κ_S(Δ) )"),
]

SLIDE_COLORS = r"""
\definecolor{BBDeep}{HTML}{""" + PALETTE["deep"] + r"""}
\definecolor{BBTeal}{HTML}{""" + PALETTE["teal"] + r"""}
\definecolor{BBAmb}{HTML}{""" + PALETTE["amb"] + r"""}
\definecolor{BBGray}{HTML}{""" + PALETTE["gray"] + r"""}
\definecolor{THMbg}{HTML}{""" + PALETTE["thm_bg"] + r"""}"""


def slides_preamble(lang: str, meta: dict) -> str:
    return r"""%% generated by gen_release_latex.py v3 — do not edit by hand
\documentclass[11pt,aspectratio=169]{beamer}
\usepackage{fontspec}
\usepackage[""" + meta["other_lang"] + r""",""" + meta["doc_lang"] + r"""]{babel}
\usepackage{amsmath,amssymb,booktabs,tabularx,array}
\usepackage[most]{tcolorbox}
\usepackage{tikz}
\usetikzlibrary{calc}
\usepackage{hyperref}
\setmainfont{Liberation Serif}
\setsansfont{Liberation Sans}
\setmonofont{Liberation Mono}
""" + SLIDE_COLORS + r"""
\setbeamertemplate{navigation symbols}{}
\setbeamercolor{structure}{fg=BBDeep}
\definecolor{BBInk}{HTML}{1A1A1A}
\setbeamercolor{normal text}{fg=BBInk}
\setbeamercolor{frametitle}{fg=white,bg=BBDeep}
\setbeamerfont{frametitle}{size=\large,series=\bfseries}
\setbeamertemplate{frametitle}{\nointerlineskip
  \begin{beamercolorbox}[wd=\paperwidth,ht=1.35em,dp=0.55em,
    leftskip=3.5mm,rightskip=3.5mm]{frametitle}%
    \usebeamerfont{frametitle}\insertframetitle
  \end{beamercolorbox}}
\setbeamertemplate{itemize item}{\textcolor{BBDeep}{\rule[0.2ex]{0.5em}{0.5em}}}
\setbeamertemplate{itemize subitem}{\textcolor{BBTeal}{\rule[0.25ex]{0.36em}{0.36em}}}
\setbeamertemplate{itemize subsubitem}{\textcolor{BBAmb}{\rule[0.25ex]{0.28em}{0.28em}}}
\setbeamertemplate{enumerate item}{\textcolor{BBDeep}{\bfseries\insertenumlabel.}}
\setbeamercolor{block title}{fg=white,bg=BBDeep}
\setbeamercolor{block body}{fg=BBInk,bg=THMbg}
\setbeamertemplate{footline}{\leavevmode\hfill
  {\scriptsize\color{BBGray}\insertframenumber\,/\,\inserttotalframenumber}%
  \hspace*{3.5mm}\vspace*{2.2mm}}
\hypersetup{hidelinks,
  pdftitle={""" + meta["title"] + r""" — presentation},
  pdfauthor={wild8highlander},
  pdfsubject={""" + meta["subject"] + r"""},
  pdfcreator={b-bridge release generator v3},
  pdfproducer={XeLaTeX via tectonic}}
\begin{document}
"""


def _slide_title_frame(lang: str, meta: dict) -> str:
    return r"""\begin{frame}[plain]
\begin{tikzpicture}[remember picture, overlay]
  \draw[BBDeep, line width=1.4pt]
    ([xshift=6mm,yshift=-6mm]current page.north west) rectangle
    ([xshift=-6mm,yshift=6mm]current page.south east);
  \draw[BBDeep, line width=0.5pt]
    ([xshift=8.2mm,yshift=-8.2mm]current page.north west) rectangle
    ([xshift=-8.2mm,yshift=8.2mm]current page.south east);
\end{tikzpicture}%
\centering
\vspace*{8mm}
{\footnotesize\scshape\color{BBDeep}""" + meta["kicker"] + r"""}\\[7mm]
{\LARGE\bfseries\color{BBDeep}""" + meta["title"] + r"""}\\[4mm]
{\color{BBDeep}\rule{0.55\paperwidth}{0.8pt}}\\[3.5mm]
{\large\itshape """ + meta["subtitle"] + r"""}\\[9mm]
{\normalsize\scshape """ + meta["author"] + r"""}\\[1.5mm]
{\footnotesize """ + meta["affil"] + r"""}\\[2mm]
{\footnotesize\color{BBGray}""" + meta["version_line"] + r"""}
\vfill
{\scriptsize\color{BBGray}%
Repository: {\color{BBDeep}\href{""" + REPO_URL + r"""}{""" + REPO_SHORT + r"""}}%
 · License: {\color{BBDeep}\href{""" + REPO_URL + r"""/blob/main/LICENSE.md}{IPL-RP-1.0}}\\
© 2026 """ + AUTHOR_LEGAL + r"""}\vspace*{3mm}
\end{frame}
"""


def _slide_colophon_frame(lang: str, meta: dict) -> str:
    if lang == "en":
        ttl = "Colophon"
        lines = [
            "Release state (2026-12-13): the R7 addendum is complete.",
            "Claims ledger: 125 verified entries · gates: 125/149 · "
            "registered deviations: 14 · manifest: 845 files.",
            "Every number is recomputed from the pinned protocols on every build "
            "by the honesty engine.",
        ]
        note = ("Monograph: B-BRIDGE\\_monograph\\_EN (docx/pdf) · "
                "LaTeX: latex/monograph\\_en.tex")
    else:
        ttl = "Колофон"
        lines = [
            "Состояние релиза (13.12.2026): приложение R7 завершено.",
            "Реестр утверждений: 125 проверенных записей · врата: 125/149 · "
            "зарегистрированных отклонений: 14 · манифест: 845 файлов.",
            "Каждое число пересчитывается из закреплённых протоколов при каждой "
            "сборке движком честности.",
        ]
        note = ("Монография: B-BRIDGE\\_monograph\\_RU (docx/pdf) · "
                "LaTeX: latex/monograph\\_ru.tex")
    out = ["\\begin{frame}[plain]{" + ttl + "}", "\\small"]
    out.append("\\begin{itemize}")
    for ln in lines:
        out.append("  \\item " + texify(ln, lang))
    out.append("\\end{itemize}")
    out.append(r"\bigskip")
    out.append(r"\begin{tcolorbox}[colback=THMbg,colframe=BBDeep,boxrule=0.5pt,"
               r"arc=1mm,left=3mm,right=3mm,top=2mm,bottom=2mm]")
    out.append(r"\footnotesize Repository: \href{" + REPO_URL + "}{" + REPO_SHORT
               + r"}\\")
    out.append(r"Release path: \texttt{research\_col\_smar/research\_b\_bridge/"
               r"b\_bridge\_release}\\")
    out.append(r"License: " + meta["license_note"] + r"\\")
    out.append(r"© 2026 " + AUTHOR_LEGAL + r" · " + meta["colophon_build"])
    out.append(r"\end{tcolorbox}")
    out.append(r"\medskip\footnotesize\color{BBGray}" + note)
    out.append("\\end{frame}")
    return "\n".join(out)


def _beamer_table(rows, lang, chunk=13):
    ncol = max(len(r) for r in rows)
    rows = [r + [""] * (ncol - len(r)) for r in rows]
    head = [texify_head(c) for c in rows[0]]
    body = [[texify(c, lang) for c in r] for r in rows[1:]]
    colspec = " ".join(["l"] * ncol)
    out = []
    for k in range(0, len(body), chunk):
        part = body[k:k + chunk]
        out.append("{\\footnotesize\\begin{tabular}{" + colspec + "}")
        out.append("\\toprule")
        out.append(" & ".join("\\textbf{" + c + "}" for c in head) + " \\\\")
        out.append("\\midrule")
        for r in part:
            out.append(" & ".join(r) + " \\\\")
        out.append("\\bottomrule\\end{tabular}}\\medskip")
    return "\n".join(out)


def pptx_to_beamer(pptx_path, lang: str, meta: dict) -> str:
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    prs = Presentation(str(pptx_path))
    img_dir = OUT / "figslides"
    img_dir.mkdir(parents=True, exist_ok=True)
    out = [slides_preamble(lang, meta)]
    out.append(_slide_title_frame(lang, meta))

    def _slide_text(raw: str) -> str:
        t = raw
        for a, b in SLIDE_STAMPS:
            if a in t:
                t = t.replace(a, b)
        for a, b in SLIDE_TEXT_FIXES:
            t = t.replace(a, b)
        for g in "\u25a4\u25a6\u25a7\u25a8\u2726\u2727\u2736\u25c6\u25c7":
            t = t.replace(g, "")
        # pptx flattened subscripts: restore the canonical pseudo-notation
        t = re.sub(r"\bκS", "κ_S", t)
        t = re.sub(r"\bCs(?=[\s=(/·,])", "C_s", t)
        t = re.sub(r"\bCK(?=[\s=(/·,])", "C_K", t)
        t = re.sub(r"^[\u2022\u25aa\u25a0\u25cf\u2023\u2726\u2043-]\s*", "", t)
        return pre_clean(t).strip()
    img_n = 0
    for si, slide in enumerate(prs.slides, 1):
        if si == 1:
            continue  # replaced by the dedicated title frame
        items = []
        for sh in slide.shapes:
            top = sh.top if sh.top is not None else 0
            left = sh.left if sh.left is not None else 0
            stype = getattr(sh, "shape_type", None)
            if stype == MSO_SHAPE_TYPE.PICTURE:
                try:
                    blob, ext = sh.image.blob, sh.image.ext
                except Exception:
                    continue
                img_n += 1
                fname = f"slide{si:02d}_{img_n:02d}.{ext}"
                (img_dir / fname).write_bytes(blob)
                items.append(("pic", top, left, fname))
            elif getattr(sh, "has_table", False) and sh.has_table:
                rows = [[c.text.strip() for c in r.cells] for r in sh.table.rows]
                items.append(("table", top, left, rows))
            elif sh.has_text_frame:
                paras = [(pp.level, _slide_text(pp.text))
                         for pp in sh.text_frame.paragraphs
                         if _slide_text(pp.text)]
                if paras:
                    items.append(("text", top, left, paras))
        if not items:
            continue
        items.sort(key=lambda it: (it[1], it[2]))
        # frame title: first paragraph of the topmost text item
        title = ""
        if items and items[0][0] == "text":
            title = items[0][3][0][1]
            if len(items[0][3]) == 1:
                items = items[1:]  # title-only shape consumed
        title = re.sub(r"\s+", " ", title).strip()
        title = texify_head(title) if title else ""
        if len(title) > 96:
            title = title[:93] + "…"
        content = []
        for kind, top, left, payload in items:
            if kind == "text":
                if len(payload) == 1:
                    content.append("{\\large " + texify(payload[0][1], lang)
                                   + "}\\par\\medskip")
                else:
                    base = payload[0][0]
                    depth = 1
                    content.append("\\begin{itemize}")
                    for lvl, txt in payload:
                        rel = max(0, min(2, lvl - base))
                        while depth < rel + 1:
                            content.append("\\begin{itemize}")
                            depth += 1
                        while depth > rel + 1:
                            content.append("\\end{itemize}")
                            depth -= 1
                        content.append("  \\item " + texify(txt, lang))
                    while depth > 0:
                        content.append("\\end{itemize}")
                        depth -= 1
                content.append("\\medskip")
            elif kind == "table":
                content.append(_beamer_table(payload, lang))
            elif kind == "pic":
                content.append("\\begin{center}\\includegraphics"
                               "[width=0.86\\linewidth,height=0.44\\textheight,"
                               "keepaspectratio]{figslides/" + payload + "}\\end{center}")
        if not content:
            continue
        out.append("\\begin{frame}[t,allowframebreaks]{" + title + "}")
        out.append("\n".join(content))
        out.append("\\end{frame}")
    out.append(_slide_colophon_frame(lang, meta))
    out.append("\\end{document}")
    return "\n".join(out)


# ======================================================================
# 8. latex/README.md
# ======================================================================
LATEX_README = """# LaTeX sources — b-bridge release (v3 editorial rebuild)

Generated by `tools/gen_release_latex.py` from the release docx/pptx masters
(same content, editorial pass applied: docx artifacts removed, real math,
colour-coded claim boxes, print-quality running heads).

Files:
- `monograph_en.tex` / `monograph_ru.tex` — KOMA `scrartcl` monographs:
  academic title page with a double rule frame, repository link and the
  IPL-RP-1.0 license note; running heads (chapter left, page right);
  five colour-coded breakable `tcolorbox` claim environments (theorem /
  numerical result / deviation / hypothesis / qualifier); colour square
  list markers; `xltabular` long tables; display equations.
- `slides_en.tex` / `slides_ru.tex` — Beamer decks (16:9) with the same
  visual system.
- `figslides/` — slide pictures extracted from the pptx decks.

Build with any XeLaTeX engine, e.g.:

    tectonic latex/monograph_en.tex
    tectonic latex/monograph_ru.tex
    tectonic latex/slides_en.tex
    tectonic latex/slides_ru.tex

Regenerate the sources after content changes:

    python3 tools/gen_release_latex.py
"""


# ======================================================================
# 9. main
# ======================================================================
def _release_file(subdir: str, ext: str) -> Path:
    hits = sorted((REL / subdir).glob(f"*.{ext}"))
    if not hits:
        raise FileNotFoundError(f"no .{ext} in {REL / subdir}")
    return hits[0]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "figslides").mkdir(exist_ok=True)
    for lang in ("en", "ru"):
        sub = "monograph_EN" if lang == "en" else "monograph_RU"
        docx = _release_file(sub, "docx")
        body, abstract = docx_to_tex(docx, lang)
        tex = assemble_monograph(lang, body, abstract)
        (OUT / f"monograph_{lang}.tex").write_text(tex, encoding="utf-8")
        print("wrote", OUT / f"monograph_{lang}.tex", f"({len(tex)} chars)")
        psub = "presentation_EN" if lang == "en" else "presentation_RU"
        pptx = _release_file(psub, "pptx")
        tex = pptx_to_beamer(pptx, lang, META[lang])
        (OUT / f"slides_{lang}.tex").write_text(tex, encoding="utf-8")
        print("wrote", OUT / f"slides_{lang}.tex", f"({len(tex)} chars)")
    (OUT / "README.md").write_text(LATEX_README, encoding="utf-8")
    print("latex/README.md updated")


if __name__ == "__main__":
    main()
