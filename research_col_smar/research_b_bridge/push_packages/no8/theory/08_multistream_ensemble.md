# 08 — The between-run ensemble of the P4 protocol: the forcing-stream axis, population statistics of the forward base and the b-shift

> **Program:** b-bridge / Research No. 8 (the designated No. 8 of
> docs/ROADMAP.md R2 — executed)
> **Status:** executed 2026-12-11; every number below is produced by
> `08_multistream_ensemble.py` and pinned in `data/p8h_multistream.json`
> (`all_pass = true`; SHA-256 of the sources and of the reference protocol
> recorded). Figure: `assets/{,ru/}fig10_multistream.{png,svg}`.
> **Design:** four independent streams of the committed P4 protocol —
> identical engine, grid, IC construction and ensemble bookkeeping,
> differing only in the rng seed: {424242 (the canonical run), 424243,
> 424244, 424245} × (1600-step spin-up + 24 snapshots × 10 steps).
> **Machinery:** the exact No. 4 diagnostics per snapshot, plus the shell
> spectrum and the band C_K fit.
> *(Русская версия: `theory/ru/08_multistream_ensemble.md`)*

---

## 0. Executive verdict

Every DNS-based number of Research No. 4–6 inherited ONE forcing
realization. No. 8 turns the DNS-side quantities into population
statistics over four streams (96 snapshots):

1. **The canonical trajectory is bitwise-embedded in the ensemble**
   (gate S1: stream 424242 vs the pinned №4 rows — max abs diff = 0.0).
   The between-run machinery changed nothing about the canonical run; all
   №4-derived numbers remain exactly valid.
2. **The forward base is a population property: `N_G(0) > 0` on 96/96
   snapshots across all four streams** (gate S2 ≥ 0.95, measured 1.000).
   The №4 claim (24/24 forward) upgrades from a run property to a
   protocol-class property.
3. **The base magnitude is stream-dependent: `N_G(0)` = +2.58 / +2.98 /
   +1.30 / +0.50 ·10⁻⁴** (streams in seed order) — pooled
   **+1.84·10⁻⁴ ± 1.0·10⁻⁴**. The forcing realization is a first-order
   input of the coherent base: the stream spread (±55 % of the mean) is
   much wider than the within-stream snapshot spread (±4 %).
4. **The b-shift ratio `b·N⁽¹⁾/N_G(0)` is correspondingly
   stream-dependent: 1.10 / 0.92 / 2.05 / 5.13** — pooled
   **2.30 ± 1.70**. The №4 headline (1.08–1.13) is the canonical stream's
   value; the O(1)-or-larger character of the coherence channel holds
   everywhere (minimum 0.92), but its exact size is not a universal
   constant — it inherits the base's stream scatter.
5. **The protocol-level balance is stream-robust** (gates S3/S4): per-stream
   ensemble ε within ±4.3 % of the canonical stream (5.46–5.70·10⁻³) and
   Re_λ within ±9 % (152.6–167.6) — the forcing/dissipation balance is a
   protocol property even though the coherent base is not.

---

## 1. Per-stream results

| stream | ε (ens) | Re_λ | N_G(0) (ens) | forward | b·N⁽¹⁾/N_G(0) | C_K fit | slope |
|---|---|---|---|---|---|---|---|
| 424242 (canonical) | 5.7035·10⁻³ | 167.6 | +2.5823·10⁻⁴ | 24/24 | **1.102** | 3.300 | −3.35 |
| 424243 | 5.6097·10⁻³ | 157.6 | +2.9762·10⁻⁴ | 24/24 | **0.919** | 3.324 | −3.34 |
| 424244 | 5.6854·10⁻³ | 152.6 | +1.3031·10⁻⁴ | 24/24 | **2.049** | 3.303 | −3.42 |
| 424245 | 5.4598·10⁻³ | 156.4 | +5.0105·10⁻⁵ | 24/24 | **5.128** | 3.290 | −3.42 |
| **pooled** | — | — | **+1.8407·10⁻⁴ ± 1.0·10⁻⁴** | **96/96** | **2.30 ± 1.70** | — | — |

Reading of the table:

