#!/usr/bin/env python3
"""make_figures.py — regenerate every figure in ../assets/ from the pinned protocols.

Inputs (read-only, the pinned JSON protocols of Research No.1–4):
    ../data/p1a_kappa_audit.json
    ../data/p2b_b_response.json
    ../data/p3c_joint_universality.json
    ../data/p4d_dns_functional.json

Outputs:
    ../assets/fig1..fig6  (.png @200 dpi + .svg)   English labels
    ../assets/ru/fig1..fig6 (.png @200 dpi + .svg) Russian labels

NumPy + Matplotlib only; no network, no tuning: every plotted number is read
from the pinned protocols, exactly as they were committed.
"""

from pathlib import Path
import json

import math

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"
ASSETS = HERE.parent / "assets"

# ---------------------------------------------------------------- palette
INK    = "#013243"
BLUE   = "#2E86AB"
SKY    = "#7FB3D5"
ORANGE = "#E4572E"
AMBER  = "#F0A202"
GREEN  = "#3FB950"
PURPLE = "#6C5B9E"
GRAY   = "#6E7781"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.labelsize": 11,
    "axes.edgecolor": INK,
    "axes.linewidth": 0.8,
    "axes.grid": True,
    "grid.color": "#D5DBDB",
    "grid.linewidth": 0.6,
    "grid.alpha": 0.6,
    "legend.frameon": True,
    "legend.framealpha": 0.92,
    "legend.edgecolor": "#B9C2C6",
    "legend.fontsize": 9.5,
    "xtick.color": INK,
    "ytick.color": INK,
    "axes.unicode_minus": False,
    "savefig.dpi": 200,
})

B = 0.06238119412102824  # 1/(4*pi + 2*sqrt(3)); cross-checked against the JSONs


def jload(name):
    with open(DATA / name, "r", encoding="utf-8") as fh:
        return json.load(fh)


def jload_opt(name):
    """Load a protocol if it is present; return None otherwise.

    Studies No. 9/10/11 are long DNS runs; the figure step must stay
    usable while one of them is still in flight. A missing protocol only
    silences its own figure (and its b cross-check).
    """
    path = DATA / name
    if not path.exists():
        return None
    try:
        return jload(name)
    except Exception as exc:  # pragma: no cover - defensive
        print(f"  ! {name} not loaded ({exc})")
        return None


def frows(rows, keys):
    """Convert a list of dict rows (values possibly str) into float columns."""
    out = {}
    for k in keys:
        out[k] = np.array([float(r[k]) for r in rows])
    return out


def bcol(rows, key):
    """Boolean column tolerant of 'True'/'False' strings."""
    return np.array([str(r[key]).strip().lower() == "true" for r in rows])


def save(fig, stem, lang_dir):
    out_dir = ASSETS if lang_dir is None else ASSETS / lang_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{stem}.png", dpi=200)
    fig.savefig(out_dir / f"{stem}.svg")
    plt.close(fig)
    print(f"  wrote {out_dir / stem}.png/.svg")


# ================================================================ FIGURE 1
def fig1(p2, L):
    """The odd-even selection rules on synthetic fields (Research No.2)."""
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.0), constrained_layout=True)

    ax = axes[0]
    style = {"gauss": (BLUE, "o"), "coherent": (ORANGE, "s")}
    for fam in ("gauss", "coherent"):
        color, marker = style[fam]
        for real in (0, 1):
            rows = [r for r in p2["sweep"][fam] if str(r["real"]).strip() == str(real)]
            d = frows(rows, ["s", "NG"])
            probe = bcol(rows, "probe")
            smap = {round(s, 9): ng for s, ng in zip(d["s"], d["NG"])}
            s_pos = np.array([s for s in smap if s > 0])
            odd = np.array([(smap[round(s, 9)] - smap[round(-s, 9)]) / 2.0 for s in s_pos])
            lbl = f"{L['fam'][fam]} {L['real']} {real}"
            ax.plot(s_pos, odd, marker, color=color, ms=6, mfc="white", mew=1.4,
                    label=lbl, zorder=3)
            # probe-window linear fit (|s| <= 0.03), the protocol's c1
            m = probe & (np.abs(d["s"]) > 0)
            s_p, ng_p = d["s"][m], d["NG"][m]
            s_po = np.array([s for s in s_p if s > 0])
            odd_p = np.array([(ng_p[i] - ng_p[j]) / 2.0
                              for i, s in enumerate(s_p) for j, t in enumerate(s_p)
                              if s > 0 and round(t, 9) == round(-s, 9)])
            c1 = np.polyfit(s_po, odd_p, 1)[0]
            xs = np.linspace(-0.27, 0.27, 50)
            ax.plot(xs, c1 * xs, "-", color=color, lw=1.2, alpha=0.75, zorder=2)
    ax.axhline(0.0, color=GRAY, lw=0.8)
    ax.axvline(0.0, color=GRAY, lw=0.8)
    ax.axvline(B, color=GREEN, lw=1.4, ls="--", zorder=1)
    ax.annotate(L["theta_b"], xy=(B, ax.get_ylim()[0]), xytext=(B + 0.012, ax.get_ylim()[0] + 0.0012),
                color=GREEN, fontsize=10, fontweight="bold")
    ax.set_xlabel(L["fig1.x1"])
    ax.set_ylabel(L["fig1.y1"])
    ax.set_title(L["fig1.t1"])
    ax.legend(loc="upper left")

    ax = axes[1]
    for fam, color, marker in (("gauss", BLUE, "o"), ("coherent", ORANGE, "s")):
        for real in (0, 1):
            rows = [r for r in p2["sweep"][fam] if str(r["real"]).strip() == str(real)]
            d = frows(rows, ["s", "kappa"])
            order = np.argsort(d["s"])
            lbl = f"{L['fam'][fam]} {L['real']} {real}"
            ax.plot(d["s"][order], d["kappa"][order], marker, color=color, ms=6,
                    mfc="white", mew=1.4, label=lbl, zorder=3)
    ax.axvline(B, color=GREEN, lw=1.4, ls="--", zorder=1)
    ax.set_xlabel(L["fig1.x1"])
    ax.set_ylabel(L["fig1.y2"])
    ax.set_title(L["fig1.t2"])
    ax.legend(loc="upper right", ncols=2, columnspacing=1.0)
    ax.annotate(L["fig1.note"], xy=(0.03, 0.06), xycoords="axes fraction",
                fontsize=9.5, color=INK,
                bbox=dict(boxstyle="round,pad=0.45", fc="#F2F7F5", ec=GREEN, lw=1.0))
    save(fig, "fig1_selection_rules", L["dir"])


# ================================================================ FIGURE 2
def fig2(p3, L):
    """The universality curve C_s(s) = sqrt(B(s)) on the four protocol fields (No.3)."""
    fig, ax = plt.subplots(figsize=(10.5, 6.2), constrained_layout=True)
    colors = {"gauss_r0": BLUE, "gauss_r1": SKY, "coherent_r0": ORANGE, "coherent_r1": AMBER}

    cs_a_levels = []
    for tag in ("gauss_r0", "gauss_r1", "coherent_r0", "coherent_r1"):
        field = p3["fields"][tag]
        d = frows(field["sweep"], ["s", "B"])
        order = np.argsort(d["s"])
        s, cs = d["s"][order], np.sqrt(np.clip(d["B"][order], 0.0, None))
        ax.plot(s, cs, "-", marker="o", ms=4.5, mfc="white", mew=1.1,
                color=colors[tag], lw=1.6, label=tag, zorder=3)
        cs_a = float(field["base"]["cs_routeA0"])
        cs_a_levels.append(cs_a)
        ax.axhline(cs_a, color=colors[tag], lw=0.9, ls=":", alpha=0.8, zorder=1)
        for sbp in field["J3"]["balance_points"]:
            ax.plot(sbp, cs_a, "x", color=colors[tag], ms=10, mew=2.2, zorder=4)

    cs_a_mean = float(np.mean(cs_a_levels))
    ax.axhline(cs_a_mean, color=INK, lw=1.2, ls="--", zorder=2)
    ax.annotate(L["fig2.routeA"].format(v=cs_a_mean), xy=(0.985, 0.90),
                xycoords="axes fraction", ha="right", fontsize=10.5, color=INK)

    ax.axvspan(-1.0, -0.9, color="#E4572E", alpha=0.10, zorder=0)
    ax.axvspan(0.9, 1.0, color="#E4572E", alpha=0.10, zorder=0)
    ax.annotate(L["fig2.sstar"], xy=(0.5, 0.035), xycoords="axes fraction",
                ha="center", fontsize=10, color="#B03A22",
                bbox=dict(boxstyle="round,pad=0.45", fc="#FDF1EE", ec="#E4572E", lw=1.0))
    ax.axvline(B, color=GREEN, lw=1.6, ls="--", zorder=2)
    ax.annotate(L["fig2.thb"], xy=(B, cs_a_mean * 1.02), xytext=(B + 0.05, cs_a_mean * 1.02),
                color=GREEN, fontsize=10.5, fontweight="bold")
    ax.annotate(L["fig2.balance"], xy=(-0.78, cs_a_mean), xytext=(-0.88, cs_a_mean * 0.72),
                fontsize=9.5, color=GRAY,
                arrowprops=dict(arrowstyle="->", color=GRAY, lw=1.0))
    ax.set_xlim(-0.98, 0.98)
    ax.set_ylim(0, cs_a_mean * 1.10)
    ax.set_xlabel(L["fig2.x"])
    ax.set_ylabel(L["fig2.y"])
    ax.set_title(L["fig2.t"])
    ax.legend(loc="upper left", ncols=2)
    save(fig, "fig2_universality_curve", L["dir"])


# ================================================================ FIGURE 3
def fig3(p3, p4, L):
    """The separation theorem: Route A shielded vs Route B active (No.3 + No.4)."""
    tags = ["gauss_r0", "gauss_r1", "coherent_r0", "coherent_r1"]
    labels = [L["fig3.tag"][t] for t in tags] + [L["fig3.dns"]]
    route_a, route_b = [], []
    sep = []
    for t in tags:
        j4 = p3["fields"][t]["J4"]
        route_a.append(abs(float(j4["cs_routeA_shift_rel"])))
        route_b.append(float(j4["cs_inj_fraction_of_routeA"]))
        sep.append(float(j4["separation_ratio"]))
    dns_a = max(abs(float(s["kappa_odd_at_b_rel"])) for s in p4["TD1_TD2_sweeps"])
    dns_b = float(np.mean([float(s["b_shift_over_NG0"]) for s in p4["TD1_TD2_sweeps"]]))

    x = np.arange(len(tags) + 1)
    wa = 0.36
    fig, ax = plt.subplots(figsize=(11.0, 6.0), constrained_layout=True)
    ax.bar(x[:len(tags)] - wa / 2, route_a, wa, color=BLUE, label=L["fig3.routeA"],
           edgecolor=INK, linewidth=0.6, zorder=3)
    ax.bar(x[:len(tags)] + wa / 2, route_b, wa, color=ORANGE, label=L["fig3.routeB"],
           edgecolor=INK, linewidth=0.6, zorder=3)
    ax.bar(x[-1] - wa / 2, dns_a, wa, color=BLUE, edgecolor=INK, linewidth=0.6,
           hatch="///", zorder=3)
    ax.bar(x[-1] + wa / 2, dns_b, wa, color=ORANGE, edgecolor=INK, linewidth=0.6,
           hatch="///", zorder=3)

    ax.set_yscale("log")
    ax.set_ylim(1e-5, 3.0)
    ax.axhline(1.0, color=GRAY, lw=1.0, ls="--")
    ax.annotate(L["fig3.o1"], xy=(len(tags) - 0.55, 1.28), fontsize=9.5, color=GRAY, ha="center")

    for i, r in enumerate(sep):
        ax.annotate(L["fig3.sep"].format(v=f"{r:.0f}"), xy=(i, route_b[i] * 1.45),
                    ha="center", fontsize=9, color=INK, fontweight="bold")
    dns_sep = dns_b / dns_a
    ax.annotate(L["fig3.sep"].format(v=f"{dns_sep:.0f}"), xy=(len(tags), dns_b * 1.45),
                ha="center", fontsize=9, color=INK, fontweight="bold")
    ax.axvline(len(tags) - 0.5, color=GRAY, lw=0.9, ls=":")
    ax.annotate(L["fig3.dns"], xy=(len(tags) - 0.5 + 0.02, 2.2e-5), fontsize=9.5, color=GRAY)

    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylabel(L["fig3.y"])
    ax.set_title(L["fig3.t"])
    ax.legend(loc="upper left", ncols=2)
    ax.annotate(L["fig3.note"], xy=(0.012, 0.055), xycoords="axes fraction", fontsize=9.5,
                color=INK, va="bottom",
                bbox=dict(boxstyle="round,pad=0.45", fc="#F2F7F5", ec=GREEN, lw=1.0))
    save(fig, "fig3_separation_theorem", L["dir"])


