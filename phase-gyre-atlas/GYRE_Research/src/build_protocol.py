#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P35 · build the pinned protocol `real-gyre.protocol.json` (p35x).

The gate bands below were frozen BEFORE the run (they are written as
constants in this file and in docs/METHODOLOGY_*.md); the measured verdicts
are read from data/real_gyre_summary.json produced by src/run_all.py.
Nothing here re-tunes thresholds.
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
DATA = PKG / "data"
RESULTS = PKG / "results"
RESULTS.mkdir(exist_ok=True)

RAW_USED = [
    "hurdat2_atlantic.txt",
    "ibtracs_last3years.csv",
    "ibtracs_na_all.csv",
    "ndbc_station_table.txt",
    "encounters.json",
    "buoy_candidates.json",
    "slp.2021.nc", "slp.2024.nc", "slp.2025.nc", "slp.2026.nc", "slp.mon.mean.nc",
    # buoy instrument files that contributed an "ok" encounter
    "42020h2023.txt.gz", "42036h2023.txt.gz", "42055h2024.txt.gz", "42056h2024.txt.gz",
    "42036h2024.txt.gz", "42001h2024.txt.gz", "41009h2024.txt.gz", "41010h2025.txt.gz",
    "42001h2021.txt.gz", "42001h2025.txt.gz", "42084h2021.txt.gz",
]

