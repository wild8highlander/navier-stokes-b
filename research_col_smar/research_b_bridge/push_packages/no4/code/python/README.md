# python/ — the P1..P5 research track

The Python research programs of the Smagorinsky–Kolmogorov program.
Everything writes machine-readable artifacts to `../../results/`.

| File | Role |
|------|------|
| `sk_core.py` | shared core: Lilly relation, K41/Pao/Heisenberg spectra, the C_K fit |
| `p1_lilly.py` | P1: C_s(C_K) analytics + numerical quadrature verification |
| `p2_closures.py` | P2: Heisenberg/Pao closures, α↔C_K round-trip, dissipation checks |
| `p3_synthetic_apriori.py` | P3: a-priori C_s on synthetic K41-Pao fields |
| `p4_dns_les.py` | P4: forced 48³ DNS (Leray-projected, IFK-RK2), stationary diagnostics, dynamic procedure |
| `p5_regularity.py` | P5: run A 48³ baseline (b ∈ {1, 1.25, 1.5, 2}) + snapshots + `--mini` cross-language run |
| `p5b_resolution_96.py` | P5b: resolution convergence at 96³ |
| `p5c_stretch_ensemble.py` | P5c: vortex-stretching ensembles + tensor dumps |
| `p5d_qr_ensemble.py` | P5d: QR-instability DNS ensemble + tensor dumps |
| `p5_crosscheck.py`, `p5d_crosscheck.py` | the three-language cross-check verdicts |
| `figures.py` | figure generator (ru/en editions, matplotlib) |
| `run_all.py` | orchestrator: `python3 run_all.py [p1 p2 p3 p4 p5 figures]` |

## b-bridge research track (Research No. 1–4)

| File | Role |
|------|------|
| `01_cs_moment_closure_audit.md` | Research No. 1: audit of the hidden κ_S closure; the corrected base equation |
| `01_audit_kappa.py`, `p1a_kappa_audit.json` | Research No. 1: executable audit + pinned protocol |
| `sk_core_kappa.py` | Research No. 1: additive κ_S-explicit master-relation patch |
| `02_b_theta_response.md` | Research No. 2: response theory of B_θ — triads / κ_S / Germano numerator |
| `02_b_response_experiment.py`, `p2b_b_response.json` | Research No. 2: numerical experiment + pinned protocol (`all_pass = true`) |
| `03_joint_universality.md` | Research No. 3: joint universality of (C_s, C_K) — the two-route curve, the balance angle, the b-interval |
| `03_joint_universality.py`, `p3c_joint_universality.json` | Research No. 3: theorems J1–J4 verified (`all_pass = true`; imports `02_b_response_experiment.py`) |
| `04_dns_unified_functional.md` | Research No. 4: the unified functional on P4 DNS — response coefficients of a real cascade, the O(1) b-shift of the Germano numerator |
| `04_dns_unified_functional.py`, `p4d_dns_functional.json` | Research No. 4: DNS measurement (`all_pass = true`; imports `p4_dns_les.py` + `02_b_response_experiment.py`) |

Run the whole track: `python3 run_all.py` (P4/P5 take ~30 min).
Full documentation: see [../../../README.md](../../../README.md).
