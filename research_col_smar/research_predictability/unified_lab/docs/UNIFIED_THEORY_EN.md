# THE UNIFIED THEORY OF UNIFIED-LAB (triad_lab × methodforge)
### One master chain: triad breathing, the predictability spectrum, and reanalysis empirics
**Version:** 0.3.0-unified · modules: `triad_lab/` (laws, detection, chain, stack, sessions, empirical) + `forge/p7_methodforge.py` (GENA, 14 methods F01–F14) · **status:** L-gates 16 PASS / 0 FAIL / 1 SKIP; forge 16/16 PASS (full) — see `HISTORY.md` and the `sessions/` journal for the recorded numbers

---

## 0. What this document is

Two folders — `triad_lab` (triad kinematics: the unified breathing correction,
the vertical stack, the ML residual, session discipline) and `methodforge`
(the method forge: GENA, operations O1–O5, 14 methods, gates V43–V58) — are
merged into one. The merge is not a file concatenation: both theories now sit
in **one master chain** with a single observation-correction operator, and the
whole measurement layer is translated **from synthetic data to empirical data**
(real NCEP/NCAR R2 reanalysis fields, NOAA PSL).

The five GENA operations now apply to the merged chain as well:
* **O1 LIMIT** — the barrier dies as ε^(1/4) when ε→0 (F01); Π dies at both ends (F03);
* **O2 OFF-TEST** — zero breathing gives K→1 (L03); seeding above the barrier cuts the front by ×14.5 (V49); LR=1 collapses the Bayesian chain (V57);
* **O3 DENSIFY** — closed forms against quadrature at the 1e-16 class (L01, L02, V46);
* **O4 COUPLE** — triad×spectrum through the new bridge Φ (§3); CRPS×V* (F11); the budget theorem (F14);
* **O5 CONVEXIFY** — the same Jensen operator in two domains: the w-shift from snapshot noise (L08) and the CAPE drift (V54).

---

## 1. The master chain (the unified formula)

For a triad at pressure level p (850/500/250 hPa):

```
        w_eff(p) = w0(p) · K(p) · (1 + J(p))                    (I)   triad rotation
        w0(p)    = Γ_tot(p) / (2π a0(p)²)                              [TRX-13 E3]

        K(p)     = (1 − ea(p)²)^(−3/2) · (1 − eg(p)·ea(p)·cos ψ(p))    (II)  cycle breathing
                 [polyvortex lemma D + the triad_lab extension; kinematic]

        J(p)     = 3 (σ_a(p)/a0(p))²                                   (III) snapshot noise
                 = the 1-D case of ½ Tr(HΣ)                            [P7 M7/F10]

        k*(p)    = ξ* · ε(p)^(1/4) · ν^(−3/4),   ξ* = 0.5945025        (IV)  the Pao barrier
                 [P7 F01: barrier spectroscopy, 12×12 grid]

        Π(k, p)  = 3 k^(2/3) (k*(p)^(1/3) − k^(1/3)),  k ≤ k*          (V)   predictability spectrum
                 argmax Π = (8/27) k*,  max Π = (4/9) k*               [P7 M2/M3]

        Φ(p)     = Π(k_a(p), p) / Π_max(p) ∈ [0; 1],                   (VI)  THE BRIDGE (new, provisional)
                 k_a(p) = 2π / a(p) -- the triad's own scale

        κ        = max_p |d ln K / d ln p|                             (VII) stack smoothness [L19]
```

**Unification statement (III):** the Jensen shift in triad_lab (`J = 3(σ_a/a)²`,
gate L08) and the second-order drift in methodforge (`E[CAPE] − CAPE(x0) = ½Tr(HΣ)`,
gate V54) are **the same observation operator** in two domains. For
`w = Γ/(2πa²)` the Hessian is diagonal, `H_aa = 6Γ/(2πa⁴)`, and
`½Tr(HΣ) = 3(σ_a/a)²·w` — the two registrations passed independently, which is
itself the certificate of unity.

**Unification statement (VI):** the triad_lab README stated limitation 7:
"the snapshot → k* bridge is absent". The bridge now exists: ε is estimated
from the REAL field (zonal spectrum, §4), k* follows from ε (IV), the triad
gives its own wavenumber k_a, and Φ (VI) answers the question: *what fraction
of the maximum buyable predictability is delivered at the triad's own scale*.
Φ ∈ [0;1] by construction; Φ = 1 at k_a = argmax Π; Φ → 0 as k_a → 0 and as k_a → k*.