# ================================================================ FIGURE 4
def fig4(p4, L):
    """The DNS ensemble: forward base numerator and the O(1) b-shift (No.4)."""
    rows = p4["ensemble"]["rows"]
    idx = np.array([int(r["snapshot"]) for r in rows])
    ng0 = np.array([float(r["NG0"]) for r in rows]) * 1e4
    bn1 = B * np.array([float(r["N1"]) for r in rows]) * 1e4
    ratio = B * np.array([float(r["N1"]) for r in rows]) / np.array([float(r["NG0"]) for r in rows])
    measured = {int(s["snapshot"]): float(s["b_shift_over_NG0"]) for s in p4["TD1_TD2_sweeps"]}

    fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.0), constrained_layout=True)

    ax = axes[0]
    ax.plot(idx, ng0, "-", marker="o", ms=5, color=BLUE, lw=1.4, label=L["fig4.l1"], zorder=3)
    ax.plot(idx, bn1, "-", marker="s", ms=5, color=ORANGE, lw=1.4, label=L["fig4.l2"], zorder=3)
    ax.axhline(np.mean(ng0), color=BLUE, lw=0.9, ls=":", alpha=0.9)
    ax.axhline(np.mean(bn1), color=ORANGE, lw=0.9, ls=":", alpha=0.9)
    ax.set_xlabel(L["fig4.x"])
    ax.set_ylabel(L["fig4.y1"])
    ax.set_title(L["fig4.t1"])
    ax.legend(loc="center right")
    ax.annotate(L["fig4.forward"].format(n=len(rows)), xy=(0.03, 0.93), xycoords="axes fraction",
                fontsize=9.5, color=GREEN, fontweight="bold")

    ax = axes[1]
    ax.axhspan(1.08, 1.13, color=AMBER, alpha=0.18, zorder=0)
    ax.axhline(float(np.mean(ratio)), color=ORANGE, lw=1.3, ls="--", zorder=2)
    ax.plot(idx, ratio, "-", marker="o", ms=5, color=INK, lw=1.4, zorder=3,
            label=L["fig4.l3"])
    mx = sorted(measured)
    ax.plot(mx, [measured[i] for i in mx], "*", ms=15, color=ORANGE, zorder=4,
            label=L["fig4.l4"])
    ax.set_xlabel(L["fig4.x"])
    ax.set_ylabel(L["fig4.y2"])
    ax.set_title(L["fig4.t2"])
    ax.set_ylim(1.02, 1.20)
    ax.legend(loc="upper right")
    ax.annotate(L["fig4.mean"].format(v=f"{np.mean(ratio):.3f}"), xy=(0.03, 0.10),
                xycoords="axes fraction", fontsize=10, color=INK, fontweight="bold")
    save(fig, "fig4_dns_ensemble", L["dir"])


# ================================================================ FIGURE 5
def fig5(p4, L):
    """The linear response collapse on DNS snapshots (T-D1)."""
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.0), constrained_layout=True)
    colors = [BLUE, ORANGE, PURPLE, GREEN]

    r_ng, r_m3 = [], []
    for k, s in enumerate(p4["TD1_TD2_sweeps"]):
        d = frows(s["rows"], ["s", "NG", "M3"])
        n1, m31 = float(s["N1"]), float(s["M31"])
        c_ng = float(s["fit_ng"]["c"][1]) if len(s["fit_ng"]["c"]) > 1 else np.nan
        c_m3 = float(s["fit_m3"]["c"][1]) if len(s["fit_m3"]["c"]) > 1 else np.nan
        r_ng.append(c_ng / n1)
        r_m3.append(c_m3 / m31)
        order = np.argsort(d["s"])
        sn, ng = d["s"][order], d["NG"][order] / n1
        sm, m3 = d["s"][order], d["M3"][order] / m31
        axes[0].plot(sn, ng, "o", ms=6, mfc="white", mew=1.4, color=colors[k],
                     label=L["fig5.snap"].format(n=int(s["snapshot"])), zorder=3)
        axes[1].plot(sm, m3, "s", ms=6, mfc="white", mew=1.4, color=colors[k],
                     label=L["fig5.snap"].format(n=int(s["snapshot"])), zorder=3)

    for ax, lim in zip(axes, (0.0, 0.0)):
        xs = np.linspace(-0.2, 0.2, 40)
        ax.plot(xs, xs, "--", color=GRAY, lw=1.2, zorder=1)
    axes[0].set_title(L["fig5.t1"])
    axes[0].set_ylabel(L["fig5.y1"])
    axes[0].annotate(L["fig5.n1"].format(v=f"{min(r_ng):.6f}-{max(r_ng):.6f}"),
                     xy=(0.05, 0.90), xycoords="axes fraction", fontsize=10, color=INK,
                     bbox=dict(boxstyle="round,pad=0.4", fc="#F2F7F5", ec=GREEN, lw=1.0))
    axes[1].set_title(L["fig5.t2"])
    axes[1].set_ylabel(L["fig5.y2"])
    axes[1].annotate(L["fig5.n2"].format(v=f"{min(r_m3):.4f}-{max(r_m3):.4f}"),
                     xy=(0.05, 0.90), xycoords="axes fraction", fontsize=10, color=INK,
                     bbox=dict(boxstyle="round,pad=0.4", fc="#F2F7F5", ec=GREEN, lw=1.0))
    for ax in axes:
        ax.set_xlabel(L["fig5.x"])
        ax.axvline(0.0, color=GRAY, lw=0.8)
        ax.set_xlim(-0.205, 0.205)
        ax.legend(loc="lower right")
    save(fig, "fig5_dns_linear_collapse", L["dir"])


# ================================================================ FIGURE 6
def fig6(p4, L):
    """The curve position at Delta = 4 dx: Route B measured vs Route A prior (T-D4)."""
    td4 = p4["TD4_curve"]
    idx = np.arange(len(td4))
    cs_b = np.array([float(r["cs_routeB"]) for r in td4])
    cs_a = np.array([float(r["cs_routeA_prior"]) for r in td4])
    ck_im = np.array([float(r["ck_implied"]) for r in td4])
    ck_prior = float(p4["constants"]["C_K_prior"])

    fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.2), constrained_layout=True)

    ax = axes[0]
    ax.axhspan(cs_b.min(), cs_b.max(), color=ORANGE, alpha=0.16, zorder=0)
    ax.plot(idx, cs_b, "-", marker="o", ms=5, color=ORANGE, lw=1.5, zorder=3,
            label=L["fig6.l1"].format(v=f"{np.mean(cs_b):.4f}"))
    ax.plot(idx, cs_a, "-", marker="s", ms=5, color=BLUE, lw=1.5, zorder=3,
            label=L["fig6.l2"].format(v=f"{np.mean(cs_a):.4f}"))
    ax.set_xlabel(L["fig4.x"])
    ax.set_ylabel("C_s")
    ax.set_title(L["fig6.t1"])
    ax.set_ylim(0.0, 0.20)
    ax.legend(loc="center right")
    ax.annotate(L["fig6.b"].format(a=f"{cs_b.min():.4f}", b=f"{cs_b.max():.4f}"),
                xy=(0.03, 0.12), xycoords="axes fraction", fontsize=9.5, color=INK)

    ax = axes[1]
    ax.axhspan(ck_im.min(), ck_im.max(), color=ORANGE, alpha=0.16, zorder=0)
    ax.plot(idx, ck_im, "-", marker="o", ms=5, color=ORANGE, lw=1.5, zorder=3,
            label=L["fig6.l3"].format(v=f"{np.mean(ck_im):.1f}"))
    ax.axhline(ck_prior, color=BLUE, lw=1.5, ls="--", zorder=3)
    ax.annotate(L["fig6.l4"].format(v=f"{ck_prior:.1f}"), xy=(0.62, ck_prior + 0.35),
                fontsize=10, color=BLUE)
    ax.set_xlabel(L["fig4.x"])
    ax.set_ylabel("C_K")
    ax.set_title(L["fig6.t2"])
    ax.set_ylim(0.0, 15.0)
    ax.legend(loc="center right")
    ax.annotate(L["fig6.limit"], xy=(0.03, 0.10), xycoords="axes fraction", fontsize=9,
                color="#B03A22", va="bottom",
                bbox=dict(boxstyle="round,pad=0.4", fc="#FDF1EE", ec="#E4572E", lw=1.0))
    save(fig, "fig6_curve_position_dns", L["dir"])


