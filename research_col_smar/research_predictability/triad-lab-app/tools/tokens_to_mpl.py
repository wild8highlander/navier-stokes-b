#!/usr/bin/env python3
"""The Python side of the single design source (advisor point 1).

`design/tokens.json` drives the console AND the matplotlib figure pipeline.
Import this module from make_figures.py and call `apply()` once: rcParams
(fonts, sizes, grid, spines) and the named palette resolve from the same
file the web console is generated from, so a figure and a screenshot of the
console are recognizably the same project.

Usage
-----
    import tokens_to_mpl as tokens
    tokens.apply()                       # rcParams + palette from tokens.json
    C = tokens.P                         # named colors: C["raw"], C["amber"], ...
    fig, ax = plt.subplots()
    ax.plot(x, y, color=C["b"], linestyle=tokens.LS["b"])
    tokens.save(fig, "tower", png=True, svg=True)   # consistent dpi/quality

Nothing here computes physics; this file is display-only and dependency-free
beyond matplotlib/numpy.
"""

from __future__ import annotations

import json
import os
import sys

import matplotlib.pyplot as plt

_HERE = os.path.dirname(os.path.abspath(__file__))
_TOKENS_PATH = os.path.normpath(os.path.join(_HERE, "..", "design", "tokens.json"))

with open(_TOKENS_PATH, "r", encoding="utf-8") as fh:
    T = json.load(fh)

# ------------------------------------------------------------------
# The named palette (dark theme is the figure default: figures live on
# slate backgrounds in the README; pass theme="paper" for print figures).
# ------------------------------------------------------------------


def palette(theme: str = "dark") -> dict[str, str]:
    src = T["palette"][theme]
    return {
        "bg": src["bg"],
        "surface": src["surface"],
        "surface2": src["surface2"],
        "fg": src["fg"],
        "muted": src["muted"],
        "subtle": src["subtle"],
        "line": src["line"],
        "accent": src["accent"],
        "raw": src["raw"],
        "amber": src["amber"],
        "pass": src["pass"],
        "fail": src["fail"],
    }


P = palette("dark")
P_PAPER = palette("paper")

# The two voices of the theory, with the colorblind alternates (Okabe-Ito)
# and the dash code that goes with them: shapes change with the colors.
LS = {"raw": T["colorblind"]["dashRaw"] or "-", "b": T["colorblind"]["dashB"] or "-"}
P_COLORBLIND = {
    "raw": T["colorblind"]["raw"],
    "b": T["colorblind"]["b"],
    "pass": T["colorblind"]["pass"],
    "fail": T["colorblind"]["fail"],
}

# The diverging vorticity ramp (slate-blue -> paper -> amber), linearly
# sampled from the OKLab-interpolated stops the console uses.
FIELD_STOPS = T["field"]["stops"]


def field_cmap(n: int = 256):
    """A matplotlib LinearSegmentedColormap over tokens.field.stops."""
    from matplotlib.colors import LinearSegmentedColormap

    return LinearSegmentedColormap.from_list("triad-field", FIELD_STOPS, N=n)


# The stack visuals: the K-tint endpoints shared with the web tower.
K_TINT_LOW = T["stack"]["kTintLow"]
K_TINT_HIGH = T["stack"]["kTintHigh"]


def k_tint(k: float, k_lo: float = 0.7, k_hi: float = 1.6) -> str:
    """Mix the K-tint endpoints the same way the console's tower does."""
    t = max(0.0, min(1.0, (k - k_lo) / (k_hi - k_lo)))
    a = _hex(K_TINT_LOW)
    b = _hex(K_TINT_HIGH)
    return "#{:02x}{:02x}{:02x}".format(
        *(round(a[i] + (b[i] - a[i]) * t) for i in range(3))
    )


def _hex(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


# ------------------------------------------------------------------
# rcParams: the figure discipline of tokens.plot (captions >= 12px etc.)
# ------------------------------------------------------------------


def apply(theme: str = "dark", colorblind: bool = False) -> None:
    src = T["palette"][theme]
    plot = T["plot"]
    fonts = T["fonts"]
    plt.rcParams.update(
        {
            "font.family": fonts["sans"]["family"],
            "font.size": plot["tickFontSize"] + 0.5,
            "axes.titlesize": plot["labelFontSize"] + 2,
            "axes.labelsize": plot["labelFontSize"],
            "xtick.labelsize": plot["tickFontSize"],
            "ytick.labelsize": plot["tickFontSize"],
            "legend.fontsize": plot["tickFontSize"],
            "figure.dpi": 150,
            "svg.fonttype": "none",
            "axes.grid": True,
            "grid.alpha": plot["gridOpacity"],
            "grid.color": src["line"],
            "axes.edgecolor": src["lineStrong" if "lineStrong" in src else "line"],
            "axes.labelcolor": src["muted"],
            "xtick.color": src["subtle"],
            "ytick.color": src["subtle"],
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.facecolor": src["bg"],
            "axes.facecolor": src["surface"],
            "text.color": src["fg"],
        }
    )
    global P, LS  # noqa: PLW0603 - the module-level voice of the current theme
    P = palette(theme)
    if colorblind:
        P = {**P, **P_COLORBLIND}


def save(fig: plt.Figure, name: str, out_dir: str = ".", png: bool = True, svg: bool = True) -> None:
    """Save with the project's conventions: 150 dpi PNG + vector SVG."""
    os.makedirs(out_dir, exist_ok=True)
    if png:
        fig.savefig(os.path.join(out_dir, f"{name}.png"), dpi=150)
    if svg:
        fig.savefig(os.path.join(out_dir, f"{name}.svg"))


if __name__ == "__main__":
    apply()
    print("tokens applied:", _TOKENS_PATH)
    print("palette:", ", ".join(f"{k}={v}" for k, v in P.items()))
    print("voices:", LS, "| colorblind:", P_COLORBLIND["raw"], P_COLORBLIND["b"])
    sys.exit(0)
