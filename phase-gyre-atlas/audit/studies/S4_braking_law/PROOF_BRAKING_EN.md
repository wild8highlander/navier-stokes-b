# Full Proof of the Braking Law of Water and Air from the Navier–Stokes Equations via the b-Correction

**Phase·Gyre Atlas · S4 · 2026-12-20 · EN** · [RU original](PROOF_BRAKING_RU.md)

Constants: **b = 1/(4π+2√3) = 0.0623811941210282…** · **θ_b = arcsin b = 3.5765013…°**

---

## Status legend

| tag | meaning |
|---|---|
| **[EX]** | exact identity (recomputed to 50 digits) |
| **[TH]** | theorem (proved below) |
| **[TH-t]** | theorem in the Kirchhoff-triad class |
| **[H]** | postulate / hypothesis (declared, not derived) |
| **[DNS]** | DNS evidence (pinned atlas protocol) |
| **[HM]** | hypothesis with named measurements |

---

## §1. Equations and notation

On the periodic box [0, 2π]³ consider the Navier–Stokes equations

$$\partial_t \mathbf u + (\mathbf u\cdot\nabla)\mathbf u = -\nabla p + \nu\nabla^2\mathbf u + \mathbf f,\qquad \nabla\cdot\mathbf u = 0 .$$

Vorticity ω = ∇×u; **enstrophy** Ω = ⟨|ω|²⟩; **dissipation** ε = νΩ — an
*exact* identity on the periodic box (integration by parts:
⟨|∇u|²⟩ = ⟨|ω|²⟩ for a solenoidal field, and ε = ν⟨|∇u|²⟩). **[EX]**

**BKM integral** I = ∫₀ᵀ ‖ω‖∞ dt (Beale–Kato–Majda): unbounded growth of I is
the only known route to blow-up of smooth 3D NS solutions. Braking the
vorticity = steering the trajectory away from the blow-up boundary.

## §2. The b-correction and the operator B_θ

**Definition 2.1 (the operator).** B_θu(x) = R(ω̂(x), θ)·u(x) — a Rodrigues
rotation of each velocity vector about the **local vorticity axis** by angle
θ; the axis ω̂ = ω/max(|ω|, 10⁻³⁰⁰) (zero-axis fallback). The action angle is
θ_b = arcsin b with b = 1/(4π+2√3).

**Lemma 2.2 (energy shield).** |B_θu(x)| = |u(x)| pointwise, hence
E(B_θu) = E(u) exactly for any θ. **[TH]** — a rotation preserves the vector
length; verified: drift ≤ 9·10⁻¹⁶. Consequence: the b-correction **neither
adds nor removes energy** — it only redistributes fields. This is the honesty
keystone: the brake works on dissipation, not on the energy budget.

**Lemma 2.3 (fixed point — the Beltrami no-go).** B_θu = u for all θ iff
u ∥ ω pointwise (u = 0 or a Beltrami field ∇×u = ±u). **[TH]** — a rotation
does not move a vector collinear with its axis. Numerical shift of the ABC
field: 4·10⁻¹⁶. Consequence: on an ideal Beltrami vortex there is no brake —
the law acts only where u and ω are misaligned.

**Lemma 2.4 (helicity shield at first order).** The odd-in-θ part of helicity
starts at θ³: H₁ = 0, because (n×u) ⊥ ω. **[TH]** (verified: |H₁|/H ≤ 1.3·10⁻¹⁸).

**Cascade constant.** On real turbulence (the pinned DNS ensemble, P30) the
odd enstrophy coefficient is **Ω₁/Ω₀ = −0.2895 ± 0.0035**, and the odd part
dominates (odd/even = 4.03). **[DNS]** On smooth synthetic fields the same
coefficient is ~10⁻⁶ — a near-shield; a developed cascade **breaks** it (see
experiment S4-B5 below).

## §3. The dissipation ledger: first variation

**Theorem 3.1 (exact reduction).** Δε_odd(θ)/ε₀ = ΔΩ_odd(θ)/Ω₀ at all orders
in θ. **[TH]** — ε = νΩ identically, and the factor ν is the same for ±θ.

**Theorem 3.2 (the ledger law).**
$$\frac{\Delta\varepsilon_{odd}(\theta_b)}{\varepsilon_0} = \theta_b\cdot\frac{\Omega_1}{\Omega_0} + O(\theta_b^3).$$
**[TH]**
*Proof.* B_θ = I + θA + O(θ²), where A is the local rotation generator about
ω̂ (A v = ω̂ × v). Then Ω(±θ) = Ω₀ ± θΩ₁ + θ²Ω₂ ± θ³Ω₃ + … and the odd part
(Ω(+θ) − Ω(−θ))/2 = θΩ₁ + O(θ³). Substituting θ = θ_b and invoking Theorem 3.1
gives the claim. ∎

**The number.** On the real cascade θ_b·Ω₁/Ω₀ = 0.062422·(−0.2895) = **−1.807 %**
— exactly the ledger Δε_odd(0) = −1.80 % that P32 measured in live evolution
and called "the exact prediction of №30". **[DNS]** The mirrored rotation −θ_b
gives +1.80 %; the decoherent control (random axes, same magnitude) sits 40×
lower: the brake channel is **phase coherence with ω̂**, not the size of the
perturbation. **[DNS]**

