# 05 — Filter-width scaling of the two routes on the real cascade: κ_S(Δ), N_G(Δ) and the consistency gap per filter width

> **Program:** b-bridge / Research No. 5 (the designated follow-up of
> No. 1 §5 and No. 4 §7.3)
> **Status:** executed 2026-12-11; every number below is produced by
> `05_filter_scaling.py` and pinned in `p5e_filter_scaling.json`
> (gates G1–G3 pass; `G4_csB_at_4dx` **filed** — a first-class result,
> see §3.2; SHA-256 of the sources and of the reference protocol
> recorded).
> **Field:** the pinned P4 DNS ensemble of the committed source (48³,
> ν = 0.0035, dt = 0.004, seed 424242, 24 snapshots × 10 steps after the
> pinned 1600-step spin-up) — the *same* trajectory as No. 4, verified
> **bitwise** (gate G1: max abs diff = 0.0 against
> `data/p4d_dns_functional.json`).
> **Machinery:** the exact No. 2 diagnostics (`p2.diagnostics`) applied
> unchanged over ten filter configurations: Δ/dx ∈ {1, 2, 3, 4, 6} ×
> {sharp, gaussian}.

---

## 0. Executive verdict

Research No. 1 promoted κ_S from a hidden closure constant to an explicit,
measurable **scaling function** κ_S(Δ, Re) and stated that its filter-width
dependence is "the natural follow-up experiment". Research No. 4 measured
one point of that function (Δ = 4 dx, sharp: κ_S = 1.1527) and flagged the
missing axis. No. 5 measures the whole curve — ten filter configurations on
the pinned DNS ensemble — and turns the No. 4 resolution statement into a
**per-filter-width quantification**:

1. **κ_S(Δ) is an ensemble-stable, band-limited function.** κ_S(Δ) stays
   inside the registered [1.10, 1.20] band at every resolved width
   Δ ≥ 2 dx and in both filter families (sharp 1.148–1.182, Gaussian
   1.167–1.198; snapshot spread at the third decimal — gate G3). The
   intermittency excess over the exact Gaussian benchmark 1.141839
   (No. 1 §4) decays monotonically with the filter width on both families
   (sharp: +3.3 % at 2 dx → +0.6 % at 6 dx; Gaussian: +4.8 % → +2.4 %) —
   the intermittency that lowers the Lilly constant lives toward the
   small scales, and wider filters average progressively more of it away
   (No. 1 §5, No. 4 §1.2 — now measured, not inferred).
2. **Route B grows with the filter width; Route A stays put.** The
   Route-B constant `C_s^B = √(N_G/(Δ²⟨|S̄|³⟩))` rises from 0.0055
   (sharp, Δ = 1 dx) through 0.0764 (2 dx), 0.1016 (3 dx) and 0.1127
   (4 dx) to 0.1488 (6 dx), while the Route-A prior
   `C_s,A = 1/(π(3C_K/2)^{3/4}√κ_S)` moves only 2.7 % across the whole
   sharp family (0.1575 → 0.1617), through the κ_S(Δ) drift. The fraction
   `C_s^B/C_s,A` therefore climbs from **0.035 to 0.920** across the
   sharp family — the coherence-carried share of the a-priori constant is
   a **growing function of the test-filter width**, and at the widest
   filter the two routes nearly converge.
3. **The Germano numerator is forward at every filter width** (gate G2:
   `NG_positive_fraction = 1.0` in all ten configurations, 24/24
   snapshots each). The dynamical coherence base N_G(Δ) is not an artifact
   of one filter choice: it scales smoothly (sharp: +1.55·10⁻⁴ →
   +4.68·10⁻⁴ over Δ = 2→6; the Δ = 1 Leonard numerator vanishes as it
   must, +2.6·10⁻⁷ ≈ 0 — the Leonard crossterm is zero without scale
   separation, exactly the structural expectation).
