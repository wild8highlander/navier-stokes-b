# P7 Integration Notes — hooks for `master_col_smar.py`

This document describes how to wire the method-forge layer
(`p7_methodforge.py`) into the master laboratory, mirroring the two-stage
P6 procedure. Both stages are **comment-only safe**: stage 1 changes no
behavior at all and keeps the golden self-test digest intact (25/25 PASS
stays 25/25).

---

## Stage 1 — comment hook (zero behavior change)

Paste the following block right after the P6 hook block (or after
`§9d ENGINE PROGNOZ`) in `master_col_smar.py`. It is a pure comment hook:
it documents the extension point for the next major version without touching
a single executable line.

```python
# ════════════════════════════════════════════════════════════════════════
# §9e-hook · FUTURE ENGINE HOOKS — method forge (p7)
#    Planned in a future major version (keeps this file's self-test
#    digest intact until then):
#
#    ENGINE GENA       — the method-generation engine: five operations
#                        (O1 limit, O2 off-test, O3 densify, O4 couple,
#                        O5 convexify) applied to the engine registry;
#                        outputs the declared methods F01..F14 with a
#                        machine-checked operation census.
#                        Source: research_predictability/code/p7_methodforge.py
#
#    ENGINE ROST-FORGE — barrier spectroscopy k*(eps,nu) = xi* eps^1/4
#                        nu^-3/4 on the dense 12x12 grid (xi* = 0.5945025
#                        universal for the Pao family), the predictability
#                        spectrum Pi(k) = 3 k^(2/3) (k*^(1/3) - k^(1/3))
#                        with argmax = (8/27)k*, the twin-DNS contamination
#                        front and the barrier gate ratio (14.5), the
#                        two-register DNS law.
#
#    ENGINE MERA-FORGE — the spread-skill feedback controller
#                        (alpha_next = alpha / r, deadbeat at gain 1) with
#                        the frozen-alpha off-test, the sounding-quality
#                        axis sigma_CAPE = sigma_T0 |J_T0| (exact), the
#                        second-order drift law E[CAPE]-CAPE(x0) =
#                        1/2 Tr(H Sigma), the CRPS-to-value coupling.
#
#    ENGINE ANTIGRAD-FORGE — the heterogeneous loss law
#                        e_het = 1 - <(1-kappa)^4> (the seeding Jensen
#                        tax, closed form, raises p*), the Bayesian
#                        likelihood-family sweep with the LR=1 off-test,
#                        the observing-budget allocation theorem.
#
#    Gates V43..V58 live in the p7 gate registry (ForgeGates.run);
#    tasks T30..T33 mirror the laboratory task style.  Until
#    registration, run the module standalone:
#      python3 python/p7_methodforge.py --self-test
#    (requires p6_predictability.py in the same folder)
# ════════════════════════════════════════════════════════════════════════
```

## Stage 2 — registration checklist (future major version)

When the laboratory version is bumped, register the forge engines by the
standard procedure:

1. **Copy** the forge classes (`Gena`, `RostForge`, `MeraForge`,
   `AntigradForge`, `ForgeGates`) into `master_col_smar.py` in the same
   `§`-section style; the module imports the P6 engines, so P6 must be
   registered first (see `P6_INTEGRATION.md`, stage 2).
2. **Registry**: append the V43–V58 thresholds to the `Verifica` registry —
   the p7 gate registry (`ForgeGates.run`) carries id/title/value/threshold/
   source in the same schema as P6's V27–V42.
3. **Tasks**: register T30–T33 in the task table (`--task all/fast`).
4. **Self-test**: append the forge gates to the master self-test runner;
   re-pin the golden digest (bump the digest version in `Protokol`).
5. **Protocol**: copy `data/methodforge_protocol.json` into the laboratory
   data folder; the JSON is the machine-readable record of every scan point.
6. **Cross-language**: the GENA census and the ANTIGRAD-FORGE closed forms
   (the Jensen tax) are the natural first candidates for a Julia/C++ port;
   the DNS front layer depends on NumPy FFT and is ported last.

## Where the module lives

* Standalone copy (this project):
  `research_predictability/code/p7_methodforge.py`
* Laboratory copy: `research_col_smar/code/python/p7_methodforge.py`
  (identical file; requires `p6_predictability.py` in the same folder;
  NumPy optional and detected honestly).

The module deliberately imports nothing from `master_col_smar.py` — same
isolation rule as P6.  The only cross-module import is
`from p6_predictability import Bcascade, Rost, Mera, Antigrad, ZondLite,
GradLite`.
