# GyreLab.jl — the Julia engine of the Phase Gyre Atlas 3D laboratory.
#
# A faithful Julia port of Cyclone_3D_lab/src/dns_solver.js (and therefore
# of simulate_dns.py), verified against the same pinned ledgers as pygyre:
#   * 3-D pseudo-spectral incompressible rotating Navier–Stokes, f-plane,
#     2/3 dealiasing (sharp per-axis cube), RK2-Heun + exact viscous
#     integrating factor (dipole) / classical RK4 (Taylor–Green),
#   * the adaptive phase-gyre BKM brake: ctrl / const_bkm / pulsed_bkm and
#     the B_θ deflection kick with θ_b = arcsin(1/(4π+2√3)),
#   * the archived Math.round bookkeeping (jsround) so ledgers match.
#
# Upgrades over the browser engine: N is a parameter (any power of two),
# FFTW plans with threads (FFTW.set_num_threads!), batched 3-component
# transforms, checkpoints (.npz-compatible raw + manifest), ParaView .vti,
# metrics CSV + summary JSON, and the archive forecast (surrogate/scaling/
# Q-R guard) reading data/forecast_dataset.json.
module GyreLab

using FFTW
using JSON
using Printf
using Statistics
using LinearAlgebra

export GyreGrid, DipoleRun, TaylorGreenRun, ForcedBoussinesqRun, run_all!,
       step_once!, finish_summary,
       checkpoint!, GyreForecaster, surrogate, scaling, qr_guard, add_run!,
       protocol_sweep, write_vti, metrics_csv, save_summary_json, jsround,
       THETA_B, C_BKM, vorticity_physical, ShellForcing, forcing_hat,
       random_velocity_hat, plane_weights, ekman_mask, fit_slope

const THETA_B = asin(1.0 / (4.0 * π + 2.0 * sqrt(3.0)))
const C_BKM = 3.2
const TWO_PI = 2.0 * π

jsround(x::Real, m::Integer) = floor(x * m + 0.5) / m

# ----------------------------------------------------------------- grid
mutable struct GyreGrid
    N::Int
    N3::Int
    fft::Symbol                 # :full (archived) | :rfft (half spectrum)
    dealias_mode::String        # "cube" (archived) | "hou_li"
    kx::Array{Int,3}
    ky::Array{Int,3}
    kz::Array{Int,3}
    k2::Array{Float64,3}
    dealias::Array{Float64,3}   # binary mask (cube) or Hou–Li σ(k)
    pfft
    pifft
    kvec::Array{Int,4}          # stacked (3,N,N,kh) wavenumbers
    kmax::Float64               # sharp 2/3 cutoff N/3
    pfft1                       # lazy single-field plans (3-D scalar arrays)
    pifft1
end

"""
    GyreGrid(N; threads=true, fft=:full, dealias="cube")

Spectral grid N³. `fft=:rfft` uses real-to-complex transforms (half the
work and memory, mathematically identical for real fields); `fft=:full`
keeps the archived complex path. `dealias="hou_li"` applies the exponential
36th-order Hou–Li filter σ(k) = exp(−36(|k|/k_N)³⁶) inside the archived
2/3-cube support instead of the binary mask.
"""
function GyreGrid(N::Integer; threads::Bool=true, fft::Symbol=:full,
                  dealias::String="cube")
    threads && FFTW.set_num_threads(max(1, Threads.nthreads()))
    # fftfreq(N)*N integers, 1-based Julia: [0, 1, ..., N/2-1, -N/2, ..., -1]
    k1 = [i - 1 < N ÷ 2 ? i - 1 : i - 1 - N for i in 1:N]
    kmax = N / 3.0
    kh = fft === :rfft ? N ÷ 2 + 1 : N
    kx = zeros(Int, N, N, kh); ky = similar(kx); kz = similar(kx)
    k2 = zeros(Float64, N, N, kh)
    kmag = zeros(Float64, N, N, kh)
    mask = zeros(Float64, N, N, kh)
    for k in 1:kh, j in 1:N, i in 1:N
        kxv = k1[i]; kyv = k1[j]; kzv = k1[k]
        kx[i, j, k] = kxv; ky[i, j, k] = kyv; kz[i, j, k] = kzv
        k2[i, j, k] = kxv^2 + kyv^2 + kzv^2
        kmag[i, j, k] = sqrt(k2[i, j, k])
        cube = abs(kxv) <= kmax && abs(kyv) <= kmax && abs(kzv) <= kmax
        mask[i, j, k] = if cube
            dealias == "hou_li" ? exp(-36.0 * (kmag[i, j, k] / (N / 2.0))^36) : 1.0
        else
            0.0
        end
    end
    if fft === :rfft
        dummyr = zeros(3, N, N, N)
        # AbstractFFTs halves the FIRST axis of the region — list 4 first so
        # the stored half axis is kz (the same layout as the pygyre port)
        pr = FFTW.plan_rfft(dummyr, (4, 2, 3); flags=FFTW.MEASURE)
        dummyh = pr * dummyr
        pir = FFTW.plan_irfft(dummyh, N, (4, 2, 3); flags=FFTW.MEASURE)
        kvec = cat(reshape(kx, 1, N, N, kh), reshape(ky, 1, N, N, kh),
                   reshape(kz, 1, N, N, kh); dims=1)
        GyreGrid(N, N^3, fft, dealias, kx, ky, kz, k2, mask, pr, pir, kvec, kmax, nothing, nothing)
    else
        dummy = zeros(ComplexF64, 3, N, N, N)
        pfft = FFTW.plan_fft!(dummy, 2:4; flags=FFTW.MEASURE)
        pifft = FFTW.plan_ifft!(dummy, 2:4; flags=FFTW.MEASURE)
        kvec = cat(reshape(kx, 1, N, N, kh), reshape(ky, 1, N, N, kh),
                   reshape(kz, 1, N, N, kh); dims=1)
        GyreGrid(N, N^3, fft, dealias, kx, ky, kz, k2, mask, pfft, pifft, kvec, kmax, nothing, nothing)
    end
end

spectral_shape(g::GyreGrid) = (3, g.N, g.N, size(g.k2, 3))
mk3(g::GyreGrid) = zeros(ComplexF64, spectral_shape(g))

# unified out-of-place transforms (real physical ⇄ spectral)
# both 4-D batched (3,·) and 3-D single (·) fields are accepted
_realf(f) = f isa Array{Float64,4} ? f : real.(f)
function fft3(g::GyreGrid, f)
    if ndims(f) == 3
        if g.pfft1 === nothing
            g.pfft1 = g.fft === :rfft ?
                FFTW.plan_rfft(zeros(size(f)), (3, 1, 2); flags=FFTW.ESTIMATE) :
                FFTW.plan_fft(zeros(ComplexF64, size(f)), 1:3; flags=FFTW.ESTIMATE)
        end
        if g.fft === :rfft
            return g.pfft1 * _realf(f)
        end
        x = ComplexF64.(f)
        g.pfft1 * x
        return x
    end
    if g.fft === :rfft
        return g.pfft * _realf(f)
    end
    x = ComplexF64.(f)
    g.pfft * x
    return x
end
function ifftn3(g::GyreGrid, f)
    if ndims(f) == 3
        if g.pifft1 === nothing
            g.pifft1 = g.fft === :rfft ?
                FFTW.plan_irfft(zeros(ComplexF64, size(f)), g.N, (3, 1, 2);
                                flags=FFTW.ESTIMATE) :
                FFTW.plan_ifft(zeros(ComplexF64, size(f)), 1:3; flags=FFTW.ESTIMATE)
        end
        if g.fft === :rfft
            return g.pifft1 * f
        end
        y = copy(f)
        g.pifft1 * y
        return real.(y)
    end
    if g.fft === :rfft
        return g.pifft * f
    end
    y = copy(f)
    g.pifft * y
    real.(y)
end
comp(f, c) = @view f[c, :, :, :]   # the c-th vector component as (N,N,·) view

function project_solenoidal!(g::GyreGrid, f)
    kdotf = g.kx .* view(f, 1, :, :, :) .+ g.ky .* view(f, 2, :, :, :) .+ g.kz .* view(f, 3, :, :, :)
    n2, n3, n4 = size(f, 2), size(f, 3), size(f, 4)
    @inbounds for k in 1:n4, j in 1:n3, i in 1:n2
        inv = g.k2[i, j, k] == 0.0 ? 0.0 : 1.0 / g.k2[i, j, k]
        kd = kdotf[i, j, k] * inv
        f[1, i, j, k] -= g.kx[i, j, k] * kd
        f[2, i, j, k] -= g.ky[i, j, k] * kd
        f[3, i, j, k] -= g.kz[i, j, k] * kd
        if i == 1 && j == 1 && k == 1
            f[1, i, j, k] = 0; f[2, i, j, k] = 0; f[3, i, j, k] = 0
        end
    end
    return f
end

N_of(g::GyreGrid) = g.N

function curl_hat!(g::GyreGrid, uh, wh)
    kx, ky, kz = g.kx, g.ky, g.kz
    n2, n3, n4 = size(uh, 2), size(uh, 3), size(uh, 4)
    @inbounds for k in 1:n4, j in 1:n3, i in 1:n2
        a = im * (ky[i, j, k] * uh[3, i, j, k] - kz[i, j, k] * uh[2, i, j, k])
        b = im * (kz[i, j, k] * uh[1, i, j, k] - kx[i, j, k] * uh[3, i, j, k])
        c = im * (kx[i, j, k] * uh[2, i, j, k] - ky[i, j, k] * uh[1, i, j, k])
        wh[1, i, j, k] = a; wh[2, i, j, k] = b; wh[3, i, j, k] = c
    end
    return wh
end

dealias!(g::GyreGrid, f) = (f .*= reshape(Float64.(g.dealias), 1, size(g.dealias)...); f)

# ------------------------------------------------------- initial fields
function init_dipole(g::GyreGrid)
    N = g.N
    asymmetry_ratio = 1.22
    dx0 = TWO_PI / N
    rc, ra = 0.72, 0.88
    gamma_c = 1.65 * asymmetry_ratio
    gamma_a = 1.65
    u = zeros(3, N, N, N)   # physical (real) field, transformed below
    for k in 1:N, j in 1:N, i in 1:N
        x = (i - 1) * dx0; y = (j - 1) * dx0; z = (k - 1) * dx0
        tilt_x = 0.22 * sin(z); tilt_y = 0.16 * cos(z)
        vert_env = 0.78 + 0.22 * cos(z - 0.6)
        xc = 2.15 + tilt_x; yc = 3.14 + tilt_y
        dxc = mod(x - xc + π, TWO_PI) - π
        dyc = mod(y - yc + π, TWO_PI) - π
        r2c = dxc^2 + dyc^2
        psi_c = -gamma_c * exp(-r2c / (2.0 * rc^2))
        xa = 4.15 - 0.7 * tilt_x; ya = 3.14 - 0.5 * tilt_y
        dxa = mod(x - xa + π, TWO_PI) - π
        dya = mod(y - ya + π, TWO_PI) - π
        r2a = dxa^2 + dya^2
        psi_a = gamma_a * exp(-r2a / (2.0 * ra^2))
        uc = (dyc / rc^2) * psi_c + (dya / ra^2) * psi_a
        vc = -(dxc / rc^2) * psi_c - (dxa / ra^2) * psi_a
        # JS order: the vortex sums are scaled by vertEnv, then the
        # additive perturbations (0.14/0.10) are applied UNSCALED
        u0 = uc * vert_env + 0.14 * sin(2.0 * y) * cos(z)
        v0 = vc * vert_env + 0.14 * sin(2.0 * x) * sin(z)
        w0 = 0.42 * (exp(-r2c / (2.0 * 0.85^2)) - 0.78 * exp(-r2a / (2.0 * 1.05^2))) * sin(z) +
             0.10 * cos(2.0 * x) * sin(2.0 * y)
        u[1, i, j, k] = u0
        u[2, i, j, k] = v0
        u[3, i, j, k] = w0
    end
    u = fft3(g, u)
    dealias!(g, u)
    project_solenoidal!(g, u)
    u_r = ifftn3(g, u)
    e0 = 0.5 * sum(abs2, u_r) / g.N3
    u .*= sqrt(0.50 / e0)
    return u