RAW = Path("/home/z/my-project/work/data/raw")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    S = json.loads((DATA / "real_gyre_summary.json").read_text())
    A, A2, B, C = S["track_A"], S["track_A2"], S["track_B"], S["track_C"]

    crest_vals = [e["C_BKM_buoy_gust"] for e in B["events"]
                  if e.get("C_BKM_buoy_gust") is not None]
    kappa_vals = [e["kappa_cyclostrophic"] for e in B["events"]
                  if e.get("kappa_cyclostrophic") is not None]
    storm_events = [e for e in C["events"] if e["storm"]]
    lag_buoy = B.get("phase_abs_lag_median_h")
    lag_storm = A.get("phase_abs_lag_median_h")

    # ---- pre-registered gates (frozen before the run; see METHODOLOGY) ----
    gates = [
        {"gate": "RG1", "claim": "storm atlas coverage: ≥250 IBTrACS storms with usable ζ fixes (2024–2026, global)",
         "band": "n_storms_with_zeta ≥ 250",
         "measured": A["n_storms_with_zeta"], "verdict": "pass" if A["n_storms_with_zeta"] >= 250 else "fail"},
        {"gate": "RG2", "claim": "buoy encounters with usable instrument records: ≥6",
         "band": "n_encounters_ok ≥ 6",
         "measured": B["n_encounters_ok"], "verdict": "pass" if B["n_encounters_ok"] >= 6 else "fail"},
        {"gate": "RG3", "claim": "wind–pressure phase lag ≤ 6 h (median, both real-data layers)",
         "band": "median|Δφ| ≤ 6 h",
         "measured": {"buoy_median_h": lag_buoy, "storm_median_h": lag_storm},
         "verdict": "pass" if (lag_buoy is not None and lag_buoy <= 6.0
                               and lag_storm is not None and lag_storm <= 6.0) else "fail"},
        {"gate": "RG4", "claim": "gust crest factor bounded: 1.0 ≤ C_BKM^buoy ≤ 3.0 for every usable encounter",
         "band": "all C ∈ [1.0, 3.0]",
         "measured": {"min": min(crest_vals), "max": max(crest_vals), "n": len(crest_vals)},
         "verdict": "pass" if crest_vals and min(crest_vals) >= 1.0 and max(crest_vals) <= 3.0 else "fail"},
        {"gate": "RG5", "claim": "rapid intensification coherence: median ζ-slope ratio during RI ≥ 1.5×",
         "band": "median ratio ≥ 1.5 (n_storms ≥ 50)",
         "measured": {"ratio": A["ri_slope_ratio_median"], "n_storms": A["n_ri_storms"]},
         "verdict": "pass" if (A["ri_slope_ratio_median"] >= 1.5 and A["n_ri_storms"] >= 50) else "fail"},
        {"gate": "RG6", "claim": "cyclonic dominance of the real SLP field in every storm window: A_field > 1.2",
         "band": "A_field_mean > 1.2 in all storm events",
         "measured": {e["tag"]: round(e["A_field_mean"], 3) for e in storm_events},
         "verdict": "pass" if storm_events and all(e["A_field_mean"] > 1.2 for e in storm_events) else "fail"},
        {"gate": "RG7", "claim": "78-year ledger: cyclonic dominance (A > 1) in ≥ 60 % of months, both boxes",
         "band": "frac_months A>1 ≥ 0.60 (GULF and NATL)",
         "measured": {"GULF": round(C["ledger_GULF"]["A_annual_frac_above_1"], 3),
                      "NATL": round(C["ledger_NATL"]["A_annual_frac_above_1"], 3)},
         "verdict": "pass" if min(C["ledger_GULF"]["A_annual_frac_above_1"],
                                  C["ledger_NATL"]["A_annual_frac_above_1"]) >= 0.60 else "fail"},
        {"gate": "RG8", "claim": "hemisphere coverage: every storm with ζ gets a defined handedness",
         "band": "coverage = 100 %",
         "measured": {"n_NH": A["n_NH"], "n_SH": A["n_SH"], "n_zeta": A["n_storms_with_zeta"]},
         "verdict": "pass" if A["n_NH"] + A["n_SH"] == A["n_storms_with_zeta"] else "fail"},
        {"gate": "RG9", "claim": "175-year ledger: PDI(2000–2025) > PDI(1950–1975) (pre-registered direction)",
         "band": "ratio > 1.0",
         "measured": round(A2["PDI_ratio_late_over_early"], 3),
         "verdict": "pass" if A2["PDI_ratio_late_over_early"] > 1.0 else "fail"},
        {"gate": "RG10", "claim": "cyclostrophic coherence of buoy encounters: 0 < κ ≤ 1.5 for ≥ 8/10",
         "band": "count(0 < κ ≤ 1.5) ≥ 8",
         "measured": {"values": [round(k, 3) for k in kappa_vals],
                      "count_ok": sum(1 for k in kappa_vals if 0 < k <= 1.5)},
         "verdict": "pass" if sum(1 for k in kappa_vals if 0 < k <= 1.5) >= 8 else "fail"},
    ]
    n_pass = sum(1 for g in gates if g["verdict"] == "pass")

    # ---- integrity of the real raw data ----
    data_integrity = {}
    for name in RAW_USED:
        p = RAW / name
        if p.exists():
            data_integrity[name] = {"bytes": p.stat().st_size, "sha256": sha256(p)}
        else:
            data_integrity[name] = {"missing": True}

    protocol = {
        "protocol": "p35x · real-gyre",
        "title": "P35EN · Plate Ⅷ · THE REAL GYRE — the field expedition",
        "module": "B·BRIDGE / Phase-Gyre Atlas continuation (studies №28–№34 upstream)",
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "language": "EN (this protocol); RU twin in docs/RU/P35",
        "constants": S["constants"],
        "scope": ("Every number below is computed from measured / archived physical data "
                  "(NOAA IBTrACS v04r01 best tracks, NOAA HURDAT2 1851–2025, NDBC buoy "
                  "instruments, NCEP/NCAR Reanalysis-1 SLP fields). No synthetic field, "
                  "no DNS field, no random seed enters any measured value."),
        "definitions": {
            "zeta_max": "2·V/RMW — Rankine solid-body angular velocity of the TC core (s⁻¹)",
            "I_BKM_storm": "∫ ζ_max dt over the storm's best-track fixes (s⁻¹·h)",
            "C_BKM_storm": "max(ζ_max)/rms(ζ_max) — crest factor (mirror of P34EN ‖ω‖∞/ω_rms)",
            "dphi_phase": "t(P_min) − t(V_max) within a storm / buoy window (h)",
            "omega_proxy_buoy": "V_buoy/r(t) — angular velocity of the flow at the instrument (s⁻¹)",
            "I_BKM_buoy": "∫ ω_proxy dt, gaps linearly interpolated (s⁻¹·h)",
            "C_BKM_buoy": "max(GST/WSPD) — instrument gust crest factor",
            "kappa_cyclostrophic": "ρV²/r ÷ (Δp/r) at peak wind (gradient/friction diagnostics)",
            "zeta_g_field": "(1/(ρf))·∇²p on the 2.5° NCEP/NCAR R1 grid (s⁻¹)",
            "A_field": "mean(ζ|ζ>0)/|mean(ζ|ζ<0)| — cyclone-vs-anticyclone asymmetry",
            "I_BKM_field": "Σ_t max|ζ_g|·Δt over an event window (s⁻¹·h)",
            "PDI": "∫ V³ dt (kt³·h, HURDAT2 convention), Emanuel's Power Dissipation Index analog",
        },
        "tracks": {
            "A_storm_atlas": {
                "data": "IBTrACS v04r01 last3years (seasons 2024–2026, global)",
                "n_storms": A["n_storms"], "n_with_wind": A["n_storms_with_wind"],
                "n_with_zeta": A["n_storms_with_zeta"],
                "zeta_max_record_s1": A["zeta_max_record_s1"],
                "zeta_max_record_storm": A["zeta_max_record_storm"],
                "I_BKM_top15": A["I_BKM_top15"],
                "hemisphere_ratio_NH_over_absSH": A["hemisphere_zeta_mean_ratio_NH_over_absSH"],
                "hemisphere_ratio_absSH_over_NH": A["hemisphere_zeta_mean_ratio_absSH_over_NH"],
                "phase_abs_lag_median_h": A["phase_abs_lag_median_h"],
                "phase_abs_lag_iqr_h": A["phase_abs_lag_iqr_h"],
                "ri_slope_ratio_median": A["ri_slope_ratio_median"],
                "n_ri_storms": A["n_ri_storms"],
            },
            "A2_ledger_175y": {
                "data": "NOAA HURDAT2 Atlantic 1851–2025",
                "n_storms": A2["n_storms_total"],
                "PDI_mean_1950_1975": A2["PDI_mean_1950_1975"],
                "PDI_mean_2000_2025": A2["PDI_mean_2000_2025"],
                "PDI_ratio_late_over_early": A2["PDI_ratio_late_over_early"],
                "peak_season": A2["peak_season_storms"],
                "top_PDI_storms": A2["top_PDI_storms"],
            },
            "B_buoy_encounters": {
                "data": "NDBC stdmet instruments × IBTrACS track geometry",
                "n_encounters_total": B["n_encounters_total"],
                "n_encounters_ok": B["n_encounters_ok"],
                "n_no_met_archive": B["n_encounters_no_archive"],
                "phase_abs_lag_median_h": B["phase_abs_lag_median_h"],
                "crest_gust_max": B["crest_gust_max"], "crest_gust_min": B["crest_gust_min"],
                "crest_quiet_median": B["crest_quiet_median"],
                "omega_proxy_peak_max_s1": B["omega_proxy_peak_max_s1"],
                "kappa_cyclostrophic_values": B["kappa_cyclostrophic_values"],
                "events": B["events"],
            },
            "C_field": {
                "data": "NCEP/NCAR Reanalysis-1 SLP, 2.5°, 4×daily + monthly means 1948–2026",
                "events": C["events"],
                "ledger_GULF": C["ledger_GULF"], "ledger_NATL": C["ledger_NATL"],
            },
        },
        "gates": gates,
        "gates_summary": {"pass": n_pass, "fail": sum(1 for g in gates if g["verdict"] == "fail"),
                          "total": len(gates)},
        "honesty": [
            "Gate bands RG1–RG10 were frozen in src/build_protocol.py before the run; "
            "nothing was tuned after seeing a result.",
            "ζ_max = 2V/RMW is a Rankine-core magnitude; the cyclonic handedness comes from "
            "the hemisphere, not from the sign of this magnitude (see METHODOLOGY §2.1).",
            "Wind–pressure phase lags are resolution-limited: best tracks are 6-hourly, buoy "
            "windows are hourly; the buoy median |Δφ| = 1.5 h is the sharper of the two.",
            "The quiet-control gust crest (median 2.40) exceeds the storm-window crest — "
            "the gust factor is a relative instrument statistic, not a storm-only property; "
            "reported, not gated.",
            "κ_cyclostrophic < 1 everywhere: the instruments sit outside the RMW core and "
            "the boundary layer breaks pure cyclostrophy; the ratio is reported as a "
            "diagnostic, not a validation.",
            "IDA×42084 is carried as an encounter with waves-only data (wind/pressure "
            "missing at the buoy during landfall approach) — kept, not dropped.",
            "This study does NOT claim that the B_θ brake operates in the real atmosphere. "
            "It claims: (i) the BKM-family indicators transfer to real measured vortices; "
            "(ii) the DNS asymmetry/phase numbers of the atlas have measurable real-data "
            "counterparts with the same ordering. See the bridge table in docs/EN/P35EN.",
        ],
        "data_integrity": data_integrity,
    }

    out = RESULTS / "real-gyre.protocol.json"
    out.write_text(json.dumps(protocol, indent=1, ensure_ascii=False))
    print(f"wrote {out}  gates: {n_pass}/{len(gates)} pass, "
          f"{len(gates)-n_pass} fail")

    # SHA-256 ledger of everything the package ships
    lines = []
    for p in sorted(PKG.rglob("*")):
        if p.is_file() and "SHA256SUMS" not in p.name and p.suffix != ".pyc":
            rel = p.relative_to(PKG)
            if str(rel).startswith(("data/archive_anchor", "data/buoy_series", "data/raw_subset",
                                    ".git")):
                continue
            lines.append(f"{sha256(p)}  {rel}")
    (RESULTS / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n")
    print(f"wrote {RESULTS / 'SHA256SUMS.txt'} ({len(lines)} entries)")

    # verdict table for the README
    print("\n| gate | verdict | measured |")
    print("|---|---|---|")
    for g in gates:
        m = json.dumps(g["measured"], ensure_ascii=False)
        print(f"| {g['gate']} | {g['verdict']} | {m[:90]} |")


if __name__ == "__main__":
    main()
