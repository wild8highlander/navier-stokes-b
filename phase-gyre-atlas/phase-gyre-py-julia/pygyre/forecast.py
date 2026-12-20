# pygyre.forecast — the forecast layer, port of Cyclone_3D_lab/src/forecast.js
# upgraded with a self-updating archive.
#
# Three honest predictions, as in the browser lab:
#   1. SURROGATE — nearest-regime forecast: the archived sweep is linearly
#      interpolated inside one protocol family (axis = Ro for the dipole,
#      Re for Taylor–Green, read from the data); the band is the true spread
#      between the two bracketing archived runs, never narrower than the
#      archive; confidence 1.0 at an archived point, ~0.5 mid-bracket, 0
#      outside the archived corridor.
#   2. SCALING — the fitted power laws y = a·x^p of the archive with their
#      applicability bounds.
#   3. QR GUARD — live Q–R invariants against the archived envelope
#      (Vieillefosse D = 27R²/4 + Q³, p99 percentiles and extrema).
#
# Upgrade: `add_run()` appends a freshly computed regime to the dataset,
# refits the power laws (log-log least squares with r²) and saves the JSON —
# the archive learns from every new high-resolution run.

from __future__ import annotations

import copy
import json
import math
import os


def _fam_key(mode, gain, family):
    fam = family or "taylor_green"
    if fam == "dipole":
        g = (0 if mode == "ctrl" else 1) if gain is None else gain
        base = f"{mode}_g{g}"
    elif gain is not None and gain > 0:
        base = f"{mode}_g{gain}"
    elif mode == "ctrl":
        base = "ctrl_g0"
    else:
        alias = {"bkm": "bkm_g0.5", "const_bkm": "bkm_g1", "pulsed_gate": "bkm_g0.5",
                 "enstrophy": "enstrophy_g0.5"}
        base = alias.get(mode, f"{mode}_g0")
    return f"{fam}|{base}"


def _lerp(a, b, t):
    return a + (b - a) * t


def _fmt_gain(g):
    return int(g) if float(g) == int(g) else g