end

function init_taylor_green(g::GyreGrid)
    N = g.N
    dx = TWO_PI / N
    u = zeros(3, N, N, N)   # physical (real) field, transformed below
    for k in 1:N, j in 1:N, i in 1:N
        X = (i - 1) * dx; Y = (j - 1) * dx; Z = (k - 1) * dx
        u[1, i, j, k] = sin(X) * cos(Y) * cos(Z)
        u[2, i, j, k] = -cos(X) * sin(Y) * cos(Z)
        u[3, i, j, k] = 0.0
    end
    u = fft3(g, u)
    dealias!(g, u)
    project_solenoidal!(g, u)
    return u
end

# ------------------------------------------------- dipole RHS + brake
function brake_g_eff(mode, g_coeff, t, t_on, t_off)
    if mode == "const_bkm" || mode == "b_gyre"
        return g_coeff
    elseif mode == "pulsed_bkm" && t_on <= t <= t_off
        edge = 0.15
        ramp_in = clamp((t - t_on) / edge, 0.0, 1.0)
        ramp_out = clamp((t_off - t) / edge, 0.0, 1.0)
        return g_coeff * min(ramp_in, ramp_out)
    end
    return 0.0
end

function eval_rhs(g::GyreGrid, u_r, w_r, f_cor, g_coeff, mode, t, t_on, t_off)
    g_eff = brake_g_eff(mode, g_coeff, t, t_on, t_off)
    brake_on = g_eff > 1e-6
    b_phase = mode == "b_gyre"
    N3 = g.N3
    wmax = sqrt(maximum(comp(w_r, 1).^2 .+ comp(w_r, 2).^2 .+ comp(w_r, 3).^2))
    rhs = similar(u_r)
    u1 = view(u_r, 1, :, :, :); u2 = view(u_r, 2, :, :, :); u3 = view(u_r, 3, :, :, :)
    w1 = view(w_r, 1, :, :, :); w2 = view(w_r, 2, :, :, :); w3 = view(w_r, 3, :, :, :)
    r1v = view(rhs, 1, :, :, :); r2v = view(rhs, 2, :, :, :); r3v = view(rhs, 3, :, :, :)
    gyre_sum = Threads.Atomic{Float64}(0.0)
    brake_fx = Threads.Atomic{Float64}(0.0)
    brake_fy = Threads.Atomic{Float64}(0.0)
    gated = Threads.Atomic{Int}(0)
    alpha_defl = 0.18 * (1.0 + 0.15 * min(f_cor, 4.0))
    alpha_brake = 0.14 * max(1.0, wmax / C_BKM)
    ct = cos(THETA_B); st = sin(THETA_B)
    Threads.@threads for ci in CartesianIndices((g.N, g.N, g.N))
        ux = u1[ci]; uy = u2[ci]; uz = u3[ci]
        wx = w1[ci]; wy = w2[ci]; wz = w3[ci]
        r0 = uy * wz - uz * wy + f_cor * uy
        r1v_ = uz * wx - ux * wz - f_cor * ux
        r2v_ = ux * wy - uy * wx
        if brake_on
            wmag = sqrt(wx * wx + wy * wy + wz * wz)
            gate = clamp((wmag - 0.52 * C_BKM) / (0.48 * C_BKM + 1e-8), 0.0, 1.0)
            if gate > 0.0
                d0, d1, d2 = ux, uy, uz
                if b_phase
                    udotw = (ux * wx + uy * wy + uz * wz) / max(wmag * wmag, 1e-300)
                    px = ux - wx * udotw; py = uy - wy * udotw; pz = uz - wz * udotw
                    d0 = wx * udotw + px * ct - py * st
                    d1 = wy * udotw + py * ct + px * st
                    d2 = wz * udotw + pz * ct
                end
                common = -g_eff * gate
                fg0 = common * (alpha_brake * d0 + alpha_defl * (-wy))
                fg1 = common * (alpha_brake * d1 + alpha_defl * (+wx))
                fg2 = common * (alpha_brake * d2)
                r0 += fg0; r1v_ += fg1; r2v_ += fg2
                Threads.atomic_add!(gyre_sum, ux * fg0 + uy * fg1 + uz * fg2)
                Threads.atomic_add!(brake_fx, fg0)
                Threads.atomic_add!(brake_fy, fg1)
                Threads.atomic_add!(gated, 1)
            end
        end
        r1v[ci] = r0; r2v[ci] = r1v_; r3v[ci] = r2v_
    end
    gyre_power = brake_on ? -gyre_sum[] / N3 : 0.0
    diag = brake_on ? Dict("fx" => brake_fx[] / N3, "fy" => brake_fy[] / N3,
                          "gate_frac" => gated[] / N3) : nothing
    return rhs, gyre_power, g_eff, wmax, diag
end

"""Brake-only evaluation for the extra families (forced/stratified):
identical gate/alpha/drag formulas to eval_rhs, but the force is returned
separately so the caller adds it on top of its own buoyancy rhs."""
function brake_force_only(g::GyreGrid, u_r, w_r, f_cor, g_coeff, mode,
                          t, t_on, t_off)
    g_eff = brake_g_eff(mode, g_coeff, t, t_on, t_off)
    brake_on = g_eff > 1e-6
    b_phase = mode == "b_gyre"
    N3 = g.N3
    wmax = sqrt(maximum(comp(w_r, 1).^2 .+ comp(w_r, 2).^2 .+ comp(w_r, 3).^2))
    f = zeros(Float64, size(u_r))
    gyre_power = 0.0
    diag = nothing
    if brake_on
        alpha_defl = 0.18 * (1.0 + 0.15 * min(f_cor, 4.0))
        alpha_brake = 0.14 * max(1.0, wmax / C_BKM)
        ct = cos(THETA_B); st = sin(THETA_B)
        gyre_sum = Threads.Atomic{Float64}(0.0)
        brake_fx = Threads.Atomic{Float64}(0.0)
        brake_fy = Threads.Atomic{Float64}(0.0)
        gated = Threads.Atomic{Int}(0)
        f1 = view(f, 1, :, :, :); f2 = view(f, 2, :, :, :); f3 = view(f, 3, :, :, :)
        Threads.@threads for ci in CartesianIndices((g.N, g.N, g.N))
            ux = u_r[1, ci]; uy = u_r[2, ci]; uz = u_r[3, ci]
            wx = w_r[1, ci]; wy = w_r[2, ci]; wz = w_r[3, ci]
            wmag = sqrt(wx * wx + wy * wy + wz * wz)
            gate = clamp((wmag - 0.52 * C_BKM) / (0.48 * C_BKM + 1e-8), 0.0, 1.0)
            if gate > 0.0
                d0, d1, d2 = ux, uy, uz
                if b_phase
                    udotw = (ux * wx + uy * wy + uz * wz) / max(wmag * wmag, 1e-300)
                    px = ux - wx * udotw; py = uy - wy * udotw; pz = uz - wz * udotw
                    d0 = wx * udotw + px * ct - py * st
                    d1 = wy * udotw + py * ct + px * st
                    d2 = wz * udotw + pz * ct
                end
                common = -g_eff * gate
                fg0 = common * (alpha_brake * d0 + alpha_defl * (-wy))
                fg1 = common * (alpha_brake * d1 + alpha_defl * (+wx))
                fg2 = common * (alpha_brake * d2)
                f1[ci] = fg0; f2[ci] = fg1; f3[ci] = fg2
                Threads.atomic_add!(gyre_sum, ux * fg0 + uy * fg1 + uz * fg2)
                Threads.atomic_add!(brake_fx, fg0)
                Threads.atomic_add!(brake_fy, fg1)
                Threads.atomic_add!(gated, 1)
            end
        end
        gyre_power = -gyre_sum[] / N3
        diag = Dict("fx" => brake_fx[] / N3, "fy" => brake_fy[] / N3,
                    "gate_frac" => gated[] / N3)
    end
    return f, gyre_power, g_eff, wmax, diag
end

# ------------------------------------------------------ TG RHS + kick
function rhs_tg(g::GyreGrid, uh, nu)
    uh_d = uh .* reshape(Float64.(g.dealias), 1, size(g.dealias)...)
    u_r = ifftn3(g, uh_d)
    wh = mk3(g); curl_hat!(g, uh_d, wh)
    w_r = ifftn3(g, wh)
    nl = similar(uh)
    u1 = comp(u_r, 1); u2 = comp(u_r, 2); u3 = comp(u_r, 3)
    w1 = comp(w_r, 1); w2 = comp(w_r, 2); w3 = comp(w_r, 3)
    nl[1, :, :, :] .= u2 .* w3 .- u3 .* w2
    nl[2, :, :, :] .= u3 .* w1 .- u1 .* w3
    nl[3, :, :, :] .= u1 .* w2 .- u2 .* w1
    nl = fft3(g, nl)
    dealias!(g, nl)
    project_solenoidal!(g, nl)
    nl .-= nu .* reshape(g.k2, 1, size(g.k2)...) .* uh
    return nl
end

function rk4_tg(g::GyreGrid, uh, dt, nu)
    k1 = rhs_tg(g, uh, nu)
    k2 = rhs_tg(g, uh .+ (0.5 * dt) .* k1, nu)
    k3 = rhs_tg(g, uh .+ (0.5 * dt) .* k2, nu)
    k4 = rhs_tg(g, uh .+ dt .* k3, nu)
    return uh .+ (dt / 6.0) .* (k1 .+ 2.0 .* k2 .+ 2.0 .* k3 .+ k4)
end

"""Total spectral RHS for the rk3/rk4 dipole schemes:
Leray(dealias(fft(N(u)))) − νk²û."""
function spectral_rhs_dipole(g::GyreGrid, uh, nu, f_cor, g_coeff, mode,
                             t, t_on, t_off)
    u_r = ifftn3(g, uh)
    wh = mk3(g)
    curl_hat!(g, uh, wh)                 # ω̂ = curl(û) — uh is INPUT, wh OUTPUT
    w_r = ifftn3(g, wh)
    rhs, gyre_power, g_eff, wmax, diag = eval_rhs(g, u_r, w_r, f_cor,
                                                  g_coeff, mode, t, t_on, t_off)
    rh = fft3(g, rhs)
    dealias!(g, rh)
    project_solenoidal!(g, rh)
    rh .-= nu .* reshape(g.k2, 1, size(g.k2)...) .* uh
    return rh, gyre_power, g_eff, wmax, diag
end

function apply_b_rotation(g::GyreGrid, uh, theta)
    u_r = ifftn3(g, uh)
    wh = mk3(g); curl_hat!(g, uh, wh)
    w_r = ifftn3(g, wh)
    wmag = sqrt.(comp(w_r, 1).^2 .+ comp(w_r, 2).^2 .+ comp(w_r, 3).^2)
    ax1 = comp(w_r, 1) ./ max.(wmag, 1e-30)
    ax2 = comp(w_r, 2) ./ max.(wmag, 1e-30)
    ax3 = comp(w_r, 3) ./ max.(wmag, 1e-30)
    dot_u = comp(u_r, 1) .* ax1 .+ comp(u_r, 2) .* ax2 .+ comp(u_r, 3) .* ax3
    p1 = comp(u_r, 1) .- ax1 .* dot_u
    p2 = comp(u_r, 2) .- ax2 .* dot_u
    p3 = comp(u_r, 3) .- ax3 .* dot_u
    c1 = ax2 .* p3 .- ax3 .* p2
    c2 = ax3 .* p1 .- ax1 .* p3
    c3 = ax1 .* p2 .- ax2 .* p1
    ct = cos(theta); st = sin(theta)
    rot = similar(uh)
    rot[1, :, :, :] .= p1 .* ct .+ c1 .* st .+ ax1 .* dot_u
    rot[2, :, :, :] .= p2 .* ct .+ c2 .* st .+ ax2 .* dot_u
    rot[3, :, :, :] .= p3 .* ct .+ c3 .* st .+ ax3 .* dot_u
    unchanged = wmag .<= 1e-30
    for c in 1:3
        rot[c, :, :, :] .= ifelse.(unchanged, comp(u_r, c), rot[c, :, :, :])
    end
    rot = fft3(g, rot)
    dealias!(g, rot)
    project_solenoidal!(g, rot)
    return rot
