# `.github/` — Repository Automation and Community Files

Everything GitHub-specific: CI workflows, issue/PR templates, community health files
and the small verification scripts CI relies on.

| Path | Purpose |
|---|---|
| [`workflows/ci.yml`](workflows/README.md) | 15 jobs: workflow YAML guard, actionlint, actions pinning audit, ruff, docs hygiene, docs links, manifest integrity, pip-audit, pytest matrix, verification smoke / monolith / tree audit, lab smoke, research golden (S14+S15), web-app build |
| [`workflows/lean-verify.yml`](workflows/README.md) | real Lean toolchain run on `verification/lean4/**` changes: lake build + axiom audit + runner |
| [`workflows/security.yml`](workflows/README.md) | CodeQL (python, security-extended) on pushes to `main` and weekly; alerts go to the Security tab |
| [`workflows/nightly.yml`](workflows/README.md) | nightly heavy suites: L5 3D full, monolith tasks 1-22, full research series with the Julia mirror |
| [`workflows/pages.yml`](workflows/README.md) | deploys [`site/`](../site/README.md) to GitHub Pages |
| [`workflows/release.yml`](workflows/README.md) | on tags `v*`: regenerates the manifest, packs full/light archives, publishes a draft release with `SHA256SUMS.txt` |
| [`ISSUE_TEMPLATE/`](ISSUE_TEMPLATE/) | bug report, feature request and verification request forms |
| [`PULL_REQUEST_TEMPLATE.md`](PULL_REQUEST_TEMPLATE.md) | the reproducibility checklist every PR must satisfy |
| [`CODEOWNERS`](CODEOWNERS) | default reviewer (@wild8highlander) |
| [`dependabot.yml`](dependabot.yml) | weekly dependency updates across 6 sections (pip ×2, npm ×2, cargo, GitHub Actions) with grouped roll-up PRs, limits 10/6, scoped commit messages, and a frozen numerical core: numpy / scipy / matplotlib / mpmath move only via the golden-regeneration procedure |
| [`FUNDING.yml`](FUNDING.yml) | sponsor links and author profiles |
| [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md) | Minimal Meritocracy code of conduct |
| [`scripts/`](scripts/README.md) | `verify_manifest.py`, `regen_manifest.py`, `check_readmes.py`, `check_md_links.py`, `check_action_pins.py` |

Enable once after the first push: **Settings → Actions → General** (allow Actions),
**Settings → Pages → Source: GitHub Actions**, and **Settings → General → Discussions**
if the community tab is desired.

---
Navigation: [repository root](../README.md) · [VERIFICATION.md](../VERIFICATION.md) · [IPL-RP-1.0](../LICENSE.md)