**Honest status:** (I)–(III) are measured on empirics (gates E02–E04);
(IV)–(V) are certified in the forge at the 1e-16 class (V45–V47) and applied to
the empirical ε; (VI) is a new hypothesis (provisional), computed for the first
time on real data (E06); (VII) is the L19 metric, now on measured breathing (E05).

---

## 2. The synthetic-to-empirical translation: the honesty table

| layer | before | now | gate |
|---|---|---|---|
| triad detection | Gaussian blobs (`synthetic_snapshot`) | **real NCEP/NCAR R2 vorticity** from u/v with spherical metrics | E02 |
| breathing (ea, eg, ψ) | declared / LSQ on a synthetic series (L18) | **measured from a real series of snapshots** (4×daily, autumn 2023) | E03 |
| chain w0·K·(1+J) | synthetic states | **a real triad**, σ_a from the residuals of the real series | E04 |
| stack K(p) | declared stack (L10/L19) | **real K(p) of three levels** + a permutation control | E05 |
| snapshot → k* bridge | absent (limitation 7) | **ε from the real spectrum → k* → Φ** | E06 |
| ML residual | synthetic with an injected residual (L11, marked SYNTHETIC) | **labels needed**: the IBTrACS v04 adapter is documented (`empirical.ibtracs_labels`); without labels the gate stays a wiring test | L11 |
| DNS (F04–F06) | Taylor–Green | stays a numerical experiment **by construction** (an instrument, not data) | V48–V50 |
| MERA/ANTIGRAD archives (F07–F14) | declared synthetic archives | stay declared instruments; the empirical path is GEFS reforecast v12 / real verifications (see §5) | V51–V58 |

The principle is the same as everywhere in the frame: **what cannot be
translated honestly does not pretend to be translated** — the remainder is
marked and carries a documented translation path.

---

## 3. The empirical layer: the instrument (declared before the run)

Source: **NCEP/NCAR Reanalysis-2** (NOAA PSL), levels 850/500/250 hPa,
a 2.5° grid, 4×daily snapshots, Europe 25–80°N / 30°W–75°E, window
2023-09-01 … 2023-12-31 (the active cyclogenesis season).
Files: `data/empirical/{uwnd,vwnd}_subset.nc` (~2 MB each; produced by
`python3 fetch_data.py` — monthly chunks, retries on drops, THREDDS rate limits).

The instrument (`triad_lab.empirical.INSTRUMENT`, committed BEFORE the run):

| parameter | value | meaning |
|---|---|---|
| vorticity | `ζ = (1/(R cos φ))∂v/∂λ − (1/R)∂u/∂φ + u·tan φ/R` | spherical metrics, exact on the native grid |
| local projection | tangent plane, 13×13 nodes, dx = 150 km (~1800 km) | bilinear interpolation of ζ; the patch must lie inside the subset (edge centres are honestly rejected) |
| E02 mode | `strongest_triad`: up to 8 centres by descending |ζ|, the first with a non-degenerate triad | "the strongest triad of the snapshot" |
| E03 mode | `advective`: the centre of each snapshot = the previous snapshot's triad centroid | tracking ONE system (the breathing) |
| detector | σ = 1.5 cells (~225 km), rel 0.15, min sep 2.5 cells | adapted to the 2.5° grid |
| spectrum | zonal 1-D spectra of u,v per latitude row; wavelength band [2500; 400] km | exact row metric: dx = R cos φ dλ |
| ε | `ε = ((P·k^(5/3))/C_K)^(3/2)`, C_K = 1.5, geometric mean over the band | a K41 estimator; at slope ≈ −3 it is an instrumental estimate |
| slope band | [−3.5; −1.6] | the "synoptic −3 → mesoscale −5/3" transition [Nastrom–Gage] |
| ν | 1.5e-5 m²/s (molecular) | the barrier (IV) sits at the Kolmogorov length |
| breathing period grid | 3…40 days, step 0.5; at least 20 detections of the system | the synoptic range |

