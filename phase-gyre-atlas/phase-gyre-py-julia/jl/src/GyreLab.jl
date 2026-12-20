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
