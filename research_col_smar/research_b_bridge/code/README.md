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
| `make_figures.py` | regenerates every figure in `../assets/` (English) and `../assets/ru/` (Russian) **from the pinned protocols only**; re-asserts `b = 1/(4π+2√3)` against all JSONs at startup | ~10 s | `../assets/` |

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