end

# ------------------------------------------------------ diagnostics
function compute_qr(g::GyreGrid, uh)
    N = g.N
    A = Array{Float64,5}(undef, 3, 3, N, N, N)
    for i in 1:3, j in 1:3
        gh = mk3(g)
        kj = (j == 1 ? g.kx : j == 2 ? g.ky : g.kz)
        gh[1, :, :, :] .= im .* kj .* comp(uh, i)
        A[i, j, :, :, :] = ifftn3(g, gh)[1, :, :, :]
    end
    Q = Array{Float64,3}(undef, N, N, N)
    R = Array{Float64,3}(undef, N, N, N)
    for k in 1:N, j in 1:N, i in 1:N
        tr2 = 0.0
        for a in 1:3, b in 1:3
            tr2 += A[a, b, i, j, k] * A[b, a, i, j, k]
        end
        det = (A[1, 1, i, j, k] * (A[2, 2, i, j, k] * A[3, 3, i, j, k] - A[2, 3, i, j, k] * A[3, 2, i, j, k])
               - A[1, 2, i, j, k] * (A[2, 1, i, j, k] * A[3, 3, i, j, k] - A[2, 3, i, j, k] * A[3, 1, i, j, k])
               + A[1, 3, i, j, k] * (A[2, 1, i, j, k] * A[3, 2, i, j, k] - A[2, 2, i, j, k] * A[3, 1, i, j, k]))
        Q[i, j, k] = -0.5 * tr2
        R[i, j, k] = -det
    end
    return Q, R
end

function qr_fractions(Q, R)
    D = 6.75 .* R.^2 .+ Q.^3
    return Dict(
        "frac_Q_pos" => count(Q .> 0) / length(Q),
        "frac_vortex_stretch" => count((Q .> 0) .& (R .< 0)) / length(Q),
        "frac_strain_stretch" => count((Q .< 0) .& (R .> 0)) / length(Q),
        "D_pos_frac" => count(D .> 0) / length(Q),
    )
end

function energy_spectrum(g::GyreGrid, uh)
    kbin = round.(Int, sqrt.(g.k2))
    p2 = abs2.(comp(uh, 1)) .+ abs2.(comp(uh, 2)) .+ abs2.(comp(uh, 3))
    if g.fft === :rfft
        # stored kz=0 and kz=N/2 planes are complete (weight 1); the planes
        # strictly between them hold one of each conjugate pair (weight 2)
        w = (g.kz .> 0) .& (g.kz .< g.N / 2)
        p2 = p2 .* ifelse.(w, 2.0, 1.0)
    end
    norm = 0.5 / g.N^6
    ks = Int[]; ek = Float64[]
    for kk in 1:(g.N >> 1)
        push!(ks, kk)
        push!(ek, sum(p2[kbin .== kk]) * norm)
    end
    return ks, ek
end

function vorticity_physical(g::GyreGrid, uh)
    wh = mk3(g); curl_hat!(g, uh, wh)
    return ifftn3(g, wh)
end

# ------------------------------------------------------ runs (dipole)
mutable struct DipoleRun
    grid::GyreGrid
    Ro::Float64; Re::Float64; mode::String; g_coeff::Float64
    scheme::String              # "rk2_if" (archived) | "rk3" | "rk4"
    T::Float64; dt::Float64; t_on::Float64; t_off::Float64
    f_cor::Float64; nu::Float64; nsteps::Int
    u_hat::Array{ComplexF64,4}
    visc_half::Array{Float64,3}
    step::Int; done::Bool
    ibkm::Float64; eps_nu_cum::Float64; eps_gyre_cum::Float64
    peak_omega::Float64; peak_t::Float64
    peak_u_hat::Union{Nothing,Array{ComplexF64,4}}
    hists::Dict{String,Vector{Float64}}
    wall_seconds::Float64
    label::String
end

function DipoleRun(g::GyreGrid; Ro, Re, mode="ctrl", g_coeff=1.0, scheme="rk2_if",
                   T=4.0, dt=0.025, t_on=0.75, t_off=2.15, label="")
    scheme in ("rk2_if", "rk3", "rk4") || error("scheme must be rk2_if | rk3 | rk4")
    u0 = init_dipole(g)
    visc_half = exp.(-nu_of(Re) .* g.k2 .* dt)
    hists = Dict(k => Float64[] for k in
        ("t", "E", "Omega", "wmax", "I_BKM", "cyc", "anti", "asym", "eps_nu",
         "g_eff", "gyre_power", "gate_frac"))
    DipoleRun(g, Float64(Ro), Float64(Re), mode, Float64(g_coeff), String(scheme),
              Float64(T), Float64(dt), Float64(t_on), Float64(t_off),
              1.0 / Float64(Ro), 1.0 / Float64(Re), round(Int, T / dt), u0,
              visc_half, 0, false, 0.0, 0.0, 0.0, -1.0, 0.0, copy(u0), hists,
              0.0, label == "" ? "ro$(Ro)_$(mode)" : label)
end

nu_of(Re) = 1.0 / Float64(Re)

function metrics!(run::DipoleRun)
    g = run.grid
    wh = mk3(g); curl_hat!(g, run.u_hat, wh)
    u_r = ifftn3(g, run.u_hat)
    w_r = ifftn3(g, wh)
    E = 0.5 * sum(abs2, u_r) / g.N3
    Omega = 0.5 * sum(abs2, w_r) / g.N3
    wmax = sqrt(maximum(comp(w_r, 1).^2 .+ comp(w_r, 2).^2 .+ comp(w_r, 3).^2))
    cyc = maximum(comp(w_r, 3)); anti = abs(minimum(comp(w_r, 3)))
    return u_r, w_r, E, Omega, wmax, cyc, anti
end

function step_once!(run::DipoleRun)
    run.done && return run
    g = run.grid
    t = run.step * run.dt
    u_r, w_r, E, Omega, wmax, cyc, anti = metrics!(run)
    eps_nu = 2.0 * run.nu * Omega
    gyre_power = 0.0; g_eff_now = 0.0; rhs = nothing
    if run.step > 0
        run.ibkm += 0.5 * (run.hists["wmax"][end] + wmax) * run.dt
        run.eps_nu_cum += 0.5 * (run.hists["eps_nu"][end] + eps_nu) * run.dt
        rhs, gyre_power, g_eff_now, _, _ = eval_rhs(g, u_r, w_r, run.f_cor,
                                                    run.g_coeff, run.mode, t,
                                                    run.t_on, run.t_off)
        run.eps_gyre_cum += gyre_power * run.dt
    end
    if Omega > run.peak_omega
        run.peak_omega = Omega
        run.peak_t = t
        run.peak_u_hat = copy(run.u_hat)
    end
    push_hist!(run, t, E, Omega, wmax, cyc, anti, eps_nu, g_eff_now, gyre_power)
    if run.step == run.nsteps
        run.done = true
        return run
    end
    if run.scheme != "rk2_if"
        # higher-order full-rhs schemes: total spectral rhs =
        # Leray(dealias(fft(N(u)))) − νk²û (viscosity after the projection,
        # the archived TG convention; stable: dt·ν·k²_max ≪ 2.8 even at 256³)
        if rhs === nothing
            rhs, _, _, _, _ = eval_rhs(g, u_r, w_r, run.f_cor, run.g_coeff,
                                       run.mode, t, run.t_on, run.t_off)
        end
        k1 = fft3(g, rhs)
        dealias!(g, k1); project_solenoidal!(g, k1)
        k1 .-= run.nu .* reshape(g.k2, 1, size(g.k2)...) .* run.u_hat
        Lf(uh, tt) = spectral_rhs_dipole(g, uh, run.nu, run.f_cor,
                                         run.g_coeff, run.mode, tt,
                                         run.t_on, run.t_off)[1]
        if run.scheme == "rk3"
            u1 = run.u_hat .+ run.dt .* k1
            k2h = Lf(u1, t + run.dt)
            u2 = (3.0 / 4.0) .* run.u_hat .+ (1.0 / 4.0) .* (u1 .+ run.dt .* k2h)
            k3h = Lf(u2, t + 0.5 * run.dt)
            run.u_hat = (1.0 / 3.0) .* run.u_hat .+ (2.0 / 3.0) .* (u2 .+ run.dt .* k3h)
        else # rk4
            k2h = Lf(run.u_hat .+ (0.5 * run.dt) .* k1, t + 0.5 * run.dt)
            k3h = Lf(run.u_hat .+ (0.5 * run.dt) .* k2h, t + 0.5 * run.dt)
            k4h = Lf(run.u_hat .+ run.dt .* k3h, t + run.dt)
            run.u_hat = run.u_hat .+ (run.dt / 6.0) .* (k1 .+ 2.0 .* k2h .+ 2.0 .* k3h .+ k4h)
        end
        project_solenoidal!(g, run.u_hat)
        run.step += 1
        return run
    end
    if rhs === nothing
        rhs, _, _, _, _ = eval_rhs(g, u_r, w_r, run.f_cor, run.g_coeff,
                                   run.mode, t, run.t_on, run.t_off)
    end
    k1 = fft3(g, rhs)
    dealias!(g, k1); project_solenoidal!(g, k1)
    vh = reshape(run.visc_half, 1, size(g.k2)...)
    u_pred = (run.u_hat .+ run.dt .* k1) .* vh
    project_solenoidal!(g, u_pred)
    w_pred = mk3(g); curl_hat!(g, u_pred, w_pred)
    u_pred_r = ifftn3(g, u_pred); w_pred_r = ifftn3(g, w_pred)
    rhs2, _, _, _, _ = eval_rhs(g, u_pred_r, w_pred_r, run.f_cor, run.g_coeff,
                                run.mode, t + run.dt, run.t_on, run.t_off)
    k2 = fft3(g, rhs2)
    dealias!(g, k2); project_solenoidal!(g, k2)
    run.u_hat = run.u_hat .* vh .+ (0.5 * run.dt) .* (k1 .* vh .+ k2)
    project_solenoidal!(g, run.u_hat)
    run.step += 1
    return run
end

function push_hist!(run::DipoleRun, t, E, Omega, wmax, cyc, anti, eps_nu, g_eff, gp)
    h = run.hists
    push!(h["t"], jsround(t, 10000)); push!(h["E"], jsround(E, 100000))
    push!(h["Omega"], jsround(Omega, 100000)); push!(h["wmax"], jsround(wmax, 100000))
    push!(h["I_BKM"], jsround(run.ibkm, 100000)); push!(h["cyc"], jsround(cyc, 100000))
    push!(h["anti"], jsround(anti, 100000))
    push!(h["asym"], jsround(cyc / max(anti, 1e-8), 10000))
    push!(h["eps_nu"], jsround(eps_nu, 1000000)); push!(h["g_eff"], jsround(g_eff, 10000))
    push!(h["gyre_power"], jsround(gp, 1000000))
    diag_gate = 0.0  # live gate fraction (kept simple in the ledger)
    push!(h["gate_frac"], jsround(diag_gate, 10000))
end

function run_all!(run::DipoleRun)
    t0 = time()
    while !run.done
        step_once!(run)
    end
    run.wall_seconds = time() - t0
    return run
end

