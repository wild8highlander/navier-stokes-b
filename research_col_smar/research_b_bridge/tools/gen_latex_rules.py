# -*- coding: utf-8 -*-
"""LaTeX escaping + the pseudo-math -> LaTeX math battery."""
import re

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
    (R(r"([A-Za-z])⁽([" + SUP_CLS + r"]+)⁾"),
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
