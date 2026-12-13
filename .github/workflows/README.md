# `.github/workflows/` — CI/CD Workflows

| Workflow | Trigger | What it does |
|---|---|---|
| [`ci.yml`](ci.yml) | push / PR to `main` | **31 jobs** in three tiers — see the tier breakdown below |
| [`lean-verify.yml`](lean-verify.yml) | push to `main` touching `verification/lean4/**` or the workflow itself | real Lean toolchain run via `lean-action` (elan + mathlib cache): `lake build`, the `#print axioms` audit (admissible base only, ≥ 20 prints required), `lake exe check`; the audit log ships as an artifact |
| [`security.yml`](security.yml) | push to `main`, weekly Monday cron, manual | CodeQL static analysis (`security-extended` queries) of the Python verification code; findings publish to the Security tab and never gate the physics jobs |
| [`dependency-review.yml`](dependency-review.yml) | PR to `main` (manifest changes), manual | the Dependabot feedback loop closed: `actions/dependency-review-action` (v5.0.1, SHA-pinned) scans the dependency diff of the pull request against the GitHub Advisory Database and fails the PR on high+ severity; the verdict is commented on the PR itself |
| [`dependabot-automerge.yml`](dependabot-automerge.yml) | `pull_request_target` from `dependabot[bot]` | the autonomous end of the supply line: classifies the bump (patch/minor, group roll-up, security, Actions → merge; major → review note) and arms squash auto-merge so the PR merges itself the moment CI is green; never checks out PR code, actor-gated to `dependabot[bot]`; every `gh` call carries the job-level `GH_REPO` (an empty workspace has no git remote — the December 2026 fix that made the workflow actually work) |
| [`self-update.yml`](self-update.yml) | cron 02:00 UTC nightly / manual | the only dependency path that pushes WITHOUT a pull request: re-pins every GitHub Action to the newest release of the same major (`update_action_pins.py`), commits and pushes straight to the current branch as `github-actions[bot]`, then dispatches CI to validate the new pins; major upgrades stay with Dependabot |
| [`labels-bootstrap.yml`](labels-bootstrap.yml) | push to `main`, nightly 03:00 UTC, manual | keeps the label vocabulary of `dependabot.yml` in existence (`gh label create --force`, idempotent) — a missing label breaks a Dependabot update section before any PR opens, so this closes the contract; runs checkout-less, so the step carries `GH_REPO` (the December 2026 fix) |
| [`nightly.yml`](nightly.yml) | cron 03:00 UTC daily / manual | the heavy deterministic suites too slow for per-push CI: L5 3D BKM full, the monolith tasks 1–22 two-pass, the full research series with the Julia mirror and the n=64 forced-DNS experiment M, plus the `nsb_kit` toolkit full-preset invariants and a full data-quality scan; JSON protocols kept as artifacts |
| [`pages.yml`](pages.yml) | push touching `site/` or `assets/` | deploys the tabbed project site to GitHub Pages |
| [`release.yml`](release.yml) | tag `v*` | regenerates `MANIFEST.json`, packs `navier-stokes-b-full.zip` and `-light.zip` (SC2035-hardened: `./*`-prefixed root globs and an explicit existence guard — the December 2026 fix), computes `SHA256SUMS.txt`, opens a draft GitHub release |

## The ci.yml tier structure (December 2026 upgrade)

**Tier 1 — hygiene and trust base (9 jobs).** Workflow hygiene (every workflow
file must parse and carry no unquoted colons in `name:` values — the guard born
from the invalid-YAML incident — and every `gh` CLI step must carry `GH_REPO`,
so gh never resolves the repository from a git remote that may not exist —
the guard born from the `fatal: not a git repository` incident), Actions lint
(`actionlint` v1.7.12, checksum-verified, with shellcheck semantics), Actions
pinning audit (every `uses:` is a full-length commit SHA), ruff lint (pinned
`ruff==0.17.7`), docs hygiene, docs links, manifest integrity (sha256 of the
tree), manifest freshness (regen idempotency — a file added without a manifest
refresh fails fast), pip-audit of the pinned stack.

**Tier 2 — correctness (10 jobs).** Tests on Python 3.11 & 3.12 (pinned stack,
verification + nsb_kit suites), tests on Python 3.13 (unpinned resilience
track), the multi-OS matrix (ubuntu-24.04 / macos-15 / windows-latest; the
macOS leg is advisory — `continue-on-error`, because free-plan macOS runners
queue unpredictably and a cancelled leg must never paint the run red), mypy
(strict on `nsb_kit` + the CI scripts), coverage (`pytest-cov`, nsb_kit gate
≥ 90 %, report shipped as an artifact), verification smoke, verification
monolith, verification tree audit, research lab smoke, research golden
(S14/S15).

