# pygyre.figures — matplotlib diagnostic figures (metrics panel, spectrum,
# Q–R scatter), the offline counterpart of the archive's make_figures.py.

from __future__ import annotations

import numpy as np

from .render_font import configure_matplotlib

METRIC_KEYS_D = [
    ("Omega", "Ω(t), энстрофия / enstrophy"),
    ("wmax", "‖ω‖∞(t)"),
    ("I_BKM", "I_BKM(t) = ∫‖ω‖∞ dt"),
    ("E", "E(t), энергия / energy"),
    ("asym", "циклон/антициклон asym(t)"),
    ("eps_nu", "ε_ν(t) = 2νΩ"),
]


def metrics_panel(summary, out_png, title=""):
    configure_matplotlib()
    import matplotlib.pyplot as plt

    ts = summary["timeseries"]
    keys = [(k, lab) for k, lab in METRIC_KEYS_D if k in ts]
    n = len(keys)
    fig, axes = plt.subplots(2, 3, figsize=(13, 7.2), constrained_layout=True)
    axes = axes.ravel()
    for ax, (k, lab) in zip(axes, keys):
        ax.plot(ts["t"], ts[k], lw=1.8, color="#1f77b4")
        ax.set_xlabel("t"); ax.set_ylabel(lab, fontsize=9)
        ax.grid(alpha=0.3)
    for ax in axes[n:]:
        ax.axis("off")
    if title:
        fig.suptitle(title, fontsize=12)
    fig.savefig(out_png, dpi=140)
    plt.close(fig)
    return out_png


def spectrum_figure(summary, out_png, title=""):
    configure_matplotlib()
    import matplotlib.pyplot as plt

    spec = summary.get("spectrum") or {}
    ks, ek = spec.get("k", []), spec.get("E_k", [])
    if not ks:
        return None
    ks, ek = np.asarray(ks, float), np.asarray(ek, float)
    mask = ek > 0
    fig, ax = plt.subplots(figsize=(6.4, 4.6), constrained_layout=True)
    ax.loglog(ks[mask], ek[mask], "o-", ms=4, lw=1.6, color="#d95f02", label="E(k) при пике Ω")
    kk = np.linspace(ks[mask].min(), ks[mask].max(), 50)
    ax.loglog(kk, ek[mask][2] * (kk / ks[mask][2]) ** (-5.0 / 3.0), "--", lw=1.1,
              color="gray", label="k^-5/3")
    ax.set_xlabel("k (|k̂|)"); ax.set_ylabel("E(k)")
    ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=9)
    if title:
        ax.set_title(title, fontsize=11)
    fig.savefig(out_png, dpi=140)
    plt.close(fig)
    return out_png


def qr_scatter(Q, R, out_png, title="", max_points=20000):
    configure_matplotlib()
    import matplotlib.pyplot as plt

    q = np.asarray(Q).ravel()
    r = np.asarray(R).ravel()
    if q.size > max_points:
        idx = np.random.default_rng(0).choice(q.size, max_points, replace=False)
        q, r = q[idx], r[idx]
    D = 6.75 * r**2 + q**3
    fig, ax = plt.subplots(figsize=(6.0, 5.2), constrained_layout=True)
    ax.scatter(r, q, c=np.sign(D), cmap="coolwarm", s=4, alpha=0.5, vmin=-1, vmax=1)
    ax.set_xlabel("R = −det A"); ax.set_ylabel("Q = −½ tr A²")
    ax.set_ylim(np.percentile(q, 0.5), np.percentile(q, 99.5))
    ax.grid(alpha=0.3)
    if title:
        ax.set_title(title, fontsize=11)
    fig.savefig(out_png, dpi=140)
    plt.close(fig)
    return out_png
