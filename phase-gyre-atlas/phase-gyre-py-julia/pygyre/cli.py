# pygyre.cli — command-line interface.
#
#   python run_lab.py run   --family dipole --N 128 --Ro 0.6 --Re 1000 \
#                           --mode pulsed_bkm --out out/ --html --video
#   python run_lab.py verify [--N 32]
#   python run_lab.py sweep --family dipole --N 32 --out out/sweep --update-dataset
#   python run_lab.py forecast --family dipole --Ro 0.9 --mode const_bkm
#   python run_lab.py render --metrics-npz out/run/metrics.npz   (matplotlib views)

from __future__ import annotations

import argparse
import json
import os
import sys

import numpy as np

from .spectral import GyreGrid

DATA_HINT = "data/forecast_dataset.json"


def _resolve_data(path):
    if path and os.path.exists(path):
        return path
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cand = os.path.join(here, "data", "forecast_dataset.json")
    return cand if os.path.exists(cand) else path


def cmd_run(args):
    from .runs import DipoleRun, ForcedBoussinesqRun, TaylorGreenRun
    from .spectral import estimate_memory
    from .vti import vorticity_fields, write_vti

    mem = estimate_memory(args.N, np.dtype(args.dtype), args.fft)
    print(f"grid {args.N}³  fft={args.fft}  dealias={args.dealias}  "
          f"dtype={args.dtype}  ~{mem['working_set_gib']:.2f} GiB working set "
          f"({mem['recommendation']})")
    grid = GyreGrid(args.N, dtype=np.dtype(args.dtype), fft=args.fft,
                    dealias=args.dealias)
    out = args.out
    os.makedirs(out, exist_ok=True)

    if args.family == "dipole":
        kwargs = dict(Ro=args.Ro, Re=args.Re, mode=args.mode, g_coeff=args.gain,
                      T=args.T, dt=args.dt, scheme=args.scheme,
                      fast_rhs=args.fast_rhs)
        run = DipoleRun(grid, **kwargs)
    elif args.family == "taylor_green":
        kwargs = dict(Re=args.Re, mode=args.mode, gain=args.gain,
                      T=args.T, dt=args.dt, sample_every=args.sample_every)
        run = TaylorGreenRun(grid, **kwargs)
    else:  # forced_boussinesq
        kwargs = dict(Ro=args.Ro, Re=args.Re, T=args.T, dt=args.dt,
                      scheme=args.scheme, ic=args.ic,
                      force_amp=args.force_amp, force_seed=args.force_seed,
                      mu0=args.mu0, ke=args.ke, Nbsq=args.nbsq,
                      kappa=args.kappa, mode=args.mode,
                      g_coeff=args.gain, beta=args.beta,
                      t_on=getattr(args, "t_on", 0.75),
                      t_off=getattr(args, "t_off", 2.15))
        run = ForcedBoussinesqRun(grid, **kwargs)

    ckpt = os.path.join(out, "checkpoint.npz")
    if args.resume and os.path.exists(ckpt):
        run = (DipoleRun if args.family == "dipole" else TaylorGreenRun).resume(grid, ckpt)
        print(f"resumed from step {run.step}")

    t0 = __import__("time").perf_counter()
    step_every_print = max(1, run.nsteps // 20)
    while not run.done:
        run.step_once()
        if args.checkpoint_every and run.step % args.checkpoint_every == 0 and run.step:
            run.checkpoint(ckpt)
        if args.progress and run.step % step_every_print == 0:
            ts = run.hists
            om = ts["Omega"][-1] if ts["Omega"] else 0.0
            print(f"  step {run.step}/{run.nsteps}  t={run.t:.3f}  Ω={om:.5f}", flush=True)
    run.wall_seconds = __import__("time").perf_counter() - t0
    s = run.finish()

    with open(os.path.join(out, "summary.json"), "w", encoding="utf-8") as fh:
        json.dump(s, fh, ensure_ascii=False, indent=1)
    np.savez_compressed(os.path.join(out, "metrics.npz"),
                        **{k: np.asarray(v, dtype=float) for k, v in s["timeseries"].items()})
    if args.save_field:
        np.save(os.path.join(out, "u_hat_peak.npy"),
                np.asarray(run.peak_u_hat if run.peak_u_hat is not None else run.u_hat))
    peak_field = run.peak_u_hat if run.peak_u_hat is not None else run.u_hat
    write_vti(os.path.join(out, "vorticity_peak.vti"), vorticity_fields(grid, peak_field))
    if s.get("family") == "forced_boussinesq":
        print(f"done: E_mean={s['E_mean_last_q']}  budget_ke={s['budget_ke_rms']:.2e}  "
              f"budget_tot={s.get('budget_tot_rms', s.get('budget_b_rms', 0)):.2e}  "
              f"slope={s.get('slope_alpha')}  wall={s['wall_seconds']}s")
    else:
        print(f"done: Ω_peak={s['Omega_peak']}  I_BKM={s['I_BKM']}  "
              f"budget_max={s.get('budget_residual_max', 0):.2e}  wall={s['wall_seconds']}s")

    if args.html:
        from .forecast import GyreForecaster
        from .render3d import render3d_html

        fc = GyreForecaster(_resolve_data(args.dataset)) if os.path.exists(_resolve_data(args.dataset)) else None
        html = render3d_html(grid, run, s, forecaster=fc,
                             out_html=os.path.join(out, "lab3d.html"),
                             title=f"{args.family}: Ro={args.Ro} Re={args.Re} mode={args.mode} N={args.N}")
        print("html:", html)
    if args.slices:
        from .render3d import render3d_slices_png

        render3d_slices_png(grid, run, os.path.join(out, "slices_peak.png"),
                            title=f"|ω| при пике Ω — N={args.N}")
    if args.figures:
        from .figures import metrics_panel, spectrum_figure

        metrics_panel(s, os.path.join(out, "metrics.png"), title=f"{args.family} N={args.N}")
        if s.get("spectrum"):
            spectrum_figure(s, os.path.join(out, "spectrum.png"))
    if args.video:
        from .video import render_video

        fresh = (DipoleRun(grid, **kwargs) if args.family == "dipole"
                 else TaylorGreenRun(grid, **kwargs))
        render_video(grid, fresh, os.path.join(out, "frames"), n_frames=args.video_frames)
    if args.update_dataset:
        from .forecast import GyreForecaster

        ds_path = _resolve_data(args.dataset)
        fc = GyreForecaster(ds_path)
        traj = None
        ts = s["timeseries"]
        if s.get("family") == "taylor_green":
            keep = slice(0, len(ts["t"]), 10)
            traj = {"t": ts["t"][keep], "Omega": ts["Omega"][keep],
                    "w_inf": ts["wmax"][keep], "I_BKM": ts["I_BKM"][keep]}
        regime = fc.add_run(s, trajectory=traj)
        print("dataset updated:", regime["id"])
    return 0


def cmd_verify(args):
    from .verify import verify

    if getattr(args, "freeze_atlas", None):
        from .verify import freeze_atlas

        freeze_atlas(args.freeze_atlas)
        return 0
    res = verify(N=args.N, verbose=True, fft=args.fft)
    return 0 if res["failures"] == 0 else 1


def cmd_verify_physics(args):
    from .verify_physics import verify_physics

    failures = verify_physics(verbose=True, out=args.out)
    return 0 if failures == 0 else 1


def cmd_convergence(args):
    from .convergence import dt_refinement, n_refinement

    if args.study in ("both", "n"):
        n_refinement(Ro=args.Ro, Re=args.Re, mode=args.mode,
                     N_lo=args.N, N_hi=args.n_hi, scheme=args.scheme,
                     fft=args.fft, out=args.out)
    if args.study in ("both", "dt"):
        dt_refinement(Ro=args.Ro, Re=args.Re, mode=args.mode,
                      T=args.T, dt=args.dt, N=args.N, fft=args.fft,
                      out=(args.out.replace(".json", "_dt.json") if args.out else None))
    return 0


def cmd_sweep(args):
    from .sweep import protocol_sweep, run_sweep

    jobs = protocol_sweep(args.family, T=args.T)
    ds = _resolve_data(args.dataset) if args.update_dataset else None
    run_sweep(jobs, args.out, N=args.N, dtype=args.dtype, dataset_path=ds)
    return 0


def cmd_forecast(args):
    from .forecast import GyreForecaster

    fc = GyreForecaster(_resolve_data(args.dataset))
    fam = args.family
    srg = fc.surrogate(family=fam, mode=args.mode, gain=args.gain,
                       Re=args.Re, Ro=args.Ro, horizon=args.horizon)
    if not srg.get("ok"):
        print(json.dumps(srg, ensure_ascii=False, indent=1))
        return 1
    slim = {k: v for k, v in srg.items() if k != "full"}
    slim["trajectory"] = srg["trajectory"]
    print(json.dumps(slim, ensure_ascii=False, indent=1))
    sc = fc.scaling(family=fam, mode=args.mode, gain=args.gain, Re=args.Re, Ro=args.Ro)
    print("\nscaling:", json.dumps(sc.get("values", sc), ensure_ascii=False, indent=1))
    return 0


def build_parser():
    p = argparse.ArgumentParser(prog="run_lab.py", description="Phase Gyre Atlas — Python/Julia engines")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="one DNS run")
    r.add_argument("--family", choices=("dipole", "taylor_green", "forced_boussinesq"),
                   default="dipole")
    r.add_argument("--N", type=int, default=32, help="grid N³ (power of two, e.g. 64/128/256)")
    r.add_argument("--Ro", type=float, default=0.6, help="Rossby number (dipole)")
    r.add_argument("--Re", type=float, default=1000, help="Reynolds number")
    r.add_argument("--mode", default="ctrl",
                   choices=("ctrl", "const_bkm", "pulsed_bkm", "bkm", "enstrophy", "b_gyre"))
    r.add_argument("--gain", type=float, default=1.0, help="brake gain g / kick gain")
    r.add_argument("--T", type=float, default=None, help="horizon (default: 4 dipole / 10 TG)")
    r.add_argument("--dt", type=float, default=0.025)
    r.add_argument("--sample-every", type=int, default=10, dest="sample_every")
    r.add_argument("--dtype", default="float64", choices=("float64", "float32"))
    r.add_argument("--fft", default="rfft", choices=("rfft", "full"),
                   help="rfft: half the transform work (default); full: archived bit-parity path")
    r.add_argument("--scheme", default="rk2_if", choices=("rk2_if", "rk3", "rk4"),
                   help="rk2_if = archived integrator; rk3/rk4 = higher order")
    r.add_argument("--dealias", default="cube", choices=("cube", "hou_li"))
    r.add_argument("--fast-rhs", action="store_true", dest="fast_rhs",
                   help="numba-parallel brake kernel (CPU, exact same math)")
    r.add_argument("--ic", default="tg", choices=("tg", "random"),
                   help="initial condition for forced_boussinesq")
    r.add_argument("--force-amp", type=float, default=0.3, dest="force_amp",
                   help="rms of the shell forcing (physical units)")
    r.add_argument("--force-seed", type=int, default=20260101, dest="force_seed")
    r.add_argument("--mu0", type=float, default=0.0, help="Ekman drag amplitude")
    r.add_argument("--ke", type=int, default=2, help="Ekman drag cutoff |k|<=ke")
    r.add_argument("--nbsq", type=float, default=0.0, dest="nbsq",
                   help="N^2 stratification (0 = passive scalar)")
    r.add_argument("--kappa", type=float, default=0.0,
                   help="scalar diffusivity")
    r.add_argument("--beta", type=float, default=0.0,
                   help="β of the beta-plane Coriolis f = f0 + β·y "
                        "(forced_boussinesq; 0 = archived f-plane)")
    r.add_argument("--t-on", type=float, default=0.75, dest="t_on",
                   help="pulsed brake window start")
    r.add_argument("--t-off", type=float, default=2.15, dest="t_off",
                   help="pulsed brake window end")
    r.add_argument("--out", default="out/run")
    r.add_argument("--html", action="store_true", help="self-contained 3D lab HTML (plotly)")
    r.add_argument("--slices", action="store_true", help="matplotlib |ω| slices png")
    r.add_argument("--figures", action="store_true", help="metrics/spectrum pngs")
    r.add_argument("--video", action="store_true", help="frame sequence + mp4 (ffmpeg)")
    r.add_argument("--video-frames", type=int, default=40)
    r.add_argument("--save-field", action="store_true", help="save peak û as npy")
    r.add_argument("--checkpoint-every", type=int, default=0, dest="checkpoint_every")
    r.add_argument("--resume", action="store_true")
    r.add_argument("--progress", action="store_true")
    r.add_argument("--update-dataset", action="store_true", dest="update_dataset")
    r.add_argument("--dataset", default=DATA_HINT)
    r.set_defaults(func=cmd_run, T=None)

    v = sub.add_parser("verify", help="pinned-ledger verification")
    v.add_argument("--N", type=int, default=32)
    v.add_argument("--fft", default="full", choices=("rfft", "full"),
                   help="full = strict bit-parity ledger; rfft = fast path within tolerance")
    v.add_argument("--freeze-atlas", metavar="PATH", default=None,
                   dest="freeze_atlas",
                   help="run the regime atlas and freeze its targets as the "
                        "reference JSON here (then both engines verify it)")
    v.set_defaults(func=cmd_verify)

    vp = sub.add_parser("verify-physics",
                        help="budget-closure verification of the forced/stratified family")
    vp.add_argument("--out", default=None,
                    help="write the Python reference JSON here (for the Julia cross-check)")
    vp.set_defaults(func=cmd_verify_physics)

    c = sub.add_parser("convergence", help="resolution/dt convergence study")
    c.add_argument("--N", type=int, default=32, help="coarse grid")
    c.add_argument("--N-hi", type=int, default=64, dest="n_hi", help="fine grid (2N)")
    c.add_argument("--Ro", type=float, default=0.6)
    c.add_argument("--Re", type=float, default=1000)
    c.add_argument("--mode", default="ctrl")
    c.add_argument("--T", type=float, default=2.0)
    c.add_argument("--dt", type=float, default=0.05, help="dt for the dt-refinement ladder")
    c.add_argument("--scheme", default="rk2_if", choices=("rk2_if", "rk3", "rk4"))
    c.add_argument("--fft", default="rfft", choices=("rfft", "full"))
    c.add_argument("--study", default="both", choices=("both", "n", "dt"))
    c.add_argument("--out", default=None, help="write JSON here")
    c.set_defaults(func=cmd_convergence)

    s = sub.add_parser("sweep", help="archived protocol sweep, parallel")
    s.add_argument("--family", choices=("dipole", "taylor_green"), default="dipole")
    s.add_argument("--N", type=int, default=32)
    s.add_argument("--T", type=float, default=None)
    s.add_argument("--dtype", default="float64", choices=("float64", "float32"))
    s.add_argument("--out", default="out/sweep")
    s.add_argument("--update-dataset", action="store_true", dest="update_dataset")
    s.add_argument("--dataset", default=DATA_HINT)
    s.set_defaults(func=cmd_sweep)

    f = sub.add_parser("forecast", help="archive surrogate/scaling forecast")
    f.add_argument("--family", choices=("dipole", "taylor_green"), default="dipole")
    f.add_argument("--mode", default="ctrl")
    f.add_argument("--gain", type=float, default=None)
    f.add_argument("--Re", type=float, default=None)
    f.add_argument("--Ro", type=float, default=None)
    f.add_argument("--horizon", type=int, default=None)
    f.add_argument("--dataset", default=DATA_HINT)
    f.set_defaults(func=cmd_forecast)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.cmd == "run" and args.T is None:
        args.T = 10.0 if args.family == "taylor_green" else 4.0
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
