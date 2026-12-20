# pygyre.rhs — right-hand sides of both families and the phase-gyre brake.
#
# Dipole (velocity-space, rotational form, exact port of `evalRhs`):
#   r = u×ω + f*(u_y, −u_x, 0) − g·gate·(α_brake·drag + α_defl·(ẑ×ω))
#   gate = clip((|ω| − 0.52·c_bkm)/(0.48·c_bkm + 1e-8), 0, 1)
#   α_defl = 0.18·(1 + 0.15·min(f*, 4)),  α_brake = 0.14·max(1, |ω|∞/c_bkm)
#   drag = u, or B_θ[u] (rotation about the local vorticity axis) in b_gyre
#   gyre_power = −⟨u·F⟩
#   pulsed window [t_on, t_off] with 0.15 edge ramps; const_bkm g_eff = g.
#
# Taylor–Green (vorticity-space, exact port of `rhsTG`/`rk4TG`):
#   rhs_hat = Leray(fftn(u×ω)·dealias) − ν k² û,  classical RK4 stepping,
#   kick = Leray(fftn(B_θ[u])·dealias) — the archived pulse operator.

from __future__ import annotations

import math

import numpy as np

from .spectral import C_BKM, THETA_B

try:  # optional JIT fast path for the pointwise brake (CPU, --fast-rhs)
    from numba import njit, prange

    _HAS_NUMBA = True
except Exception:  # pragma: no cover
    njit = None
    prange = None
    _HAS_NUMBA = False


def _brake_g_eff(mode, g_coeff, t, t_on, t_off):
    if mode in ("const_bkm", "b_gyre"):
        return g_coeff
    if mode == "pulsed_bkm" and t_on <= t <= t_off:
        edge = 0.15
        ramp_in = min(max((t - t_on) / edge, 0.0), 1.0)
        ramp_out = min(max((t_off - t) / edge, 0.0), 1.0)
        return g_coeff * min(ramp_in, ramp_out)
    return 0.0


if _HAS_NUMBA:

    @njit(parallel=True, cache=True, fastmath=False)
    def _rhs_kernel(u, w, f_cor, g_eff, gate_denom, gate_off, alpha_brake,
                    alpha_defl, theta_b, b_phase, out):
        """Exact per-cell port of the archived brake loop (numba parallel)."""
        n = u.shape[1]
        gyre_sum = 0.0
        brake_fx = 0.0
        brake_fy = 0.0
        gated = 0
        for idx in prange(n):
            ux = u[0, idx]; uy = u[1, idx]; uz = u[2, idx]
            wx = w[0, idx]; wy = w[1, idx]; wz = w[2, idx]
            r0 = uy * wz - uz * wy + f_cor * uy
            r1 = uz * wx - ux * wz - f_cor * ux
            r2 = ux * wy - uy * wx
            wmag = math.sqrt(wx * wx + wy * wy + wz * wz)
            gate = min(max((wmag - gate_off) / gate_denom, 0.0), 1.0)
            if gate > 0.0:
                d0 = ux; d1 = uy; d2 = uz
                if b_phase:
                    udotw = (ux * wx + uy * wy + uz * wz) / max(wmag * wmag, 1e-300)
                    px = ux - wx * udotw; py = uy - wy * udotw; pz = uz - wz * udotw
                    ct = math.cos(theta_b); st = math.sin(theta_b)
                    d0 = wx * udotw + px * ct - py * st
                    d1 = wy * udotw + py * ct + px * st
                    d2 = wz * udotw + pz * ct
                common = -g_eff * gate
                fg0 = common * (alpha_brake * d0 + alpha_defl * (-wy))
                fg1 = common * (alpha_brake * d1 + alpha_defl * (+wx))
                fg2 = common * (alpha_brake * d2)
                r0 += fg0; r1 += fg1; r2 += fg2
                gyre_sum += ux * fg0 + uy * fg1 + uz * fg2
                brake_fx += fg0; brake_fy += fg1
                gated += 1
            out[0, idx] = r0; out[1, idx] = r1; out[2, idx] = r2
        return gyre_sum, brake_fx, brake_fy, gated


