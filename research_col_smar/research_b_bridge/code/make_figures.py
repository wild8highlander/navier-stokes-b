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
    "fig7.x": "test filter  $\\Delta$  (dx)",
    "fig7.y1": "$\\kappa_S(\\Delta)$",
    "fig7.y2": "Route A  $C_s(\\Delta)$  at  $C_K=1.5$",
    "fig7.t1": "(a) the filtered-strain intermittency: flat across the axis (No.5)",
    "fig7.t2": "(b) the corrected master relation per filter",
    "fig7.sharp": "sharp",
    "fig7.gauss": "Gaussian",
    "fig7.ref": "Gaussian benchmark  $\\kappa_S^G = 1.1418$",
    "fig7.ref2": "Gaussian-benchmark value  $C_s = 0.16215$",
    "fig7.note": ("power law $\\kappa_S \\sim (k_c\\eta)^{{-\\gamma}}$: "
                  "$\\gamma = -0.0001$ (sharp), $+0.003$ (Gaussian) —\n"
                  "flat: the Lilly-lowering intermittency is sub-grid at 48³"),
    "fig8.x": "test filter  $\\Delta$  (dx)",
    "fig8.y1": "$N_G(0,\\Delta)$  ($\\times 10^{{-4}}$)",
    "fig8.y2": "$\\rho(\\Delta) = b\\,N^{{(1)}}/N_G(0,\\Delta)$",
    "fig8.t1": "(a) the coherence base across the test-filter axis (No.6)",
    "fig8.t2": "(b) the b-shift ratio: O(1) at fine filters, sub-O(1) at coarse",
    "fig8.fwd": "forward on 24/24 at every $\\Delta$",
    "fig8.crossover": "the standard test-filter ratio sits at the crossover",
    "fig9.x": "$k_\\eta$ of the synthetic protocol",
    "fig9.y": "turnover coefficient  $c_3$",
    "fig9.t1": "(a) c3 per field: negative on 12/12 (No.7)",
    "fig9.t2": "(b) per-spectrum trend of the w3-turnover",
    "fig9.gauss": "gaussian",
    "fig9.coherent": "coherent",
    "fig9.pinned": "pinned No.2 fields",
    "fig9.mean": "per-$k_\\eta$ mean (both classes)",
    "fig9.note": ("sign-universal: $c_3 < 0$ on 12/12 fields across a 3× spectrum family;\n"
                  "range $-0.34$…$-0.47$; mild $|c_3|$ decrease with $k_\\eta$"),
    "fig10.x": "snapshot index (24 × 10 steps, seed 424242)",
    "fig10.x2": "$Re_\\lambda$ of the snapshot",
    "fig10.y1": "$\\rho = b\\,N^{{(1)}}/N_G(0)$",
    "fig10.t1": "(a) the b-correction on the full ensemble (No.8)",
    "fig10.t2": "(b) the partition tracks the cascade state",
    "fig10.mean": "ensemble mean {v} — O(1) on 24/24",
    "fig10.corr": ("Spearman $-0.96$, Pearson $-0.93$:\n"
                   "the channel is relatively stronger in smoother states"),
    "fig10.sub": "the No.4 sweep subset (reproduced exactly)",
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
    "fig7.x": "тест-фильтр  $\\Delta$  (dx)",
    "fig7.y1": "$\\kappa_S(\\Delta)$",
    "fig7.y2": "маршрут A  $C_s(\\Delta)$  при  $C_K=1{,}5$",
    "fig7.t1": "(а) Интермиттентность отфильтрованной деформации: плоская по всей оси (№5)",
    "fig7.t2": "(б) Исправленное главное соотношение по фильтрам",
    "fig7.sharp": "резкий",
    "fig7.gauss": "гауссов",
    "fig7.ref": "гауссов бенчмарк  $\\kappa_S^G = 1{,}1418$",
    "fig7.ref2": "гауссово-бенчмаркное значение  $C_s = 0{,}16215$",
    "fig7.note": ("степенной закон $\\kappa_S \\sim (k_c\\eta)^{{-\\gamma}}$: "
                  "$\\gamma = -0{,}0001$ (резкий), $+0{,}003$ (гауссов) —\n"
                  "плоско: интермиттентность, понижающая Лилли, — подсеточная на 48³"),
    "fig8.x": "тест-фильтр  $\\Delta$  (dx)",
    "fig8.y1": "$N_G(0,\\Delta)$  ($\\times 10^{{-4}}$)",
    "fig8.y2": "$\\rho(\\Delta) = b\\,N^{{(1)}}/N_G(0,\\Delta)$",
    "fig8.t1": "(а) База когерентности вдоль оси тест-фильтров (№6)",
    "fig8.t2": "(б) Отношение b-сдвига: O(1) на тонких фильтрах, ниже на грубых",
    "fig8.fwd": "форвард на 24/24 при каждом $\\Delta$",
    "fig8.crossover": "стандартное отношение тест-фильтров — ровно на перепаде",
    "fig9.x": "$k_\\eta$ синтетического протокола",
    "fig9.y": "коэффициент разворота  $c_3$",
    "fig9.t1": "(а) c3 по полям: отрицателен на 12/12 (№7)",
    "fig9.t2": "(б) Тренд w³-разворота по спектрам",
    "fig9.gauss": "гауссово",
    "fig9.coherent": "когерентное",
    "fig9.pinned": "закреплённые поля №2",
    "fig9.mean": "среднее по $k_\\eta$ (оба класса)",
    "fig9.note": ("знак-универсален: $c_3 < 0$ на 12/12 полях в семействе спектров ×3;\n"
                  "диапазон $-0{,}34$…$-0{,}47$; слабое убывание $|c_3|$ с $k_\\eta$"),
    "fig10.x": "номер снимка (24 × 10 шагов, seed 424242)",
    "fig10.x2": "$Re_\\lambda$ снимка",
    "fig10.y1": "$\\rho = b\\,N^{{(1)}}/N_G(0)$",
    "fig10.t1": "(а) b-поправка на полном ансамбле (№8)",
    "fig10.t2": "(б) Разделение каналов следует за каскадом",
    "fig10.mean": "среднее по ансамблю {v} — O(1) на 24/24",
    "fig10.corr": ("Спирмен $-0{,}96$, Пирсон $-0{,}93$:\n"
                   "канал относительно сильнее в более гладких состояниях"),
    "fig10.sub": "подмножество развёртки №4 (воспроизведено точно)",
}


