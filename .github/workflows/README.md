# `.github/workflows/` — CI/CD Workflows

| Workflow | Trigger | What it does |
|---|---|---|
| [`ci.yml`](ci.yml) | push / PR to `main` | 15 jobs: **Workflow hygiene** — every workflow file must parse and carry no unquoted colons in `name:` values (the guard born from the 2026-12 invalid-YAML incident); **Actions lint** — `actionlint` v1.7.12 (checksum-verified) over every workflow: expressions, shell semantics, matrix logic; **Actions pinning audit** — every `uses:` in every workflow references a full-length commit SHA (the repository's Actions policy, enforced in-repo before a runner is allocated); **Lint (ruff)** — blocking, pinned `ruff==0.17.7`, legacy-style derivation code excluded via `pyproject.toml`; **Docs hygiene** — every directory has a README, primary READMEs are English-only; **Docs links** — every relative link in a tracked Markdown file resolves to an existing file (no dangling references after author deletions); **Manifest integrity** — sha256 of the whole tree against `MANIFEST.json`; **Dependency audit** — `pip-audit` of the pinned stack `requirements-ci.txt` against the PyPI advisory database; **Tests** — pytest 9.0.3 on Python 3.11 & 3.12 (toolchain-locked tests auto-skip); **Verification smoke** — the aggregate runner (levels L1–L4 + monolith pinned task + exact constants + Lean static audit, quick preset); **Verification monolith** — `verify_ns_full.py --ci` (tasks 1–15, two-pass); **Verification tree audit** — `verify_repo.py` (structure, trust base, Lean core, L1–L4, Makefile hygiene); **Research lab smoke** — the four lab experiments (N=16) + lab unit tests; **Research golden** — S14 T–K re-run with golden comparison (element-wise numeric tolerance, absolute floor for near-zero residuals) + S15 Julia mirror (Julia 1.10); **Web app build** — `npm ci` + `tsc --noEmit` + `vite build` of B-Bridge Studio (Vite + React + three.js, node 22, npm cache) |
| [`lean-verify.yml`](lean-verify.yml) | push to `main` touching `verification/lean4/**` or the workflow itself | real Lean toolchain run via `lean-action` (elan + mathlib cache): `lake build`, the `#print axioms` audit (admissible base only, ≥ 20 prints required), `lake exe check`; the audit log ships as an artifact |
| [`security.yml`](security.yml) | push to `main`, weekly Monday cron, manual | CodeQL static analysis (`security-extended` queries) of the Python verification code; findings publish to the Security tab and never gate the physics jobs |
| [`nightly.yml`](nightly.yml) | cron 03:00 UTC daily / manual | the heavy deterministic suites too slow for per-push CI: L5 3D BKM full, the monolith tasks 1–22 two-pass, the full research series with the Julia mirror and the n=64 forced-DNS experiment M; JSON protocols kept as artifacts |
| [`pages.yml`](pages.yml) | push touching `site/` or `assets/` | deploys the tabbed project site to GitHub Pages |
| [`release.yml`](release.yml) | tag `v*` | regenerates `MANIFEST.json`, packs `navier-stokes-b-full.zip` and `-light.zip` (paths follow the current tree), computes `SHA256SUMS.txt`, opens a draft GitHub release |

Badges for the first two are embedded in the root README; they go green on the first
push after enabling Actions (**Settings → Actions → General → Allow all actions**).

## Reproducibility and caching

The scientific stack is pinned EXACTLY in [`requirements-ci.txt`](../../requirements-ci.txt)
(numpy 2.1.3 / scipy 1.14.1 / matplotlib 3.9.2 / mpmath 1.3.0 / pytest 9.0.3) — the
versions the shipped verification protocols and research goldens were generated with.
Unpinned "latest" numpy drifts in the last ULP across builds, which is not physics:
the S14 golden comparison is element-wise numeric with a relative tolerance of 1e-9
and an absolute floor for near-zero residuals, but the pinned CI stack reproduces the
shipped numbers bit-for-bit. Bump a pin only together with the corresponding golden
regeneration (see the pipeline RUNBOOK).

CI cancels superseded runs per ref (`concurrency.group = ci-${{ github.ref }}`); the
Lean workflow and Pages deploy carry their own groups. Every job has an explicit
`timeout-minutes`. Python jobs use the setup-python pip cache and the web-app build
uses the setup-node npm cache (both keyed on lockfiles). Verification smoke /
monolith / research-golden / web-app build publish their verdicts to the GitHub job
summary; every command gates on its own exit code, so a green run means the numbers
were actually re-executed.

---
Navigation: [.github](../AUTOMATION.md) · [repository root](../../README.md) · [IPL-RP-1.0](../../LICENSE.md)
