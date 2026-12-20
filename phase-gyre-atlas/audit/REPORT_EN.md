# Phase·Gyre Atlas — Reproduction & Independent Verification Audit

**Date:** 2026-12-20 · **Clone:** `wild8highlander/navier-stokes-b@main` → `/home/user/navier-stokes-b`
**Subject:** `phase-gyre-atlas/` — the eight plates (studies №28–№35), the bilingual RU/EN atlas of the rotation response of `B_θ`.

This report is the outcome of an independent audit: provenance verification of the whole tree, byte-level reproduction of all seven pinned protocols with the atlas's own engines, cross-check of the 26 headline numbers of the front door, and a **new experiment** — an independent implementation of the `B_θ` operator on new fields plus a misalignment sweep in μ (a sweep that does not exist in the atlas).

---

## 0. Summary

| Audit | Result | Detail |
|---|---|---|
| **A. Provenance** (513 files, SHA-256) | ✅ PASS | 0 mismatches vs `Catalog/SHA256SUMS.txt`; MANIFEST table correct; EN/RU protocol pairs byte-identical; 18/18 integrity hashes located; constants `b`, `θ_b` within 1 ULP |
| **B. Reproduction** (7 protocols) | ✅ PASS | P29 — **byte-identical**; P30–P34 — all gate verdicts identical, values converge to machine noise; P28 — gates identical (2 degenerate 0/0 ratios on the Beltrami case) |
| **C. Headline numbers** | ✅ 26/26 | every front-door number reconciles with its pinned protocol (2 rounding notes, §4) |
| **D. Independent law check** (new code, new fields) | ✅ 8/9 gates | exact shields L0–L3 confirmed; enstrophy near-shield L4 confirmed; cubic channel L5 confirmed |
| **E. New experiment: the μ sweep** | 🔬 discovery | response exactly 0 at μ=0 (Beltrami no-go at family level); `F₁(μ) ≈ −0.252·μ√(1−μ²)`, R² = 0.909; the linear hypothesis is **falsified** |

---

## 1. Audit A — provenance & integrity

Script: `code/verify_checksums.py` → `results/checksum_audit.json`

1. **Full tree vs catalog.** All 513 files listed in `Catalog/SHA256SUMS.txt` are byte-identical in the clone (0 mismatches, 0 missing, 0 extra). The manifest's "zero data loss, byte-identical" contract holds literally.
2. **MANIFEST protocol table.** All 7 quoted SHA-256 digests of the pinned protocols match the actual files.
3. **EN ↔ RU pairs.** The seven protocol pairs (e.g. `response-spectrum.protocol.json` ↔ `p28x_response_spectrum.json`) are byte-identical within each pair.
4. **GYRE archive anchors.** The protocol copies in `GYRE_Research/data/archive_anchor/` are byte-identical to the plate originals.
5. **Integrity chains.** Every protocol of №28–№32 carries `sha256_of_code` (plus dependency hashes for `02_b_response_experiment.py`, `p4_dns_les.py`, `26_lemniscate_track.py`). All 18 hashes were located in the repository; notably `sha256_of_code` points at the **RU engines** (`Phases/RU/PXX/code/…`) — the actual protocol producers — while the EN engines are the path-bridged copies (different self-hashes). Reproduction (§2) therefore runs the RU engines.
6. **Constants.** `b = 1/(4π+2√3)` and `θ_b = arcsin b` recomputed at 60 digits (mpmath): the pinned doubles sit 1 ULP off the correctly rounded values (abs errors 6.9·10⁻¹⁸ and 1.4·10⁻¹⁷) — full agreement.

**Hygiene findings (no scientific impact):**
- the catalog contains 4 compiled Python cache files (`__pycache__/…cpython-312.pyc`) — candidates for removal from git and from the catalog;
- the protocols of Plates Ⅵ–Ⅶ (`proj-lamb-delta`, `creative-atlas-p34en`) are the only ones **without** an `integrity` block (Plates Ⅰ–Ⅴ have engine self-hashes). Recommended addition.

