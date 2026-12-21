<div align="center">

<img src="../../brand/modules/cyclone-avatar.svg" alt="cyclone" width="112"/>
# 🧬 `Cyclone_3D_lab/src/`

### **the lab engines: solver, forecast layer, figures, video, lab generator**

<kbd>10 files</kbd> <kbd>161 KB</kbd> <kbd>Python 3 · JavaScript</kbd>


![10 files](https://img.shields.io/badge/10_files-161_KB-E4572E?style=flat-square&labelColor=0B0F1A)
[⬆ Cyclone_3D_lab](../README.md)

</div>

---

> Ten engines: `simulate_dns.py` — the 3-D pseudospectral Navier–Stokes solver
> with Coriolis force and the phase gyroscope `B_θ` (grid `32³`, 2/3 dealiasing,
> RK2 Heun); `dns_solver.js` — its faithful JavaScript port **plus the
> Taylor–Green pulsed-BKM family**, plus the Web-Worker shell that runs it
> inside the browser; `lab3d_engine.js` — the WebGL2 renderer (volume
> raymarching of the live vorticity field, PBR isosurfaces, the phase-gyroscope
> body, HDR bloom + ACES + FXAA); `forecast.js` — the forecast layer (surrogate
> / scaling / Q–R guard); `lab3d_template.html` — the bilingual page shell;
> `make_figures.py` — the four study figures; `render_video.py` — the
> 1280×720 video from the 3-D fields; `build_lab_3d.py` — the generator of the
> offline 3-D laboratories (RU + EN, one file each).

## Inventory

| file | size | role |
|---|---:|---|
| [`README.md`](README.md) | 4.9 KB | this file |
| [`build_lab_3d.py`](build_lab_3d.py) | 23.2 KB | generator of the offline 3-D labs (**both** physics families) |
| [`dns_solver.js`](dns_solver.js) | 49.7 KB | the archived solver in JavaScript (dipole + Taylor–Green) + the worker shell |
| [`forecast.js`](forecast.js) | 18.1 KB | the forecast layer: surrogate, scaling laws, Q–R guard |
| [`lab3d_engine.js`](lab3d_engine.js) | 51.0 KB | the WebGL2 renderer |
| [`lab3d_template.html`](lab3d_template.html) | 29.3 KB | the bilingual page shell (one template, two families) |
| [`make_figures.py`](make_figures.py) | 8.7 KB | the diagnostics / asymmetry / QR-spectrum figures |
| [`render_video.py`](render_video.py) | 8.8 KB | 1280×720 · 20 fps render from the 3-D \|ω\| fields |
| [`simulate_dns.py`](simulate_dns.py) | 18.4 KB | 3-D pseudospectral NS solver + Coriolis + phase gyroscope |
| [`verify_lab_3d.py`](verify_lab_3d.py) | 4.0 KB | runs the browser solver under Node and checks it against the pinned ledger |

## The 3-D laboratories, end to end

```bash
python3 src/build_lab_3d.py
# -> Cyclone_3D_lab/lab_3d/index.html + index_EN.html        (the dipole)
# -> Pulsed_BKM_study/lab_3d/index.html + index_EN.html      (Taylor–Green)
```

The generator inlines four sources into one self-contained file per language
and per family: the solver (`dns_solver.js`), the renderer
(`lab3d_engine.js`), the forecast layer (`forecast.js`) and the forecast
dataset (`Pulsed_BKM_study/data/forecast_dataset.json`, trimmed to the family
the page needs). The browser then steps the *same* solver the archive runs, in
a Web Worker, and renders the live 3-D vorticity field with a WebGL2
raymarcher — no CDN, no build step for the reader.

The physics family is a **build-time configuration**, not a fork:
`LAB_CONFIG_JSON` carries the regimes, the protocols, the metric set, the
horizon and the Q–R protocol of the page.

```mermaid
flowchart LR
    A["simulate_dns.py<br/>(Python, the archive)"] -->|"same equations"| B["dns_solver.js<br/>(JS port + worker)"]
    B --> C["WebGL2 volume<br/>(lab3d_engine.js)"]
    C --> D["lab_3d/index.html<br/>+ index_EN.html"]
    E["data/dns_summary.json<br/>(pinned ledger)"] --> D
    F["Pulsed_BKM_study/data/<br/>forecast_dataset.json"] --> G["forecast.js"]
    G --> D
```

## The forecast layer

`forecast.js` turns the archive artefact into three predictions, all of them
explicit about their limits:

| mode | what it does | its honest limits |
|---|---|---|
| **surrogate** | interpolates an archived protocol family along its own axis (`Re` for Taylor–Green, `Ro` for the dipole) and returns the spread of the two bracketing runs as a band | it can only interpolate **inside** an archived family; outside the corridor it clamps and says so |
| **scaling** | the fitted power laws `Ω_peak ~ a·x^p` with the applicability bounds of the archive | a flat family has no exponent, and the law is shown as flat in that case |
| **Q–R guard** | the live invariants against the archived envelope (p99, the observed extremum, the vortex-stretching share) | it compares **only** the statistic measured with the archive's own protocol and normalisation |

## Verification

```bash
python3 src/verify_lab_3d.py --all
```

Executes `src/dns_solver.js` (the file the browser runs) under Node and
compares all nine pinned runs against `data/dns_summary.json`:

```
                       run |    Omega_peak |     wmax_peak |         I_BKM |     asym_peak |    eps_nu_cum |  eps_gyre_cum
                   r060_ctrl | 7.92617/7.92617 | 29.5248/29.5248 | 79.3227/79.3227 | 1.5206/1.5206 | 0.030971/0.030971 | 0/0
              r060_const_bkm | 1.83229/1.83229 | 12.8641/12.8641 | 34.7915/34.7915 | 1.5091/1.5091 | 0.011631/0.011631 | 0.323698/0.323698
...
OK: 9 runs x 6 metrics match the pinned ledger (tol=0.0001)
```

The Taylor–Green twin of the browser solver is verified the same way by
`Pulsed_BKM_study/src/verify_tg_lab.js` against the twelve archived runs.

## Place in the atlas

```mermaid
flowchart LR
    A["<b>src/</b><br/>◄ you are here"]
    B["Cyclone_3D_lab"]
    C["Atlas"]
    A --> B
    B --> C
    classDef this fill:#E4572E,stroke:#0B0F1A,stroke-width:2.5px,color:#0B0F1A,font-weight:bold;
    classDef mid fill:#1E293B,stroke:#94A3B8,stroke-width:1.5px,color:#F1F5F9;
    classDef root fill:#0B0F1A,stroke:#F7B733,stroke-width:2px,color:#F7B733;
    class A this
    class B mid
    class C root
```

---

<div align="center">

[⬆ Cyclone_3D_lab](../README.md) · [⬆⬆ Atlas](../../README.md)

</div>
