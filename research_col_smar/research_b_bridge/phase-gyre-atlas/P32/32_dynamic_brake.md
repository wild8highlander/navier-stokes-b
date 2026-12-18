# 32 — the dynamical brake test (the executed R13b)

**Protocol:** `p32b_dynamic_brake.json` (11/12 gates pass, DB10 filed; pinned P4 DNS,
48³, seed 424242, 24 snapshots + a 120-step extension). **Date:**
2026-12-18.

## 1. The question

No.31 measured the transport response of the b-rotation at PROBE level and
kept the scope honest: the rotated field never moved, so the brake
signature (−1.52% core flux, odd) was probe-level only. The registered
continuation R13b was the only honest next step: evolve `B_θb u` (and its
re-solenoidalised projection) under the pinned engine and measure the
ACTUAL cascade response. No.32 is that step, executed as a TWIN experiment:
the question is no longer "what does the rotated field look like" but "what
does the engine DO to the cascade when the initial condition is the
rotated field".

The operational definition of "brake", fixed before the run: under an
identical forcing realization, a brake shows as (i) an odd dissipation
deficit `Δε_odd(t) < 0`, (ii) an odd energy excess `ΔE_odd(t) > 0` (the
forward twin retains energy), and (iii) an odd core-flux deficit
`ΔΠ_odd(t) < 0` — with the mirror rotation `−θ_b` flipping every sign.

## 2. The twin machinery

The pinned P4 trajectory is replayed bit-exactly (DB1 checks E₀ and Ω₀
against the No.30 protocol to 1e-12) and extended deterministically to
step 1960. The white-in-time forcing draws 4 numbers per step in a fixed
stream; each twin's generator is REPLAY-POSITIONED so that its first draw
is the base's draw for its window — the twins share the base's forcing
realization bitwise. The proof is the IDENTITY twin (θ = 0): it reproduces
the base state after 120 steps bitwise AND all 240 of its forcing draws
match the base's recorded bank bitwise (DB2). Every twin difference below
is therefore the initial condition and nothing else.

The arms: `sol±` (the Leray-projected probe `P·B_±θb u`, 24 snapshots),
`raw±` (the masked raw probe, 8 snapshots), `dec±` (the DECOHERENT
control: the same rotation size around a pinned random axis field, seed
31337 — the b-specificity falsifier), `draw±` (the decoherent raw
control). The window T = 120 steps (0.48 turnover times).

## 3. The laws

**L1 (identity).** Bitwise, as above.

**L2 (t=0 shields).** The raw twins preserve energy to the masking leak;
the sol twins lose the No.31 longitudinal share.

**L3 (the exact compressive law).** `k·ûh` obeys `d/dt = −νk²(k·ûh)`
mode-by-mode — the nonlinear term and the forcing are Leray-projected and
never touch `k·ûh`. Heun integrates `y′ = −λy` as `(1 − λdt + (λdt)²/2)`
per step, so the compressive shell energy decays as `h^(2j)` — verified
mode-wise to `3·10⁻¹⁴` (DB5). The cascade CANNOT touch the compression.
This refines the R13b expectation ("the Leray engine strips that
compression on the first step"): the compression is never stripped — it
decays only viscously, all window long, while feeding the solenoidal
budget through advection.

**L4 (the pump persists).** `ΣT(B_θb u)(t)/ε` starts at No.31's probe
value (+0.47ε, odd) and retains ~87% at t = 120; the decoherent raw
control exchanges ~0 — the pump is a property of the ω̂-coherence.

**L5 (the dissipation ledger).** `Δε_odd(0) = −1.80%` — exactly the
No.30 prediction `θ_b·O₁/Ω₀` — decaying slowly; retention ~71% at t = 120;
sign-stable on 24/24 snapshots.

**L6 (the energy ledger).** `ΔE_odd(0)` sits at the shield level (the
energy shield makes the odd part vanish at t = 0) and grows monotonically
to +0.11% — the forward twin RETAINS energy. A pure dynamical outcome.

**L7 (the flux ledger).** `ΔΠ_core_odd(0)` reproduces No.31's −1.5%; the
sol twins' transfer conserves energy exactly under evolution.

**L8 (b-specificity).** The decoherent same-size control sits ~40× lower
in the dissipation ledger — the brake channel is the phase coherence with
ω̂, not the perturbation size.

**L9–L10.** FILED (DB10): the projected twin's Germano ratio
`N_G(sol+)(0)/N_G(base)` is 0.993 — No.30's forward b-shift is NOT
reproduced by the clean solenoidal twin, and the t = 60/120 ratios
(0.995, 0.996) show no dynamical drift either; whether the shift is
carried by the compressive component the projection removes is the
registered continuation R14d. The brake sign claims hold 24/24.

## 4. What is and is not claimed

Claimed: under a bitwise-shared forcing, the b-rotated initial condition
brakes the cascade — less dissipation, weaker core flux, retained energy —
with the mirror flipping the signs, on 24/24 snapshots, 40× above the
decoherent floor. Not claimed: "brake" is an operational twin ledger, not
a term in the equation; the compressible pump of the raw arms is an
engine artifact channel (documented, exact); the window is 0.48 turnover
times — long-term decorrelation is the registered continuation R14c, the
dose ladder R14a and the chronic protocol R14b; the Germano dynamics is
FILED (DB10) with the compressible-carried hypothesis as R14d.
