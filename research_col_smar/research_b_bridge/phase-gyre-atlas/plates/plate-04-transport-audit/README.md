<div align="center">

# 🚚 Plate IV — The Transport Audit

### **The energy spectrum, the spectral flux and the dissipation under the b-rotation — brake-signed at probe level**

**B·BRIDGE study №31 (upstream `P31`) · 10/10 gates pass · one deterministic run (~6 min) · date 2026-12-18**

[← Atlas README](../../README.md) · [← Plate III](../plate-03-real-cascade/README.md) · [Next plate →](../plate-05-dynamical-brake/README.md) · [🇷🇺 upstream RU twin](../../../docs/P31/31_transport_audit_ru.md)

</div>

---

| | |
|---|---|
| **Pinned protocol** | [`protocol/transport-audit.protocol.json`](protocol/transport-audit.protocol.json) (upstream `p31a_transport_audit.json`) |
| **Producing engine** | [`engines/protocolith_plate04_transport.py`](../../engines/protocolith_plate04_transport.py) (upstream `code/31_transport_audit.py`) |
| **Figure forge** | [`forges/gyreforge_plate04_transport.py`](../../forges/gyreforge_plate04_transport.py) (upstream `code/make_fig31.py`) |
| **Date** | 2026-12-18 |
| **Setup** | pinned P4 DNS, 48³, seed 424242, 24 snapshots (exactly the №4/№30 ensemble) |
| **Scope** | **PROBE audit** — the rotated field is never evolved; every "brake" reading is brake-signed-at-probe-level, not a dynamical claim (the dynamics is [Plate V](../plate-05-dynamical-brake/README.md)) |

![Plate IV — the transport audit](figures/fig-plate04-transport-audit.png)

## 1 · The question

№30 measured the response SPECTRUM of `B_θ` on the real cascade and left the transport question open. The distinction matters and was stated explicitly in the №30 discussion: `Ω₁/Ω₀` is a sensitivity coefficient, not a braking force; the Germano b-shift is a positive coherence shift, not a suppression. To say anything about braking one has to measure the energy spectrum `E(k)`, the spectral flux `Π(k)` and the dissipation `ε` under the b-rotation, and compare. №31 does exactly that, on the same pinned P4 ensemble, and keeps the scope honest: this is a PROBE audit — the rotated field is never evolved — so any "brake" reading is brake-signed-at-probe-level, not a dynamical claim.

## 2 · The setup

The pinned P4 trajectory exactly as №4/№30 run it (48³, `NU = 0.0035`, `DT = 0.004`, `N_STEPS = 1600`, seed 424242, the v2-g0fix engine), 24 snapshots 10 steps apart. On every snapshot, at `θ = ±θ_b` (all 24) and the sweep `θ ∈ {0.01, 0.02, 0.04, θ_b, 0.08}` (snapshots 0, 8, 16, 23):

1. the pointwise shield `<v²>` vs `<u²>`;
2. the shell spectrum `E(k)` with EXACT Parseval weights (kz = 0 and the Nyquist plane counted once);
3. the compressive channel `<div v>²` — the rotated field is NOT incompressible;
4. the dissipation `ε = ν⟨ω²⟩` (physical curl) and its odd/even response;
5. the shell transfer `T(k) = Σ_shell Re[û*·nl(uh)]` of the pinned Leray operator (the audited №27 engine), and the cumulative flux `Π(kc) = −Σ_{k≤kc} T(k)`;
6. two probes: the RAW rotated field `B_θu` and the PROJECTED (Leray) probe `v_sol = P B_θu`.

Three design decisions carry the study:

* **The flux is the engine-native transfer.** The coarse-graining form `−⟨u^< · ∇(uu)^>⟩` is identically zero on mode-by-mode Parseval grounds (disjoint supports), and the subgrid-stress form needs 3/2-padded products; instead №31 uses the operator the dynamics actually runs — the shell-resolved transfer of the audited Leray term, budget-closed by construction (`Σ_k T(k) = 0` for every solenoidal input, measured at ~1e-19).
* **The honest solenoidal probe is the projected one.** Applying the pinned operator to the raw compressible probe mixes in the compressibility response; the projected probe isolates the solenoidal transport response.
* **Every spectral diagnostic is anchored to physical-space means.** The engine's uniform-2x half-grid helpers (`spectrum()`, `dissipation()`) double-count the kz = 0 plane — on P4 that plane holds ~31.7 % of the half-grid sum (~18.8 % of the full-grid energy, at the forcing scales), inflating `<u²>` by a factor 1.188. №31 uses exact Parseval weights everywhere and pins the audit number in the protocol. (Convention note for the program: the engine helpers' absolute normalisations carry this kz = 0 plane share; relative and physical-space quantities in №4–№30 are unaffected.)