## 2. Audit B — protocol reproduction

Scripts: `code/rerun_engine.py`, `code/compare_protocols.py` → `results/reproduction_audit.json`

Method: assemble an upstream-style scratch directory from **byte-identical copies** of the RU engines + the bridge dependencies (`sk_core.py` etc.), run each engine with `BB_OUT_DATA` pointing into the audit sandbox (the repository is never modified), then compare against the pinned JSON at three levels: (i) raw bytes, (ii) field-by-field with a machine-noise floor (≤10⁻¹² absolute or ≤10⁻⁶ of scale), (iii) gate verdicts strictly and separately.

| Plate | Status | Gates | Values | Wall time |
|---|---|---|---|---|
| Ⅰ · №28 (P28) | **REPRODUCED_NOISY** | 14/14 identical | 522 of 524 significant values match; 2 degenerate 0/0 ratios on Beltrami (F₁ ≈ 10⁻¹¹ — machine zero) | 58 s |
| Ⅱ · №29 (P29) | **BITWISE** ✨ | 7/7 | file byte-identical | 111 s |
| Ⅲ · №30 (P30) | **REPRODUCED** | 11/11 | all values at machine noise / ≤10⁻⁴ rel | 532 s |
| Ⅳ · №31 (P31) | **REPRODUCED** | 10/10 | identical (noise ≤ 10⁻¹⁵) | 408 s |
| Ⅴ · №32 (P32) | **REPRODUCED** | 11/12 + DB10 "filed" — as pinned | identical (noise ≤ 10⁻¹²) | 2653 s |
| Ⅵ · №33 (P33) | **REPRODUCED** | 8 pass + 2 filed (PL7·PL8) — identical | identical | 52 s |
| Ⅶ · №34 (P34) | **REPRODUCED** | 5/5 experiments | identical (noise ≤ 10⁻¹¹) | 57 s |

**About P28's residual differences.** Both sit on the `ABC_Beltrami` case where the F-channel response is identically degenerate (L0: fixed point): `F1_rel_vs_fit` and `odd_even_F_theta_b` are ratios of the form (noise·10⁻¹¹)/(noise·10⁻¹¹); they are structurally undefined and no gate consumes them (R8 is skipped on the Beltrami case). All substantive values — including the second-order-law residuals H_rel ~ 10⁻⁶…10⁻⁴ against a 5·10⁻³ gate threshold — agree within ≤ 4·10⁻⁵ relative: FFT round-off of different NumPy builds, amplified by finite differences on the θ-grid.

**Headline:** all 74 gates and all 3 honestly filed ones (DB10, PL7, PL8) reproduce verdict-for-verdict; "bitwise determinism" is literal for P29 and machine-noise-level for the rest.

## 3. Audit C — front-door numbers

Script: `code/crosscheck_numbers.py` → `results/numbers_crosscheck.json`

26/26 README claims reconcile with the pinned protocols. A selection:

