# push_packages/ — the per-study landing packages, preserved in the
# current (v4) layout

The folder keeps one self-contained package per study (no2 … no12): the
study's code, theory document and pinned protocol copied into the package
layout, plus a per-package `MANIFEST.sha256` that hashes the package bytes
(`cd no5 && sha256sum -c MANIFEST.sha256` verifies in place).

Per the maintainer's explicit request (ROADMAP R6) the packages carry
**no push scripts and no push instructions**: the `apply_and_push.sh`,
`PR_TEMPLATE.md` and `README_PUSH.md` files of the historical no2–no4
packages were removed when the packages were repackaged, and the landing
is done by the maintainer alone, manually.

## Layout

| Package | Study | Layout |
|---|---|---|
| `no2/` | №1–№2 (audit + B_θ response) | `python/` |
| `no3/` | №3 (joint universality) | `python/` |
| `no4/` | №4 (DNS unified functional) | `code/python/` |
| `no5/` … `no12/` | №5–№12 | `code/` + `theory/` + `data/` |

The package files are byte-identical copies of the landed files in
`research_col_smar/research_b_bridge/` (the duplication is intentional — the frozen copies cannot drift by
construction, and the `make check-duplicates` target spot-checks it). Full documentation of each
study lives in the module README:
[`../README.md`](../README.md) (EN) · [`../README_RU.md`](../README_RU.md) (RU).
