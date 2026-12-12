# navier-stokes-b — the universal b-correction program

An analytical route to global regularity of the 3D Navier–Stokes equations,
carried end-to-end: closed-form constant → Kirchhoff derivation → proof
chain → executed numerical program → machine-checked, cross-language
verification → research satellites → monographs.

The constant at the centre of the program:

> **b = 1/(4π + 2√3) = 0.062381194121028227546339671639402081186993306823604…**
> **θ_b = arcsin(b) = 3.5765013142837210201064663953695291751°**

## What lives where

| part | entry point |
| --- | --- |
| The full research narrative (results, labs, monographs) | [the root README](https://github.com/wild8highlander/navier-stokes-b/blob/main/README.md) |
| The verification framework (Lean 4 · Python · Julia) | [verification/README.md](https://github.com/wild8highlander/navier-stokes-b/blob/main/verification/README.md) |
| The engineering toolkit `nsb_kit` (spectral solvers, diagnostics, audit gates) | [the toolkit page](toolkit.md) |
| Continuous integration (30+ jobs, multi-OS, security, packaging) | [workflows README](https://github.com/wild8highlander/navier-stokes-b/blob/main/.github/workflows/README.md) |

## Reproduce everything

```bash
git clone https://github.com/wild8highlander/navier-stokes-b.git
cd navier-stokes-b
pip install -r requirements-ci.txt
python verification/common/python/main.py --all      # the L1–L4 chain
python verification/verify_ns_full.py --ci           # the monolith, CI preset
python -m pytest verification/tests -q               # the test suite
nsb-kit selftest --preset smoke                      # the toolkit invariants
```

Every number printed anywhere in the repository traces to a runnable
script, a pinned JSON protocol and a checksum-verified file
([MANIFEST.json](https://github.com/wild8highlander/navier-stokes-b/blob/main/MANIFEST.json)).