function finish_summary(run::DipoleRun)
    run.done || error("run not finished")
    g = run.grid
    h = run.hists
    qr = Dict{String,Any}(); ks = Int[]; ek = Float64[]
    if run.peak_u_hat !== nothing
        Q, R = compute_qr(g, run.peak_u_hat)
        qr = qr_fractions(Q, R)
        ks, ek = energy_spectrum(g, run.peak_u_hat)
    end
    anti_peak = maximum(h["anti"])
    # energy-budget residual: dE/dt = −⟨u·F⟩ − 2νΩ (accuracy read-out)
    E, eps, gp = h["E"], h["eps_nu"], h["gyre_power"]
    res = [abs((E[i] - E[i-1]) / run.dt +
               0.5 * (gp[i] + gp[i-1]) + 0.5 * (eps[i] + eps[i-1]))
           for i in 2:length(E)]
    budget_max = isempty(res) ? 0.0 : maximum(res)
    budget_rms = isempty(res) ? 0.0 : sqrt(sum(abs2, res) / length(res))
    return Dict{String,Any}(
        "family" => "dipole", "label" => run.label,
        "scheme" => run.scheme, "fft" => string(run.grid.fft),
        "dealias" => run.grid.dealias_mode,
        "Ro" => run.Ro, "Re" => run.Re, "f_star" => jsround(run.f_cor, 10000),
        "mode" => run.mode, "g_coeff" => run.mode == "ctrl" ? 0.0 : 1.0,
        "t_on" => run.mode == "pulsed_bkm" ? run.t_on : nothing,
        "t_off" => run.mode == "pulsed_bkm" ? run.t_off : nothing,
        "N" => g.N,
        "E0" => h["E"][1], "E_final" => h["E"][end],
        "Omega_peak" => jsround(run.peak_omega, 100000),
        "t_peak" => jsround(run.peak_t, 10000),
        "wmax_peak" => jsround(maximum(h["wmax"]), 100000),
        "I_BKM" => jsround(run.ibkm, 100000),
        "cyc_peak" => jsround(maximum(h["cyc"]), 100000),
        "anti_peak" => jsround(anti_peak, 100000),
        "asym_peak" => jsround(maximum(h["cyc"]) / max(anti_peak, 1e-8), 10000),
        "eps_nu_cum" => jsround(run.eps_nu_cum, 1000000),
        "eps_gyre_cum" => jsround(run.eps_gyre_cum, 1000000),
        "R_eps" => jsround((run.eps_nu_cum + run.eps_gyre_cum) / max(run.eps_nu_cum, 1e-12), 10000),
        "frac_Q_pos" => get(qr, "frac_Q_pos", nothing),
        "frac_vortex_stretch" => get(qr, "frac_vortex_stretch", nothing),
        "frac_strain_stretch" => get(qr, "frac_strain_stretch", nothing),
        "D_pos_frac" => get(qr, "D_pos_frac", nothing),
        "budget_residual_max" => budget_max,
        "budget_residual_rms" => budget_rms,
        "spectrum" => Dict("k" => ks, "E_k" => ek),
        "wall_seconds" => run.wall_seconds,
        "timeseries" => h,
    )
end

# ------------------------------------------------------ runs (TG)
mutable struct TaylorGreenRun
    grid::GyreGrid
    Re::Float64; mode::String; gain::Float64
    T::Float64; dt::Float64; t_arm::Float64; sample_every::Int
    nu::Float64; nsteps::Int
    u_hat::Array{ComplexF64,4}
    step::Int; done::Bool
    ibkm::Float64; eps_nu_cum::Float64
    kicks::Int
    peak_omega::Float64; peak_t::Float64
    prev_sample_w::Union{Nothing,Float64}
    prev_sample_om::Union{Nothing,Float64}
    prev_e::Union{Nothing,Float64}
    prev_t::Union{Nothing,Float64}
    hists::Dict{String,Vector{Float64}}
    wall_seconds::Float64
    label::String
end

function TaylorGreenRun(g::GyreGrid; Re, mode="ctrl", gain=0.0, T=10.0, dt=0.025,
                        t_arm=0.4, sample_every=10, label="")
    hists = Dict(k => Float64[] for k in
        ("t", "E", "Omega", "wmax", "I_BKM", "C_BKM", "eps", "R_eps", "kicks",
         "cyc", "anti", "asym", "g_eff"))
    TaylorGreenRun(g, Float64(Re), mode, Float64(gain), Float64(T), Float64(dt),
                   Float64(t_arm), Int(sample_every), nu_of(Re), round(Int, T / dt),
                   init_taylor_green(g), 0, false, 0.0, 0.0, 0, -1.0, 0.0,
                   nothing, nothing, nothing, nothing, hists, 0.0,
                   label == "" ? "re$(Re)_$(mode)_g$(gain)" : label)
end

function step_once!(run::TaylorGreenRun)
    run.done && return run
    g = run.grid
    t = run.step * run.dt
    wh = mk3(g); curl_hat!(g, run.u_hat, wh)
    u_r = ifftn3(g, run.u_hat)
    w_r = ifftn3(g, wh)
    E = 0.5 * sum(abs2, u_r) / g.N3
    Omega = 0.5 * sum(abs2, w_r) / g.N3
    wmax = sqrt(maximum(comp(w_r, 1).^2 .+ comp(w_r, 2).^2 .+ comp(w_r, 3).^2))
    eps_nu = 2.0 * run.nu * Omega
    c_bkm = wmax / sqrt(max(2.0 * Omega, 1e-30))
    if run.step > 0
        run.ibkm += 0.5 * (run.hists["wmax"][end] + wmax) * run.dt
        run.eps_nu_cum += 0.5 * (run.hists["eps"][end] + eps_nu) * run.dt
    end
    if Omega > run.peak_omega
        run.peak_omega = Omega
        run.peak_t = t
    end
    is_sample = run.step % run.sample_every == 0
    r_eps = 0.0
    if is_sample
        if run.prev_e !== nothing && t > run.prev_t
            r_eps = (-(E - run.prev_e) / (t - run.prev_t)) / max(eps_nu, 1e-30)
        end
        if run.gain > 0.0 && t >= run.t_arm
            trigger = false
            if run.mode == "bkm" && run.prev_sample_w !== nothing && wmax > run.prev_sample_w
                trigger = true
            elseif run.mode == "enstrophy" && run.prev_sample_om !== nothing && Omega > run.prev_sample_om
                trigger = true
            end
            if trigger
                run.u_hat = apply_b_rotation(g, run.u_hat, run.gain * THETA_B)
                run.kicks += 1
            end
        end
        run.prev_sample_w = wmax
        run.prev_sample_om = Omega
        run.prev_e = E
        run.prev_t = t
    end
    h = run.hists
    push!(h["t"], jsround(t, 10000)); push!(h["E"], jsround(E, 100000))
    push!(h["Omega"], jsround(Omega, 100000)); push!(h["wmax"], jsround(wmax, 100000))
    push!(h["I_BKM"], jsround(run.ibkm, 100000)); push!(h["C_BKM"], jsround(c_bkm, 10000))
    push!(h["eps"], jsround(eps_nu, 1000000)); push!(h["R_eps"], jsround(r_eps, 10000))
    push!(h["kicks"], Float64(run.kicks))
    wz = comp(w_r, 3)
    push!(h["cyc"], jsround(maximum(wz), 100000))
    push!(h["anti"], jsround(abs(minimum(wz)), 100000))
    push!(h["asym"], jsround(maximum(wz) / max(abs(minimum(wz)), 1e-8), 10000))
    push!(h["g_eff"], jsround(run.gain > 0 && t >= run.t_arm ? run.gain : 0.0, 10000))
    if run.step == run.nsteps
        run.done = true
        return run
    end
    run.u_hat = rk4_tg(g, run.u_hat, run.dt, run.nu)
    run.step += 1
    return run
end

function run_all!(run::TaylorGreenRun)
    t0 = time()
    while !run.done
        step_once!(run)
    end
    run.wall_seconds = time() - t0
    return run
end

function finish_summary(run::TaylorGreenRun)
    run.done || error("run not finished")
    h = run.hists
    r_eps_vals = filter(v -> v != 0, h["R_eps"])
    mean_r_eps = isempty(r_eps_vals) ? 0.0 : sum(r_eps_vals) / length(r_eps_vals)
    # energy budget across kick-free intervals: dE/dt = −2νΩ
    E, eps, kk = h["E"], h["eps"], h["kicks"]
    res = [abs((E[i] - E[i-1]) / run.dt + 0.5 * (eps[i] + eps[i-1]))
           for i in 2:length(E) if kk[i] == kk[i-1]]
    budget_max = isempty(res) ? 0.0 : maximum(res)
    budget_rms = isempty(res) ? 0.0 : sqrt(sum(abs2, res) / length(res))
    return Dict{String,Any}(
        "family" => "taylor_green", "label" => run.label,
        "fft" => string(run.grid.fft), "dealias" => run.grid.dealias_mode,
        "Re" => run.Re, "mode" => run.mode, "gain" => run.gain,
        "N" => run.grid.N,
        "E0" => h["E"][1], "E_final" => h["E"][end],
        "Omega_peak" => jsround(run.peak_omega, 100000),
        "t_peak" => jsround(run.peak_t, 10000),
        "w_inf_peak" => jsround(maximum(h["wmax"]), 100000),
        "I_BKM" => jsround(run.ibkm, 100000),
        "C_BKM_max" => jsround(maximum(h["C_BKM"]), 10000),
        "E_retention_pct" => jsround(100.0 * h["E"][end] / h["E"][1], 1000),
        "R_eps_mean" => jsround(mean_r_eps, 10000),
        "kicks" => run.kicks,
        "eps_nu_cum" => jsround(run.eps_nu_cum, 1000000),
        "budget_residual_max" => budget_max,
        "budget_residual_rms" => budget_rms,
        "wall_seconds" => run.wall_seconds,
        "timeseries" => h,
    )
end

# ------------------------------------------------------ checkpointing
function checkpoint!(run::DipoleRun, path::String)
    N = run.grid.N
    io = open(path * ".bin", "w")
    write(io, reinterpret(UInt8, vec(run.u_hat)))
    close(io)
    meta = Dict("family" => "dipole", "Ro" => run.Ro, "Re" => run.Re,
                "mode" => run.mode, "g_coeff" => run.g_coeff, "T" => run.T,
                "dt" => run.dt, "t_on" => run.t_on, "t_off" => run.t_off,
                "step" => run.step, "ibkm" => run.ibkm,
                "eps_nu_cum" => run.eps_nu_cum, "eps_gyre_cum" => run.eps_gyre_cum,
                "peak_omega" => run.peak_omega, "peak_t" => run.peak_t,
                "N" => N, "hists" => run.hists)
    _write_json(path * ".json", meta)
    return path
end

# ------------------------------------------------------ I/O helpers
function _write_json(path::String, x)
    open(path, "w") do io
        JSON.print(io, x)
    end
    return path
end

# minimal hand-rolled JSON writer (kept for dependency-free export paths)
_json_any(x) = sprint(_json_print, x)
_json_print(io, x::Real) = print(io, x)
_json_print(io, x::AbstractString) = print(io, "\"", replace(x, "\"" => "\\\""), "\"")
_json_print(io, ::Nothing) = print(io, "null")
_json_print(io, x::Bool) = print(io, x ? "true" : "false")
function _json_print(io, x::Vector{Float64})
    print(io, "[")
    for (i, v) in enumerate(x)
        i > 1 && print(io, ",")
        print(io, v)
    end
    print(io, "]")
end
function _json_print(io, x::Union{Dict,NamedTuple})
    print(io, "{")
    first = true
    for (k, v) in pairs(x)
        first || print(io, ",")
        first = false
        _json_print(io, string(k)); print(io, ":")
        _json_print(io, v)
    end
    print(io, "}")
end
function _json_print(io, x::AbstractVector)
    print(io, "[")
    first = true
    for v in x
        first || print(io, ",")
        first = false
        _json_print(io, v)
    end
    print(io, "]")
end

function metrics_csv(summary, path::String)
    ts = summary["timeseries"]
    order = [k for k in ("t", "E", "Omega", "wmax", "I_BKM", "C_BKM", "eps",
                         "R_eps", "kicks", "cyc", "anti", "asym", "g_eff",
                         "gyre_power", "gate_frac", "align2") if haskey(ts, k)]
    n = length(ts["t"])
    open(path, "w") do io
        println(io, join(order, ","))
        for i in 1:n
            println(io, join([ts[k][i] for k in order], ","))
        end
    end
    return path
