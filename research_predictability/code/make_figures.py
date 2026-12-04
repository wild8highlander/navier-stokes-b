#!/usr/bin/env python3
"""Generate all figures (PNG + SVG) and GIF animations for the
predictability project.  Two label sets: EN (assets/) and RU (assets/ru/).

Uses the measured numbers from the module's own DNS (re-run quickly at
N=32, T=2.0) and the synthetic archive.  Deterministic seeds everywhere.
"""
import json
import math
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "code"))
import p6_predictability as p6                                    # noqa: E402

ASSETS = os.path.join(HERE, "assets")
ASSETS_RU = os.path.join(HERE, "assets", "ru")
os.makedirs(ASSETS, exist_ok=True)
os.makedirs(ASSETS_RU, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "figure.dpi": 150,
    "svg.fonttype": "none",
})

C1, C2, C3, C4 = "#B3541E", "#2A6F97", "#5F7A3D", "#8A4F7D"   # muted palette

LBL = {
 "en": {
  "err_title": "Twin-DNS error energy (Taylor-Green, N=32, Re=100)",
  "err_y": "Relative error energy  E_err / E_tot", "err_x": "time t",
  "err_seed": "seed 1e-7 rel.", "err_seedbig": "seed 1e-4 rel.",
  "err_phase1": "viscous decay of the seed", "err_phase2": "vortex-sheet instability\n(Finite-Time Lyapunov)",
  "gamma_title": "Eddy-turnover rates and the viscous barrier",
  "gamma_y": "rate, 1/t", "gamma_x": "wavenumber k (rounded shells)",
  "gamma_meas": "gamma(k) measured, t=0.5", "gamma_nu": "nu*k^2 (viscous damping)",
  "gamma_kstar": "barrier k* = 4",
  "hor_title": "Leith-Kraichnan predictability horizons",
  "hor_y": "horizon t_h(k0), s", "hor_x": "target scale 1/k0, m",
  "hor_b": {1.0: "b=1 (Pao)", 1.25: "b=1.25", 1.5: "b=1.5", 2.0: "b=2"},
  "rel_title": "Reliability diagram (D >= 1 cm, archive 256 cases)",
  "rel_y": "observed frequency o_k", "rel_x": "forecast probability f_k",
  "rel_cal": "calibrated (alpha=1)", "rel_under": "under-dispersive (alpha=0.5)",
  "tal_title": "Talagrand rank histograms",
  "tal_y": "cases per rank", "tal_x": "rank of truth among 32 members",
  "tal_cal": "calibrated", "tal_under": "under-dispersive",
  "roc_title": "ROC and the value of the forecast",
  "roc_y": "hit rate H", "roc_x": "false-alarm rate F",
  "val_y": "relative value V", "val_x": "decision threshold on p-hat",
  "val_curve": "V(t), Richardson frame", "val_pstar": "p* = C/(eL)",
  "cost_title": "Cost-loss decision plane (C=1, L=40, e=0.8704)",
  "cost_y": "expected expense per event", "cost_x": "event probability p",
  "cost_fire": "fire: C+(1-e)pL", "cost_hold": "hold: pL",
  "cost_pstar": "p* = 0.0287",
  "season_title": "Operational season: cumulative expenses (120 days)",
  "season_y": "cumulative cost", "season_x": "day",
  "season_with": "with forecast + decisions", "season_without": "without forecast",
  "season_event": "hail event",
 },
 "ru": {
  "err_title": "Двойной DNS: энергия ошибки (Тейлор–Грин, N=32, Re=100)",
  "err_y": "Относительная энергия ошибки  E_err / E_tot", "err_x": "время t",
  "err_seed": "затравка 1e-7 отн.", "err_seedbig": "затравка 1e-4 отн.",
  "err_phase1": "вязкое затухание затравки", "err_phase2": "неустойчивость вихревого листа\n(конечно-временной Ляпунов)",
  "gamma_title": "Скорости оборота и вязкий барьер",
  "gamma_y": "скорость, 1/t", "gamma_x": "волновое число k (округлённые оболочки)",
  "gamma_meas": "gamma(k) измеренная, t=0.5", "gamma_nu": "nu*k^2 (вязкое демпфирование)",
  "gamma_kstar": "барьер k* = 4",
  "hor_title": "Горизонты предсказуемости Лейта–Крайчнана",
  "hor_y": "горизонт t_h(k0), с", "hor_x": "целевой масштаб 1/k0, м",
  "hor_b": {1.0: "b=1 (Пао)", 1.25: "b=1.25", 1.5: "b=1.5", 2.0: "b=2"},
  "rel_title": "Диаграмма достоверности (D >= 1 см, архив 256 случаев)",
  "rel_y": "наблюдаемая частота o_k", "rel_x": "прогнозная вероятность f_k",
  "rel_cal": "калиброванный (alpha=1)", "rel_under": "недодисперсный (alpha=0.5)",
  "tal_title": "Ранговые гистограммы Талагранда",
  "tal_y": "случаев на ранг", "tal_x": "ранг истины среди 32 членов",
  "tal_cal": "калиброванный", "tal_under": "недодисперсный",
  "roc_title": "ROC и ценность прогноза",
  "roc_y": "доля попаданий H", "roc_x": "доля ложных тревог F",
  "val_y": "относительная ценность V", "val_x": "порог решения по p-оценке",
  "val_curve": "V(t), фрейм Ричардсона", "val_pstar": "p* = C/(eL)",
  "cost_title": "Плоскость решений cost-loss (C=1, L=40, e=0.8704)",
  "cost_y": "ожидаемые затраты на событие", "cost_x": "вероятность события p",
  "cost_fire": "пуск: C+(1-e)pL", "cost_hold": "выжидание: pL",
  "cost_pstar": "p* = 0.0287",
  "season_title": "Операционный сезон: накопленные затраты (120 дней)",
  "season_y": "накопленные затраты", "season_x": "день",
  "season_with": "с прогнозом и решениями", "season_without": "без прогноза",
  "season_event": "градовое событие",
 },
}


