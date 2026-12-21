<div align="center">

<img src="../../brand/modules/models3d-avatar.svg" alt="models3d" width="112"/>

# 🗿 `audit/models3d/`

### **the gyre made tangible — OBJ · STL · viewer · scifi engine**

<kbd>3 files</kbd> <kbd>5.1 KB</kbd> <kbd>models3d</kbd>

⬆ [models3d/](../README.md) · ⬆⬆ [audit/](../../README.md) · ⬆⬆ [Atlas](../../README.md)

</div>

---

> The 3-D wing of the pack: printable surfaces and solid meshes of the phase-gyre geometry, a self-contained three.js viewer, the scifi render engine and its frame store. Open [`viewer/index.html`](viewer/index.html) to spin the models, or [`scifi_engine/index.html`](scifi_engine/index.html) for the animated cut.

## Inventory

| file | size | what it is |
|---|---:|---|
| [`build_info.json`](build_info.json) | 1.8 KB | how the models were built |
| [`models_manifest.json`](models_manifest.json) | 1.4 KB | the manifest of every model asset |

## The rooms

| room | what it holds |
|---|---|
| [`obj/`](obj/README.md) | the OBJ surfaces of the gyre geometry |
| [`stl/`](stl/README.md) | the STL solids — print-ready |
| [`renders/`](renders/README.md) | ten rendered stills of the models |
| [`viewer/`](viewer/README.md) | the offline three.js viewer (`index.html`) |
| [`scifi_engine/`](scifi_engine/README.md) | the WebGL cut-scene engine (`index.html`) |
| [`scifi_video/`](scifi_video/README.md) | the rendered scifi animation: GIF + 30 frames |

## Where this sits in the atlas

```mermaid
flowchart LR
    N0["audit"]
    N1["<b>models3d</b><br/>you are here"]
    N0 --> N1
    N0 --> AT["Phase-Gyre Atlas"]
    classDef root fill:#0B0F1A,stroke:#F7B733,stroke-width:2px,color:#F7B733;
    classDef mid fill:#1E293B,stroke:#94A3B8,stroke-width:1.5px,color:#F1F5F9;
    classDef this fill:#C084FC,stroke:#0B0F1A,stroke-width:2.5px,color:#0B0F1A,font-weight:bold;
    class N0 root
    class N1 this
    class AT root
```

---

<div align="center">

⬆ [models3d/](../README.md) · ⬆⬆ [audit/](../../README.md) · ⬆⬆ [Atlas](../../README.md)

</div>