end

function save_summary_json(summary, path::String)
    _write_json(path, summary)
    return path
end

# ------------------------------------------------------ VTI writer
function write_vti(path::String, fields::Dict{String,<:AbstractArray{Float64,3}})
    names = collect(keys(fields))
    isempty(names) && error("write_vti: no fields")
    a0 = Float32.(fields[names[1]])
    n = size(a0)
    spacing = TWO_PI ./ n
    buf = IOBuffer()
    print(buf, "<?xml version=\"1.0\"?>\n")
    print(buf, "<VTKFile type=\"ImageData\" version=\"0.1\" byte_order=\"LittleEndian\">\n")
    print(buf, "  <ImageData WholeExtent=\"0 $(n[1]-1) 0 $(n[2]-1) 0 $(n[3]-1)\" Origin=\"0 0 0\" Spacing=\"$(spacing[1]) $(spacing[2]) $(spacing[3])\">\n")
    print(buf, "    <Piece Extent=\"0 $(n[1]-1) 0 $(n[2]-1) 0 $(n[3]-1)\">\n      <PointData>\n")
    offset = 0
    for name in names
        print(buf, "        <DataArray type=\"Float32\" Name=\"$name\" format=\"appended\" offset=\"$offset\"/>\n")
        offset += 8 + 4 * prod(n)   # UInt64 length header + payload
    end
    print(buf, "      </PointData>\n    </Piece>\n  </ImageData>\n  <AppendedData encoding=\"raw\">\n   _")
    open(path, "w") do io
        write(io, take!(buf))
        for name in names
            a = Array{Float32}(fields[name])
            write(io, UInt64(4 * prod(n)))          # little-endian length prefix
            for v in a                               # column-major order
                write(io, v)                         # IEEE Float32, little-endian
            end
        end
        print(io, "\n  </AppendedData>\n</VTKFile>\n")
    end
    return path
end

# ------------------------------------------------------ forecaster
struct GyreForecaster
    dataset::Dict{String,Any}
    path::String
end

function GyreForecaster(path::String)
    GyreForecaster(JSON.parsefile(path), path)
end

_fam_key(mode, gain, family) = begin
    fam = family === nothing ? "taylor_green" : family
    if fam == "dipole"
        g = gain === nothing ? (mode == "ctrl" ? 0 : 1) : gain
        return "$fam|$(mode)_g$(g)"
    elseif gain !== nothing && gain > 0
        return "$fam|$(mode)_g$(gain)"
    elseif mode == "ctrl"
        return "$fam|ctrl_g0"
    else
        alias = Dict("bkm" => "bkm_g0.5", "const_bkm" => "bkm_g1",
                     "pulsed_gate" => "bkm_g0.5", "enstrophy" => "enstrophy_g0.5")
        return "$fam|$(get(alias, mode, "$(mode)_g0"))"
    end
end

function _families(fc::GyreForecaster)
    fams = Dict{String,Vector{Dict{String,Any}}}()
    for r in fc.dataset["regimes"]
        key = "$(r["family"])|$(r["mode"])_g$(r["gain"])"
        push!(get!(fams, key, Dict{String,Any}[]), r)
    end
    for k in keys(fams)
        sort!(fams[k], by = r -> r["Re"])
    end
    return fams
end

function _axis_of(fam_runs)
    all(r -> haskey(r, "Ro") && r["Ro"] !== nothing, fam_runs) ? "Ro" : "Re"
end

function surrogate(fc::GyreForecaster; family="taylor_green", mode="ctrl",
                   gain=nothing, Re=nothing, Ro=nothing, horizon=nothing)
    fams = _families(fc)
    key = _fam_key(mode, gain, family)
    runs = get(fams, key, Dict{String,Any}[])
    if length(runs) < 2
        return Dict("ok" => false, "reason" => "no archived family for $key")
    end
    axis = _axis_of(runs)
    x = axis == "Ro" ? (Ro === nothing ? Re : Ro) : (Re === nothing ? Ro : Re)
    x = Float64(x)
    ax = Float64.(getindex.(runs, axis))
    x_lo, x_hi = ax[1], ax[end]
    in_domain = x_lo <= x <= x_hi
    xc = clamp(x, x_lo, x_hi)
    lo, hi, t = runs[1], runs[2], 0.0
    if length(runs) == 2
        t = (xc - ax[1]) / max(1e-9, ax[2] - ax[1])
    else
        found = false
        for i in 1:length(runs)-1
            if ax[i] <= xc <= ax[i+1]
                lo, hi = runs[i], runs[i+1]
                t = (xc - ax[i]) / max(1e-9, ax[i+1] - ax[i])
                found = true
                break
            end
        end
        if !found
            lo, hi = runs[end-1], runs[end]
            t = xc >= ax[end] ? 1.0 : 0.0
        end
    end
    t = clamp(t, 0.0, 1.0)
    tl = lo["trajectory"]["t"]; n = length(tl)
    out_t = Float64[]; out_om = Float64[]; out_ib = Float64[]
    out_wi = Float64[]; out_lo = Float64[]; out_hi = Float64[]
    for i in 1:n
        a = lo["trajectory"]["Omega"][i]; b = hi["trajectory"]["Omega"][i]
        v = a + (b - a) * t
        spread = abs(b - a)
        push!(out_t, tl[i]); push!(out_om, v)
        push!(out_ib, lo["trajectory"]["I_BKM"][i] + (hi["trajectory"]["I_BKM"][i] - lo["trajectory"]["I_BKM"][i]) * t)
        push!(out_wi, lo["trajectory"]["w_inf"][i] + (hi["trajectory"]["w_inf"][i] - lo["trajectory"]["w_inf"][i]) * t)
        push!(out_lo, v - 0.5 * spread); push!(out_hi, v + 0.5 * spread)
    end
    corridor = max(1e-9, ax[end] - ax[1])
    nearest = minimum(abs.(x .- ax))
    offset = abs(x - xc) / max(1e-9, abs(x_hi))
    d_norm = min(1.0, nearest / (0.5 * corridor))
    confidence = clamp((1.0 - d_norm) * (1.0 - offset), 0.0, 1.0)
    end_i = horizon === nothing ? n : min(n, max(1, round(Int, horizon)))
    lt, ht = lo["targets"], hi["targets"]
    lv(k) = lt[k] + (ht[k] - lt[k]) * t
    return Dict(
        "ok" => true, "family" => key, "axis" => axis, "x" => x,
        "in_domain" => in_domain, "confidence" => confidence,
        "trajectory" => Dict(
            "t" => out_t[1:end_i], "Omega" => out_om[1:end_i],
            "I_BKM" => out_ib[1:end_i], "w_inf" => out_wi[1:end_i],
            "band_lo" => out_lo[1:end_i], "band_hi" => out_hi[1:end_i]),
        "targets" => Dict("Omega_peak" => lv("Omega_peak"), "w_inf_peak" => lv("w_inf_peak"),
                          "I_BKM_final" => lv("I_BKM_final"),
                          "E_retention_pct" => lv("E_retention_pct"),
                          "R_eps_mean" => lv("R_eps_mean")),
        "note" => in_domain ? "interpolated along $axis" : "outside archived range — clamped",
    )
end

function scaling(fc::GyreForecaster; family="taylor_green", mode="ctrl", gain=nothing,
                 Re=nothing, Ro=nothing)
    key = _fam_key(mode, gain, family)
    entry = get(get(get(fc.dataset, "scaling", Dict()), "per_family", Dict()), key, nothing)
    entry === nothing && return Dict("ok" => false, "reason" => "no scaling law for $key")
    variable = get(entry, "variable", "Re")
    x = variable == "Re" ? Re : Ro
    x === nothing && return Dict("ok" => false, "reason" => "no $variable given")
    x = Float64(x)
    values = Dict{String,Any}()
    for f in ("Omega_peak", "w_inf_peak", "I_BKM_final", "E_retention_pct")
        law = get(get(entry, f, Dict()), "law", nothing)
        law === nothing && continue
        values[f] = Dict("value" => law["a"] * max(x, 1e-9)^law["p"], "r2" => get(law, "r2", nothing))
    end
    return Dict("ok" => true, "family" => key, "variable" => variable,
                "x" => x, "values" => values)
end

function qr_guard(fc::GyreForecaster; family="dipole", Q=nothing, R=nothing,
                  mode=nothing, d_pos_frac=nothing)
    env = get(get(fc.dataset, "qr_envelope", Dict()), family, nothing)
    (env === nothing || !haskey(env, "runs")) && return Dict("status" => "unknown")
    (Q === nothing || R === nothing) && return Dict("status" => "unknown",
                                                    "reason" => "no live invariants")
    ref = nothing
    if mode !== nothing
        ref = findfirst(r -> r["mode"] == mode, env["runs"])
    end
    pool_q_p99 = 0.0; pool_q_max = 0.0; pool_r_p99 = 0.0; pool_r_max = 0.0
    pool_d = 0.0
    for r in env["runs"]
        c = get(r, "compare", r)
        qc = get(c, "Q", Dict()); rc = get(c, "R", Dict())
        pool_q_p99 = max(pool_q_p99, abs(get(qc, "p99", 0)))
        pool_q_max = max(pool_q_max, abs(get(qc, "max", 0)))
        pool_r_p99 = max(pool_r_p99, abs(get(rc, "p99", 0)))
        pool_r_max = max(pool_r_max, abs(get(rc, "max", 0)))
        pool_d = max(pool_d, get(c, "D_pos_frac", 0.0))
    end
    q_p99 = ref === nothing ? pool_q_p99 : abs(get(get(ref["compare"], "Q", Dict()), "p99", 0))
    q_max = ref === nothing ? pool_q_max : abs(get(get(ref["compare"], "Q", Dict()), "max", 0))
    r_p99 = ref === nothing ? pool_r_p99 : abs(get(get(ref["compare"], "R", Dict()), "p99", 0))
    r_max = ref === nothing ? pool_r_max : abs(get(get(ref["compare"], "R", Dict()), "max", 0))
    d_ref = ref === nothing ? pool_d : get(ref["compare"], "D_pos_frac", pool_d)
    status = "ok"; reason = "inside the archived envelope"
    if abs(Q) > q_max || abs(R) > r_max
        status = "out"; reason = "beyond the archived extremum"
    elseif abs(Q) > q_p99 || abs(R) > r_p99
        status = "warn"; reason = "between p99 and the archived extremum"
    end
    if d_pos_frac !== nothing && d_pos_frac > d_ref + 0.10
        status = "out"; reason = "vortex-stretching share above the archived level"
    end
    return Dict("status" => status, "reason" => reason, "Q" => Q, "R" => R,
                "envelope" => Dict("Q_p99" => q_p99, "Q_max" => q_max,
                                   "R_p99" => r_p99, "R_max" => r_max,
                                   "D_pos_frac" => d_ref))
end

function add_run!(fc::GyreForecaster, summary::Dict{String,Any}; trajectory=nothing)
    ds = fc.dataset
    family = get(summary, "family", "taylor_green")
    mode = summary["mode"]
    gain = Float64(get(summary, "gain", mode == "ctrl" ? 0.0 : 1.0))
    regime = Dict{String,Any}(
        "id" => get(summary, "label", "$(family)_$(mode)_g$gain"),
        "family" => family, "Re" => Int(round(summary["Re"])),
        "nu" => 1.0 / summary["Re"], "mode" => mode, "gain" => gain,
        "kicks" => get(summary, "kicks", 0), "N" => get(summary, "N", nothing),
        "source" => "gyrelab",
    )
    if haskey(summary, "Ro")
        regime["Ro"] = summary["Ro"]
    end
    if trajectory !== nothing
        regime["trajectory"] = trajectory
    end
    e0 = summary["E0"]; e1 = summary["E_final"]
    regime["targets"] = Dict(
        "Omega_peak" => summary["Omega_peak"],
        "w_inf_peak" => get(summary, "w_inf_peak", get(summary, "wmax_peak", 0.0)),
        "I_BKM_final" => summary["I_BKM"],
        "E_retention_pct" => get(summary, "E_retention_pct", 100.0 * e1 / e0),
        "R_eps_mean" => get(summary, "R_eps_mean", get(summary, "R_eps", 1.0)),
        "dOmega_peak_pct" => 0.0,
    )
    filter!(r -> r["id"] != regime["id"], ds["regimes"])
    push!(ds["regimes"], regime)
    _save_dataset(fc)
    return regime
