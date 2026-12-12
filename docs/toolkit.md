# The nsb_kit engineering toolkit

`nsb_kit` is the clean-room Python layer of the repository: typed, tested,
independent from the legacy research scripts, and wired into the same CI
gates as everything else.

## Modules

| module | contents |
| --- | --- |
| `constants` | `b`, `θ_b`, `C_s` at arbitrary mpmath precision against the pinned digits |
| `rotation` | Rodrigues matrices, the b-rotation, Leray projection, neutrality residuals |
| `spectral` | dealiased pseudo-spectral 3D Navier–Stokes solver (Heun clock, 2/3 rule) |
| `diagnostics` | energy, enstrophy, palinstrophy, BKM integral, shell spectra |
| `kdv` | periodic spectral KdV integrator with the exact soliton gate |
| `smagorinsky` | the `C_s(C_K)` master relation both ways, strain rate, eddy viscosity |
| `manifest` | MANIFEST.json verify / regenerate (the CI gate as a library) |
| `workflows` | workflow hygiene: unquoted-colon guard, action-pinning audit |
| `audit` | README presence, Cyrillic prose, dead relative links |
| `data_quality` | JSON / CSV / SVG / CITATION.cff artifact validation |
| `cli` | the `nsb-kit` console entry point |

## Quick start

```bash
pip install -e .
nsb-kit constants          # pinned-digits verdict
nsb-kit selftest           # divergence, energy, rotation invariants
nsb-kit manifest-verify    # MANIFEST.json vs the tree
python -m pytest nsb_kit/tests -q
```

## Numerical contract

Every numeric gate is tolerance-based and independently meaningful:

- the constants reproduce the published 50-digit pins (the same contract
  the Lean core and the research goldens share);
- the discrete Leray projection drives the divergence RMS to machine zero
  (≤ 1e-13 on every grid the suite touches);
- the dealiased pseudo-spectral Euler term conserves energy to ~1e-14 per
  ten Heun steps at dt = 1e-3;
- the KdV soliton residual is a pure-arithmetic zero (≤ 1e-12), and the
  spectral propagation matches the exact travelling wave to ≤ 1e-6.

See the module README in [nsb_kit](https://github.com/wild8highlander/navier-stokes-b/blob/main/nsb_kit/README.md) for the full API.
