# CHANGELOG.md — research_b_bridge

All notable changes to this module. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); the module's
versioning is date-based, and every entry below is machine-checkable
against the pinned protocols (`MANIFEST.sha256` at the folder root; regenerate it
after any edit — see docs/AUDIT_2026-12-11.md §5).

## [v2.1] — 2026-12-11

### Changed — visual upgrade ("HD pass")
* `make_figures.py`: every figure regenerated at **300 dpi** (was 200)
  with a refined style sheet (lighter grid, stronger ink, tuned legend and
  annotation boxes) — fig1–fig11, English and Russian sets.
* **Animated figures** added: `code/make_gifs.py` renders six deterministic
  GIFs from the pinned protocols and the pinned P4 trajectory (English and
  Russian label sets): the DNS vorticity evolution, the B_θ polarization
  rotation morphing a DNS snapshot, the filter-width blur with the live
  κ_S(Δ) trace, the universality-curve build-up, the 16-realization
  ensemble build-up and the dynamic-procedure response vs the insertion
  theorem. GIFs are visualizations only — every plotted number comes from
  the pinned protocols.

### Added — Research No. 9: the viscosity ladder
* `code/09_viscosity_ladder.py`, `data/p9i_viscosity_ladder.json`,
  `theory/09_viscosity_ladder.md` (+ RU), `assets/{,ru/}fig11_viscosity_ladder.*`.
* The 48³-accessible subset of ROADMAP R1: ν ∈ {0.0035 … 0.01} trades
  Reynolds number for resolution (k_max/k_η), quantifying the
  resolution/Reynolds trade-off and the Route-A/B pair along the ladder.

### Removed
* `PUSH_INSTRUCTIONS.md` — removed at the owner's request (the landing
  recipe is one line now: copy into `research_col_smar/`, verify
  `sha256sum -c MANIFEST.sha256`, commit; the audit trail of the D1
  finding is preserved in docs/AUDIT_2026-12-11.md).

## [v2] — 2026-12-11

### Added — Research No. 5: filter-width scaling of the two routes
* `code/05_filter_scaling.py`, `data/p5e_filter_scaling.json` (152 KB),
  `theory/05_filter_scaling.md`, `assets/{,ru/}fig7_filter_scaling.{png,svg}`.
* The designated follow-up of No. 1 §5 / No. 4 §7.3: κ_S(Δ), N_G(Δ) and
  the Route-A/B consistency gap over Δ/dx ∈ {1,2,3,4,6} × {sharp,
  gaussian} on the pinned DNS ensemble (24 snapshots × 10 configs).
* Gate G1: **bitwise reproduction** of the pinned No. 4 ensemble
  (max abs diff = 0.0). Headline: Route-B share `C_s^B/C_s,A` grows
  0.125 → 0.335 with Δ (sharp); C_K-implied falls 4562 → 6.4; κ_S
  plateau [1.1385, 1.1467]; forward fraction 100 % at every Δ ≥ 2.

### Added — Research No. 6: the b-response of the dynamic procedure
* `code/06_dynamic_b_procedure.py`, `data/p6f_dynamic_b_procedure.json`
  (18 KB), `theory/06_dynamic_b_procedure.md`,
  `assets/{,ru/}fig8_dynamic_b_procedure.{png,svg}`.
* New theorem **T-6B**: the exact O(s) response of the Germano-Lilly
  dynamic constant, `dC = (A₁D − AD₁)/D²` with explicit insertion
  functionals for the L and M kernels at both filter levels — verified
  to **1.1·10⁻⁷** on DNS fields (T-6A static numerator at 2Δ: 6.9·10⁻⁹).
* Headline: `dC·b ≈ −10⁻⁴` exceeds the dynamic base magnitude by factors
  8.4–136; the even channel stays ≤ 0.3 %; the raw dynamic constant is
  negative on 21/24 snapshots (backscatter detection, unclamped
  convention — reported, not gated).

### Added — Research No. 7: ensemble robustness (16 realizations)
* `code/07_ensemble_robustness.py`, `data/p7g_ensemble_robustness.json`
  (89 KB), `theory/07_ensemble_robustness.md`,
  `assets/{,ru/}fig9_ensemble_robustness.{png,svg}`.
* 8 gaussian + 8 coherent fresh realizations (seed 20261211, the No. 2
  machinery unchanged): probe linearity ≤ 3·10⁻⁸ on 16/16; forward sign
  16/16; manufactured constant `0.208 ± 0.011` (16/16 in the
  pre-registered band); w³-turnover `c₃ = −0.432 ± 0.030` (ensemble
  universal); even-channel scatter quantified (median 0.66, spread
  [0.10, 2.59]; subdominance |c₂/c₁| median 0.033).

### Added — module documentation
* `docs/` — the audit report (`AUDIT_2026-12-11.md`), the vocabulary
  (`GLOSSARY.md`), the open axes (`ROADMAP.md`) and this changelog.
* `PUSH_INSTRUCTIONS.md` — restored (see Fixed D1).

### Extended — theory documents No. 1–4
* Each carries a closing "v2 extension" section tying its designated
  follow-ups to the new researches; no pinned number was altered.

### Extended — code and figures infrastructure
* `code/make_figures.py`: three new figure functions (fig7–fig9, en+ru);
  verifies `b` against all six protocols at startup; default generates
  only fig7–9 so the pinned fig1–6 assets stay byte-stable; `--all`
  regenerates everything.
* `code/README.md`: the file table and the run-order block extended to
  the seven-study track.

### Fixed — audit findings (see docs/AUDIT_2026-12-11.md)
* **D1:** `PUSH_INSTRUCTIONS.md` restored — it was referenced by both
  READMEs and pinned in `MANIFEST.sha256` (71/72) but missing.
* **D2:** `code/01_audit_kappa.py` — the tensor-dump path resolution
  works from any placement (upward search + `B_BRIDGE_RESULTS`
  override); the pinned protocol `data/p1a_kappa_audit.json` was
  regenerated from the fixed source (numbers content-identical; only the
  code hash updated).
* **D3:** `code/sk_core.py` shipped (byte-identical pinned copy of the
  master-track core) — №4 is now genuinely self-contained and reproduces
  its protocol byte-identically from inside the module.
* **D4:** README verification block states the exact separation range
  "×51–2080" (coherent_r1 measures 51.49).

### Verified — full reproducibility pass
* №1: content-identical rerun (from the documented placement);
  №2, №3, №4: **byte-identical** protocol reruns (~11 min total);
  №5–7: fresh runs with `all_pass = true` and deterministic seeds.

### Unchanged — by design
* `data/p2b_b_response.json`, `data/p3c_joint_universality.json`,
  `data/p4d_dns_functional.json` — pinned protocols, byte-stable.
* `assets/fig1..fig6` (en+ru) — pinned figure assets.
* `push_packages/` — the historical per-study landing machinery
  (no2/no3/no4), preserved intact.

## [v1] — 2026-12-10

* Initial module: Research No. 1–4 (the phase-coherence program:
  κ_S closure audit, B_θ response theory, joint universality, the DNS
  measurement), 4 pinned protocols, 6 figures (en+ru), 3 preserved push
  packages, byte-identical code mirrors of the branch chain
  `research/no2-b-response` → `research/no3-joint-universality` →
  `research/no4-dns-functional`.