def eval_rhs_fast(grid, u_r, w_r, f_cor, g_coeff, mode, t, t_on, t_off):
    """numba-parallel eval_rhs (CPU only, exact same math as eval_rhs).
    Activated by runs/clis via fast_rhs=True when numba is available."""
    xp = grid.xp
    if grid.backend != "cpu" or not _HAS_NUMBA:
        return eval_rhs(grid, u_r, w_r, f_cor, g_coeff, mode, t, t_on, t_off)
    g_eff = _brake_g_eff(mode, g_coeff, t, t_on, t_off)
    brake_on = g_eff > 1e-6
    b_phase = mode == "b_gyre"
    wmag = xp.sqrt(w_r[0] ** 2 + w_r[1] ** 2 + w_r[2] ** 2)
    wmax = float(xp.max(wmag))
    if not brake_on:
        r = xp.empty_like(u_r)
        r[0] = u_r[1] * w_r[2] - u_r[2] * w_r[1] + f_cor * u_r[1]
        r[1] = u_r[2] * w_r[0] - u_r[0] * w_r[2] - f_cor * u_r[0]
        r[2] = u_r[0] * w_r[1] - u_r[1] * w_r[0]
        return r, 0.0, g_eff, wmax, None
    alpha_defl = 0.18 * (1.0 + 0.15 * min(f_cor, 4.0))
    alpha_brake = 0.14 * max(1.0, wmax / C_BKM)
    u_f = xp.ascontiguousarray(u_r).reshape(3, -1)
    w_f = xp.ascontiguousarray(w_r).reshape(3, -1)
    out = xp.empty_like(u_f)
    gyre_sum, brake_fx, brake_fy, gated = _rhs_kernel(
        u_f, w_f, f_cor, g_eff, 0.48 * C_BKM + 1e-8, 0.52 * C_BKM,
        alpha_brake, alpha_defl, THETA_B, b_phase, out)
    r = out.reshape(3, grid.N, grid.N, grid.N)
    n3 = grid.N3
    gyre_power = -float(gyre_sum) / n3
    diag = {"fx": float(brake_fx) / n3, "fy": float(brake_fy) / n3,
            "gate_frac": float(gated) / n3}
    return r, gyre_power, g_eff, wmax, diag


def spectral_rhs_dipole(grid, u_hat, nu, f_cor, g_coeff, mode, t, t_on, t_off):
    """Total spectral RHS for the rk3/rk4 schemes:
    Leray(dealias(fft(N(u)))) − νk²û (viscosity after projection, as the
    archived Taylor–Green rhs; RK4 stable since dt·ν·k²_max ≪ 2.8)."""
    u_r = grid.ifftn3(u_hat)
    w_r = grid.ifftn3(grid.curl_hat(u_hat))
    rhs, gyre_power, g_eff, wmax, diag = eval_rhs(
        grid, u_r, w_r, f_cor, g_coeff, mode, t, t_on, t_off)
    rh = grid.fftn3(rhs.astype(grid.cdtype))
    grid.dealias_inplace(rh)
    grid.project_solenoidal(rh)
    rh -= nu * grid.k2.astype(grid.cdtype) * u_hat
    return rh, gyre_power, g_eff, wmax, diag


