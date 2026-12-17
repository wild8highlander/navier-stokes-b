<div align="center">

# 📜 `theory/` — the theory documents

**Russian version:** [README.ru.md](README.ru.md)

### **One document per study: 26 in English + 20 in Russian — the math behind every gate**

[⬆ parent README](../README.md) · **English** · [Russian](README.ru.md) · [the Russian set →] · [code →]

[![Docs](https://img.shields.io/badge/documents-26_EN_·_20_RU-7B2FF7?style=flat-square&labelColor=0B0F1A)](#-the-shelf)
[![Lines](https://img.shields.io/badge/size-4,442_lines_(EN)-3776AB?style=flat-square&labelColor=0B0F1A)](#-the-shelf)
[![KaTeX](https://img.shields.io/badge/web-view_in_the_lab-B24BF3?style=flat-square&labelColor=0B0F1A)](../web/)

</div>

---

## 📚 The shelf

| № | Document (EN) | Study | What it proves |
|---|---|---|---|
| 01 | [`01_cs_moment_closure_audit.md`](01_cs_moment_closure_audit.md) | №1 | the audit: Route A vs Route B; the corrected base equation |
| 02 | [`02_b_theta_response.md`](02_b_theta_response.md) | №2 | B_θ structure, symmetry theorems, the response calculus |
| 03 | [`03_joint_universality.md`](03_joint_universality.md) | №3 | the two-route curve, the balance angle, the verdict |
| 04 | [`04_dns_unified_functional.md`](04_dns_unified_functional.md) | №4 | the real-cascade measurement, the reproducibility finding |
| 05 | [`05_filter_scaling.md`](05_filter_scaling.md) | №5 | the filter-width axis, measured |
| 06 | [`06_dynamic_b_procedure.md`](06_dynamic_b_procedure.md) | №6 | the dynamic-procedure insertion theorem |
| 07 | [`07_ensemble_robustness.md`](07_ensemble_robustness.md) | №7 | the ensemble form of the coherence response |
| 08 | [`08_multistream_ensemble.md`](08_multistream_ensemble.md) | №8 | the forcing-stream axis, measured |
| 09 | [`09_viscosity_ladder.md`](09_viscosity_ladder.md) | №9 | the resolution / Reynolds ladder |
| 10 | [`10_error_budget.md`](10_error_budget.md) | №10 | the statistical error budget |
| 11 | [`11_b_response_filter_axis.md`](11_b_response_filter_axis.md) | №11 | the b-response along the filter axis |
| 12 | [`12_stream_extension.md`](12_stream_extension.md) | №12 | the interval closure + the filed finding |
| 13 | [`13_resolution_96.md`](13_resolution_96.md) | №13 | the 96³ plan execution + the decay diagnosis |
| 14 | [`14_stream_campaign.md`](14_stream_campaign.md) | №14 | the k = 16 campaign |
| 15 | [`15_state_conditional_r.md`](15_state_conditional_r.md) | №15 | the conditional machinery + the census |
| 16 | [`16_backtransfer_state.md`](16_backtransfer_state.md) | №16 | the X2 transient verdict |
| 17 | [`17_cross_method_check.md`](17_cross_method_check.md) | №17 | the independent solver |
| 18 | [`18_control_b_nulls.md`](18_control_b_nulls.md) | №18 | the control-constant study |
| 19 | [`19_forced_stationary.md`](19_forced_stationary.md) | №19 | the forced-stationary protocol (R7 stage 1): the frozen injection P_STAR = 13.98, the forced state at Re_λ 219.7 — six gates filed with the structural diagnosis |
| 20 | [`20_forced_stationary_stage2.md`](20_forced_stationary_stage2.md) | №20 | the Re-targeted two-point calibration (R7 stage 2): the log-log freeze at P_STAR = 0.98, the in-band state (Re_λ 172.9), five gates filed |
| 21 | [`21_natural_forcing.md`](21_natural_forcing.md) | №21 | the natural-forcing response: the sun, the moon, the wind and the water cycle against the headline claims; the share band filed on all four profiles |
| 22 | [`22_inferential_reaudit.md`](22_inferential_reaudit.md) | №22 | the inferential re-audit: three SE conventions identified bitwise, the true intervals recorded, the bootstrap vindicated |
| 23 | [`23_even_channel_decomposition.md`](23_even_channel_decomposition.md) | №23 | the even channel: the Route-A shield as a number, the sign signature of the field class |
| 24 | [`24_turnover_universality.md`](24_turnover_universality.md) | №24 | the turnover angle as a quadratic root + the registered DNS prediction s* = 0.193 |
| 25 | [`25_identifiability_budget.md`](25_identifiability_budget.md) | №25 | the percentile in closed form: saturated at 2/3, zero sampling sigma, the stream budget |
| 26 | [`26_lemniscate_track.md`](26_lemniscate_track.md) | №26 | the wave device: does the b-correction walk the lemniscates exactly? (14/14 gates) |

The Russian set lives in [`ru/`] (studies 01–12, 19–26; 13–18 are
currently EN-only — the module README notes this asymmetry).

## 🔗 How the shelf connects

```mermaid
flowchart LR
    T01["01 audit"] --> T02["02 response theory"]
    T02 --> T03["03 universality"]
    T03 --> T04["04 DNS functional"]
    T04 --> T05["05 filter axis"]
    T04 --> T06["06 dynamic"]
    T04 --> T07["07 ensemble"]
    T07 --> T08["08 multistream"]
    T08 --> T09["09 ladder"]
    T08 --> T10["10 error budget"]
    T10 --> T11["11 b-response axis"]
    T08 --> T12["12 closure k=10"]
    T12 --> T13["13 resolution 96"]
    T12 --> T14["14 campaign k=16"]
    T12 --> T15["15 conditional r"]
    T12 --> T16["16 X2 anatomy"]
    T04 --> T17["17 cross-method"]
    T15 --> T18["18 control study"]
```

Each document ends where the study's protocol begins: the theory states the
claim, the executable in [`code/`] pins it, the JSON in
[`data/`] locks it. In the browser laboratory every document is
rendered with KaTeX (EN and RU where available).
