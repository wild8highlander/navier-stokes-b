# How to apply the root integrations (manual, nothing is pushed)

Everything in this folder belongs to the REPOSITORY ROOT, not to the
module. Copy by hand:

1. `cp root_integrations/.github/workflows/research_b_bridge.yml  .github/workflows/research_b_bridge.yml`
   (create `.github/workflows/` if it does not exist).
2. The ruff exclusion: in the root `pyproject.toml`, remove the line
   `"research_col_smar",` from `tool.ruff.extend-exclude` (see
   `pyproject.toml.patch.md` for the exact diff), then
   `ruff check research_col_smar/research_b_bridge` and fix or ignore
   the reported style findings — the CI lint step is non-blocking until
   you are happy with it.
3. Commit both changes yourself. Nothing here pushes anything.

The CI does not run the DNS studies (hours); it runs the engine checks
(verify + selftest), the pytest suite, the fast post-processing studies
(No.10/No.15/No.18 — pure functions of the committed protocols), the
figure regeneration and the manifest round-trip. The resumable budget
runner of the new DNS studies (`--budget SECONDS`) is what makes even a
long stream CI-testable in slices, if you ever want that.