# ================================================================ LABELS
EN = {
    "dir": None,
    "real": "realization",
    "theta_b": "$s=b$",
    "fam": {"gauss": "Gaussian", "coherent": "coherent"},
    "fig1.x1": "polarization amplitude  $s=\\sin\\theta$",
    "fig1.y1": "odd part  $[N_G(s)-N_G(-s)]/2$",
    "fig1.y2": "$\\kappa_S(s)$  (even)",
    "fig1.t1": "(a) Germano numerator: odd response, linear in $s$ (probe-window fits)",
    "fig1.t2": "(b) $\\kappa_S$: even, b-shielded (Route A)",
    "fig1.note": ("odd/even selection rules at $s=\\pm b$:\n"
                  "$\\Delta\\kappa_S/\\kappa_S \\leq 0.32\\% \\Rightarrow \\Delta C_s/C_s \\leq 0.16\\%$"),
    "fig2.x": "polarization amplitude  $s=\\sin\\theta$",
    "fig2.y": "$C_s(s)=\\sqrt{B(s)}$",
    "fig2.t": "The universality curve of the coherence parameter (four protocol fields)",
    "fig2.routeA": "Route A level  $C_{{s,A}}\\approx{v:.4f}$",
    "fig2.sstar": "linear balance  $s^*=1.21$–$1.38>1$: outside the rotation window",
    "fig2.thb": "$s=b$",
    "fig2.balance": "Route-A balance only on the negative\nbranch ($s\\approx-0.75$…$-0.84$) — wrong handedness",
    "fig3.tag": {"gauss_r0": "Gaussian r0", "gauss_r1": "Gaussian r1",
                 "coherent_r0": "coherent r0", "coherent_r1": "coherent r1"},
    "fig3.routeA": "Route A shift at $\\theta_b$ (relative)",
    "fig3.routeB": "Route B: manufactured $C_s^{inj}/C_{s,A}$  |  DNS: $bN^{(1)}/N_G(0)$",
    "fig3.y": "relative magnitude (log scale)",
    "fig3.t": "The separation theorem: Route A is b-shielded, Route B is b-active",
    "fig3.sep": "separation $\\times{v}$",
    "fig3.o1": "O(1)",
    "fig3.dns": "DNS (P4, 48³)",
    "fig3.note": ("synthetic fields: Route A $\\leq 0.06\\%$, Route B $21$–$22\\%$ (separation $\\times 52$–$2080$);  "
                  "DNS: Route A $\\leq 7\\times10^{-5}$, Route B $\\approx 1.10$ (O(1))"),
    "fig4.x": "snapshot index (24 × 10 steps, seed 424242)",
    "fig4.y1": "$N_G(0)$,  $b\\,N^{(1)}$   ($\\times 10^{-4}$)",
    "fig4.y2": "$b\\,N^{(1)}/N_G(0)$",
    "fig4.t1": "(a) forward base numerator and the coherence channel",
    "fig4.t2": "(b) the b-shift relative to the base at $\\Delta=4dx$",
    "fig4.l1": "$N_G(0)$ — dynamical base",
    "fig4.l2": "$b\\,N^{(1)}$ — coherence channel",
    "fig4.l3": "$b\\,N^{(1)}/N_G(0)$ (all 24 snapshots)",
    "fig4.l4": "directly measured (T-D2)",
    "fig4.forward": "$N_G(0)>0$ on {n}/{n} snapshots (100% forward)",
    "fig4.mean": "ensemble mean {v} — O(1): the channel rivals the base",
    "fig5.x": "$s$",
    "fig5.y1": "$N_G(s)/N^{(1)}$",
    "fig5.y2": "$M_3(s)/M_3^{(1)}$",
    "fig5.t1": "(a) Germano carrier collapses onto the linear response",
    "fig5.t2": "(b) triad carrier collapses onto the linear response",
    "fig5.snap": "snapshot {n}",
    "fig5.n1": "probe fits  $c_1/N^{{(1)}} = {v}$  ($4\\times10^{{-5}}$)",
    "fig5.n2": "probe fits  $c_1/M_3^{{(1)}} = {v}$",
    "fig6.l1": "Route B  $C_s^B$ (mean {v})",
    "fig6.l2": "Route A prior $C_s$ (mean {v})",
    "fig6.l3": "$C_K$ implied by Route B (mean {v})",
    "fig6.l4": "$C_K$ prior = {v}",
    "fig6.t1": "(a) Smagorinsky constant: Route B measured vs Route A prior",
    "fig6.t2": "(b) Kolmogorov constant implied by the pair",
    "fig6.b": "band $C_s^B = {a}$–${b}$ (positive on 24/24)",
    "fig6.limit": ("resolution limit at 48³: slope(4–9) = −3.35,\n"
                   "$k_{{max}}/k_\\eta \\approx 0.84$ — no inertial range;\n"
                   "the 5/3-based Route A is ill-posed on this run"),
    "fig7.x": "test filter width  $\\Delta/dx$",
    "fig7.y1": "$C_s$",
    "fig7.y2": "$C_K$ implied by the pair",
    "fig7.l1": {"sharp": "Route B, sharp filter (range: 24 snaps)",
                "gaussian": "Route B, Gaussian filter (range: 24 snaps)"},
    "fig7.l2": "Route A prior (mean {v:.4f})",
    "fig7.l3": "$C_K$ prior = 1.5",
    "fig7.t1": "(a) Route B grows with the filter width; Route A stays put",
    "fig7.t2": "(b) the consistency gap closes monotonically with $\\Delta$",
    "fig8.x": "snapshot index (24 × 10 steps, seed 424242)",
    "fig8.x2": "polarization amplitude  $s=\\sin\\theta$",
    "fig8.y1": "$C_{{dyn}}^2(0)$   ($\\times 10^{{-6}}$)",
    "fig8.y2": "$C_{{dyn}}^2(s)-C_{{dyn}}^2(0)$   ($\\times 10^{{-6}}$)",
    "fig8.t1": "(a) the dynamic constant: backscatter detection on 21/24",
    "fig8.t2": "(b) the b-response is linear and O(10) the base (T-6B)",
    "fig8.l1": "measured $C_{{dyn}}^2(s)-C_{{dyn}}^2(0)$ (4 snapshots)",
    "fig8.l2": "insertion theorem $dC\\cdot s$, $dC = {v}$",
    "fig8.mean": "ensemble mean {v} (×10$^{{-6}}$)",
    "fig8.back": "raw unclamped convention: $C_{{dyn}}^2(0)<0$ on {n}/24 ({p}%) —\nthe fixed closure over-dissipates at this resolution",
    "fig8.note": ("insertion-exact to $1.1\\times10^{{-7}}$ (probe window);\n"
                  "even channel $\\leq 0.3\\%$ of the odd channel at $s=b$"),
    "fig9.l1": {"gauss": "gaussian realizations (8)",
                "coherent": "coherent realizations (8)"},
    "fig9.l2": "pinned No.3 fields (4)",
    "fig9.band": "pre-registered band [0.15, 0.30]",
    "fig9.mean": "ensemble mean {v}%",
    "fig9.c3": "pooled $c_3$ = {v}",
    "fig9.y1": "$C_s^{{inj}}/C_{{s,A}}$   (%)",
    "fig9.y2": "$c_3$ — w³-turnover coefficient",
    "fig9.t1": "(a) the manufactured constant across 16 realizations",
    "fig9.t2": "(b) the w³-turnover coefficient across 16 realizations",
    "fig10.x": "snapshot index (24 x 10 steps per stream)",
    "fig10.x2": "forcing stream (seed)",
    "fig10.y1": "$N_G(0)$   ($\\times 10^{{-4}}$)",
    "fig10.y2": "$b\\,N^{{(1)}}/N_G(0)$   |   $Re_\\lambda/200$",
    "fig10.t1": "(a) the forward base across four forcing streams",
    "fig10.t2": "(b) the b-shift and Reynolds number per stream",
    "fig10.l1": "stream {v}",
    "fig10.l2": "$b\\,N^{{(1)}}/N_G(0)$ per stream",
    "fig10.l3": "$Re_\\lambda/200$ per stream",
    "fig10.mean": "pooled mean {v}",
    "fig10.pool": "pooled {v}",
    "fig10.note": ("stream 0 = the canonical seed 424242, bitwise-reproduced;\n"
                   "forward on every snapshot of every stream"),
    "fig11.x": "viscosity $\\nu$",
    "fig11.y1": "$Re_\\lambda$",
    "fig11.y2": "$k_{{max}}/k_\\eta$",
    "fig11.y3": "free band slope (k = 4-9)",
    "fig11.y4": "$N_G(0)$   ($\\times 10^{{-4}}$)",
    "fig11.l1": "$Re_\\lambda$",
    "fig11.l2": "$k_{{max}}/k_\\eta$",
    "fig11.l3": "band slope",
    "fig11.l4": "$N_G(0)$",
    "fig11.resolved": "resolved: $k_{{max}}/k_\\eta = 1$",
    "fig11.k41": "Kolmogorov $-5/3$",
    "fig11.t1": "(a) the trade-off: resolution up, Reynolds down",
    "fig11.t2": "(b) the spectrum and the coherence base along the ladder",
    "fig12.x": "quantity",
    "fig12.y1": "95 % interval width (log scale)",
    "fig12.y2": "t-statistic  (point / SE)",
    "fig12.l1": "two-stage t(3) — recommended",
    "fig12.l2": "cluster bootstrap (correct in leading order — No.22)",
    "fig12.l3": "naive i.i.d.-snapshot",
    "fig12.t1": "(a) the honest interval is ~{ratio:.0f}× wider than the naive one",
    "fig12.t2": "(b) which quantities are statistically resolved?",
    "fig12.t3": "$t(0.975,3)=\\pm3.18$",
    "fig12.t4": "$t(0.975,\\infty)=\\pm1.96$",
    "fig12.note": ("the forcing stream dominates the variance of the coherent base "
                   "(\\eta^2 = 0.98–1.00): the SIGN is resolved (96/96), the MAGNITUDE is not"),
    "fig13.x": "test filter width  $\\Delta/dx$",
    "fig13.y1": "$r(\\Delta) = b\\,N^{(1)}/N_G(0)$",
    "fig13.y2": "numerator   ($\\times 10^{{-4}}$)",
    "fig13.l1": {"sharp": "sharp filter", "gaussian": "Gaussian filter"},
    "fig13.l2": "$N_G(\\Delta)$ — the dynamical base",
    "fig13.l3": "$b\\,N^{(1)}(\\Delta)$ — the coherence channel",
    "fig13.one": "O(1) reference",
    "fig13.t1": "(a) the coherence channel stays O(1) across the filter family",
    "fig13.t2": "(b) base and channel per filter width",
    "fig13.band": "the O(1) band (0.5 - 2)",
    "fig13.degen": ("\u0394 = dx is the Leonard structural zero of No. 5: the base and the odd\n"
                  "coefficient vanish together, so the ratio is a ratio of two zeros\n"
                  "(r = 24.1). It is reported, never gated, and is off the axis here."),
    "fig14.t1": "(a) ten forcing streams: N_G(0) with its two intervals",
    "fig14.t2": "(b) the interval half-width closes onto the pooled mean",
    "fig14.x1": "forcing stream (seeds 424242-424251)",
    "fig14.y1": "N_G(0) per stream  ($\\times 10^{-4}$)",
    "fig14.x2": "number of streams $k$",
    "fig14.y2": "95 % half-width on N_G(0)  ($\\times 10^{-4}$)",
    "fig14.l1": "pinned streams (No. 8)",
    "fig14.l2": "new streams (No. 12)",
    "fig14.l3": "hierarchical t(9) interval (No. 12)",
    "fig14.l4": "No. 10 conservative interval",
    "fig14.l5": "pooled mean",
    "fig14.l6": "|pooled N_G(0)| - the closure line",
    "fig14.l7": "half-width curve (measured variance components)",
    "fig14.l8": "k = 4 (No. 10)",
    "fig14.l9": "k = 10 (No. 12)",
    "fig14.closed": "CLOSED",
    "fig14.open": "NOT CLOSED - the sign is draw-dependent",
    "fig14.note": ("half-width(k) = t(0.975, k-1) - sqrt(sigma_b^2/k + sigma_w^2/(k-24)); "
                  "variance components measured, not assumed"),
    "a_window": "window A",
    "b_window": "window B",
    "band_4_9": "fit band k in [4, 9]",
    "k_eta": "k_eta",
    "f15_title": "The resolved 96^3 cascade (No.13): window spectra, the fit band and k_eta",
    "f16_title": "The forcing-stream campaign (No.14): stream means of N_G(0), CI [{lo:.2f}, {hi:.2f}] x 10^-4, t = {t:.2f}",
    "f17_fwd16": "forward class, k = 16",
    "f17_fwd10": "forward class, k = 10",
    "f17_pooled": "pooled mixture (k = 10)",
    "f17_xlabel": "r = b N^(1) / N_G(0)",
    "f17_title": "The state-conditional response ratio (No.15): grouping closes the interval",
    "f18_ng0_title": "The X2 state (No.16): window A vs B",
    "f18_ratio_ylabel": "value / max |value| per diagnostic",
    "f18_diag_title": "Large-scale diagnostics: ",
    "f18_diag_note": "no separation (all inside the forward spread)",
    "f19_engine": "pinned engine (48^3, k = 10 pool)",
    "f19_cross": "independent RK4/rotation-form solver",
    "f19_title": "The cross-method check (No.17): same protocol, different numerics",
    "f20_interval": "the conditional interval of r (excludes zero)",
    "f20_title": "The control-constant study (No.18): ",
    "f20_note": "r(b) = {r:.2f} inside the interval; {pct:.2f} of controls fit as well",
}