## 3 · The laws (all measured on the real cascade)

**L1 — the exact shields.** `<v²> = <u²>` to 4.4e-16 (the worst over 24 × 2 probes; bitwise on most snapshots). The shell bookkeeping closes to ~1e-16 with exact Parseval weights. The pointwise isometry survives the real cascade unchanged.

**L2 — the spectral-convention audit.** The kz = 0 plane share and the 1.188 inflation are pinned per snapshot in the protocol. This is a bookkeeping convention of the engine's spectral helpers, not a physics change; №31's diagnostics do not inherit it.

**L3 — the compressive channel is real and quadratic.** The rotated field carries a divergence: `div(B_θu) = θ·[u·(∇×n) − |ω|] + O(θ²)` — the O(θ) source is the twist-defect field (the local rotation axis field is not curl-free). Measured: `⟨(∇·v)²⟩ = θ²·C` with C constant to ~0.2 % across the sweep, and `C = 1.12 × ⟨(u·(∇×n) − |ω|)²⟩` (range 1.114–1.130 on 24/24). The longitudinal kinetic energy the Leray projection removes is ~0.13 % of E₀ at θ_b (snapshot-dependent, 4e-5–2.7e-3). The compressible component is small in energy but, through L6, not small in its transport coupling.

**L4 — the dissipation response is №30's enstrophy response.** The odd part of `δε/ε` reproduces `θ·O₁/Ω₀` (the sensitivity coefficient — NOT a braking force), and the even part reproduces `θ²·O₂/Ω₀`, both to ≤0.2 % on 24/24 (gate band 5 %). №30's coefficient conventions are thereby independently cross-validated by finite differences: the `O₂` θ²-coefficient convention (no ½ factor) matches the measured symmetric part exactly.

**L5 — the solenoidal flux response is small, odd and brake-signed AT PROBE LEVEL.** For the projected probe, the core-band flux (the band where `Π₀ ≥ 0.4·max`, kc ≈ 2–11) weakens by **−1.52 %** at θ_b under the forward rotation (spread −1.39…−1.66 %, 24/24 negative), and strengthens by the mirror amount under −θ. The odd part is linear in θ to ~1 % (exponent 1.00), the even defect is θ² and ≤ 0.4 of the odd. THE HONEST READING: the b-geometry shift is brake-signed for the forward branch and anti-brake-signed for the mirror branch — at probe level. A dynamical statement (does the cascade actually slow?) requires the rotated field EVOLVED under the pinned engine; that is the registered continuation (R13b), executed as №32 — [Plate V](../plate-05-dynamical-brake/README.md).

**L6 — the compressible exchange is large and odd.** The raw probe under the pinned operator exchanges `ΣT(B_θu) = +(0.457…0.481)·ε` at θ_b — odd, linear in θ to ~1 %, sign-consistent on 24/24. Mechanism: for a compressible input the Leray projection no longer conserves the shell sum (`ΣT(v) = −⟨(∇·Pv)|v|²⟩/2 ≠ 0`); the compressive component acts as an O(θ) energy source/sink for the solenoidal subsystem, with a strength comparable to HALF the dissipation. This is the largest O(θ) transport coupling measured in the program so far.

**L7 — the transfer is exactly energy-conserving** on every solenoidal input (the base field and both projected probes, 24 snapshots): `ΣT ~ 1e-19`.

**L8 — universality.** Signs, orders and the quantitative bands hold on 24/24 snapshots across the decay window; the coefficients drift < 10 % while Ω₀ drifts 24 %.

## 4 · The transport picture

The base flux `Π₀(kc)` rises from 0 at kc = 1 to ~9e-4 near kc = 5–6 (≈ 0.43·ε) and decays to 0 by kc ≈ 19 — there is NO inertial plateau at this resolution (60 % of the dissipation sits below kc = 8; the ensemble is the pinned marginal-resolution cascade of №4–№21). The b-rotation probe reshapes it:

* the forward rotation weakens the core flux by 1.5 % (brake-signed);
* the mirror rotation strengthens it by the same amount;
* the response is odd-dominated (even defect ≤ 0.4 of the odd, θ²-scaled);
* the raw-probe numbers are dominated by the compressible exchange (±45 % of ε) — the solenoidal and compressible channels must always be reported separately, as this protocol does.

Together with №30: the near-shield break (Ω responds at O(θ)), the dissipation response (L4), and the flux response (L5) are three faces of the same state-dependent geometry channel. What the channel does to an EVOLVED cascade is the question №32 answers.

