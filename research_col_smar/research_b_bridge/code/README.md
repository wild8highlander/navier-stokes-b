# code/ — the b-bridge research track (Research No. 1–9)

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
| `01_audit_kappa.py` | **No.1** — executable κ_S moment-closure audit: the two error sites of the master relation, the exact Gaussian benchmark, Route A vs Route B. Locates the master-track tensor dumps by upward search from its own placement (or `B_BRIDGE_RESULTS`) | seconds | `p1a_kappa_audit.json` (→ the master-track `results/`) |
| `sk_core_kappa.py` | **No.1** — additive κ_S-explicit patch of the master-relation core (non-breaking; `master_cs(C_K, kappa_s)` reproduces `sk_core.lilly_cs` at `κ_S = 1` bit-for-bit) | import-time | — |
| `sk_core.py` | **No.1/№4** — pinned byte-identical copy of the master-track core (`SHA-256 263c64b0…`); the dependency of `p4_dns_les.py`, shipped so №4 runs self-contained | import-time | — |
| `02_b_response_experiment.py` | **No.2** — THE module: exact structure of `B_θ`, symmetry theorems (odd–even split, O(3)-equivariance), the response calculus (`A₂, A₃, B₂, B₃, Λ₁, Λ₂, M3⁽¹⁾`), the unified coherence functional; grid 48³, seed 20261210, four protocol fields | ~1–2 min | `p2b_b_response.json` |
| `03_joint_universality.py` | **No.3** — theorems J1–J4: two-route determinism, the b-response of the curve, the balance angle, the physical-angle verdict (imports `02` by path, same fields) | ~2–3 min | `p3c_joint_universality.json` |
| `04_dns_unified_functional.py` | **No.4** — the unified coherent functional on P4 DNS: `germano/kappa/m3_coefficients` over the stationary ensemble, the b-shift of the Germano numerator, the κ_S shield, the curve position (imports `02` + `p4_dns_les.py` by path) | ~5–7 min | `p4d_dns_functional.json` |
| `05_filter_scaling.py` | **No.5** — the filter-width axis (the №1 §5 / №4 §7.3 follow-up): κ_S(Δ), N_G(Δ) and the two-route gap over Δ/dx ∈ {1,2,3,4,6} × {sharp, gaussian}; gate G1 = bitwise reproduction of the pinned №4 ensemble | ~3–4 min | `p5e_filter_scaling.json` |
| `06_dynamic_b_procedure.py` | **No.6** — the b-response of the dynamic Germano-Lilly constant: the exact O(s) insertion theorem `dC = (A₁D − AD₁)/D²` (T-6B, verified to 1.1·10⁻⁷), the measured O(10) b-shift, the backscatter-fraction honesty report | ~5–6 min | `p6f_dynamic_b_procedure.json` |
| `07_ensemble_robustness.py` | **No.7** — 16 fresh realizations (8 gauss + 8 coherent, seed 20261211): the manufactured constant, the w³-turnover coefficient and the even-channel spread as ensemble distributions | ~5–7 min | `p7g_ensemble_robustness.json` |
| `p4_dns_les.py` | master-track DNS engine (forced Leray 48³, IFK-RK2), **pinned copy** — SHA-256 `e87482e7…` matches the provenance record of protocol No.4 | — | — |
| `08_multistream_ensemble.py` | **No.8** — the between-run ensemble: four forcing streams of the committed P4 protocol (gate S1 = bitwise stream-0 vs the pinned №4; 96/96 forward; the b-shift with a population error) | ~18–20 min | `p8h_multistream.json` |
| `09_viscosity_ladder.py` | **No.9** — the viscosity ladder: the committed P4 protocol at ν ∈ {0.0035–0.01} (gates V1–V3: canonical reproduction, Re ↓, resolution ↑; the Route-A fit collapses ×28, Route B survives) | ~15 min | `p9i_viscosity_ladder.json` |
| `make_gifs.py` | the animated-figure layer: six deterministic GIFs (en+ru) rendered from the pinned protocols and the pinned P4 trajectory — DNS vorticity evolution, B_θ rotation morph, filter blur with live κ_S(Δ), universality-curve build-up, ensemble build-up, dynamic response vs T-6B. Visualizations only | ~10 min | `../assets/{,ru/}gif1..gif6_*.gif` |
| `make_figures.py` | regenerates the figures in `../assets/` **from the pinned protocols only**; re-asserts `b = 1/(4π+2√3)` against all six protocols at startup. Default: fig7–9 only (the pinned fig1–6 assets stay byte-stable); `--all` regenerates everything | ~10 s | `../assets/` |

## Run the whole track

```bash
python3 01_audit_kappa.py            # → p1a_kappa_audit.json   (needs the master-track tensor dumps)
python3 02_b_response_experiment.py  # → p2b_b_response.json   (all_pass = true)
python3 03_joint_universality.py     # → p3c_joint_universality.json (all_pass = true)
python3 04_dns_unified_functional.py # → p4d_dns_functional.json     (all_pass = true)
python3 05_filter_scaling.py         # → p5e_filter_scaling.json     (all_pass = true)
python3 06_dynamic_b_procedure.py    # → p6f_dynamic_b_procedure.json (all_pass = true)
python3 07_ensemble_robustness.py    # → p7g_ensemble_robustness.json (all_pass = true)
python3 08_multistream_ensemble.py   # → p8h_multistream.json (all_pass = true)
python3 09_viscosity_ladder.py       # → p9i_viscosity_ladder.json (all_pass = true)
python3 make_gifs.py                 # → ../assets/{,ru/}gif1..gif6_*.gif
python3 make_figures.py              # → ../assets/{,ru/}fig7..fig11 .png/.svg @300 dpi  (--all: fig1..fig11)
```

Protocols are written next to the scripts; the committed copies in
`../data/` were produced by exactly these sources (the rerun audit of
2026-12-11 confirmed №2/№3/№4 byte-identically and №5's G1 gate at
diff = 0.0). When №1 runs inside the full repository it writes to the
master-track `results/` — copy the protocol to `../data/` if you want the
module's pinned copy refreshed (the 2026-12-11 regeneration changed only
the recorded code hash; all numbers are unchanged).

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
* **No.5** gate G1 cross-checks its DNS trajectory against the committed
  №4 protocol `../data/p4d_dns_functional.json` at **bitwise** level —
  any engine/filter change that breaks №4 breaks №5 first.
* **No.1 rerun** needs the master-track tensor dumps
  `p5c_tensors_{dns,gauss}.f64` (produced by the P5c ensemble run of
  `research_col_smar/code/python/`); the pinned protocol
  `../data/p1a_kappa_audit.json` ships with this module.
* `p4_dns_les.py` is a **byte-identical copy** of the master-track file
  (`research_col_smar/code/python/p4_dns_les.py` on `main`); `sk_core.py`
  is its byte-identical dependency, included for self-containment; the
  canonical copies remain in the track.

## Relationship to the canonical research track

These files are byte-identical to the ones on the branch chain
`research/no2-b-response` → `research/no3-joint-universality` →
`research/no4-dns-functional`, where the track README of
`research_col_smar/code/python/` carries the full P1–P5 + b-bridge table.
This folder mirrors them for the self-contained theory module, in the same
way `research_predictability` mirrors its own engines. Research №5–7 live
only in this module (their payloads are new v2 work); see
`../docs/ROADMAP.md` for the designated next experiments.