| README claim | Source | Measured |
|---|---|---|
| `ΔE/E ≤ 9.0·10⁻¹⁶` | P28 `max_energy` | 8.999·10⁻¹⁶ |
| `Ω₁/Ω₀ ≤ 2.3·10⁻⁶` | P28 `max_O1_rel` | 2.268·10⁻⁶ |
| `8.9·10⁻¹⁶` (phase dev) | P29 `max_phase` | 8.882·10⁻¹⁶ |
| `Ω₁/Ω₀ = −0.289 ± 0.004` | P30, 24 snapshots | −0.2895 ± 0.0035 |
| `odd/even ≈ 4, 24/24` | P30 ensemble | 4.034, 24/24 |
| `−1.52 %` (core flux) | P31 `dPi_odd_mean` | −1.518 % |
| `≈ 0.47·ε` (exchange channel) | P31 `exch_ratio_mean` | 0.469 |
| `−1.80 %` (dissipation deficit, t=0) | P32 `dEps_odd[0]` | −1.803 % |
| `+0.11 %` (retained energy) | P32 `dE_odd_120_mean` | +0.108 % |
| `40×` (vs decoherent control) | P32 `contrast` | 41.2 |
| `99.87 %` (Q-share, Germano) | P33 `r14d_Q_share_mean` | 99.869 % |
| `19.46×` (ω̂-axis coherence) | P33 `b_vs_rand_ratio` | 19.456 |
| `2.7·10⁻¹⁶` (δ-energy exactness) | P33 `delta_scan` | 2.700·10⁻¹⁶ |
| `99.953 %` (LES, 120 steps) | P34 `E_ratio[-1]` | 99.9529 % |
| `−3.78 %` (Taylor–Green BKM peak) | P34 adaptive vs ctrl | −3.776 % |
| `27 kicks` | P34 `adaptive_kicks` | 27 |
| `10/10`, `175 years`, `78 years` | GYRE RG1–RG10 | 10/10; 1851–2025 = 175; `ledger_78y.csv` ✓ |
| `71 of 74` (gate ledger) | counted from protocols | exactly 74 = Ⅰ–Ⅵ (64) + Ⅷ (10); 71 pass + 3 filed |

## 4. Two rounding notes (not errors)

1. `even/odd ≤ 7.5·10⁻⁴` (cubic channel) — measured 7.488·10⁻⁴ (Taylor–Green); the claim is a 2-significant-figure rounding. The Beltrami case is excluded from the maximum **by definition of L0** (empty channel, 0/0 ratio).
2. `odd/even ≤ 1.8·10⁻⁴` (enstrophy, P28EN) — measured 1.8014·10⁻⁴; the strict "≤ 1.8·10⁻⁴" misses by 0.07 % due to 2-s.f. rounding. Substantively, full agreement.

## 5. Audit D — independent `B_θ` implementation on new fields

Script: `code/independent_btheta.py` → `results/independent_btheta.json` (see also `results/fig_misalignment_sweep.png`)

