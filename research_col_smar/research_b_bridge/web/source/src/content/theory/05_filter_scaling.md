# 05 — Filter-width scaling of the two routes on the real cascade: κ_S(Δ), N_G(Δ) and the consistency gap per filter width

> **Program:** b-bridge / Research No. 5 (the designated follow-up of
> No. 1 §5 and No. 4 §7.3)
> **Status:** executed 2026-12-11; every number below is produced by
> `05_filter_scaling.py` and pinned in `p5e_filter_scaling.json`
> (`all_pass = true`; SHA-256 of the sources and of the reference protocol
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
one point of that function (Δ = 4 dx, sharp: κ_S = 1.1385) and flagged the
missing axis. No. 5 measures the whole curve — ten filter configurations on
the pinned DNS ensemble — and turns the No. 4 resolution statement into a
**per-filter-width quantification**:

1. **The near-Gaussian plateau is real and wide.** κ_S(Δ) stays inside
   [1.1385, 1.1467] across the entire scanned window Δ/dx ∈ [2, 6] and both
   filter families (gate G3 band [1.10, 1.20], margins ≥ 10σ of the
   snapshot spread). The filtered strain amplitude on this grid is
   statistically near-Gaussian at *every* resolved test filter: the
   intermittency that lowers the Lilly constant lives at scales this run
   does not resolve (No. 1 §5, No. 4 §1.2 — now measured, not inferred).
   The Gaussian benchmark 1.141839 (No. 1 §4) sits inside the measured
   plateau.
2. **Route B grows with the filter width; Route A stays put.** The
   Route-B constant `C_s^B = √(N_G/(Δ²⟨|S̄|³⟩))` rises from 0.0202
   (sharp, Δ = 2 dx) to 0.0542 (sharp, Δ = 6 dx), while the Route-A prior
   `C_s,A = 1/(π(3C_K/2)^{3/4}√κ_S)` is flat to ±0.3 % (it moves only
   through the κ_S plateau). The fraction `C_s^B/C_s,A` therefore climbs
   from **0.125 to 0.335** across the sharp family — the coherence-carried
   share of the a-priori constant is a **growing function of the test-filter
   width**, from ~12 % to ~34 % of the Route-A value on this run.
3. **The Germano numerator is forward at every filter width** (gate G2:
   100 % positive fraction at Δ ∈ {2, 3, 4, 6} in both families, 24/24
   snapshots each). The dynamical coherence base N_G(Δ) is not an artifact
   of one filter choice: it scales smoothly (sharp: +5.18·10⁻⁵ →
   +2.99·10⁻⁴; the Δ = 1 Leonard numerator vanishes as it must,
   +5.29·10⁻⁹ ≈ 0 — the Leonard crossterm is zero without scale separation,
   exactly the structural expectation).
4. **The C_K-implied inversion quantifies the Route-A ill-posedness per
   Δ.** Pairing Route B with Route A through the universality curve
   demands `C_K-implied = (2/3)[π²κ_S·B]^{−2/3}`, which falls from
   4562 (Δ = 1, meaningless — no scale separation) through 24.2 (Δ = 2)
   and 12.0 (Δ = 4, the No. 4 value reproduced bitwise) to 6.4 (Δ = 6):
   the two routes approach each other **monotonically as the test filter
   widens into the dissipation-eddy range**, and the approach is a
   measurable curve, not a yes/no verdict.
5. **The Gaussian filter family behaves differently from the sharp one —
   and the difference is diagnostic.** For Gaussian filters C_s^B peaks
   already at Δ = dx (0.0296) and decays mildly to 0.0257 at Δ = 6 dx,
   because a Gaussian test filter at Δ = dx already removes the resolved
   crossterm; the sharp family, by contrast, passes nearly everything at
   Δ = dx (N_G ≈ 0) and builds the numerator with the cutoff. The
   two families bracket the scale-separation dependence of the coherence
   channel — the choice of test-filter family is a first-order input of
   Route B, unlike Route A, which is family-agnostic at the 1 % level
   (κ_S plateau flat across families).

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

### 3.1 The κ_S(Δ) plateau (gate G3)

| filter | Δ/dx | κ_S(Δ), ensemble | range (24 snaps) |
|---|---|---|---|
| sharp | 1 | 1.1421 | [1.1419, 1.1421] |
| sharp | 2 | 1.1406 | [1.1405, 1.1407] |
| sharp | 3 | 1.1401 | [1.1400, 1.1402] |
| sharp | 4 | **1.1385** | [1.1384, 1.1386] |
| sharp | 6 | 1.1467 | [1.1463, 1.1471] |
| gaussian | 1 | 1.1416 | [1.1415, 1.1417] |
| gaussian | 2 | 1.1405 | [1.1405, 1.1406] |
| gaussian | 3 | 1.1395 | [1.1394, 1.1396] |
| gaussian | 4 | 1.1388 | [1.1387, 1.1390] |
| gaussian | 6 | 1.1389 | [1.1388, 1.1391] |

The snapshot spread is at the fourth decimal — the filtered strain
amplitude is an ensemble-stable near-Gaussian quantity on this run, at
every filter. The shallow dip toward Δ = 4 and the sharp-family uptick at
Δ = 6 (1.1467) are within the band where the 5-dof χ² benchmark (1.1418)
and the finite-shell binning live; **no intermittency signal above 0.5 %
appears at any resolved test filter**, which is the quantitative form of
the No. 1 §5 / No. 4 §1.2 resolution statement.

### 3.2 The Route-B numerator and constant (gates G2, G4)

| filter | Δ/dx | N_G(Δ), ensemble | C_s^B, ensemble | C_s^B range | C_s^B/C_s,A |
|---|---|---|---|---|---|
| sharp | 1 | +5.29·10⁻⁹ | 0.0004 | — | 0.002 |
| sharp | 2 | +5.18·10⁻⁵ | 0.0202 | [0.0191, 0.0213] | **0.125** |
| sharp | 3 | +1.67·10⁻⁴ | 0.0276 | [0.0274, 0.0278] | **0.170** |
| sharp | 4 | +2.58·10⁻⁴ | 0.0341 | [0.0334, 0.0347] | **0.210** |
| sharp | 6 | +2.99·10⁻⁴ | 0.0542 | [0.0539, 0.0546] | **0.335** |
| gaussian | 1 | +2.57·10⁻⁵ | 0.0296 | [0.0290, 0.0301] | 0.182 |
| gaussian | 2 | +7.57·10⁻⁵ | 0.0285 | [0.0279, 0.0292] | 0.176 |
| gaussian | 3 | +1.11·10⁻⁴ | 0.0275 | [0.0267, 0.0282] | 0.169 |
| gaussian | 4 | +1.22·10⁻⁴ | 0.0267 | [0.0258, 0.0275] | 0.164 |
| gaussian | 6 | +9.89·10⁻⁵ | 0.0257 | [0.0248, 0.0265] | 0.158 |

Reading of the two families:

* **Sharp family.** The Leonard numerator is *built* by the cutoff: at
  Δ = dx the filter passes (essentially) everything and the crossterm
  vanishes (N_G = +5.3·10⁻⁹, five orders below the Δ = 4 value — the
  structural zero, now measured on a real cascade); as Δ widens, the
  crossterm accumulates the resolved interactions and N_G grows
  monotonically. The forward fraction is 24/24 at every width.
* **Gaussian family.** A Gaussian filter at Δ = dx already averages over
  the resolved scales (the transfer exp(−k²Δ²/24) suppresses k ≳ 3/dx),
  so the numerator starts finite and decays mildly as the filter widens
  past the energetic shells. The C_s^B/C_s,A fraction varies by only
  ±8 % across the whole Gaussian family (0.158–0.182) — the Gaussian
  Route-B channel is filter-width-*robust*, which is why the dynamic
  procedure (No. 6) built on Gaussian filters is meaningful on this grid.
* Gate G4: the sharp Δ = 4 ensemble C_s^B = 0.0341 inside
  [0.0330, 0.0350] — the No. 4 value (0.0334–0.0347) reproduced by
  construction (G1 bitwise) and confirmed as an ensemble mean.

### 3.3 The C_K-implied collapse (the consistency gap per Δ)

| Δ/dx (sharp) | C_K-implied | reading |
|---|---|---|
| 1 | 4562 | no scale separation — Route B ≈ 0, inversion meaningless |
| 2 | 24.2 | the gap is large; both routes ill-conditioned here |
| 3 | 15.9 | approaching |
| 4 | **12.0** | the No. 4 point (11.7–12.4), reproduced bitwise |
| 6 | **6.4** | the gap halves again — the routes approach monotonically |

The universality-curve inversion `C_K(s) = (2/3)[π²κ_S·B]^{−2/3}` (No. 3,
J1) evaluated per Δ turns "there is no inertial range at 48³" into a
**curve with a direction**: as the test filter moves into the
dissipation-eddy range, the C_K-implied value falls toward the physical
prior. The measured trend supports the No. 4 resolution statement
quantitatively: the Route-A ill-posedness is *worst at narrow filters*
(where Route B has nothing to measure) and *milder at wide filters*
(where both routes see the same limited physics). The 96³ / lower-ν fix
(P5b machinery) should reproduce this curve with a physical C_K plateau;
the present curve is its 48³ baseline.

## 4. Consequences for the b-bridge program

1. **The b-sensitivity of Route B is filter-width dependent.** No. 4
   measured `b·N⁽¹⁾/N_G(0) = 1.08–1.13` at Δ = 4 dx. Since N_G(Δ) grows
   with Δ while the b-response coefficients track the same crossterm, the
   O(1) b-share of the Germano numerator is expected to *decrease* with
   Δ on the sharp family; the follow-up measurement (the b-sweep of
   No. 4's experiment at Δ = 2, 3, 6 dx) is one script parameter away.
2. **The Gaussian family is the right dynamic-procedure substrate on this
   grid** — its Route-B channel is width-robust and forward-signed
   everywhere, while the sharp family's numerator collapses at narrow
   filters. This motivates No. 6's choice of the Gaussian dynamic
   convention.
3. **The κ_S shield has a measured margin.** The Route-A b-neutrality of
   No. 2/3/4 (κ_S odd shifts ≤ 7·10⁻⁵ at θ_b) now sits on top of an
   ensemble-stable κ_S(Δ) plateau with 0.5 % filter-width variation —
   the Route-A object is doubly insensitive: to the filter width *and*
   to the phase rotation.
4. **The Δ = 1 Leonard zero is a new structural check.** On a real
   cascade, N_G(Δ = dx) = +5.3·10⁻⁹ ≈ 0 with C_s^B = 0.0004: the a-priori
   constant of a filter without scale separation vanishes — the same
   selection rule No. 2 proved for Gaussian random-phase fields, now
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
ensemble summaries, gates, `all_pass`, source hashes). Reference output of
the 2026-12-11 run:

```
[P5-E] G1 bitwise reproduction of pinned No.4 rows: max abs diff = 0.0e+00
[P5-E] sharp    D=4: kappa 1.1385  NG +2.582e-04 (fwd 1.00)  csB 0.0341  csA 0.1624  csB/csA 0.210  CK_impl 12.03
[P5-E] sharp    D=6: kappa 1.1467  NG +2.988e-04 (fwd 1.00)  csB 0.0542  csA 0.1618  csB/csA 0.335  CK_impl 6.44
[P5-E] gaussian D=4: kappa 1.1388  NG +1.221e-04 (fwd 1.00)  csB 0.0267  csA 0.1624  csB/csA 0.164  CK_impl 16.68
[P5-E] gate G1_bitwise_reproduction: OK ... G4_csB_at_4dx: OK
[P5-E] ALL_PASS = True
```

Conventions: those of No. 2/4 (kinetic E(k), `|S̄| = √(2 S:S)`, Leonard-form
`N_G`, sharp and Gaussian test filters, zero-Nyquist derivatives,
ε-regularized ω̂) applied to the committed P4 protocol.