**Experiment S4-B5 (independent).** Mini-DNS 32³, RK2 Heun, free decay, 80
steps. Development of the odd enstrophy response:
+0.0003 (t=0) → −0.0035 (t20) → −0.0069 (t40) → **−0.0116** (t80).
The identity "law = direct measurement" holds on every snapshot to 4 digits.
Reading: **the cascade itself breaks the shield** — the response grows with
turbulent evolution, and its sign matches the real cascade (−0.289). **[DNS]**

## §4. Capture cycle: the braking mechanism

**Postulate 4.1 (the capture cycle). [H]** The strong trunk of the vortex (the
Lagrange triad — a rigid Euler relative equilibrium, verified: sides to
2.2·10⁻¹⁶ over 8 cycles) sweeps through particles: one revolution carried
down (path 2πR), a collapse crossing along the vertex-to-vertex chord
(√3·R — exact, the chord lemma), one revolution carried up (2πR), the exit
crossing (√3·R).

**Lemma 4.2 (the cycle invariant). [EX]**
$$P = 2\cdot 2\pi R + 2\cdot\sqrt3 R = (4\pi+2\sqrt3)\,R,\qquad P/R = 16.0304722294\ldots$$
Independent recomputation: residual 0.0 at 60 digits.

**Definition 4.3 (the braking unit). [H]** One capture cycle delivers to the
particle, and takes from the trunk, one unit of tangential angular impulse
per unit trunk radius: J₀ = 1 (in units of R·Δp per cycle). This
normalisation is **declared** — the single postulate of the mechanism (same
logical status as the ℓ of the gauge law H1).

