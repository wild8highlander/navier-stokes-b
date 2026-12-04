# Predictability Theory of the b-Cascade Laboratory
### From error dynamics to anti-hail decisions — a self-verifying theory
**Module:** `p6_predictability.py` (engines **ROST**, **MERA**, **ANTIGRAD**) · tasks **T26–T29** · gates **V27–V42** · version 1.0.0-pred
**Status:** 16/16 gates PASS (full mode, with the twin-DNS gate) · all numbers below are recomputed by the module or anchored to the sandbox protocol T26

---

## 0. What this theory is

The master laboratory already *produces* probabilistic forecasts (engine **PROGNOZ**):
128-member ensembles, quantiles, Brier scores. What it did not yet have is a
**theory** that says *where the uncertainty comes from*, *how fast it grows*,
*how to judge the ensemble honestly*, and *what the forecast is worth operationally*.
This document supplies that theory in three layers, each with executable and
self-verifying code:

| Layer | Engine | Question answered | Core result |
|---|---|---|---|
| I. Error dynamics | **ROST** | How fast do errors grow, and when is the forecast dead? | $\gamma(k)=(k^3E(k))^{1/2}$, viscous barrier $k^\*$, horizon $t_h(k_0)=\int_{k_0}^{k^\star}dk/\gamma(k)$; twin-DNS $\lambda_1=4.08$, $t_2=0.17$ |
| II. Ensemble statistics | **MERA** | Where do the input sigmas come from and how good is the probability? | $\sigma^2_{\text{CAPE}}=J\,\Sigma\,J^{T}$ from instrument errors; Murphy decomposition; CRPS; Talagrand ranks |
| III. Decisions | **ANTIGRAD** | When should the anti-hail installation fire, and what is the forecast worth? | fire iff $p\ge p^\*=C/(eL)$; $e=1-(1-\kappa)^4$; seasonal value $V=0.83$ (declared synthetic season) |

The style follows the laboratory charter: every number is (a) recomputed from
first principles by `p6_predictability.py --self-test`, or (b) anchored to a
declared convention with the source printed next to it. Nothing is tuned.

---

## 1. Layer I — error dynamics (ROST)

### 1.1 The model

Predictability theory for a turbulent flow rests on one kinematic idea
(Kraichnan 1970; Leith 1971; Lorenz 1969): an error at wavenumber $k$ is
strained by eddies of its own scale. With the shell spectrum $E(k)$ the rms
turnover rate is

$$
\gamma(k) \;=\; \bigl(k^{3}\,E(k)\bigr)^{1/2},
\tag{2.1}
$$

and molecular (plus subgrid) diffusion damps the same error at the rate
$\nu_{\text{eff}}k^2$. The net rate

$$
\lambda_{\text{net}}(k)\;=\;\gamma(k)-\nu_{\text{eff}}\,k^{2}
\tag{2.2}
$$

changes sign at the **viscous barrier** $k^\*$: errors seeded above $k^\*$
decay, errors below $k^\*$ grow, and the contamination front moves toward
large scales with the kinematics $\dot k = -\gamma(k)$. The **predictability
horizon** of the target scale $k_0$ is the front travel time

$$
t_h(k_0) \;=\; \int_{k_0}^{k^\star}\frac{dk}{\gamma(k)}.
\tag{2.3}
$$

For the K41 spectrum $E(k)=C_K\,\varepsilon^{2/3}k^{-5/3}$ everything closes
exactly:

$$
\gamma(k)=\sqrt{C_K}\,\varepsilon^{1/3}k^{2/3},
\qquad
k^\star=\Bigl(\tfrac{\sqrt{C_K}}{\nu}\Bigr)^{3/4}\varepsilon^{1/4},
\qquad
t_h(k_0)=\frac{3}{\sqrt{C_K}}\,\varepsilon^{-1/3}
\bigl(k_\star^{1/3}-k_0^{1/3}\bigr).
\tag{2.4}
$$

Gate **V29** verifies (2.4) numerically to $1.5\times10^{-8}$ relative and
verifies that the laboratory's hyperdissipative family