def save(fig, name, out_dir):
    fig.savefig(os.path.join(out_dir, name + ".png"), bbox_inches="tight")
    fig.savefig(os.path.join(out_dir, name + ".svg"), bbox_inches="tight")
    plt.close(fig)


def fig_error_growth(dns, dns_big, L, out):
    s = dns["series"]
    t = [p["t"] for p in s]
    rel = [p["E_err"] / 0.125 for p in s]
    sb = dns_big["series"]
    tb = [p["t"] for p in sb]
    relb = [p["E_err"] / 0.125 for p in sb]
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    ax.semilogy(t, rel, color=C2, lw=1.8, label=L["err_seed"])
    ax.semilogy(tb, relb, color=C1, lw=1.2, alpha=0.75, label=L["err_seedbig"])
    ax.axvspan(0.0, 0.4, color="#DDDDDD", alpha=0.5)
    ax.annotate(L["err_phase1"], (0.02, 2e-16), fontsize=9, color="#555555")
    lam = dns["lambda_T"]
    t2 = math.log(2) / lam
    ax.annotate(f"{L['err_phase2']}\nlambda_1 = {lam:.2f},  t2 = {t2:.3f}",
                (0.62, 3e-13), fontsize=9, color="#333333")
    ax.set_xlabel(L["err_x"]); ax.set_ylabel(L["err_y"])
    ax.set_title(L["err_title"], fontsize=11)
    ax.legend(frameon=False, loc="upper left")
    save(fig, "fig1_error_growth", out)


def fig_gamma_barrier(dns, L, out):
    g = {int(k): v for k, v in dns["gamma_k"].items() if 1 <= int(k) <= 17}
    ks = sorted(g)
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    ax.plot(ks, [g[k] for k in ks], "o-", color=C2, lw=1.6, ms=4.5,
            label=L["gamma_meas"])
    ax.plot(ks, [0.01 * k * k for k in ks], "--", color=C1, lw=1.6,
            label=L["gamma_nu"])
    ax.axvline(4, color=C3, ls=":", lw=1.6)
    ax.text(4.15, 0.75, L["gamma_kstar"], color=C3, fontsize=10)
    ax.set_yscale("log")
    ax.set_xlabel(L["gamma_x"]); ax.set_ylabel(L["gamma_y"])
    ax.set_title(L["gamma_title"], fontsize=11)
    ax.legend(frameon=False)
    save(fig, "fig2_gamma_barrier", out)