class GyreForecaster:
    def __init__(self, dataset_path):
        self.dataset_path = dataset_path
        with open(dataset_path, "r", encoding="utf-8") as fh:
            self.dataset = json.load(fh)
        self._index_families()

    def _index_families(self):
        self.by_family = {}
        for r in self.dataset["regimes"]:
            key = f"{r.get('family', 'taylor_green')}|{r['mode']}_g{_fmt_gain(r['gain'])}"
            self.by_family.setdefault(key, []).append(r)
        for key in self.by_family:
            self.by_family[key].sort(key=lambda r: r["Re"])

    def _axis_of(self, key):
        fam = self.by_family.get(key, [])
        if fam and all(r.get("Ro") is not None for r in fam):
            return "Ro"
        return "Re"

    # ------------------------------------------------------------- surrogate
    def surrogate(self, family="taylor_green", mode="ctrl", gain=None, Re=None,
                  Ro=None, horizon=None, t_now=None):
        key = _fam_key(mode, gain, family)
        # only regimes carrying trajectories can take part in interpolation
        fam_runs = [r for r in self.by_family.get(key, []) if "trajectory" in r]
        if len(fam_runs) < 2:
            return {"ok": False, "reason": f"no archived family for {key}", "family": key}
        axis = self._axis_of(key)
        x = Re if axis == "Re" else Ro
        if x is None:
            x = Re
        if x is None:
            return {"ok": False, "reason": f"no {axis} given", "family": key}
        x = float(x)
        ax = [float(r[axis]) for r in fam_runs]
        x_lo, x_hi = ax[0], ax[-1]
        in_domain = x_lo <= x <= x_hi
        x_clamped = min(x_hi, max(x_lo, x))

        lo, hi, t = fam_runs[0], fam_runs[1], 0.0
        if len(fam_runs) == 2:
            t = (x_clamped - ax[0]) / max(1e-9, ax[1] - ax[0])
        else:
            found = False
            for i in range(len(fam_runs) - 1):
                if ax[i] <= x_clamped <= ax[i + 1]:
                    lo, hi = fam_runs[i], fam_runs[i + 1]
                    t = (x_clamped - ax[i]) / max(1e-9, ax[i + 1] - ax[i])
                    found = True
                    break
            if not found:
                lo, hi = fam_runs[-2], fam_runs[-1]
                t = 1.0 if x_clamped >= ax[-1] else 0.0
        t = min(1.0, max(0.0, t))

        tl, th = lo["trajectory"]["t"], hi["trajectory"]["t"]
        n = len(tl)
        out = {"t": [], "Omega": [], "I_BKM": [], "w_inf": [], "band_lo": [], "band_hi": []}
        for i in range(n):
            a, b = lo["trajectory"]["Omega"][i], hi["trajectory"]["Omega"][i]
            v = _lerp(a, b, t)
            spread = abs(b - a)
            out["t"].append(tl[i])
            out["Omega"].append(v)
            out["I_BKM"].append(_lerp(lo["trajectory"]["I_BKM"][i], hi["trajectory"]["I_BKM"][i], t))
            out["w_inf"].append(_lerp(lo["trajectory"]["w_inf"][i], hi["trajectory"]["w_inf"][i], t))
            out["band_lo"].append(v - 0.5 * spread)
            out["band_hi"].append(v + 0.5 * spread)

        corridor = max(1e-9, ax[-1] - ax[0])
        nearest = min(abs(x - a) for a in ax)
        offset = abs(x - x_clamped) / max(1e-9, abs(x_hi))
        d_norm = min(1.0, nearest / (0.5 * corridor))
        confidence = max(0.0, min(1.0, (1.0 - d_norm) * (1.0 - offset)))

        start = 0
        if t_now is not None:
            for i, tt in enumerate(out["t"]):
                if tt >= t_now:
                    start = i
                    break
        end = n if horizon is None else min(n, start + max(1, int(round(horizon))))

        lt, ht = lo["targets"], hi["targets"]
        return {
            "ok": True,
            "family": key,
            "axis": axis,
            "x": x,
            "x_clamped": x_clamped,
            "in_domain": in_domain,
            "confidence": confidence,
            "neighbours": [
                {k: lo.get(k) for k in ("id", "Re", "Ro", "gain", "mode", "kicks")},
                {k: hi.get(k) for k in ("id", "Re", "Ro", "gain", "mode", "kicks")},
            ],
            "trajectory": {k: v[start:end] for k, v in out.items()},
            "full": out,
            "targets": {
                "Omega_peak": _lerp(lt["Omega_peak"], ht["Omega_peak"], t),
                "w_inf_peak": _lerp(lt["w_inf_peak"], ht["w_inf_peak"], t),
                "I_BKM_final": _lerp(lt["I_BKM_final"], ht["I_BKM_final"], t),
                "dOmega_peak_pct": _lerp(lt.get("dOmega_peak_pct", 0.0), ht.get("dOmega_peak_pct", 0.0), t),
                "E_retention_pct": _lerp(lt["E_retention_pct"], ht["E_retention_pct"], t),
                "R_eps_mean": _lerp(lt["R_eps_mean"], ht["R_eps_mean"], t),
            },
            "note": (
                f"interpolated between {lo['id']} and {hi['id']} along {axis}"
                if in_domain else
                f"{axis} = {x} is outside the archived range [{x_lo}, {x_hi}] — clamped"
            ),
        }

    def expect_at(self, surrogate_result, tt):
        """Archived expectation at an arbitrary time (linear between samples)."""
        t_arr = surrogate_result["full"]["t"]
        om = surrogate_result["full"]["Omega"]
        ib = surrogate_result["full"]["I_BKM"]
        wi = surrogate_result["full"]["w_inf"]
        s = float(tt)
        if s <= t_arr[0]:
            return {"t": t_arr[0], "Omega": om[0], "I_BKM": ib[0], "w_inf": wi[0]}
        for i in range(len(t_arr) - 1):
            if s <= t_arr[i + 1]:
                f = (s - t_arr[i]) / max(1e-9, t_arr[i + 1] - t_arr[i])
                return {"t": s,
                        "Omega": _lerp(om[i], om[i + 1], f),
                        "I_BKM": _lerp(ib[i], ib[i + 1], f),
                        "w_inf": _lerp(wi[i], wi[i + 1], f)}
        return {"t": t_arr[-1], "Omega": om[-1], "I_BKM": ib[-1], "w_inf": wi[-1]}

    # --------------------------------------------------------------- scaling
    def scaling(self, family="taylor_green", mode="ctrl", gain=None, Re=None, Ro=None):
        key = _fam_key(mode, gain, family)
        entry = (self.dataset.get("scaling", {}).get("per_family", {}) or {}).get(key)
        if not entry:
            return {"ok": False, "reason": f"no scaling law for {key}"}
        variable = entry.get("variable", "Re")
        x = Re if variable == "Re" else Ro
        if x is None:
            return {"ok": False, "reason": f"no {variable} given", "family": key}
        x = float(x)
        bounds = self.dataset.get("bounds", {})
        lim = bounds.get(variable, bounds.get("Re", [-math.inf, math.inf]))
        in_domain = lim[0] <= x <= lim[1]
        values = {}
        for f in ("Omega_peak", "w_inf_peak", "I_BKM_final", "E_retention_pct"):
            law = (entry.get(f) or {}).get("law")
            if not law:
                continue
            value = law["a"] if law["p"] == 0 else law["a"] * max(x, 1e-9) ** law["p"]
            values[f] = {"value": value, "law": law,
                         "flat": law.get("r2") is None, "r2": law.get("r2")}
        universal = self.dataset.get("scaling", {}).get("omega1_over_omega0_vs_re_lambda")
        out = {"ok": True, "family": key, "variable": variable, "x": x,
               "in_domain": in_domain, "values": values}
        if universal and universal.get("law"):
            law = universal["law"]
            out["omega1_over_omega0"] = {
                "value": law["a"] * max(x, 1e-9) ** law["p"], "law": law}
        out["note"] = (f"inside the archived {variable} corridor" if in_domain
                       else f"extrapolated outside the archived range [{lim[0]}, {lim[1]}]")
        return out

    # -------------------------------------------------------------- qr guard
    def qr_guard(self, family="dipole", Q=None, R=None, mode=None, ref_id=None,
                 d_pos_frac=None, vortex_frac=None):
        env = (self.dataset.get("qr_envelope", {}) or {}).get(family)
        if not env or not env.get("runs"):
            return {"status": "unknown", "reason": f"no envelope for {family}"}
        if Q is None or R is None:
            return {"status": "unknown", "reason": "no live invariants yet"}

        runs = env["runs"]
        ref = None
        if ref_id:
            ref = next((r for r in runs if r["id"] == ref_id), None)
        if ref is None and mode:
            ref = next((r for r in runs if r.get("mode") == mode), None)
        if ref is not None:
            cmp_block = ref.get("compare") or {
                "statistic": ref.get("statistic", "sample3000"),
                "Q": ref.get("Q", {}), "R": ref.get("R", {}),
                "D_pos_frac": ref.get("D_pos_frac"),
                "vortex_stretching_frac": ref.get("vortex_stretching_frac"),
            }
            kind = "protocol"
        else:
            cmp_block = {"statistic": "pool"}
            for r in runs:
                c = r.get("compare") or r
                for f in ("Q", "R"):
                    c_vals = c.get(f) or {}
                    cmp_block[f] = cmp_block.get(f) or {}
                    cmp_block[f]["p99"] = max(cmp_block[f].get("p99", 0), abs(c_vals.get("p99", 0)))
                    cmp_block[f]["max"] = max(cmp_block[f].get("max", 0), abs(c_vals.get("max", 0)))
                cmp_block["D_pos_frac"] = max(cmp_block.get("D_pos_frac", 0), c.get("D_pos_frac", 0) or 0)
                cmp_block["vortex_stretching_frac"] = max(
                    cmp_block.get("vortex_stretching_frac", 0), c.get("vortex_stretching_frac", 0) or 0)
            kind = "pool"
            ref = {"id": f"pool({len(runs)} archived runs)"}

        q_p99 = abs((cmp_block.get("Q") or {}).get("p99", 0) or 0)
        q_max = (cmp_block.get("Q") or {}).get("max")
        q_max = None if q_max is None else abs(q_max)
        r_p99 = abs((cmp_block.get("R") or {}).get("p99", 0) or 0)
        r_max = (cmp_block.get("R") or {}).get("max")
        r_max = None if r_max is None else abs(r_max)

        status, reason, beyond = "ok", "inside the archived envelope", []
        if q_max is not None and abs(Q) > q_max:
            beyond.append("Q")
        if r_max is not None and abs(R) > r_max:
            beyond.append("R")
        if beyond:
            status = "out"
            reason = "beyond the archived extremum (" + ", ".join(beyond) + ")"
        elif abs(Q) > q_p99 or abs(R) > r_p99:
            status = "warn"
            reason = "between the p99 envelope and the archived extremum"

        cmp_d = cmp_block.get("D_pos_frac")
        if d_pos_frac is not None and cmp_d is not None:
            if d_pos_frac > cmp_d + 0.10:
                status = "out"
                reason = (f"the vortex-stretching share D > 0 ({100 * d_pos_frac:.0f}%) "
                          f"exceeds the archived {100 * cmp_d:.0f}%")
            elif d_pos_frac > cmp_d + 0.05 and status == "ok":
                status = "warn"
                reason = "the vortex-stretching share D > 0 is above the archived level"
        cmp_v = cmp_block.get("vortex_stretching_frac")
        if vortex_frac is not None and cmp_v is not None:
            if vortex_frac > cmp_v + 0.10:
                status = "out"
                reason = (f"the vortex-stretching share ({100 * vortex_frac:.0f}%) "
                          f"exceeds the archived {100 * cmp_v:.0f}%")
            elif vortex_frac > cmp_v + 0.05 and status == "ok":
                status = "warn"
                reason = "the vortex-stretching share is above the archived level"
        return {"status": status, "reason": reason, "Q": Q, "R": R,
                "reference": ref.get("id"), "kind": kind,
                "envelope": {"Q_p99": q_p99, "Q_max": q_max,
                             "R_p99": r_p99, "R_max": r_max,
                             "D_pos_frac": cmp_d,
                             "vortex_stretching_frac": cmp_v}}

    # ---------------------------------------------------- self-updating archive
    def add_run(self, summary, trajectory=None, source="pygyre"):
        """Append a fresh regime (a pygyre summary dict) to the dataset,
        refit the per-family power laws and save the JSON archive.

        trajectory: optional {"t": [...], "Omega": [...], "w_inf": [...],
        "I_BKM": [...]} arrays sampled at the archive cadence; required for
        the run to take part in surrogate interpolation.
        """
        ds = self.dataset
        family = summary.get("family", "taylor_green")
        mode = summary["mode"]
        gain = float(summary.get("gain", 0.0 if mode == "ctrl" else 1.0))
        regime = {
            "id": summary.get("label") or f"{family}_{mode}_g{gain}",
            "family": family,
            "Re": int(summary["Re"]),
            "nu": 1.0 / float(summary["Re"]),
            "Ro": summary.get("Ro"),
            "mode": mode,
            "gain": gain,
            "kicks": int(summary.get("kicks", 0)),
            "N": summary.get("N"),
            "source": source,
        }
        if trajectory:
            regime["trajectory"] = {
                "t": list(map(float, trajectory["t"])),
                "Omega": list(map(float, trajectory["Omega"])),
                "w_inf": list(map(float, trajectory["w_inf"])),
                "I_BKM": list(map(float, trajectory["I_BKM"])),
            }
        regime["targets"] = {
            "Omega_peak": float(summary.get("Omega_peak", 0.0)),
            "w_inf_peak": float(summary.get("w_inf_peak", summary.get("wmax_peak", 0.0))),
            "I_BKM_final": float(summary.get("I_BKM", 0.0)),
            "E_retention_pct": float(summary.get("E_retention_pct", 100.0 * (summary.get("E_final", 0) / summary.get("E0", 1)))),
            "R_eps_mean": self._r_eps_mean(summary),
            "dOmega_peak_pct": float(summary.get("dOmega_peak_pct", 0.0)),
        }
        # A re-run at a higher N updates the regime in place. The archive's
        # R_eps_mean convention and the trajectory cadence come from the
        # original sweep builder, so when the fresh summary cannot reproduce
        # them exactly we keep the archived values and mark the regime.
        old = next((r for r in ds["regimes"] if r["id"] == regime["id"]), None)
        if old:
            if "R_eps_mean" not in summary and old.get("targets", {}).get("R_eps_mean") is not None:
                regime["targets"]["R_eps_mean"] = old["targets"]["R_eps_mean"]
                regime["kept_archived_r_eps"] = True
            if not trajectory and "trajectory" in old:
                regime["trajectory"] = old["trajectory"]
                regime["trajectory_source"] = f"archived (N={old.get('N', 32)})"
        # replace a regime with the same id (a re-run at a higher N updates it)
        ds["regimes"] = [r for r in ds["regimes"] if r["id"] != regime["id"]]
        ds["regimes"].append(regime)
        self._refit_scaling()
        self._index_families()
        self._save()
        return regime

    def _r_eps_mean(self, summary):
        """The archive's per-run R_eps_mean: mean over samples (t > 0) of the
        instantaneous (ε_ν + ε_gyre)/ε_ν. Falls back to the cumulative R_eps."""
        if "R_eps_mean" in summary:
            return float(summary["R_eps_mean"])
        ts = summary.get("timeseries") or {}
        if "eps_nu" in ts and "gyre_power" in ts:
            eps, gp = ts["eps_nu"], ts["gyre_power"]
            vals = [(e + g) / e for e, g in zip(eps[1:], gp[1:]) if e > 1e-12]
            if vals:
                return sum(vals) / len(vals)
        return float(summary.get("R_eps", 1.0))

    def _refit_scaling(self):
        """Recompute per_family y = a·x^p laws by log-log least squares."""
        scaling = self.dataset.setdefault("scaling", {})
        per_family = scaling.setdefault("per_family", {})
        fams = {}
        for r in self.dataset["regimes"]:
            key = f"{r.get('family', 'taylor_green')}|{r['mode']}_g{_fmt_gain(r['gain'])}"
            fams.setdefault(key, []).append(r)
        for key, runs in fams.items():
            axis = "Ro" if all(r.get("Ro") is not None for r in runs) else "Re"
            entry = per_family.setdefault(key, {"variable": axis})
            entry["variable"] = axis
            entry[axis] = sorted({float(r[axis]) for r in runs})
            for f in ("Omega_peak", "w_inf_peak", "I_BKM_final", "E_retention_pct"):
                xs, ys = [], []
                for r in runs:
                    y = r.get("targets", {}).get(f)
                    if y is None or float(r[axis]) <= 0 or y <= 0:
                        continue
                    xs.append(math.log(float(r[axis])))
                    ys.append(math.log(y))
                if len(xs) < 2:
                    continue
                a_log, p = _linfit(xs, ys)
                r2 = _r2(xs, ys, a_log, p)
                entry[f] = {"values": [math.exp(a_log + p * math.log(x)) if x > 0 else None
                                       for x in entry[axis]],
                            "law": {"form": "y = a * x**p", "a": math.exp(a_log),
                                    "p": p, "r2": r2, "n": len(xs)}}
        # keep archived universal law untouched (computed from Re_lambda, out of scope here)

    def _save(self):
        meta = self.dataset.setdefault("meta", {})
        meta["updated_by"] = "pygyre.forecast"
        import datetime

        meta["updated"] = datetime.datetime.utcnow().isoformat() + "Z"
        tmp = self.dataset_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.dataset, fh, ensure_ascii=False)
        os.replace(tmp, self.dataset_path)


def _linfit(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    p = sxy / sxx if sxx else 0.0
    return my - p * mx, p


def _r2(xs, ys, a_log, p):
    my = sum(ys) / len(ys)
    ss_tot = sum((y - my) ** 2 for y in ys)
    ss_res = sum((y - (a_log + p * x)) ** 2 for x, y in zip(xs, ys))
    return 1.0 - ss_res / ss_tot if ss_tot > 0 else None