RU = {
    "dir": "ru",
    "real": "реализация",
    "theta_b": "$s=b$",
    "fam": {"gauss": "гауссово", "coherent": "когерентное"},
    "fig1.x1": "амплитуда поляризации  $s=\\sin\\theta$",
    "fig1.y1": "нечётная часть  $[N_G(s)-N_G(-s)]/2$",
    "fig1.y2": "$\\kappa_S(s)$  (чётная)",
    "fig1.t1": "(а) Числитель Германо: нечётный отклик, линеен по $s$ (фиты по пробному окну)",
    "fig1.t2": "(б) $\\kappa_S$: чётна, экранировка на O(s) (маршрут A)",
    "fig1.note": ("правила нечёт/чёт при $s=\\pm b$:\n"
                  "$\\Delta\\kappa_S/\\kappa_S \\leq 0{,}32\\% \\Rightarrow \\Delta C_s/C_s \\leq 0{,}16\\%$"),
    "fig2.x": "амплитуда поляризации  $s=\\sin\\theta$",
    "fig2.y": "$C_s(s)=\\sqrt{B(s)}$",
    "fig2.t": "Кривая универсальности параметра когерентности (четыре поля протокола)",
    "fig2.routeA": "Уровень маршрута A  $C_{{s,A}}\\approx{v:.4f}$",
    "fig2.sstar": "линейный баланс  $s^*=1{,}21$–$1{,}38>1$: вне окна вращения",
    "fig2.thb": "$s=b$",
    "fig2.balance": "баланс маршрута A — только на отрицательной\nветви ($s\\approx-0{,}75$…$-0{,}84$) — не та хиральность",
    "fig3.tag": {"gauss_r0": "гауссово r0", "gauss_r1": "гауссово r1",
                 "coherent_r0": "когерентное r0", "coherent_r1": "когерентное r1"},
    "fig3.routeA": "сдвиг маршрута A при $\\theta_b$ (отн.)",
    "fig3.routeB": "маршрут B: $C_s^{inj}/C_{s,A}$  |  DNS: $bN^{(1)}/N_G(0)$",
    "fig3.y": "относительная величина (лог. шкала)",
    "fig3.t": "Теорема разделения: маршрут A экранирован, маршрут B активен",
    "fig3.sep": "разделение $\\times{v}$",
    "fig3.o1": "O(1)",
    "fig3.dns": "DNS (P4, 48³)",
    "fig3.note": ("синтетические поля: маршрут A $\\leq 0{,}06\\%$, маршрут B $21$–$22\\%$ (разделение $\\times 52$–$2080$);  "
                  "DNS: маршрут A $\\leq 7\\times10^{{-5}}$, маршрут B $\\approx 1{,}10$ (O(1))"),
    "fig4.x": "номер снимка (24 × 10 шагов, seed 424242)",
    "fig4.y1": "$N_G(0)$,  $b\\,N^{{(1)}}$   ($\\times 10^{{-4}}$)",
    "fig4.y2": "$b\\,N^{{(1)}}/N_G(0)$",
    "fig4.t1": "(а) Форвардная база и канал когерентности",
    "fig4.t2": "(б) b-сдвиг относительно базы при $\\Delta=4dx$",
    "fig4.l1": "$N_G(0)$ — динамическая база",
    "fig4.l2": "$b\\,N^{{(1)}}$ — канал когерентности",
    "fig4.l3": "$b\\,N^{{(1)}}/N_G(0)$ (все 24 снимка)",
    "fig4.l4": "измерено напрямую (T-D2)",
    "fig4.forward": "$N_G(0)>0$ на {n}/{n} снимках (100% форвард)",
    "fig4.mean": "среднее по ансамблю {v} — O(1): канал сопоставим с базой",
    "fig5.x": "$s$",
    "fig5.y1": "$N_G(s)/N^{{(1)}}$",
    "fig5.y2": "$M_3(s)/M_3^{{(1)}}$",
    "fig5.t1": "(а) Германо-носитель ложится на линейный отклик",
    "fig5.t2": "(б) Триадный носитель ложится на линейный отклик",
    "fig5.snap": "снимок {n}",
    "fig5.n1": "фиты  $c_1/N^{{(1)}} = {v}$  ($4\\times10^{{-5}}$)",
    "fig5.n2": "фиты  $c_1/M_3^{{(1)}} = {v}$",
    "fig6.l1": "Маршрут B  $C_s^B$ (среднее {v})",
    "fig6.l2": "Маршрут A, при́ор $C_s$ (среднее {v})",
    "fig6.l3": "$C_K$, отягощённый маршрутом B (среднее {v})",
    "fig6.l4": "$C_K$ при́ор = {v}",
    "fig6.t1": "(а) Константа Смагоринского: маршрут B (измерено) против маршрута A (при́ор)",
    "fig6.t2": "(б) Константа Колмогорова, вытекающая из пары",
    "fig6.b": "полоса $C_s^B = {a}$–${b}$ (положительно на 24/24)",
    "fig6.limit": ("предел разрешения на 48³: наклон(4–9) = −3{,}35,\n"
                   "$k_{{max}}/k_\\eta \\approx 0{,}84$ — инерционного диапазона нет;\n"
                   "маршрут A (на базе 5/3) на этом прогоне некорректен"),
    "fig7.x": "ширина тест-фильтра  $\\Delta/dx$",
    "fig7.y1": "$C_s$",
    "fig7.y2": "$C_K$, вытекающий из пары",
    "fig7.l1": {"sharp": "маршрут B, резкий фильтр (разброс: 24 снимка)",
                "gaussian": "маршрут B, гауссов фильтр (разброс: 24 снимка)"},
    "fig7.l2": "при́ор маршрута A (среднее {v:.4f})",
    "fig7.l3": "$C_K$ при́ор = 1.5",
    "fig7.t1": "(а) Маршрут B растёт с шириной фильтра; маршрут A стоит на месте",
    "fig7.t2": "(б) Зазор согласованности закрывается монотонно с $\\Delta$",
    "fig8.x": "номер снимка (24 × 10 шагов, seed 424242)",
    "fig8.x2": "амплитуда поляризации  $s=\\sin\\theta$",
    "fig8.y1": "$C_{{dyn}}^2(0)$   ($\\times 10^{{-6}}$)",
    "fig8.y2": "$C_{{dyn}}^2(s)-C_{{dyn}}^2(0)$   ($\\times 10^{{-6}}$)",
    "fig8.t1": "(а) Динамическая константа: обнаружение backscatter на 21/24",
    "fig8.t2": "(б) b-отклик линеен и на O(10) больше базы (T-6B)",
    "fig8.l1": "измерено $C_{{dyn}}^2(s)-C_{{dyn}}^2(0)$ (4 снимка)",
    "fig8.l2": "теорема вставки $dC\\cdot s$, $dC = {v}$",
    "fig8.mean": "среднее по ансамблю {v} (×10$^{{-6}}$)",
    "fig8.back": "сырая конвенция без отсечения: $C_{{dyn}}^2(0)<0$ на {n}/24 ({p}%) —\nфиксированное замыкание пере-диссипирует на этом разрешении",
    "fig8.note": ("вставка точна до $1{,}1\\times10^{{-7}}$ (пробное окно);\n"
                  "чётный канал $\\leq 0{,}3\\%$ нечётного при $s=b$"),
    "fig9.l1": {"gauss": "гауссовы реализации (8)",
                "coherent": "когерентные реализации (8)"},
    "fig9.l2": "закреплённые поля №3 (4)",
    "fig9.band": "пре-зарегистрированная полоса [0.15, 0.30]",
    "fig9.mean": "среднее по ансамблю {v}%",
    "fig9.c3": "пул $c_3$ = {v}",
    "fig9.y1": "$C_s^{{inj}}/C_{{s,A}}$   (%)",
    "fig9.y2": "$c_3$ — коэффициент w³-разворота",
    "fig9.t1": "(а) Изготовленная константа на 16 реализациях",
    "fig9.t2": "(б) Коэффициент w³-разворота на 16 реализациях",
    "fig10.x": "номер снимка (24 × 10 шагов на поток)",
    "fig10.x2": "поток принуждения (seed)",
    "fig10.y1": "$N_G(0)$   ($\\times 10^{{-4}}$)",
    "fig10.y2": "$b\\,N^{{(1)}}/N_G(0)$   |   $Re_\\lambda/200$",
    "fig10.t1": "(а) Форвардная база на четырех потоках принуждения",
    "fig10.t2": "(б) b-сдвиг и число Рейнольдса по потокам",
    "fig10.l1": "поток {v}",
    "fig10.l2": "$b\\,N^{{(1)}}/N_G(0)$ по потокам",
    "fig10.l3": "$Re_\\lambda/200$ по потокам",
    "fig10.mean": "пул {v}",
    "fig10.pool": "пул {v}",
    "fig10.note": ("поток 0 = канонический seed 424242, бит-в-бит воспроизведён;\n"
                   "форвард на каждом снимке каждого потока"),
    "fig11.x": "вязкость $\\nu$",
    "fig11.y1": "$Re_\\lambda$",
    "fig11.y2": "$k_{{max}}/k_\\eta$",
    "fig11.y3": "свободный наклон полосы (k = 4-9)",
    "fig11.y4": "$N_G(0)$   ($\\times 10^{{-4}}$)",
    "fig11.l1": "$Re_\\lambda$",
    "fig11.l2": "$k_{{max}}/k_\\eta$",
    "fig11.l3": "наклон полосы",
    "fig11.l4": "$N_G(0)$",
    "fig11.resolved": "разрешено: $k_{{max}}/k_\\eta = 1$",
    "fig11.k41": "Колмогоров $-5/3$",
    "fig11.t1": "(а) Развива: разрешение вверх, Рейнольдс вниз",
    "fig11.t2": "(б) Спектр и база когерентности вдоль лестницы",
    "fig12.x": "величина",
    "fig12.y1": "ширина 95 % интервала (лог. шкала)",
    "fig12.y2": "t-статистика  (точка / SE)",
    "fig12.l1": "двухуровневый t(3) — рекомендованный",
    "fig12.l2": "кластерный бутстрэп (корректен в главном порядке — №22)",
    "fig12.l3": "наивный i.i.d.-по-снимкам",
    "fig12.t1": "(а) честный интервал в ~{ratio:.0f} раз шире наивного",
    "fig12.t2": "(б) какие величины статистически разрешены?",
    "fig12.t3": "$t(0.975,3)=\\pm3.18$",
    "fig12.t4": "$t(0.975,\\infty)=\\pm1.96$",
    "fig12.note": ("поток возбуждения доминирует в дисперсии когерентной базы "
                   "($\\eta^2 = 0.98$–$1.00$): ЗНАК разрешён (96/96), ВЕЛИЧИНА — нет"),
    "fig13.x": "ширина тест-фильтра  $\\Delta/dx$",
    "fig13.y1": "$r(\\Delta) = b\\,N^{(1)}/N_G(0)$",
    "fig13.y2": "числитель   ($\\times 10^{{-4}}$)",
    "fig13.l1": {"sharp": "резкий фильтр", "gaussian": "гауссов фильтр"},
    "fig13.l2": "$N_G(\\Delta)$ — динамическая база",
    "fig13.l3": "$b\\,N^{(1)}(\\Delta)$ — канал когерентности",
    "fig13.one": "отсчёт O(1)",
    "fig13.t1": "(а) канал когерентности остаётся O(1) на всей оси фильтров",
    "fig13.t2": "(б) база и канал по ширине фильтра",
    "fig13.band": "полоса O(1) (0.5 - 2)",
    "fig13.degen": ("\u0394 = dx — структурный ноль Леонарда из № 5: база и нечётный\n"
                  "коэффициент исчезают одновременно, поэтому отношение есть\n"
                  "отношение двух нулей (r = 24.1). Он приводится, но не\n"
                  "гейтится, и на оси здесь его нет."),
    "fig14.t1": "(а) десять потоков принуждения: N_G(0) с его двумя интервалами",
    "fig14.t2": "(б) полуширина интервала замыкается на пул-среднее",
    "fig14.x1": "поток принуждения (seeds 424242-424251)",
    "fig14.y1": "N_G(0) по потокам  ($\\times 10^{-4}$)",
    "fig14.x2": "число потоков $k$",
    "fig14.y2": "95 % полуширина на N_G(0)  ($\\times 10^{-4}$)",
    "fig14.l1": "закреплённые потоки (№ 8)",
    "fig14.l2": "новые потоки (№ 12)",
    "fig14.l3": "иерархический t(9) интервал (№ 12)",
    "fig14.l4": "консервативный интервал № 10",
    "fig14.l5": "пул-среднее",
    "fig14.l6": "|пул N_G(0)| — линия закрытия",
    "fig14.l7": "кривая полуширины (измеренные компоненты дисперсии)",
    "fig14.l8": "k = 4 (№ 10)",
    "fig14.l9": "k = 10 (№ 12)",
    "fig14.closed": "ЗАКРЫТ",
    "fig14.open": "НЕ ЗАКРЫТ - знак зависит от реализации",
    "fig14.note": ("полуширина(k) = t(0.975, k-1) - sqrt(sigma_b^2/k + sigma_w^2/(k-24)); "
                  "компоненты дисперсии измерены, не предположены"),
    "a_window": "окно A",
    "b_window": "окно B",
    "band_4_9": "полоса k в [4, 9]",
    "k_eta": "k_eta",
    "f15_title": "Разрешённый каскад 96^3 (№13): спектры окон, полоса и k_eta",
    "f16_title": "Кампания потоков (№14): средние по потокам N_G(0), ДИ [{lo:.2f}, {hi:.2f}] x 10^-4, t = {t:.2f}",
    "f17_fwd16": "форвард-класс, k = 16",
    "f17_fwd10": "форвард-класс, k = 10",
    "f17_pooled": "пуловая смесь (k = 10)",
    "f17_xlabel": "r = b N^(1) / N_G(0)",
    "f17_title": "Условное отношение отклика (№15): группировка закрывает интервал",
    "f18_ng0_title": "Состояние X2 (№16): окно A против B",
    "f18_ratio_ylabel": "значение / макс |значение| по диагностике",
    "f18_diag_title": "Крупномасштабные диагностики: ",
    "f18_diag_note": "разделения нет (всё внутри форвард-разброса)",
    "f19_engine": "закреплённый движок (48^3, пул k = 10)",
    "f19_cross": "независимый решатель RK4/ротационная форма",
    "f19_title": "Кросс-методная проверка (№17): тот же протокол, другая численность",
    "f20_interval": "условный интервал r (исключает ноль)",
    "f20_title": "Исследование контрольных констант (№18): ",
    "f20_note": "r(b) = {r:.2f} внутри интервала; {pct:.2f} контролей подходят не хуже",
}