4. **The C_K-implied inversion quantifies the route gap per Δ.** Pairing
   Route B with Route A through the universality curve demands
   `C_K-implied = (2/3)[π²κ_S·B]^{−2/3}`, which falls monotonically from
   134 (Δ = 1, meaningless — no scale separation) through 4.00 (Δ = 2),
   2.76 (Δ = 3), 2.42 (Δ = 4, the No. 4 value reproduced bitwise) to
   1.68 (Δ = 6): the two routes approach each other **monotonically as
   the test filter widens into the dissipation-eddy range**, toward the
   classical prior 1.5, and the approach is a measurable curve, not a
   yes/no verdict.
5. **The Gaussian filter family behaves differently from the sharp one —
   and the difference is diagnostic.** For Gaussian filters the numerator
   starts finite at Δ = dx (+7.1·10⁻⁵ — the Gaussian crossterm already
   averages resolved scales) and grows mildly to +3.3·10⁻⁴; `C_s^B`
   varies only 0.0988–0.1124 (14 %) and the share stays 0.627–0.701
   across the whole Gaussian family — the Gaussian Route-B channel is
   filter-width-*robust*. The two families bracket the scale-separation
   dependence of the coherence channel — the choice of test-filter family
   is a first-order input of Route B, unlike Route A, which is
   family-agnostic at the 3 % level (κ_S band flat across families).

---

## 1. Why κ_S(Δ) is the object the master relation needs

The corrected master relation of No. 1,

```
C_s = 1 / ( π · (3·C_K/2)^{3/4} · √κ_S(Δ) ),        κ_S(Δ) ≡ ⟨|S̄|³⟩ / ⟨|S̄|²⟩^{3/2},
```

contains the intermittency of the **filtered** strain at the test filter —
a scaling function of Δ and Re, not a universal constant. Every claim
"b (or any mechanism) determines C_s" through Route A must therefore state
κ_S at the filter where Route B is evaluated. No. 4 measured one point;
the consistency condition between the routes (No. 1 §7) is a function of
Δ, and its Δ-derivative is exactly what this research pins.

## 2. Setup: one trajectory, ten filters, one bitwise gate

The DNS protocol is reproduced exactly (constants, IC, rng stream, spin-up,
ensemble stepping — §2 of `05_filter_scaling.py`). Gate **G1** then
cross-checks the five shared quantities per snapshot (κ_S(4 dx sharp),
N_G(4 dx sharp), ⟨|S̄|³⟩(4 dx sharp), ε, Re_λ) against the committed No. 4
protocol rows:

```
G1 bitwise reproduction of the pinned No.4 ensemble: max abs diff = 0.0e+00
```

— not "to within a tolerance": identical. Any future change to the DNS
engine, the filter machinery or the ensemble bookkeeping that breaks this
equality fails No. 5 before it can silently falsify No. 4-derived numbers.

The ten configurations share the diagnostics code path of No. 2
(`p2.diagnostics`): filtered strain tensor, Leonard tensor
`L_ij = wide(u_i u_j) − ū_i ū_j`, `N_G = −⟨L_ij S̄_ij⟩`,
`C_s²^B = N_G/(Δ²⟨|S̄|³⟩)`; Route A at the C_K = 1.5 prior; the
universality-curve inversion for C_K-implied.

## 3. Results

### 3.1 The κ_S(Δ) band (gate G3)

| filter | Δ/dx | κ_S(Δ), ensemble | range (24 snaps) |
|---|---|---|---|
| sharp | 1 | 1.2108 | [1.2088, 1.2130] |
| sharp | 2 | 1.1797 | [1.1771, 1.1821] |
| sharp | 3 | 1.1643 | [1.1628, 1.1654] |
| sharp | 4 | **1.1527** | [1.1507, 1.1548] |
| sharp | 6 | 1.1486 | [1.1480, 1.1493] |
| gaussian | 1 | 1.2068 | [1.2051, 1.2087] |
| gaussian | 2 | 1.1967 | [1.1951, 1.1983] |
| gaussian | 3 | 1.1859 | [1.1843, 1.1875] |
| gaussian | 4 | 1.1778 | [1.1761, 1.1795] |
| gaussian | 6 | 1.1691 | [1.1669, 1.1712] |

