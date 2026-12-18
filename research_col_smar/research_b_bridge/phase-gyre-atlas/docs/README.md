<div align="center">

# 📚 `docs/` — the atlas's own documentation

### **Five English study folders — the pure-English mirror of the upstream `docs/P28 … P32` — each one self-contained: study text, pinned protocol, figures, and its own two generators**

[⬆ Atlas README](../README.md) · [📜 MANIFEST](../MANIFEST.md)

[![Folders](https://img.shields.io/badge/folders-5_·_P28EN–P32EN-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#-the-map)
[![Gates](https://img.shields.io/badge/gates_54-53_pass_·_1_filed_·_0_failed-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-the-map)
[![Protocols](https://img.shields.io/badge/protocols-SHA--256_pinned-013243?style=for-the-badge&labelColor=0B0F1A)](#-the-map)

</div>

---

## 🧭 The map

| Folder | Plate · study | The question it answers | Headline verdict | Gates | Upstream twin |
|---|---|---|---|---|---|
| [`P28EN/`](P28EN/README.md) | **Ⅰ** · №28 — the response spectrum | Which invariants does `B_θ` preserve exactly, and where does the linear response live? | 2 exact shields + 1 near-shield + 1 cubic channel; Beltrami no-go | ✅ 14/14 | `docs/P28` |
| [`P29EN/`](P29EN/README.md) | **Ⅱ** · №29 — the Frenet torsion track | Does the rotation track the Frenet frame exactly under torsion? | YES — exact to `8.9·10⁻¹⁶`; no new leak | ✅ 7/7 | `docs/P29` |
| [`P30EN/`](P30EN/README.md) | **Ⅲ** · №30 — the real cascade | Do the shields survive real turbulence? | Exact shields survive; the enstrophy near-shield **BREAKS** (`−0.289`, 24/24) | ✅ 11/11 | `docs/P30` |
| [`P31EN/`](P31EN/README.md) | **Ⅳ** · №31 — the transport audit | What happens to `E(k)`, `Π(k)`, `ε`? | Core flux `−1.52 %` at `θ_b`, odd, brake-signed at probe level | ✅ 10/10 | `docs/P31` |
| [`P32EN/`](P32EN/README.md) | **Ⅴ** · №32 — the dynamical brake | Does an **evolved** rotated initial condition brake the cascade? | Yes: `Δε_odd = −1.80 %`, energy retained `+0.11 %`, 40× above decoherent floor | ✅ 11/12 · 🗂 DB10 filed | `docs/P32` |

The dependency chain of the five folders — read it as the arc of the whole
atlas:

```mermaid
flowchart LR
    A["P28EN · №28<br>the response spectrum<br>(synthetic fields)"]
    B["P29EN · №29<br>the Frenet torsion track<br>(wave device)"]
    C["P30EN · №30<br>the real cascade<br>(pinned P4 DNS)"]
    D["P31EN · №31<br>the transport audit<br>(probe level)"]
    E["P32EN · №32<br>the dynamical brake<br>(twin evolution)"]
    A -- "is the near-shield universal?" --> C
    B -- "exact-tracking language" --> C
    C -- "sensitivity is not braking" --> D
    D -- "probe brake-sign −1.52 %" --> E
    E -- "R13b executed" --> F["the brake is real,<br>odd, mirror-symmetric,<br>40× specific"]
```

## 📦 Inside every folder

Each `PXXEN/` folder carries the complete English edition of one study —
the same content, figure and pinned numbers as its upstream twin, plus its
own generators, exactly where the upstream folder has them:

| file | role | upstream counterpart |
|---|---|---|
| `README.md` | the study, edited pure English (question → laws → tables → gates → consequences) | `<N>_<topic>.md` + `_ru.md` |
| `protocolith_plateXX_*.py` | the **engine** that produces the pinned protocol | `<N>_<topic>.py` |
| `gyreforge_plateXX_*.py` | the **forge** that draws the plate figures (EN + RU variants) | `make_fig<N>.py` |
| `protocol/<slug>.protocol.json` | the pinned protocol — byte-identical to upstream | `p<N><x>_<topic>.json` |
| `figures/fig-plateXX-*.png/.svg` | the English figure, byte-identical to upstream | `fig<N>_<topic>.png/.svg` |

The engines resolve the module's pinned sources (the №2 operator, the №4
DNS engine, the №26 wave device) from the parent module's `code/`
directory automatically — override with `BB_BRIDGE_CODE=<path>`. Cross-study
dependencies stay explicit: `P31EN` and `P32EN` import the №30 study from
[`P30EN`](P30EN/), and `P32EN`'s DB1 gate reads №30's protocol read-only
from [`P30EN/protocol/`](P30EN/protocol/).

## ➕ Reproduction, one folder at a time

```bash
python3 phase-gyre-atlas/docs/P28EN/protocolith_plate01_spectrum.py   # №28 — fast audit
python3 phase-gyre-atlas/docs/P29EN/protocolith_plate02_torsion.py    # №29 — ~77 s
python3 phase-gyre-atlas/docs/P30EN/protocolith_plate03_cascade.py    # №30 — ~7 min (pinned DNS)
python3 phase-gyre-atlas/docs/P31EN/protocolith_plate04_transport.py  # №31 — ~6 min (pinned DNS)
python3 phase-gyre-atlas/docs/P32EN/protocolith_plate05_brake.py      # №32 — twin evolution

python3 phase-gyre-atlas/docs/P28EN/gyreforge_plate01_spectrum.py     # redraw any plate's figure
```

Every rerun is bitwise (gates R10 / T7 / RS11 / TN10 / DB2). Nothing of
the upstream repo was moved or deleted — see the
[MANIFEST](../MANIFEST.md) for the full carry-over ledger.