$$
E_b(k)=C_K\,\varepsilon^{2/3}k^{-5/3}\exp\!\bigl(-\beta_b\,(k\eta_b)^{2b}\bigr)
\tag{2.5}
$$

keeps the exact dissipation budget $2\nu\!\int_0^\infty\! k^2E_b\,dk=\varepsilon$
for $b\in\{1,1.25,1.5,2\}$, with

$$
\eta_b=s_b\,\eta,\qquad
s_b=\Bigl[\tfrac{C_K\,\Gamma(2/3b)}{b\;\beta_b^{2/3b}}\Bigr]^{3/4},
\qquad
\beta_1=\bigl(C_K\Gamma(2/3)\bigr)^{3/2}=2.8948,
\tag{2.9}
$$

(the $b=1$ substitution $\beta_1^{2/3}=C_K\Gamma(2/3)$ returns $s_1=1$ exactly).

### 1.2 Twin-DNS verification (protocol T26)

The seed slot of the master laboratory's **MiniDNS** ("reserved for future
perturbed ensembles") is used exactly as intended. Protocol: Taylor–Green,
pseudo-spectral, 2/3-dealiased, RK2-Heun with the exact viscous exponential;
$N=32$, $\nu=0.01$, $dt=0.005$, $T=2.0$; a divergence-free random seed of
relative amplitude $10^{-7}$ (and $10^{-4}$ for the amplitude-robustness check)
inside the wavenumber band $k\in[2,3]$.

| quantity | measured | note |
|---|---|---|
| $\varepsilon$ at $t=0.5$ | $0.0079$ | $\varepsilon=2\nu Z$, $Z=\tfrac12\langle\omega^2\rangle$ |
| $\gamma(2)$ from the measured spectrum | $2.01$ | fastest populated shell |
| viscous barrier $k^\*$ | $4$ | $\gamma(k)=\nu k^2$; gate window $[3,6]$ |
| finite-time Lyapunov rate $\lambda_1(T{=}2)$ | $4.08$ | seed $10^{-7}$; $4.08$ at seed $10^{-4}$ — amplitude-robust |
| doubling time $t_2=\ln 2/\lambda_1$ | $0.170$ | during the unstable phase |
| horizon $t_h(2)$, measured spectrum | $5.25$ | growing shells only |

![Error growth](../assets/fig1_error_growth.svg)
*Fig. 1. Twin-DNS error energy. Phase 1 (grey): the fine-scale components of the seed are viscously damped — the barrier (2.2) at work. Phase 2: the Taylor–Green vortex-sheet instability takes over with $\lambda_1=4.08$; the doubling time is $0.17$. The 1000× larger seed lands on the same rate — the measurement is amplitude-robust.*

![Barrier](../assets/fig2_gamma_barrier.svg)
*Fig. 2. Measured turnover rates $\gamma(k)$ against the viscous damping $\nu k^2$. The crossing at $k^\*=4$ is the model's falsifiable prediction; band-seeded runs confirm growth below the barrier and decay above it.*

**Honest statement.** At $\mathrm{Re}=100$ the DNS verifies the *regime
structure* of the model — sign of $\lambda_{\text{net}}$ on both sides of the
barrier, the barrier position, the exponential phase after onset, and the
amplitude-robustness of $\lambda_1$ — not the inertial-range rates (there is
no inertial range at this Re). The gate window $[3.3,\,4.9]$ for $\lambda_1$
is declared, not tuned.

### 1.3 The three time scales of the atmosphere

With the declared boundary-layer dissipation $\varepsilon=10^{-2}\,\mathrm{m^2/s^3}$
(typical range $10^{-3}..10^{-2}$) and $\nu_{\text{air}}=1.5\times10^{-5}$:

| scale | quantity | value |
|---|---|---|
| Kolmogorov | $\eta=(\nu^3/\varepsilon)^{1/4}$ | $0.76$ mm |
| viscous barrier | $k^\*$ | $1527\ \mathrm{m^{-1}}$ |
| storm scale (10 km) | turnover $1/\gamma(k_{\text{storm}})$ | $517$ s |
| **(i) cascade front** | $\tau_{\text{cascade}}$ from the 1-km grid to 10 km | $1.1$ s |
| **(ii) large-scale doubling** | $\tau_2$ (declared, Lorenz-type) | $2.0$ days |
| **(iii) deterministic window** | $t_h=\ln(10)\cdot\tau_2/\ln 2$ | $6.6$ days |

