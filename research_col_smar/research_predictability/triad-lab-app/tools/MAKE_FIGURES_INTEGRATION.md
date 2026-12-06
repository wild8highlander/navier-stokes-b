# Connecting `make_figures.py` to the same design tokens (advisor point 1)

`design/tokens.json` is the single visual source of truth. The console
compiles it into CSS (`npm run tokens`); matplotlib reads it through
`tools/tokens_to_mpl.py`. Three lines connect the Python figure pipeline:

```python
# make_figures.py — replace the hardcoded rcParams/palette block with:
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "triad-lab-app", "tools"))
import tokens_to_mpl as tokens

tokens.apply()                       # dark slate theme (the README face)
# tokens.apply(theme="paper")        # or the warm print theme
# tokens.apply(colorblind=True)      # Okabe-Ito voices + dash coding

C = tokens.P                         # named colors: C["raw"], C["amber"], C["pass"]...
```

Then delete the old `C1, C2, C3, C4 = "#B3541E", ...` palette line and draw
with the two voices of the theory:

```python
ax.plot(k, pi_raw, color=C["raw"], linestyle=tokens.LS["raw"], label="raw chain")
ax.plot(k, pi_b,   color=C["amber"], linestyle=tokens.LS["b"], label="b-protocol")
ax.set_facecolor(C["surface"]); fig.patch.set_facecolor(C["bg"])
tokens.save(fig, "spectrum", out_dir=ASSETS)
```

For vorticity fields use the shared diverging ramp (the console's OKLab
ramp, sampled at the same stops):

```python
im = ax.imshow(zeta, cmap=tokens.field_cmap(), vmin=-z, vmax=+z)
fig.colorbar(im, ax=ax, shrink=0.8)
```

For the tower figure, the glass tint by correction K comes from the same
endpoints the web tower uses: `tokens.k_tint(K_level)`.

What this fixes (the advisor's observation): the logo had a light palette,
the favicon a dark one, and the matplotlib figures their own colors. After
the swap, one JSON decides every color, font, radius, shadow, duration and
type size — from the PDF monograph to the console.