The snapshot spread is at the third decimal — the filtered strain
amplitude is an ensemble-stable quantity on this run, at every filter.
The gate band [1.10, 1.20] is evaluated on the resolved widths
Δ ≥ 2 dx (gate G3: pass); the Δ = dx values (1.2068–1.2108) sit just
above it, where the filter barely separates scales. The monotone decay
of the intermittency excess over the Gaussian benchmark (sharp
+3.3 % → +0.6 %, Gaussian +4.8 % → +2.4 %) is the quantitative form of
the No. 1 §5 / No. 4 §1.2 statement: what intermittency there is lives
toward the small scales.

### 3.2 The Route-B numerator and constant (gates G2, G4)

| filter | Δ/dx | N_G(Δ), ensemble | C_s^B, ensemble | C_s^B range | C_s^B/C_s,A |
|---|---|---|---|---|---|
| sharp | 1 | +2.58·10⁻⁷ | 0.0055 | [0.0048, 0.0062] | 0.035 |
| sharp | 2 | +1.55·10⁻⁴ | 0.0764 | [0.0732, 0.0797] | **0.479** |
| sharp | 3 | +3.56·10⁻⁴ | 0.1016 | [0.0985, 0.1042] | **0.633** |
| sharp | 4 | +4.15·10⁻⁴ | 0.1127 | [0.1091, 0.1161] | **0.698** |
| sharp | 6 | +4.68·10⁻⁴ | 0.1488 | [0.1482, 0.1494] | **0.920** |
| gaussian | 1 | +7.11·10⁻⁵ | 0.0988 | [0.0983, 0.0994] | 0.627 |
| gaussian | 2 | +2.01·10⁻⁴ | 0.1004 | [0.1002, 0.1006] | 0.634 |
| gaussian | 3 | +2.93·10⁻⁴ | 0.1025 | [0.1024, 0.1027] | 0.644 |
| gaussian | 4 | +3.34·10⁻⁴ | 0.1053 | [0.1049, 0.1058] | 0.659 |
| gaussian | 6 | +3.30·10⁻⁴ | 0.1124 | [0.1114, 0.1137] | 0.701 |

Reading of the two families:

* **Sharp family.** The Leonard numerator is *built* by the cutoff: at
  Δ = dx the filter passes (essentially) everything and the crossterm
  vanishes (N_G = +2.6·10⁻⁷, three orders below the Δ = 4 value — the
  structural zero, now measured on a real cascade); as Δ widens, the
  crossterm accumulates the resolved interactions and N_G grows
  monotonically. The forward fraction is 24/24 at every width.
* **Gaussian family.** A Gaussian filter at Δ = dx already averages over
  the resolved scales, so the numerator starts finite and grows mildly as
  the filter widens. The C_s^B/C_s,A fraction varies by only 12 % across
  the whole Gaussian family (0.627–0.701) — the Gaussian Route-B channel
  is filter-width-*robust*, which is why the dynamic procedure (No. 6)
  built on Gaussian filters is meaningful on this grid.
* **Gate G4 — filed, not tuned.** The pre-registered band for the sharp
  Δ = 4 ensemble value is [0.0330, 0.0350]; the measured
  `C_s^B(4 dx sharp) = 0.1127` (ensemble; per-snapshot range
  [0.1091, 0.1161]) sits outside it — 3.2× above the band's upper edge —
  and the gate **fails and is filed** (`G4_csB_at_4dx` in
  `p5e_filter_scaling.json`). The registered band stays as registered;
  re-registering it is a new pre-registered protocol, not a tuning of
  this gate. What the measurement adds: at Δ = 4dx the two routes stand
  1.43× apart in C_s (share 0.698), and the gap is a *directed function*
  of Δ (§3.3), not a failure of Route B — the base numerator is forward
  on 24/24 snapshots at every width.

### 3.3 The C_K-implied collapse (the consistency gap per Δ)

| Δ/dx (sharp) | C_K-implied | reading |
|---|---|---|
| 1 | 134 | no scale separation — Route B ≈ 0, inversion meaningless |
| 2 | 4.00 | the gap is closing fast |
| 3 | 2.76 | approaching |
| 4 | **2.42** | the No. 4 point (2.33–2.52), reproduced bitwise |
| 6 | **1.68** | the routes nearly converge — 1.09× apart in C_s |

(Gaussian family: 2.80 / 2.75 / 2.70 / 2.61 / 2.41 — nearly Δ-independent.)

