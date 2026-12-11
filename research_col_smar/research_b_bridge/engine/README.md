# engine/ — the management and calculation layer of the b-bridge module

The research code in `../code/` produces the pinned protocols in
`../data/`. This package is the layer **above** them: one calculation
core, one registry, one claims checker, one exporter, one CLI. Nothing
here invents a number — every value it prints comes either from
`bb_core.py` (a closed form) or from a pinned protocol.

```
engine/
├── bb_core.py        the calculation core: b, the master relation, the two
│                     routes, the universality curve, the dynamic insertion,
│                     the inferential apparatus (two-stage interval, cluster
│                     bootstrap, ANOVA decomposition)
├── bb_registry.py    the protocol registry: discovery, schema validation,
│                     gate normalization (four protocol shapes), the
│                     module-wide verification state, the study table
├── bb_claims.py      the claims registry: every number printed in the
│                     README, with its protocol, its JSON pointer and its
│                     tolerance — the documentation drift check
├── bb_export.py      the web exporter: builds web/data/bundle.json (and the
│                     file://-safe bundle.js) and copies the figures
├── bb_manifest.py    the SHA-256 manifest: build and verify
├── bb_cli.py         the command-line face
└── selftest.py       the engine's own verification (formulas vs protocols)
```

## The command line

```bash
cd research_b_bridge/engine

python3 bb_cli.py list           # the study table with the verification state
python3 bb_cli.py show 10        # one study in full (number or protocol key)
python3 bb_cli.py verify         # registry + gates + manifest + claims
python3 bb_cli.py claims         # the documentation drift check
python3 bb_cli.py calc cs --ck 1.5 --kappa 1.1418394
python3 bb_cli.py calc ck --cs2 0.0011 --kappa 1.1418394
python3 bb_cli.py calc curve --b0 0.03 --beta1 0.05
python3 bb_cli.py calc balance --b0 0.03 --beta1 0.05
python3 bb_cli.py calc dynamic --a 1 --d 2 --a1 0.1 --d1 0.05
python3 bb_cli.py export         # rebuild web/data/bundle.json
python3 bb_cli.py manifest --build
python3 bb_cli.py selftest       # the engine self-tests
python3 bb_cli.py cache          # the DNS snapshot cache state
```

## What the four layers buy

**The calculation core** is the single source of truth for every closed
form. The research scripts keep their own (pinned) implementations — the
core does not replace them, it *mirrors* them and the self-test checks
the mirror against the protocols: the master relation, the Gaussian
benchmark of `κ_S`, the two-stage interval, the ANOVA decomposition and
the cluster bootstrap are all verified against the pinned JSON.

**The registry** normalizes the four different gate conventions the
module uses (thresholds + results; results inside the `gates` map;
per-field gate maps; audit protocols without gates), validates the
schema of every protocol and computes the module-wide state: how many
studies pass, how many gates pass, which issues are open.

**The claims registry** is the anti-drift mechanism. Every headline
number of the README is registered in `docs/CLAIMS.json` with the
protocol it comes from, the JSON pointer inside that protocol, the value
*as printed in the documentation* and the tolerance. `bb claims`
recomputes each of them and reports the deviation — so a number can
never rot in the text while the data moves.

**The exporter** is what keeps the web front-end honest: the site
contains no hand-typed numbers at all, and `bb export` rebuilds the
whole data bundle from the protocols.

## The protocol shapes the registry understands

| shape | example | handling |
|---|---|---|
| thresholds + `gate_results` | № 5–№ 11 | direct, with a fuzzy match between the threshold key and the result key (e.g. `G2_forward_fraction_min` ↔ `G2_forward_fraction`) |
| `gates` map with boolean values | № 4 | the values *are* the results |
| per-field gate maps | № 3 | aggregated over the four protocol fields (conjunction) |
| no gates | № 1, № 2 | an audit protocol: reported as such, never as a false pass |

## Self-tests

`python3 bb_cli.py selftest` runs 16 checks: the geometric constant, the
master relation against the pinned protocol and against Lilly 1966/67,
the Gaussian benchmark, the Route-A/Route-B consistency, the
`C_K`-implied inversion, the two-stage interval against № 10, the
ANOVA decomposition against № 10, the determinism of the cluster
bootstrap, and the registry state (every study passing, every gate
passing, no schema issues).