The E-gate bands (final; declared and re-registered on principle BEFORE the
first recorded run; the full re-registration trail -- `HISTORY.md` items 4-5):
E01 |wind| <= 150 m/s; E02 triad-snapshot fraction >= 50%, deficit <= 0.9
(deformation is an observed fact), a in [300; 3000] km; E03 R2_sum >= 0.15,
|ea| <= 0.95, |eg*ea| <= 0.9 (the mathematical condition for K > 0 at any
phase); E04 status OK, |w_eff| in [0.01; 30] rad/day (the triad-pattern
rotation; the sign is the direction), K in [0.5; 2]; E05 kappa(128) <= 0.5
(the permutation control is an observation at three levels); E06 slope in
[-3.5; -1.6] (the "synoptic -3 -> mesoscale -5/3" transition per Nastrom-Gage),
eps in [1e-9; 1e-4] m2/s3, k_a < k* at all levels, Phi in (0; 1].

---

## 4. How to run

```bash
python3 fetch_data.py                     # 1) download the empirical subset (once)
python3 run_lab.py --self-test            # 2) L01..L19 + E01..E06, session recorded
python3 run_lab.py --self-test --no-empirical   # the same without data (E-gates SKIP)
python3 run_lab.py --session resume       # 3) where to continue the work
python3 run_lab.py --session diff         #    what changed between runs
python3 make_figures.py                   # 4) figures: tower + empirics (ζ-field, breathing, spectrum)
python3 forge/p7_methodforge.py --self-test --fast    # 5) the forge alone: V43..V58
```

The full method forge is also reachable through gate L13 (a fast V43–V58 run
inside the self-test); the full version (with the DNS layer) runs separately,
without `--fast`.

---

## 5. What stays synthetic and the translation path (honesty)

1. **The forge instruments (F07–F14, DNS F04–F06).** These are declared
   numerical instruments, not "data": their bands hold on fresh archives with
   declared seeds. Translating them to empirics means plugging real
   ensemble-forecast and verification archives: GEFS reforecast v12 (NCEI,
   GRIB2), ERA5 verification, real events (IBTrACS v04 cyclone tracks).
   The ML label adapter: `empirical.ibtracs_labels(csv_path, track_steps)` —
   returns None without the file (an honest refusal).
2. **Hypothesis G** (`ea = ε(C)`) stays a hypothesis — the empirics neither
   confirm nor refute it (there is no independent unit ℓ).
3. **K is kinematic** (lemma C): only the ea = 0 slice is dynamically checked
   (L06). The `measured` breathing from the real series (E03) is the first
   empirical test of the admissibility domain, not a dynamic verification.
4. **Φ (VI) is provisional**: the bridge is computed on real data for the first
   time (E06); comparing Φ across levels and seasons is the next step.
5. **Molecular ν in (IV).** For synoptic scales the barrier with molecular
   viscosity sits at the Kolmogorov length (η ~ mm) — a physically honest
   position, but "effective viscosity" for convective scales remains an open
   hypothesis (limitation 7 in its new reading: k* is now measurable,
   the choice of ν is the hypothesis).

---

## 6. Sessions: the research continues without losing progress

The triad_lab discipline is preserved fully: every `--self-test` appends one
JSON line to `sessions/sessions.jsonl` (append-only) and refreshes
`LATEST.json`; `--session diff` shows status and band changes, `--session
resume` shows where to continue. The sha256 digest makes a run deterministic.
The first unified session: see `HISTORY.md`, entry "The merge".

---

## 7. References

1–14. The full list — `forge/methodforge_theory_EN.md` §9 (Lorenz 1969; Leith–Kraichnan 1972;
Murphy 1973/1977; Richardson 2000; Talagrand–Vautard 1997; Hersbach 2000; Buizza et al. 2016;
Fortin et al. 2014; Sulakvelidze 1966; Isaev TRX-13 v2.0.0; Isaev P6 1.0.0-pred).

15. Kanamitsu M. et al. NCEP–DOE AMIP-II Reanalysis (R-2) // Bull. Amer. Meteor. Soc. 2002. V. 83. P. 1631–1643. (the source of the empirical fields)
16. Pao Y.-H. Structure of turbulent velocity and scalar fields at large wavenumber numbers // Phys. Fluids. 1965. V. 8. P. 1063–1075. (the barrier spectrum family)
17. Nastrom G. D., Gage K. S. A climatology of atmospheric wavenumber spectra of wind and temperature observed by commercial aircraft // J. Atmos. Sci. 1985. V. 42. P. 950–960. (the slope-band justification: −3 synoptic → −5/3 mesoscale)

*The merge in the KASKAD-LAB style: one master chain, one correction operator,
six empirical gates, bands declared before the run, a quoted registration history.*
