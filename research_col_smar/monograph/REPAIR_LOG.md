# REPAIR LOG · research_col_smar · 2026-12-17

This log documents every defect found and fixed in the monograph package
(`monograph/research_col_smar/`) and the surrounding verification tools.
Nothing below is a stylistic preference: each item is a factual error,
an inconsistency, or a stale artifact that contradicted the repo's own
authoritative documents (`reports/PHI_FORMULA_FIXES.md`,
`reports/PHI_MONOGRAPH_VERIFICATION.md`, `reference/phi_monograph_extract.txt`,
the L17 lab `tools/nsb_extra_research.py`, and both monograph READMEs).

## 1. The φ-monographs carried the superseded dynamic block (root cause)

**What was wrong.** The DOCX/PDF editions of «Двухслойные φ-аттракторы…»
(`PHI_MONOGRAPH_RU/EN.docx/pdf`) contained the *superseded* √φ-block of the
dynamic theory: universal constants κ = (3.127413, 1.251378, 1.142723),
growth rates σ = (0.497743, 0.199163, 0.181870), the breathing cycle
f = 154/24, the golden barrier ρ ≤ √φ, the calibration γ ≈ 77.2 with the
threshold C_s,crit = 0.0803, the static q = ρ² golden equation and the
κ-cubic with sums Σκ = −2φ.

The repo's own authoritative sources — the two READMEs, the reports,
`reference/phi_monograph_extract.txt`, the committed L17 artifacts of
2026-12-15 (`results/extra17_phiaudit_20261215_*.txt`, bin k = 119) and the
git history (commits `7fb75ef`/`e9511d9` of 2026-12-16, overwritten at
`fe225a8`/`fa2491f`) — all declare and verify the **corrected block**:
κ = (2.612000, 1.672579, 1.060580), σ(1·1·φ·φ) = (0.415713, 0.266199,
0.168797), f = 119/24 ≈ 4.9583, barrier ρ ≤ φ (ρ_max = 1.617938 < φ,
gap 9.6·10⁻⁵), γ ≈ 65, C_s,crit ≈ 0.0801, the equilibrium geometry
ρ = R₁/R₂ = φ, the reduced zero-drift condition (5′) with theorems L17-1
(Cassini no-solution for a·b·b·c) and L17-2 (degenerate a·a·b·b family).

**How it was fixed.** The corrected block was transplanted into both extended
editions (RU and EN) section by section: abstract, notations, §1, §2.2, §2.3,
§3.2, §4.1, §5.1–5.5, Tables 5–6, Fig. 5, appendices Г, Д, X, Z (validation
rows recalculated), conclusions. The extended-only practical material
(§5.5, Appendix B.2) was recalculated for the corrected geometry
(E_kin = 3/π = 0.954930, the identity (1+φ²)·(1/φ² + 1 + 1/(φ²+1)) = 6,
the φ-rectangle distances {φ, 1, √(φ²+1)}·R₂).

**Independent verification.** Every number was re-derived before insertion:
the raw-Kirchhoff linearization at the φ-rectangle reproduces
σ = (0.415712628, 0.266199283, 0.168796542) → κ = 2πσ = (2.611999, 1.672579,
1.060580) and the universal cubic coefficients
S̃₁ = 34 − (52/5)√5 ≈ 10.744893034, S̃₂ = (2001−828√5)/5 ≈ 29.907142926,
S̃₃ = (644−240√5)/5 ≈ 21.468737080 (checked at 40 digits, mpmath);
the breathing simulation (RK4, dt = 0.002, T = 24, Γ = 89·89·144·144)
reproduces ρ_max = 1.617938 and the dominant FFT bin k = 118–119 →
f = 119/24. After the merge the restored L17 lab (`tools/nsb_extra_research.py
--run 17`) re-verified the editions: WIN 16 · LOSS 0
(`results/extra17_phiaudit_20261217_200712.*`), and
`code/master_col_smar.py --self-test` passes 25/25 (V21 φ-algebra, V22 LES).

## 2. Verification tools were reverted to the stale block — restored

`tools/nsb_extra_research.py`, `tools/nsb_extra_research.jl`,
`code/master_col_smar.py`, `code/master_col_smar.jl` had been reverted
(commit `fa2491f`) to the superseded √φ-block, contradicting the reports.
Restored to the φ-block versions from git history and re-run; fresh
artifacts committed.

## 3. Wrong data in the main monographs (both languages)

* D.1 table: the L17 φ-audit verdict «WIN 13 · DRAW 0 · LOSS 2» → the
  published verdict **WIN 15 · DRAW 1 · LOSS 0** (16 checks; the draw row is
  the cross-language line).
