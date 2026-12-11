# code/ — the b-bridge research track (Research No. 1–4)

The executable layer of the phase-coherence program: deriving the
Smagorinsky–Kolmogorov constants from the geometric correction
`b = 1/(4π + 2√3)` through the chain
**`b → phase coherence → transport statistics → (C_K, C_s)`**,
with the κ_S-corrected master relation
`C_s = 1/(π·(3C_K/2)^{3/4}·√κ_S)` as the hub.

NumPy-only for the studies; Matplotlib for the figures. No network,
no tuning, no environment variables. Every script writes a pinned,
SHA-256-stamped protocol.

| File | Role | Runtime | Output |
|------|------|---------|--------|
| `01_audit_kappa.py` | **No.1** — executable κ_S moment-closure audit: the two error sites of the master relation, the exact Gaussian benchmark, Route A vs Route B | seconds | `p1a_kappa_audit.json` |
| `sk_core_kappa.py` | **No.1** — additive κ_S-explicit patch of the master-relation core (non-breaking; `master_cs(C_K, kappa_s)` reproduces `sk_core.lilly_cs` at `κ_S = 1` bit-for-bit) | import-time | — |
| `02_b_response_experiment.py` | **No.2** — THE module: exact structure of `B_θ`, symmetry theorems (odd–even split, O(3)-equivariance), the response calculus (`A₂, A₃, B₂, B₃, Λ₁, Λ₂, M3⁽¹⁾`), the unified coherence functional; grid 48³, seed 20261210, four protocol fields | ~1–2 min | `p2b_b_response.json` |
| `03_joint_universality.py` | **No.3** — theorems J1–J4: two-route determinism, the b-response of the curve, the balance angle, the physical-angle verdict (imports `02` by path, same fields) | ~2–3 min | `p3c_joint_universality.json` |
| `04_dns_unified_functional.py` | **No.4** — the unified coherent functional on P4 DNS: `germano/kappa/m3_coefficients` over the stationary ensemble, the b-shift of the Germano numerator, the κ_S shield, the curve position (imports `02` + `p4_dns_les.py` by path) | ~5–7 min | `p4d_dns_functional.json` |
| `p4_dns_les.py` | master-track DNS engine (forced Leray 48³, IFK-RK2), **pinned copy** — SHA-256 `e87482e7…` matches the provenance record of protocol No.4 | — | — |
| `05_kappa_filter_scaling.py` | **No.5** — κ_S(Δ) on the filter axis: sharp + Gaussian families, Δ = 1…12 dx, on the pinned P4 ensemble; cross-gated against the pinned No.4 trajectory (bitwise) and κ_S(4dx) (exact) | ~5–6 min | `p5e_kappa_filter_scaling.json` |
| `06_germano_filter_axis.py` | **No.6** — N_G(0, Δ) and the b-shift ratio ρ(Δ) across the test-filter axis (Δ = 2…8 dx sharp; Gaussian cross-check) | ~6 min | `p6f_germano_filter_axis.json` |
| `07_c3_turnover_universality.py` | **No.7** — the w³-turnover coefficient c₃ across a 3× spectrum family (k_η = 8/12/16 × gauss/coherent × 2 realizations, 12 fields, seed tree `SeedSequence(20261210)`) | ~40 s | `p7g_c3_turnover_universality.json` |
| `08_dynamic_b_correction.py` | **No.8** — the dynamic-procedure b-correction ΔC_s² on the full 24-snapshot ensemble; the ρ↔Re_λ partition structure | ~5 min | `p8h_dynamic_b_correction.json` |
| `run_track.py` | the self-verification harness: `--verify` (seconds — manifest + the code↔protocol SHA-256 lattice, the landing gate) and `--full` (~25 min — re-runs all 8 studies, byte-compares every protocol) | seconds / ~25 min | — |
| `sk_core.py` | master-track core module, **pinned copy** — needed by `p4_dns_les.py` (audit fix F2) | import-time | — |
| `make_figures.py` | regenerates every figure in `../assets/` (English) and `../assets/ru/` (Russian) **from the pinned protocols only**; re-asserts `b = 1/(4π+2√3)` against all JSONs at startup (PNG renders of fig7–10 are matplotlib-version dependent and are not pinned in the manifest) | ~10 s | `../assets/` |

## Run the whole track

```bash
python3 01_audit_kappa.py            # → p1a_kappa_audit.json
python3 02_b_response_experiment.py  # → p2b_b_response.json   (all_pass = true)
python3 03_joint_universality.py     # → p3c_joint_universality.json (all_pass = true)
python3 04_dns_unified_functional.py # → p4d_dns_functional.json     (all_pass = true)
python3 make_figures.py              # → ../assets/{,ru/}fig1..fig6 .png/.svg
```

Protocols are written next to the scripts (and the committed copies in
`../data/` were produced byte-identically by these sources; each protocol
records the SHA-256 of its code, so a rerun that reproduces the protocol
reproduces every number of this module).

## Dependencies and reproducibility notes

* **Python ≥ 3.9, NumPy**; Matplotlib only for `make_figures.py`.
* The three FFT/Leray conventions fixed during the No.2 validation are
  documented in the theory doc §4.5: independent scalar synthesis per
  component; full `fftn` spectrum with Hermitian symmetry for the
  half-plane Leray projection; Nyquist bin `_KF[N//2] = 0.0`.
* **No.4** determinism: the committed protocol is bitwise deterministic
  (replay-vs-replay = 0.0e+00, gate `T-D0_determinism`); the shipped
  `p4_run.log` of the master track is *not* reproducible from the committed
  `p4_dns_les.py` — documented in the protocol (`T-D0_log_mismatch`).
* **No.1 rerun** needs the master-track tensor dumps
  `p5c_tensors_{dns,gauss}.f64` (produced by the P5c ensemble run of
  `research_col_smar/code/python/`); the pinned protocol
  `../data/p1a_kappa_audit.json` ships with this module.
* `p4_dns_les.py` is a **byte-identical copy** of the master-track file
  (`research_col_smar/code/python/p4_dns_les.py` on `main`), included so
  this folder is self-contained; the canonical copy remains in the track.

## Relationship to the canonical research track

These files are byte-identical to the ones on the branch chain
`research/no2-b-response` → `research/no3-joint-universality` →
`research/no4-dns-functional`, where the track README of
`research_col_smar/code/python/` carries the full P1–P5 + b-bridge table.
This folder mirrors them for the self-contained theory module, in the same
way `research_predictability` mirrors its own engines.
