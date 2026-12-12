<div align="center">

# 📋 `data/` — the pinned protocols

**Russian version:** [README.ru.md](README.ru.md)

### **21 JSON files of 22: the ground truth of the module — every number in every README comes from here**

[⬆ parent README](../README.md) · **English** · [Russian](README.ru.md) · [the studies that wrote them →] · [the claims ledger →](../docs/CLAIMS.json)

[![Protocols](https://img.shields.io/badge/protocols-21_studies-7B2FF7?style=flat-square&labelColor=0B0F1A)](#-the-shelf)
[![Pinned](https://img.shields.io/badge/SHA--256-locked_by_engine-3FB950?style=flat-square&labelColor=0B0F1A)](#-the-pinning)
[![Schema](https://img.shields.io/badge/schema-validated_21%2F21-3FB950?style=flat-square&labelColor=0B0F1A)](#-the-pinning)

</div>

---

## 🗄️ The shelf

| Protocol | Study | Date | Gates | Status | Integrity |
|---|---|---|---|---|---|
| `p1a_kappa_audit.json` | №1 κ_S closure audit | 2026-12-10 | audit (no gates) | ✅ reference point | code SHA pinned |
| `p2b_b_response.json` | №2 B_θ response calculus | 2026-12-10 | T1–T5 × 4 blocks | ✅ `all_pass = true` | code SHA pinned |
| `p3c_joint_universality.json` | №3 J1–J4 | 2026-12-10 | J1–J4 × 4 fields | ✅ `all_pass = true` | code SHA pinned |
| `p4d_dns_functional.json` | №4 unified functional | 2026-12-10 | T-D0…T-D4 | ✅ `all_pass = true` | code SHA pinned |
| `p5e_filter_scaling.json` | №5 filter-width axis | 2026-12-11 | G1–G4 | ✅ `all_pass = true` | code SHA pinned |
| `p5e_filter_scaling_rerun_2026-12-11.json` | №5 rerun (other FFT) | 2026-12-11 | G1–G4 | ⚠️ `all_pass = false` — the environment qualifier, kept as evidence | code SHA pinned |
| `p6f_dynamic_b_procedure.json` | №6 dynamic procedure | 2026-12-11 | T-6A…T-6C | ✅ `all_pass = true` | code SHA pinned |
| `p7g_ensemble_robustness.json` | №7 16 realizations | 2026-12-11 | G1–G5 | ✅ `all_pass = true` | code SHA pinned |
| `p8h_multistream.json` | №8 4 forcing streams | 2026-12-11 | S1–S4 | ✅ `all_pass = true` | code SHA pinned |
| `p9i_viscosity_ladder.json` | №9 viscosity ladder | 2026-12-11 | V1–V3 | ✅ `all_pass = true` | code SHA pinned |
| `p10j_error_budget.json` | №10 error budget | 2026-12-11 | E1–E6 | ✅ `all_pass = true` | code SHA pinned |
| `p11k_b_response_filter_axis.json` | №11 b-response axis | 2026-12-11 | K1–K6 | ✅ `all_pass = true` | code SHA pinned |
| `p12l_stream_extension.json` | №12 k = 10 closure | 2026-12-11 | X0…X5 | 📋 `all_pass = false` — X2 filed (the backscatter draw) | code SHA pinned |
| `p13m_resolution_96.json` | №13 96³ cascade | 2026-12-11 | W0…W5 | 📋 W2/W3 pass; W1/W4/W4b/W5 filed | code SHA pinned |
| `p14n_stream_campaign.json` | №14 k = 16 campaign | 2026-12-11 | 7 gates | ✅ `all_pass = true` | code SHA pinned |
| `p15o_state_conditional_r.json` | №15 state-conditional r | 2026-12-11 | Z1–Z5 | ✅ `all_pass = true` | code SHA pinned |
| `p16p_backtransfer_state.json` | №16 X2 anatomy | 2026-12-11 | 5 gates | ✅ `all_pass = true` | code SHA pinned |
| `p17q_cross_method.json` | №17 cross-method check | 2026-12-11 | R1–R6 | 📋 R1/R5 pass; R2/R3/R4/R6 filed | code SHA pinned |
| `p18r_control_b.json` | №18 control constants | 2026-12-11 | C1–C4 | ✅ `all_pass = true` | code SHA pinned |
| `p19s_forced_stationary.json` | №19 forced-stationary (R7 stage 1) | 2026-12-12 | B0–B2, B4, W4, W4b, W5, D1 | 📋 B0/D1/W5 pass; B1/B2/B4/W4/W4b filed (first-order balance overshoots) | code SHA pinned |
| `p20t_forced_stationary_stage2.json` | №20 forced-stationary stage 2 (R7, the Re-targeted calibration) | 2026-12-12 | C0–C3, W4, W4b, W5, D1 | 📋 C0/D1/W5 pass; C1/C2/C3/W4/W4b filed (the [150, 180] band is not reachable by P-scaling alone; the map and the escape on record) | code SHA pinned |
| `p21u_natural_forcing.json` | №21 natural-forcing response (the sun, the moon, the wind, the water cycle) | 2026-12-12 | N0–N8 per profile | per-profile verdicts — see the protocol and `theory/21_natural_forcing.md` | code SHA pinned |

> ✅ Resolved (2026-12-12): the №18 input-hash staleness noted by the
> 2026-12-12 audit (A3) is closed. №18 was re-run against the current
> p15o bytes by its producing study — all 50 measured values reproduce
> bitwise, the fresh protocol was written by the script (never by hand),
> and `tests/test_provenance_chain.py` now locks the provenance chain.
> History: [`docs/AUDIT_2026-12-12.md`](../docs/AUDIT_2026-12-12.md) A3.

## 🔒 The pinning

* Every protocol carries `integrity.sha256_of_code` — the SHA-256 of the
  exact `code/` file that produced it (verified for all 21 studies).
* Every protocol that takes other protocols as inputs records their hashes
  in `provenance` / `integrity.inputs`.
* `constants.b` is re-asserted against `1/(4π+2√3)` by the figure/GIF layers
  and the engine at startup.
* The file-level manifest of this folder (and every other file of the
  module) lives one level up: [`MANIFEST.sha256`](../MANIFEST.sha256).

## 🧪 Verifying without trusting

```bash
# schema + gates + claims, straight from these files:
cd ../engine && python3 bb_cli.py verify && python3 bb_cli.py claims

# one protocol, in full:
python3 bb_cli.py show 12

# re-derive one number (protocol -> pointer -> value):
python3 -c "import json; print(json.load(open('../data/p12l_stream_extension.json'))['intervals']['NG0']['two_stage_hierarchical'])"
```

These files are **the** source of truth. If a README, a figure, a GIF and a
protocol ever disagree — the protocol wins, and everything else gets
regenerated (`make figures`, `make_gifs_v2.py`, `bb export`, `bb claims`).
