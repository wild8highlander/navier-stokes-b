# run_lab.jl — the GyreLab command-line interface.
#
#   julia --project=. run_lab.jl run    --family dipole --N 128 --Ro 0.6 --Re 1000 \
#                                        --mode pulsed_bkm --out out/run --csv --summary
#   julia --project=. run_lab.jl verify                        (pinned ledgers)
#   julia --project=. run_lab.jl sweep  --family dipole --out out/sweep
#   julia --project=. run_lab.jl forecast --family dipole --Ro 0.9 --mode const_bkm
#
# The forecast command needs the archive dataset; pass --dataset ../data/forecast_dataset.json
# (path relative to this folder: the repo layout is jl/ + data/).
using GyreLab
using JSON
using Printf

function parse_opts(args)
    opts = Dict{String,Any}()
    i = 1
    while i <= length(args)
        a = args[i]
        if startswith(a, "--")
            key = a[3:end]
            if i < length(args) && !startswith(args[i+1], "--")
                opts[key] = args[i+1]
                i += 2
            else
                opts[key] = true
                i += 1
            end
        else
            i += 1
        end
    end
    return opts
end

_geti(o, k, d) = haskey(o, k) ? parse(Int, o[k]) : d
_getf(o, k, d) = haskey(o, k) ? parse(Float64, o[k]) : d
_gets(o, k, d) = haskey(o, k) ? o[k] : d
_has(o, k) = get(o, k, false) == true

function dataset_path(o)
    here = dirname(@__FILE__)
    get(o, "dataset", joinpath(dirname(here), "data", "forecast_dataset.json"))
end

function cmd_run(o)
    family = _gets(o, "family", "dipole")
    N = _geti(o, "N", 32)
    fftm = Symbol(_gets(o, "fft", "full"))
    g = GyreGrid(N; fft=fftm, dealias=_gets(o, "dealias", "cube"))
    out = _gets(o, "out", "out/run")
    mkpath(out)
    if family == "dipole"
        run = DipoleRun(g; Ro=_getf(o, "Ro", 0.6), Re=_getf(o, "Re", 1000),
                        mode=_gets(o, "mode", "ctrl"), g_coeff=_getf(o, "gain", 1.0),
                        scheme=_gets(o, "scheme", "rk2_if"),
                        T=_getf(o, "T", 4.0), dt=_getf(o, "dt", 0.025))
        run_all!(run)
        s = finish_summary(run)
    elseif family == "forced_boussinesq"
        run = ForcedBoussinesqRun(g; Ro=_getf(o, "Ro", 0.6), Re=_getf(o, "Re", 1000),
                                  scheme=_gets(o, "scheme", "rk4"),
                                  force_amp=_getf(o, "force-amp", 0.3),
                                  force_seed=Int(_getf(o, "force-seed", 20260101)),
                                  mu0=_getf(o, "mu0", 0.0), ke=Int(_getf(o, "ke", 2)),
                                  Nbsq=_getf(o, "nbsq", 0.0),
                                  kappa=_getf(o, "kappa", 0.0),
                                  beta=_getf(o, "beta", 0.0),
                                  T=_getf(o, "T", 4.0), dt=_getf(o, "dt", 0.025))
        run_all!(run)
        s = finish_summary(run)
    else
        run = TaylorGreenRun(g; Re=_getf(o, "Re", 500), mode=_gets(o, "mode", "ctrl"),
                             gain=_getf(o, "gain", 0.0), T=_getf(o, "T", 10.0),
                             dt=_getf(o, "dt", 0.025))
        run_all!(run)
        s = finish_summary(run)
    end
    if _has(o, "csv")
        println("csv: ", GyreLab.metrics_csv(s, joinpath(out, "metrics.csv")))
    end
    if _has(o, "summary")
        println("json: ", GyreLab.save_summary_json(s, joinpath(out, "summary.json")))
    end
    if _has(o, "vti")
        w_r = GyreLab.vorticity_physical(g, run.peak_u_hat)
        w_mag = sqrt.(w_r[1, :, :, :].^2 .+ w_r[2, :, :, :].^2 .+ w_r[3, :, :, :].^2)
        println("vti: ", GyreLab.write_vti(joinpath(out, "vorticity_peak.vti"),
              Dict("vorticity_magnitude" => w_mag, "omega_z" => w_r[3, :, :, :])))
    end
    if family == "dipole" || family == "taylor_green"
        println("Ω_peak=$(s["Omega_peak"])  I_BKM=$(s["I_BKM"])  budget=$(get(s, "budget_residual_max", 0))  wall=$(s["wall_seconds"])s")
    else
        println("E_mean=$(s["E_mean_last_q"])  budget_ke=$(s["budget_ke_rms"])  budget_tot=$(get(s, "budget_tot_rms", get(s, "budget_b_rms", 0)))  wall=$(s["wall_seconds"])s")
    end
    return s