def fig_horizons(L, out):
    eps, nu = p6.Rost.ATMOS["eps_bl"], p6.Rost.ATMOS["nu_air"]
    # scale sweep for the b-family (numeric horizons, atmosphere eps)
    scales_km = [1, 2, 5, 10, 20, 50, 100]
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    colors = {1.0: C1, 1.25: C2, 1.5: C3, 2.0: C4}
    for b in (1.0, 1.25, 1.5, 2.0):
        vals = []
        for Lkm in scales_km:
            k0 = 2 * math.pi / (Lkm * 1000.0)
            h = p6.Rost.horizon_numeric(max(k0, 1e-6), eps, nu, b=b)
            vals.append(h["t_h_s"] / 3600.0)
        ax.plot(scales_km, vals, "o-", ms=4, lw=1.6, color=colors[b],
                label=L["hor_b"][b])
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel(L["hor_x"]); ax.set_ylabel(L["hor_y"])
    ax.set_title(L["hor_title"] + f"  (eps = {eps:.0e} m2/s3)", fontsize=11)
    ax.legend(frameon=False)
    save(fig, "fig3_horizons", out)


def fig_reliability_talagrand(arc_cal, arc_under, L, out):
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.2))
    ax = axes[0]
    ax.plot([0, 1], [0, 1], ":", color="#888888", lw=1.2)
    for arc, c, lab in ((arc_cal, C2, L["rel_cal"]), (arc_under, C1, L["rel_under"])):
        rc = p6.Mera.reliability_curve(
            [(x["p_hat"], x["event"]) for x in arc["cases"]])
        ax.plot([p["f_k"] for p in rc], [p["o_k"] for p in rc], "o-",
                color=c, lw=1.5, ms=4.5, label=lab)
    ax.set_xlabel(L["rel_x"]); ax.set_ylabel(L["rel_y"])
    ax.set_title(L["rel_title"], fontsize=10.5)
    ax.legend(frameon=False, loc="upper left")
    ax = axes[1]
    ranks = list(range(33))
    w = 0.4
    ax.bar([r - w / 2 for r in ranks], [v / 256 for v in arc_cal["rank_hist"]],
           width=w, color=C2, label=L["tal_cal"])
    ax.bar([r + w / 2 for r in ranks], [v / 256 for v in arc_under["rank_hist"]],
           width=w, color=C1, alpha=0.85, label=L["tal_under"])
    ax.axhline(1 / 33, color="#888888", ls=":", lw=1.2)
    ax.set_xlabel(L["tal_x"]); ax.set_ylabel(L["tal_y"])
    ax.set_title(L["tal_title"], fontsize=10.5)
    ax.legend(frameon=False)
    save(fig, "fig4_reliability_talagrand", out)


def fig_roc_value(arc_cal, L, out):
    pairs = [(c["p_hat"], c["event"]) for c in arc_cal["cases"]]
    roc = p6.Mera.roc_auc(pairs)
    vr = p6.Antigrad.value_roc_curve(pairs)
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.2))
    ax = axes[0]
    pts = roc["points"]
    ax.plot([p["pofd"] for p in pts], [p["pod"] for p in pts], "-",
            color=C2, lw=1.8)
    ax.plot([0, 1], [0, 1], ":", color="#888888", lw=1.2)
    ax.text(0.62, 0.18, f"AUC = {roc['auc']:.3f}", fontsize=10, color=C2)
    ax.set_xlabel(L["roc_x"]); ax.set_ylabel(L["roc_y"])
    ax.set_title(L["roc_title"], fontsize=10.5)
    ax = axes[1]
    th = [p["threshold"] for p in vr["curve"]]
    vs = [p["V"] for p in vr["curve"]]
    ax.plot(th, vs, "-", color=C3, lw=1.8, label=L["val_curve"])
    ps = vr["p_star"]
    ax.axvline(ps, color=C1, ls=":", lw=1.5)
    ax.text(ps * 1.1, vr["best_V"] * 0.55, L["val_pstar"] + f" = {ps:.3f}",
            color=C1, fontsize=9.5)
    ax.set_xscale("log")
    ax.set_xlabel(L["val_x"]); ax.set_ylabel(L["val_y"])
    ax.set_title(L["roc_title"].split("(")[0] + " - V(t)", fontsize=10.5)
    ax.legend(frameon=False, loc="upper left")
    save(fig, "fig5_roc_value", out)


