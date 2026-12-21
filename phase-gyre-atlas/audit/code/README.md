<div align="center">

<img src="../../brand/modules/audit-avatar.svg" alt="audit" width="112"/>

# 🛡 `audit/code/`

### **the audit engines**

<kbd>12 files</kbd> <kbd>164.5 KB</kbd> <kbd>audit</kbd>

⬆ [code/](../README.md) · ⬆⬆ [audit/](../../README.md) · ⬆⬆ [Atlas](../../README.md)

</div>

---

> Everything the audit re-derives on its own: the number cross-checks, an independent `B_θ` implementation (laws G1–G7), the braking-law and real-physics proofs, the misalignment sweep and response-surface figures, the mesh kit and the scifi 3-D engine. Each script prints its own PASS/FAIL ledger; no network, no RNG beyond pinned seeds.

## Inventory

| file | size | what it is |
|---|---:|---|
| [`braking_law_proof.py`](braking_law_proof.py) | 18.4 KB | braking_law_proof — numerical companion to the proof of the braking law |
| [`compare_protocols.py`](compare_protocols.py) | 8.9 KB | Phase-Gyre Atlas — protocol comparator. |
| [`creative_lab.py`](creative_lab.py) | 33.0 KB | creative_lab — the creative annex of the Phase-Gyre Atlas. |
| [`crosscheck_numbers.py`](crosscheck_numbers.py) | 10.0 KB | Phase-Gyre Atlas — headline-number cross-check. |
| [`independent_btheta.py`](independent_btheta.py) | 18.2 KB | Phase-Gyre Atlas — INDEPENDENT verification of the B_theta laws. |
| [`make_sweep_figure.py`](make_sweep_figure.py) | 1.6 KB | Figure: the misalignment sweep (new experiment) + reproduction summary. |
| [`meshkit.py`](meshkit.py) | 15.7 KB | meshkit — tiny mesh toolkit for the Phase-Gyre creative pack. |
| [`real_physics_proof.py`](real_physics_proof.py) | 18.7 KB | real_physics_proof — the real-physics companion of the braking law. |
| [`rerun_engine.py`](rerun_engine.py) | 4.5 KB | Phase-Gyre Atlas — protocol reproduction runner. |
| [`scifi_engine.py`](scifi_engine.py) | 22.0 KB | scifi_engine — a large-scale 3D engine for the braking-law proof. |
| [`verify_checksums.py`](verify_checksums.py) | 10.9 KB | Phase-Gyre Atlas — provenance & integrity audit. |

## Where this sits in the atlas

```mermaid
flowchart LR
    N0["audit"]
    N1["<b>code</b><br/>you are here"]
    N0 --> N1
    N0 --> AT["Phase-Gyre Atlas"]
    classDef root fill:#0B0F1A,stroke:#F7B733,stroke-width:2px,color:#F7B733;
    classDef mid fill:#1E293B,stroke:#94A3B8,stroke-width:1.5px,color:#F1F5F9;
    classDef this fill:#2EA043,stroke:#0B0F1A,stroke-width:2.5px,color:#0B0F1A,font-weight:bold;
    class N0 root
    class N1 this
    class AT root
```

---

<div align="center">

⬆ [code/](../README.md) · ⬆⬆ [audit/](../../README.md) · ⬆⬆ [Atlas](../../README.md)

</div>