* D.1 table: `monograph/` row «2 файла, 8.4 МБ» → **8 файлов, 28 МБ**
  (4 DOCX + 4 PDF + plates); `results/` «50+ файлов» → **80 файлов**;
  `tools/` «8 файлов» → **9 файлов**; the size of
  `nsb_extra_research.py` (173/173 KB) → **177 КБ / KB**.
* The English edition cited the **wrong Leray 1934 paper** (the 1933
  planar-flow note in J. Math. Pures Appl. 13) instead of the regularity
  paper the chapter actually uses: fixed to
  Leray J. «Essai sur le mouvement d'un fluide visqueux emplissant l'espace»
  // Acta Math. 1934. V. 63. P. 193–248 (as in the Russian edition).
* Mixed decimal separators and mixed ×/· in appendix D (RU: `0,17326`,
  `2,33×10⁻¹²`, `5,5×10⁻⁴`, …) normalized to the document convention
  (`0.17326`, `2.33·10⁻¹²`, `5.5·10⁻⁴`, …).

## 4. Kirchhoff consistency fix (§2.1 of the φ-monographs)

Equation (3) contained the factor 1/Γᵢ, contradicting (a) the complex form
(D.3) of Appendix Г.2, (b) both the old and the corrected spectra, and (c)
standard Kirchhoff physics: the velocity of a vortex is the sum of the
velocities induced by the others, without division by its own circulation.
Equation (2) is adjusted to match the Hamiltonian as printed
(Γᵢẋᵢ = 2 ∂H/∂yᵢ, Γᵢẏᵢ = −2 ∂H/∂xᵢ with H = −(1/4π)Σᵢ<ⱼΓᵢΓⱼ ln rᵢⱼ), so the
triple (1)–(2)–(3) is now mutually consistent and consistent with the
spectrum (D.5′)–(D.5″). Verified by finite-difference linearization
(max |J_analytic − J_fd| ≈ 3·10⁻¹¹).

## 5. Typos, wrong endings, terminology (Russian editions)

* «двумя лигами одного и того же каскада» → «двумя **лицами**…»;
  the leftover English word: «для однородной изотропной turbulence» →
  «…изотропной **турбулентности**»;
* «Немецкое тождество» (a machine-translation of *Germano*) → «Тождество
  **Германо**»; «Жермано–Лилли» → «Германо–Лилли» (φ-editions);
* the non-existent term «обезразличивание/обезвреживание» (dealiasing) →
  «деалиасинг / деалиасированная полоса» (7 occurrences);
* «палестрофийный сток» → «**палинстрофийный** сток» (palinstrophy);
* missing space: «исполнений.Математический мост» → «исполнений. Математический
  мост» (RU) / «implementations.The mathematical» → «implementations. The
  mathematical» (EN);
* «схемой Хьюна» → «схемой Хойна»; «(Коломбо-Хаффтер, уточнившее…)» →
  «(Коломбо–Хаффтер, уточнивш**ая**…)»; declension of the indeclinable
  «Лерея» → «Лере» (6 occurrences); «с случайными весами» was already
  correct in the extended editions.
* φ-editions: duplicate paragraph «Поскольку C_s ∝ √(Δ/⟨|ž̃|³⟩)…» removed;
  truncated sentence in Г.2 of the compact corrected edition completed in the
  merged text.

## 6. Empty pages

A page-by-page scan of all four PDFs (`pdftotext`, <40 characters per page)
found no blank body pages; the only text-less page is the full-page cover
image of the φ-editions (a deliberate design element, not a defect). The
LaTeX editions use `openany` so no blank versos are inserted before chapters.

## 7. New: LaTeX editions with a generator

`monograph/latex/` — the new LaTeX («archive») editions of all four
monographs with the generator `generate_tex.py` (DOCX masters → `.tex` →
tectonic/xelatex), a `Makefile`, and a README. The B-BRIDGE LaTeX generator
(`research_b_bridge/monograph/generators/generate_tex.py`) was exercised on
both languages and produces up-to-date archives.

## What was verified end-to-end

1. Independent 40-digit recomputation of the corrected spectrum, cubic and
   breathing cycle (mpmath + numpy).
2. The restored L17 lab re-verified the merged editions (WIN 16 · LOSS 0).
3. `code/master_col_smar.py --self-test`: 25/25.
4. Page-by-page emptiness scan of all eight PDFs (four DOCX-rendered +
   four LaTeX): no blank body pages.
5. Visual page inspection of the LaTeX editions (title page, TOC, tables,
   formula plates, callout boxes).