## 5 · Gates

Ten pre-registered gates, bands frozen from the 4-snapshot pilot with ≥3× margins; all 10 pass (`all_pass = true`):

| gate | band | measured |
|---|---|---|
| TN1 energy shield | ≤ 1e-14 | 4.4e-16 |
| TN2 Parseval bookkeeping (base + raw) | ≤ 1e-14 | ~1e-16 |
| TN3 compressive θ² law | spread ≤ 3 % | ~0.2 % |
| TN4 compressive source | C/src ∈ [0.7, 1.4] | 1.123 [1.114, 1.130] |
| TN5 flux laws | odd 1±0.1; even 2±0.2; even/odd ≤ 0.4 | 1.00; 2.00; 0.27 |
| TN6 flux band (core, θ_b) | negative 24/24, [0.5 %, 4 %] | −1.52 % [−1.66, −1.39], 24/24 |
| TN7 transfer conservation | \|ΣT\|/ε ≤ 1e-12 | ~2e-16 |
| TN8 exchange law | odd linear; \|exch\|/ε ∈ [0.30, 0.65] | linear ~1 %; 0.469 [0.457, 0.481] |
| TN9 dissipation laws | O₁/Ω₀, O₂θ²/Ω₀ within 5 % | ≤0.2 % |
| TN10 determinism | snapshot-0 row bitwise | identical |

The registered falsifiers: a positive or >4 % core flux response kills the brake-signed probe reading; C outside [0.7, 1.4] of the twist-defect source breaks the compressive identification; an exchange beyond 0.65·ε would make the compressible coupling dominant over the cascade itself.

## 6 · What this means for the program

1. **The brake question is now a measured, bounded probe statement.** The forward b-rotation is brake-signed for the solenoidal transport (−1.5 % core flux at θ_b), the mirror is anti-brake-signed; neither is a dynamical claim. The dynamical continuation (evolve `B_θb u` under the pinned engine and measure the actual cascade response) is registered as R13b and executed as №32 — [Plate V](../plate-05-dynamical-brake/README.md).
2. **The compressive channel is a new object.** `div(B_θu)` has an exact O(θ) source (the twist-defect field) and an exact θ² energy law at 1.12× the source; its exchange with the solenoidal subsystem is O(θ)·0.47ε. Any future DNS-continuation MUST carry this channel as a diagnostic — the rotated initial condition is compressible, and the pinned Leray engine will strip that compression on the first step, releasing the L6 exchange into the solenoidal budget.
3. **Probe discipline.** Every future B_θ-on-DNS measurement must state which probe it uses (raw or projected) — their transport responses differ by two orders of magnitude, and conflating them (as this study's own pilot did before the control) produces spurious O(1) effects.
4. **Spectral conventions.** The kz = 0 plane audit (L2) is pinned; any future absolute-spectral comparison in the program should use exact Parseval weights or state the engine convention explicitly.

## 7 · Reproduction

```bash
python3 phase-gyre-atlas/engines/protocolith_plate04_transport.py
    # → plates/plate-04-transport-audit/protocol/transport-audit.protocol.json   (~6 min: DNS + audit)
python3 phase-gyre-atlas/forges/gyreforge_plate04_transport.py
    # → plates/plate-04-transport-audit/figures/fig-plate04-transport-audit.{png,svg}
python3 engine/bb_cli.py verify        # registry + gates + manifest + claims + selftest
python3 -m pytest tests -q             # upstream test suite
```

Deterministic: the DNS is seed-pinned (424242); TN10 re-measures snapshot 0 inside the run and requires the row bitwise identical; the protocol carries the SHA-256 of the producing script, of the №2/№4 engine files and of the №30 module it imports (`integrity`). The pinned sources (`02_b_response_experiment.py`, `p4_dns_les.py`, `30_dns_response_spectrum.py`) are resolved from the parent module's `code/` directory (override: `BB_BRIDGE_CODE=<path to code>`); the №30 study is satisfied by this atlas's own [Plate III engine](../../engines/protocolith_plate03_cascade.py).

---

<div align="center">

**Plate IV of V** — [← Atlas](../../README.md) · [← Plate III](../plate-03-real-cascade/README.md) · [Plate V — the dynamical brake →](../plate-05-dynamical-brake/README.md)

*Upstream provenance: B·BRIDGE study №31, protocol `p31a`, produced 2026-12-18. Nothing of the source was dropped in this edition — see the [atlas MANIFEST](../../MANIFEST.md).*

</div>