![Horizons](../assets/fig3_horizons.svg)
*Fig. 3. Leith–Kraichnan horizons for the b-family (2.5) across target scales. The front time from the model grid to the storm scale is seconds — the practical predictability limit is set by the large-scale doubling (ii), not by the cascade (i). This is the quantitative justification for why the ensemble layer (MERA) is the operationally decisive one.*

**Reading.** The kinematic cascade front is fast: unresolved small-scale
errors contaminate the storm scale almost instantly, which is *why* the
ensemble must inject the uncertainty at the input level (Layer II) rather
than hope to resolve it. The slow scale that limits operations is the
error-doubling of the large-scale state.

---

## 2. Layer II — statistical ensemble theory (MERA)

### 2.1 Derived input sigmas

PROGNOZ perturbs inputs with declared sigmas. Here they are **derived**.
Declared instrument conventions (radiosonde class):
$\sigma_{T_0}=0.5$ K, $\sigma_{\text{spread}}=1.0$ K, $\sigma_{\Gamma}=0.2$ K/km.
Through the finite-difference CAPE Jacobian $J$ over the reduced input space
$(T_0,\Gamma,\Delta T_{d})$:

$$
\sigma^2_{\text{CAPE}} \;=\; J\,\mathrm{diag}(\sigma^2)\,J^{T},
\tag{4.1}
$$

giving $\sigma_{\text{CAPE}}=214$ J/kg at the convective base point
(Monte-Carlo cross-check: $184$ J/kg, deviation $16\%$ — inside the declared
linearization window of $35\%$; gate **V37**). The GRAD chain gives
$w_{\text{eff}}=\sqrt{2\,\text{CAPE}\,\eta_w}$ and $D=(w_{\text{eff}}/14)^2$,
so the growth-only first-order form is $\sigma_D/D=\tfrac12\sigma_{\text{CAPE}}/\text{CAPE}$;
the full-chain Jacobian of $D_{\text{final}}$ (including melting) gives
$\sigma_D=0.87$ cm vs Monte-Carlo $1.02$ cm ($15\%$).

### 2.2 Binomial uncertainty of $\hat p$

$\hat p=h/N$ is a binomial estimate; gate **V32** checks the **Wilson score
interval** (Wilson 1927) and the $1/\sqrt N$ width scaling. No probability
leaves the laboratory without its interval.

### 2.3 Proper scores

The **Murphy decomposition** (Murphy 1973) with $K$ probability bins is exact
when the forecast is constant within a bin (the operational setting):

$$
\overline{B}=\underbrace{\sum_k \tfrac{n_k}{N}(f_k-\bar o_k)^2}_{\text{REL}}
\;-\;\underbrace{\sum_k \tfrac{n_k}{N}(\bar o_k-\bar o)^2}_{\text{RES}}
\;+\;\underbrace{\bar o(1-\bar o)}_{\text{UNC}},
\tag{4.3}
$$

verified to $10^{-12}$ (gate **V33**). **CRPS** is implemented in the
empirical ensemble form

$$
\mathrm{CRPS}=\bigl\langle|X-x_o|\bigr\rangle-\tfrac12\bigl\langle|X-X'|\bigr\rangle,
\tag{4.4}
$$

and verified against the definition integral $\int (F(x)-\mathbf 1\{x\ge x_o\})^2dx$
computed exactly for the step-function CDF — residual $8.9\times10^{-16}$
(gate **V34**); the degenerate one-member ensemble returns MAE exactly.

### 2.4 Calibration diagnostics on a declared synthetic archive

The archive generator (seed 20260929) draws truth = climate + analysis error
and members = climate + forecast error, both from the *derived* sigmas;
$\alpha<1$ scales the forecast spread to emulate a documented miscalibration
mode. On 256 cases × 32 members:

