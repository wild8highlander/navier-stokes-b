<div align="center">

# 🐍 `code/` — the executable studies

**Russian version:** [README.ru.md](README.ru.md)

### **26 pre-registered studies · 3 generation layers · every producing file SHA-256-pinned by its protocol**

[⬆ parent README](../README.md) · **English** · [Russian](README.ru.md) · [protocols → `data/`] · [theory → `theory/`]

[![Studies](https://img.shields.io/badge/studies-26-7B2FF7?style=flat-square&labelColor=0B0F1A)](#-the-study-scripts)
[![LOC](https://img.shields.io/badge/LOC-12,243_(24_files)-3776AB?style=flat-square&labelColor=0B0F1A)](#-the-eighteen-study-scripts)
[![Pinned](https://img.shields.io/badge/producing_code-SHA--256_locked-3FB950?style=flat-square&labelColor=0B0F1A)](#-the-pinning-policy)
[![Deps](https://img.shields.io/badge/deps-numpy_·_matplotlib_only-013243?style=flat-square&labelColor=0B0F1A)](#-dependencies)

</div>

---

## 🧭 What is here

```mermaid
flowchart LR
    subgraph ST["the 21 study scripts"]
        S1["01_audit_kappa.py"] --> S2["02_b_response_experiment.py"]
        S2 --> S3["03_joint_universality.py"]
        S3 --> S4["04_dns_unified_functional.py"]
        S4 --> S18["…05–21"]
    end
    subgraph PIN["pinned master-track copies"]
        P4["p4_dns_les.py"]
        SK1["sk_core.py"]
        SK2["sk_core_kappa.py"]
    end
    subgraph GEN["generation layers (not pinned)"]
        F["make_figures.py"]
        G1["make_gifs.py"]
        G2["make_gifs_v2.py"]
    end
    ST -->|"write protocols"| OUT["../data/p*.json<br/>19 pinned JSONs"]
    PIN -->|"imported by 01/04/05/06"| ST
    OUT --> F
    OUT --> G2
    OUT --> G1
    F --> A["../assets/fig*.png+svg"]
    G1 --> B["../assets/gif1–12"]
    G2 --> C["../assets/gif13–20"]
```

## 🗺️ The study scripts

| Script | Study | Grid / seed | Runtime | Output protocol |
|---|---|---|---|---|
| `01_audit_kappa.py` | №1 κ_S closure audit | 48³ / pinned tensors | seconds | `p1a_kappa_audit.json` |
| `02_b_response_experiment.py` | №2 B_θ response calculus | 48³ / 20261210 | ~3 min | `p2b_b_response.json` |
| `03_joint_universality.py` | №3 J1–J4 (imports №2) | 48³ / 20261210 | ~2–3 min | `p3c_joint_universality.json` |
| `04_dns_unified_functional.py` | №4 unified functional | 48³ / 424242 | ~5–7 min | `p4d_dns_functional.json` |
| `05_filter_scaling.py` | №5 filter-width axis | 48³ / 424242 | ~4 min | `p5e_filter_scaling.json` |
| `06_dynamic_b_procedure.py` | №6 dynamic theorem | 48³ / 424242 | ~5 min | `p6f_dynamic_b_procedure.json` |
| `07_ensemble_robustness.py` | №7 16 realizations | 48³ / 20261211 | ~6 min | `p7g_ensemble_robustness.json` |
| `08_multistream_ensemble.py` | №8 4 forcing streams | 48³ / 424242–45 | ~18 min | `p8h_multistream.json` |
| `09_viscosity_ladder.py` | №9 viscosity ladder | 48³ / 424242 | ~30 min | `p9i_viscosity_ladder.json` |
| `10_error_budget.py` | №10 error budget | 96 rows / 20261212 | seconds | `p10j_error_budget.json` |
| `11_b_response_filter_axis.py` | №11 b-response axis | 48³ / 424242 | ~35 min | `p11k_b_response_filter_axis.json` |
| `12_stream_extension.py` | №12 k = 10 closure | 48³ / 424246–51 | ~30 min | `p12l_stream_extension.json` |
| `13_resolution_96.py` | №13 96³ cascade | 96³ / 424242 | ~45 min (resumable) | `p13m_resolution_96.json` |
| `14_stream_campaign.py` | №14 k = 16 campaign | 48³ / 424252–57 | ~30 min (resumable) | `p14n_stream_campaign.json` |
| `15_state_conditional_r.py` | №15 state-conditional r | 240 rows | seconds | `p15o_state_conditional_r.json` |
| `16_backtransfer_state.py` | №16 X2 anatomy | 48³ / 424246 | ~27 min (resumable) | `p16p_backtransfer_state.json` |
| `17_cross_method_check.py` | №17 cross-method solver | 48³ / 777001–02 | ~25 min (resumable) | `p17q_cross_method.json` |
| `18_control_b_nulls.py` | №18 control constants | 2001-grid | seconds | `p18r_control_b.json` |
| `19_forced_stationary.py` | №19 forced-stationary (R7 stage 1) | 48³ / 424242 | ~10 min | `p19s_forced_stationary.json` |
| `20_forced_stationary_stage2.py` | №20 stage 2: Re-targeted calibration | 48³ × ladder / 424242 | ~85 min (resumable) | `p20t_forced_stationary_stage2.json` |
| `21_natural_forcing.py` | №21 natural-forcing response | 48³ × 4 profiles / 424242 | ~2 h (resumable) | `p21u_natural_forcing.json` |
| `22_inferential_reaudit.py` | №22 the SE re-audit (atlas) | pinned rows / 20261222 | ~20 s | `p22x_inferential_reaudit.json` |
| `23_even_channel_decomposition.py` | №23 even channel (atlas) | pinned rows | seconds | `p23x_even_channel.json` |
| `24_turnover_universality.py` | №24 turnover roots (atlas, stage A) | pinned fits | seconds | `p24x_turnover_universality.json` |
| `25_identifiability_budget.py` | №25 identifiability budget (atlas) | pinned rows | seconds | `p25x_identifiability_budget.json` |
| `26_lemniscate_track.py` | №26 the wave device on 8 lemniscates | 9 curves × 480 steps / 20261226 | ~3 min | `p26x_lemniscate_track.json` |
| `atlas_check.py` | the atlas machine check | pinned protocols | seconds | exit code (41/41 checks) |
| `make_fig26.py` | fig26 (the audit figures) | pinned p26x | seconds | `../assets/fig26_*.{png,svg}` (EN+RU) |

> The resumable runners (№13, №14, №16, №17, №20, №21) accept
> `--budget SECONDS` and continue from their checkpoint files (or the
> per-profile completion state) on the next invocation.

## 🖌️ The three generation layers

| Layer | Produces | Reads | DNS re-run? | Pinned? |
|---|---|---|---|---|
| `make_figures.py` | `assets/fig1–fig20` (PNG + SVG, EN + RU) | `data/*.json` only | never | ❌ not pinned |
| `make_gifs.py` | `assets/gif1–gif12` (EN + RU) | `data/*.json` + the pinned DNS trajectory | **yes** (replays seed 424242) | ❌ not pinned |
| `make_gifs_v2.py` | `assets/gif13–gif20` (EN + RU) | `data/*.json` only | **never** | ❌ not pinned |

Both GIF layers and the figure layer re-assert `b = 1/(4π + 2√3)` against
every protocol they read, at startup. They add **no numbers of their own** —
they visualize the pinned ones.

## 🔒 The pinning policy

Each protocol in `data/` records the SHA-256 of the exact file in this
folder that produced it (`integrity.sha256_of_code`). The verified mapping:

```text
p1a → 01_audit_kappa.py          p2b → 02_b_response_experiment.py
p3c → 03_joint_universality.py   p4d → 04_dns_unified_functional.py
… (18 mappings, all verified)    p18r → 18_control_b_nulls.py
```

**Therefore: never edit a study script casually.** A byte change breaks the
honesty chain and requires a re-run + a new protocol. The two historical
gate corrections are documented in the protocols themselves
(`first_design_record` in №11 and №12).

The frozen per-study packages [`no2/`], [`no3/`], [`no4/`]
keep the original research state of the first three studies; `make
check-duplicates` asserts the frozen copies cannot drift from the canonical
files (the one intended difference — `01_audit_kappa.py` vs `no2/` — is
documented right in the `check-duplicates` target).

## 🚀 Running

```bash
# the fast path (seconds): the bitwise-stable studies
make studies-fast        # №10 + №15 + №18, diffed against the pinned JSONs

# the full ladder (hours): every study, in order
make studies

# only the figures / animations
make figures             # fig1–fig20 (EN + RU)

# everything the CI would check
make verify && make selftest && make test
```

## 🧾 Dependencies

* NumPy — the studies (`requirements.txt` pins the producing version;
  `requirements-min.txt` is the floor; `../environment.lock.txt` records the
  producing environment).
* Matplotlib + Pillow — the figure/GIF layers only.
* Nothing else. No network, no environment variables
  (one optional exception: №1 accepts `B_BRIDGE_RESULTS` pointing at the
  master-track results directory for its *rerun* mode; the pinned protocol
  `data/p1a_kappa_audit.json` is committed here).

## 🧪 Self-checks inside the folder

| Check | Command | Expectation |
|---|---|---|
| bitwise stability of the fast studies | `make studies-fast` | byte-identical JSONs |
| frozen copies cannot drift | `make check-duplicates` | `OK identical: …` |
| figure determinism | `pytest ../tests/test_figures_determinism.py` | pass |
| protocols match schema | `pytest ../tests/test_registry_schema.py` | pass |