def fig_cost_loss(L, out):
    e = p6.Antigrad.e_loss()
    C, Lv = p6.Antigrad.C_COST, p6.Antigrad.L_LOSS
    ps_grid = [i / 200 for i in range(201)]
    ef = [C + (1 - e) * p * Lv for p in ps_grid]
    eh = [p * Lv for p in ps_grid]
    fig, ax = plt.subplots(figsize=(6.6, 4.2))
    ax.plot(ps_grid, ef, color=C1, lw=1.8, label=L["cost_fire"])
    ax.plot(ps_grid, eh, color=C2, lw=1.8, label=L["cost_hold"])
    pstar = p6.Antigrad.p_star()
    ax.axvline(pstar, color=C3, ls=":", lw=1.6)
    ax.text(pstar * 1.15, 38, L["cost_pstar"], color=C3, fontsize=10)
    ax.fill_between(ps_grid, ef, eh, where=[f < h for f, h in zip(ef, eh)],
                    color=C1, alpha=0.12)
    ax.fill_between(ps_grid, ef, eh, where=[f >= h for f, h in zip(ef, eh)],
                    color=C2, alpha=0.12)
    ax.set_xlabel(L["cost_x"]); ax.set_ylabel(L["cost_y"])
    ax.set_title(L["cost_title"], fontsize=11)
    ax.legend(frameon=False)
    save(fig, "fig6_cost_loss", out)


def fig_season(L, out):
    s = p6.Antigrad.season()
    log = s["log"]
    days = [r["day"] for r in log]
    with_f, without = [], []
    cw = cwo = 0.0
    e = s["e_loss"]; C, Lv = p6.Antigrad.C_COST, p6.Antigrad.L_LOSS
    ev_days, ev_wo = [], []
    for r in log:
        if r["event"]:
            cw += C + (1 - e) * Lv if r["fired"] else Lv
            cwo += Lv
            ev_days.append(r["day"]); ev_wo.append(cwo)
        else:
            cw += C if r["fired"] else 0.0
        with_f.append(cw); without.append(cwo)
    fig, ax = plt.subplots(figsize=(6.8, 4.2))
    ax.plot(days, without, color=C1, lw=1.8, label=L["season_without"])
    ax.plot(days, with_f, color=C2, lw=1.8, label=L["season_with"])
    ax.scatter(ev_days, ev_wo, marker="v", color="#B02E2E", zorder=5, s=42,
               label=L["season_event"])
    ax.annotate(f"V_season = {s['value_season']:.2f}", (0.42, 0.16),
                xycoords="axes fraction", fontsize=11, color="#333333",
                bbox=dict(boxstyle="round,pad=0.35", fc="#F4F1EC", ec="#CCCCCC"))
    ax.set_xlabel(L["season_x"]); ax.set_ylabel(L["season_y"])
    ax.set_title(L["season_title"], fontsize=11)
    ax.legend(frameon=False, loc="center right")
    save(fig, "fig7_season", out)
    return s


def gif_error_growth(dns, L, out_dir=None, name="anim_error_growth"):
    s = dns["series"]
    t = [p["t"] for p in s]
    rel = [max(p["E_err"] / 0.125, 1e-20) for p in s]
    frames = []
    n_frames = 24
    idx = [int(round(i * (len(t) - 1) / (n_frames - 1))) for i in range(n_frames)]
    lam = dns["lambda_T"]
    for k in idx:
        fig, ax = plt.subplots(figsize=(6.4, 4.0))
        ax.semilogy(t[:k + 1], rel[:k + 1], color=C2, lw=2)
        ax.set_xlim(0, 2.05)
        ax.set_ylim(1e-18, 3e-9)
        ax.set_xlabel(L["err_x"]); ax.set_ylabel(L["err_y"])
        ax.set_title(L["err_title"], fontsize=10.5)
        lam_now = (math.log(rel[k] / rel[0]) / t[k] / 2
                   if rel[k] > 0 and t[k] > 0 else 0.0)
        ax.text(0.03, 0.08, f"t = {t[k]:.2f}   lambda_now = {lam_now:.2f}",
                transform=ax.transAxes, fontsize=10,
                bbox=dict(boxstyle="round,pad=0.3", fc="#F4F1EC", ec="#CCCCCC"))
        fig.canvas.draw()
        img = Image.frombytes("RGBA", fig.canvas.get_width_height(),
                              fig.canvas.buffer_rgba()).convert("RGB")
        frames.append(img)
        plt.close(fig)
    frames[0].save(os.path.join(out_dir or ASSETS, name + ".gif"), save_all=True,
                   append_images=frames[1:], duration=220, loop=0)