| diagnostic | calibrated ($\alpha{=}1$) | under-dispersive ($\alpha{=}0.5$) | gate |
|---|---|---|---|
| Talagrand $\chi^2/k$ (randomized ties) | **1.08** | **3.95** | V35: $<1.8$ / $>3.0$ |
| spread/skill ratio (pooled, on $D_{\text{growth}}$) | **0.92** | **0.45** | V36: $[0.8,1.25]$ / $<0.8$ |
| ROC AUC | 0.935 | 0.922 | V42: $>0.65$ |
| Murphy REL | 0.0055 | 0.0069 | — |

![Reliability](../assets/fig4_reliability_talagrand.svg)
*Fig. 4. Left: reliability diagrams — both forecasts are nearly reliable in the mean (REL small), but right: the Talagrand ranks expose the under-dispersive ensemble immediately (U-shape). The rank test is the sharper instrument.*

Two honest subtleties surfaced by the gates and documented in the code:
(i) $D_{\text{final}}$ has an **atom at zero** (clamped melting) — strict ranks
pile at 0, so the archive uses the standard **randomized-tie** convention;
(ii) moment diagnostics (spread/skill) are computed on the **continuous**
growth diameter $D_{\text{growth}}$; the censored $D_{\text{final}}$ ratio is
reported alongside (0.756 vs 0.923).

---

## 3. Layer III — decision theory for anti-hail installations (ANTIGRAD)

### 3.1 The cost-loss core

One dangerous event costs $L$ unprotected; one seeding operation costs $C$;
seeding reduces the loss by the factor $e$. Expected expenses:
fire $\;\to\;C+(1-e)\,p\,L$; hold $\;\to\;p\,L$. Firing is optimal iff

$$
p\;\ge\;p^\*\;=\;\frac{C}{e\,L}.
\tag{5.1}
$$

### 3.2 The loss-reduction law, derived from the GRAD chain

Seeding divides the growth material among collectors — the **beneficial
competition** of the Russian school (Sulakvelidze; Abshaev). With effective
collector share $\kappa$ the largest surviving stone shrinks as
$D_{\text{seed}}=D\,(1-\kappa)$ (first-order declared model from $D\propto w^2$),
and because $v_t=14\sqrt{D}$ the kinetic energy of a stone scales as
$\mathrm{KE}\propto D^{3}v_t^{2}\propto D^{4}$. Hence

$$
e \;=\; 1-(1-\kappa)^{4}.
\tag{5.3}
$$

With the declared delivery-limited $\kappa_{\text{eff}}=0.4$:
$e=1-0.6^4=0.8704$ — inside the documented operational range of hail-loss
reduction ($0.75..0.90$). Gate **V39** verifies the chain exactly.

### 3.3 Decision numbers

With the declared economics $C=1$, $L=40$:

$$
p^\*=\frac{1}{0.8704\times 40}=0.0287.
$$

The **radar trigger** (declared Russian-school convention): the cell is
hail-dangerous when $Z\ge 30$ dBZ at the $-6\,^\circ$C level **and** the echo
top reaches the $-20\,^\circ$C level (heights from the ISA-like profile;
Marshall–Palmer $Z=200R^{1.6}$). Honest refusal when the $-6\,^\circ$C level
is above the tropopause (gate **V40**).

**Seeding dose.** Collector-share model: $n_{\text{seed}}=n_{\text{nat}}\,\kappa/(1-\kappa)=0.0133$ L$^{-1}$
($n_{\text{nat}}=0.02$ L$^{-1}$ declared) — the minimum *effective* collector
density of this first-order model; the declared operational window of the
Russian school (1..10 L$^{-1}$ total crystal concentration) is reported side
by side, not conflated with it.

![Cost-loss](../assets/fig6_cost_loss.svg)
*Fig. 6. The decision plane: firing is optimal right of $p^\*=0.0287$.*

![ROC value](../assets/fig5_roc_value.svg)
*Fig. 5. Left: ROC of the calibrated archive (AUC 0.935). Right: the Murphy–Richardson relative value in the ROC frame — the empirical optimum sits near $p^\*$ (gate V38 allows the sampling window $[0.5p^\*,2.5p^\*]$).*

### 3.4 The operational season

