#!/usr/bin/env python3
"""Build the standalone offline interactive 3-D laboratories.

Outputs (every file is single-page, no CDN, no external request, no build
step for the reader):

    Cyclone_3D_lab/lab_3d/index.html      (RU, canonical dipole UI)
    Cyclone_3D_lab/lab_3d/index_EN.html   (EN twin)
    Pulsed_BKM_study/lab_3d/index.html    (RU, Taylor-Green pulse UI)
    Pulsed_BKM_study/lab_3d/index_EN.html (EN twin)

Both laboratories share ONE renderer (src/lab3d_engine.js), ONE solver
(src/dns_solver.js) and ONE page shell (src/lab3d_template.html); the
physics family is a build-time configuration (LAB_CONFIG), not a fork.

What gets embedded:
    src/dns_solver.js       the archived 32³ pseudo-spectral NS solver with the
                            Coriolis force and the phase gyroscope B_theta
                            (dipole family) and the Taylor-Green pulse brake
                            (Taylor-Green family), plus the worker shell that
                            steps it off the main thread;
    src/lab3d_engine.js     the WebGL2 renderer (volume raymarching of the live
                            vorticity field, PBR isosurfaces, phase gyroscope,
                            tracer streaks, HDR bloom + ACES + FXAA);
    src/forecast.js         the forecast layer (surrogate / scaling / Q-R guard);
    data/forecast_dataset.json  the compact archive artefact of the
                            Pulsed_BKM_study sweep (trimmed per family for the
                            client payload);
    data/dns_summary.json   the pinned 9-run dipole ledger;
    data/bkm_multiparam_sweep.json  the pinned 12-run Taylor-Green ledger.

Reproduce:  python3 src/build_lab_3d.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CYCLONE = os.path.dirname(HERE)                       # Cyclone_3D_lab
ATLAS = os.path.dirname(CYCLONE)                      # phase-gyre-atlas
PULSED = os.path.join(ATLAS, "Pulsed_BKM_study")
SRC = HERE

LAB_DIRS = {
    "dipole": os.path.join(CYCLONE, "lab_3d"),
    "taylor_green": os.path.join(PULSED, "lab_3d"),
}


def read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def read_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


TEMPLATE = read(os.path.join(SRC, "lab3d_template.html"))
ENGINE_JS = read(os.path.join(SRC, "lab3d_engine.js"))
SOLVER_JS = read(os.path.join(SRC, "dns_solver.js"))
FORECAST_JS = read(os.path.join(SRC, "forecast.js"))

DNS_SUMMARY = read_json(os.path.join(CYCLONE, "data", "dns_summary.json"))
TG_SWEEP = read_json(os.path.join(PULSED, "data", "bkm_multiparam_sweep.json"))
FORECAST_DATA = read_json(os.path.join(PULSED, "data", "forecast_dataset.json"))

REGIME_KEY = {0.25: "r025", 0.60: "r060", 1.50: "r150"}

# ---------------------------------------------------------------- pinned ledgers


def dipole_pinned():
    """The 9-run pinned dipole ledger (reference curves + R_eps prices)."""
    out = {"runs": {}, "refs": {}}
    for r in DNS_SUMMARY["runs"]:
        key = "{}_{}".format(REGIME_KEY[r["Ro"]], r["mode"])
        ts = r["timeseries"]
        out["runs"][key] = {"t": ts["t"], "Omega": ts["Omega"], "I_BKM": ts["I_BKM"]}
        out["refs"][key] = {
            "eps_nu": r["eps_nu_cum"],
            "eps_gyre": r["eps_gyre_cum"],
            "I_BKM": r["I_BKM"],
            "Omega_peak": r["Omega_peak"],
            "R_eps": r["R_eps"],
        }
    return out


def tg_pinned():
    """The 12-run pinned Taylor-Green ledger (same shape as the dipole one)."""
    out = {"runs": {}, "refs": {}}
    for r in TG_SWEEP["runs"]:
        if r["mode"] == "ctrl":
            key = "re{}_ctrl".format(r["Re"])
        else:
            key = "re{}_{}_g{}".format(r["Re"], r["mode"], r["gain"])
        out["runs"][key] = {"t": r["t"], "Omega": r["Omega"], "I_BKM": r["I_BKM"]}
        s = r["summary"]
        out["refs"][key] = {
            "eps_nu": sum(r["eps"]) * 0.025,
            "eps_gyre": 0.0,
            "I_BKM": s["I_BKM_final"],
            "Omega_peak": s["Omega_peak"],
            "R_eps": s["R_eps_mean"],
            "kicks": r["kicks"],
            "alignment": r["alignment"],
            "C_BKM_max": s["C_BKM_max"],
            "E_retention_pct": s["E_retention_pct"],
        }
    return out


# ------------------------------------------------------------------- the client dataset


def trim_dataset(dataset, family):
    """Keep only what this laboratory needs.

    The full artefact carries both protocol families, the source hashes and the
    backtest series; the browser only needs the family it runs, the matching
    scaling laws and the matching Q-R envelope. The numbers are NOT rounded
    here - the payload is cut, the physics is untouched.
    """
    out = {
        "schema": dataset.get("schema"),
        "meta": {
            "created": dataset["meta"].get("created"),
            "generator": dataset["meta"].get("generator"),
            "grid": dataset["meta"].get("grid"),
            "dt": dataset["meta"].get("dt"),
            "t_end": dataset["meta"].get("t_end"),
            "theta_b_deg": dataset["meta"].get("theta_b_deg"),
            "units": dataset["meta"].get("units"),
            "trimmed_to": family,
        },
        "bounds": dataset.get("bounds", {}),
        "regimes": [r for r in dataset["regimes"] if r.get("family") == family],
        "scaling": {
            "per_family": {
                k: v for k, v in dataset["scaling"]["per_family"].items()
                if k.startswith(family + "|")
            },
            "omega1_over_omega0_vs_re_lambda": dataset["scaling"].get(
                "omega1_over_omega0_vs_re_lambda"),
        },
        "qr_envelope": {family: dataset["qr_envelope"][family]},
        "split": dataset.get("split"),
    }
    return out


# ---------------------------------------------------------------------- the i18n

I18N_COMMON = {
    "ru": {
        "gEngine": "\u0416\u0438\u0432\u043e\u0439 DNS-\u0434\u0432\u0438\u0433\u043e\u043a (32\u00b3)",
        "gViz": "\u0412\u0438\u0437\u0443\u0430\u043b\u0438\u0437\u0430\u0446\u0438\u044f",
        "gMetrics": "\u0416\u0438\u0432\u044b\u0435 \u043c\u0435\u0442\u0440\u0438\u043a\u0438",
        "gCharts": "\u0414\u0438\u043d\u0430\u043c\u0438\u043a\u0430",
        "play": "\u041f\u0443\u0441\u043a",
        "pause": "\u041f\u0430\u0443\u0437\u0430",
        "reset": "\u0421\u0431\u0440\u043e\u0441",
        "speed": "\u0421\u043a\u043e\u0440\u043e\u0441\u0442\u044c \u0441\u043e\u043b\u0432\u0435\u0440\u0430",
        "vizVolume": "\u041e\u0431\u044a\u0451\u043c",
        "vizSurface": "\u041f\u043e\u0432\u0435\u0440\u0445\u043d\u043e\u0441\u0442\u044c",
        "vizHybrid": "\u0413\u0438\u0431\u0440\u0438\u0434",
        "iso": "\u041f\u043e\u0440\u043e\u0433 \u0438\u0437\u043e\u043f\u043e\u0432\u0435\u0440\u0445\u043d\u043e\u0441\u0442\u0438 (\u0434\u043e\u043b\u044f \u2016\u03c9\u2016\u221e)",
        "density": "\u041f\u043b\u043e\u0442\u043d\u043e\u0441\u0442\u044c",
        "exposure": "\u042d\u043a\u0441\u043f\u043e\u0437\u0438\u0446\u0438\u044f",
        "quality": "\u041a\u0430\u0447\u0435\u0441\u0442\u0432\u043e (\u0448\u0430\u0433\u043e\u0432)",
        "tShadow": "\u0422\u0435\u043d\u0438",
        "tGrid": "\u0421\u0435\u0442\u043a\u0430",
        "tCage": "\u041a\u0430\u0440\u043a\u0430\u0441 \u0434\u043e\u043c\u0435\u043d\u0430",
        "tGyro": "\u0413\u0438\u0440\u043e\u0441\u043a\u043e\u043f",
        "tTracers": "\u0422\u0440\u0430\u0441\u0441\u0435\u0440\u044b",
        "tRotate": "\u0410\u0443\u0442\u043e\u043f\u043e\u0432\u043e\u0440\u043e\u0442",
        "m_t": "\u0432\u0440\u0435\u043c\u044f t*",
        "m_Omega": "\u044d\u043d\u0441\u0442\u0440\u043e\u0444\u0438\u044f \u03a9",
        "m_wmax": "\u2016\u03c9\u2016\u221e",
        "m_ibkm": "I_BKM",
        "m_fps": "\u043a\u0430\u0434\u0440\u044b / \u0448\u0430\u0433\u0438",
        "omega": "\u03a9(t) \u2014 \u044d\u043d\u0441\u0442\u0440\u043e\u0444\u0438\u044f",
        "ibkm": "I_BKM(t) \u2014 \u043a\u0440\u0438\u0442\u0435\u0440\u0438\u0439 \u0411\u041a\u041c",
        "legendCyc": "\u0446\u0438\u043a\u043b\u043e\u043d \u03b6>0",
        "legendAnti": "\u0430\u043d\u0442\u0438\u0446\u0438\u043a\u043b\u043e\u043d \u03b6<0",
        "legendGyro": "\u0444\u0430\u0437\u043e\u0432\u044b\u0439 \u0433\u0438\u0440\u043e\u0441\u043a\u043e\u043f B_\u03b8",
        "legendHint": "\u0442\u044f\u043d\u0438\u0442\u0435 \u2014 \u043e\u0440\u0431\u0438\u0442\u0430, \u043a\u043e\u043b\u0435\u0441\u043e \u2014 \u043c\u0430\u0441\u0448\u0442\u0430\u0431, \u043f\u0440\u043e\u0431\u0435\u043b \u2014 \u043f\u0443\u0441\u043a/\u043f\u0430\u0443\u0437\u0430, 1/2/3 \u2014 \u0440\u0435\u0436\u0438\u043c",
        "brakeOn": "\u0422\u041e\u0420\u041c\u041e\u0417 \u0410\u041a\u0422\u0418\u0412\u0415\u041d",
        "brakeOff": "\u0441\u0432\u043e\u0431\u043e\u0434\u043d\u0430\u044f \u044d\u0432\u043e\u043b\u044e\u0446\u0438\u044f",
        "engineError": "\u041d\u0435 \u0443\u0434\u0430\u043b\u043e\u0441\u044c \u0437\u0430\u043f\u0443\u0441\u0442\u0438\u0442\u044c \u0441\u043e\u043b\u0432\u0435\u0440:",
        "webglError": "\u041d\u0443\u0436\u0435\u043d \u0431\u0440\u0430\u0443\u0437\u0435\u0440 \u0441 WebGL2:",
        "gForecast": "\u041f\u0440\u043e\u0433\u043d\u043e\u0437 (\u0430\u0440\u0445\u0438\u0432)",
        "fSurrogate": "\u0441\u0443\u0440\u0440\u043e\u0433\u0430\u0442 \u03a9(t*)",
        "fBand": "\u043f\u043e\u043b\u043e\u0441\u0430 \u0430\u0440\u0445\u0438\u0432\u0430",
        "fScaling": "\u043c\u0430\u0441\u0448\u0442\u0430\u0431\u043d\u044b\u0439 \u0437\u0430\u043a\u043e\u043d \u03a9_peak",
        "fGuard": "Q\u2013R guard",
        "guardNote": "\u0413\u0440\u0430\u043d\u0438\u0446\u0430 \u0440\u0435\u0436\u0438\u043c\u0430 \u043f\u043e\u0440\u0443\u0448\u0435\u043d\u043d\u043e\u0433\u043e \u0430\u0442\u0442\u0440\u0430\u043a\u0442\u043e\u0440\u0430:",
        "guardProvisional": "\u0421\u0432\u0435\u0440\u043a\u0430 \u043f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0435\u043d\u043e \u0434\u043e t* = 3.0 \u2014 \u0432\u0435\u0440\u0434\u0438\u043a\u0442 \u043f\u0440\u0435\u0432\u0443\u0430\u0440\u0438\u0442\u0435\u043b\u044c\u043d\u044b\u0439.",
        "guardSource": "\u0421\u0443\u0440\u0440\u043e\u0433\u0430\u0442:",
        "guardPool": "\u0423 \u0430\u0440\u0445\u0438\u0432\u0430 \u043d\u0435\u0442 \u043f\u0440\u043e\u0442\u043e\u043a\u043e\u043b\u0430 \u0441\u0442\u0430\u0442\u0438\u0441\u0442\u0438\u043a\u0438 \u2014 \u0441\u0440\u0430\u0432\u043d\u0435\u043d\u0438\u0435 \u0431\u0435\u0440\u0451\u0442\u0441\u044f \u0441 \u043f\u0443\u043b\u043e\u043c \u0441\u0430\u043c\u043e\u0433\u043e \u0430\u0440\u0445\u0438\u0432\u0430.",
        "outOfRange": "\u0432\u043d\u0435",
        "flatFamily": "\u043f\u043b\u043e\u0441\u043a\u043e\u0435 \u0441\u0435\u043c\u0435\u0439\u0441\u0442\u0432\u043e",
        "forecastLegend": "\u0441\u0443\u0440\u0440\u043e\u0433\u0430\u0442 \u2014 \u0430\u0440\u0445\u0438\u0432\u043d\u043e\u0435 \u043e\u0436\u0438\u0434\u0430\u043d\u0438\u0435 \u0432 \u0442\u0435\u043a\u0443\u0449\u0438\u0439 \u043c\u043e\u043c\u0435\u043d\u0442; \u043f\u043e\u043b\u043e\u0441\u0430 \u2014 \u0440\u0430\u0437\u0431\u0440\u043e\u0441 \u0434\u0432\u0443\u0445 \u043e\u0431\u0440\u0430\u043c\u043b\u044f\u044e\u0449\u0438\u0445 \u0430\u0440\u0445\u0438\u0432\u043d\u044b\u0445 \u043f\u0440\u043e\u0433\u043e\u043d\u043e\u0432; \u043c\u0430\u0441\u0448\u0442\u0430\u0431\u043d\u044b\u0439 \u0437\u0430\u043a\u043e\u043d \u2014 \u043e\u0442\u043a\u043b\u043e\u043d\u0435\u043d\u0438\u0435 \u043e\u0442 \u0436\u0438\u0432\u043e\u0433\u043e \u043f\u0438\u043a\u0430; Q\u2013R guard \u2014 \u0441\u0432\u0435\u0440\u043a\u0430 \u0441 \u0430\u0440\u0445\u0438\u0432\u043d\u043e\u0439 \u043e\u0433\u0438\u0431\u0430\u0449\u0435\u0439.",
    },
    "en": {
        "gEngine": "Live DNS engine (32\u00b3)",
        "gViz": "Visualisation",
        "gMetrics": "Live metrics",
        "gCharts": "Dynamics",
        "play": "Run",
        "pause": "Pause",
        "reset": "Reset",
        "speed": "Solver speed",
        "vizVolume": "Volume",
        "vizSurface": "Surface",
        "vizHybrid": "Hybrid",
        "iso": "Isosurface threshold (share of \u2016\u03c9\u2016\u221e)",
        "density": "Density",
        "exposure": "Exposure",
        "quality": "Quality (steps)",
        "tShadow": "Shadows",
        "tGrid": "Grid",
        "tCage": "Domain cage",
        "tGyro": "Gyroscope",
        "tTracers": "Tracers",
        "tRotate": "Auto-rotate",
        "m_t": "time t*",
        "m_Omega": "enstrophy \u03a9",
        "m_wmax": "\u2016\u03c9\u2016\u221e",
        "m_ibkm": "I_BKM",
        "m_fps": "frames / steps",
        "omega": "\u03a9(t) \u2014 enstrophy",
        "ibkm": "I_BKM(t) \u2014 BKM criterion",
        "legendCyc": "cyclone \u03b6>0",
        "legendAnti": "anticyclone \u03b6<0",
        "legendGyro": "phase gyroscope B_\u03b8",
        "legendHint": "drag to orbit, wheel to zoom, space = play/pause, 1/2/3 = mode",
        "brakeOn": "BRAKE ACTIVE",
        "brakeOff": "free evolution",
        "engineError": "The solver could not start:",
        "webglError": "A WebGL2 browser is required:",
        "gForecast": "Forecast (archive)",
        "fSurrogate": "surrogate \u03a9(t*)",
        "fBand": "archive band",
        "fScaling": "scaling law \u03a9_peak",
        "fGuard": "Q\u2013R guard",
        "guardNote": "Q\u2013R guard of the running field:",
        "guardProvisional": "Provisional until t* = 3.0 \u2014 the verdict is a running estimate.",
        "guardSource": "Surrogate:",
        "guardPool": "The archive has no counterpart for this protocol — the verdict is compared with the whole archived pool.",
        "outOfRange": "out",
        "flatFamily": "flat family",
        "forecastLegend": "surrogate — the archived expectation at the current time; band — the spread of the two bracketing archived runs; scaling law — the archived law and the offset of the live peak; Q–R guard — the check against the archived envelope.",
    },
}

I18N_FAMILY = {
    "dipole": {
        "ru": {
            "title": "\u0426\u0438\u043a\u043b\u043e\u043d \u2014 \u0410\u043d\u0442\u0438\u0446\u0438\u043a\u043b\u043e\u043d 3D \u00b7 \u0436\u0438\u0432\u043e\u0439 DNS",
            "subtitle": "\u0410\u0432\u0442\u043e\u043d\u043e\u043c\u043d\u0430\u044f \u043e\u0444\u043b\u0430\u0439\u043d-\u043b\u0430\u0431\u043e\u0440\u0430\u0442\u043e\u0440\u0438\u044f: 32\u00b3 \u043f\u0441\u0435\u0432\u0434\u043e\u0441\u043f\u0435\u043a\u0442\u0440\u0430\u043b\u044c\u043d\u044b\u0439 \u0441\u043e\u043b\u0432\u0435\u0440 \u041d\u0421 \u0441 \u0444\u0430\u0437\u043e\u0432\u044b\u043c \u0433\u0438\u0440\u043e\u0441\u043a\u043e\u043f\u043e\u043c B_\u03b8, \u043e\u0442\u0440\u0435\u043d\u0434\u0435\u0440\u0435\u043d\u043d\u044b\u0439 WebGL2-\u043e\u0431\u044a\u0451\u043c\u043d\u044b\u043c \u0440\u0435\u0439\u043a\u0430\u0441\u0442\u0438\u043d\u0433\u043e\u043c. \u041d\u043e\u043b\u044c CDN, \u043d\u043e\u043b\u044c \u0441\u0431\u043e\u0440\u043a\u0438.",
            "r025": "\u0421\u0438\u043d\u043e\u043f\u0442\u0438\u043a\u0430 Ro=0.25",
            "r060": "\u0412\u043d\u0435\u0442\u0440\u043e\u043f\u0438\u043a\u0430 Ro=0.60",
            "r150": "\u0422\u0440\u043e\u043f\u0438\u043a\u0430 Ro=1.50",
            "ctrl": "\u043a\u043e\u043d\u0442\u0440\u043e\u043b\u044c",
            "const_bkm": "\u0411\u041a\u041c: \u043f\u043e\u0441\u0442\u043e\u044f\u043d\u044b\u0439",
            "pulsed_bkm": "\u0411\u041a\u041c: \u0438\u043c\u043f\u0443\u043b\u044c\u0441\u043d\u044b\u0439",
            "m_asym": "\u0430\u0441\u0438\u043c\u043c\u0435\u0442\u0440\u0438\u044f \u03b6+/|\u03b6\u2212|",
            "m_gEff": "\u0433\u0435\u0439\u0442 g_eff",
            "m_reps": "\u0446\u0435\u043d\u0430 R_\u03b5",
            "notePinned": "\u0417\u0430\u043a\u0440\u0435\u043f\u043b\u0451\u043d\u043d\u044b\u0435 \u043a\u043e\u043d\u0441\u0442\u0430\u043d\u0442\u044b: <b>N=32</b>, <b>dt=0.025</b>, <b>T=4.0</b>, <b>c_bkm=3.2</b>, \u043e\u043a\u043d\u043e \u0438\u043c\u043f\u0443\u043b\u044c\u0441\u0430 <b>[0.75, 2.15]</b>, <b>\u03b8_b = arcsin b = 3.5765\u00b0</b>. \u041f\u0443\u043d\u043a\u0442\u0438\u0440 \u043d\u0430 \u0433\u0440\u0430\u0444\u0438\u043a\u0430\u0445 \u2014 \u043a\u043e\u043d\u0442\u0440\u043e\u043b\u044c\u043d\u044b\u0439 \u043f\u0440\u043e\u0433\u043e\u043d \u0438\u0437 \u0437\u0430\u043a\u0440\u0435\u043f\u043b\u0451\u043d\u043d\u043e\u0433\u043e \u0430\u0440\u0445\u0438\u0432\u0430.",
        },
        "en": {
            "title": "Cyclone \u2014 Anticyclone 3D \u00b7 live DNS",
            "subtitle": "Autonomous offline laboratory: a 32\u00b3 pseudo-spectral NS solver with the phase gyroscope B_\u03b8, rendered by WebGL2 volume raymarching. Zero CDN, zero build step.",
            "r025": "Synoptic Ro=0.25",
            "r060": "Extratropical Ro=0.60",
            "r150": "Tropical Ro=1.50",
            "ctrl": "control",
            "const_bkm": "BKM: constant",
            "pulsed_bkm": "BKM: pulsed",
            "m_asym": "asymmetry \u03b6+/|\u03b6\u2212|",
            "m_gEff": "gate g_eff",
            "m_reps": "price R_\u03b5",
            "notePinned": "Pinned constants: <b>N=32</b>, <b>dt=0.025</b>, <b>T=4.0</b>, <b>c_bkm=3.2</b>, pulse window <b>[0.75, 2.15]</b>, <b>\u03b8_b = arcsin b = 3.5765\u00b0</b>. Dashed curves are the pinned control run.",
        },
    },
    "taylor_green": {
        "ru": {
            "title": "Taylor\u2013Green \u00b7 \u0438\u043c\u043f\u0443\u043b\u044c\u0441\u043d\u044b\u0439 \u0411\u041a\u041c \u00b7 \u0436\u0438\u0432\u043e\u0439 DNS",
            "subtitle": "\u041e\u0444\u043b\u0430\u0439\u043d-\u043b\u0430\u0431\u043e\u0440\u0430\u0442\u043e\u0440\u0438\u044f Taylor\u2013Green (32\u00b3): \u0438\u043c\u043f\u0443\u043b\u044c\u0441\u043d\u044b\u0439 \u0442\u043e\u0440\u043c\u043e\u0437 \u0432\u0440\u0430\u0449\u0435\u043d\u0438\u044f B_\u03b8 \u043f\u043e \u0430\u0440\u0445\u0438\u0432\u043d\u043e\u043c\u0443 \u0442\u0430\u0439\u043c-\u0441\u0435\u0440\u0438\u0438. \u041f\u0440\u043e\u0433\u043d\u043e\u0437\u044b \u0441\u0432\u0435\u0440\u044f\u044e\u0442\u0441\u044f \u0441 \u0437\u0430\u043a\u0440\u0435\u043f\u043b\u0451\u043d\u043d\u044b\u043c \u0430\u0440\u0445\u0438\u0432\u043e\u043c.",
            "re500": "Re = 500",
            "re1000": "Re = 1000",
            "re1600": "Re = 1600",
            "ctrl": "\u043a\u043e\u043d\u0442\u0440\u043e\u043b\u044c",
            "bkm05": "\u0411\u041a\u041c \u00d7 0.5",
            "bkm10": "\u0411\u041a\u041c \u00d7 1.0",
            "enstrophy05": "\u044d\u043d\u0441\u0442\u0440\u043e\u0444\u0438\u044f \u00d7 0.5",
            "m_cBKM": "\u043a\u0440\u0438\u0442\u0435\u0440\u0438\u0439 C_BKM",
            "m_align2": "\u0432\u044b\u0440\u0430\u0436\u0435\u043d\u0438\u0435 \u043e\u0442 e\u2082",
            "m_kicks": "\u043a\u0438\u043a\u0438 B_\u03b8",
            "notePinned": "\u0417\u0430\u043a\u0440\u0435\u043f\u043b\u0451\u043d\u043d\u044b\u0435 \u043a\u043e\u043d\u0441\u0442\u0430\u043d\u0442\u044b: <b>N=32</b>, <b>dt=0.025</b>, <b>T=10.0</b>, <b>\u03b8_b = arcsin b = 3.5765\u00b0</b>, \u043a\u0438\u043a B_\u03b8 \u0441\u0440\u0430\u0431\u0430\u0442\u044b\u0432\u0430\u0435\u0442\u0441\u044f \u043d\u0430 \u0440\u043e\u0441\u0442\u0435 \u2016\u03c9\u2016\u221e \u0438\u043b\u0438 \u03a9. \u041f\u0443\u043d\u043a\u0442\u0438\u0440 \u2014 \u043a\u043e\u043d\u0442\u0440\u043e\u043b\u044c\u043d\u044b\u0439 \u043f\u0440\u043e\u0433\u043e\u043d \u0438\u0437 \u0437\u0430\u043a\u0440\u0435\u043f\u043b\u0451\u043d\u043d\u043e\u0433\u043e \u0430\u0440\u0445\u0438\u0432\u0430.",
        },
        "en": {
            "title": "Taylor\u2013Green \u00b7 pulsed BKM \u00b7 live DNS",
            "subtitle": "Offline Taylor\u2013Green laboratory (32\u00b3): the pulsed B_\u03b8 brake is armed on a rising \u2016\u03c9\u2016\u221e or \u03a9. The forecast layer compares the live run with the pinned archive.",
            "re500": "Re = 500",
            "re1000": "Re = 1000",
            "re1600": "Re = 1600",
            "ctrl": "control",
            "bkm05": "BKM \u00d7 0.5",
            "bkm10": "BKM \u00d7 1.0",
            "enstrophy05": "enstrophy \u00d7 0.5",
            "m_cBKM": "BKM threshold C_BKM",
            "m_align2": "alignment off e\u2082",
            "m_kicks": "B_\u03b8 kicks",
            "notePinned": "Pinned constants: <b>N=32</b>, <b>dt=0.025</b>, <b>T=10.0</b>, <b>\u03b8_b = arcsin b = 3.5765\u00b0</b>; the B_\u03b8 kicks fire on a rising \u2016\u03c9\u2016\u221e or \u03a9. Dashed curves are the pinned control run.",
        },
    },
}


def i18n_for(family, lang):
    out = dict(I18N_COMMON[lang])
    out.update(I18N_FAMILY[family][lang])
    return out


# --------------------------------------------------------------------- the configs

DIPOLE_CONFIG = {
    "family": "dipole",
    "forecastFamily": "dipole",
    "N": 32, "T": 4.0, "dt": 0.025, "tOn": 0.75, "tOff": 2.15, "tracers": 1400,
    "hudStyle": "dipole",
    "qrProtocol": "sample3000",
    # the archived Q-R envelope of the dipole is measured at the peak state
    "qrProvisionalUntil": 3.0,
    "gyro": True,
    "defaultRegime": 1,
    "metrics": ["t", "Omega", "wmax", "ibkm", "asym", "gEff", "reps", "fps"],
    "regimes": [
        {"key": "r025", "i18n": "r025", "ro": 0.25, "re": 800, "pin": "r025", "qrId": "ro0.25"},
        {"key": "r060", "i18n": "r060", "ro": 0.60, "re": 1000, "pin": "r060", "qrId": "ro0.6"},
        {"key": "r150", "i18n": "r150", "ro": 1.50, "re": 1400, "pin": "r150", "qrId": "ro1.5"},
    ],
    "modes": [
        {"key": "ctrl", "i18n": "ctrl", "pin": "ctrl", "solMode": "ctrl",
         "fcMode": "ctrl", "qrMode": "ctrl", "gain": 0.0},
        {"key": "const_bkm", "i18n": "const_bkm", "pin": "const_bkm", "solMode": "const_bkm",
         "fcMode": "const_bkm", "qrMode": "const_bkm", "gain": 1.0},
        {"key": "pulsed_bkm", "i18n": "pulsed_bkm", "pin": "pulsed_bkm", "solMode": "pulsed_bkm",
         "fcMode": "pulsed_bkm", "qrMode": "pulsed_bkm", "gain": 1.0},
    ],
}

TG_CONFIG = {
    "family": "taylor_green",
    "forecastFamily": "taylor_green",
    "N": 32, "T": 10.0, "dt": 0.025, "tOn": 0.4, "tOff": 10.0, "tracers": 1400,
    "hudStyle": "re",
    "qrProtocol": "full",
    # the archived Q-R envelope of Taylor-Green is measured at t = 8.0
    "qrProvisionalUntil": 8.0,
    "gyro": False,
    "defaultRegime": 1,
    "metrics": ["t", "Omega", "wmax", "ibkm", "cBKM", "align2", "kicks", "fps"],
    "regimes": [
        {"key": "re500", "i18n": "re500", "ro": None, "re": 500, "pin": "re500", "qrId": "re1600"},
        {"key": "re1000", "i18n": "re1000", "ro": None, "re": 1000, "pin": "re1000", "qrId": "re1600"},
        {"key": "re1600", "i18n": "re1600", "ro": None, "re": 1600, "pin": "re1600", "qrId": "re1600"},
    ],
    "modes": [
        {"key": "ctrl", "i18n": "ctrl", "pin": "ctrl", "solMode": "ctrl",
         "fcMode": "ctrl", "qrMode": "ctrl", "gain": 0.0},
        {"key": "bkm05", "i18n": "bkm05", "pin": "bkm_g0.5", "solMode": "bkm",
         "fcMode": "bkm", "qrMode": "bkm", "gain": 0.5},
        {"key": "bkm10", "i18n": "bkm10", "pin": "bkm_g1", "solMode": "bkm",
         "fcMode": "bkm", "qrMode": "bkm", "gain": 1.0},
        {"key": "enstrophy05", "i18n": "enstrophy05", "pin": "enstrophy_g0.5", "solMode": "enstrophy",
         "fcMode": "enstrophy", "qrMode": "enstrophy", "gain": 0.5},
    ],
}

LABS = {
    "dipole": {"config": DIPOLE_CONFIG, "pinned": dipole_pinned()},
    "taylor_green": {"config": TG_CONFIG, "pinned": tg_pinned()},
}


def js_string(text):
    """Embed a JS source as a string literal (safe for </script> sequences)."""
    return json.dumps(text.replace("</script", "<\\/script"), ensure_ascii=False)


def build(family, lang):
    spec = LABS[family]
    html = TEMPLATE
    html = html.replace("{{LANG}}", lang)
    html = html.replace("{{TITLE}}", i18n_for(family, lang)["title"])
    html = html.replace("{{ENGINE_SOURCE}}", ENGINE_JS.replace("</script", "<\\/script"))
    html = html.replace("{{DNS_SOLVER_SOURCE}}", js_string(SOLVER_JS))
    html = html.replace("{{FORECAST_JS}}", FORECAST_JS.replace("</script", "<\\/script"))
    html = html.replace("{{PINNED_JSON}}", json.dumps(spec["pinned"], ensure_ascii=False))
    html = html.replace("{{LAB_CONFIG_JSON}}", json.dumps(spec["config"], ensure_ascii=False))
    html = html.replace(
        "{{FORECAST_DATA}}",
        json.dumps(trim_dataset(FORECAST_DATA, family), ensure_ascii=False, separators=(",", ":")))
    html = html.replace("{{I18N_JSON}}", json.dumps(i18n_for(family, lang), ensure_ascii=False))
    out_dir = LAB_DIRS[family]
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "index.html" if lang == "ru" else "index_EN.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    print("Generated standalone 3D lab [{}|{}]: {} ({:.1f} KB)".format(
        family, lang, out, os.path.getsize(out) / 1024.0))


if __name__ == "__main__":
    for fam in ("dipole", "taylor_green"):
        build(fam, "ru")
        build(fam, "en")