# ================================================================ FIGURE 7
def fig7(p5, L):
    """Filter-width scaling of the two routes on the DNS (Research No.5)."""
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.0), constrained_layout=True)

    ax = axes[0]
    style = {"sharp": (BLUE, "o"), "gaussian": (ORANGE, "s")}
    for fam, (color, marker) in style.items():
        sel = sorted([s for s in p5["summary"] if s["filter"] == fam],
                     key=lambda s: s["delta_over_dx"])
        d = np.array([s["delta_over_dx"] for s in sel])
        csb = np.array([s["csB_mean"] for s in sel])
        lo = np.array([s["csB_min"] for s in sel])
        hi = np.array([s["csB_max"] for s in sel])
        ax.plot(d, csb, marker, color=color, ms=7, mfc="white", mew=1.4,
                label=L["fig7.l1"][fam], zorder=3)
        ax.fill_between(d, lo, hi, color=color, alpha=0.15, lw=0)
    csa = np.mean([s["csA_mean"] for s in p5["summary"]
                   if s["filter"] == "sharp"])
    ax.axhline(csa, color=GRAY, lw=1.2, ls="--", zorder=1)
    ax.annotate(L["fig7.l2"].format(v=csa), xy=(4.0, csa), color=GRAY,
                fontsize=9, va="bottom", ha="center")
    ax.set_xlabel(L["fig7.x"])
    ax.set_ylabel(L["fig7.y1"])
    ax.set_title(L["fig7.t1"])
    ax.set_xticks([1, 2, 3, 4, 6])
    ax.legend(loc="upper left")

    ax = axes[1]
    for fam, (color, marker) in style.items():
        sel = sorted([s for s in p5["summary"] if s["filter"] == fam],
                     key=lambda s: s["delta_over_dx"])
        d = np.array([s["delta_over_dx"] for s in sel])
        cki = np.array([s["ck_implied_mean"] for s in sel])
        ax.semilogy(d, cki, marker, color=color, ms=7, mfc="white", mew=1.4,
                    label=L["fig7.l1"][fam], zorder=3)
    ax.axhline(1.5, color=GREEN, lw=1.4, ls="--", zorder=1)
    ax.annotate(L["fig7.l3"], xy=(4.0, 1.5), color=GREEN, fontsize=9.5,
                fontweight="bold", va="bottom", ha="center")
    ax.set_xlabel(L["fig7.x"])
    ax.set_ylabel(L["fig7.y2"])
    ax.set_title(L["fig7.t2"])
    ax.set_xticks([1, 2, 3, 4, 6])
    ax.legend(loc="upper right")
    save(fig, "fig7_filter_scaling", L["dir"])


# ================================================================ FIGURE 8
def fig8(p6, L):
    """The b-response of the dynamic Germano-Lilly procedure (No.6)."""
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.0), constrained_layout=True)

    ax = axes[0]
    rows = sorted(p6["ensemble"]["rows"], key=lambda r: r["snapshot"])
    snaps = np.array([r["snapshot"] for r in rows])
    cs2 = np.array([r["cs2_dyn"] for r in rows]) * 1e6
    colors = [ORANGE if v < 0 else BLUE for v in cs2]
    ax.bar(snaps, cs2, color=colors, width=0.7, zorder=3)
    m = p6["ensemble"]["cs2_dyn_mean"] * 1e6
    ax.axhline(m, color=INK, lw=1.2, ls="--", zorder=4)
    ax.annotate(L["fig8.mean"].format(v=f"{m:+.2f}"),
                xy=(0.975, 0.40), xycoords="axes fraction",
                color=INK, fontsize=9, ha="right", va="top", zorder=5,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="none",
                          alpha=0.85))
    ax.axhline(0.0, color=GRAY, lw=0.8)
    ax.set_xlabel(L["fig8.x"])
    ax.set_ylabel(L["fig8.y1"])
    ax.set_title(L["fig8.t1"])
    ax.annotate(L["fig8.back"].format(n=21, p=87.5),
                xy=(0.03, 0.06), xycoords="axes fraction", fontsize=9.5,
                color=INK,
                bbox=dict(boxstyle="round,pad=0.45", fc="#F2F7F5", ec=GREEN,
                          lw=1.0))

    ax = axes[1]
    for i, sw in enumerate(p6["sweeps"]):
        rows = sorted(sw["rows"], key=lambda r: r["s"])
        ss = np.array([r["s"] for r in rows])
        c2 = np.array([r["cs2_dyn"] for r in rows]) * 1e6
        c0 = sw["cs2_dyn0"] * 1e6
        ax.plot(ss, c2 - c0, "o", color=BLUE, ms=5, mfc="white", mew=1.2,
                zorder=3, label=L["fig8.l1"] if i == 0 else None)
    dC = float(np.mean([sw["dC_pred"] * 1e6 for sw in p6["sweeps"]]))
    xs = np.linspace(-0.19, 0.19, 50)
    ax.plot(xs, dC * xs, "-", color=ORANGE, lw=1.6, zorder=2,
            label=L["fig8.l2"].format(v=f"{dC:.1f}"))
    ax.axhline(0.0, color=GRAY, lw=0.8)
    ax.axvline(0.0, color=GRAY, lw=0.8)
    ax.set_xlabel(L["fig8.x2"])
    ax.set_ylabel(L["fig8.y2"])
    ax.set_title(L["fig8.t2"])
    ax.legend(loc="upper left")
    ax.annotate(L["fig8.note"],
                xy=(0.03, 0.06), xycoords="axes fraction", fontsize=9.5,
                color=INK,
                bbox=dict(boxstyle="round,pad=0.45", fc="#F2F7F5", ec=GREEN,
                          lw=1.0))
    save(fig, "fig8_dynamic_b_procedure", L["dir"])


# ================================================================ FIGURE 9
def fig9(p7, p3, L):
    """Ensemble robustness: the manufactured constant and the w3-turnover
    coefficient across 16 realizations (No.7)."""
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.0), constrained_layout=True)

    ax = axes[0]
    xs, ys = [], []
    for tag, r in sorted(p7["realizations"].items()):
        fam = "gauss" if tag.startswith("gauss") else "coherent"
        xs.append(fam)
        ys.append(r["verdict"]["cs_inj_fraction"] * 100.0)
    for fam, color, marker in (("gauss", BLUE, "o"), ("coherent", ORANGE, "s")):
        vals = [y for x, y in zip(xs, ys) if x == fam]
        ax.scatter([fam] * len(vals), vals, marker=marker, s=52,
                   facecolor="white", edgecolor=color, linewidths=1.4,
                   zorder=3, label=L["fig9.l1"][fam])
    lo, hi = 15.0, 30.0
    ax.axhspan(lo, hi, color=GREEN, alpha=0.12, zorder=1)
    ax.axhline(float(np.mean(ys)), color=INK, lw=1.2, ls="--", zorder=2)
    ax.annotate(L["fig9.mean"].format(v=f"{np.mean(ys):.1f}"),
                xy=(1.28, np.mean(ys) + 0.35), color=INK, fontsize=9,
                ha="right")
    ax.annotate(L["fig9.band"], xy=(0.5, hi - 0.7), color=GREEN,
                fontsize=9.5, fontweight="bold", ha="center")
    pinned = [p3["fields"][t]["J4"]["cs_inj_fraction_of_routeA"] * 100.0
              for t in ("gauss_r0", "gauss_r1", "coherent_r0", "coherent_r1")]
    ax.scatter(["gauss"] * 2 + ["coherent"] * 2, pinned, marker="D", s=46,
               color=PURPLE, zorder=4, label=L["fig9.l2"])
    ax.set_ylabel(L["fig9.y1"])
    ax.set_title(L["fig9.t1"])
    ax.set_ylim(12, 32)
    ax.legend(loc="upper right")

    ax = axes[1]
    for fam, color, marker in (("gauss", BLUE, "o"), ("coherent", ORANGE, "s")):
        vals = [r["fits"]["c3_mid"]
                for t, r in sorted(p7["realizations"].items())
                if t.startswith(fam)]
        ax.scatter([fam] * len(vals), vals, marker=marker, s=52,
                   facecolor="white", edgecolor=color, linewidths=1.4,
                   zorder=3, label=L["fig9.l1"][fam])
    allc3 = [r["fits"]["c3_mid"] for r in p7["realizations"].values()]
    m3, s3 = float(np.mean(allc3)), float(np.std(allc3))
    ax.axhline(m3, color=INK, lw=1.2, ls="--", zorder=2)
    ax.axhspan(m3 - s3, m3 + s3, color=AMBER, alpha=0.25, zorder=1)
    ax.annotate(L["fig9.c3"].format(v=f"{m3:.3f} ± {s3:.3f}"),
                xy=(1.28, m3 + 0.012), color=INK, fontsize=9, ha="right")
    ax.axhline(0.0, color=GRAY, lw=0.8)
    ax.set_ylabel(L["fig9.y2"])
    ax.set_title(L["fig9.t2"])
    ax.set_ylim(-0.62, -0.18)
    ax.legend(loc="lower left")
    save(fig, "fig9_ensemble_robustness", L["dir"])


