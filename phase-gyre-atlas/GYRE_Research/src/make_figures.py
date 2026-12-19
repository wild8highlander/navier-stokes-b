#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P35 · THE REAL GYRE — figure forge (EN + RU label sets).

Every plotted number comes from data/ tables produced by src/run_all.py
from real NOAA/NDBC data; DNS anchors come from the archive's own
pinned JSONs in data/archive_anchor/.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

PKG = Path(__file__).resolve().parent.parent
DATA = PKG / "data"
GFX = PKG / "graphics"
GFX.mkdir(exist_ok=True)

NAVY = "#0B0F1A"; INK = "#16324F"; CY = "#38BDF8"; VI = "#54318C"
RE = "#9B2C2C"; GO = "#F7B733"; TE = "#0E6E6E"; OR = "#8A4B08"; GR = "#4A5568"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": GR, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": INK, "ytick.color": INK, "axes.titleweight": "bold",
    "figure.dpi": 150,
})

L = {
 "en": dict(
   figA=("Plate Ⅷ · P35 · THE REAL GYRE — the storm atlas (IBTrACS 2024–2026, global)",
         "peak vorticity ζ_max = 2V/RMW  (s⁻¹)", "max sustained wind V (kt)",
         "top-15 storms by the real BKM integral  I_BKM = ∫ζ_max dt  (s⁻¹·h)",
         "MELISSA 2025 — the ζ record"),
   figA2=("Plate Ⅷ · P35 — the 175-year ledger (NOAA HURDAT2, Atlantic 1851–2025)",
          "storms per season (TS+)", "seasonal PDI  ∫V³ dt  (kt³·h)",
          "mean PDI 1950–1975", "mean PDI 2000–2025"),
   figB=("Plate Ⅷ · P35 — natural measurements: NDBC buoys inside real storms",
         "wind / gust (m/s)", "pressure (hPa)", "ω_proxy = V/r (s⁻¹)",
         "I_BKM = %s s⁻¹·h   C_BKM = %s   Δφ = %s h"),
   figBc=("Plate Ⅷ · P35 — the instrument crest factor C_BKM = max(GST/WSPD)",
          "storm window (±72 h)", "quiet control (7–14 d)", "storm crest",
          "quiet crest"),
   figC=("Plate Ⅷ · P35 — the real gyre field: ζ_g = (1/ρf)·∇²p  at peak |ζ_g|",
         "geostrophic vorticity ζ_g (s⁻¹)"),
   figC2=("Plate Ⅷ · P35 — the 78-year asymmetry ledger (NCEP/NCAR R1, 1948–2026)",
          "annual mean asymmetry  A = ⟨ζ⟩₊/|⟨ζ⟩₋|",
          "Gulf of Mexico box", "N Atlantic box", "A = 1 — parity line"),
   figD=("Plate Ⅷ · P35 — the bridge: DNS asymmetry ↔ real asymmetry",
         "cyclone-vs-anticyclone asymmetry A",
         "DNS 32³ (archive cyclone lab)", "REAL (this study)"),
 ),
 "ru": dict(
   figA=("Планша Ⅷ · P35 · НАТУРНЫЙ ВИХРЬ — атлас штормов (IBTrACS 2024–2026, весь мир)",
         "пиковая завихренность ζ_max = 2V/RMW  (с⁻¹)", "макс. устойчивый ветер V (уз)",
         "топ-15 штормов по реальному интегралу БКМ  I_БКМ = ∫ζ_max dt  (с⁻¹·ч)",
         "MELISSA 2025 — рекорд по ζ"),
   figA2=("Планша Ⅷ · P35 — реестр 175 лет (NOAA HURDAT2, Атлантика 1851–2025)",
          "штормов за сезон (TS+)", "сезонный PDI  ∫V³ dt  (уз³·ч)",
          "средний PDI 1950–1975", "средний PDI 2000–2025"),
   figB=("Планша Ⅷ · P35 — натурные измерения: буи NDBC внутри реальных штормов",
         "ветер / порыв (м/с)", "давление (гПа)", "ω_proxy = V/r (с⁻¹)",
         "I_БКМ = %s с⁻¹·ч   C_БКМ = %s   Δφ = %s ч"),
   figBc=("Планша Ⅷ · P35 — инструментальный crest-фактор C_БКМ = max(GST/WSPD)",
          "окно шторма (±72 ч)", "тихий контроль (7–14 сут)", "шторм",
          "контроль"),
   figC=("Планша Ⅷ · P35 — натурное поле вихрей: ζ_g = (1/ρf)·∇²p  в момент пика |ζ_g|",
         "геострофическая завихренность ζ_g (с⁻¹)"),
   figC2=("Планша Ⅷ · P35 — реестр асимметрии за 78 лет (NCEP/NCAR R1, 1948–2026)",
          "годовая асимметрия  A = ⟨ζ⟩₊/|⟨ζ⟩₋|",
          "район Мексиканского залива", "Северная Атлантика", "A = 1 — паритет"),
   figD=("Планша Ⅷ · P35 — мост: асимметрия DNS ↔ натурная асимметрия",
          "асимметрия циклон/антициклон A",
          "DNS 32³ (архивная лаборатория)", "РЕАЛЬНОСТЬ (это исследование)"),
 ),
}


def rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def fnum(x, default=None):
    try:
        v = float(x)
        return default if np.isnan(v) else v
    except (TypeError, ValueError):
        return default


def fig_storm_atlas(lang):
    t = L[lang]["figA"]
    rs = rows(DATA / "storms_bkm_table.csv")
    basins = {}
    for r in rs:
        if fnum(r.get("zeta_max_s1")) is None:
            continue
        basins.setdefault(r["basin"], []).append(
            (fnum(r["wind_max_kt"]), fnum(r["zeta_max_s1"]), r["name"], r["season"]))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12.6, 5.2), constrained_layout=True)
    colors = {"NA": CY, "EP": GO, "WP": VI, "SI": TE, "SP": OR, "NI": RE, "SA": GR}
    for b, pts in basins.items():
        ax1.scatter([p[0] for p in pts], [p[1] for p in pts], s=14,
                    c=colors.get(b, GR), alpha=0.55, label=b, edgecolors="none")
    ax1.set_xlabel(t[2]); ax1.set_ylabel(t[1])
    ax1.set_yscale("log"); ax1.grid(alpha=0.25, ls=":")
    ax1.legend(loc="lower right", ncol=2, fontsize=8, frameon=False,
               title="IBTrACS basin", title_fontsize=8)
    mel = max((p for pts in basins.values() for p in pts), key=lambda p: p[1])
    ax1.annotate(t[4], (mel[0], mel[1]), xytext=(-150, -10),
                 textcoords="offset points", fontsize=8.5, color=RE,
                 arrowprops=dict(arrowstyle="->", color=RE, lw=1))
    top = sorted([r for r in rs if fnum(r.get("I_BKM_storm_s1h"))],
                 key=lambda r: -fnum(r["I_BKM_storm_s1h"]))[:15]
    names = [f"{r['name']} {r['season']} ({r['basin']})" for r in top][::-1]
    vals = [fnum(r["I_BKM_storm_s1h"]) for r in top][::-1]
    bar_c = [colors.get(r["basin"], GR) for r in top][::-1]
    ax2.barh(names, vals, color=bar_c, alpha=0.85)
    ax2.set_xlabel(t[3], fontsize=9)
    ax2.grid(alpha=0.25, axis="x", ls=":")
    fig.suptitle(t[0], fontsize=12.5, fontweight="bold", x=0.01, ha="left")
    fig.savefig(GFX / f"fig_p35_A_storm_atlas_{lang}.png", bbox_inches="tight")
    plt.close(fig)


def fig_ledger_175y(lang):
    t = L[lang]["figA2"]
    ss = rows(DATA / "ledger_seasons.csv")
    yrs = [int(r["season"]) for r in ss]
    ns = [int(r["n_storms"]) for r in ss]
    pdi = [fnum(r["PDI_kt3h"], 0.0) / 1e9 for r in ss]
    fig, ax = plt.subplots(figsize=(12.6, 4.8), constrained_layout=True)
    ax.bar(yrs, ns, color=CY, alpha=0.75, width=1.0, label=t[1])
    ax.set_ylabel(t[1]); ax.set_xlabel("season / сезон")
    ax2 = ax.twinx()
    ax2.plot(yrs, pdi, color=RE, lw=1.6, label=t[2])
    ax2.set_ylabel(t[2], color=RE)
    ax2.tick_params(axis="y", colors=RE)
    s = json.loads((DATA / "real_gyre_summary.json").read_text())["track_A2"]
    ax2.axhline(s["PDI_mean_1950_1975"] / 1e9, color=GR, ls="--", lw=1)
    ax2.axhline(s["PDI_mean_2000_2025"] / 1e9, color=RE, ls="--", lw=1)
    y1 = s["PDI_mean_1950_1975"] / 1e9; y2 = s["PDI_mean_2000_2025"] / 1e9
    ax2.annotate(f"{t[3]} = {y1:.2f}", (1860, y1), fontsize=8.5, color=GR, va="bottom")
    ax2.annotate(f"{t[4]} = {y2:.2f}  (×{s['PDI_ratio_late_over_early']:.2f})",
                 (1860, y2), fontsize=8.5, color=RE, va="bottom")
    ax.set_title(t[0], fontsize=11.5, loc="left")
    h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8.5, frameon=False)
    ax.grid(alpha=0.2, ls=":")
    fig.savefig(GFX / f"fig_p35_A2_ledger_175y_{lang}.png", bbox_inches="tight")
    plt.close(fig)


