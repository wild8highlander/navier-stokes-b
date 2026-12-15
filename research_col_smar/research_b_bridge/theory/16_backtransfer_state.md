# 16 — The persistence of the forward base: windows, extension, state diagnostics

> Protocol: `data/p16p_backtransfer_state.json`; script:
> `code/16_backtransfer_state.py`; figure: `fig18_backtransfer_state`
> (+ `ru/`); GIF: `gif10_backtransfer_duel`, `gif11_backtransfer_spectra`.
> Companion: №12/№14 (the campaign), the review's point 4.

## 1. The question

The campaign measured the forward base as a population property: 96/96
forward snapshots at k = 4 (№8), 240/240 at k = 10 (№12), 384/384 at
k = 16 (№14). The sign question is near-marginal in exactly one sense:
it is a statement about finite registered windows, so its persistence —
whether any stream of the campaign leaves the forward state when the
horizon is doubled — is a measurement question, not a given. The
atlas's forward-base law (D3) even names its falsifier in advance: a
stream that enters a non-forward phase over a full window. The honest
instrument: re-run the exact trajectories, extend them, and measure
everything that distinguishes the state.

## 2. The instrument

Three streams (424242 the canonical forward reference, 424246 the S5
draw of the extension campaign, 424243 forward control), two windows
each: window A =
the committed ensemble (spin-up 1600 + 24×10), window B = the same
trajectory continued by +1600 steps and sampled again (24×10). Per
snapshot, the standard №8 row block PLUS the state diagnostics (all
rng-neutral): E_large (k ≤ 3), U_large (k ≤ 6), the sharp k ≤ 6 shear
proxy |S̄_large|³ and κ_large, the longitudinal gradient skewness, the
vortex-stretching coefficient, the enstrophy, the component-energy
shares, and the vorticity mid-plane frames for the GIF layer.

**F1** pins the whole re-run: the window-A rows reproduce the pinned №12
rows **bitwise** (3 streams × 24 rows, max dev 0.0; the protocol's
classification block records the same sign and bitwise agreement on all
three streams) — the extension continues the EXACT committed
trajectories. Gates: G0 checkpoint round-trip (0.0), F2 extension
sampled, F3 classifier consistency, F4 persistence reported — all green,
`all_pass = true`.

## 3. The verdict: the forward base persists

**Every stream is forward on 24/24 snapshots in BOTH windows** (window-A
and window-B forward fractions 1.0 on all three streams; 144/144
snapshots across the study). The falsifier of the forward-base law did
not fire on the doubled horizon.

The window-B means confirm stability rather than drift: +1.0616·10⁻⁴
(424242), +1.0692·10⁻⁴ (424246), +1.0227·10⁻⁴ (424243) — all positive,
a factor 3.8–4.0 below the window-A means (+4.1515·10⁻⁴, +4.0759·10⁻⁴,
+4.0740·10⁻⁴), tracking the decay of the state itself (ε 2.64 / 2.62 /
2.51·10⁻³ → 0.86 / 0.90 / 0.81·10⁻³). That is the №13 decay diagnosis
seen independently: the magnitude is a property of the stage of the
cascade, the sign is not.

And the state diagnostics show the extended streams remain the same
protocol state: seed 424246 sits inside the forward spread of the other
two streams on every large-scale diagnostic (the protocol's contrast
block: E_large ratio 1.18, U_large 1.06, S_large 0.98, skewness 1.03,
stretching 1.01, Re_λ 1.09, ε 1.02) — no large-scale diagnostic
separates anything (the atlas D3 reading). Two corollaries:

(i) the window phase (the spin-up length) must be registered as a
covariate in future campaigns — the atlas D3 selection rule — otherwise
the census of states is not reproducible;

(ii) the sign fraction measured on registered windows is a statement
about those windows; the extension is the instrument that upgrades it
to a persistence statement, and on this protocol the persistence holds:
the forward base of the campaign survives the doubled horizon with its
state diagnostics inside the forward spread.