end

function cmd_convergence(o)
    N = _geti(o, "N", 32); Nhi = _geti(o, "n-hi", 64)
    Ro = _getf(o, "Ro", 0.6); Re = _getf(o, "Re", 1000)
    T = _getf(o, "T", 2.0); dt = _getf(o, "dt", 0.05)
    fftm = Symbol(_gets(o, "fft", "rfft"))
    scheme = _gets(o, "scheme", "rk4")
    study = _gets(o, "study", "both")
    if study in ("both", "n")
        println("== N-refinement ($N³ → $Nhi³, $scheme) ==")
        rows = []
        for n in (N, Nhi)
            g = GyreGrid(n; fft=fftm)
            run = DipoleRun(g; Ro=Ro, Re=Re, mode="ctrl", T=T, dt=dt, scheme=scheme)
            run_all!(run)
            s = finish_summary(run)
            push!(rows, (N=n, Om=s["Omega_peak"], IB=s["I_BKM"]))
            @printf("  N=%4d: Ω_peak=%.5f  I_BKM=%.5f  (%.1fs)\n", n, s["Omega_peak"], s["I_BKM"], s["wall_seconds"])
        end
        dom = 100 * abs(rows[2].Om - rows[1].Om) / rows[2].Om
        dib = 100 * abs(rows[2].IB - rows[1].IB) / rows[2].IB
        @printf("  coarse-vs-fine: ΔΩ_peak %.2f%%  ΔI_BKM %.2f%%\n", dom, dib)
    end
    if study in ("both", "dt")
        println("== dt-refinement (rk2_if / rk3 / rk4, N=$N) ==")
        for scheme2 in ("rk2_if", "rk3", "rk4")
            bmaxs = Float64[]
            for factor in (1.0, 0.5)
                g = GyreGrid(N; fft=fftm)
                run = DipoleRun(g; Ro=Ro, Re=Re, mode="ctrl", T=T, dt=dt * factor, scheme=scheme2)
                run_all!(run)
                s = finish_summary(run)
                push!(bmaxs, s["budget_residual_max"])
                @printf("  %-6s dt=%.3f: Ω_peak=%.5f  budget_max=%.2e\n",
                        scheme2, dt * factor, s["Omega_peak"], s["budget_residual_max"])
            end
            @printf("    budget residual shrink (dt → dt/2): ×%.1f\n",
                    bmaxs[1] / max(bmaxs[2], 1e-30))
        end
    end
    return 0
end

