<div align="center">

# 📐 theory/ — unified triad predictability theory

### **Unifying triad_lab (breathing) · P7 METHODFORGE (method generator) · P6 (predictability) into a single chain with closed forms**

`v1.0.0-unified` · session s20261205T192549Z · digest `a92fd53d742d` (PASS 32 · FAIL 0 · SKIP 1 · INFO 2)

[![RU](https://img.shields.io/badge/unified_theory_RU-32_KB-0969DA?style=flat-square)](#unified_theory_RUmd)
[![EN](https://img.shields.io/badge/unified_theory_EN-22_KB-0969DA?style=flat-square)](#unified_theory_ENmd)

[⬅ Lab README](../README.md) · [📜 docs (forge)](../docs/README.md) · [📦 package](../triad_lab/README.md)

</div>

---

## 🔗 The theory chain — from snapshot to value

```text
snapshot → triad → w0 (TRX-13 E3) → K (lemma D + breathing Γ, U10)
      → w_eff = w0·K·(1+J) (P7 M7) → ε → k* (U4) → Π(k) → t_h(k) (P6 2.4)
      → phase ensemble (U7) → α_need (U6) → p* → V* (Murphy–Richardson)
```

**Every arrow is a law with a number, a gate, and a band.** Nothing is "improved" retroactively:
the bands of all new gates are declared in `gates.BANDS` in the same commit before the
recorded run; misses and rewritten checks are cited in HISTORY.md, not deleted.

---

<a id="unified_theory_RUmd"></a>

## 🇷🇺 unified_theory_RU.md — document map (221 lines)

| section | contents |
|---|---|
| **§0. What this document is** | merging two folders into one laboratory; 10 new laws; 6 empirical gates; **the novelty frame is honest** (what is borrowed and what is ours) |
| **§1. Axiomatics, notation, attribution** | a table of symbols a(t), Γ(t), ω₀, K, J, w_eff, γ(k), k\*, Π(k), t_h(k), p\*, V\* — each with its source; five discipline statuses |
| **§2. Core: the triad and the breathing correction** | §2.1 lemma D and the unified correction (L01–L05); §2.2 **U10: N-independence** of the correction (L20) — a direct generalization of lemma D to N = 2..12; §2.3 the Jensen layer (L08, L23) |
| **§3. Turnover cycle statistics: three new laws** | §3.1 **U1** closed moments via the J_n family (L21); §3.2 **U2** the exact range from stationary points (L22); §3.3 **U9** Popoviciu (L29) |
| **§4. The "triad → barrier" bridge and closing the chain** | §4.1 **U4**: ε = w_eff³/(C_K^(3/2)·k_a²), k\* = w_eff^(3/4)·ν_eff^(−3/4)·k_a^(−1/2), **C_K invariance** (L24); §4.2 **U5**: closing the chain to the horizon (L25) |
| **§5. From breathing to ensemble and to value** | §5.1 **U7**: the cycle = a calibrated ensemble, Talagrand (L27); §5.2 **U6**: unaccounted phase costs value — α_need = √(1+CV²) = 1.080, a 3.9% loss (L26) |
| **§6. Recovery from data** | §6.1 **U8**: the breathing period from a noisy series, negative control (L28); §6.2 from L18 to E03: measured breathing on real data |
| **§7. The empirical layer** | the E01–E06 table with REAL results: a = 3039 km, twist −2.010, P\* = 7.0 days (R² = 0.39), ratio 0.366, p\*/p_clim = 0.0144, accuracy 0.627; methodological decisions |
| **§8. The gate registry (51 entries)** | blocks: core, bridges, observations, unified theory, empirics, the forge hook; the "factor of 4" criterion on registrable quantities |
| **§9. Limitations** | 7 items: the bridge is provisional, the harmonic model = an observation, the vertical stack = an interpretation, the cache is frozen, E04 has few cases, L26 context, ML = plumbing |
| **§10. References** | 17 sources: Lorenz 1969, Leith–Kraichnan 1972, Murphy 1977, Richardson 2000, Talagrand 1997, Hersbach 2000, Popoviciu 1965, TRX-13, P6, P7, NCEP, IBTrACS, Open-Meteo |

---

<a id="unified_theory_ENmd"></a>

## 🇬🇧 unified_theory_EN.md — document map (214 lines)

The English version mirrors the RU one (§0–§10); the differences are purely cosmetic
(English headings; the numbers are the same). Key terms: *breathing*, *unified
correction K*, *phase ensemble*, *triad-to-barrier bridge*.

---

## 🧾 Ten laws of the unified theory — summary

| law | statement (brief) | gate | status |
|---|---|---|---|
| **U1** | cycle moments W(φ) in closed form via the J_n family; ⟨W⟩ = K; CV² is the built-in cycle spread | L21 | registered |
| **U2** | exact range of w over the cycle: roots of the exact condition; eg=0 slice: ((1+ea)/(1−ea))²; eg ≥ 1 → ILL_POSED | L22 | registered |
| **U3** | second-order Jensen: 3σ² + 15σ⁴ (+105σ⁶); the scale is 4.162, not 4.0 | L23 | registered |
| **U4** | triad → barrier bridge: ε and k\* from w_eff; C_K cancels out; ν_eff is a declared unit | L24 | provisional |
| **U5** | chain closure: Π(k) = 3k^(2/3)(k\*^(1/3)−k^(1/3)); t_h(k₀) = Π/γ | L25 | provisional |
| **U6** | breathing → variance → value: α_need = √(1+CV²); V\*(α_need) < V\*(1) | L26 | provisional |
| **U7** | the cycle = a calibrated ensemble (Talagrand is uniform); a phase-blind forecast is biased | L27 | plumbing |
| **U8** | breathing period from a noisy series: an R² scan over the declared grid; noise control ≤ 0.25 | L28 | plumbing |
| **U9** | Popoviciu: σ ≤ (max−min)/2 on the W cycle — a guaranteed bound | L29 | registered |
| **U10** | N-independence of the breathing correction: K_N = K for N = 2..12 | L20 | registered |

**Novelty frame (honest, from §0):** the individual ingredients have precedents —
lemma D and H1 are from polyvortex, Jensen and the Pi spectrum from P7/TRX-13, ∫dφ/(1+e·cosφ)ⁿ is classical
(Gradshteyn–Ryzhik 3.613). What is new here: (a) **N-independence** (U10); (b) **closed
cycle moments** (U1); (c) **the exact range** (U2); (d) **the "triad → barrier" bridge**
with C_K invariance (U4); (e) **the discipline of the transition to real data** with a frozen
cache and provenance.

---

## 🔢 Numerical example (end-to-end, for the preset (ea, eg, ψ) = (0.37, 0.52, 0.80))

| quantity | value | source |
|---|---|
| K = ⟨W⟩ | **1.0799** | `unified.cycle_moments` (gate L21) |
| σ of the W cycle | **0.440** | `cycle_moments["std"]` |
| CV² | **0.166** | `cycle_moments["cv2"]` |
| exact max/min of W | **1.891 / 0.609** | `unified.cycle_range` (gate L22) |
| Popoviciu margin | **1.46** | (max−min)/(2σ) |
| α_need | **1.080** | √(1+CV²) |
| value loss | **3.9%** (V\*: 0.4271 → 0.4104) | gate L26 |

All of this is recomputed with a single line:

```python
from triad_lab import unified
m = unified.cycle_moments(0.37, 0.52, 0.80)
print(m["mean"], m["std"], m["cv2"])               # 1.0799 0.4403 0.1663
print(unified.cycle_range(0.37, 0.52, 0.80))        # {'status': 'OK', 'min': 0.609, 'max': 1.891, ...}
```

---

## 📚 Full reference list (see §10 in the RU document)

1. Lorenz E. N. // Tellus. 1969. Vol. 21. Pp. 289–307.
2. Leith C. E., Kraichnan R. H. // J. Atmos. Sci. 1972. Vol. 29. Pp. 1041–1058.
3. Leith C. E. // J. Atmos. Sci. 1971. Vol. 28. Pp. 145–161.
4. Murphy A. H. // J. Appl. Meteor. 1973. Vol. 12. Pp. 595–600.
5. Murphy A. H. // Mon. Wea. Rev. 1977. Vol. 105. Pp. 803–816.
6. Richardson D. S. // Q. J. R. Meteorol. Soc. 2000. Vol. 126. Pp. 649–667.
7. Talagrand O., Vautard R. // Proc. ECMWF Workshop on Predictability. 1997.
8. Hersbach H. // Wea. Forecasting. 2000. Vol. 15. Pp. 559–570.
9. Wilson E. B. // J. Am. Stat. Assoc. 1927. Vol. 22. Pp. 209–212.
10. Popoviciu T. // Mathematica (Cluj). 1965. Vol. 7(30). Pp. 169–172.
11. Sulakvelidze G. K. Convective Precipitation and Hail. Leningrad: Gidrometeoizdat, 1966.
12. TRX-13 v2.0.0 Extended Edition // TRIVORTEX, wild8highlander/Trivortex, 2025–2026.
13. P6: Predictability theory of the b-cascade laboratory // navier-stokes-b, 2026.
14. P7: METHODFORGE — the method forge // navier-stokes-b, 2026.
15–17. NCEP/NCAR R1 (NOAA PSL) · IBTrACS v04r00 (NOAA NCEI) · Open-Meteo (ICON-EPS; ERA5) — data dumps dated 2026-12-05.

<div align="center">

**1 chain · 10 laws · 35 local gates + 16 in the hook · bands before the run**

[⬅ Lab README](../README.md) · [📜 docs](../docs/README.md) · [🗂 sessions](../sessions/README.md)

</div>
