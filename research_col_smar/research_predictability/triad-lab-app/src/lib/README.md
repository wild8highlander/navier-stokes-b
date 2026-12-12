# The core (`lib/`)

Dependency-free TypeScript: every number the UI shows is computed here from
closed forms. The paired `*.test.ts` files carry the 77 `node:test` checks.

- `constants.ts` — closed forms and the pinned digit strings (C*, b, theta_b)
- `laws.ts`, `chain.ts`, `cycle.ts`, `jensen.ts`, `bridge.ts` — kinematic laws, the snapshot chain with the honest interval, closed moments, the Jensen gap, the barrier bridge
- `state.ts`, `kirchhoff.ts`, `ensemble.ts` — the triad state and presets, RK4 dynamics with breathing Gamma(t), ensemble statistics
- `bprotocol.ts` — the Rodrigues rotation, the identities, the energy ledger, the downstream propagation
- `detect.ts`, `stack.ts`, `ml.ts` — the snapshot detector, the vertical stack (twist/tilt, kappa), the residual-only ML slot
- `gates.ts` — the 41-gate battery with bands declared before the run
- `format.ts`, `rng.ts`, `palette.ts`, `motion.ts`, `theme.ts`, `urlstate.ts`, `exporters.ts` — display formats, the seeded PRNG, token palettes, reduced motion, the theme controller, URL state, the SVG/PNG/PDF writers
- `triad.ts` — the umbrella re-export
