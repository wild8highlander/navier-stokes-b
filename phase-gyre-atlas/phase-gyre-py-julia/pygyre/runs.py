# pygyre.runs — incremental steppers, exact ports of dns_solver.js
# `createRun` (dipole) and `createRunTG` (Taylor–Green).
#
# The archived ledgers are produced with JS Math.round bookkeeping (the
# histograms carry values rounded to 4–6 decimals, and I_BKM's trapezoid
# consumes the *rounded* previous histogram entry). js_round replicates
# Math.round (half-up) so the port matches the archive digit-for-digit.
#
# Upgrades over the browser engine (the "weak engine" fixes):
#   * N is a parameter (any power of two), not pinned to 32
#   * float32/complex64 option (≈2× speed, halved memory)
#   * multi-worker FFT (scipy.fft workers=-1) or cupy GPU backend
#   * checkpoint/resume (npz) for very long or very large runs
#   * run_all() fast path without per-step Python rounding overhead

from __future__ import annotations

import math
import time

import numpy as np

from .rhs import apply_b_rotation, eval_rhs, rk4_tg
from .spectral import THETA_B

R5 = 100000.0
R6 = 1000000.0
R4 = 10000.0


def js_round(x, m):
    """Math.round(x*m)/m semantics (half away from zero towards +inf)."""
    return math.floor(x * m + 0.5) / m


def _r(x, m):
    return float(np.floor(np.asarray(x) * m + 0.5) / m)


