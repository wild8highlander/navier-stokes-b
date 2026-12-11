<div align="center">

# 🪝 `root_integrations/` — landing patches for the repository root

### **Everything here belongs to the ROOT, not to the module — applied by hand, nothing is pushed automatically**

[⬆ parent README](../README.md) · **English** · [the full guide →](HOW_TO_APPLY.md)

[![Scope](https://img.shields.io/badge/scope-repository_root-F7B733?style=flat-square&labelColor=0B0F1A)](HOW_TO_APPLY.md)
[![Automation](https://img.shields.io/badge/automation-none_(manual)-8A87A6?style=flat-square&labelColor=0B0F1A)](HOW_TO_APPLY.md)

</div>

---

| File | Lands in | What it does |
|---|---|---|
| [`HOW_TO_APPLY.md`](HOW_TO_APPLY.md) | — | the step-by-step manual application guide |
| [`.github/workflows/research_b_bridge.yml`](.github/workflows/research_b_bridge.yml) | `.github/workflows/` | the CI: engine verify + selftest, pytest, the fast studies №10/№15/№18, figure regeneration, the manifest round-trip (no DNS runs) |
| [`pyproject.toml.patch.md`](pyproject.toml.patch.md) | root `pyproject.toml` | removes `"research_col_smar"` from `tool.ruff.extend-exclude` so the module is linted |

## The 3-step application

```bash
# 1. the CI workflow
mkdir -p .github/workflows
cp root_integrations/.github/workflows/research_b_bridge.yml .github/workflows/

# 2. the ruff exclusion (see the exact diff in the patch note)
$EDITOR pyproject.toml

# 3. commit — by hand, nothing here pushes anything
git add .github/workflows pyproject.toml && git commit -m "b-bridge: wire the module into CI"
```

The CI deliberately does **not** run the DNS studies (hours); the resumable
`--budget SECONDS` runner of №13–№17 is what makes even a time-boxed CI
glance possible later.