def gif_season(L, out_dir=None, name="anim_season"):
    s = p6.Antigrad.season()
    log = s["log"]
    e = s["e_loss"]; C, Lv = p6.Antigrad.C_COST, p6.Antigrad.L_LOSS
    frames = []
    steps = list(range(0, len(log) + 1, 4))
    if steps[-1] != len(log):
        steps.append(len(log))
    for nshow in steps:
        sub = log[:nshow]
        cw = cwo = 0.0
        xs, yw, ywo = [], [], []
        ev_x, ev_y = [], []
        for r in sub:
            if r["event"]:
                cw += C + (1 - e) * Lv if r["fired"] else Lv
                cwo += Lv
                ev_x.append(r["day"]); ev_y.append(cwo)
            else:
                cw += C if r["fired"] else 0.0
            xs.append(r["day"]); yw.append(cw); ywo.append(cwo)
        fig, ax = plt.subplots(figsize=(6.4, 4.0))
        ax.plot(xs, ywo, color=C1, lw=2, label=L["season_without"])
        ax.plot(xs, yw, color=C2, lw=2, label=L["season_with"])
        ax.scatter(ev_x, ev_y, marker="v", color="#B02E2E", zorder=5, s=40)
        ax.set_xlim(0, 120); ax.set_ylim(0, 210)
        ax.set_xlabel(L["season_x"]); ax.set_ylabel(L["season_y"])
        ax.set_title(L["season_title"], fontsize=10.5)
        ax.legend(frameon=False, loc="upper left")
        ax.text(0.03, 0.08, f"day {min(nshow, 120)}/120",
                transform=ax.transAxes, fontsize=10,
                bbox=dict(boxstyle="round,pad=0.3", fc="#F4F1EC", ec="#CCCCCC"))
        fig.canvas.draw()
        img = Image.frombytes("RGBA", fig.canvas.get_width_height(),
                              fig.canvas.buffer_rgba()).convert("RGB")
        frames.append(img)
        plt.close(fig)
    frames[0].save(os.path.join(out_dir or ASSETS, name + ".gif"), save_all=True,
                   append_images=frames[1:], duration=260, loop=0)


def main():
    dns = p6.Rost.dns_twin(N=32, t_end=2.0, seed_rel=1e-7)
    dns_big = p6.Rost.dns_twin(N=32, t_end=2.0, seed_rel=1e-4)
    arc_cal = p6.Mera.synthetic_archive(n_cases=256, n_members=32, alpha=1.0)
    arc_under = p6.Mera.synthetic_archive(n_cases=256, n_members=32, alpha=0.5)
    for lang, out_dir, L in (("en", ASSETS, LBL["en"]), ("ru", ASSETS_RU, LBL["ru"])):
        fig_error_growth(dns, dns_big, L, out_dir)
        fig_gamma_barrier(dns, L, out_dir)
        fig_horizons(L, out_dir)
        fig_reliability_talagrand(arc_cal, arc_under, L, out_dir)
        fig_roc_value(arc_cal, L, out_dir)
        fig_cost_loss(L, out_dir)
        fig_season(L, out_dir)
    gif_error_growth(dns, LBL["en"], ASSETS)
    gif_season(LBL["en"], ASSETS)
    gif_error_growth(dns, LBL["ru"], ASSETS_RU)
    gif_season(LBL["ru"], ASSETS_RU)
    # summary for the docs
    out = {
        "dns": {"lambda_T": dns["lambda_T"], "lambda_T_big": dns_big["lambda_T"],
                "t_double": dns["t_double"], "k_star": dns["k_star"],
                "gamma2": dns["gamma_k"][2], "horizon2": dns["horizon_measured"],
                "eps_t05": dns["eps_t05"], "u_rms": dns["u_rms_t0"],
                "series": dns["series"]},
        "archive": {"auc": p6.Mera.roc_auc([(c["p_hat"], c["event"]) for c in arc_cal["cases"]])["auc"],
                    "chi2_cal": p6.Mera.chi2_uniform(arc_cal["rank_hist"]),
                    "chi2_under": p6.Mera.chi2_uniform(arc_under["rank_hist"]),
                    "ss_cal": p6.Mera.spread_skill(arc_cal),
                    "ss_under": p6.Mera.spread_skill(arc_under),
                    "rank_hist_cal": arc_cal["rank_hist"],
                    "rank_hist_under": arc_under["rank_hist"],
                    "reliability_cal": p6.Mera.reliability_curve([(c["p_hat"], c["event"]) for c in arc_cal["cases"]]),
                    "reliability_under": p6.Mera.reliability_curve([(c["p_hat"], c["event"]) for c in arc_under["cases"]])},
        "season": p6.Antigrad.season(),
        "value_roc": p6.Antigrad.value_roc_curve([(c["p_hat"], c["event"]) for c in arc_cal["cases"]])["curve"],
    }
    with open(os.path.join(HERE, "figure_data.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print("figures done:", sorted(os.listdir(ASSETS)))


if __name__ == "__main__":
    main()