class DipoleRun:
    """Rotating cyclone–anticyclone dipole with the phase-gyre BKM brake."""

    family = "dipole"

    def __init__(self, grid, Ro, Re, mode="ctrl", g_coeff=1.0, T=4.0, dt=0.025,
                 t_on=0.75, t_off=2.15, init=None, track_peak=True, label="",
                 scheme="rk2_if", fast_rhs=False):
        from .initfields import init_dipole

        if scheme not in ("rk2_if", "rk3", "rk4"):
            raise ValueError("scheme must be 'rk2_if' (archived), 'rk3' or 'rk4'")
        self.scheme = scheme
        self.fast_rhs = bool(fast_rhs)
        if self.fast_rhs:
            from .rhs import eval_rhs_fast
            self._eval = eval_rhs_fast
        else:
            self._eval = eval_rhs
        self.grid = grid
        self.xp = grid.xp
        self.Ro = float(Ro)
        self.Re = float(Re)
        self.mode = mode
        self.g_coeff = float(g_coeff)
        self.T = float(T)
        self.dt = float(dt)
        self.t_on = float(t_on)
        self.t_off = float(t_off)
        self.f_cor = 1.0 / self.Ro
        self.nu = 1.0 / self.Re
        self.nsteps = int(round(self.T / self.dt))
        self.label = label or f"ro{self.Ro}_{self.mode}"

        self.u_hat = init_dipole(grid) if init is None else init.copy()
        self.w_hat = grid.mk3()
        self.visc_half = grid.visc_half(self.nu, self.dt)

        self.step = 0
        self.t = 0.0
        self.done = False
        self.ibkm = 0.0
        self.eps_nu_cum = 0.0
        self.eps_gyre_cum = 0.0
        self.peak_omega = -1.0
        self.peak_t = 0.0
        self.track_peak = track_peak
        self.peak_u_hat = self.u_hat.copy() if track_peak else None
        self.hists = {k: [] for k in
                      ("t", "E", "Omega", "wmax", "I_BKM", "cyc", "anti",
                       "asym", "eps_nu", "g_eff", "gyre_power", "gate_frac")}
        self.wall_seconds = 0.0
        self.brake_diag = None
        self._ur = None
        self._wr = None

    # ------------------------------------------------------------- metrics
    def _metrics(self):
        grid, xp = self.grid, self.xp
        self.w_hat = grid.curl_hat(self.u_hat)
        u_r = grid.ifftn3(self.u_hat)
        w_r = grid.ifftn3(self.w_hat)
        self._ur, self._wr = u_r, w_r

        e = float(xp.sum(u_r * u_r)) / grid.N3
        om2 = float(xp.sum(w_r * w_r)) / grid.N3
        energy = 0.5 * e
        omega = 0.5 * om2
        wz = w_r[2]
        cyc = float(xp.max(wz))
        anti = float(xp.abs(xp.min(wz)))
        wmax = float(xp.sqrt(xp.max(xp.sum(w_r * w_r, axis=0))))
        asym = cyc / max(anti, 1e-8)
        eps_nu = 2.0 * self.nu * omega
        return u_r, w_r, energy, omega, wmax, cyc, anti, asym, eps_nu

    # --------------------------------------------------------------- step
    def step_once(self):
        if self.done:
            return
        grid = self.grid
        step = self.step
        t = step * self.dt
        self.t = t

        u_r, w_r, E, omega, wmax, cyc, anti, asym, eps_nu = self._metrics()

        gyre_power = 0.0
        g_eff_now = 0.0
        rhs = None
        if step > 0:
            prev_wmax = self.hists["wmax"][-1]
            prev_eps = self.hists["eps_nu"][-1]
            self.ibkm += 0.5 * (prev_wmax + wmax) * self.dt
            self.eps_nu_cum += 0.5 * (prev_eps + eps_nu) * self.dt
            # one RHS evaluation serves both the brake diagnostics and k1
            rhs, gyre_power, g_eff_now, _, self.brake_diag = self._eval(
                grid, u_r, w_r, self.f_cor, self.g_coeff, self.mode, t,
                self.t_on, self.t_off)
            self.eps_gyre_cum += gyre_power * self.dt

        if omega > self.peak_omega:
            self.peak_omega = omega
            self.peak_t = t
            if self.track_peak:
                self.peak_u_hat = self.u_hat.copy()

        self.hists["t"].append(_r(t, R4))
        self.hists["E"].append(_r(E, R5))
        self.hists["Omega"].append(_r(omega, R5))
        self.hists["wmax"].append(_r(wmax, R5))
        self.hists["I_BKM"].append(_r(self.ibkm, R5))
        self.hists["cyc"].append(_r(cyc, R5))
        self.hists["anti"].append(_r(anti, R5))
        self.hists["asym"].append(_r(asym, R4))
        self.hists["eps_nu"].append(_r(eps_nu, R6))
        self.hists["g_eff"].append(_r(g_eff_now, R4))
        self.hists["gyre_power"].append(_r(gyre_power, R6))
        gd = self.brake_diag or {}
        self.hists["gate_frac"].append(_r(gd.get("gate_frac", 0.0), R4))

        if step == self.nsteps:
            self.done = True
            return

        if self.scheme != "rk2_if":
            # higher-order full-rhs schemes: the total spectral rhs is
            # Leray(dealias(fft(N(u)))) − νk²û (viscosity added after the
            # projection, the archived TG convention; RK4 stays stable since
            # dt·ν·k²_max ≪ 2.8 even at N³ = 256³)
            from .rhs import spectral_rhs_dipole
            if rhs is None:
                rhs, _, _, _, _ = eval_rhs(
                    grid, u_r, w_r, self.f_cor, self.g_coeff, self.mode, t,
                    self.t_on, self.t_off)
            k1_hat = grid.fftn3(rhs.astype(grid.cdtype))
            grid.dealias_inplace(k1_hat)
            grid.project_solenoidal(k1_hat)
            k1_hat -= self.nu * grid.k2.astype(grid.cdtype) * self.u_hat

            def Lf(uh, tt):
                return spectral_rhs_dipole(
                    grid, uh, self.nu, self.f_cor, self.g_coeff, self.mode,
                    tt, self.t_on, self.t_off)[0]

            if self.scheme == "rk3":  # Shu–Osher SSP-RK3 on the full rhs
                u1 = self.u_hat + self.dt * k1_hat
                k2_hat = Lf(u1, t + self.dt)
                u2 = (3.0 / 4.0) * self.u_hat + (1.0 / 4.0) * (u1 + self.dt * k2_hat)
                k3_hat = Lf(u2, t + 0.5 * self.dt)
                self.u_hat = (1.0 / 3.0) * self.u_hat + (2.0 / 3.0) * (u2 + self.dt * k3_hat)
            else:  # rk4, classical on the full rhs
                k2_hat = Lf(self.u_hat + (0.5 * self.dt) * k1_hat, t + 0.5 * self.dt)
                k3_hat = Lf(self.u_hat + (0.5 * self.dt) * k2_hat, t + 0.5 * self.dt)
                k4_hat = Lf(self.u_hat + self.dt * k3_hat, t + self.dt)
                self.u_hat = self.u_hat + (self.dt / 6.0) * (
                    k1_hat + 2.0 * k2_hat + 2.0 * k3_hat + k4_hat)
            grid.project_solenoidal(self.u_hat)
            self.step += 1
            return

        # RK2 Heun + exact viscous integrating factor (as archived)
        if rhs is None:
            rhs, _, _, _, _ = self._eval(
                grid, u_r, w_r, self.f_cor, self.g_coeff, self.mode, t,
                self.t_on, self.t_off)
        k1 = grid.fftn3(rhs.astype(grid.cdtype))
        grid.dealias_inplace(k1)
        grid.project_solenoidal(k1)

        u_pred = (self.u_hat + self.dt * k1) * self.visc_half[None]
        grid.project_solenoidal(u_pred)
        w_pred_hat = grid.curl_hat(u_pred)
        u_pred_r = grid.ifftn3(u_pred)
        w_pred_r = grid.ifftn3(w_pred_hat)

        rhs2, _, _, _, _ = self._eval(
            grid, u_pred_r, w_pred_r, self.f_cor, self.g_coeff, self.mode,
            t + self.dt, self.t_on, self.t_off)
        k2 = grid.fftn3(rhs2.astype(grid.cdtype))
        grid.dealias_inplace(k2)
        grid.project_solenoidal(k2)

        self.u_hat = self.u_hat * self.visc_half[None] + 0.5 * self.dt * (
            k1 * self.visc_half[None] + k2)
        grid.project_solenoidal(self.u_hat)
        self.step += 1

    def run_all(self):
        t0 = time.perf_counter()
        while not self.done:
            self.step_once()
        self.wall_seconds = time.perf_counter() - t0
        return self

    # ------------------------------------------------------------- summary
    def finish(self):
        if not self.done:
            raise RuntimeError("run not finished")
        from .diagnostics import compute_qr, qr_fractions

        h = self.hists
        if self.track_peak and self.peak_u_hat is not None:
            Q, R = compute_qr(self.grid, self.peak_u_hat)
            qr = qr_fractions(Q, R)
            ks, ek = self.grid.energy_spectrum(self.peak_u_hat)
        else:
            qr = {k: None for k in ("frac_Q_pos", "frac_vortex_stretch",
                                    "frac_strain_stretch", "D_pos_frac")}
            ks, ek = [], []

        anti_peak = max(h["anti"])
        # energy-budget residual: dE/dt = −⟨u·F⟩ − 2νΩ (advective and
        # Coriolis mean transfers vanish exactly); a direct accuracy read-out
        # of the time integrator — should shrink ~dt² for rk2_if, ~dt⁴ for rk4
        E, eps, gp = h["E"], h["eps_nu"], h["gyre_power"]
        res = []
        for i in range(1, len(E)):
            lhs = (E[i] - E[i - 1]) / self.dt
            expected = -0.5 * (gp[i] + gp[i - 1]) - 0.5 * (eps[i] + eps[i - 1])
            res.append(abs(lhs - expected))
        budget_max = max(res) if res else 0.0
        budget_rms = (sum(r * r for r in res) / len(res)) ** 0.5 if res else 0.0
        return {
            "family": self.family,
            "label": self.label,
            "scheme": self.scheme,
            "fft": self.grid.fft_mode,
            "dealias": self.grid.dealias_mode,
            "Ro": self.Ro, "Re": self.Re,
            "f_star": _r(self.f_cor, R4),
            "mode": self.mode,
            "g_coeff": 0.0 if self.mode == "ctrl" else 1.0,
            "t_on": self.t_on if self.mode == "pulsed_bkm" else None,
            "t_off": self.t_off if self.mode == "pulsed_bkm" else None,
            "N": self.grid.N,
            "E0": h["E"][0], "E_final": h["E"][-1],
            "Omega_peak": _r(self.peak_omega, R5),
            "t_peak": _r(self.peak_t, R4),
            "wmax_peak": _r(max(h["wmax"]), R5),
            "I_BKM": _r(self.ibkm, R5),
            "cyc_peak": _r(max(h["cyc"]), R5),
            "anti_peak": _r(anti_peak, R5),
            "asym_peak": _r(max(h["cyc"]) / max(anti_peak, 1e-8), R4),
            "eps_nu_cum": _r(self.eps_nu_cum, R6),
            "eps_gyre_cum": _r(self.eps_gyre_cum, R6),
            "R_eps": _r((self.eps_nu_cum + self.eps_gyre_cum) / max(self.eps_nu_cum, 1e-12), R4),
            "frac_Q_pos": qr["frac_Q_pos"],
            "frac_vortex_stretch": qr["frac_vortex_stretch"],
            "frac_strain_stretch": qr["frac_strain_stretch"],
            "D_pos_frac": qr["D_pos_frac"],
            "budget_residual_max": budget_max,
            "budget_residual_rms": budget_rms,
            "timeseries": h,
            "spectrum": {"k": ks, "E_k": ek},
            "wall_seconds": _r(self.wall_seconds, 100.0),
        }

    # --------------------------------------------------------- checkpoints
    def checkpoint(self, path):
        xp = self.xp
        u = xp.asnumpy(self.u_hat) if hasattr(xp, "asnumpy") else self.u_hat
        np.savez_compressed(
            path, family=self.family, Ro=self.Ro, Re=self.Re, mode=self.mode,
            g_coeff=self.g_coeff, T=self.T, dt=self.dt, t_on=self.t_on,
            t_off=self.t_off, step=self.step, ibkm=self.ibkm,
            eps_nu_cum=self.eps_nu_cum, eps_gyre_cum=self.eps_gyre_cum,
            peak_omega=self.peak_omega, peak_t=self.peak_t,
            u_hat=u,
            hist_keys=np.array(list(self.hists.keys())),
            hist_vals=np.array([np.array(v) for v in self.hists.values()], dtype=object),
        )

    @classmethod
    def resume(cls, grid, path, track_peak=True):
        z = np.load(path, allow_pickle=True)
        run = cls(grid, float(z["Ro"]), float(z["Re"]), str(z["mode"]),
                  g_coeff=float(z["g_coeff"]), T=float(z["T"]), dt=float(z["dt"]),
                  t_on=float(z["t_on"]), t_off=float(z["t_off"]),
                  init=z["u_hat"], track_peak=track_peak)
        run.step = int(z["step"])
        run.ibkm = float(z["ibkm"])
        run.eps_nu_cum = float(z["eps_nu_cum"])
        run.eps_gyre_cum = float(z["eps_gyre_cum"])
        run.peak_omega = float(z["peak_omega"])
        run.peak_t = float(z["peak_t"])
        run.done = run.step >= run.nsteps
        for k, v in zip([str(x) for x in z["hist_keys"]], z["hist_vals"]):
            run.hists[k] = list(map(float, v))
        return run