The operator was rewritten from scratch (Rodrigues rotation; spectral curl/divfree/strain; own field generators), borrowing no code from the atlas, and tested on **new** fields: the smooth Gaussian family `exp(−k²/300)` (the atlas's family shape but new seeds 404/505; grids 32³ and 48³), a rough white-noise family (new), Gaussian vortex tubes (new), and ABC-Beltrami.

| Gate (pre-registered) | Threshold | Measured | Verdict |
|---|---|---|---|
| G1 pointwise energy shield | ≤ 10⁻¹³ | 3.6·10⁻¹⁵ | ✅ |
| G2 Beltrami fixed point | shift ≤ 10⁻¹² | 4.1·10⁻¹⁶ | ✅ |
| G3 axis law | deviation ≤ 10⁻¹² | 0.0 | ✅ |
| G4 helicity first-order shield | H₁/hs ≤ 10⁻¹², odd order ≥ 2.5 | H₁/hs ≤ 10⁻²³, exponent 2.999 | ✅ |
| G5a near-shield, smooth family | \|Ω₁\|/Ω₀ ≤ 5·10⁻⁶, odd/even ≤ 2·10⁻² | 9.6·10⁻⁸ and 1.4·10⁻⁶; 9.9·10⁻⁴ and 3.2·10⁻³ | ✅ |
| G5b near-shield magnitude, rough family | ≤ 5·10⁻⁴ | 2.2·10⁻⁴ and 1.6·10⁻⁴ | ✅ |
| G6 cubic channel | odd exponent 0.7…1.3, even ≤ 10⁻² odd | 0.996; ≤ 8.7·10⁻³ | ✅ |
| G7a zero response at μ=0 | ≤ 10⁻¹² | exactly 0 | ✅ |
| G7b linearity in μ (audit's hypothesis) | Kendall τ = 1, R² ≥ 0.90 | τ = −0.31, R² = 0.16 | ❌ **falsified** |

**Observation (family dependence of L4).** The exact laws L0–L3 are universal and confirmed on every family. The quantitative near-shield L4 is a family property: on smooth Gaussian fields (like the atlas's synthetic set) \|Ω₁\|/Ω₀ ~ 10⁻⁸…10⁻⁶ with even-part dominance (odd/even ~ 10⁻³); on rough white-noise fields \|Ω₁\|/Ω₀ ~ 2·10⁻⁴ and odd/even ~ 0.2–0.3 (cascade-like structure, as on Plate Ⅲ's real DNS ensemble where odd/even ≈ 4). The atlas's phrasing ("near-shield on sign-symmetric synthetic fields") is not contradicted but refined: the 2.3·10⁻⁶ bound belongs to the smooth family.

## 6. Audit E — new experiment: the misalignment sweep

Plates Ⅲ/Ⅵ claim: the field splits into a `B_θ`-invariant parallel part (35.4 % of the energy) and a misaligned part carrying the whole response (μ = 0.778 on the pinned cascade). The atlas contains no **controlled** μ sweep. We built the family

`u(μ) = √(1−μ²)·u_Beltrami + μ·u_⊥` , μ ∈ {0, 0.1, …, 0.95} , 32³, smooth spectrum,

where μ² is exactly the misaligned energy share (components normalized and L²-orthogonal).

**Results** (11 points, `results/fig_misalignment_sweep.png`):

1. **The response is exactly 0 at μ = 0** — the Beltrami no-go confirmed at the level of the whole family, not just one point. Energy stays exact (drift ≤ 4·10⁻¹⁶) at every μ.
2. **The cubic response F₁(μ) is a smooth arc**, well described by `F₁ ≈ k·μ√(1−μ²)`: **R² = 0.909** at k = −0.252. Physically transparent: the response needs both misalignment (μ) and the parallel scaffold (√(1−μ²)); on the purely random component (μ→1) the contribution falls off.
3. **The linear hypothesis "response ∝ μ" is falsified** (pre-registered gate G7b: R² = 0.16): the enstrophy first-order coefficient Ω₁(μ) is non-monotone, changes sign near μ ≈ 0.6, and carries low-level wiggle at small μ. Misalignment is **necessary but not sufficient** for linear growth: the response magnitude and sign depend on the alignment geometry.

In our view this is the audit's most interesting scientific output: the first controlled "response–misalignment" curve for `B_θ`, with the analytically simple `μ√(1−μ²)` approximation.

## 7. Recommendations for the repository

1. **Plate IX (or an Ⅵ addendum): "The Misalignment Sweep"** — the data and formula of §6 are ready; they fit naturally into the "address and reach of the brake" arc.
2. Remove the 4 `.pyc` files from git/the catalog; add `__pycache__/` to the atlas tree's `.gitignore`.
3. Add `integrity` blocks (engine self-SHA-256) to the Ⅵ–Ⅶ protocols — as in Ⅰ–Ⅴ.
4. In the README line "even/odd ≤ 7.5·10⁻⁴" add the footnote "(Beltrami case excluded by L0)"; change "odd/even ≤ 1.8·10⁻⁴" to "≈ 1.8·10⁻⁴ (2 s.f.)".
5. The audit scripts can live in `verification/atlas_audit/` as a standing check (all deterministic; none touch pinned files).

## 8. Reproducing this audit

```bash
python3 code/verify_checksums.py      # A: provenance
python3 code/rerun_engine.py all      # B: engine reruns (P32 ~ 45 min)
python3 code/compare_protocols.py     # B: protocol comparison
python3 code/crosscheck_numbers.py    # C: README number reconciliation
python3 code/independent_btheta.py    # D+E: independent check + μ sweep
python3 code/make_sweep_figure.py     # the §6 figure
```

Requirements: Python 3.11+, NumPy, SciPy (mpmath optional), Matplotlib.

---

*The audit was performed independently; the repository's pinned files were never modified. All results are in `results/`; the reproduced protocols are in `reproduced/`.*