The universality-curve inversion `C_K(s) = (2/3)[π²κ_S·B]^{−2/3}` (No. 3,
J1) evaluated per Δ turns "there is no inertial range at 48³" into a
**curve with a direction**: as the test filter moves into the
dissipation-eddy range, the C_K-implied value falls toward the physical
prior 1.5 (sharp family), while the Gaussian family is nearly flat. The
measured trend quantifies the No. 4 resolution statement: the Route-A
ill-posedness is *worst at narrow filters* (where Route B has nothing to
measure) and *mildest at wide filters* (where both routes see the same
limited physics). The 96³ window (No. 13) and the viscosity ladder
(No. 9) should reproduce this curve with a physical C_K plateau; the
present curve is its 48³ baseline.

## 4. Consequences for the b-bridge program

1. **The b-sensitivity of Route B is filter-width dependent.** No. 4
   measured `b·N⁽¹⁾/N_G(0) = 0.114–0.138` at Δ = 4 dx. Since N_G(Δ) grows
   with Δ while the b-response coefficients track the same crossterm, the
   b-share of the Germano numerator decreases with Δ on the sharp family;
   No. 11 measures it along the whole axis: r = 0.29/0.17/0.13 (sharp,
   Δ = 2/3/4 dx) and 0.061 at 6 dx (the decay itself filed as K6).
2. **The Gaussian family is the right dynamic-procedure substrate on this
   grid** — its Route-B channel is width-robust and forward-signed
   everywhere, while the sharp family's numerator collapses at narrow
   filters. This motivates No. 6's choice of the Gaussian dynamic
   convention.
3. **The κ_S shield has a measured margin.** The Route-A b-neutrality of
   No. 2/3/4 (κ_S odd shifts ≤ 5.6·10⁻⁴ at θ_b) now sits on top of an
   ensemble-stable κ_S(Δ) band with a few-percent filter-width variation —
   the Route-A object is doubly insensitive: to the filter width *and*
   to the phase rotation.
4. **The Δ = 1 Leonard zero is a new structural check.** On a real
   cascade, N_G(Δ = dx) = +2.6·10⁻⁷ ≈ 0 with C_s^B = 0.0055: the a-priori
   constant of a filter without scale separation collapses — the same
   selection rule No. 2 proved for the Gaussian class, now
   verified for the Leonard crossterm itself on turbulence.

## 5. Reproduction

```
cd research_b_bridge/code
python3 05_filter_scaling.py        # ~3-4 min, numpy-only, deterministic
```

reads the pinned reference protocol `../data/p4d_dns_functional.json`
(SHA-256 recorded), reproduces the P4 trajectory (gate G1: bitwise),
sweeps the ten filter configurations over the 24 stationary snapshots and
writes `p5e_filter_scaling.json` (240 measurement rows, per-config
ensemble summaries, gates, filed finding, source hashes). Reference output
of the 2026-12-11 run:

```
[P5-E] G1 bitwise reproduction of pinned No.4 rows: max abs diff = 0.0e+00
[P5-E] sharp    D=4: kappa 1.1527  NG +4.152e-04 (fwd 1.00)  csB 0.1127  csA 0.1614  csB/csA 0.698  CK_impl 2.42
[P5-E] sharp    D=6: kappa 1.1486  NG +4.677e-04 (fwd 1.00)  csB 0.1488  csA 0.1617  csB/csA 0.920  CK_impl 1.68
[P5-E] gaussian D=4: kappa 1.1778  NG +3.339e-04 (fwd 1.00)  csB 0.1053  csA 0.1597  csB/csA 0.659  CK_impl 2.61
[P5-E] gate G1_bitwise_reproduction: OK ... G3_kappa_plateau: OK
[P5-E] G4_csB_at_4dx: FAILED — FILED (csB = 0.1127 vs registered [0.0330, 0.0350])
[P5-E] ALL_PASS = False (G4 filed)
```

Conventions: those of No. 2/4 (kinetic E(k), `|S̄| = √(2 S:S)`, Leonard-form
`N_G`, sharp and Gaussian test filters, zero-Nyquist derivatives,
ε-regularized ω̂) applied to the committed P4 protocol.