A seed-reproducible Monte-Carlo season (120 days, declared event base rate
$0.05$, two-component climate mixture, forecasts from the derived-sigma
ensemble, radar gate passed with the declared skill 0.8):

| quantity | value |
|---|---|
| events / firings | 5 / 8 |
| cost with forecast | 33.9 |
| cost without forecast | 200.0 |
| **seasonal savings** | **166.1** |
| **seasonal value $V_{\text{season}}$** | **0.83** |

![Season](../assets/fig7_season.svg)
*Fig. 7. Cumulative expenses over the season. The forecast turns the four unprotected losses into protected ones at the cost of a few false-alarm firings.*

---

## 4. Honest conventions (complete list)

1. $\varepsilon_{\text{BL}}=10^{-2}\,\mathrm{m^2/s^3}$, $\tau_2=2$ days, $C=1$, $L=40$,
   $\kappa_{\text{eff}}=0.4$, $n_{\text{nat}}=0.02$ L$^{-1}$, $Z_{\text{cr}}=30$ dBZ,
   radar skill 0.8, instrument sigmas — **declared**, sources in the registry.
2. The verification archive is **synthetic by construction** (declared in every
   printout); BSS uses the declared base rate as reference — conditional, as in
   the master laboratory.
3. The DNS gate verifies regime structure at $\mathrm{Re}=100$, not inertial-range
   rates; the $\lambda_1$ window is declared.
4. The seeding model (5.2)–(5.3) is first-order; the dose model and the
   operational window are documented side by side.
5. The gate that cannot be computed fails honestly; `--fast` skips the DNS gate
   with an explicit SKIP.

## 5. References

1. Lorenz E. N. Deterministic nonperiodic flow // J. Atmos. Sci. 1963. V. 20. P. 130–141.
2. Lorenz E. N. The predictability of a flow which possesses many scales of motion // Tellus. 1969. V. 21. P. 289–307.
3. Leith C. E., Kraichnan R. H. Predictability of turbulent flows // J. Atmos. Sci. 1972. V. 29. P. 1041–1058.
4. Leith C. E. Atmospheric predictability and two-dimensional turbulence // J. Atmos. Sci. 1971. V. 28. P. 145–161.
5. Epstein E. S. Stochastic dynamic prediction // Tellus. 1969. V. 21. P. 739–759.
6. Brier G. W. Verification of forecasts expressed in terms of probability // Mon. Wea. Rev. 1950. V. 78. P. 1–3.
7. Murphy A. H. The value of climatological, categorical and probabilistic forecasts in a cost–loss ratio situation // Mon. Wea. Rev. 1977. V. 105. P. 803–816.
8. Murphy A. H. A new vector partition of the probability score // J. Appl. Meteor. 1973. V. 12. P. 595–600 (decomposition).
9. Hersbach H. Decomposition of the continuous ranked probability score for ensemble prediction systems // Wea. Forecasting. 2000. V. 15. P. 559–570.
10. Talagrand O., Vautard R. Evaluation of probabilistic prediction systems // Proc. ECMWF Workshop on Predictability. 1997.
11. Richardson D. S. Skill and relative economic value of the ECMWF ensemble prediction system // Q. J. R. Meteorol. Soc. 2000. V. 126. P. 649–667.
12. Wilson E. B. Probable inference, the law of succession, and statistical inference // J. Am. Stat. Assoc. 1927. V. 22. P. 209–212.
13. Wilks D. S. Statistical Methods in the Atmospheric Sciences. 3rd ed. Academic Press, 2011.
14. Сулаквелидзе Г. К. Ливневые осадки и град. Гидрометеоиздат, 1966.
15. Абшаев М. Т., Хайрулдинов А. Д. Руководство по противоградовой службе (операционные критерии). ВГИ, 2000-е. (критерии радарной градоопасности — заявленные конвенции)
16. Marshall J. S., Palmer W. M. The distribution of raindrops with size // J. Meteor. 1948. V. 5. P. 165–166.

*Reference 3 is the canonical predictability-closure paper; the turnover-rate
form (2.1) is the standard Leith–Kraichnan construction assembled from
Kraichnan 1970 and Leith 1971 — the module cites the equation, not a page.*