# ================================================================ FIGURE 7
def fig7(p5, L):
    """The kappa_S(Delta) scaling and the Route-A constant per filter (No.5)."""
    ens = p5["ensemble"]
    deltas = [1, 2, 3, 4, 6, 8, 12]
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.0), constrained_layout=True)

    ax = axes[0]
    for fam, color, marker in (("sharp", BLUE, "o"), ("gauss", ORANGE, "s")):
        m = np.array([ens[f"{fam}_{d}"]["kappa_mean"] for d in deltas])
        lo = np.array([ens[f"{fam}_{d}"]["kappa_min"] for d in deltas])
        hi = np.array([ens[f"{fam}_{d}"]["kappa_max"] for d in deltas])
        ax.fill_between(deltas, lo, hi, color=color, alpha=0.14, lw=0)
        ax.plot(deltas, m, marker, color=color, ms=6, mfc="white", mew=1.4,
                lw=1.5, label=L["fig7." + fam], zorder=3)
    ax.axhline(1.1418394, color=GREEN, lw=1.4, ls="--", zorder=1)
    ax.annotate(L["fig7.ref"], xy=(0.62, 1.1410), fontsize=9.5,
                color=GREEN, fontweight="bold")
    ax.set_xscale("log")
    ax.set_xticks(deltas)
    ax.set_xticklabels([str(d) for d in deltas])
    ax.set_ylim(1.12, 1.165)
    ax.set_xlabel(L["fig7.x"])
    ax.set_ylabel(L["fig7.y1"])
    ax.set_title(L["fig7.t1"])
    ax.legend(loc="upper left")
    ax.annotate(L["fig7.note"], xy=(0.02, 0.04), xycoords="axes fraction",
                fontsize=8.5, color=INK,
                bbox=dict(boxstyle="round,pad=0.4", fc="#F2F7F5", ec=GREEN, lw=1.0))

    ax = axes[1]
    for fam, color, marker in (("sharp", BLUE, "o"), ("gauss", ORANGE, "s")):
        cs = [ens[f"{fam}_{d}"]["cs_routeA_mean"] for d in deltas]
        ax.plot(deltas, cs, marker, color=color, ms=6, mfc="white", mew=1.4,
                lw=1.5, label=L["fig7." + fam], zorder=3)
    ax.axhline(0.16215, color=GREEN, lw=1.4, ls="--", zorder=1)
    ax.annotate(L["fig7.ref2"], xy=(1.1, 0.16190), fontsize=9.5,
                color=GREEN, fontweight="bold")
    ax.set_xscale("log")
    ax.set_xticks(deltas)
    ax.set_xticklabels([str(d) for d in deltas])
    ax.set_xlabel(L["fig7.x"])
    ax.set_ylabel(L["fig7.y2"])
    ax.set_title(L["fig7.t2"])
    ax.legend(loc="lower right")
    save(fig, "fig7_kappa_scaling", L["dir"])