end

function _save_dataset(fc::GyreForecaster)
    open(fc.path * ".tmp", "w") do io
        JSON.print(io, fc.dataset)
    end
    mv(fc.path * ".tmp", fc.path; force=true)
    return fc.path
end

function protocol_sweep(; family="dipole")
    jobs = []
    if family == "dipole"
        for (ro, re) in ((0.25, 800), (0.6, 1000), (1.5, 1400))
            for mode in ("ctrl", "const_bkm", "pulsed_bkm")
                push!(jobs, (family="dipole", Ro=ro, Re=re, mode=mode,
                             name="ro$(ro)_$(mode)"))
            end
        end
    else
        for re in (500, 1000, 1600)
            for (mode, gain) in (("ctrl", 0.0), ("bkm", 0.5), ("bkm", 1.0), ("enstrophy", 0.5))
                push!(jobs, (family="taylor_green", Re=re, mode=mode, gain=gain,
                             name="re$(re)_$(mode)_g$(gain)"))
            end
        end
    end
    return jobs
end

# --------------------------------------------------- realistic physics
# Portable splitmix64 stream (bit-identical to pygyre.physics): pure uint64
# arithmetic, exact divisions by powers of two, no transcendentals — Python
# and Julia draw the SAME random forcing / random initial fields.
const MASK64 = typemax(UInt64)
const SM_GOLDEN = 0x9E3779B97F4A7C15
const SM_MIX1 = 0xBF58476D1CE4E5B9
const SM_MIX2 = 0x94D049BB133111EB

function splitmix64_next(state::UInt64)
    state = state + SM_GOLDEN
    z = state
    z = (z ⊻ (z >> 30)) * SM_MIX1
    z = (z ⊻ (z >> 27)) * SM_MIX2
    z = z ⊻ (z >> 31)
    return state, z
end

unit01(z::UInt64) = Float64(z >> 11) * 2.0^-53   # exact division by 2^53

k2_of(kx::Int, ky::Int, kz::Int) = kx * kx + ky * ky + kz * kz

"""Plane weights so that Σ w|û|²/N⁶ = ⟨|u|²⟩ over stored rfft spectra."""
plane_weights(g::GyreGrid) =
    g.fft === :rfft ? ifelse.(g.kz .== 0, 1.0, 2.0) : ones(Float64, size(g.k2))

"""Ekman absorber μ(k) = μ0 for integer k² ≤ ke²."""
ekman_mask(g::GyreGrid, mu0::Real, ke::Int) =
    ifelse.(g.k2 .<= Float64(ke * ke), Float64(mu0), 0.0)

"""⟨|f|²⟩ over the stored spectrum (plane-weight aware)."""
function spectral_field_norm(g::GyreGrid, f)
    w = plane_weights(g)
    s = sum(w .* (abs2.(comp(f, 1)) .+ abs2.(comp(f, 2)) .+ abs2.(comp(f, 3))))
    return s / g.N^6
end

"""Canonical stored-cell list for the band ksq_lo ≤ k² ≤ ksq_hi (the
iteration order matches pygyre.physics exactly)."""
function shell_cells(g::GyreGrid, ksq_lo::Int, ksq_hi::Int)
    N = g.N
    k1 = [i - 1 < N ÷ 2 ? i - 1 : i - 1 - N for i in 1:N]
    kh = size(g.k2, 3)
    cells = Tuple{Int,Int,Int,Int,Int,Int}[]
    nmax = g.fft === :rfft ? kh : N ÷ 2 + 1
    for kzi in 1:nmax
        kz = k1[kzi]
        for kyj in 1:N
            ky = k1[kyj]
            for kxi in 1:N
                kx = k1[kxi]
                k2 = k2_of(kx, ky, kz)
                (ksq_lo <= k2 <= ksq_hi && k2 > 0) || continue
                if g.fft === :rfft && (kz == 0 || kz == -(N ÷ 2))
                    (kx > 0 || (kx == 0 && ky > 0)) || continue
                end
                push!(cells, (kxi, kyj, kzi, kx, ky, kz))
            end
        end
    end
    return cells
end

"""White-in-time divergence-free shell forcing, normalised so the physical
rms of the force field equals `amp`. Identical numbers in Python and Julia."""
mutable struct ShellForcing
    grid::GyreGrid
    ksq_lo::Int
    ksq_hi::Int
    amp::Float64
    seed::UInt64
    cells::Vector{Tuple{Int,Int,Int,Int,Int,Int}}
    nmodes::Int
end

function ShellForcing(g::GyreGrid; ksq_lo::Int=4, ksq_hi::Int=18,
                      amp::Real=0.3, seed::Integer=20260101)
    cells = shell_cells(g, ksq_lo, ksq_hi)
    ShellForcing(g, ksq_lo, ksq_hi, Float64(amp), UInt64(seed) & MASK64,
                 cells, length(cells))
end

function forcing_hat(sf::ShellForcing, step::Integer)
    g = sf.grid
    f = zeros(ComplexF64, spectral_shape(g))
    state = sf.seed ⊻ (UInt64(step + 1) * SM_GOLDEN)
    N = g.N
    for (kxi, kyj, kzi, kx, ky, kz) in sf.cells
        state, z1 = splitmix64_next(state)
        state, z2 = splitmix64_next(state)
        state, z3 = splitmix64_next(state)
        a = 2.0 * unit01(z1) - 1.0
        b = 2.0 * unit01(z2) - 1.0
        c = 2.0 * unit01(z3) - 1.0
        kdot = kx * a + ky * b + kz * c
        inv = 1.0 / k2_of(kx, ky, kz)
        fx = a - kx * kdot * inv
        fy = b - ky * kdot * inv
        fz = c - kz * kdot * inv
        f[1, kxi, kyj, kzi] = ComplexF64(fx, 0.0)
        f[2, kxi, kyj, kzi] = ComplexF64(fy, 0.0)
        f[3, kxi, kyj, kzi] = ComplexF64(fz, 0.0)
        if g.fft === :rfft && (kz == 0 || kz == -(N ÷ 2))
            mx, my = mod(1 - kxi, N) + 1, mod(1 - kyj, N) + 1
            f[1, mx, my, kzi] = ComplexF64(fx, 0.0)
            f[2, mx, my, kzi] = ComplexF64(fy, 0.0)
            f[3, mx, my, kzi] = ComplexF64(fz, 0.0)
        elseif g.fft === :full
            mx, my, mz = mod(1 - kxi, N) + 1, mod(1 - kyj, N) + 1, mod(1 - kzi, N) + 1
            f[1, mx, my, mz] = ComplexF64(fx, 0.0)
            f[2, mx, my, mz] = ComplexF64(fy, 0.0)
            f[3, mx, my, mz] = ComplexF64(fz, 0.0)
        end
    end
    if g.fft === :full
        f[:, 1, 1, 1] .= 0.0
    end
    w = plane_weights(g)
    s = sum(w .* (abs2.(comp(f, 1)) .+ abs2.(comp(f, 2)) .+ abs2.(comp(f, 3))))
    s > 0 && (f .*= sf.amp * g.N^3 / sqrt(s))   # ⟨|f|²⟩ = amp² (Parseval)
    return f
end

"""Deterministic turbulent IC: random divergence-free velocity on
k² ≤ ksq_hi with ⟨|u|²⟩ = amp² (the same portable stream)."""
function random_velocity_hat(g::GyreGrid, seed::Integer, ksq_hi::Int=9,
                             amp::Real=1.0)
    N = g.N
    u = zeros(ComplexF64, spectral_shape(g))
    k1 = [i - 1 < N ÷ 2 ? i - 1 : i - 1 - N for i in 1:N]
    kh = size(g.k2, 3)
    cells = Tuple{Int,Int,Int,Int,Int,Int}[]
    nmax = g.fft === :rfft ? kh : N ÷ 2 + 1
    for kzi in 1:nmax
        kz = k1[kzi]
        for kyj in 1:N
            ky = k1[kyj]
            for kxi in 1:N
                kx = k1[kxi]
                (0 < k2_of(kx, ky, kz) <= ksq_hi) || continue
                if g.fft === :rfft && (kz == 0 || kz == -(N ÷ 2))
                    (kx > 0 || (kx == 0 && ky > 0)) || continue
                end
                push!(cells, (kxi, kyj, kzi, kx, ky, kz))
            end
        end
    end
    state = UInt64(seed) & MASK64
    for (kxi, kyj, kzi, kx, ky, kz) in cells
        state, z1 = splitmix64_next(state)
        state, z2 = splitmix64_next(state)
        state, z3 = splitmix64_next(state)
        a = 2.0 * unit01(z1) - 1.0
        b = 2.0 * unit01(z2) - 1.0
        c = 2.0 * unit01(z3) - 1.0
        kdot = kx * a + ky * b + kz * c
        inv = 1.0 / k2_of(kx, ky, kz)
        u[1, kxi, kyj, kzi] = ComplexF64(a - kx * kdot * inv, 0.0)
        u[2, kxi, kyj, kzi] = ComplexF64(b - ky * kdot * inv, 0.0)
        u[3, kxi, kyj, kzi] = ComplexF64(c - kz * kdot * inv, 0.0)
        if g.fft === :rfft && (kz == 0 || kz == -(N ÷ 2))
            mx, my = mod(1 - kxi, N) + 1, mod(1 - kyj, N) + 1
            u[1, mx, my, kzi] = ComplexF64(a - kx * kdot * inv, 0.0)
            u[2, mx, my, kzi] = ComplexF64(b - ky * kdot * inv, 0.0)
            u[3, mx, my, kzi] = ComplexF64(c - kz * kdot * inv, 0.0)
        elseif g.fft === :full
            mx, my, mz = mod(1 - kxi, N) + 1, mod(1 - kyj, N) + 1, mod(1 - kzi, N) + 1
            u[1, mx, my, mz] = ComplexF64(a - kx * kdot * inv, 0.0)
            u[2, mx, my, mz] = ComplexF64(b - ky * kdot * inv, 0.0)
            u[3, mx, my, mz] = ComplexF64(c - kz * kdot * inv, 0.0)
        end
    end
    if g.fft === :full
        u[:, 1, 1, 1] .= 0.0
    end
    nrm = spectral_field_norm(g, u)
    nrm > 0 && (u .*= amp / sqrt(nrm))
    return project_solenoidal!(g, u)
end

"""Portable random scalar on k² ≤ 9 (its own splitmix stream), ⟨b²⟩ = amp²."""
function random_scalar_hat(g::GyreGrid, seed::Integer, amp::Real)
    N = g.N
    b = zeros(ComplexF64, spectral_shape(g))
    k1 = [i - 1 < N ÷ 2 ? i - 1 : i - 1 - N for i in 1:N]
    kh = size(g.k2, 3)
    state = UInt64(seed) & MASK64
    nmax = g.fft === :rfft ? kh : N ÷ 2 + 1
    for kzi in 1:nmax
        kz = k1[kzi]
        for kyj in 1:N
            ky = k1[kyj]
            for kxi in 1:N
                kx = k1[kxi]
                (0 < k2_of(kx, ky, kz) <= 9) || continue
                if g.fft === :rfft && (kz == 0 || kz == -(N ÷ 2))
                    (kx > 0 || (kx == 0 && ky > 0)) || continue
                end
                state, z1 = splitmix64_next(state)
                val = 2.0 * unit01(z1) - 1.0
                b[1, kxi, kyj, kzi] = ComplexF64(val, 0.0)
                if g.fft === :rfft && (kz == 0 || kz == -(N ÷ 2))
                    b[1, mod(1 - kxi, N) + 1, mod(1 - kyj, N) + 1, kzi] = ComplexF64(val, 0.0)
                elseif g.fft === :full
                    b[1, mod(1 - kxi, N) + 1, mod(1 - kyj, N) + 1, mod(1 - kzi, N) + 1] = ComplexF64(val, 0.0)
                end
            end
        end
    end
    if g.fft === :full
        b[:, 1, 1, 1] .= 0.0
    end
    w = plane_weights(g)
    s = sum(w .* abs2.(comp(b, 1))) / g.N^6
    s > 0 && (b .*= amp / sqrt(s))
    return b
