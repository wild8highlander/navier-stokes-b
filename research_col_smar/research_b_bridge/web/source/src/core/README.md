# Numeric Kernel

The self-contained numerical core of the laboratory: faithful TypeScript
ports of the repository's Python code, so the browser recomputes the studies.

- `constants.ts` — the pinned constants of the program (the laboratory only
  recomputes derived quantities, it never re-declares the anchors).
- `skCore.ts` — port of `sk_core.py` / `sk_core_kappa.py` /
  `01_audit_kappa.py`: Lilly and master relations, the `kappa_S` Gaussian
  benchmark, the K41/Pao/Heisenberg spectra, the `C_K` fit.
- `dns.ts` — port of `p4_dns_les.py`: the in-browser pseudo-spectral DNS
  (2/3-rule dealiasing, RK2, the 3/2 rule for the nonlinear term).
- `fft.ts` — mixed-radix Cooley-Tukey FFT with real half-spectrum transforms.
- `fields.ts` — port of `02_b_response_experiment.py`: the spectral machinery
  of the triad sector (strain, Germano blocks, the `B_theta` protocol).
- `stats.ts` — port of the No.10 statistics: nested ANOVA, cluster bootstrap,
  the two-stage Student interval.
- `rng.ts`, `sha256.ts`, `format.ts` — deterministic xoshiro128** generator
  (documented divergence from numpy PCG64), dependency-free SHA-256 for the
  Provenance page, shared number formatting.