function cmd_verify(o)
    here = dirname(@__FILE__)
    ds = JSON.parsefile(dataset_path(o))
    targets = Dict(r["id"] => r["targets"] for r in ds["regimes"])
    N = _geti(o, "N", 32)
    failures = 0
    function check(case, key, mine, ref, tol)
        rel = abs(mine - ref) / max(abs(ref), 1e-12)
        ok = rel <= tol
        ok || (global failures += 1)
        @printf("  [%s] %-24s %-14s jl=%.5f ref=%.5f rel=%.1e (tol %.0e)\n",
                ok ? "ok " : "FAIL", case, key, mine, ref, rel, tol)
    end
    atlas = JSON.parsefile(dataset_path(o))
    g = GyreGrid(N)
    for (ro, re) in ((0.25, 800), (0.6, 1000), (1.5, 1400))
        for mode in ("ctrl", "const_bkm", "pulsed_bkm")
            case = "ro$(ro)_$(mode)"
            run = DipoleRun(g; Ro=ro, Re=re, mode=mode)
            run_all!(run)
            s = finish_summary(run)
            tgt = targets[case]
            tol = N == 32 ? 2e-5 : 0.15
            check(case, "Omega_peak", s["Omega_peak"], tgt["Omega_peak"], tol)
            check(case, "wmax_peak", s["wmax_peak"], tgt["w_inf_peak"], tol)
            check(case, "I_BKM", s["I_BKM"], tgt["I_BKM_final"], N == 32 ? 1e-3 : 0.15)
        end
    end
    # realistic-physics section of the atlas (forced_boussinesq + brake)
    for entry in get(atlas, "physics_regimes", [])
        case_id = entry["id"]
        g_ph = N == 32 ? GyreGrid(N; fft=:rfft) : GyreGrid(N)
        kw = (mode=entry["mode"], g_coeff=entry["g_coeff"])
        if entry["t_on"] !== nothing
            kw = (kw..., t_on=entry["t_on"], t_off=entry["t_off"])
        end
        run = ForcedBoussinesqRun(g_ph; Ro=entry["Ro"], Re=entry["Re"],
                                  T=entry["T"], dt=entry["dt"],
                                  scheme=entry["scheme"], Nbsq=entry["Nbsq"],
                                  kappa=entry["kappa"],
                                  force_amp=entry["force_amp"],
                                  force_seed=entry["force_seed"],
                                  beta=get(entry, "beta", 0.0),
                                  label=case_id, kw...)
        run_all!(run)
        s = finish_summary(run)
        tol = N == 32 ? 2e-5 : 0.15
        for (key, tgt) in entry["targets"]
            skey = key == "I_BKM_final" ? "I_BKM" : key
            mine = s[skey]
            rel = abs(mine - tgt) / max(abs(tgt), 1e-12)
            ok = rel <= tol
            ok || (global failures += 1)
            @printf("  [%s] %-24s %-16s jl=%.5f atlas=%.5f rel=%.1e (tol %.0e)\n",
                    ok ? "ok " : "FAIL", case_id, key, mine, tgt, rel, tol)
        end
    end
    # --- the regime atlas: 3 brake modes × 10 Ro + 2 beta-plane cases
    atlas_path = joinpath(here, "..", "data", "physics_regimes_atlas.json")
    if isfile(atlas_path)
        atlas_ref = JSON.parsefile(atlas_path)
        for entry in get(atlas_ref, "regimes", [])
            case_id = entry["id"]
            g_ph = N == 32 ? GyreGrid(N; fft=:rfft) : GyreGrid(N)
            kw = (mode=entry["mode"], g_coeff=entry["g_coeff"])
            if entry["t_on"] !== nothing
                kw = (kw..., t_on=entry["t_on"], t_off=entry["t_off"])
            end
            run = ForcedBoussinesqRun(g_ph; Ro=entry["Ro"], Re=entry["Re"],
                                      T=entry["T"], dt=entry["dt"],
                                      scheme=entry["scheme"], Nbsq=entry["Nbsq"],
                                      kappa=entry["kappa"],
                                      force_amp=entry["force_amp"],
                                      force_seed=entry["force_seed"],
                                      beta=get(entry, "beta", 0.0),
                                      label=case_id, kw...)
            run_all!(run)
            s = finish_summary(run)
            tol = N == 32 ? 2e-5 : 0.15
            for (key, tgt) in entry["targets"]
                skey = key == "I_BKM_final" ? "I_BKM" : key
                mine = s[skey]
                rel = abs(mine - tgt) / max(abs(tgt), 1e-12)
                ok = rel <= tol
                ok || (global failures += 1)
                @printf("  [%s] %-24s %-16s jl=%.5f atlas=%.5f rel=%.1e (tol %.0e)\n",
                        ok ? "ok " : "FAIL", case_id, key, mine, tgt, rel, tol)
            end
        end
    end
    println("$failures failing checks over dipole + physics pinned cases (grid $N)")
    return failures == 0 ? 0 : 1
end