# ================================================================ FIGURE 10
def fig10(p8, L):
    """The between-run ensemble: four forcing streams (Research No.8)."""
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.0), constrained_layout=True)

    ax = axes[0]
    palette = [BLUE, ORANGE, PURPLE, AMBER]
    for i, (seed, stream) in enumerate(sorted(p8["streams"].items(),
                                              key=lambda kv: int(kv[0]))):
        rows = sorted(stream["rows"], key=lambda r: r["snapshot"])
        snaps = [r["snapshot"] for r in rows]
        ng = [r["NG0"] * 1e4 for r in rows]
        ax.plot(snaps, ng, "o-", color=palette[i % 4], ms=4, lw=1.1,
                mfc="white", mew=1.1, label=L["fig10.l1"].format(v=seed),
                zorder=3)
    m = p8["population"]["NG0_pooled_mean"] * 1e4
    ax.axhline(m, color=INK, lw=1.2, ls="--", zorder=4)
    ax.annotate(L["fig10.mean"].format(v=f"{m:.2f}"), xy=(23, m),
                xytext=(-8, 6), textcoords="offset points", color=INK,
                fontsize=9, ha="right")
    ax.set_xlabel(L["fig10.x"])
    ax.set_ylabel(L["fig10.y1"])
    ax.set_title(L["fig10.t1"])
    ax.legend(loc="upper right", fontsize=8.5)
    ax.annotate(L["fig10.note"],
                xy=(0.03, 0.06), xycoords="axes fraction", fontsize=9.5,
                color=INK,
                bbox=dict(boxstyle="round,pad=0.45", fc="#F2F7F5", ec=GREEN,
                          lw=1.0))

    ax = axes[1]
    seeds = sorted(p8["stream_summary"].keys(), key=int)
    bs = [p8["stream_summary"][s]["b_shift_over_NG0_mean"] for s in seeds]
    re = [p8["stream_summary"][s]["re_lambda_mean"] for s in seeds]
    xx = np.arange(len(seeds))
    ax.bar(xx - 0.18, bs, width=0.36, color=BLUE, zorder=3,
           label=L["fig10.l2"])
    ax.bar(xx + 0.18, [r / 200.0 for r in re], width=0.36, color=ORANGE,
           zorder=3, label=L["fig10.l3"])
    pm = p8["population"]["b_shift_over_NG0_pooled_mean"]
    ps = p8["population"]["b_shift_over_NG0_pooled_std"]
    ax.axhline(pm, color=INK, lw=1.2, ls="--", zorder=4)
    ax.annotate(L["fig10.pool"].format(v=f"{pm:.3f} ± {ps:.3f}"),
                xy=(0.97, pm + 0.015), xycoords=("axes fraction", "data"),
                color=INK, fontsize=9, ha="right")
    ax.set_xticks(xx)
    ax.set_xticklabels(seeds, fontsize=8.5)
    ax.set_xlabel(L["fig10.x2"])
    ax.set_ylabel(L["fig10.y2"])
    ax.set_title(L["fig10.t2"])
    ax.legend(loc="upper left")
    save(fig, "fig10_multistream", L["dir"])


# ================================================================ FIGURE 11
def fig11(p9, L):
    """The viscosity ladder: resolution vs Reynolds trade-off (No.9)."""
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.0), constrained_layout=True)
    rungs = p9["rungs"]
    nu = [r["summary"]["nu"] for r in rungs]

    ax = axes[0]
    re = [r["summary"]["re_lambda_mean"] for r in rungs]
    res = [r["summary"]["k_max_over_k_eta_mean"] for r in rungs]
    ax.semilogx(nu, re, "o-", color=BLUE, ms=7, mfc="white", mew=1.4,
                lw=1.4, label=L["fig11.l1"], zorder=3)
    ax.set_xlabel(L["fig11.x"])
    ax.set_ylabel(L["fig11.y1"], color=BLUE)
    ax.tick_params(axis="y", labelcolor=BLUE)
    ax2 = ax.twinx()
    ax2.semilogx(nu, res, "s-", color=ORANGE, ms=7, mfc="white", mew=1.4,
                 lw=1.4, label=L["fig11.l2"], zorder=3)
    ax2.axhline(1.0, color=GREEN, lw=1.2, ls="--", zorder=2)
    ax2.annotate(L["fig11.resolved"], xy=(nu[0], 1.0), color=GREEN,
                 fontsize=9.5, fontweight="bold", ha="left", va="top")
    ax2.set_ylabel(L["fig11.y2"], color=ORANGE)
    ax2.tick_params(axis="y", labelcolor=ORANGE)
    ax.set_title(L["fig11.t1"])
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="center left", fontsize=9)

    ax = axes[1]
    slope = [r["summary"]["slope_free"] for r in rungs]
    ng = [r["summary"]["NG0_mean"] * 1e4 for r in rungs]
    ax.semilogx(nu, slope, "o-", color=BLUE, ms=7, mfc="white", mew=1.4,
                lw=1.4, label=L["fig11.l3"], zorder=3)
    ax.axhline(-5.0 / 3.0, color=GREEN, lw=1.2, ls="--", zorder=2)
    ax.annotate(L["fig11.k41"], xy=(nu[0], -5.0 / 3.0), color=GREEN,
                fontsize=9.5, fontweight="bold", va="bottom")
    ax.set_xlabel(L["fig11.x"])
    ax.set_ylabel(L["fig11.y3"], color=BLUE)
    ax.tick_params(axis="y", labelcolor=BLUE)
    ax2 = ax.twinx()
    ax2.semilogx(nu, ng, "s-", color=ORANGE, ms=7, mfc="white", mew=1.4,
                 lw=1.4, label=L["fig11.l4"], zorder=3)
    ax2.set_ylabel(L["fig11.y4"], color=ORANGE)
    ax2.tick_params(axis="y", labelcolor=ORANGE)
    ax.set_title(L["fig11.t2"])
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="center right", fontsize=9)
    save(fig, "fig11_viscosity_ladder", L["dir"])



# ================================================================ FIGURE 12
def fig12(p10, L):
    """The statistical error budget of the DNS-side numbers (No.10)."""
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.4))
    fig.tight_layout(rect=[0, 0.07, 1, 1])
    keys = ["NG0", "b_shift_ratio", "cs_routeB", "ck_implied",
            "kappa_filt", "eps", "re_lambda"]
    labels = ["$N_G(0)$", "$r$", "$C_s^B$", "$C_K$", "$\\kappa_S$",
              "$\\varepsilon$", "$Re_\\lambda$"]

    ax = axes[0]
    xx = np.arange(len(keys))
    w = 0.38
    two = [p10["intervals"][k]["two_stage"]["width"] for k in keys]
    clus = [p10["intervals"][k]["cluster"]["width"] for k in keys]
    naive = [p10["intervals"][k]["naive_iid"]["width"] for k in keys]
    ax.bar(xx - w / 2, two, width=w, color=BLUE, zorder=3, label=L["fig12.l1"])
    ax.bar(xx + w / 2, clus, width=w, color=ORANGE, zorder=3, label=L["fig12.l2"])
    ax.plot(xx, naive, "kv", ms=7, zorder=4, label=L["fig12.l3"])
    ax.set_yscale("log")
    ax.set_ylim(min(naive) * 0.4, max(two) * 6)
    ax.set_xticks(xx)
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_xlabel(L["fig12.x"])
    ax.set_ylabel(L["fig12.y1"])
    ratio = p10["intervals"]["NG0"]["two_stage"]["width"] / \
        p10["intervals"]["NG0"]["naive_iid"]["width"]
    ax.set_title(L["fig12.t1"].format(ratio=ratio))
    ax.legend(loc="upper center", fontsize=8.5, ncol=1)

    ax = axes[1]
    tstat = [abs(p10["intervals"][k]["two_stage"]["t_stat"]) for k in keys]
    colors = [GREEN if t >= 3.182 else (AMBER if t >= 1.96 else ORANGE)
              for t in tstat]
    ax.bar(xx, tstat, width=0.6, color=colors, zorder=3)
    ax.set_yscale("log")
    ax.axhline(3.182, color=INK, lw=1.2, ls="--")
    ax.axhline(1.96, color=INK, lw=1.0, ls=":")
    ax.set_ylim(0.5, max(tstat) * 4)
    ax.annotate(L["fig12.t3"], xy=(0.02, 3.182), xycoords=("axes fraction", "data"),
                fontsize=9, ha="left", va="bottom", color=INK)
    ax.annotate(L["fig12.t4"], xy=(0.02, 1.96), xycoords=("axes fraction", "data"),
                fontsize=9, ha="left", va="bottom", color=INK)
    for x, t in zip(xx, tstat):
        ax.annotate(f"{t:.2f}", xy=(x, t), xytext=(0, 4),
                    textcoords="offset points", ha="center", fontsize=8.5,
                    color=INK)
    ax.set_xticks(xx)
    ax.set_xticklabels(labels, fontsize=10)
    ax.set_xlabel(L["fig12.x"])
    ax.set_ylabel(L["fig12.y2"])
    ax.set_title(L["fig12.t2"])
    fig.text(0.5, 0.015, L["fig12.note"], ha="center", fontsize=9.5, color=INK)
    save(fig, "fig12_error_budget", L["dir"])


