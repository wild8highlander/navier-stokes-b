<div align="center">

# 🗐 docs/ — forge-layer theory (P7 METHODFORGE)

### **Bilingual documents: the full derivation of the GENA method generator and methods F01–F14**

[![RU](https://img.shields.io/badge/methodforge_theory_RU-40_KB-0969DA?style=flat-square)](#methodforge_theory_RUmd)
[![EN](https://img.shields.io/badge/methodforge_theory_EN-27_KB-0969DA?style=flat-square)](#methodforge_theory_ENmd)

[⬅ Lab README](../README.md) · [⚒ forge](../forge/README.md) · [📐 theory](../theory/README.md)

</div>

---

## 📄 Folder contents

| file | language | size | about |
|---|---|---|---|
| [methodforge_theory_RU.md](methodforge_theory_RU.md) | Russian | 40 KB (~490 lines) | full document: P7 method engine, all sections §0–§9 |
| [methodforge_theory_EN.md](methodforge_theory_EN.md) | English | 27 KB | the same document in English (mirrored structure) |

Both documents correspond to the module [forge/p7_methodforge.py](../forge/p7_methodforge.py)
(version 2.0.0-forge) and the protocol [forge/methodforge_protocol.json](../forge/methodforge_protocol.json):
every number in the documents is recomputed by the module or fixed in the protocol.

---

<a id="methodforge_theory_RUmd"></a>

## 🇷🇺 methodforge_theory_RU.md — section map

| section | content |
|---|---|
| **§0. What this document is** | the TRX-13 → P7 discipline: "scan — theory", off-tests, DENSIFY, two registers, registration audit |
| **§1. The five method-engine operations (GENA)** | O1 LIMIT · O2 OFF-TEST · O3 DENSIFY · O4 COUPLE · O5 CONVEXIFY — a table of operations with examples; the V44 quota (each operation ≥ 2 methods); honest novelty framing |
| **§2. ROST-FORGE layer** | §2.1 barrier spectroscopy (F01, V45): the M1 equation √C_K·ξ^(2/3)·e^(−βξ²) = ξ², the universal ξ\* = 0.5945025 (spread 3.3e-16); §2.2 the Π(k) spectrum (F02–F03, V46–V47); then the DNS front and the valve (F04–F06) |
| **§3. MERA-FORGE layer** | the spread-skill controller (F07/F08), the probe quality axis (F09), second-order CAPE drift (F10), the CRPS→value coupling (F11) |
| **§4. ANTIGRAD-FORGE layer** | the heterogeneous-loss law — the "Jensen tax on seeding" (F12), the sweep over likelihood families (F13), the budget theorem (F14) |
| **§5. Generator meta-gates** | V43 (the register is complete and executable), V44 (census of operations) |
| **§6. Registration audit** | every refuted check draft is cited (e.g., the monotone F11 draft, falsified by a scan) |
| **§7. Protocol and reproducibility** | JSON protocol, seed, grids, how to regenerate |
| **§8. Limitations** | what remains provisional, where the DNS context applies |
| **§9. References** | literature: Murphy 1977, Richardson 2000, Hersbach 2000, Talagrand & Vautard 1997, TRX-13, P6 |

---

<a id="methodforge_theory_ENmd"></a>

## 🇬🇧 methodforge_theory_EN.md — brief map

The English version mirrors this structure (§0–§9), so only the differences and
anchors are given here: the sections carry the same headings ("The five GENA operations",
"ROST-FORGE layer", "MERA-FORGE layer", "ANTIGRAD-FORGE layer", "Meta-gates",
"Registration audit", "Protocol & reproducibility", "Limitations", "References"); the
M1, Π(k) and η(s) formulas and the tolerance-band tables are identical verbatim.

---

## 🔗 How the documents tie into the rest

```text
docs/methodforge_theory_RU.md ──describes──▶ forge/p7_methodforge.py
                │                                   │
                │ is verified                        │ is verified
                ▼                                   ▼
      forge/methodforge_protocol.json      gates V43–V58 (+ the lab's L13 hook)
```

- the §2–§4 numbers = measurements recomputed by `python3 forge/p7_methodforge.py --self-test`;
- method bands = the `"band"` rows of the module's `METHODS` register;
- protocol = [methodforge_protocol.json](../forge/methodforge_protocol.json) (overwritten by `--self-test --protocol ...`);
- related theory (no forge): [../theory/unified_theory_RU.md](../theory/unified_theory_RU.md).

<div align="center">

**2 documents · 2 languages · 1 module · 0 number discrepancies**

[⬅ Lab README](../README.md) · [⚒ forge](../forge/README.md) · [📐 theory](../theory/README.md)

</div>
