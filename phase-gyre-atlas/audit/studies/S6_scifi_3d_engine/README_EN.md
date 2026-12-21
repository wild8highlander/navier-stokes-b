<div align="center">

<img src="../../../brand/modules/studies-avatar.svg" alt="studies" width="112"/>

</div>

# S6 · Full-scale 3D engine of the proof + sci-fi 3D video (EN)

**Real physics only.** Sci-fi is the *style* (neon, depth, starfield) —
but every curve, every particle and every number comes from the
Navier–Stokes equations and exact solutions: Biot–Savart, the Kirchhoff
triad, the capture cycle P = (4π+2√3)R, Lamb–Oseen.

---

## What is here

| File | What it is |
|---|---|
| `../../code/scifi_engine.py` | the 3D engine (numpy HDR renderer + physics); generates video and stills |
| `../../models3d/scifi_video/phase_gyre_scifi.mp4` | sci-fi 3D video 960×540, 24 fps, 44 s, 5 scenes |
| `../../models3d/scifi_video/phase_gyre_scifi.gif` | GIF preview |
| `../../models3d/scifi_video/still_*.png` | 30 key frames |
| `../../models3d/scifi_engine/index.html` | INTERACTIVE in-browser 3D engine (offline): drag-orbit, zoom, scenes, live HUD with the law |

## Scenes (all real physics)

1. **Kirchhoff triad** — three vortices Γ in an equilateral triangle, the
   exact Euler solution: Ω = Γ/(2πR²) = 0.15915. Particles are integrated
   from the Biot–Savart field (RK2), rigidity 5.6e-15.
2. **Capture cycle** — P = (4π+2√3)R = 16.0305 R, b = R/P = 0.0623812,
   θ_b = 3.5765°, decrement 0.194760 % of vorticity per cycle;
   live counter Ω_n/Ω₀ = cosⁿθ_b.
3. **Lamb–Oseen spin-down × the brake** — exact NS solution:
   c(t) = √(c₀² + 4νt), Ω(t) = Ω₀·c₀²/(c₀² + 4νt); water ν = 1.004e-6,
   air ν = 1.516e-5 m²/s; 3 cm core → 260 s.
4. **Carriers** — tornado, cyclone, eddy, Langmuir: one law;
   the medium enters only through its clock T = L/U.
5. **The full law** — Ω(t) = Ω₀·cosⁿ⁽ᵗ⁾θ_b·c₀²/(c₀² + 4νt).

## HUD (honest labels)

Every frame carries: b = 1/(4π+2√3) = 0.0623812, θ_b = 3.5765°,
0.194760 %/cycle. Not a single invented number — only the S4/S5 constants.

## Reproducing

```bash
cd code
python3 scifi_engine.py          # full render (~5 min): mp4 + gif + 30 stills
python3 scifi_engine.py --fast   # quick (0.75×, 12 fps, ~2 min)
```

Interactive engine: open `models3d/scifi_engine/index.html` in a browser
(fully offline, everything embedded). Drag = orbit, wheel = zoom,
buttons switch scenes.

## Honesty

- "Sci-fi" refers to style only (neon, glow, grid, stars).
- No trajectory is drawn "for beauty": Biot–Savart flow, RK2 integration,
  capture-cycle geometry — all from S4/S5.
- Scene captions carry numbers, not metaphors.