def eval_rhs(grid, u_r, w_r, f_cor, g_coeff, mode, t, t_on, t_off):
    """Physical-space dipole RHS. Returns (rhs, gyre_power, g_eff, wmax, brake_diag).

    u_r, w_r: real (3,N,N,N).  brake_diag: dict or None (live θ_b dial).
    """
    xp = grid.xp
    g_eff = _brake_g_eff(mode, g_coeff, t, t_on, t_off)
    brake_on = g_eff > 1e-6
    b_phase = mode == "b_gyre"

    ux, uy, uz = u_r[0], u_r[1], u_r[2]
    wx, wy, wz = w_r[0], w_r[1], w_r[2]

    wmag = xp.sqrt(wx * wx + wy * wy + wz * wz)
    wmax = float(xp.max(wmag)) if hasattr(xp, "asarray") else float(wmag.max())

    r = xp.empty_like(u_r)
    r[0] = uy * wz - uz * wy + f_cor * uy
    r[1] = uz * wx - ux * wz - f_cor * ux
    r[2] = ux * wy - uy * wx

    if not brake_on:
        return r, 0.0, g_eff, wmax, None

    alpha_defl = 0.18 * (1.0 + 0.15 * min(f_cor, 4.0))
    alpha_brake = 0.14 * max(1.0, wmax / C_BKM)
    gate = xp.clip((wmag - 0.52 * C_BKM) / (0.48 * C_BKM + 1e-8), 0.0, 1.0)
    gated_mask = gate > 0.0

    if b_phase:
        # B_θ[u] = u_∥ + u_⊥ cosθ_b + (ẑ×u_⊥) sinθ_b,  u_∥ = ((u·ω)/|ω|²)·ω
        wm2 = xp.maximum(wmag * wmag, 1e-300)
        udotw = (ux * wx + uy * wy + uz * wz) / wm2
        px = ux - wx * udotw
        py = uy - wy * udotw
        pz = uz - wz * udotw
        ct = math.cos(grid.THETA_B)
        st = math.sin(grid.THETA_B)
        drag = xp.empty_like(u_r)
        drag[0] = wx * udotw + px * ct - py * st
        drag[1] = wy * udotw + py * ct + px * st
        drag[2] = wz * udotw + pz * ct
    else:
        drag = u_r

    f_full = xp.empty_like(u_r)
    f_full[0] = alpha_brake * drag[0] + alpha_defl * (-wy)
    f_full[1] = alpha_brake * drag[1] + alpha_defl * (+wx)
    f_full[2] = alpha_brake * drag[2]
    f_full *= (-g_eff * gate)[None]

    r += f_full
    gyre_power = -float(xp.sum(ux * f_full[0] + uy * f_full[1] + uz * f_full[2])) / grid.N3
    brake_diag = {
        "fx": float(xp.sum(f_full[0])) / grid.N3,
        "fy": float(xp.sum(f_full[1])) / grid.N3,
        "gate_frac": float(xp.count_nonzero(gated_mask)) / grid.N3,
    }
    return r, gyre_power, g_eff, wmax, brake_diag