end

# ---------------------------------------------- forced Boussinesq family
mutable struct ForcedBoussinesqRun
    grid::GyreGrid
    Ro::Float64; Re::Float64; scheme::String
    T::Float64; dt::Float64; f_cor::Float64; nu::Float64; nsteps::Int
    forcing::ShellForcing
    mu::Array{Float64,3}
    Nbsq::Float64; kappa::Float64; scalar_on::Bool
    E_u::Array{Float64,3}; E_b::Array{Float64,3}
    u_hat::Array{ComplexF64,4}
    b_hat::Array{ComplexF64,4}
    step::Int; done::Bool
    peak_omega::Float64; peak_u_hat::Array{ComplexF64,4}
    ks_hist::Dict{String,Vector{Float64}}
    slope_alpha::Union{Nothing,Float64}
    wall_seconds::Float64
    label::String
    mode::String; g_coeff::Float64; t_on::Float64; t_off::Float64
    ibkm::Float64; eps_gyre_cum::Float64
    beta::Float64                    # beta-plane f(y) = f0 + β·y (0 = f-plane)
    f_arr::Union{Nothing,Vector{Float64}}
end

function ForcedBoussinesqRun(g::GyreGrid; Ro=0.6, Re=1000, T=4.0, dt=0.025,
                             scheme="rk4", ic="tg", ic_seed=7,
                             ksq_lo_f=4, ksq_hi_f=18, force_amp=0.3,
                             force_seed=20260101, mu0=0.0, ke=2,
                             Nbsq=0.0, kappa=0.0, b_amp=1.0, b_seed=20260102,
                             label="", mode="ctrl", g_coeff=1.0,
                             t_on=0.75, t_off=2.15, beta=0.0)
    scheme in ("rk2_if", "rk3", "rk4") ||
        error("scheme must be rk2_if | rk3 | rk4")
    forcing = ShellForcing(g; ksq_lo=ksq_lo_f, ksq_hi=ksq_hi_f,
                           amp=force_amp, seed=force_seed)
    mu = ekman_mask(g, mu0, Int(ke))
    scalar_on = Nbsq > 0.0 || kappa > 0.0
    lin_u = (1.0 / Float64(Re)) .* g.k2 .+ mu
    E_u = exp.(-(lin_u .* dt))
    E_b = scalar_on ? exp.(-((Float64(kappa)) .* g.k2 .* dt)) :
        zeros(Float64, size(g.k2))
    u_hat = ic == "tg" ? init_taylor_green(g) : random_velocity_hat(g, ic_seed)
    project_solenoidal!(g, u_hat)
    b_hat = scalar_on ? random_scalar_hat(g, b_seed, b_amp) :
        zeros(ComplexF64, spectral_shape(g))
    hists = Dict(k => Float64[] for k in
        ("t", "E", "Omega", "wmax", "eps_nu", "eps_ek", "eps_for",
         "B_flux", "var_b", "chi", "I_BKM", "g_eff", "gyre_power",
         "gate_frac"))
    # beta-plane: f(y) = f0 + β·y on the y axis (array axis 3). The same
    # construction as pygyre: y_j = j·(2π/N) — one correctly-rounded product
    # of exact values (2π/N is a power-of-two division), so the f profile is
    # bit-identical across engines; the Coriolis force does no work.
    beta_f = Float64(beta)
    fcor = 1.0 / Float64(Ro)
    f_arr = beta_f != 0.0 ? fcor .+ beta_f .* ((0:(g.N - 1)) .* (2π / g.N)) :
            nothing
    ForcedBoussinesqRun(g, Float64(Ro), Float64(Re), scheme, Float64(T),
                        Float64(dt), fcor, 1.0 / Float64(Re),
                        round(Int, T / dt), forcing, mu, Float64(Nbsq),
                        Float64(kappa), scalar_on, E_u, E_b, u_hat, b_hat,
                        0, false, -1.0, copy(u_hat), hists, nothing,
                        0.0, label == "" ? "forced_ro$(Ro)_re$(Re)" : label,
                        String(mode), Float64(g_coeff), Float64(t_on),
                        Float64(t_off), 0.0, 0.0, beta_f, f_arr)
end

function _fb_dot(run::ForcedBoussinesqRun, a, b)
    w = plane_weights(run.grid)
    n = min(size(a, 1), size(b, 1))
    s = 0.0
    for c in 1:n
        s += sum(w .* real.(conj.(a[c, :, :, :]) .* b[c, :, :, :]))
    end
    return s / run.grid.N^6
end

function _fb_metrics(run::ForcedBoussinesqRun)
    g = run.grid
    w_hat = mk3(g)
    curl_hat!(g, run.u_hat, w_hat)
    u_r = ifftn3(g, run.u_hat)
    w_r = ifftn3(g, w_hat)
    w = plane_weights(g)
    p2_u = abs2.(comp(run.u_hat, 1)) .+ abs2.(comp(run.u_hat, 2)) .+
           abs2.(comp(run.u_hat, 3))
    energy = 0.5 * sum(w .* p2_u) / g.N^6
    omega = 0.5 * sum(w .* (abs2.(comp(w_hat, 1)) .+ abs2.(comp(w_hat, 2)) .+
                            abs2.(comp(w_hat, 3)))) / g.N^6
    wmag2 = w_r[1, :, :, :].^2 .+ w_r[2, :, :, :].^2 .+ w_r[3, :, :, :].^2
    wmax = sqrt(maximum(wmag2))
    # scheme dissipation of the exact linear operator over one step
    eps_nu = sum(w .* p2_u .* (1.0 .- run.E_u)) / (2.0 * run.dt * g.N^6)
    ek = sum(w .* run.mu .* p2_u) / g.N^6
    return u_r, w_r, w_hat, energy, omega, wmax, eps_nu, ek
end

function _fb_rhs_u(run::ForcedBoussinesqRun, uh, u_r, w_r, b_r, f_brake)
    g = run.grid
    r = similar(u_r)
    # f(y) rides on the SECOND spatial axis of the (N,N,N) physical view
    # (x, y, z): a 3-D (1, N, 1) factor broadcasts onto dim 2 = y, exactly
    # like the pygyre reshape (1, N, 1). A 4-D factor would land on z.
    fbeta = run.f_arr === nothing ? run.f_cor :
            reshape(run.f_arr, 1, length(run.f_arr), 1)
    r[1, :, :, :] .= comp(u_r, 2) .* comp(w_r, 3) .- comp(u_r, 3) .* comp(w_r, 2) .+
                     fbeta .* comp(u_r, 2)
    r[2, :, :, :] .= comp(u_r, 3) .* comp(w_r, 1) .- comp(u_r, 1) .* comp(w_r, 3) .-
                     fbeta .* comp(u_r, 1)
    r[3, :, :, :] .= comp(u_r, 1) .* comp(w_r, 2) .- comp(u_r, 2) .* comp(w_r, 1)
    if run.Nbsq > 0.0 && b_r !== nothing
        r[3, :, :, :] .+= b_r[1, :, :, :]   # + b ẑ (active stratification)
    end
    r[1, :, :, :] .+= f_brake[1, :, :, :]   # phase-gyre force (zeros when off)
    r[2, :, :, :] .+= f_brake[2, :, :, :]
    r[3, :, :, :] .+= f_brake[3, :, :, :]
    rh = fft3(g, r)
    dealias!(g, rh)
    project_solenoidal!(g, rh)
    return rh
end

function _fb_rhs_b(run::ForcedBoussinesqRun, bh, u_r)
    g = run.grid
    grad_hat = im .* g.kvec .* reshape(comp(bh, 1), 1, size(g.k2)...)
    grad_r = ifftn3(g, grad_hat)
    adv = u_r[1, :, :, :] .* grad_r[1, :, :, :] .+
          u_r[2, :, :, :] .* grad_r[2, :, :, :] .+
          u_r[3, :, :, :] .* grad_r[3, :, :, :] .+ run.Nbsq .* u_r[3, :, :, :]
    out = zeros(ComplexF64, spectral_shape(g))
    out[1, :, :, :] = .-fft3(g, adv)
    dealias!(g, out)
    return out
end

