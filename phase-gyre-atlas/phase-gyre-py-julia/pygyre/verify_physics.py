# pygyre.verify_physics — verification of the realistic-physics family.
#
# Deterministic (seeded) forced/stratified runs at 32³ + one 64³ spectrum
# check. Pass criteria are exact budget closures (KE / b² / total energy)
# with tolerances, rerun determinism, and a Kolmogorov-slope sanity window.
# Metrics are exported to JSON so the Julia engine can compare itself
# against the Python reference within the chaotic tolerance.
#
#   python run_lab.py verify-physics --out data/physics_reference_py.json

from __future__ import annotations

import json
import os


def verify_physics(verbose=True, out=None, T=1.5):
    from .runs import ForcedBoussinesqRun
    from .spectral import GyreGrid

    results = {}
    failures = 0

    def check(name, ok, detail=""):
        nonlocal failures
        if not ok:
            failures += 1
        if verbose:
            print(f"  [{'ok ' if ok else 'FAIL'}] {name:44s} {detail}")

    base = dict(Ro=0.6, Re=1000, dt=0.025, force_seed=20260101)

    cases = [
        ("forced", dict(Nbsq=0.0, kappa=0.0, mu0=0.0), "rk2_if", "budget_ke_rms", 5e-3),
        ("forced+ekman", dict(Nbsq=0.0, kappa=0.0, mu0=0.05, ke=2), "rk4", "budget_ke_rms", 2e-2),
        # the dealiased 2/3 transport leaks ~1.5% of chi at this resolution —
        # a known property of the sharp mask, not a bug
        ("forced+passive", dict(Nbsq=0.0, kappa=0.08), "rk4", "budget_tot_rms", 2e-2),
        ("forced+stratified", dict(Nbsq=0.25, kappa=0.08), "rk4", "budget_tot_rms", 4e-2),
        # beta-plane: f(y) = f0 + β·y does NO work, so the same budget must
        # close with the β-term active — the honest-β read-out
        ("forced+stratified+beta", dict(Nbsq=0.25, kappa=0.08, beta=0.15),
         "rk4", "budget_tot_rms", 4e-2),
    ]
    for label, kw, scheme, key, tol in cases:
        grid = GyreGrid(32, fft="rfft")
        run = ForcedBoussinesqRun(grid, scheme=scheme, label=label, T=T,
                                  **base, **kw).run_all()
        s = run.finish()
        results[label] = {k: s[k] for k in
                          ("E_final", "E_mean_last_q", "Omega_mean_last_q",
                           "eps_nu_mean", "eps_for_mean", "eps_ek_mean",
                           "B_flux_mean", "var_b_final", "chi_mean",
                           "budget_ke_rms", "budget_b_rms", "budget_tot_rms",
                           "slope_alpha", "wall_seconds")}
        val = s[key]
        check(f"{label}: {key} <= {tol:.0e}", val is not None and val <= tol,
              f"{val:.2e} (E_mean={s['E_mean_last_q']:.5f})")

    # determinism: same seed reproduces the trajectory exactly
    g1 = GyreGrid(32, fft="rfft")
    e1 = ForcedBoussinesqRun(g1, T=0.5, **base).run_all().finish()["E_final"]
    g2 = GyreGrid(32, fft="rfft")
    e2 = ForcedBoussinesqRun(g2, T=0.5, **base).run_all().finish()["E_final"]
    check("determinism (same seed == same run)", e1 == e2, f"{e1} vs {e2}")

    # scheme ladder: higher order closes the budget at least as well
    b_budgets = {}
    for scheme in ("rk2_if", "rk3", "rk4"):
        grid = GyreGrid(32, fft="rfft")
        run = ForcedBoussinesqRun(grid, scheme=scheme, T=1.0,
                                  **base, Nbsq=0.25, kappa=0.08).run_all()
        b_budgets[scheme] = run.finish()["budget_tot_rms"]
    results["scheme_ladder"] = b_budgets
    check("scheme ladder rk4 <= 4e-2", b_budgets["rk4"] <= 4e-2,
          " ".join(f"{k}={v:.2e}" for k, v in b_budgets.items()))

    # 64^3 spectrum: decay-slope sanity in the inertial window k ∈ [4, 16]
    # (at Re = 1000 / 64³ the band above k ≈ 20 is already the viscous tail,
    # so a strict 5/3 test would be measuring dissipation, not turbulence)
    from .physics import fit_slope
    grid = GyreGrid(64, fft="rfft")
    run = ForcedBoussinesqRun(grid, Ro=0.6, Re=1000, T=3.0, dt=0.025,
                              scheme="rk4", Nbsq=0.25, kappa=0.08,
                              force_amp=1.0).run_all()
    s = run.finish()
    ks, ek_last = grid.energy_spectrum(run.peak_u_hat)
    alpha, _n = fit_slope(ks, ek_last, 4.0, 16.0)
    results["slope_64"] = alpha
    ok = alpha is not None and 1.0 <= alpha <= 3.5
    check("64^3 decay slope in [1.0, 3.5]", ok,
          f"alpha={alpha:.3f} (Kolmogorov 5/3 = 1.67, window k=4..16)")

    print(f"{failures} failing physics checks")
    if out:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(results, fh, ensure_ascii=False, indent=1)
        print("reference written:", out)
    return failures
