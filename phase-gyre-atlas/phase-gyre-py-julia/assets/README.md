<div align="center">

<img src="../../brand/modules/phases-avatar.svg" alt="phases" width="112"/>

# 📚 `phase-gyre-py-julia/assets/`

### **the benchmark charts**

<kbd>4 files</kbd> <kbd>41.5 KB</kbd> <kbd>phases</kbd>

⬆ [assets/](../README.md) · ⬆⬆ [phase-gyre-py-julia/](../../README.md) · ⬆⬆ [Atlas](../../README.md)

</div>

---

> The performance and accuracy figures of the two native engines, drawn from the pinned numbers of [BENCHMARKS.md](../BENCHMARKS.md): the 32³ parity baseline, the N-scaling of the rFFT path and the energy budget residual per time integrator.

## Inventory

| file | size | what it is |
|---|---:|---|
| [`accuracy.svg`](accuracy.svg) | 10.9 KB | the budget residual per scheme (rk2_if / rk3 / rk4) |
| [`benchmarks-32.svg`](benchmarks-32.svg) | 13.1 KB | the 32³ parity baseline — wall clock per engine |
| [`scaling.svg`](scaling.svg) | 15.8 KB | ms/step vs grid N — rFFT vs full FFTN |


## The charts

![the 32³ parity baseline](benchmarks-32.svg)

![the N-scaling of the rFFT path](scaling.svg)

![the budget residual per scheme](accuracy.svg)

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
