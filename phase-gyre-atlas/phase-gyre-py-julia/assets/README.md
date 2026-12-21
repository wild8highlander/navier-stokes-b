<div align="center">

<img src="../../brand/modules/phases-avatar.svg" alt="phases" width="112"/>

# 📚 `phase-gyre-py-julia/assets/`

### **the benchmark charts + the 3-D suite**

<kbd>9 files</kbd> <kbd>2.5 MB</kbd> <kbd>phases</kbd>

⬆ [assets/](../README.md) · ⬆⬆ [phase-gyre-py-julia/](../../README.md) · ⬆⬆ [Atlas](../../README.md)

</div>

---

> The performance and accuracy figures of the two native engines, drawn from the pinned numbers of [BENCHMARKS.md](../BENCHMARKS.md): the 32³ parity baseline, the N-scaling of the rFFT path and the energy budget residual per time integrator — plus the 3-D suite: `|ω|` isosurface renders and full-turn rotations of the archived peak fields.

## Inventory

| file | size | what it is |
|---|---:|---|
| [`accuracy.svg`](accuracy.svg) | 10.9 KB | the budget residual per scheme (rk2_if / rk3 / rk4) |
| [`benchmarks-32.svg`](benchmarks-32.svg) | 13.1 KB | the 32³ parity baseline — wall clock per engine |
| [`scaling.svg`](scaling.svg) | 15.7 KB | ms/step vs grid N — rFFT vs full FFTN |
| [`render-dipole-3d.png`](render-dipole-3d.png) | 370.3 KB | the archived `64³` dipole peak — \|ω\| isosurface (Ro 0.6, pulsed BKM) |
| [`render-tg-3d.png`](render-tg-3d.png) | 507.1 KB | the archived `32³` Taylor–Green peak — \|ω\| isosurface (Re 1000, BKM `g = 0.5`) |
| [`render-forced-3d.png`](render-forced-3d.png) | 600.0 KB | the archived `64³` forced stratified + brake peak — \|ω\| isosurface |
| [`dipole-3d-rotation.gif`](dipole-3d-rotation.gif) | 419.5 KB | the dipole peak rotating through a full turn |
| [`tg-3d-rotation.gif`](tg-3d-rotation.gif) | 604.2 KB | the Taylor–Green peak rotating through a full turn |


## The charts

![the 32³ parity baseline](benchmarks-32.svg)

![the N-scaling of the rFFT path](scaling.svg)

![the budget residual per scheme](accuracy.svg)

## The 3-D suite

| the render | the rotation |
|---|---|
| ![the archived dipole peak](render-dipole-3d.png) | ![the dipole peak rotating](dipole-3d-rotation.gif) |
| ![the Taylor–Green peak](render-tg-3d.png) | ![the Taylor–Green peak rotating](tg-3d-rotation.gif) |
| ![the forced peak](render-forced-3d.png) | — |

*Every surface is the `vorticity_magnitude` array of the bundle's `vorticity_peak.vti`; each rotation is the same isosurface under a full turn.*

## Where this sits in the atlas

```mermaid
flowchart LR
    N0["phase-gyre-py-julia"]
    N1["<b>assets</b><br/>you are here"]
    N0 --> N1
    N0 --> AT["Phase-Gyre Atlas"]
    classDef root fill:#0B0F1A,stroke:#F7B733,stroke-width:2px,color:#F7B733;
    classDef mid fill:#1E293B,stroke:#94A3B8,stroke-width:1.5px,color:#F1F5F9;
    classDef this fill:#F7B733,stroke:#0B0F1A,stroke-width:2.5px,color:#0B0F1A,font-weight:bold;
    class N0 root
    class N1 this
    class AT root
```

---

<div align="center">

⬆ [assets/](../README.md) · ⬆⬆ [phase-gyre-py-julia/](../../README.md) · ⬆⬆ [Atlas](../../README.md)

</div>
