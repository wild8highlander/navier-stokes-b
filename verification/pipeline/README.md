# Verification pipeline

A checkpointed, deterministic run that re-derives the repository's numbers
and re-checks the Lean core. `RUNBOOK.md` is the human entry point;
`run_pipeline.py` is the orchestrator: numbered steps S01–S15 (plus the
inserted S07b Lean build), each checkpointed with hashes — on resume,
finished steps with unchanged hashes are skipped and failed steps rerun.

- `steps/` — the separately executable step scripts (constants ledger, Lean static audit, figure, crosschecks, map closure, research battery)
- `runstate/` — the session journal plus the machine state (`state.json`, `logs/`, `artifacts/`), written at runtime

Usage:

```bash
python3 verification/pipeline/run_pipeline.py --status   # what already passed
python3 verification/pipeline/run_pipeline.py            # fresh run or resume
```