class TaylorGreenRun:
    """Taylor–Green vortex with the pulsed phase-gyre brake (RK4 family)."""

    family = "taylor_green"

    def __init__(self, grid, Re, mode="ctrl", gain=0.0, T=10.0, dt=0.025,
                 t_arm=0.4, sample_every=10, init=None, label="", track_peak=True):
        from .initfields import init_taylor_green

        self.grid = grid
        self.xp = grid.xp
        self.Re = float(Re)
        self.mode = mode
        self.gain = float(gain)
        self.T = float(T)
        self.dt = float(dt)
        self.t_arm = float(t_arm)
        self.sample_every = int(sample_every)
        self.nu = 1.0 / self.Re
        self.nsteps = int(round(self.T / self.dt))
        self.label = label or f"re{self.Re}_{self.mode}_g{self.gain}"

        self.u_hat = init_taylor_green(grid) if init is None else init.copy()
        self.peak_u_hat = self.u_hat.copy() if track_peak else None
        self.track_peak = track_peak
        self.step = 0
        self.t = 0.0
        self.done = False
        self.ibkm = 0.0
        self.eps_nu_cum = 0.0
        self.eps_gyre_cum = 0.0
        self.kicks = 0
        self.peak_omega = -1.0
        self.peak_t = 0.0
        self.align2 = None
        self.prev_sample_w = None
        self.prev_sample_om = None
        self.prev_e = None
        self.prev_t = None
        self.hists = {k: [] for k in
                      ("t", "E", "Omega", "wmax", "I_BKM", "C_BKM", "eps",
                       "R_eps", "align2", "kicks", "cyc", "anti", "asym", "g_eff")}
        self.wall_seconds = 0.0
        self._ur = None
        self._wr = None

    def _metrics(self):
        grid, xp = self.grid, self.xp
        w_hat = grid.curl_hat(self.u_hat)
        u_r = grid.ifftn3(self.u_hat)
        w_r = grid.ifftn3(w_hat)
        self._ur, self._wr = u_r, w_r
        e = 0.5 * float(xp.sum(u_r * u_r)) / grid.N3
        omega = 0.5 * float(xp.sum(w_r * w_r)) / grid.N3
        wmax = float(xp.sqrt(xp.max(xp.sum(w_r * w_r, axis=0))))
        wz = w_r[2]
        cyc = float(xp.max(wz))
        anti = float(xp.abs(xp.min(wz)))
        return u_r, w_r, e, omega, wmax, cyc, anti

    def step_once(self):
        if self.done:
            return
        grid = self.grid
        step = self.step
        t = step * self.dt
        self.t = t

        u_r, w_r, E, omega, wmax, cyc, anti = self._metrics()
        eps_nu = 2.0 * self.nu * omega
        c_bkm = wmax / math.sqrt(max(2.0 * omega, 1e-30))

        if step > 0:
            self.ibkm += 0.5 * (self.hists["wmax"][-1] + wmax) * self.dt
            self.eps_nu_cum += 0.5 * (self.hists["eps"][-1] + eps_nu) * self.dt
        if omega > self.peak_omega:
            self.peak_omega = omega
            self.peak_t = t
            if self.track_peak:
                self.peak_u_hat = self.u_hat.copy()

        is_sample = (step % self.sample_every) == 0
        r_eps = None
        if is_sample:
            if self.prev_e is not None and t > self.prev_t:
                eps_vis = max(eps_nu, 1e-30)
                r_eps = (-(E - self.prev_e) / (t - self.prev_t)) / eps_vis
            # the phase-gyre brake: one kick per archived sample, on a trigger
            if self.gain > 0.0 and t >= self.t_arm:
                trigger = False
                if self.mode == "bkm" and self.prev_sample_w is not None and wmax > self.prev_sample_w:
                    trigger = True
                elif self.mode == "enstrophy" and self.prev_sample_om is not None and omega > self.prev_sample_om:
                    trigger = True
                if trigger:
                    self.u_hat = apply_b_rotation(grid, self.u_hat, self.gain * THETA_B)
                    self.kicks += 1
            self.prev_sample_w = wmax
            self.prev_sample_om = omega
            self.prev_e = E
            self.prev_t = t
            from .diagnostics import align_e2
            self.align2 = align_e2(grid, self.u_hat)

        self.hists["t"].append(_r(t, R4))
        self.hists["E"].append(_r(E, R5))
        self.hists["Omega"].append(_r(omega, R5))
        self.hists["wmax"].append(_r(wmax, R5))
        self.hists["I_BKM"].append(_r(self.ibkm, R5))
        self.hists["C_BKM"].append(_r(c_bkm, R4))
        self.hists["eps"].append(_r(eps_nu, R6))
        self.hists["R_eps"].append(0 if r_eps is None else _r(r_eps, R4))
        self.hists["align2"].append(0 if self.align2 is None else _r(self.align2, R5))
        self.hists["kicks"].append(self.kicks)
        self.hists["cyc"].append(_r(cyc, R5))
        self.hists["anti"].append(_r(anti, R5))
        asym = cyc / max(anti, 1e-8)
        self.hists["asym"].append(_r(asym, R4))
        self.hists["g_eff"].append(_r(self.gain if (self.gain > 0 and t >= self.t_arm) else 0.0, R4))

        if step == self.nsteps:
            self.done = True
            return

        self.u_hat = rk4_tg(grid, self.u_hat, self.dt, self.nu)
        self.step += 1

    def run_all(self):
        t0 = time.perf_counter()
        while not self.done:
            self.step_once()
        self.wall_seconds = time.perf_counter() - t0
        return self

    def finish(self):
        if not self.done:
            raise RuntimeError("run not finished")
        h = self.hists
        r_eps_vals = [v for v in h["R_eps"] if v != 0]
        mean = sum(r_eps_vals) / len(r_eps_vals) if r_eps_vals else 0.0
        # energy budget across kick-free intervals: dE/dt = −2νΩ
        E, eps, kk = h["E"], h["eps"], h["kicks"]
        res = []
        for i in range(1, len(E)):
            if kk[i] != kk[i - 1]:
                continue
            lhs = (E[i] - E[i - 1]) / self.dt
            expected = -0.5 * (eps[i] + eps[i - 1])
            res.append(abs(lhs - expected))
        budget_max = max(res) if res else 0.0
        budget_rms = (sum(r * r for r in res) / len(res)) ** 0.5 if res else 0.0
        return {
            "family": self.family,
            "label": self.label,
            "scheme": "rk4",
            "fft": self.grid.fft_mode,
            "dealias": self.grid.dealias_mode,
            "Re": self.Re, "mode": self.mode, "gain": self.gain,
            "N": self.grid.N,
            "E0": h["E"][0], "E_final": h["E"][-1],
            "Omega_peak": _r(self.peak_omega, R5),
            "t_peak": _r(self.peak_t, R4),
            "w_inf_peak": _r(max(h["wmax"]), R5),
            "I_BKM": _r(self.ibkm, R5),
            "C_BKM_max": _r(max(h["C_BKM"]), R4),
            "E_retention_pct": _r(100.0 * h["E"][-1] / h["E"][0], 1000.0),
            "R_eps_mean": _r(mean, R4),
            "kicks": self.kicks,
            "align_e2": None if self.align2 is None else _r(self.align2, R5),
            "eps_nu_cum": _r(self.eps_nu_cum, R6),
            "budget_residual_max": budget_max,
            "budget_residual_rms": budget_rms,
            "timeseries": h,
            "wall_seconds": _r(self.wall_seconds, 100.0),
        }

    def checkpoint(self, path):
        xp = self.xp
        u = xp.asnumpy(self.u_hat) if hasattr(xp, "asnumpy") else self.u_hat
        np.savez_compressed(
            path, family=self.family, Re=self.Re, mode=self.mode,
            gain=self.gain, T=self.T, dt=self.dt, t_arm=self.t_arm,
            sample_every=self.sample_every, step=self.step, ibkm=self.ibkm,
            eps_nu_cum=self.eps_nu_cum, kicks=self.kicks,
            peak_omega=self.peak_omega, peak_t=self.peak_t,
            prev_sample_w=(np.nan if self.prev_sample_w is None else self.prev_sample_w),
            prev_sample_om=(np.nan if self.prev_sample_om is None else self.prev_sample_om),
            prev_e=(np.nan if self.prev_e is None else self.prev_e),
            prev_t=(np.nan if self.prev_t is None else self.prev_t),
            align2=(np.nan if self.align2 is None else self.align2),
            u_hat=u,
            hist_keys=np.array(list(self.hists.keys())),
            hist_vals=np.array([np.array(v) for v in self.hists.values()], dtype=object),
        )

    @classmethod
    def resume(cls, grid, path):
        z = np.load(path, allow_pickle=True)
        run = cls(grid, float(z["Re"]), str(z["mode"]), float(z["gain"]),
                  T=float(z["T"]), dt=float(z["dt"]), t_arm=float(z["t_arm"]),
                  sample_every=int(z["sample_every"]), init=z["u_hat"])
        run.step = int(z["step"])
        run.ibkm = float(z["ibkm"])
        run.eps_nu_cum = float(z["eps_nu_cum"])
        run.kicks = int(z["kicks"])
        run.peak_omega = float(z["peak_omega"])
        run.peak_t = float(z["peak_t"])
        run.prev_sample_w = None if np.isnan(z["prev_sample_w"]) else float(z["prev_sample_w"])
        run.prev_sample_om = None if np.isnan(z["prev_sample_om"]) else float(z["prev_sample_om"])
        run.prev_e = None if np.isnan(z["prev_e"]) else float(z["prev_e"])
        run.prev_t = None if np.isnan(z["prev_t"]) else float(z["prev_t"])
        run.align2 = None if np.isnan(z["align2"]) else float(z["align2"])
        run.done = run.step >= run.nsteps
        for k, v in zip([str(x) for x in z["hist_keys"]], z["hist_vals"]):
            run.hists[k] = list(map(float, v))
        return run


