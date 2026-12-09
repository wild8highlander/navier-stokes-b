# RUNBOOK — verification run of the Lean core

Everything this tree verifies, as one deterministic sequence. Every command
below executes against the tree and exits `0` only on success — there are
no skip-paths: a check either runs or fails loudly.

## Run (from the repository root)

```bash
make -C verification verify-lean    # the REAL compilation: lake build + axiom audit
make -C verification test           # pytest: consistency tests, incl. the live axiom audit
make -C verification audit          # the static Lean audit (audit_lean.py)
make -C verification census         # the Lean census (lean_census.py — single source of truth)
make -C verification verify-repo    # the whole-tree auditor, 5 evidence groups
```

## What each check proves

| Check | Command | Pass criterion |
|---|---|---|
| Build | `cd verification/lean4 && lake build` | 15 lib roots + exe `check` — `Build completed successfully`, exit 0 |
| Axiom audit | `lake env lean Tests/AxiomAudit.lean` | 128 `#print axioms` lines are all admissible — every dependency ⊆ {propext, Classical.choice, Quot.sound}, no `sorryAx`, no project axioms |
| Runner | `lake exe check` | prints `Lean 4 type-check OK` (352 formal theorems) |
| Census | `python3 tools/audit/lean_census.py` | 15 modules, 352 theorems, 6855 lines — `CONSISTENT` (Main.lean counter == recount) |
| Static audit | `python3 tools/audit/audit_lean.py` | files 18, theorems 352, 0 `sorry`, 0 bad imports — `CLEAN` |
| pytest | `python3 -m pytest verification/tests/` | every test passed, 0 skipped (the AxiomAudit check runs live when `lake` is installed) |
| Tree auditor | `python3 tools/audit/verify_repo.py` | 5/5 groups PASS, exit 0 |

## Honest scope

`lake build` is the REAL compilation; `audit_lean.py` and `lean_census.py`
are the toolchain-free static layers. On this tree the toolchain IS
available (elan, `leanprover/lean4:v4.14.0`, Mathlib v4.14.0 with prebuilt
oleans via `lake exe cache download`), and the build executed: all 15
modules compile, 128 `#print axioms` lines are all admissible, `lake exe
check` prints `Lean 4 type-check OK` (352 formal theorems).

```bash
cd verification/lean4 && lake build && lake env lean Tests/AxiomAudit.lean && lake exe check
```

A machine without a toolchain cannot compile Lean — `make verify-lean`
then prints the reason and exits non-zero; it never pretends to have run,
and the pytest build-check is skipped only as long as `lake` is absent
(the skip message says exactly that, and the test runs the moment the
toolchain appears).
