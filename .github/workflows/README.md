# `.github/workflows/` — CI/CD Workflows

| Workflow | Trigger | What it does |
|---|---|---|
| [`ci.yml`](ci.yml) | push / PR to `main` | 10 jobs: **Workflow hygiene** — every workflow file must parse and carry no unquoted colons in `name:` values (the guard born from the 2026-12 invalid-YAML incident); **Lint (ruff)** — blocking, legacy-style derivation code excluded via `pyproject.toml`; **Docs hygiene** — every directory has a README, primary READMEs are English-only; **Manifest integrity** — sha256 of the whole tree against `MANIFEST.json`; **Tests** — pytest on Python 3.11 & 3.12 (toolchain-locked tests auto-skip); **Verification smoke** — the aggregate runner (levels L1–L4 + monolith pinned task + exact constants + Lean static audit, quick preset); **Verification monolith** — `verify_ns_full.py --ci` (tasks 1–15, two-pass); **Verification tree audit** — `verify_repo.py` (structure, trust base, Lean core, L1–L4, Makefile hygiene); **Research lab smoke** — the four lab experiments (N=16) + lab unit tests; **Research golden** — S14 T–K re-run with golden comparison + S15 Julia mirror (Julia 1.10) |
| [`lean-verify.yml`](lean-verify.yml) | push to `main` touching `verification/lean4/**` or the workflow itself | real Lean toolchain run via `lean-action` (elan + mathlib cache): `lake build`, the `#print axioms` audit (admissible base only, ≥ 20 prints required), `lake exe check`; the audit log ships as an artifact |
| [`nightly.yml`](nightly.yml) | cron 03:00 UTC daily / manual | the heavy deterministic suites too slow for per-push CI: L5 3D BKM full, the monolith tasks 1–22 two-pass, the full research series with the Julia mirror and the n=64 forced-DNS experiment M; JSON protocols kept as artifacts |
| [`pages.yml`](pages.yml) | push touching `site/` or `assets/` | deploys the tabbed project site to GitHub Pages |
| [`release.yml`](release.yml) | tag `v*` | regenerates `MANIFEST.json`, packs `navier-stokes-b-full.zip` and `-light.zip` (paths follow the current tree), computes `SHA256SUMS.txt`, opens a draft GitHub release |

Badges for the first two are embedded in the root README; they go green on the first
push after enabling Actions (**Settings → Actions → General → Allow all actions**).

## Concurrency and caching

CI cancels superseded runs per ref (`concurrency.group = ci-${{ github.ref }}`); the
Lean workflow and Pages deploy carry their own groups. Every job has an explicit
`timeout-minutes`. Python jobs use the setup-python pip cache (keyed on
`pyproject.toml`). Verification smoke / monolith / research-golden publish their
verdicts to the GitHub job summary; every command gates on its own exit code, so a
green run means the numbers were actually re-executed.

---
Navigation: [.github](../AUTOMATION.md) · [repository root](../../README.md) · [IPL-RP-1.0](../../LICENSE.md)
