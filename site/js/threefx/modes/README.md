# threefx/modes — the extended 3D-laboratory scenes

One module per scene of the laboratory's second wave. Each exports a
factory `create(scene, env) → handle` with:

- `id`, `icon` (inline SVG path), `framing` (camera framing for the
  mode transition);
- `group` — a `THREE.Group` added to the laboratory scene;
- `update(h, t)` — one frame: advances the REAL solver behind the
  scene (never an analytic fake) and refreshes geometry/colours;
- `onShow` / `onHide` — pointer-interactive hooks;
- `dispose` — geometry/material cleanup.

| module | physics behind it |
|---|---|
| `ocean.js` | JONSWAP spectrum → GPU Gerstner surface, FFT capillary–gravity ripple patch (exact ω(k)), Saint-Venant beach run-up, the real KdV solver for internal solitons (`../../physics/ocean.js`, `../../physics/kdv.js`) |
| `karman.js` | 2D pseudo-spectral Navier–Stokes with volume penalization, Re = 100 — Strouhal/lift/drag from the penalization force (`../../physics/karman.js`) |
| `benard.js` | 3D spectral Boussinesq convection: plumes mix the cell, the stratification decays (`../../physics/benard3d.js`) |
| `splash.js` | Cossali splash parameter K = We·Oh⁻⁰·⁴, crown + RT cusps + Worthington jet (`../../physics/splash.js`) |
| `channel.js` | log-law mean + divergence-free SEM calibrated to MKM99 fits (`../../physics/channel.js`) |

Registered by `../lab3d-extra.js`; the mode buttons and HUD rows are
wired in `../../sections/lab3d.js`.