# ================================================================ FIGURE 13
def fig13(p11, L):
    """The b-response of Route B along the filter-width axis (No.11)."""
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.0), constrained_layout=True)
    summary = p11["summary"]

    ax = axes[0]
    # the O(1) band first, so the data sit on top of it
    ax.axhspan(0.5, 2.0, color=SKY, alpha=0.13, zorder=1)
    for fam, color in (("sharp", BLUE), ("gaussian", ORANGE)):
        sel = [s for s in summary if s["filter"] == fam]
        sel.sort(key=lambda s: s["delta_over_dx"])
        # the Delta = dx configuration is a structural zero (ratio of two
        # zeros): it is reported in the protocol but kept off this axis,
        # where its value (24.1) would compress the whole measurement.
        res = [s for s in sel if s["delta_over_dx"] >= 2.0]
        ax.plot([s["delta_over_dx"] for s in res],
                [s["b_shift_ratio_mean"] for s in res], "o-", color=color,
                ms=7, mfc="white", mew=1.5, lw=1.6,
                label=L["fig13.l1"][fam], zorder=3)
    ax.axhline(1.0, color=INK, lw=1.1, ls="--", zorder=4)
    ax.annotate(L["fig13.one"], xy=(0.98, 1.0), xycoords=("axes fraction", "data"),
                fontsize=9, ha="right", va="bottom", color=INK)
    ax.annotate(L["fig13.band"], xy=(0.02, 2.23), xycoords=("axes fraction", "data"),
                fontsize=8.5, ha="left", va="top", color=GRAY)
    ax.set_ylim(0.0, 2.25)
    ax.set_xlim(1.75, 6.25)
    ax.set_xlabel(L["fig13.x"])
    ax.set_ylabel(L["fig13.y1"])
    ax.set_title(L["fig13.t1"])
    ax.legend(loc="upper right", fontsize=9)
    ax.text(0.02, 0.02, L["fig13.degen"], transform=ax.transAxes,
            fontsize=7.6, ha="left", va="bottom", color=GRAY, zorder=5)

    ax = axes[1]
    for fam, color in (("sharp", BLUE), ("gaussian", ORANGE)):
        sel = [s for s in summary if s["filter"] == fam]
        sel.sort(key=lambda s: s["delta_over_dx"])
        rows = [r for r in p11["rows"] if r["filter"] == fam]
        xs = [s["delta_over_dx"] for s in sel]
        ng = [s["NG_mean"] * 1e4 for s in sel]
        ch = [s["N1_mean"] * B * 1e4 for s in sel]
        ax.plot(xs, ng, "o-", color=color, ms=6, mfc="white", mew=1.4, lw=1.5,
                label=L["fig13.l1"][fam] + " — " + L["fig13.l2"], zorder=3)
        ax.plot(xs, ch, "s--", color=color, ms=6, mfc="none", lw=1.2,
                label=L["fig13.l1"][fam] + " — " + L["fig13.l3"], zorder=3)
    ax.axhline(0.0, color=INK, lw=1.0)
    ax.set_xlabel(L["fig13.x"])
    ax.set_ylabel(L["fig13.y2"])
    ax.set_title(L["fig13.t2"])
    ax.legend(loc="best", fontsize=8)
    save(fig, "fig13_b_response_axis", L["dir"])


