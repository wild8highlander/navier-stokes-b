# Run state

Working state of the pipeline run — the human journal plus the machine
state.

- `SESSION.md` — the session-restore journal: the structure map, the phase
  checklist and the recovery recipe after an interrupted session
- `.gitignore` — keeps the machine state (`state.json`, `logs/`,
  `artifacts/`) out of version control
- `state.json`, `logs/`, `artifacts/` — written by `../run_pipeline.py` at
  runtime: the authoritative step/status/hash record, per-step stdout/stderr
  logs, and step artifacts (constants, audits, crosschecks). `artifacts/`
  is regenerated at runtime and deliberately carries no README of its own.

To resume an interrupted run, see `SESSION.md`, or run
`python3 ../run_pipeline.py --status` from this directory.