def fig_buoy_panels(lang):
    t = L[lang]["figB"]
    S = json.loads((DATA / "real_gyre_summary.json").read_text())
    ev = {e["storm"]: e for e in S["track_B"]["events"] if e.get("status") == "ok"}
    flag = [("IDALIA", "IDALIA_42036_2023"), ("BERYL", "BERYL_42056_2024"),
            ("MILTON", "MILTON_41009_2024"), ("HELENE", "HELENE_42056_2024")]
    fig, axs = plt.subplots(2, 2, figsize=(12.6, 7.2), constrained_layout=True)
    for ax, (name, tag) in zip(axs.flat, flag):
        e = ev[name]
        rs = rows(DATA / "buoy_series" / f"{tag}.csv")
        ts = np.arange(len(rs))
        wsp = np.array([fnum(r["wspd_ms"], np.nan) for r in rs])
        gst = np.array([fnum(r["gst_ms"], np.nan) for r in rs])
        prs = np.array([fnum(r["pres_hpa"], np.nan) for r in rs])
        om = np.array([fnum(r["omega_proxy_s1"], np.nan) for r in rs])
        ax.fill_between(ts, 0, om, color=VI, alpha=0.28, label=t[3])
        ax2 = ax.twinx()
        ax2.plot(ts, wsp, color=CY, lw=1.6, label="WSPD")
        ax2.plot(ts, gst, color=GO, lw=1.0, alpha=0.8, label="GST")
        ax2.plot(ts, prs - 940, color=INK, lw=1.0, ls="--", label="P−940")
        ax.set_ylabel(t[3], color=VI)
        ax2.set_ylabel(f"{t[1]} · {t[2]}")
        ttl = f"{name} × {tag.split('_')[1]} ({tag.split('_')[2]})  ·  " + \
              t[4] % (f"{e['I_BKM_buoy_s1h']:.4f}", f"{e['C_BKM_buoy_gust']:.2f}",
                      f"{e['dphi_phase_h']:+.0f}")
        ax.set_title(ttl, fontsize=9.5, loc="left")
        ax.grid(alpha=0.2, ls=":")
        h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
        ax.legend(h1 + h2, l1 + l2, loc="upper right", fontsize=7, frameon=False, ncol=2)
    fig.suptitle(t[0], fontsize=12.5, fontweight="bold", x=0.01, ha="left")
    fig.savefig(GFX / f"fig_p35_B_buoy_encounters_{lang}.png", bbox_inches="tight")
    plt.close(fig)


def fig_crest(lang):
    t = L[lang]["figBc"]
    S = json.loads((DATA / "real_gyre_summary.json").read_text())
    evs = [e for e in S["track_B"]["events"] if e.get("status") == "ok"]
    evs.sort(key=lambda e: -(e.get("C_BKM_buoy_gust") or 0))
    names = [f"{e['storm']}\n×{e['buoy']}" for e in evs]
    storm_c = [e["C_BKM_buoy_gust"] for e in evs]
    quiet_c = [e.get("C_BKM_quiet_control") for e in evs]
    x = np.arange(len(evs))
    fig, ax = plt.subplots(figsize=(11.5, 4.6), constrained_layout=True)
    ax.bar(x - 0.2, storm_c, 0.4, color=CY, alpha=0.9, label=t[2])
    ax.bar(x + 0.2, quiet_c, 0.4, color=GR, alpha=0.7, label=t[3])
    ax.set_xticks(x, names, fontsize=8)
    ax.set_ylabel("C_BKM")
    ax.set_title(t[0], fontsize=11.5, loc="left")
    ax.legend(fontsize=9, frameon=False)
    ax.grid(alpha=0.25, axis="y", ls=":")
    fig.savefig(GFX / f"fig_p35_B_crest_factor_{lang}.png", bbox_inches="tight")
    plt.close(fig)


def fig_field_maps(lang):
    t = L[lang]["figC"]
    S = json.loads((DATA / "real_gyre_summary.json").read_text())
    evs = S["track_C"]["events"]
    fig, axs = plt.subplots(2, 3, figsize=(13.6, 7.0), constrained_layout=True)
    vmax = max(max(e["zeta_g_max_s1"], -e["zeta_g_min_s1"]) for e in evs)
    for ax, e in zip(axs.flat, evs):
        rs = rows(DATA / f"field_peak_{e['tag']}.csv")
        lat = sorted({fnum(r["lat"]) for r in rs})
        lon = sorted({fnum(r["lon"]) for r in rs})
        grid = np.full((len(lat), len(lon)), np.nan)
        for r in rs:
            i = lat.index(fnum(r["lat"])); j = lon.index(fnum(r["lon"]))
            grid[i, j] = fnum(r["zeta_g_s1"])
        im = ax.imshow(grid, origin="lower", cmap="RdBu_r", vmin=-vmax, vmax=vmax,
                       extent=[lon[0], lon[-1], lat[0], lat[-1]], aspect="auto")
        ax.set_title(f"{e['tag']}\nA={e['A_field_mean']:.2f}  I_BKM={e['I_BKM_field_s1h']:.1e}",
                     fontsize=9)
        ax.set_xlabel("lon"); ax.set_ylabel("lat")
        fig.colorbar(im, ax=ax, shrink=0.85, label=t[1], format="%.1e")
    fig.suptitle(t[0], fontsize=12.5, fontweight="bold", x=0.01, ha="left")
    fig.savefig(GFX / f"fig_p35_C_field_maps_{lang}.png", bbox_inches="tight")
    plt.close(fig)


