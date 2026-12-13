# `.github/` — Repository Automation and Community Files

Everything GitHub-specific: CI workflows, issue/PR templates, community health files
and the small verification scripts CI relies on.

| Path | Purpose |
|---|---|
| [`workflows/ci.yml`](workflows/README.md) | 31 jobs in three tiers: hygiene (workflow YAML guard, actionlint, actions pinning audit, ruff, docs hygiene, docs links, manifest integrity + freshness, pip-audit); correctness (pytest on 3.11/3.12/3.13, multi-OS ubuntu/macos/windows, mypy, pytest-cov with an nsb_kit 90% gate, verification smoke / monolith / tree audit, lab smoke, research golden S14+S15); ecosystem (both extra web-app builds, Rust crate, Julia smoke, wheel packaging, mkdocs strict, bandit, codespell, yamllint, data-integrity) plus the aggregate summary job |
| [`workflows/lean-verify.yml`](workflows/README.md) | real Lean toolchain run on `verification/lean4/**` changes: lake build + axiom audit + runner |
| [`workflows/security.yml`](workflows/README.md) | CodeQL (python, security-extended) on pushes to `main` and weekly; alerts go to the Security tab |
| [`workflows/dependency-review.yml`](workflows/README.md) | PR gate for the dependency supply chain: every pull_request changing a manifest is scanned against the GitHub Advisory Database (`fail-on-severity: high`) before merge — the second half of the Dependabot loop |
| [`workflows/nightly.yml`](workflows/README.md) | nightly heavy suites: L5 3D full, monolith tasks 1-22, full research series with the Julia mirror, nsb_kit full-preset invariants, full data-quality scan |
| [`workflows/pages.yml`](workflows/README.md) | deploys [`site/`](../site/README.md) to GitHub Pages |
| [`workflows/release.yml`](workflows/README.md) | on tags `v*`: regenerates the manifest, packs full/light archives, publishes a draft release with `SHA256SUMS.txt` |
| [`ISSUE_TEMPLATE/`](ISSUE_TEMPLATE/) | bug report, feature request and verification request forms |
| [`PULL_REQUEST_TEMPLATE.md`](PULL_REQUEST_TEMPLATE.md) | the reproducibility checklist every PR must satisfy |
| [`CODEOWNERS`](CODEOWNERS) | default reviewer (@wild8highlander) |
| [`dependabot.yml`](dependabot.yml) | weekly dependency updates across 7 sections (pip ×2, npm ×3, cargo, GitHub Actions), schedules spread Mon→Thu 07:00–07:40 Europe/Moscow, **cooldown** on every section (patch 2 d → minor 7 d → major 21–30 d; security updates bypass it), grouped minor+patch roll-up PRs split production/development, limits 6–15, scoped commit messages, `insecure-external-code-execution: deny` on npm/pip, and a frozen numerical core: numpy / scipy / matplotlib / mpmath move only via the golden-regeneration procedure. The label vocabulary is guaranteed by `labels-bootstrap.yml` |
| [`workflows/dependabot-automerge.yml`](workflows/dependabot-automerge.yml) | Dependabot PRs merge themselves: patch/minor roll-ups, security updates and Actions bumps squash-merge the moment CI is green; majors get a review note and wait for a human. Every `gh` call carries the job-level `GH_REPO` — the workspace is intentionally checkout-less, and a git-remote lookup in an empty workspace once disabled the whole workflow (December 2026). Requires the one-time repo setting **Allow auto-merge** |
| [`workflows/self-update.yml`](workflows/self-update.yml) | nightly **direct pushes without a pull request**: re-pins all GitHub Actions to the latest same-major release and pushes to the current branch, then dispatches CI on the new pins |
| [`workflows/labels-bootstrap.yml`](workflows/labels-bootstrap.yml) | creates/guards every label referenced by `dependabot.yml` (idempotent, on push + nightly); checkout-less by design, so its `gh` step carries `GH_REPO` — the workflow-hygiene gate enforces the contract |
| [`FUNDING.yml`](FUNDING.yml) | sponsor links and author profiles |
| [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | Minimal Meritocracy code of conduct |
| [`scripts/`](scripts/README.md) | `verify_manifest.py`, `regen_manifest.py`, `check_manifest_fresh.py`, `check_readmes.py`, `check_md_links.py`, `check_action_pins.py`, `update_action_pins.py` |

Enable once after the first push: **Settings → Actions → General** (allow Actions),
**Settings → Pages → Source: GitHub Actions**, and **Settings → General → Discussions**
if the community tab is desired.

---
Navigation: [repository root](../README.md) · [VERIFICATION.md](../VERIFICATION.md) · [IPL-RP-1.0](../LICENSE.md)