function cmd_verify_physics(o)
    here = dirname(@__FILE__)
    ref = _gets(o, "ref", joinpath(here, "..", "data", "physics_reference_py.json"))
    pyref = isfile(ref) ? JSON.parsefile(ref) : nothing
    T = _getf(o, "T", 1.5)
    failures = Ref(0)
    function check(name, ok, detail="")
        ok || (failures[] += 1)
        @printf("  [%s] %-44s %s\n", ok ? "ok " : "FAIL", name, detail)
    end
    base = (Ro=0.6, Re=1000, dt=0.025, force_seed=20260101)
    cases = [
        ("forced", (Nbsq=0.0, kappa=0.0, mu0=0.0), "rk2_if", "budget_ke_rms", 5e-3),
        ("forced+ekman", (Nbsq=0.0, kappa=0.0, mu0=0.05, ke=2), "rk4", "budget_ke_rms", 2e-2),
        ("forced+passive", (Nbsq=0.0, kappa=0.08), "rk4", "budget_tot_rms", 2e-2),
        ("forced+stratified", (Nbsq=0.25, kappa=0.08), "rk4", "budget_tot_rms", 4e-2),
        ("forced+stratified+beta", (Nbsq=0.25, kappa=0.08, beta=0.15), "rk4", "budget_tot_rms", 4e-2),
    ]
    jl = Dict{String,Any}()
    for (label, kw, scheme, key, tol) in cases
        g = GyreGrid(32; fft=:rfft)
        run = ForcedBoussinesqRun(g; scheme=scheme, label=label, T=T, base..., kw...)
        run_all!(run)
        s = finish_summary(run)
        jl[label] = s
        val = s[key]
        check("$label: $key <= $(@sprintf("%.0e", tol))",
              val !== nothing && val <= tol,
              @sprintf("%.2e (E_mean=%.5f)", val, s["E_mean_last_q"]))
        if pyref !== nothing && haskey(pyref, label)
            ref_e = pyref[label]["E_mean_last_q"]
            dE = abs(ref_e - s["E_mean_last_q"]) / max(abs(ref_e), 1e-12)
            check("$label: cross-engine E_mean vs py (tol 2e-2)",
                  dE <= 2e-2, @sprintf("jl=%.5f py=%.5f rel=%.1e",
                                       s["E_mean_last_q"], ref_e, dE))
        end
    end

    r1 = ForcedBoussinesqRun(GyreGrid(32; fft=:rfft); T=0.5, base...)
    run_all!(r1)
    e1 = finish_summary(r1)["E_final"]
    r2 = ForcedBoussinesqRun(GyreGrid(32; fft=:rfft); T=0.5, base...)
    run_all!(r2)
    e2 = finish_summary(r2)["E_final"]
    check("determinism (same seed == same run)", e1 == e2, "$e1 vs $e2")

    b_budgets = Dict{String,Any}()
    for scheme in ("rk2_if", "rk3", "rk4")
        g = GyreGrid(32; fft=:rfft)
        run = ForcedBoussinesqRun(g; scheme=scheme, T=1.0, base...,
                                  Nbsq=0.25, kappa=0.08)
        run_all!(run)
        b_budgets[scheme] = finish_summary(run)["budget_tot_rms"]
    end
    jl["scheme_ladder"] = b_budgets
    check("scheme ladder rk4 <= 4e-2", b_budgets["rk4"] <= 4e-2,
          join(["$k=$(round(v, sigdigits=2))" for (k, v) in b_budgets], "  "))

    g = GyreGrid(64; fft=:rfft)
    run = ForcedBoussinesqRun(g; Ro=0.6, Re=1000, T=3.0, dt=0.025, scheme="rk4",
                              Nbsq=0.25, kappa=0.08, force_amp=1.0)
    run_all!(run)
    s = finish_summary(run)
    ks, ek = s["spectrum"]["k"], s["spectrum"]["E_k"]
    alpha = fit_slope(ks, ek, 4.0, 16.0)
    jl["slope_64"] = alpha
    ok = alpha !== nothing && 1.0 <= alpha <= 3.5
    check("64^3 decay slope in [1.0, 3.5]", ok,
          @sprintf("alpha=%.3f (Kolmogorov 5/3 = 1.67, window k=4..16)",
                   alpha === nothing ? NaN : alpha))

    println("$(failures[]) failing physics checks")
    return failures[] == 0 ? 0 : 1
end

function cmd_sweep(o)
    family = _gets(o, "family", "dipole")
    g = GyreGrid(_geti(o, "N", 32))
    out = _gets(o, "out", "out/sweep")
    mkpath(out)
    for job in GyreLab.protocol_sweep(family=family)
        local run, s
        if job.family == "dipole"
            run = DipoleRun(g; Ro=job.Ro, Re=job.Re, mode=job.mode)
            run_all!(run); s = finish_summary(run)
        else
            run = TaylorGreenRun(g; Re=job.Re, mode=job.mode, gain=job.gain)
            run_all!(run); s = finish_summary(run)
        end
        dir = joinpath(out, job.name)
        mkpath(dir)
        GyreLab.metrics_csv(s, joinpath(dir, "metrics.csv"))
        GyreLab.save_summary_json(s, joinpath(dir, "summary.json"))
        println("  $(job.name): Ω_peak=$(s["Omega_peak"]) I_BKM=$(s["I_BKM"])")
        if _has(o, "update-dataset")
            fc = GyreForecaster(dataset_path(o))
            GyreLab.add_run!(fc, s)
        end
    end
    return 0
end

function cmd_forecast(o)
    fc = GyreForecaster(dataset_path(o))
    res = GyreLab.surrogate(fc; family=_gets(o, "family", "dipole"),
                            mode=_gets(o, "mode", "ctrl"),
                            gain=haskey(o, "gain") ? parse(Float64, o["gain"]) : nothing,
                            Re=haskey(o, "Re") ? parse(Float64, o["Re"]) : nothing,
                            Ro=haskey(o, "Ro") ? parse(Float64, o["Ro"]) : nothing)
    println(JSON.print(res))
    return res["ok"] === true ? 0 : 1
end

function main(args)
    isempty(args) && (print(__doc__); return 0)
    cmd = args[1]
    o = parse_opts(args[2:end])
    if cmd == "run"
        cmd_run(o)
        return 0
    elseif cmd == "verify"
        return cmd_verify(o)
    elseif cmd == "sweep"
        return cmd_sweep(o)
    elseif cmd == "forecast"
        return cmd_forecast(o)
    elseif cmd == "convergence"
        return cmd_convergence(o)
    elseif cmd == "verify-physics"
        return cmd_verify_physics(o)
    else
        cmd_run(o)
        return 0
    end
end

const __doc__ = """
usage: julia --project=. run_lab.jl <run|verify|sweep|forecast> [--key value ...]
"""

if abspath(PROGRAM_FILE) == @__FILE__
    exit(main(ARGS))
end