function step_once!(run::ForcedBoussinesqRun)
    run.done && return run
    g = run.grid
    step = run.step
    t = step * run.dt
    u_r, w_r, w_hat, E, omega, wmax, eps_nu, eps_ek = _fb_metrics(run)
    so = run.scalar_on
    b_r = so ? ifftn3(g, run.b_hat) : nothing
    B_flux = so ? _fb_dot(run, run.u_hat[2:3, :, :, :], run.b_hat) : 0.0
    w = plane_weights(g)
    var_b = so ? sum(w .* abs2.(comp(run.b_hat, 1))) / g.N^6 : 0.0
    chi = 0.0
    if so
        chi = sum(w .* abs2.(comp(run.b_hat, 1)) .* (1.0 .- run.E_b.^2)) /
              (2.0 * run.dt * g.N^6)
    end
    f_hat = forcing_hat(run.forcing, step)
    eps_for = _fb_dot(run, run.u_hat, f_hat)

    # phase-gyre diagnostics on the dipole cadence (trapezoids from step 1)
    gyre_power = 0.0
    g_eff_now = 0.0
    brake_diag = nothing
    fb_t = nothing
    h = run.ks_hist
    if step > 0
        prev_wmax = h["wmax"][end]
        run.ibkm += 0.5 * (prev_wmax + wmax) * run.dt
        fb_t, gyre_power, g_eff_now, _, brake_diag = brake_force_only(
            g, u_r, w_r, run.f_cor, run.g_coeff, run.mode, t,
            run.t_on, run.t_off)
        run.eps_gyre_cum += gyre_power * run.dt
    end

    if omega > run.peak_omega
        run.peak_omega = omega
        run.peak_u_hat = copy(run.u_hat)
    end

    push!(h["t"], jsround(t, 10000))
    push!(h["E"], jsround(E, 100000))
    push!(h["Omega"], jsround(omega, 100000))
    push!(h["wmax"], jsround(wmax, 100000))
    push!(h["eps_nu"], jsround(eps_nu, 1000000))
    push!(h["eps_ek"], jsround(eps_ek, 1000000))
    push!(h["eps_for"], jsround(eps_for, 1000000))
    push!(h["B_flux"], jsround(B_flux, 1000000))
    push!(h["var_b"], jsround(var_b, 100000))
    push!(h["chi"], jsround(chi, 1000000))
    push!(h["I_BKM"], jsround(run.ibkm, 100000))
    push!(h["g_eff"], jsround(g_eff_now, 10000))
    push!(h["gyre_power"], jsround(gyre_power, 1000000))
    push!(h["gate_frac"], jsround(brake_diag === nothing ? 0.0 :
                                  brake_diag["gate_frac"], 10000))

    if step == run.nsteps
        run.done = true
        return run
    end

    fb1 = fb_t === nothing ? brake_force_only(g, u_r, w_r, run.f_cor,
                                              run.g_coeff, run.mode, t,
                                              run.t_on, run.t_off)[1] : fb_t
    F = f_hat
    k1u = _fb_rhs_u(run, run.u_hat, u_r, w_r, b_r, fb1) .+ F
    k1b = so ? _fb_rhs_b(run, run.b_hat, u_r) : nothing

    if run.scheme == "rk2_if"
        Eu = run.E_u
        vh = reshape(Eu, 1, size(Eu)...)
        vb = so ? reshape(run.E_b, 1, size(run.E_b)...) : nothing
        u_pred = (run.u_hat .+ run.dt .* k1u) .* vh
        project_solenoidal!(g, u_pred)
        w_pred = mk3(g)
        curl_hat!(g, u_pred, w_pred)
        u_pred_r = ifftn3(g, u_pred)
        w_pred_r = ifftn3(g, w_pred)
        b_pred = so ? (run.b_hat .+ run.dt .* k1b) .* vb : nothing
        b_pred_r = so ? ifftn3(g, b_pred) : nothing
        fb2 = brake_force_only(g, u_pred_r, w_pred_r, run.f_cor, run.g_coeff,
                               run.mode, t + run.dt, run.t_on, run.t_off)[1]
        k2u = _fb_rhs_u(run, u_pred, u_pred_r, w_pred_r, b_pred_r, fb2) .+ F
        run.u_hat = run.u_hat .* vh .+ (0.5 * run.dt) .* (k1u .* vh .+ k2u)
        project_solenoidal!(g, run.u_hat)
        if so
            k2b = _fb_rhs_b(run, b_pred, u_pred_r)
            run.b_hat = run.b_hat .* vb .+ (0.5 * run.dt) .* (k1b .* vb .+ k2b)
        end
        run.step += 1
        return run
    end

    # rk3 / rk4 in integrating-factor form: exact linear operators between
    # the stages (the same construction as the pygyre port)
    E_u, E_b = run.E_u, run.E_b
    Eih_u = sqrt.(E_u)
    Eih_b = so ? sqrt.(E_b) : nothing
    one_m = ones(Float64, size(E_u))

    function G_u(Uu, Ub, Es_u, Ei_u, tt)
        u_st = reshape(Es_u, 1, size(Es_u)...) .* Uu
        b_st = so ? reshape(Eih_b, 1, size(Eih_b)...) .* Ub : nothing
        u_r_s = ifftn3(g, u_st)
        w_s = mk3(g)
        curl_hat!(g, u_st, w_s)
        w_r_s = ifftn3(g, w_s)
        b_r_s = so ? ifftn3(g, b_st) : nothing
        fb_s = brake_force_only(g, u_r_s, w_r_s, run.f_cor, run.g_coeff,
                                run.mode, tt, run.t_on, run.t_off)[1]
        ru = _fb_rhs_u(run, u_st, u_r_s, w_r_s, b_r_s, fb_s) .+ F
        return reshape(Ei_u, 1, size(Ei_u)...) .* project_solenoidal!(g, ru)
    end

    function G_b(Ub, Uu, Es_u, Ei_u)
        u_st = reshape(Es_u, 1, size(Es_u)...) .* Uu
        b_st = reshape(Eih_b, 1, size(Eih_b)...) .* Ub
        u_r_s = ifftn3(g, u_st)
        rb = _fb_rhs_b(run, b_st, u_r_s)
        return reshape(1.0 ./ Eih_b, 1, size(Eih_b)...) .* rb
    end

    U = copy(run.u_hat)
    B = so ? copy(run.b_hat) : nothing

    if run.scheme == "rk3"   # 3-stage, stage times 0, dt, dt/2
        k1u = G_u(U, B, one_m, one_m, t)
        k1b = so ? G_b(B, U, one_m, one_m) : nothing
        Bu2 = so ? B .+ run.dt .* k1b : nothing
        k2u = G_u(U .+ run.dt .* k1u, Bu2, E_u, 1.0 ./ E_u, t + run.dt)
        k2b = so ? G_b(Bu2, U .+ run.dt .* k1u, E_u, 1.0 ./ E_u) : nothing
        Bu3 = so ? B .+ 0.25 * run.dt .* (k1b .+ k2b) : nothing
        k3u = G_u(U .+ 0.25 * run.dt .* (k1u .+ k2u), Bu3, Eih_u, 1.0 ./ Eih_u,
                  t + 0.5 * run.dt)
        k3b = so ? G_b(Bu3, U .+ 0.25 * run.dt .* (k1u .+ k2u), Eih_u, 1.0 ./ Eih_u) : nothing
        run.u_hat = reshape(E_u, 1, size(E_u)...) .*
                    (U .+ (run.dt / 6.0) .* (k1u .+ k2u .+ 2.0 .* k3u))
        if so
            run.b_hat = reshape(E_b, 1, size(E_b)...) .*
                        (B .+ (run.dt / 6.0) .* (k1b .+ k2b .+ 2.0 .* k3b))
        end
    else                     # rk4: stage times 0, dt/2, dt/2, dt
        k1u = G_u(U, B, one_m, one_m, t)
        k1b = so ? G_b(B, U, one_m, one_m) : nothing
        Bu2 = so ? B .+ 0.5 * run.dt .* k1b : nothing
        k2u = G_u(U .+ 0.5 * run.dt .* k1u, Bu2, Eih_u, 1.0 ./ Eih_u,
                  t + 0.5 * run.dt)
        k2b = so ? G_b(Bu2, U .+ 0.5 * run.dt .* k1u, Eih_u, 1.0 ./ Eih_u) : nothing
        Bu3 = so ? B .+ 0.5 * run.dt .* k2b : nothing
        k3u = G_u(U .+ 0.5 * run.dt .* k2u, Bu3, Eih_u, 1.0 ./ Eih_u,
                  t + 0.5 * run.dt)
        k3b = so ? G_b(Bu3, U .+ 0.5 * run.dt .* k2u, Eih_u, 1.0 ./ Eih_u) : nothing
        Bu4 = so ? B .+ run.dt .* k3b : nothing
        k4u = G_u(U .+ run.dt .* k3u, Bu4, E_u, 1.0 ./ E_u, t + run.dt)
        k4b = so ? G_b(Bu4, U .+ run.dt .* k3u, E_u, 1.0 ./ E_u) : nothing
        run.u_hat = reshape(E_u, 1, size(E_u)...) .* (U .+ (run.dt / 6.0) .*
                     (k1u .+ 2.0 .* k2u .+ 2.0 .* k3u .+ k4u))
        if so
            run.b_hat = reshape(E_b, 1, size(E_b)...) .* (B .+ (run.dt / 6.0) .*
                        (k1b .+ 2.0 .* k2b .+ 2.0 .* k3b .+ k4b))
        end
    end
    project_solenoidal!(g, run.u_hat)
    run.step += 1
    return run
end

function run_all!(run::ForcedBoussinesqRun)
    t0 = time()
    while !run.done
        step_once!(run)
    end
    run.wall_seconds = time() - t0
    return run
end

"""Least-squares log-log slope −α of E(k) over k ∈ [k_lo, k_hi]."""
function fit_slope(ks::Vector{Int}, ek::Vector{Float64}, k_lo::Real, k_hi::Real)
    xs = Float64[]; ys = Float64[]
    for (k, e) in zip(ks, ek)
        if k_lo <= k <= k_hi && e > 0
            push!(xs, log(k)); push!(ys, log(e))
        end
    end
    n = length(xs)
    n < 4 && return nothing
    mx = sum(xs) / n; my = sum(ys) / n
    sxy = sum((x - mx) * (y - my) for (x, y) in zip(xs, ys))
    sxx = sum((x - mx)^2 for x in xs)
    return -sxy / sxx
end

function finish_summary(run::ForcedBoussinesqRun)
    h = run.ks_hist
    g = run.grid
    n = length(h["E"])
    q = max(1, n ÷ 4)
    _mean(key) = sum(h[key][n-q+1:n]) / q

    function _res(keys_lin)
        out = Float64[]
        E = h["E"]
        for i in 2:n
            lhs = (E[i] - E[i-1]) / run.dt
            expected = 0.0
            for (key, sgn) in keys_lin
                expected += sgn * 0.5 * (h[key][i] + h[key][i-1])
            end
            push!(out, abs(lhs - expected))
        end
        return out
    end

    res_ke = _res([("B_flux", 1.0), ("eps_nu", -1.0), ("eps_for", 1.0),
                   ("gyre_power", -1.0)])
    res_b = nothing; res_tot = nothing
    if run.scalar_on
        VB = h["var_b"]
        rb = Float64[]
        for i in 2:n
            lhs = (VB[i] - VB[i-1]) / run.dt
            expected = -2.0 * run.Nbsq * 0.5 * (h["B_flux"][i] + h["B_flux"][i-1]) -
                       (h["chi"][i] + h["chi"][i-1])
            push!(rb, abs(lhs - expected))
        end
        res_b = isempty(rb) ? 0.0 : sum(rb) / length(rb)
        if run.Nbsq > 0.0
            rt = Float64[]
            for i in 2:n
                TE0 = h["E"][i-1] + h["var_b"][i-1] / (2.0 * run.Nbsq)
                TE1 = h["E"][i] + h["var_b"][i] / (2.0 * run.Nbsq)
                lhs = (TE1 - TE0) / run.dt
                expected = -0.5 * (h["eps_nu"][i] + h["eps_nu"][i-1]) +
                           0.5 * (h["eps_for"][i] + h["eps_for"][i-1]) -
                           0.5 * (h["gyre_power"][i] + h["gyre_power"][i-1]) -
                           0.5 * (h["chi"][i] + h["chi"][i-1]) / run.Nbsq
                push!(rt, abs(lhs - expected))
            end
            res_tot = isempty(rt) ? 0.0 : sum(rt) / length(rt)
        else
            res_tot = res_b
        end
    else
        res_tot = isempty(res_ke) ? 0.0 : sum(res_ke) / length(res_ke)
    end
    res_ke = isempty(res_ke) ? 0.0 : sum(res_ke) / length(res_ke)

    ks, ek_last = energy_spectrum(g, run.peak_u_hat)
    slope = nothing
    k_lo = max(2.0, g.N / 8.0)
    k_hi = min(g.kmax, 3.0 * g.N / 8.0)
    slope = fit_slope(ks, ek_last, k_lo, k_hi)

    return Dict{String,Any}(
        "family" => "forced_boussinesq", "label" => run.label,
        "scheme" => run.scheme, "fft" => string(run.grid.fft),
        "dealias" => run.grid.dealias_mode,
        "Ro" => run.Ro, "Re" => run.Re, "f_star" => jsround(run.f_cor, 10000),
        "beta" => run.beta,
        "mode" => run.mode,
        "g_coeff" => run.mode == "ctrl" ? 0.0 : run.g_coeff,
        "t_on" => run.mode == "pulsed_bkm" ? run.t_on : nothing,
        "t_off" => run.mode == "pulsed_bkm" ? run.t_off : nothing,
        "I_BKM" => jsround(run.ibkm, 100000),
        "eps_gyre_cum" => jsround(run.eps_gyre_cum, 1000000),
        "g_eff_max" => jsround(maximum(h["g_eff"]), 10000),
        "Nbsq" => run.Nbsq, "kappa" => run.kappa,
        "mu0" => maximum(run.mu), "force_amp" => run.forcing.amp,
        "force_seed" => Int(run.forcing.seed), "nmodes_f" => run.forcing.nmodes,
        "N" => g.N,
        "E_final" => h["E"][end],
        "E_mean_last_q" => jsround(_mean("E"), 100000),
        "Omega_mean_last_q" => jsround(_mean("Omega"), 100000),
        "wmax_peak" => jsround(maximum(h["wmax"]), 100000),
        "eps_nu_mean" => jsround(_mean("eps_nu"), 1000000),
        "eps_ek_mean" => jsround(_mean("eps_ek"), 1000000),
        "eps_for_mean" => jsround(_mean("eps_for"), 1000000),
        "B_flux_mean" => jsround(_mean("B_flux"), 1000000),
        "var_b_final" => h["var_b"][end],
        "chi_mean" => jsround(_mean("chi"), 1000000),
        "budget_ke_rms" => jsround(res_ke, 1000),
        "budget_b_rms" => res_b,
        "budget_tot_rms" => res_tot,
        "slope_alpha" => slope,
        "spectrum" => Dict("k" => ks, "E_k" => ek_last),
        "wall_seconds" => run.wall_seconds,
        "timeseries" => h,
    )
end

end # module
