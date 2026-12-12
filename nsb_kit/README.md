# nsb_kit

The clean-room Python toolkit of the repository: the engineering layer that
does not touch the published research scripts but gives them a typed,
tested, importable twin.

Modules:

| module | contents |
| --- | --- |
| `constants` | `b`, `theta_b`, `C_s` at arbitrary mpmath precision + the pinned digit contract |
| `rotation` | Rodrigues matrices, the b-rotation, Leray projection, neutrality/commutation residuals |
| `spectral` | dealiased pseudo-spectral 3D Navier-Stokes solver (Heun clock, 2/3 rule, TG vortex) |
| `diagnostics` | energy, enstrophy, palinstrophy, BKM integral, shell spectra, inertial-range slope |
| `kdv` | periodic spectral KdV integrator with the exact soliton gate |
| `smagorinsky` | master relation `C_s(C_K)` both directions, strain rate, eddy viscosity |
| `manifest` | MANIFEST.json load / verify / regenerate (CI-gate twin) |
| `workflows` | workflow hygiene: unquoted-colon guard, action-pinning audit |
| `audit` | README presence, Cyrillic prose, dead relative links |
| `data_quality` | JSON / CSV / SVG / CITATION.cff artifact validation |
| `plotting` | Agg-safe figure helpers (spectrum, enstrophy, rotation matrix) |
| `cli` | the `nsb-kit` console entry point (constants, selftest, manifest-verify, audit, data-quality) |

Quick start:

```bash
pip install -e .
nsb-kit constants
nsb-kit selftest --preset smoke
python -m pytest nsb_kit/tests -q
```

Design rules: nothing here rewrites published verification code; every
numeric gate is tolerance-based (machine-zero style); every module is
ruff/mypy-clean and covered by the tests in this directory.