def eval_brake_only(grid, u_r, w_r, f_cor, g_coeff, mode, t, t_on, t_off):
    """Brake-only evaluation for the extra families (forced/stratified):
    identical gate/alpha/drag formulas to eval_rhs, but the force is
    returned separately so the caller adds it on top of its own buoyancy
    rhs. Returns (f_brake, gyre_power, g_eff, wmax, brake_diag)."""
    xp = grid.xp
    g_eff = _brake_g_eff(mode, g_coeff, t, t_on, t_off)
    brake_on = g_eff > 1e-6
    b_phase = mode == "b_gyre"
    ux, uy, uz = u_r[0], u_r[1], u_r[2]
    wx, wy, wz = w_r[0], w_r[1], w_r[2]
    wmag = xp.sqrt(wx * wx + wy * wy + wz * wz)
    wmax = float(xp.max(wmag))
    f_full = xp.zeros_like(u_r)
    if not brake_on:
        return f_full, 0.0, g_eff, wmax, None
    alpha_defl = 0.18 * (1.0 + 0.15 * min(f_cor, 4.0))
    alpha_brake = 0.14 * max(1.0, wmax / C_BKM)
    gate = xp.clip((wmag - 0.52 * C_BKM) / (0.48 * C_BKM + 1e-8), 0.0, 1.0)
    gated_mask = gate > 0.0
    if b_phase:
        wm2 = xp.maximum(wmag * wmag, 1e-300)
        udotw = (ux * wx + uy * wy + uz * wz) / wm2
        px = ux - wx * udotw
        py = uy - wy * udotw
        pz = uz - wz * udotw
        ct = math.cos(grid.THETA_B)
        st = math.sin(grid.THETA_B)
        drag0 = wx * udotw + px * ct - py * st
        drag1 = wy * udotw + py * ct + px * st
        drag2 = wz * udotw + pz * ct
    else:
        drag0, drag1, drag2 = ux, uy, uz
    f_full[0] = alpha_brake * drag0 + alpha_defl * (-wy)
    f_full[1] = alpha_brake * drag1 + alpha_defl * (+wx)
    f_full[2] = alpha_brake * drag2
    f_full *= (-g_eff * gate)[None]
    gyre_power = -float(xp.sum(ux * f_full[0] + uy * f_full[1] + uz * f_full[2])) / grid.N3
    brake_diag = {
        "fx": float(xp.sum(f_full[0])) / grid.N3,
        "fy": float(xp.sum(f_full[1])) / grid.N3,
        "gate_frac": float(xp.count_nonzero(gated_mask)) / grid.N3,
    }
    return f_full, gyre_power, g_eff, wmax, brake_diag


# ------------------------------------------------------------------ TG family
def rhs_tg(grid, u_hat, nu):
    """Vorticity-space archived RHS: Leray(fft(u×ω)·dealias) − ν k² û."""
    xp = grid.xp
    u_hat_d = u_hat * grid._dealias_f
    u_r = grid.ifftn3(u_hat_d)
    w_hat = grid.curl_hat(u_hat_d)
    w_r = grid.ifftn3(w_hat)

    nl = xp.empty_like(u_r)
    nl[0] = u_r[1] * w_r[2] - u_r[2] * w_r[1]
    nl[1] = u_r[2] * w_r[0] - u_r[0] * w_r[2]
    nl[2] = u_r[0] * w_r[1] - u_r[1] * w_r[0]

    nl = grid.fftn3(nl.astype(grid.cdtype))
    grid.dealias_inplace(nl)
    grid.project_solenoidal(nl)
    nl -= nu * grid.k2.astype(grid.cdtype) * u_hat
    return nl


def rk4_tg(grid, u_hat, dt, nu):
    """Classical RK4 step of rhs_tg (as archived, no integrating factor)."""
    k1 = rhs_tg(grid, u_hat, nu)
    k2 = rhs_tg(grid, u_hat + (0.5 * dt) * k1, nu)
    k3 = rhs_tg(grid, u_hat + (0.5 * dt) * k2, nu)
    k4 = rhs_tg(grid, u_hat + dt * k3, nu)
    return u_hat + (dt / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def apply_b_rotation(grid, u_hat, theta):
    """Rotate u about the local vorticity axis by θ (the kick operator)."""
    xp = grid.xp
    u_r = grid.ifftn3(u_hat)
    w_r = grid.ifftn3(grid.curl_hat(u_hat))

    wm = xp.sqrt(xp.sum(w_r * w_r, axis=0))
    safe_wm = xp.maximum(wm, 1e-30)
    axis = w_r / safe_wm[None]
    dot = xp.sum(u_r * axis, axis=0)
    perp = u_r - axis * dot[None]
    cross = xp.cross(axis, perp, axis=0)
    ct = math.cos(theta)
    st = math.sin(theta)
    rot = perp * ct + cross * st + axis * dot[None]
    # where |ω| == 0 the archive leaves u unchanged
    rot = xp.where(wm[None] > 1e-30, rot, u_r)

    out = grid.fftn3(rot.astype(grid.cdtype))
    grid.dealias_inplace(out)
    grid.project_solenoidal(out)
    return out
