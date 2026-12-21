<div align="center">

<img src="../../../brand/modules/audit-avatar.svg" alt="audit" width="112"/>

# 🛡 `audit/audit/pinned/`

### **the canonical protocols (byte-pinned)**

<kbd>9 files</kbd> <kbd>266.5 KB</kbd> <kbd>audit</kbd>

⬆ [pinned/](../README.md) · ⬆⬆ [audit/](../../README.md) · ⬆⬆⬆ [audit/](../../../README.md) · ⬆⬆⬆ [Atlas](../../../README.md)

</div>

---

> The pinned protocol JSONs of the atlas: every gate, every constant, every pinned value. These bytes are the diff targets of the audit — SHA-256 for each file is recorded in the atlas MANIFEST.

## Inventory

| file | size | what it is |
|---|---:|---|
| [`creative-atlas-p34en.protocol.json`](creative-atlas-p34en.protocol.json) | 22.3 KB |  |
| [`dynamical-brake.protocol.json`](dynamical-brake.protocol.json) | 18.3 KB |  |
| [`frenet-torsion.protocol.json`](frenet-torsion.protocol.json) | 17.0 KB |  |
| [`proj-lamb-delta.protocol.json`](proj-lamb-delta.protocol.json) | 24.6 KB |  |
| [`real-cascade.protocol.json`](real-cascade.protocol.json) | 73.1 KB |  |
| [`real-gyre.protocol.json`](real-gyre.protocol.json) | 25.7 KB |  |
| [`response-spectrum.protocol.json`](response-spectrum.protocol.json) | 21.6 KB |  |
| [`transport-audit.protocol.json`](transport-audit.protocol.json) | 60.6 KB |  |


## The shelf

| protocol | gates | verdict source |
|---|---|---|
| [`creative-atlas-p34en.protocol.json`](creative-atlas-p34en.protocol.json) — creative-atlas-p34en.protocol.json | — | |
| [`dynamical-brake.protocol.json`](dynamical-brake.protocol.json) — The dynamical brake test: the B_theta_b twin under the pinned engine (R13b executed) | — | |
| [`frenet-torsion.protocol.json`](frenet-torsion.protocol.json) — The 3-D torsion channel: does the b-rotation track the Frenet frame exactly? | ?/? pass · 0 filed | |
| [`proj-lamb-delta.protocol.json`](proj-lamb-delta.protocol.json) — proj-lamb-delta.protocol.json | 8/10 pass · 2 filed | |
| [`real-cascade.protocol.json`](real-cascade.protocol.json) — The response spectrum of the phase rotation on the real cascade | — | |
| [`real-gyre.protocol.json`](real-gyre.protocol.json) — P35EN · Plate Ⅷ · THE REAL GYRE — the field expedition | 10/10 pass · 0 filed | |
| [`response-spectrum.protocol.json`](response-spectrum.protocol.json) — The response spectrum of the phase rotation: exact shields, a near-shield, and the cubic channel | ?/? pass · 0 filed | |
| [`transport-audit.protocol.json`](transport-audit.protocol.json) — The transport audit of the phase rotation on the real cascade | — | |

## Where this sits in the atlas

```mermaid
flowchart LR
    N0["audit"]
    N1["audit"]
    N2["<b>pinned</b><br/>you are here"]
    N0 --> N1
    N1 --> N2
    N0 --> AT["Phase-Gyre Atlas"]
    classDef root fill:#0B0F1A,stroke:#F7B733,stroke-width:2px,color:#F7B733;
    classDef mid fill:#1E293B,stroke:#94A3B8,stroke-width:1.5px,color:#F1F5F9;
    classDef this fill:#2EA043,stroke:#0B0F1A,stroke-width:2.5px,color:#0B0F1A,font-weight:bold;
    class N0 root
    class N1 mid
    class N2 this
    class AT root
```

---

<div align="center">

⬆ [pinned/](../README.md) · ⬆⬆ [audit/](../../README.md) · ⬆⬆⬆ [audit/](../../../README.md) · ⬆⬆⬆ [Atlas](../../../README.md)

</div>
