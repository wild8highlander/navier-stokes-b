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

Run the whole track: `python3 run_all.py` (P4/P5 take ~30 min).
Full documentation: see [../README.md](../README.md).