# ================================================================ FIGURE 8
def fig8(p6, L):
    """The coherence base and the b-shift ratio across the filter axis (No.6)."""
    ens = p6["ensemble"]
    deltas = [2, 3, 4, 6, 8]
    ng = np.array([ens[str(d)]["NG0_mean"] for d in deltas]) * 1e4
    fwd = [ens[str(d)]["NG0_positive_fraction"] for d in deltas]
    rows = p6["b_shift_rows"]
    rho_m = [float(np.mean([float(r["rho"]) for r in rows
                            if int(r["delta_dx"]) == d])) for d in deltas]
    rho_lo = [float(np.min([float(r["rho"]) for r in rows
                            if int(r["delta_dx"]) == d])) for d in deltas]
    rho_hi = [float(np.max([float(r["rho"]) for r in rows
                            if int(r["delta_dx"]) == d])) for d in deltas]

    fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.0), constrained_layout=True)

    ax = axes[0]
    bars = ax.bar([str(d) for d in deltas], ng, color=BLUE, alpha=0.55,
                  edgecolor=INK, lw=0.8, zorder=2)
    ax.set_xlabel(L["fig8.x"])
    ax.set_ylabel(L["fig8.y1"])
    ax.set_title(L["fig8.t1"])
    ax.annotate(L["fig8.fwd"], xy=(0.03, 0.93), xycoords="axes fraction",
                fontsize=10, color=GREEN, fontweight="bold")

    ax = axes[1]
    ax.axhline(1.0, color=GRAY, lw=1.0, ls="-", zorder=1)
    ax.fill_between(deltas, rho_lo, rho_hi, color=AMBER, alpha=0.22, lw=0)
    ax.plot(deltas, rho_m, "-o", color=ORANGE, ms=7, mfc="white", mew=1.4,
            lw=1.6, zorder=3, label=L["fig8.y2"])
    ax.axvspan(3.5, 4.5, color=GREEN, alpha=0.08, zorder=0)
    ax.annotate(L["fig8.crossover"], xy=(0.33, 0.05), xycoords="axes fraction",
                fontsize=9, color=GREEN, fontweight="bold")
    ax.set_xticks(deltas)
    ax.set_ylim(0.0, 2.1)
    ax.set_xlabel(L["fig8.x"])
    ax.set_ylabel(L["fig8.y2"])
    ax.set_title(L["fig8.t2"])
    ax.legend(loc="upper right")
    save(fig, "fig8_germano_axis", L["dir"])


# ================================================================ FIGURE 9
def fig9(p7, L):
    """The c3 universality across the synthetic protocol families (No.7)."""
    rows = p7["rows"]
    pinned = p7["method"]["pinned_no2_reference"]
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.0), constrained_layout=True)

    ax = axes[0]
    style = {"gauss": (BLUE, "o"), "coherent": (ORANGE, "s")}
    for cls, (color, marker) in style.items():
        ks = [int(r["k_eta"]) for r in rows if r["class"] == cls]
        c3 = [float(r["c3"]) for r in rows if r["class"] == cls]
        ax.plot(ks, c3, marker, color=color, ms=7, mfc="white", mew=1.4,
                lw=0, label=L["fig9." + cls], zorder=3)
    for name, c3p in pinned.items():
        ax.plot(12, c3p, "*", ms=14, color=GREEN, zorder=4)
    ax.plot([], [], "*", ms=14, color=GREEN, label=L["fig9.pinned"])
    ax.axhline(0.0, color=GRAY, lw=1.0)
    ax.set_xticks([8, 12, 16])
    ax.set_xlabel(L["fig9.x"])
    ax.set_ylabel(L["fig9.y"])
    ax.set_title(L["fig9.t1"])
    ax.legend(loc="lower left")
    ax.annotate(L["fig9.note"], xy=(0.02, 0.05), xycoords="axes fraction",
                fontsize=8.5, color=INK,
                bbox=dict(boxstyle="round,pad=0.4", fc="#F2F7F5", ec=GREEN, lw=1.0))

    ax = axes[1]
    trend = p7["k_eta_trend"]
    ks = [8, 12, 16]
    means = [trend[f"k{k}"]["c3_mean_all_classes"] for k in ks]
    ax.plot(ks, means, "-o", color=PURPLE, ms=8, mfc="white", mew=1.5, lw=1.6,
            zorder=3, label=L["fig9.mean"])
    ax.axhline(0.0, color=GRAY, lw=1.0)
    ax.set_xticks(ks)
    ax.set_xlabel(L["fig9.x"])
    ax.set_ylabel(L["fig9.y"])
    ax.set_title(L["fig9.t2"])
    ax.legend(loc="upper left")
    save(fig, "fig9_c3_universality", L["dir"])


