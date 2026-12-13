/* ============================================================
   physics/kdv — the Korteweg–de Vries equation, pseudo-spectral
   · u_t + 6·u·u_x + u_xxx = 0 on a periodic interval, RK4,
     2/3 de-aliasing — the Zabusky–Kruskal (1965) setup
   · exact soliton: u = A·sech²(√(3A/2)/2·(x − x₀ − c·t)) with
     c = 2A (amplitude A → phase speed 2A); collisions are elastic
   · used by the soliton scene (real time integration instead of a
     frozen analytic profile) and by the internal-wave layer of the
     ocean scene
   ============================================================ */

import { fft, waveNumbers } from './fft.js';

const TAU = Math.PI * 2;

export class KdV {
  /**
   * @param {object} opts { N = 128, L = 2π }
   * N  grid points (power of two), L  interval length
   */
  constructor({ N = 128, L = TAU } = {}) {
    this.N = N;
    this.L = L;
    this.dx = L / N;
    this.t = 0;
    this.u = new Float64Array(N);      /* physical */

    /* spectral state + everything preallocated */
    this.ur = new Float64Array(N);
    this.ui = new Float64Array(N);
    this.pr = new Float64Array(N); this.pi = new Float64Array(N);
    this.qr = new Float64Array(N); this.qi = new Float64Array(N);
    this.k1r = new Float64Array(N); this.k1i = new Float64Array(N);
    this.k2r = new Float64Array(N); this.k2i = new Float64Array(N);
    this.k3r = new Float64Array(N); this.k3i = new Float64Array(N);
    this.k4r = new Float64Array(N); this.k4i = new Float64Array(N);
    this.sr = new Float64Array(N);  this.si = new Float64Array(N);
    this.dr = new Float64Array(N);  this.di = new Float64Array(N);

    const wn = waveNumbers(N);
    this.k = new Float64Array(N);
    this.dealias = new Uint8Array(N);
    const third = N / 3;
    for (let i = 0; i < N; i++) {
      this.k[i] = TAU * wn[i] / L;
      this.dealias[i] = Math.abs(wn[i]) > third ? 1 : 0;
    }
  }

  /** Add an exact soliton of amplitude A centred at x₀ (speed c = 2A):
   *  u = (c/2)·sech²(√c/2·(x − x₀)); verified residual −cu′+6uu′+u‴ → 0. */
  addSoliton(A, x0) {
    const N = this.N, dx = this.dx;
    const w = Math.sqrt(2 * A) / 2;   /* √c/2 with c = 2A */
    for (let i = 0; i < N; i++) {
      let d = i * dx - x0;
      d -= this.L * Math.round(d / this.L);
      this.u[i] += A / Math.cosh(w * d) ** 2;
    }
    this._toSpectral();
  }

  reset() {
    this.u.fill(0);
    this.ur.fill(0); this.ui.fill(0);
    this.t = 0;
  }

  _toSpectral() {
    for (let i = 0; i < this.N; i++) { this.ur[i] = this.u[i]; this.ui[i] = 0; }
    fft(this.ur, this.ui, this.N, false);
  }

  _toPhysical() {
    const N = this.N;
    for (let i = 0; i < N; i++) { this.pr[i] = this.ur[i]; this.pi[i] = this.ui[i]; }
    fft(this.pr, this.pi, N, true);
    for (let i = 0; i < N; i++) this.u[i] = this.pr[i];
  }

  _rhs(sr, si, kr, ki) {
    const N = this.N, k = this.k, deal = this.dealias;
    const pr = this.pr, pi = this.pi, qr = this.qr, qi = this.qi;
    /* u and u_x in physical space (two inverse transforms) */
    for (let i = 0; i < N; i++) { pr[i] = sr[i]; pi[i] = si[i]; }
    fft(pr, pi, N, true);
    for (let i = 0; i < N; i++) {
      const kv = k[i];
      /* F(u_x) = i·k·û */
      qr[i] = -kv * si[i];
      qi[i] = kv * sr[i];
    }
    fft(qr, qi, N, true);
    /* nonlinear term: the PHYSICAL product −6·u·u_x must be FORWARD
       transformed before it can be added to the spectral dispersion */
    const dr = this.dr, di = this.di;
    for (let i = 0; i < N; i++) {
      dr[i] = -6 * pr[i] * qr[i];
      di[i] = 0;
    }
    fft(dr, di, N, false);
    /* RHS = F[−6·u·u_x] + i·k³·û  (since −u_xxx = +i k³ û) */
    for (let i = 0; i < N; i++) {
      const a = sr[i], b = si[i], kv = k[i];
      kr[i] = deal[i] ? 0 : dr[i] - kv * kv * kv * b;
      ki[i] = deal[i] ? 0 : di[i] + kv * kv * kv * a;
    }
  }

  step(dt) {
    const N = this.N;
    this._rhs(this.ur, this.ui, this.k1r, this.k1i);
    for (let i = 0; i < N; i++) {
      this.sr[i] = this.ur[i] + 0.5 * dt * this.k1r[i];
      this.si[i] = this.ui[i] + 0.5 * dt * this.k1i[i];
    }
    this._rhs(this.sr, this.si, this.k2r, this.k2i);
    for (let i = 0; i < N; i++) {
      this.sr[i] = this.ur[i] + 0.5 * dt * this.k2r[i];
      this.si[i] = this.ui[i] + 0.5 * dt * this.k2i[i];
    }
    this._rhs(this.sr, this.si, this.k3r, this.k3i);
    for (let i = 0; i < N; i++) {
      this.sr[i] = this.ur[i] + dt * this.k3r[i];
      this.si[i] = this.ui[i] + dt * this.k3i[i];
    }
    this._rhs(this.sr, this.si, this.k4r, this.k4i);
    for (let i = 0; i < N; i++) {
      this.ur[i] += dt / 6 * (this.k1r[i] + 2 * this.k2r[i] + 2 * this.k3r[i] + this.k4r[i]);
      this.ui[i] += dt / 6 * (this.k1i[i] + 2 * this.k2i[i] + 2 * this.k3i[i] + this.k4i[i]);
    }
    this.t += dt;
    this._toPhysical();
  }

  advance(T, { maxSteps = 4000, dtMax = 2e-4 } = {}) {
    let steps = 0, left = T;
    while (left > 1e-12 && steps < maxSteps) {
      const dt = Math.min(dtMax, left);
      this.step(dt);
      left -= dt;
      steps++;
    }
    return steps;
  }

  maxU() {
    let m = 0;
    for (let i = 0; i < this.N; i++) m = Math.max(m, Math.abs(this.u[i]));
    return m;
  }
}