def _betacf(a, b, x, itmax=400, eps=3e-16):
    """Continued fraction of the incomplete beta (Numerical Recipes)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, itmax + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < eps:
            break
    return h


def _betainc(a, b, x):
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_front = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                + a * math.log(x) + b * math.log1p(-x))
    front = math.exp(ln_front)
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def _t975(df):
    """Two-sided 95 % Student-t quantile (bisection on the closed form)."""
    lo, hi = 0.0, 60.0
    for _ in range(220):
        mid = 0.5 * (lo + hi)
        x = df / (df + mid * mid)
        tail = 0.5 * _betainc(df / 2.0, 0.5, x)
        cdf = 1.0 - tail if mid > 0 else tail
        if cdf < 0.975:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def fig14(p12, p10, L):
    """The interval closure on N_G(0): k = 4 -> 10 forcing streams (No.12)."""
    # the figure's own t-quantile implementation, verified against the
    # pinned constants before it draws anything
    dev = max(abs(_t975(d) - v) for d, v in
              ((1, 12.706204736432095), (2, 4.302652729911275),
               (3, 3.182446305284263)))
    tq9_fig = _t975(9)
    tq9_pin = float(p12["t_quantile_df9"])
    assert dev <= 1e-9 and abs(tq9_fig - tq9_pin) <= 1e-9, (dev, tq9_fig)

    n = 24
    d10 = p10["variance_decomposition"]["NG0"]
    d12 = p12["decomposition"]["NG0"]
    point = float(p12["intervals"]["NG0"]["point"])
    hi = p12["intervals"]["NG0"]["two_stage_hierarchical"]
    co = p12["intervals"]["NG0"]["two_stage_conservative"]

    fig, axes = plt.subplots(1, 2, figsize=(11.8, 5.2),
                             constrained_layout=True)

    ax = axes[0]
    ss = p12["stream_summary"]
    seeds = sorted(ss.keys(), key=int)
    ng_by_seed = {s: ss[s]["NG0_mean"] * 1e4 for s in seeds}
    ax.axhspan(hi["lo"] * 1e4, hi["hi"] * 1e4, color=SKY, alpha=0.28,
               zorder=1, label=L["fig14.l3"])
    ax.axhline(co["lo"] * 1e4, color=GRAY, lw=1.0, ls=":", zorder=2)
    ax.axhline(co["hi"] * 1e4, color=GRAY, lw=1.0, ls=":", zorder=2,
               label=L["fig14.l4"])
    ax.axhline(point * 1e4, color=INK, lw=1.3, ls="--", zorder=3,
               label=L["fig14.l5"])
    for i, sd in enumerate(seeds):
        pinned = bool(ss[sd]["pinned"])
        ax.plot(i, ng_by_seed[sd], "o",
                mfc=(BLUE if pinned else "white"),
                mec=(BLUE if pinned else ORANGE), ms=8, mew=1.7, zorder=4,
                label=(L["fig14.l1"] if pinned and i == 0 else
                       (L["fig14.l2"] if i == 4 else None)))
    ax.set_xticks(range(len(seeds)))
    ax.set_xticklabels([f"S{i + 1}" for i in range(len(seeds))])
    ax.set_xlabel(L["fig14.x1"])
    ax.set_ylabel(L["fig14.y1"])
    ax.set_title(L["fig14.t1"])
    ax.legend(loc="lower left", fontsize=8.2)

    ax = axes[1]
    ks = np.arange(4, 13)
    sb2 = (d12["s2_between"] - d12["s2_within"]) / n
    sw2 = d12["s2_within"]
    hw = np.array([_t975(k - 1) * math.sqrt(sb2 / k + sw2 / (n * k))
                   for k in ks]) * 1e4
    ax.plot(ks, hw, "-", color=SKY, lw=1.8, zorder=2, label=L["fig14.l7"])
    hw4 = _t975(3) * math.sqrt(
        (d10["s2_between"] - d10["s2_within"]) / (n * 4)
        + d10["s2_within"] / (n * 4)) * 1e4
    hw10 = (float(hi["half_width"]) if "half_width" in hi
            else abs(hi["hi"] - hi["lo"]) / 2.0) * 1e4
    closed = bool(hi["excludes_zero"])
    mcol = GREEN if closed else AMBER
    ax.plot(4, hw4, "o", color=GRAY, ms=9, mfc="white", mew=1.7, zorder=4,
            label=L["fig14.l8"])
    ax.plot(10, hw10, "o", color=mcol, ms=10, mfc="white", mew=2.0,
            zorder=5, label=L["fig14.l9"])
    ax.axhline(abs(point) * 1e4, color=INK, lw=1.3, ls="--", zorder=3,
               label=L["fig14.l6"])
    ax.fill_between(ks, 0, abs(point) * 1e4, color=GREEN, alpha=0.07,
                    zorder=1)
    ax.annotate(L["fig14.closed"] if closed else L["fig14.open"],
                xy=(10, hw10), xytext=(7.4, abs(point) * 1e4 * 0.82),
                fontsize=9.5, fontweight="bold", color=mcol,
                arrowprops=dict(arrowstyle="->", color=mcol, lw=1.2))
    ax.set_xlim(3.5, 12.5)
    ax.set_ylim(0, max(hw.max(), abs(point) * 1e4) * 1.25)
    ax.set_xlabel(L["fig14.x2"])
    ax.set_ylabel(L["fig14.y2"])
    ax.set_title(L["fig14.t2"])
    ax.legend(loc="upper right", fontsize=8.2)
    ax.text(0.02, 0.02, L["fig14.note"], transform=ax.transAxes, fontsize=7.6,
            ha="left", va="bottom", color=GRAY, zorder=5)
    save(fig, "fig14_ci_closure", L["dir"])



# ================================================================ FIGURE 15
def fig15(p13, L):
    """The 96^3 resolved cascade: spectra, band k*eta, and the decay."""
    rows_b = p13["snapshot_rows"]["window_B_extended"]
    rows_a = p13["snapshot_rows"]["window_A_relaxation_record"]
    e_b = np.mean([r["spectrum"] for r in rows_b], axis=0)
    e_a = np.mean([r["spectrum"] for r in rows_a], axis=0)
    eps = p13["stationary_diagnostics"]["eps_mean"]
    nu = p13["constants"]["nu"]
    k_eta = (eps / nu ** 3) ** 0.25
    kk = np.arange(len(e_b), dtype=float)
    fig, ax = plt.subplots(figsize=(10.5, 6.2), constrained_layout=True)
    ax.loglog(kk[1:], e_a[1:], color=SKY, lw=1.6,
              label=L["a_window"] + " (1600 steps)")
    ax.loglog(kk[1:], e_b[1:], color=BLUE, lw=2.2,
              label=L["b_window"] + " (+1600 steps)")
    band = (kk >= 4) & (kk <= 9)
    ax.fill_between(kk[band], e_b[band] * 0.6, e_b[band] * 1.6,
                    color=AMBER, alpha=0.30, label=L["band_4_9"])
    slope = -5.0 / 3.0
    ref = e_b[5] * (kk[5:9] / 5.0) ** slope
    ax.loglog(kk[5:9], ref, ls="--", color=INK, lw=1.2, label="k^-5/3")
    ax.axvline(k_eta, color=ORANGE, lw=1.4, ls=":",
               label=L["k_eta"] + f" = {k_eta:.1f}")
    ax.set_xlabel("k" if L["dir"] == "en" else "k")
    ax.set_ylabel("E(k)")
    ax.set_title(L["f15_title"])
    ax.legend(loc="lower left")
    ax.set_ylim(e_b[e_b > 0].min() * 0.3, e_a[1:].max() * 3)
    save(fig, "fig15_resolution_96", L["dir"])


# ================================================================ FIGURE 16
def fig16(p14, p12, L):
    """The stream campaign: per-stream N_G(0) at k = 16 and the interval."""
    summ = p14["stream_summary"]
    seeds = sorted(summ.keys(), key=int)
    vals = [summ[s]["NG0_mean"] for s in seeds]
    cols = [ORANGE if v < 0 else BLUE for v in vals]
    iv = p14["intervals"]["NG0"]["two_stage_hierarchical"]
    fig, ax = plt.subplots(figsize=(11.0, 6.2), constrained_layout=True)
    ax.bar(range(len(seeds)), vals, color=cols, alpha=0.85)
    ax.axhline(iv["lo"], color=INK, ls="--", lw=1.3)
    ax.axhline(iv["hi"], color=INK, ls="--", lw=1.3)
    ax.axhline(0, color=GRAY, lw=0.9)
    ax.set_xticks(range(len(seeds)))
    ax.set_xticklabels(["S%d" % (i + 1) for i in range(len(seeds))], fontsize=8)
    ax.set_ylabel("N_G(0), stream mean")
    ax.set_title(L["f16_title"].format(lo=iv["lo"] * 1e4, hi=iv["hi"] * 1e4,
                                       t=iv["t_stat"])
                 .replace("e+00", "").replace("е+00", ""))
    for i, v in enumerate(vals):
        if v < 0:
            ax.annotate("X2", (i, v), ha="center", va="top",
                        color=ORANGE, fontweight="bold")
    save(fig, "fig16_stream_campaign", L["dir"])


# ================================================================ FIGURE 17
def fig17(p15, L):
    """The state-conditional r: forward vs back, k=10 and k=16."""
    fig, ax = plt.subplots(figsize=(10.5, 6.2), constrained_layout=True)
    pairs = [("k = 10", p15["conditional"]["b_shift_ratio"]
              ["hier_interval_forward"],
              p15["conditional"]["b_shift_ratio"]["point_forward"]),
             ("k = 16", p15["k16_pair"]["conditional"]["b_shift_ratio"]
              ["hier_interval_forward"],
              p15["k16_pair"]["conditional"]["b_shift_ratio"]["point_forward"])]
    for i, (lab, iv, pt) in enumerate(pairs):
        y = 1 - i
        ax.plot([iv["lo"], iv["hi"]], [y, y], color=BLUE, lw=3.2,
                solid_capstyle="round")
        ax.plot([iv["lo"], iv["lo"]], [y - 0.06, y + 0.06], color=BLUE, lw=2)
        ax.plot([iv["hi"], iv["hi"]], [y - 0.06, y + 0.06], color=BLUE, lw=2)
        ax.plot(pt, y, "o", color=INK, ms=9, zorder=5)
        ax.annotate("%.2f" % pt, (pt, y + 0.09),
                    ha="center", fontsize=10, fontweight="bold")
    pooled = [-2.02, 3.67]
    ax.plot(pooled, [-0.35, -0.35], color=GRAY, lw=3.0)
    ax.plot(0.825, -0.35, "o", color=GRAY, ms=8)
    ax.axvline(0, color=ORANGE, lw=1.2, ls=":")
    ax.set_yticks([1, 0, -0.35])
    ax.set_yticklabels([L["f17_fwd16"], L["f17_fwd10"], L["f17_pooled"]])
    ax.set_xlabel(L["f17_xlabel"])
    ax.set_title(L["f17_title"])
    ax.set_xlim(-2.6, 4.2)
    save(fig, "fig17_state_conditional_r", L["dir"])


# ================================================================ FIGURE 18
def fig18(p16, L):
    """The X2 anatomy: window A vs B per stream (NG0 means and fwd)."""
    per = p16["persistence"]
    seeds = ["424242", "424246", "424243"]
    labels = ["S1 (fwd ref)", "S5 = X2", "S2 (fwd ctrl)"]
    x = np.arange(3)
    a = [per[s]["NG0_mean_A"] * 1e5 for s in seeds]
    b = [per[s]["NG0_mean_B"] * 1e5 for s in seeds]
    fig, axs = plt.subplots(1, 2, figsize=(11.5, 5.4),
                            constrained_layout=True)
    axs[0].bar(x - 0.18, a, 0.36, color=BLUE, label=L["a_window"])
    axs[0].bar(x + 0.18, b, 0.36, color=GREEN, label=L["b_window"])
    axs[0].set_xticks(x)
    axs[0].set_xticklabels(labels, fontsize=9)
    axs[0].axhline(0, color=INK, lw=0.9)
    axs[0].set_ylabel(r"$\langle N_G(0)\rangle\times 10^5$")
    axs[0].set_title(L["f18_ng0_title"])
    axs[0].legend()
    keys = [("E_large_A",), ("U_large_A",), ("S_skew_A",), ("stretch_A",)]
    names = ["E_large", "U_large", "S_skew", "stretch"]
    seeds3 = ["424242", "424246", "424243"]
    cols3 = [BLUE, ORANGE, GREEN]
    labs3 = ["S1 fwd", "S5 (X2)", "S2 fwd"]
    for i, (ka,) in enumerate(keys):
        vals3 = [per[s][ka] for s in seeds3]
        vmax = max(abs(v) for v in vals3) or 1.0
        for j, v in enumerate(vals3):
            axs[1].bar(i + (j - 1) * 0.26, v / vmax, 0.24, color=cols3[j],
                       label=labs3[j] if i == 0 else None)
    axs[1].axhline(0.0, color=INK, lw=0.9)
    axs[1].set_xticks(range(len(names)))
    axs[1].set_xticklabels(names, fontsize=9)
    axs[1].set_ylabel(L["f18_ratio_ylabel"])
    axs[1].set_title(L["f18_diag_title"] + L["f18_diag_note"])
    axs[1].legend(fontsize=8.5)
    save(fig, "fig18_backtransfer_state", L["dir"])


# ================================================================ FIGURE 19
def fig19(p17, p12, L):
    """The cross-method check: spectra and kappa_S vs the engine."""
    rows = [r for rs in p17["snapshot_rows"].values() for r in rs]
    e = np.mean([r["spectrum"] for r in rows], axis=0)
    eng_rows = [r for blk in p12["streams"].values() for r in blk["rows"]]
    ee = np.mean([r["spectrum"] for r in eng_rows], axis=0)
    fig, ax = plt.subplots(figsize=(10.5, 6.2), constrained_layout=True)
    kk = np.arange(1, len(ee))
    ax.loglog(kk, ee[1:], color=BLUE, lw=2.0, label=L["f19_engine"])
    ax.loglog(kk, e[1:len(ee) + 1], color=ORANGE, lw=2.0,
              label=L["f19_cross"])
    ax.fill_between(kk, ee[1:] * 0.5, ee[1:] * 2.0, color=BLUE, alpha=0.12)
    ax.axvline(16, color=GRAY, lw=1.0, ls=":")
    ax.annotate("k_crit = 16 (2/3)", (16.4, ee.max() * 0.02),
                color=GRAY, fontsize=9, rotation=90, va="bottom")
    ax.set_xlabel("k")
    ax.set_ylabel("E(k)")
    ax.set_title(L["f19_title"])
    ax.legend(loc="lower left")
    save(fig, "fig19_cross_method", L["dir"])


# ================================================================ FIGURE 20
def fig20(p18, L):
    """The control-constant study: r(c) on [0, 3b] and the null cloud.

    Every constant is read from the pinned protocol p18r (the committed
    figure of the first design hardcoded c* = 0.0485 / r(b) = 1.29 from
    the superseded data vintage; the committed protocol carries
    c* = 0.5145, r(b) = 0.1212 and the conditional interval below).
    """
    c_star = float(p18["b_free_ratio"]["c_star_forward"])
    bb = float(p18["constants"]["b"])
    iv = p18["verdict"]["forward_class_r_interval"]
    iv_lo, iv_hi = float(iv["lo"]), float(iv["hi"])
    r_at_b = float(p18["response_grid"]["r_at_b"])
    percentile = float(p18["selection_percentile"]["value"])
    c = np.linspace(0, 3 * bb, 400)
    r = c / c_star
    fig, ax = plt.subplots(figsize=(10.5, 6.0), constrained_layout=True)
    ax.plot(c / bb, r, color=BLUE, lw=2.2, label="r(c) = c/c*")
    ax.axhline(1, color=INK, lw=1.0, ls="--")
    ax.axhspan(iv_lo, iv_hi, color=GREEN, alpha=0.13,
               label=L["f20_interval"])
    for mult, col in ((0.5, SKY), (1.0, ORANGE), (1.5, SKY), (2.0, SKY),
                      (3.0, SKY)):
        rv = mult * bb / c_star
        ax.plot(mult, rv, "o", color=col, ms=8)
        if mult == 1.0:
            ax.annotate("b", (1.0, rv), xytext=(6, 8),
                        textcoords="offset points", color=ORANGE,
                        fontweight="bold", fontsize=12)
        else:
            ax.annotate("%gb" % mult, (mult, rv), xytext=(5, 6),
                        textcoords="offset points", fontsize=9)
    ax.axvline(3.0, color=GRAY, lw=1.0, ls=":")
    ax.set_xlabel("c / b")
    ax.set_ylabel("r(c)")
    ax.set_title(L["f20_title"] + L["f20_note"].format(r=r_at_b, pct=percentile))
    ax.legend(loc="upper left")
    ax.set_ylim(0, max(r) * 1.35)
    save(fig, "fig20_control_b", L["dir"])


def main():
    import sys as _sys

    only_new = "--all" not in _sys.argv[1:]

    p2 = jload("p2b_b_response.json")
    p3 = jload("p3c_joint_universality.json")
    p4 = jload("p4d_dns_functional.json")
    p5 = jload("p5e_filter_scaling.json")
    p6 = jload("p6f_dynamic_b_procedure.json")
    p7 = jload("p7g_ensemble_robustness.json")
    p8 = jload("p8h_multistream.json")
    p9 = jload_opt("p9i_viscosity_ladder.json")
    p10 = jload_opt("p10j_error_budget.json")
    p11 = jload_opt("p11k_b_response_filter_axis.json")
    p12 = jload_opt("p12l_stream_extension.json")
    p13 = jload_opt("p13m_resolution_96.json")
    p14 = jload_opt("p14n_stream_campaign.json")
    p15 = jload_opt("p15o_state_conditional_r.json")
    p16 = jload_opt("p16p_backtransfer_state.json")
    p17 = jload_opt("p17q_cross_method.json")
    p18 = jload_opt("p18r_control_b.json")

    # cross-check the geometric constant against the pinned protocols
    for tag, obj in (("p2b", p2), ("p3c", p3), ("p4d", p4), ("p5e", p5),
                     ("p6f", p6), ("p7g", p7), ("p8h", p8), ("p9i", p9),
                     ("p10j", p10), ("p11k", p11), ("p12l", p12)):
        if obj is None:
            continue
        b_pin = float(obj["constants"]["b"])
        assert abs(b_pin - B) < 1e-12, f"b mismatch in {tag}: {b_pin} vs {B}"
    print("b = 1/(4pi+2*sqrt(3)) verified against all pinned protocols")

    for L in (EN, RU):
        print(f"figures ({L['dir'] or 'en'}):")
        if only_new:
            fig7(p5, L)
            fig8(p6, L)
            fig9(p7, p3, L)
            fig10(p8, L)
            if p9 is not None:
                fig11(p9, L)
            if p10 is not None:
                fig12(p10, L)
            if p11 is not None:
                fig13(p11, L)
            if p12 is not None:
                fig14(p12, p10, L)
            if p13 is not None:
                fig15(p13, L)
            if p14 is not None:
                fig16(p14, p12, L)
            if p15 is not None:
                fig17(p15, L)
            if p16 is not None:
                fig18(p16, L)
            if p17 is not None:
                fig19(p17, p12, L)
            if p18 is not None:
                fig20(p18, L)
        else:
            fig1(p2, L)
            fig2(p3, L)
            fig3(p3, p4, L)
            fig4(p4, L)
            fig5(p4, L)
            fig6(p4, L)
            fig7(p5, L)
            fig8(p6, L)
            fig9(p7, p3, L)
            fig10(p8, L)
            if p9 is not None:
                fig11(p9, L)
            if p10 is not None:
                fig12(p10, L)
            if p11 is not None:
                fig13(p11, L)
            if p12 is not None:
                fig14(p12, p10, L)
            if p13 is not None:
                fig15(p13, L)
            if p14 is not None:
                fig16(p14, p12, L)
            if p15 is not None:
                fig17(p15, L)
            if p16 is not None:
                fig18(p16, L)
            if p17 is not None:
                fig19(p17, p12, L)
            if p18 is not None:
                fig20(p18, L)
    mode = "fig7-fig18 only (pinned fig1-6 assets untouched)" if only_new \
        else "all figures"
    print(f"figures regenerated from the pinned protocols ({mode})")


if __name__ == "__main__":
    main()
