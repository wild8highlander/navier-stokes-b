# RUNBOOK — the formalized, checkpointed verification run

The whole December-2026 audit-fix verification is one pipeline with a
persistent checkpoint ledger. Every step is idempotent, every artifact is
hashed, and after **every** step the runner atomically writes
`runstate/state.json` — so an interrupted run loses nothing.

## Run

```bash
python3 verification/pipeline/run_pipeline.py            # resume (default)
python3 verification/pipeline/run_pipeline.py --fresh    # discard checkpoints
python3 verification/pipeline/run_pipeline.py --from S09 # re-run from a step
python3 verification/pipeline/run_pipeline.py --only S06 # one step
python3 verification/pipeline/run_pipeline.py --skip S12 # all but the clean-room test
python3 verification/pipeline/run_pipeline.py --status   # print the ledger
python3 verification/pipeline/run_pipeline.py --list     # step table
```

Exit code 0 ⇔ every executed step passed. `--status` prints the checkpoint
ledger without running anything.

## Steps

| id | what | pass criterion |
|---|---|---|
| `S01_env` | environment snapshot (interpreter, libs, git, lean toolchain) | recorded |
| `S02_constants` | canonical 80-digit constant ledger (`steps/derive_constants.py`) | internal identities hold |
| `S03_data_integrity` | schema + `ok` flags of the executed derivation artifacts | all required blocks present, residuals within bounds |
| `S04_kirchhoff` | `papers/correction-b/derivation/kirchhoff_triad.py` re-executed | exit 0, `ok: true`, artifact **byte-deterministic** |
| `S05_verify_cycle` | `papers/correction-b/derivation/verify_capture_cycle.py` re-executed | exit 0, `ok: true`, dual convention present, byte-deterministic |
| `S06_lean_checks` | `verification/lean4/capture_cycle_check.py` | 40/40 real checks, **0 failed, 0 skipped** |
| `S07_lean_static` | static Lean audit (`steps/lean_static_audit.py`) | no `sorry`/`admit`/`axiom`/`#exit`; every `#print axioms` reference in `Tests/AxiomAudit.lean` resolves; all repo imports resolve; no duplicate declarations |
| `S07b_lean_build` | real Lean toolchain run: `lake build`, axiom audit `lake env lean Tests/AxiomAudit.lean`, runner `lake exe check` | build ok; every `#print axioms` line ⊆ {propext, Classical.choice, Quot.sound, Lean.ofReduceBool} (no `sorryAx`, no user axioms); runner prints `Lean 4 type-check OK`. **Honest skip** (`executed:false`) when no toolchain/mathlib — never counted as a pass |
| `S08_figure` | `assets/complex_plane_braking.png` regenerated | size 1980x690, not blank, pixel-identical to the committed asset |
| `S09_crosscheck` | rationalization closure (`steps/crosscheck_numbers.py`) | every ≥6-decimal literal in `CaptureCycle.lean`, `capture_cycle_check.py`, `verify_capture_cycle.py` is re-derived from the 80-digit ledger; every number quoted in `docs/AUDIT_FIXES.md` matches the artifacts |
| `S10_map_closure` | formalization map closure (`steps/map_closure.py`) | every Lean symbol / check name / evidence number in `docs/formalization_map.json` resolves |
| `S14_research_golden` | the nsb-lab-research experiments re-executed (`steps/research_golden.py`; deterministic, seed 20260103): base T–F, battery H/I/J/K, the preregistered VQ battery (Q1–Q4 + NEG/ARB/TURB, item 7) | fresh `summary.json`/`summary_extension.json`/`summary_predictions.json` match the shipped golden within rel 1e-9; the `S_sign` regression (the +sin θ_b sign of the flux identity) and all seven VQ blocks pass |
| `S15_research_julia` | the Julia mirror of the research key states (`steps/research_julia.py`) | MANDATORY with Julia (CI installs it): B = 118.638640 and monitor = 0.999688 within 5·10⁻⁴; **honest skip** (`executed:false`) without Julia — never counted as a pass |
| `S11_patch` | the audit-fixes git patch regenerated | written to `../download/navier-stokes-b-audit-fixes.patch` |
| `S12_patch_verify` | clean-room test | fresh local clone + `git apply --check` + full inner pipeline run, all inner steps pass |
| `S13_ledger` | final report | `runstate/artifacts/run_report.json` + deliverable copies in `../download/` + zip refresh |

## Session preservation (interruptions)

* The ledger `runstate/state.json` is rewritten **atomically** after each step
  (`tmp` + `os.replace`): a killed process leaves the last completed step as
  `pass` and the interrupted one either absent or `running` — both are re-run
  on the next `--resume`.
* Resume is content-addressed: a step is skipped only if its recorded input
  hashes are unchanged **and** its recorded output artifacts still hash the
  same. Touch an input (or tamper an artifact) and the step re-runs.
* Step logs live in `runstate/logs/<id>.log`; derived artifacts in
  `runstate/artifacts/` (`constants.json`, `lean_static.json`, `lean_build.json`,
  `crosscheck.json`, `map_closure.json`, `figure_check.json`, `env.json`,
  `run_report.json`).
* `runstate/SESSION.md` is the human-readable session journal (structure map,
  what is done, what remains) — read it first when restoring context.

## Honest scope

`S07_lean_static` is the toolchain-free static audit; `S07b_lean_build` is the
REAL compilation. In the December-2026 sandbox run the toolchain WAS available
(elan, `leanprover/lean4:v4.14.0`, mathlib v4.14.0 at the pinned tag with
prebuilt oleans via `lake exe cache get`), and S07b executed: all 13 NsbCore
modules build, 128 `#print axioms` lines are all admissible, `lake exe check`
prints `Lean 4 type-check OK` (352 formal theorems). The compilation itself
caught 41 errors in `CaptureCycle.lean` that static checks cannot see — they
are catalogued in `verification/lean4/docs/AUDIT_FIXES.md` §8.

On a machine without a toolchain (or without `.lake/packages/mathlib`)
`S07b_lean_build` records `executed: false` with the reason — an honest skip,
never counted as a pass. The same checks run on every push via
`.github/workflows/lean-verify.yml` (lean-action + mathlib GitHub cache).

```bash
cd verification/lean4 && lake build && lake env lean Tests/AxiomAudit.lean && lake exe check
```

## Deliverables (outside the repo, `../download/`)

* `navier-stokes-b-audit-fixes.patch` — the complete fix set (S11, base =
  the current `origin/main`, so it applies to a fresh clone);
* `navier-stokes-b-fixed.zip` — the full fixed tree (S13 refreshes entries);
* `nsb-run-state.json`, `nsb-run-report.json`, `nsb-constants-80dps.json`,
  `nsb-lean-static.json`, `nsb-lean-build.json`, `nsb-crosscheck.json`,
  `nsb-map-closure.json` —
  the machine-readable evidence chain (S13).