* The canonical stream is the *most* turbulent-looking one (highest
  Re_λ); its №4 numbers are not an outlier of the protocol — every stream
  sits within the gates S3/S4 — but they are not the population mean
  either.
* The stream-ordering of `N_G(0)` correlates with nothing mechanical we
  measured here (ε is flat across streams) — the coherent base is
  sensitive to the large-scale forcing configuration (the low-k modes
  inside |k| ≤ 2.5), which varies per seed. This is exactly the kind of
  quantity that requires the between-run axis to be quoted with errors.
* The κ_S plateau persists per stream (means 1.138–1.149, all inside the
  №5 band [1.10, 1.20]) — Route A stays population-stable while Route B's
  base scatters: the two-route asymmetry sharpens at the population level.

## 2. Gates (pre-registered, all OK)

| gate | threshold | measured |
|---|---|---|
| S1 bitwise stream-0 vs pinned №4 | max abs diff = 0.0 | **0.0e+00** |
| S2 pooled forward fraction | ≥ 0.95 | **1.000** (96/96) |
| S3 per-stream ε band vs canonical | ≤ ±10 % | max 4.3 % |
| S4 per-stream Re_λ band vs canonical | ≤ ±10 % | max 9.0 % |

## 3. Consequences for the program

1. **№4's headline survives, with an error bar.** The b-shift of the
   Germano numerator is O(1)-or-larger on every stream (0.92–5.13); the
   canonical 1.08–1.13 is the value on seed 424242, and the honest way to
   quote the coherent channel henceforth is `2.30 ± 1.70` (pooled) or
   per-stream.
2. **The forward-base claim is now a population theorem at 48³:**
   96/96 forward snapshots over four independent forcing realizations —
   the coherence base of the real cascade does not depend on the
   particular forcing draw, only its magnitude does.
3. **The between-run axis is now the standard error source.** Any future
   48³ DNS-based number in this program should either use the pooled
   statistics of this protocol (96 snapshots) or quote the stream spread.
4. **The remaining statistical gap is resolution** (the 96³ rerun,
   ROADMAP R1; the plan document was removed from the tree by the author's
   decision): the ladder
   experiment (`09_viscosity_ladder.py`, Research No. 9) attacks the
   48³-accessible subset.

## 4. Reproduction

```
cd research_b_bridge/code
python3 08_multistream_ensemble.py     # ~18-20 min, numpy-only, deterministic
```

runs the four streams sequentially (stream 0 cross-checked bitwise against
`../data/p4d_dns_functional.json`), and writes
`data/p8h_multistream.json`-equivalent next to the script (move to `data/`
to refresh the pinned copy): per-stream rows with spectra and insertion
coefficients, stream summaries, population statistics, gates, `all_pass`,
source hashes. Reference output of the 2026-12-11 run:

```
[P8-H] S1 bitwise (stream 0 vs pinned №4): max abs diff = 0.0e+00
[P8-H] stream 424242: eps 5.7035e-03  Re_lam 167.6  NG0 +2.5823e-04 (fwd 1.00)  b-shift 1.102  CK 3.300
[P8-H] stream 424243: eps 5.6097e-03  Re_lam 157.6  NG0 +2.9762e-04 (fwd 1.00)  b-shift 0.919  CK 3.324
[P8-H] stream 424244: eps 5.6854e-03  Re_lam 152.6  NG0 +1.3031e-04 (fwd 1.00)  b-shift 2.049  CK 3.303
[P8-H] stream 424245: eps 5.4598e-03  Re_lam 156.4  NG0 +5.0105e-05 (fwd 1.00)  b-shift 5.128  CK 3.290
[P8-H] population: NG0 +1.8407e-04 +/- 1.0e-04 (fwd 1.000, n = 96); b-shift 2.300 +/- 1.698
[P8-H] ALL_PASS = True
```

Conventions: those of №4 (kinetic E(k), `|S̄| = √(2 S:S)`, sharp test
filter Δ = 4dx, Leonard-form `N_G`, zero-Nyquist derivatives,
ε-regularized ω̂) applied unchanged to four seeds of the committed P4
protocol.