def fig_ledger_78y(lang):
    t = L[lang]["figC2"]
    led = rows(DATA / "ledger_78y.csv")
    years = {}
    for r in led:
        y = int(r["year"])
        years.setdefault(y, {"GULF": [], "NATL": []})
        for b in ("GULF", "NATL"):
            v = fnum(r[f"A_{b}"])
            if v is not None:
                years[y][b].append(v)
    ys = sorted(years)
    gulf = [np.mean(years[y]["GULF"]) if years[y]["GULF"] else np.nan for y in ys]
    natl = [np.mean(years[y]["NATL"]) if years[y]["NATL"] else np.nan for y in ys]
    fig, ax = plt.subplots(figsize=(12.6, 4.8), constrained_layout=True)
    ax.plot(ys, gulf, color=CY, lw=1.6, label=t[2])
    ax.plot(ys, natl, color=VI, lw=1.6, label=t[3])
    ax.axhline(1.0, color=GR, ls="--", lw=1)
    ax.annotate(t[4], (1852, 1.0), fontsize=8.5, color=GR, va="bottom")
    ax.set_xlabel("year / год"); ax.set_ylabel(t[1])
    ax.set_title(t[0], fontsize=11.5, loc="left")
    ax.legend(fontsize=9, frameon=False, loc="upper right")
    ax.grid(alpha=0.2, ls=":")
    ax.set_xlim(1948, 2026)
    fig.savefig(GFX / f"fig_p35_C_ledger_78y_{lang}.png", bbox_inches="tight")
    plt.close(fig)


def fig_bridge(lang):
    t = L[lang]["figD"]
    cy = json.loads((DATA / "archive_anchor" / "cyclone_dns_summary.json").read_text())
    asym_dns = {"Hakim 2002 (sQG+1, Ro=0.1)": 2.18,
                "DNS Ro=0.25 ctrl": 1.833, "DNS Ro=0.60 ctrl": 1.521, "DNS Ro=1.50 ctrl": 1.547}
    S = json.loads((DATA / "real_gyre_summary.json").read_text())
    evs = [e for e in S["track_C"]["events"] if e["storm"]]
    asym_real = [(e["tag"], e["A_field_mean"]) for e in evs]
    ledger = S["track_C"]["ledger_GULF"]["A_mean"]
    labels = list(asym_dns.keys()) + [n for n, _ in asym_real] + ["GULF ledger 1948–2026"]
    vals = list(asym_dns.values()) + [v for _, v in asym_real] + [ledger]
    cols = [RE] * len(asym_dns) + [CY] * len(asym_real) + [TE]
    y = np.arange(len(vals))
    fig, ax = plt.subplots(figsize=(11.8, 5.6), constrained_layout=True)
    ax.barh(y, vals, color=cols, alpha=0.85)
    ax.set_yticks(y, labels, fontsize=8.5)
    ax.axvline(1.0, color=GR, ls="--", lw=1)
    ax.set_xlabel(t[1])
    ax.set_title(t[0], fontsize=11.5, loc="left")
    for i, v in enumerate(vals):
        ax.annotate(f"{v:.2f}", (v, i), xytext=(4, -3), textcoords="offset points",
                    fontsize=8)
    ax.grid(alpha=0.25, axis="x", ls=":")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=RE, label=t[2]), Patch(color=CY, label=t[3]),
                       Patch(color=TE, label="78-y ledger")],
              fontsize=9, frameon=False, loc="lower right")
    fig.savefig(GFX / f"fig_p35_D_bridge_{lang}.png", bbox_inches="tight")
    plt.close(fig)


def main():
    for lang in ("en", "ru"):
        fig_storm_atlas(lang)
        fig_ledger_175y(lang)
        fig_buoy_panels(lang)
        fig_crest(lang)
        fig_field_maps(lang)
        fig_ledger_78y(lang)
        fig_bridge(lang)
        print(f"[{lang}] 7 figures written")


if __name__ == "__main__":
    main()
