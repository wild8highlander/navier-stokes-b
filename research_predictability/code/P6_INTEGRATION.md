# P6 Integration Notes — hooks for `master_col_smar.py`

This document describes how to wire the predictability theory module
(`p6_predictability.py`) into the master laboratory, in two stages. Both
stages are **comment-only safe**: stage 1 changes no behavior at all and
keeps the golden self-test digest intact (25/25 PASS stays 25/25).

---

## Stage 1 — comment hook (zero behavior change)

Paste the following block right after the PROGNOZ engine section
(`§9d ENGINE PROGNOZ`) in `master_col_smar.py`. It is a pure comment hook:
it documents the extension point for the next major version without touching
a single executable line.

```python
# ════════════════════════════════════════════════════════════════════════
# §9d-hook · FUTURE ENGINE HOOKS — predictability (p6)
#    Planned in a future major version (keeps this file's self-test
#    digest intact until then):
#
#    ENGINE ROST     — error dynamics: gamma(k) = (k^3 E(k))^{1/2},
#                      viscous barrier gamma(k*) = nu k*^2, Leith-Kraichnan
#                      horizons t_h(k0) = int_{k0}^{k*} dk/gamma(k),
#                      twin-DNS protocol T26 (uses the MiniDNS seed slot).
#                      Source: research_predictability/code/p6_predictability.py
#
#    ENGINE MERA     — statistical ensemble theory: sigmas DERIVED from
#                      sounding instrument errors via the CAPE Jacobian
#                      (replaces the declared sigmas of PROGNOZ), Wilson
#                      intervals, exact Murphy decomposition, ROC/AUC,
#                      CRPS (definition-verified), Talagrand ranks with
#                      randomized ties, spread-skill on the continuous
#                      growth diameter.
#
#    ENGINE ANTIGRAD — decision theory for anti-hail installations:
#                      fire iff p >= p* = C/(e*L) with e = 1-(1-kappa)^4
#                      (KE ~ D^4 from the GRAD chain), radar trigger
#                      Z >= 30 dBZ at the -6 C level AND top >= h(-20 C),
#                      seeding dose via beneficial competition,
#                      seed-reproducible seasonal Monte-Carlo.
#
#    Gates V27..V42 live in the p6 module registry; tasks T26..T29 mirror
#    the laboratory task style.  Until registration, run the module
#    standalone:  python3 python/p6_predictability.py --self-test
# ════════════════════════════════════════════════════════════════════════
```

## Stage 2 — registration checklist (future major version)

When the laboratory version is bumped (5.1.0-acll or later), register the
engines by the standard procedure:

1. **Copy** the engine classes (`Rost`, `Mera`, `Antigrad`, and the compact
   `ZondLite`/`GradLite` mirrors or refactor them onto the master `Zond`/`Grad`)
   into `master_col_smar.py` in the same `§`-section style.
2. **Registry**: append thresholds to the `Verifica` registry — the p6 gate
   registry (`Gates.run`) already carries id/title/threshold/source for
   V27–V42 in the same schema.
3. **Tasks**: register T26–T29 in the task table (`--task all/fast`).
4. **Self-test**: append the gates to the master self-test runner; re-pin the
   golden digest (the new gates change the expected output fingerprint —
   bump the digest version in `Protokol`).
5. **README**: add the engines to the engine encyclopedia and the splash
   screen engine list; add tasks/gates badges (25→29 tasks, 26→42 gates).
6. **Cross-language**: optional Julia/C++ ports follow the P5 pattern; the
   DNS twin and the analytics in ROST are the natural first candidates.

## Where the module lives

* Standalone copy (this project): `research_predictability/code/p6_predictability.py`
* Laboratory copy: `research_col_smar/code/python/p6_predictability.py`
  (identical file; runs with zero dependencies, NumPy optional).

The module deliberately imports nothing from `master_col_smar.py` — the
compact `ZondLite`/`GradLite` mirrors carry the same physics with the
documented reduced input space, so the module stays runnable in isolation
(and three-language-portable later).
