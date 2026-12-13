/* ============================================================
   physics/bridgeflow — the B·Bridge scene solver
   Wraps the spectral penalization solver (physics/karman.js) with
   the two bridge piers and adds the module's own physics:
   · Smagorinsky subgrid viscosity ν_t = (C_s·Δ)²·|S̄| (operator
     split, conservative finite differences on the real grid) with
     the master-relation constant
         C_s(κ_S) = 1/(π·(3·C_K/2)^(3/4)·√κ_S),   C_K = 1.5
     (protocol p1a: C_s(κ_S = 1) = 0.1732659558…, Lilly 0.17326, Δ=6e-6)
   · Route B — the b-coherence channel (protocol l5): every step the
     resolved field is rotated by the per-step angle φ = dt·θ_b with the
     exact 2D rotation u′ = (cos φ·u − sin φ·v, sin φ·u + cos φ·v)
     (karman.js rotateVelocity) and the state is re-projected —
     div u′ = −sin φ·ω_z before the projection (the L4 identity
     div u′ = −b·ω is the full-step case φ = θ_b, sin θ_b = b).
   · the cumulative rotation N·dt·θ_b reproduces the pinned protocol
     value 21.45900788570233° at dt = 0.004, N = 1500.
   ============================================================ */

import { KarmanSolver, piersMask } from './karman.js';

const C_K = 1.5;

/** The corrected master relation C_s(κ_S). */
export function masterCs(kappaS) {
  return 1 / (Math.PI * Math.pow(3 * C_K / 2, 0.75) * Math.sqrt(kappaS));
}

export const CS_LILLY = 0.17326;
export const KAPPA_S_GAUSSIAN = 1.1418394343377734;

export class BridgeFlowSolver {
  /**
   * @param {object} opts { N = 128, Re = 150, kappaS = 1.0, routeB = false,
   *                        thetaB = 0.06242172363615544, baseU = 1, gap = 0.22 }
   */
  constructor({ N = 128, Re = 150, kappaS = 1.0, routeB = false,
                thetaB = 0.06242172363615544, baseU = 1, gap = 0.22 } = {}) {
    this.N = N;
    this.kappaS = kappaS;
    this.routeB = routeB;
    this.thetaB = thetaB;
    this.cs = masterCs(kappaS);
    this.cumRotation = 0;          /* degrees */
    this.steps = 0;
    this.nuTshare = 0;             /* ⟨ν_t⟩ / ν, running estimate */
    this._nuTacc = 0; this._nuTn = 0;
    this.dtMax = 0.0015;
    this.base = new KarmanSolver({
      N,
      Re,
      baseU,
      lambda: 100,
      mask: piersMask(N, { cx: 0.30, cy: 0.5, w: 0.10, h: 0.14, gap })
    });
  }

  setKappaS(kappaS) {
    this.kappaS = kappaS;
    this.cs = masterCs(kappaS);
  }

  setRouteB(on) { this.routeB = !!on; }

  /**
   * One step = RK2 advection–diffusion–penalization (the wrapped
   * solver), then the Smagorinsky LES diffusion split, then — if
   * Route B is armed — the per-step b-rotation.
   */
  step(dt) {
    const solver = this.base;
    const N = solver.N, n2 = N * N;

    solver.step(dt);

    /* ---- Smagorinsky eddy viscosity: ν_t = (C_s Δ)² |S̄| ------------- */
    if (this.cs > 0) {
      const C = this.cs, dx = solver.h;
      const delta = 2 * dx;
      const ux = solver.ux, uy = solver.uy;
      const wr = solver.wr;
      const nuT = new Float64Array(n2);
      let acc = 0, cnt = 0;
      for (let j = 1; j < N - 1; j++) {
        for (let i = 1; i < N - 1; i++) {
          const p = j * N + i;
          const duxdx = (ux[p + 1] - ux[p - 1]) / (2 * dx);
          const duxdy = (ux[p + N] - ux[p - N]) / (2 * dx);
          const duydx = (uy[p + 1] - uy[p - 1]) / (2 * dx);
          const duydy = (uy[p + N] - uy[p - N]) / (2 * dx);
          const Sxx = duxdx, Syy = duydy, Sxy = 0.5 * (duxdy + duydx);
          const S2 = 2 * (Sxx * Sxx + Syy * Syy + 2 * Sxy * Sxy);
          const nu = (C * delta) * (C * delta) * Math.sqrt(S2);
          nuT[p] = nu;
          acc += nu; cnt++;
        }
      }
      this._nuTacc += acc / Math.max(1, cnt);
      this._nuTn++;
      if (this._nuTn > 200) { this._nuTacc /= 2; this._nuTn /= 2; }
      this.nuTshare = (this._nuTacc / this._nuTn) / Math.max(1e-12, solver.nu);

      /* conservative diffusion of ω: ∂t ω += ∇·(ν_t ∇ω), face-averaged */
      const wr2 = new Float64Array(n2);
      for (let j = 1; j < N - 1; j++) {
        for (let i = 1; i < N - 1; i++) {
          const p = j * N + i;
          const vE = 0.5 * (nuT[p] + nuT[p + 1]);
          const vW = 0.5 * (nuT[p] + nuT[p - 1]);
          const vN = 0.5 * (nuT[p] + nuT[p + N]);
          const vS = 0.5 * (nuT[p] + nuT[p - N]);
          wr2[p] = (vE * (wr[p + 1] - wr[p]) - vW * (wr[p] - wr[p - 1]) +
                    vN * (wr[p + N] - wr[p]) - vS * (wr[p] - wr[p - N])) / (dx * dx);
        }
      }
      for (let p = 0; p < n2; p++) {
        if (wr2[p]) solver.wre[p] += dt * wr2[p];
      }
      /* sync the spectral state and the physical caches */
      solver._dealias(solver.wre, solver.wim);
      solver._toSpectral();
    }

    /* ---- Route B: the per-step b-rotation of the resolved field ---- */
    if (this.routeB) {
      solver.rotateVelocity(dt * this.thetaB);
    }

    this.steps++;
    this.cumRotation = this.steps * dt * this.thetaB * 180 / Math.PI;
  }

  vorticity() { return this.base.vorticity(); }
  velAt(x, y) { return this.base.velAt(x, y); }
  force() { return this.base.force(); }
  stats() { return this.base.stats(); }
}