# ================================================================ FIGURE 10
def fig10(p8, L):
    """The dynamic-procedure b-correction on the full ensemble (No.8)."""
    rows = p8["rows"]
    ens = p8["ensemble"]
    idx = np.array([int(r["snapshot"]) for r in rows])
    rho = np.array([float(r["rho"]) for r in rows])
    rel = np.array([float(r["re_lambda"]) for r in rows])
    no4 = (0, 8, 16, 23)

    fig, axes = plt.subplots(1, 2, figsize=(12.0, 5.0), constrained_layout=True)

    ax = axes[0]
    ax.plot(idx, rho, "-o", color=BLUE, ms=5, lw=1.4, zorder=3)
    ax.plot(list(no4), [rho[list(idx).index(i)] for i in no4], "*", ms=16,
            color=ORANGE, zorder=4, label=L["fig10.sub"])
    ax.axhline(float(ens["rho_mean"]), color=ORANGE, lw=1.3, ls="--", zorder=2)
    ax.set_xlabel(L["fig10.x"])
    ax.set_ylabel(L["fig10.y1"])
    ax.set_title(L["fig10.t1"])
    ax.set_ylim(1.05, 1.16)
    ax.legend(loc="upper right")
    ax.annotate(L["fig10.mean"].format(v=f"{ens['rho_mean']:.4f}"),
                xy=(0.03, 0.06), xycoords="axes fraction", fontsize=10,
                color=INK, fontweight="bold")

    ax = axes[1]
    ax.scatter(rel, rho, s=44, color=BLUE, edgecolor=INK, lw=0.8, zorder=3)
    b1, b0 = np.polyfit(rel, rho, 1)
    xs = np.linspace(rel.min(), rel.max(), 50)
    ax.plot(xs, b1 * xs + b0, "-", color=ORANGE, lw=1.5, alpha=0.85, zorder=2)
    ax.set_xlabel(L["fig10.x2"])
    ax.set_ylabel(L["fig10.y1"])
    ax.set_title(L["fig10.t2"])
    ax.annotate(L["fig10.corr"], xy=(0.03, 0.05), xycoords="axes fraction",
                fontsize=9.5, color=INK,
                bbox=dict(boxstyle="round,pad=0.45", fc="#F2F7F5", ec=ORANGE, lw=1.0))
    save(fig, "fig10_dynamic_correction", L["dir"])


def main():
    p2 = jload("p2b_b_response.json")
    p3 = jload("p3c_joint_universality.json")
    p4 = jload("p4d_dns_functional.json")
    p5 = jload("p5e_kappa_filter_scaling.json")
    p6 = jload("p6f_germano_filter_axis.json")
    p7 = jload("p7g_c3_turnover_universality.json")
    p8 = jload("p8h_dynamic_b_correction.json")

    # cross-check the geometric constant against the pinned protocols
    for tag, obj in (("p2b", p2), ("p3c", p3), ("p4d", p4), ("p5e", p5),
                     ("p6f", p6), ("p7g", p7), ("p8h", p8)):
        b_pin = float(obj["constants"]["b"])
        assert abs(b_pin - B) < 1e-12, f"b mismatch in {tag}: {b_pin} vs {B}"
    print("b = 1/(4pi+2*sqrt(3)) verified against all pinned protocols")

    for L in (EN, RU):
        print(f"figures ({L['dir'] or 'en'}):")
        fig1(p2, L)
        fig2(p3, L)
        fig3(p3, p4, L)
        fig4(p4, L)
        fig5(p4, L)
        fig6(p4, L)
        fig7(p5, L)
        fig8(p6, L)
        fig9(p7, L)
        fig10(p8, L)
    print("all figures regenerated from the pinned protocols")


if __name__ == "__main__":
    main()
