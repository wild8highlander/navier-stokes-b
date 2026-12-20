# pygyre.render3d — self-contained interactive 3D lab HTML (Plotly) and
# the matplotlib fallback views.
#
# The HTML mirrors the offline labs of the archive (lab_3d/index.html):
#   * isosurface of |ω| at the peak/selected state,
#   * orthogonal |ω| slices,
#   * metric trajectories with the ARCHIVE FORECAST band (surrogate),
#   * the ledger table + forecast/scaling/QR-guard read-outs.
# One file, plotly.js inlined, opens offline in any browser.

from __future__ import annotations

import json
import numpy as np

from .render_font import configure_matplotlib


def _downsample(vol, target=64):
    """Mean-block downsampling of a 3D volume to <= target per axis."""
    n = vol.shape[0]
    if n <= target:
        return vol
    f = n // target
    return vol[: (n // f) * f].reshape(target, f, target, f, target, f).mean(axis=(1, 3, 5))


def _coord(n):
    return np.arange(n) * (2.0 * np.pi / n)


def render3d_html(grid, run, summary, forecaster=None, out_html="lab3d.html",
                  iso_level=None, state=None, title=None):
    """Build the offline interactive 3D lab page for a finished run.

    state: spectral field to visualise (defaults to the tracked peak field
    or the final field); iso_level: |ω| isosurface level (defaults to p85).
    """
    import plotly.graph_objects as go

    u_hat = state if state is not None else (run.peak_u_hat if getattr(run, "peak_u_hat", None) is not None else run.u_hat)
    w_r = grid.ifftn3(grid.curl_hat(u_hat))
    w_mag = np.sqrt(np.sum(np.asarray(w_r, dtype=np.float64) ** 2, axis=0))
    vol = _downsample(w_mag, 64)
    n = vol.shape[0]
    x, y, z = _coord(n), _coord(n), _coord(n)
    if iso_level is None:
        iso_level = float(np.percentile(vol, 85))

    fig = go.Figure()
    fig.add_trace(go.Isosurface(
        x=np.repeat(x, n * n), y=np.tile(np.repeat(y, n), n), z=np.tile(z, n * n),
        value=vol.ravel(), isomin=iso_level, isomax=float(vol.max()),
        opacity=0.55, surface_count=3, colorscale="Plasma",
        caps=dict(x_show=False, y_show=False, z_show=False),
        name="изоповерхность |ω|", showscale=False,
    ))
    mid = n // 2
    fig.add_trace(go.Surface(x=x, y=y, z=np.full(n, y[mid]), surfacecolor=vol[mid, :, :],
                             colorscale="Turbo", opacity=0.42, showscale=False, name="срез x-плоскость"))
    fig.add_trace(go.Surface(x=x, y=np.full(n, y[mid]), z=z, surfacecolor=vol[:, mid, :],
                             colorscale="Turbo", opacity=0.42, showscale=False, name="срез y-плоскость"))
    fig.add_trace(go.Surface(x=np.full(n, x[mid]), y=y, z=z, surfacecolor=vol[:, :, mid],
                             colorscale="Turbo", opacity=0.42, showscale=False, name="срез z-плоскость"))

    # metric trajectories + archive forecast band
    ts = summary["timeseries"]
    t_arr = np.asarray(ts["t"])
    if forecaster is not None:
        fam = summary.get("family", "dipole")
        axis_val = summary.get("Ro", summary.get("Re"))
        mode = summary.get("mode", "forced")
        gain = summary.get("gain", None)
        srg = forecaster.surrogate(family=fam, mode=mode, gain=gain,
                                   Re=axis_val if fam == "taylor_green" else None,
                                   Ro=axis_val if fam == "dipole" else None)
        if srg.get("ok"):
            f_t = np.asarray(srg["full"]["t"])
            f_om = np.asarray(srg["full"]["Omega"])
            lo = np.asarray(srg["full"]["band_lo"])
            hi = np.asarray(srg["full"]["band_hi"])
            fig.add_trace(go.Scatter(x=np.concatenate([f_t, f_t[::-1]]),
                                     y=np.concatenate([hi, lo[::-1]]),
                                     fill="toself", fillcolor="rgba(31,119,180,0.15)",
                                     line=dict(color="rgba(255,255,255,0)"),
                                     name="архивный прогноз: полоса", hoverinfo="skip"))
            fig.add_trace(go.Scatter(x=f_t, y=f_om, mode="lines", line=dict(dash="dash", color="#1f77b4"),
                                     name=f"прогноз Ω(t): {srg['family']} (доверие {srg['confidence']:.2f})"))
    fig.add_trace(go.Scatter(x=t_arr, y=ts["Omega"], mode="lines", line=dict(color="#d95f02", width=2.5),
                             name="Ω(t) — расчёт"))

    fig.update_layout(
        title=dict(text=title or f"3D-лаборатория: {summary.get('label', '')} (N={summary.get('N')})"),
        scene=dict(xaxis_title="x", yaxis_title="y", zaxis_title="z", aspectmode="cube"),
        xaxis=dict(title="t"), yaxis=dict(title="Ω, ‖ω‖∞"),
        template="plotly_dark", height=780,
        legend=dict(orientation="h", y=1.06),
        annotations=[dict(
            text=(f"I_BKM={summary.get('I_BKM')} · Ω_peak={summary.get('Omega_peak', summary.get('Omega_mean_last_q'))} · "
                  f"‖ω‖∞_peak={summary.get('wmax_peak', summary.get('w_inf_peak'))} · "
                  f"E_ret={summary.get('E_retention_pct') if summary.get('E_retention_pct') is not None else 100.0:.1f}%"
                  + (f" · R_ε={summary.get('R_eps')}" if summary.get("R_eps") else "")),
            x=0, y=-0.08, showarrow=False, xref="paper", yref="paper", font=dict(size=13)),
        ],
    )
    fig.write_html(out_html, include_plotlyjs=True, full_html=True)
    return out_html


def render3d_slices_png(grid, run, out_png, title=""):
    """Matplotlib fallback: orthographic |ω| slices + MIP."""
    configure_matplotlib()
    import matplotlib.pyplot as plt

    u_hat = run.peak_u_hat if getattr(run, "peak_u_hat", None) is not None else run.u_hat
    w_r = grid.ifftn3(grid.curl_hat(u_hat))
    w_mag = np.sqrt(np.sum(np.asarray(w_r, dtype=np.float64) ** 2, axis=0))
    n = w_mag.shape[0]
    mid = n // 2
    fig, axes = plt.subplots(1, 4, figsize=(16, 4.4), constrained_layout=True)
    views = [
        (w_mag[mid, :, :], "срез x=mid"),
        (w_mag[:, mid, :], "срез y=mid"),
        (w_mag[:, :, mid], "срез z=mid"),
        (w_mag.max(axis=0), "проекция MIP (ось x)"),
    ]
    for ax, (img, lab) in zip(axes, views):
        im = ax.imshow(img, cmap="turbo", origin="lower",
                       extent=[0, 2 * np.pi, 0, 2 * np.pi])
        ax.set_title(lab, fontsize=10)
        fig.colorbar(im, ax=ax, fraction=0.046)
    if title:
        fig.suptitle(title, fontsize=12)
    fig.savefig(out_png, dpi=140)
    plt.close(fig)
    return out_png