class ForcedBoussinesqRun:
    """Rotating, stochastically forced, optionally stratified Boussinesq DNS —
    the realistic-physics family (no phase-gyre brake):

        ∂u/∂t + (u·∇)u + f(y) ẑ×u = −∇p + b ẑ + F(k,t) + ν∇²u − μ(k) u
        ∂b/∂t + u·∇b + N² w = κ∇²b
        f(y) = f₀ + β·y   (beta-plane; β = 0 is the archived f-plane)

    F: white-in-time divergence-free shell forcing (portable splitmix64
    stream, identical in Julia); μ(k): Ekman absorber k² ≤ ke²; N² > 0
    couples the scalar back to momentum (active stratification), N² = 0 is
    the strictly passive tracer. Linear terms are integrated exactly.
    The beta-plane Coriolis does NO work (⟨u·(f(y) ẑ×u)⟩ = 0 pointwise),
    so every budget below closes unchanged — the residual is the read-out
    that the β-term is implemented honestly.

    Budgets on the sampling cadence (exact closure read-outs):
      KE   dE/dt               =  B − ε_ν − ε_ek + ε_f,   B = ⟨w·b⟩
      b²   d⟨b²⟩/dt            = −2N² B − 2χ
      tot  d(E+⟨b²⟩/(2N²))/dt  = −ε_ν − ε_ek + ε_f − χ/N²
    """

    family = "forced_boussinesq"

    def __init__(self, grid, Ro=0.6, Re=1000, T=4.0, dt=0.025, scheme="rk4",
                 ic="tg", ic_seed=7, ksq_hi_ic=9,
                 ksq_lo_f=4, ksq_hi_f=18, force_amp=0.3, force_seed=20260101,
                 mu0=0.0, ke=2, Nbsq=0.0, kappa=0.0, b_amp=1.0,
                 b_seed=20260102, label="", track_slope=True,
                 mode="ctrl", g_coeff=1.0, t_on=0.75, t_off=2.15,
                 beta=0.0):
        from .physics import ShellForcing, ekman_mask, random_velocity_hat

        if scheme not in ("rk2_if", "rk3", "rk4"):
            raise ValueError("scheme must be 'rk2_if', 'rk3' or 'rk4'")
        self.grid = grid
        self.xp = grid.xp
        self.Ro = float(Ro)
        self.Re = float(Re)
        self.scheme = scheme
        self.T = float(T)
        self.dt = float(dt)
        self.f_cor = 1.0 / self.Ro
        self.nu = 1.0 / self.Re
        self.nsteps = int(round(self.T / self.dt))
        self.label = label or f"forced_ro{Ro}_re{Re}"
        # beta-plane: f(y) = f0 + β·y on the y axis (field axis 1).
        # y_j = j·(2π/N) is one correctly-rounded product of exact values
        # (2π/N is a power-of-two division), so the f profile is bit-
        # identical in the Julia engine; Coriolis enters only the rhs.
        self.beta = float(beta)
        if self.beta != 0.0:
            y_j = np.arange(grid.N, dtype=float) * (2.0 * math.pi / grid.N)
            f_1d = self.f_cor + self.beta * y_j
            self.f_b = self.xp.asarray(f_1d).reshape(1, grid.N, 1)
        else:
            self.f_b = None

        self.forcing = ShellForcing(grid, ksq_lo=ksq_lo_f, ksq_hi=ksq_hi_f,
                                    amp=force_amp, seed=force_seed)
        self.mu = ekman_mask(grid, float(mu0), int(ke))
        self.Nbsq = float(Nbsq)
        self.kappa = float(kappa)
        self.scalar_on = self.Nbsq > 0.0 or self.kappa > 0.0
        self.mu_max = float(self.xp.max(self.mu))

        # exact linear operators: νk² + μ(k) for momentum, κk² for the scalar
        lin_u = self.nu * grid.k2 + self.mu
        self.E_u = self.xp.exp(-(lin_u * self.dt)).astype(grid.cdtype)
        lin_b = self.kappa * grid.k2
        self.E_b = (self.xp.exp(-(lin_b * self.dt)).astype(grid.cdtype)
                    if self.scalar_on else None)

        from .initfields import init_taylor_green
        if ic == "tg":
            self.u_hat = init_taylor_green(grid)
        elif ic == "random":
            self.u_hat = random_velocity_hat(grid, ic_seed, ksq_hi=ksq_hi_ic)
        else:
            raise ValueError("ic must be 'tg' or 'random'")
        self.u_hat = grid.project_solenoidal(self.u_hat)
        self.b_hat = None
        if self.scalar_on:
            self.b_hat = self._random_scalar_hat(b_seed, b_amp)

        # phase-gyre brake (the same device as the dipole family): ctrl |
        # const_bkm | pulsed_bkm (| b_gyre), identical gate/alpha formulas
        self.mode = str(mode)
        self.g_coeff = float(g_coeff)
        self.t_on = float(t_on)
        self.t_off = float(t_off)
        self.ibkm = 0.0
        self.eps_gyre_cum = 0.0
        self.brake_diag = None
        self._fb_cache = None
        self.step = 0
        self.t = 0.0
        self.done = False
        self.track_slope = bool(track_slope)
        self.peak_omega = -1.0
        self.peak_u_hat = self.u_hat.copy()
        self.wall_seconds = 0.0
        self.ks_hist = {k: [] for k in
                        ("t", "E", "Omega", "wmax", "eps_nu", "eps_ek",
                         "eps_for", "B_flux", "var_b", "chi",
                         "I_BKM", "g_eff", "gyre_power", "gate_frac")}
        self.slope_alpha = None

    # ---------------------------------------------------------------- tools
    def _random_scalar_hat(self, seed, amp):
        """Portable random scalar on k² ≤ 9 (own splitmix stream)."""
        from .physics import splitmix64_next, unit01
        grid = self.grid
        b = grid.spectral_zeros()
        kh = grid.spectral_shape()[3]
        k1 = np.fft.fftfreq(grid.N, d=1.0 / grid.N)
        state = seed & 0xFFFFFFFFFFFFFFFF
        for kzi in range(kh if grid.fft_mode == "rfft" else grid.N // 2 + 1):
            kz = int(k1[kzi])
            for kyj in range(grid.N):
                ky = int(k1[kyj])
                for kxi in range(grid.N):
                    kx = int(k1[kxi])
                    k2i = kx * kx + ky * ky + kz * kz
                    if not (0 < k2i <= 9):
                        continue
                    if grid.fft_mode == "rfft" and (kz == 0 or kz == -(grid.N // 2)):
                        # one canonical representative per ±(kx,ky) pair
                        if not (kx > 0 or (kx == 0 and ky > 0)):
                            continue
                    state, z1 = splitmix64_next(state)
                    val = 2.0 * unit01(z1) - 1.0
                    b[0, kxi, kyj, kzi] = complex(val, 0.0)
                    if grid.fft_mode == "rfft" and (kz == 0 or kz == -(grid.N // 2)):
                        b[0, (-kxi) % grid.N, (-kyj) % grid.N, kzi] = complex(val, 0.0)
                    if grid.fft_mode == "full":
                        mx, my, mz = (-kxi) % grid.N, (-kyj) % grid.N, (-kzi) % grid.N
                        b[0, mx, my, mz] = complex(val, 0.0)
        if grid.fft_mode == "full":
            b[:, 0, 0, 0] = 0
        w = self.xp.asarray(self._plane_w())
        s = float(self.xp.sum(w * self.xp.abs(b[0]) ** 2)) / grid.N ** 6
        if s > 0:
            b *= amp / math.sqrt(s)
        return b

    def _plane_w(self):
        from .physics import plane_weights
        return plane_weights(self.grid)

    def _dot(self, a_hat, b_hat):
        """⟨a·b⟩ for real fields via Parseval (plane-weight aware); accepts
        single-component slices (e.g. u_hat[2:3])."""
        w = self.xp.asarray(self._plane_w())
        s = 0.0
        for c in range(min(a_hat.shape[0], b_hat.shape[0])):
            s += float(self.xp.sum(w * (self.xp.conj(a_hat[c]) * b_hat[c]).real))
        return s / self.grid.N ** 6

    # ------------------------------------------------------------- metrics
    def _metrics(self):
        grid, xp = self.grid, self.xp
        w_hat = grid.curl_hat(self.u_hat)
        u_r = grid.ifftn3(self.u_hat)
        w_r = grid.ifftn3(w_hat)
        w = xp.asarray(self._plane_w())
        energy = 0.5 * spectral_norm2(grid, self.u_hat)
        omega = 0.5 * spectral_norm2(grid, w_hat)
        wmax = float(xp.sqrt(xp.max(xp.sum(w_r * w_r, axis=0))))
        # scheme dissipation of the exact linear operator over one step:
        # (Σ|û|² − Σ|E û|²)/(2dt) — equals the physical 2νΩ+⟨μu²⟩ exactly
        # for the integrating-factor schemes and closes the KE budget
        p2_u = (xp.abs(self.u_hat[0]) ** 2 + xp.abs(self.u_hat[1]) ** 2
                + xp.abs(self.u_hat[2]) ** 2)
        eps_nu = float(xp.sum(w * p2_u * (1.0 - self.E_u.real))) \
            / (2.0 * self.dt * grid.N ** 6)
        ek = float(xp.sum(w * self.mu * p2_u)) / grid.N ** 6
        return u_r, w_r, w_hat, energy, omega, wmax, eps_nu, ek

    # ------------------------------------------------------- stage helpers
    def _rhs_u_hat(self, u_hat, u_r, w_r, b_r, f_brake=None):
        """Projected dealiased fft of the physical momentum rhs (no linear
        terms, no forcing); f_brake is the phase-gyre force (None = off)."""
        grid, xp = self.grid, self.xp
        r = xp.empty_like(u_r)
        ux, uy, uz = u_r[0], u_r[1], u_r[2]
        wx, wy, wz = w_r[0], w_r[1], w_r[2]
        f = self.f_b if self.beta != 0.0 else self.f_cor
        r[0] = uy * wz - uz * wy + f * uy
        r[1] = uz * wx - ux * wz - f * ux
        r[2] = ux * wy - uy * wx
        if self.Nbsq > 0.0 and b_r is not None:
            r[2] += b_r[0]  # + b ẑ coupling (active stratification), b is scalar slot 0
        if f_brake is not None:
            r[0] += f_brake[0]
            r[1] += f_brake[1]
            r[2] += f_brake[2]
        rh = grid.fftn3(r)
        grid.dealias_inplace(rh)
        grid.project_solenoidal(rh)
        return rh

    def _rhs_b_hat(self, b_hat, b_r, u_r):
        """Dealiased fft of −u·∇b − N² w (scalar rhs without κk²)."""
        grid = self.grid
        grad_hat = 1j * grid.kvec * b_hat[0][None]   # i k b̂, stacked (3,…) field
        grad_r = grid.ifftn3(grad_hat)
        adv = (u_r[0] * grad_r[0] + u_r[1] * grad_r[1] + u_r[2] * grad_r[2]
               + self.Nbsq * u_r[2])
        out = grid.spectral_zeros()   # keep the (3,·) container: a bare 3-D
        out[0] = -grid.fftn3(adv)     # array would broadcast into ALL slots
        grid.dealias_inplace(out)
        return out

    # --------------------------------------------------------------- step
    def step_once(self):
        grid, xp = self.grid, self.xp
        t = self.step * self.dt
        self.t = t
        step = self.step
        u_r, w_r, w_hat, E, omega, wmax, eps_nu, eps_ek = self._metrics()
        b_r = grid.ifftn3(self.b_hat) if self.scalar_on else None
        B_flux = self._dot(self.u_hat[2:3], self.b_hat) if self.scalar_on else 0.0
        var_b = spectral_norm2(grid, self.b_hat) if self.scalar_on else 0.0
        chi = 0.0
        w = xp.asarray(self._plane_w())
        if self.scalar_on:
            # scheme dissipation of κk² over one step (exact for the
            # integrating-factor linear part; closes the b² budget)
            p2_b = w * xp.abs(self.b_hat[0]) ** 2
            chi = float(xp.sum(p2_b * (1.0 - self.E_b.real ** 2))) \
                / (2.0 * self.dt * grid.N ** 6)
        f_hat = self.forcing.forcing_hat(step)
        eps_for = self._dot(self.u_hat, f_hat)

        # phase-gyre diagnostics on the dipole cadence: the trapezoids start
        # at step 1 (hist[0] carries gyre_power = 0), the step-0 force is
        # evaluated later in the stepping section
        gyre_power = 0.0
        g_eff_now = 0.0
        self.brake_diag = None
        fb_t = None
        if step > 0:
            from .rhs import eval_brake_only
            prev_wmax = self.ks_hist["wmax"][-1]
            self.ibkm += 0.5 * (prev_wmax + wmax) * self.dt
            fb_t, gyre_power, g_eff_now, _, self.brake_diag = eval_brake_only(
                grid, u_r, w_r, self.f_cor, self.g_coeff, self.mode, t,
                self.t_on, self.t_off)
            self.eps_gyre_cum += gyre_power * self.dt

        E_r = float(E)
        self.ks_hist["t"].append(_r(t, R4))
        self.ks_hist["E"].append(_r(E_r, R5))
        self.ks_hist["Omega"].append(_r(omega, R5))
        self.ks_hist["wmax"].append(_r(wmax, R5))
        if omega > self.peak_omega:
            self.peak_omega = omega
            self.peak_u_hat = self.u_hat.copy()
        self.ks_hist["eps_nu"].append(_r(eps_nu, R6))
        self.ks_hist["eps_ek"].append(_r(eps_ek, R6))
        self.ks_hist["eps_for"].append(_r(eps_for, R6))
        self.ks_hist["B_flux"].append(_r(B_flux, R6))
        self.ks_hist["var_b"].append(_r(var_b, R5))
        self.ks_hist["chi"].append(_r(chi, R6))
        self.ks_hist["I_BKM"].append(_r(self.ibkm, R5))
        self.ks_hist["g_eff"].append(_r(g_eff_now, R4))
        self.ks_hist["gyre_power"].append(_r(gyre_power, R6))
        gd = self.brake_diag or {}
        self.ks_hist["gate_frac"].append(_r(gd.get("gate_frac", 0.0), R4))

        if step == self.nsteps:
            self.done = True
            return

        if fb_t is None:  # step 0: brake force for the first stage
            from .rhs import eval_brake_only
            fb_t, _, _, _, _ = eval_brake_only(
                grid, u_r, w_r, self.f_cor, self.g_coeff, self.mode, t,
                self.t_on, self.t_off)
        F = f_hat
        k1u = self._rhs_u_hat(self.u_hat, u_r, w_r, b_r, fb_t) + F
        k1b = self._rhs_b_hat(self.b_hat, b_r, u_r) if self.scalar_on else None

        if self.scheme == "rk2_if":
            Eu = self.E_u
            u_pred = (self.u_hat + self.dt * k1u) * Eu[None]
            grid.project_solenoidal(u_pred)
            w_pred_hat = grid.curl_hat(u_pred)
            u_pred_r = grid.ifftn3(u_pred)
            w_pred_r = grid.ifftn3(w_pred_hat)
            b_pred = None
            if self.scalar_on:
                b_pred = (self.b_hat + self.dt * k1b) * self.E_b[None]
                b_pred_r = grid.ifftn3(b_pred)
            else:
                b_pred_r = None
            from .rhs import eval_brake_only
            fb2, _, _, _, _ = eval_brake_only(grid, u_pred_r, w_pred_r,
                                              self.f_cor, self.g_coeff,
                                              self.mode, t + self.dt,
                                              self.t_on, self.t_off)
            k2u = self._rhs_u_hat(u_pred, u_pred_r, w_pred_r, b_pred_r, fb2) + F
            self.u_hat = self.u_hat * Eu[None] + 0.5 * self.dt * (k1u * Eu[None] + k2u)
            grid.project_solenoidal(self.u_hat)
            if self.scalar_on:
                k2b = self._rhs_b_hat(b_pred, b_pred_r, u_pred_r)
                self.b_hat = self.b_hat * self.E_b[None] + 0.5 * self.dt * (
                    k1b * self.E_b[None] + k2b)
            self.step += 1
            return

        # rk3 / rk4 in integrating-factor form: the exact linear operator
        # νk²+μ / κk² acts between the stages (stages live in the scaled
        # variables Y = e^{−Ls}u), the nonlinear+forcing part is classical
        # RK3/RK4 — the standard spectral-DNS treatment of stiff diffusion
        E_u, E_b = self.E_u, self.E_b
        Eih_u = self.xp.sqrt(E_u)          # e^{+lin_u dt/2}
        Eih_b = self.xp.sqrt(E_b) if self.scalar_on else None

        from .rhs import eval_brake_only

        def G_u(Uu, Ub, Es_u, Ei_u, tt):
            # u stages carry their own factor; the (optional) scalar state is
            # advanced with the SCALAR half-step factor Eih_b; the brake is
            # evaluated at the stage time (the dipole rk3/rk4 convention)
            u_st = Es_u[None] * Uu
            b_st = Eih_b[None] * Ub if self.scalar_on else None
            u_r_s = grid.ifftn3(u_st)
            w_r_s = grid.ifftn3(grid.curl_hat(u_st))
            b_r_s = grid.ifftn3(b_st) if self.scalar_on else None
            fb_s, _, _, _, _ = eval_brake_only(grid, u_r_s, w_r_s, self.f_cor,
                                               self.g_coeff, self.mode, tt,
                                               self.t_on, self.t_off)
            ru = self._rhs_u_hat(u_st, u_r_s, w_r_s, b_r_s, fb_s) + F
            return Ei_u[None] * grid.project_solenoidal(ru)

        def G_b(Ub, Uu, Es_u, Ei_u):
            # momentum half-step factor Es_u drives u_st; the scalar stages
            # with its own Eih_b (the k b rhs is evaluated there)
            u_st = Es_u[None] * Uu
            b_st = Eih_b[None] * Ub
            u_r_s = grid.ifftn3(u_st)
            rb = self._rhs_b_hat(b_st, grid.ifftn3(b_st), u_r_s)
            return (1.0 / Eih_b)[None] * rb

        # scaled variables: Y(0) = u_n (the exponential acts between stages),
        # state after the step: u_{n+1} = E_u · Y(dt)
        U = self.u_hat
        B = self.b_hat if self.scalar_on else None
        one = self.xp.ones_like(E_u)

        # G_u/G_b accept b=None when the scalar is off
        so = self.scalar_on

        if self.scheme == "rk3":  # 3-stage, stage times 0, dt, dt/2
            k1u = G_u(U, B, one, one, t)
            k1b = G_b(B, U, one, one) if so else None
            Bu2 = B + self.dt * k1b if so else None
            k2u = G_u(U + self.dt * k1u, Bu2, E_u, 1.0 / E_u, t + self.dt)
            k2b = G_b(Bu2, U + self.dt * k1u, E_u, 1.0 / E_u) if so else None
            Bu3 = B + 0.25 * self.dt * (k1b + k2b) if so else None
            k3u = G_u(U + 0.25 * self.dt * (k1u + k2u), Bu3, Eih_u, 1.0 / Eih_u,
                      t + 0.5 * self.dt)
            k3b = G_b(Bu3, U + 0.25 * self.dt * (k1u + k2u), Eih_u, 1.0 / Eih_u) if so else None
            self.u_hat = E_u[None] * (U + (self.dt / 6.0) * (k1u + k2u + 2.0 * k3u))
            if so:
                self.b_hat = E_b[None] * (B + (self.dt / 6.0) * (k1b + k2b + 2.0 * k3b))
        else:  # rk4: stage times 0, dt/2, dt/2, dt
            k1u = G_u(U, B, one, one, t)
            k1b = G_b(B, U, one, one) if so else None
            Bu2 = B + 0.5 * self.dt * k1b if so else None
            k2u = G_u(U + 0.5 * self.dt * k1u, Bu2, Eih_u, 1.0 / Eih_u,
                      t + 0.5 * self.dt)
            k2b = G_b(Bu2, U + 0.5 * self.dt * k1u, Eih_u, 1.0 / Eih_u) if so else None
            Bu3 = B + 0.5 * self.dt * k2b if so else None
            k3u = G_u(U + 0.5 * self.dt * k2u, Bu3, Eih_u, 1.0 / Eih_u,
                      t + 0.5 * self.dt)
            k3b = G_b(Bu3, U + 0.5 * self.dt * k2u, Eih_u, 1.0 / Eih_u) if so else None
            Bu4 = B + self.dt * k3b if so else None
            k4u = G_u(U + self.dt * k3u, Bu4, E_u, 1.0 / E_u, t + self.dt)
            k4b = G_b(Bu4, U + self.dt * k3u, E_u, 1.0 / E_u) if so else None
            self.u_hat = E_u[None] * (U + (self.dt / 6.0) * (
                k1u + 2.0 * k2u + 2.0 * k3u + k4u))
            if so:
                self.b_hat = E_b[None] * (B + (self.dt / 6.0) * (
                    k1b + 2.0 * k2b + 2.0 * k3b + k4b))
        grid.project_solenoidal(self.u_hat)
        self.step += 1

    def run_all(self):
        import time as _time
        t0 = _time.perf_counter()
        while not self.done:
            self.step_once()
        self.wall_seconds = _time.perf_counter() - t0
        return self

    # ------------------------------------------------------------- summary
    def finish(self):
        from .physics import fit_slope
        h = self.ks_hist
        n = len(h["E"])
        q = max(1, n // 4)

        def _mean(key):
            vals = h[key][n - q:]
            return sum(vals) / len(vals)

        # budget residuals on the sampled cadence
        def _res(keys_lin):
            out = []
            E = h["E"]
            dt = self.dt
            for i in range(1, n):
                lhs = (E[i] - E[i - 1]) / dt
                expected = 0.0
                for key, sign in keys_lin:
                    expected += sign * 0.5 * (h[key][i] + h[key][i - 1])
                out.append(abs(lhs - expected))
            return out

        res_ke = _res([("B_flux", 1.0), ("eps_nu", -1.0),
                       ("eps_for", 1.0), ("gyre_power", -1.0)])
        if self.scalar_on:
            VB = h["var_b"]
            res_b = []
            for i in range(1, n):
                lhs = (VB[i] - VB[i - 1]) / self.dt
                expected = -2.0 * self.Nbsq * 0.5 * (h["B_flux"][i] + h["B_flux"][i - 1]) \
                    - (h["chi"][i] + h["chi"][i - 1])
                res_b.append(abs(lhs - expected))
            res_tot = []
            # total energy uses E + var_b/(2N²) — residual over combined budget
            if self.Nbsq > 0.0:
                for i in range(1, n):
                    TE0 = h["E"][i - 1] + h["var_b"][i - 1] / (2.0 * self.Nbsq)
                    TE1 = h["E"][i] + h["var_b"][i] / (2.0 * self.Nbsq)
                    lhs = (TE1 - TE0) / self.dt
                    expected = -0.5 * (h["eps_nu"][i] + h["eps_nu"][i - 1]) \
                        + 0.5 * (h["eps_for"][i] + h["eps_for"][i - 1]) \
                        - 0.5 * (h["gyre_power"][i] + h["gyre_power"][i - 1]) \
                        - 0.5 * (h["chi"][i] + h["chi"][i - 1]) / self.Nbsq
                    res_tot.append(abs(lhs - expected))
                res_tot = (sum(res_tot) / len(res_tot)) if res_tot else 0.0
            else:
                res_tot = (sum(res_b) / len(res_b)) if res_b else 0.0
            res_b = (sum(res_b) / len(res_b)) if res_b else 0.0
        else:
            res_b = None
            res_tot = (sum(res_ke) / len(res_ke)) if res_ke else 0.0
        res_ke = (sum(res_ke) / len(res_ke)) if res_ke else 0.0

        ks, ek_last = self.grid.energy_spectrum(self.u_hat)
        if self.track_slope:
            k_lo = max(2.0, self.grid.N / 8.0)
            k_hi = min(self.grid.kmax, 3.0 * self.grid.N / 8.0)
            self.slope_alpha, _n = fit_slope(ks, ek_last, k_lo, k_hi)

        return {
            "family": self.family,
            "label": self.label,
            "scheme": self.scheme,
            "fft": self.grid.fft_mode,
            "dealias": self.grid.dealias_mode,
            "Ro": self.Ro, "Re": self.Re,
            "f_star": _r(self.f_cor, R4),
            "beta": self.beta,
            "mode": self.mode,
            "g_coeff": 0.0 if self.mode == "ctrl" else 1.0,
            "t_on": self.t_on if self.mode == "pulsed_bkm" else None,
            "t_off": self.t_off if self.mode == "pulsed_bkm" else None,
            "I_BKM": _r(self.ibkm, R5),
            "eps_gyre_cum": _r(self.eps_gyre_cum, R6),
            "g_eff_max": _r(max(self.ks_hist["g_eff"]), R4),
            "Nbsq": self.Nbsq, "kappa": self.kappa, "mu0": float(self.xp.max(self.mu)),
            "force_amp": self.forcing.amp,
            "force_seed": self.forcing.seed,
            "nmodes_f": self.forcing.nmodes,
            "N": self.grid.N,
            "E_final": h["E"][-1],
            "E_mean_last_q": _r(_mean("E"), R5),
            "Omega_mean_last_q": _r(_mean("Omega"), R5),
            "wmax_peak": _r(max(h["wmax"]), R5),
            "eps_nu_mean": _r(_mean("eps_nu"), R6),
            "eps_ek_mean": _r(_mean("eps_ek"), R6),
            "eps_for_mean": _r(_mean("eps_for"), R6),
            "B_flux_mean": _r(_mean("B_flux"), R6),
            "var_b_final": h["var_b"][-1],
            "chi_mean": _r(_mean("chi"), R6),
            "budget_ke_rms": _r(res_ke, 1000.0),
            "budget_b_rms": None if res_b is None else _r(res_b, 1000.0),
            "budget_tot_rms": None if res_tot is None else _r(res_tot, 1000.0),
            "slope_alpha": None if self.slope_alpha is None or self.slope_alpha != self.slope_alpha
                            else _r(self.slope_alpha, 100.0),
            "spectrum": {"k": ks, "E_k": ek_last},
            "wall_seconds": _r(self.wall_seconds, 100.0),
            "timeseries": self.ks_hist,
        }


def spectral_norm2(grid, f_hat):
    """⟨|f|²⟩ with rfft plane weights (needs physics.plane_weights)."""
    from .physics import plane_weights
    xp = grid.xp
    w = xp.asarray(plane_weights(grid))
    s = float(xp.sum(w * (xp.abs(f_hat[0]) ** 2 + xp.abs(f_hat[1]) ** 2
                          + xp.abs(f_hat[2]) ** 2)))
    return s / grid.N ** 6


def make_run(grid, family, **opts):
    if family == "dipole":
        return DipoleRun(grid, **opts)
    if family == "taylor_green":
        return TaylorGreenRun(grid, **opts)
    if family == "forced_boussinesq":
        return ForcedBoussinesqRun(grid, **opts)
    raise ValueError(f"unknown family {family!r}")
