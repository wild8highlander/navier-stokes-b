# nsb_kit tests

The pytest suite of the toolkit. Ground rules:

* every test runs in under a few seconds on two vCPU (grids are 16..24,
  soliton grids 128..256, RK4 trajectories bounded);
* every numeric assertion is a real invariant (analytic value, machine-zero
  gate or Parseval consistency), never a self-comparison;
* constants are checked against the repository's pinned digit strings, the
  same contract the Lean core and the research goldens share.

Run with:

```bash
python -m pytest nsb_kit/tests -q
```

The suite is executed in CI by the `tests` matrix (ubuntu, py3.11/3.12),
the `tests-bleeding-edge` job (py3.13) and the `multi-os` job (ubuntu /
macOS / Windows) — see .github/workflows/ci.yml.
