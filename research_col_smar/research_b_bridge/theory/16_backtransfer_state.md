# 16 — the anatomy of the X2 backscatter state: a transient

> Protocol: `data/p16p_backtransfer_state.json`; script:
> `code/16_backtransfer_state.py`; figure: `fig18_backtransfer_state`
> (+ `ru/`); GIF: `gif10_backtransfer_duel`, `gif11_backtransfer_spectra`.
> Companion: №12 (the filed X2 finding), the review's point 4.

## 1. The question

Seed 424246 produced N_G(0) < 0 on all 24 snapshots — a "full backscatter
state". The review asked: is it large-scale shear? initial conditions? a
persistent state? The honest instrument: re-run the exact trajectory,
extend it, and measure everything that distinguishes the state.

## 2. The instrument

Three streams (424242 forward reference, 424246 the X2 state, 424243
forward control), two windows each: window A = the committed ensemble
(spin-up 1600 + 24×10), window B = the same trajectory continued by
+1600 steps and sampled again (24×10). Per snapshot, the standard №8 row
block PLUS the state diagnostics (all rng-neutral): E_large (k ≤ 3),
U_large (k ≤ 6), the sharp k ≤ 6 shear proxy |S̄_large|³ and κ_large,
the longitudinal gradient skewness, the vortex-stretching coefficient,
the enstrophy, the component-energy shares, and the vorticity mid-plane
frames for the GIF layer.

**F1** pins the whole re-run: the window-A rows reproduce the pinned №12
rows **bitwise** (3 streams × 24 rows × 10 keys, max dev 0.0) — the
extension continues the EXACT committed trajectories.

## 3. The verdict

**The backscatter state is a transient, not an attractor.** Seed 424246
window B: **forward on 24/24 snapshots**, mean N_G(0) −3.67·10⁻⁵ →
+2.28·10⁻⁵. And the review's candidate mechanism is measured and
rejected: E_large (0.0532 vs 0.0522/0.0463), U_large (0.417 vs
0.421/0.405), S_large (0.167 vs 0.165/0.162), skewness (−0.010 vs
−0.004/−0.043), stretching (0.0170 vs 0.0174/0.0194) — the back stream
sits INSIDE the forward spread on every large-scale diagnostic.

So the sign of N_G(0) at stream level is a **window-phase property of a
near-marginal quantity**, not a flow regime: some trajectories wander
across zero for window-length intervals, and the census (№15) counts
those excursions. Two corollaries: (i) the №12 protocol-true claim stays
qualified exactly as filed; (ii) the sign fraction at k = 16–50 measures
excursion frequency, not "state probability" — the R8 campaign settles
it empirically.

(All streams' window-B N_G(0) means also fall ~3×, consistent with the
№13 decay diagnosis — another independent corroboration.)