**Tier 3 — ecosystem, packaging and data (11 jobs + the aggregate).** Web app
build of B-Bridge Studio (`npm ci` + typecheck + `vite build`, node 22), the
triad-lab-app build (npm ci, design-tokens check, typecheck, `node --test`,
vite build — node 24), the fluid Next.js app (npm ci + `prisma generate` +
eslint + strict `tsc --noEmit`; the `ui/toaster` module was restored on
2026-12-13, so the typecheck is a hard gate again), the Rust crate
(`cargo check` + clippy + test, zero external
crates by design), the Julia smoke suite (stdlib-only: constants, Rodrigues
orthogonality, energy neutrality, KdV soliton — Julia 1.10), packaging
(`python -m build` + `twine check` + clean-venv install + `nsb-kit` CLI
selftest), docs build (`mkdocs build --strict`), bandit (medium+ severity over
the maintained trees), codespell, yamllint (whole tree, config in
[`.yamllint`](../../.yamllint)), data integrity (every json/csv/svg/cff
artifact validated via `nsb-kit data-quality`), and the **CI aggregate
summary** job that collects all 30 upstream results into a single job-summary
table and fails only on genuine failures (`failure`, `timed_out`,
`startup_failure`, `action_required`) — cancelled/skipped jobs are lifecycle
states, not verdicts, and are reported without blocking.

Badges for the first two are embedded in the root README; they go green on the first
push after enabling Actions (**Settings → Actions → General → Allow all actions**).

## Reproducibility and caching

The scientific stack is pinned EXACTLY in [`requirements-ci.txt`](../../requirements-ci.txt)
(numpy 2.1.3 / scipy 1.14.1 / matplotlib 3.9.2 / mpmath 1.3.0 / pytest 9.0.3 / pyyaml 6.0.2) — the
versions the shipped verification protocols and research goldens were generated with.
Unpinned "latest" numpy drifts in the last ULP across builds, which is not physics:
the S14 golden comparison is element-wise numeric with a relative tolerance of 1e-9
and an absolute floor for near-zero residuals, but the pinned CI stack reproduces the
shipped numbers bit-for-bit. Bump a pin only together with the corresponding golden
regeneration (see the pipeline RUNBOOK).

The py3.13 job and the multi-OS matrix are deliberately *tolerance* tracks: the
golden-sensitive suites stay on the pinned 3.11/3.12 tracks, while the toolkit and
lab suites (all assertions tolerance-based, never bit-exact) prove the code works on
modern and cross-platform stacks. The `nsb_kit` tests gate their own coverage at
≥ 90 % independently of the tree-wide report.

Tool versions of the new gates are pinned and were validated locally before being
wired in: mypy 2.4.1 (+ types-PyYAML), pytest-cov 7.0.0, bandit 1.9.4 (medium+
severity gate), codespell 2.4.3 (config in `pyproject.toml`), yamllint 1.38.0
(config in `.yamllint`), build 1.6.1 + twine 7.0.0, mkdocs 1.6.1 + mkdocs-material
9.8.2, defusedxml 0.7.1. **pyyaml 6.0.2 is a hard runtime dependency of `nsb_kit`**
(CITATION.cff validation): its absence in a CI environment once silently skipped the
data-quality test module and dropped the coverage gate to 89.09 % while the
data-integrity job failed on the two `CITATION.cff` files (2026-12-13 — fixed by
promoting pyyaml to `requirements-ci.txt` and `pyproject.toml` dependencies). The two npm apps build with node 24 (B-Bridge Studio keeps
node 22), the Rust job uses the runner's stable toolchain, the Julia job pins 1.10.

CI cancels superseded runs per ref (`concurrency.group = ci-${{ github.ref }}`); the
Lean workflow and Pages deploy carry their own groups. Every job has an explicit
`timeout-minutes`. Python jobs use the setup-python pip cache and the web-app builds
use the setup-node npm cache (both keyed on lockfiles). Verification smoke /
monolith / research-golden / web-app builds / coverage / the aggregate summary
publish their verdicts to the GitHub job summary; every command gates on its own
exit code, so a green run means the numbers were actually re-executed.

---
Navigation: [.github](../AUTOMATION.md) · [repository root](../../README.md) · [IPL-RP-1.0](../../LICENSE.md)