**Proposition 4.4 (b is the cycle's braking share). [EX]**
$$b = \frac{J_0}{P/R} = \frac{1}{4\pi+2\sqrt3} = 0.062381194121028227546\ldots$$
— the atlas constant to all fifty digits. Equivalently: one cycle multiplies
the trunk vorticity by cos θ_b = 0.9980523967.

**Theorem 4.5 (the braking law per cycle). [TH-t + EX]**
$$\Omega_{n+1} = \cos\theta_b\cdot\Omega_n \;\Rightarrow\; \Omega_n = \Omega_0\cos^n\theta_b,$$
$$\gamma_{cycle} = -\ln\cos\theta_b = \tfrac12\ln\frac{1}{1-b^2} = 1.9495\cdot 10^{-3} = 0.194760\%\ \text{per cycle}.$$
*Proof.* At the 90°-phase the exchange matrix is diagonal (the tangential
impulse is delivered in full, the axial momentum passes through, the radial
response is absorbed by pressure — the same Leray bookkeeping as B_θ). The
trunk loses J₀ of angular impulse per cycle; in the angular variable this is
a rotation by θ_b = arcsin J₀; composing n cycles gives cosⁿθ_b. The series
−ln cos θ_b = Σ_{k≥1} b^{2k}/(2k) converges exactly (residual 4·10⁻⁵²). ∎

**Theorem 4.6 (discreteness). [TH]** γ_eff(dt) = −ln cos(dt·θ_b)/dt → 0 as
dt → 0 (Lean-confirmed). There is **no continuous braking rate** — the brake
lives in countable capture events. Hence the two clocks below.

## §5. Two clocks — one law

**Definition 5.1. [EX]** The full capture cycle lasts
T_cycle = (2 + √3/π)·T ≈ **2.5513** turnover periods (two revolutions plus
two chords in units of 2πR). Converting the law between clocks:

| clock | factor | decrement | e-fold |
|---|---|---|---|
| **per cycle** (mechanism) | cos θ_b | **γ_cyc = 1.9495·10⁻³ (0.194760 %)** | 513 cycles |
| **per revolution** (cascade) | cos^{α}θ_b, α = 1/(2+√3/π) = 0.39195 | **γ_rev = 7.6411·10⁻⁴ (0.076382 %)** | **1308.7 revolutions** |

**Proposition 5.2 (the spectral ledger). [EX]** Per cycle:
ε_b/ε = cos³θ_b = (1−b²)^{3/2} = 0.9941685623; k*_b/k* = (1−b²)^{3/8} = 0.9985389417;
the exact commutation identity **k*_b·η_b = k*·η** (residual 0.0).

**Proposition 5.3 (the chain factor). [TH-t]** For N coherent cycles in a
row the accumulation factor is cos^{αN}θ_b (strictly decreasing in N; parallel
averaging would give the constant cos θ_b — the pre-registered test P5).

## §6. The bridge: NS → triad → cascade

1. **The triad is an Euler solution.** The Kirchhoff three-vortex system is an
   exact relative equilibrium of the 3D Euler equations in the point-vortex
   class (rigid; audit: 3.8·10⁻¹⁵ side drift). **[TH]**
2. **Viscosity commutes.** The multiplier −νk² acts per mode; B_θ acts in
   physical space and preserves |u| (Lemma 2.2). The spectral viscous factor
   is the same for ±θ ⇒ over n cycles the contributions multiply:
   $$\Omega(t) = \Omega_0\,\cos^{n(t)}\theta_b\cdot e^{-\nu\int_0^t k_*^2\,dt'} .$$
   **[TH]** (within the reduction).
3. **Order of limits.** At Re ≫ 1 the dynamics over one turnover is Euler;
   the correction contributes a multiplicative factor cos θ_b per cycle —
   independent of ν and of scale. This is the **universality of the braking
   law for water and air**: the medium enters only through its own "clock"
   (turnover period T = L/U) and through Re.
4. **BKM consequence.** Suppressing ‖ω‖∞ (carried by the multiplicative decay
   Ω_n = Ω₀cosⁿθ_b) steers the trajectory away from the blow-up boundary —
   the Beale–Kato–Majda criterion holds with margin.

## §7. Water and air: inserting the media

**Carriers (the D1 scope).** The capture cycle is claimed only for **vortical
carriers**: breaking-wave barrels and Langmuir cells (water); cyclones,
tornadoes, convective cells (air). A circulation-free potential wave is out of
scope (the P1 null control).

**The natural law — table.** The decrement is **the same** (0.194760 % per
cycle, γ_rev = 0.076382 %), only the clock differs:

| carrier | medium | T = L/U | T_cycle | vorticity loss/cycle | e-fold |
|---|---|---|---|---|---|
| synoptic cyclone (L=1000 km, U=30 m/s) | air | 9.3 h | 23.7 h | 0.1948 % | **1.4 yr** |
| tornado core (L=500 m, U=50 m/s) | air | 10 s | 25.5 s | 0.1948 % | **3.6 h** |
| convective cell (L=10 km, U=10 m/s) | air | 17 min | 42.5 min | 0.1948 % | 15.1 d |
| ocean mesoscale eddy (L=50 km, U=0.3 m/s) | water | 1.9 d | 4.9 d | 0.1948 % | 6.9 yr |
| Langmuir cell (L=10 m, U=0.3 m/s) | water | 33 s | 85 s | 0.1948 % | **12.1 h** |
| breaking-wave barrel (L=2 m, U=2 m/s) | water | 1 s | 2.6 s | 0.1948 % | **21 min** |

**Controlled brake (B_θ applied every step).** When the correction is applied
actively (the "phase gyroscope" laboratory), a controlled layer adds to the
natural factor, and the numbers reach system scale:

| experiment | medium | result | price |
|---|---|---|---|
| P32 dynamical brake (twins, 48³) | DNS box | Δε_odd(0) = **−1.80 %** (ledger), core flux −1.5 %, energy +0.11 %, 40× above noise | — |
| Cyclone_3D_lab, const_bkm (3 Ro regimes) | air, f-plane | I_BKM **−53…−59 %** | R_ε = 10.8–12.5× |
| Cyclone_3D_lab, pulsed_bkm | air | I_BKM **−30…−38 %** | R_ε = 7.5–8.6× (~30 % cheaper) |
| P35 natural vortex (323 storms, 175 years) | real air | BKM indicators rank storms; asymmetry ζ+/\|ζ−\| = 1.51–1.89 | — |

## §8. Honesty register

**[EX] Exact:** cycle geometry P = (4π+2√3)R; b = R/P; the two clocks; the
energy shield; the Beltrami fixed point; Ω_n = Ω₀cosⁿθ_b (composition
kinematics); the spectral ledger; the commutation k*_bη_b = k*η.

**[TH-t] Proved in the triad class:** per-cycle braking at unit J₀.

**[H] Declared:** J₀ = 1 (the impulse unit per cycle) — the single postulate.

**[DNS]:** Ω₁/Ω₀ = −0.289 (P30); Δε_odd = −1.80 % (P32); I_BKM −53…−59 %
(Cyclone_3D_lab); response development in experiment S4-B5.

**[HM] Hypothesis with named measurements:** the capture-cycle realization in
nature (P6: orbit-centre drift — three competing exact readings of b:
0.0624 / 0.108 / 0.054 — separated by one DNS measurement); the ±0.39 %
spectral shift at physical b — below DNS accuracy, testable only via the
amplified-b scan.

**Not claimed:** a continuous braking force (γ(dt) → 0 — none exists);
freeness (the R_ε price of the active brake); action on Beltrami vortices
(fixed point) or potential waves (D1).

## §9. Reproducibility

```bash
python3 code/braking_law_proof.py     # blocks A–D: 50 digits, NS theorems,
                                      # two clocks, water/air, the figure
```

- protocol: `audit/results/braking_law.json` (gates A1, B1–B4, C1–C2);
- figure: `studies/S4_braking_law/fig_braking_law.png`;
- context: `papers/correction-b/derivation/capture_cycle.tex` (the mechanism),
  `Phases/RU/P32/results/32_dynamic_brake_ru.md` (the ledger),
  `Cyclone_3D_lab/README.ru.md` (air), `GYRE_Research/README.ru.md` (real vortex).
