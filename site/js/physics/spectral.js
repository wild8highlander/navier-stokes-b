/* ============================================================
   physics/spectral — pseudo-spectral solvers that run in the browser
   · Solver3D — 3D Taylor–Green with the Leray projection, the
     vorticity diagnostics, the BKM integral and the continuous
     b-rotation of the repository protocol (Rodrigues form, axis
     from the low-pass filtered vorticity).
   · Solver2D — forced 2D turbulence with an energy spectrum, used
     by the cascade laboratory.
   The gradient part of the nonlinearity is absorbed by the pressure
   exactly as the repository does — through the Leray projection.

   Array hygiene: the spectral state (`re`/`im`, `wre`/`wim`) is never
   written by an inverse transform; every transform works on a copy.
   ============================================================ */

import { fft2, fft3, waveNumbers } from './fft.js';

const TWO_PI = Math.PI * 2;

/* ---------------------------------------------------------------
   3D Taylor–Green solver
   --------------------------------------------------------------- */

export class Solver3D {
  constructor(N = 16) {
    this.N = N;
    const n3 = N * N * N;
    this.n3 = n3;
    this.k = waveNumbers(N);

    // spectral velocity state
    this.re = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    this.im = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    // spectral right-hand side
    this.reR = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    this.imR = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    // real-space work areas
    this.reU = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    this.imU = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    this.reW = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    this.imW = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    this.u = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    this.w = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    this.cross = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    this.tmp = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    this.tmpI = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];

    this.k2 = new Float64Array(n3);
    this.mask = new Uint8Array(n3);
    this.smooth = new Uint8Array(n3);
    const cut = Math.floor(N / 3);
    const low = Math.max(1, Math.floor(N / 6));
    for (let kz = 0; kz < N; kz++) {
      for (let ky = 0; ky < N; ky++) {
        const az = this.k[kz], ay = this.k[ky];
        for (let kx = 0; kx < N; kx++) {
          const ax = this.k[kx];
          const idx = kx + N * (ky + N * kz);
          this.k2[idx] = ax * ax + ay * ay + az * az;
          this.mask[idx] = (Math.abs(ax) <= cut && Math.abs(ay) <= cut && Math.abs(az) <= cut) ? 1 : 0;
          this.smooth[idx] = (Math.abs(ax) <= low && Math.abs(ay) <= low && Math.abs(az) <= low) ? 1 : 0;
        }
      }
    }

    this.t = 0;
    this.bkm = 0;
    this.dErot = 0;
    this.divMax = 0;
    this.initTaylorGreen();
  }

  /** u = (sin x cos y cos z, −cos x sin y cos z, 0) — the classic 3D vortex. */
  initTaylorGreen() {
    const N = this.N;
    for (let kz = 0; kz < N; kz++) {
      const z = TWO_PI * kz / N;
      for (let ky = 0; ky < N; ky++) {
        const y = TWO_PI * ky / N;
        for (let kx = 0; kx < N; kx++) {
          const x = TWO_PI * kx / N;
          const idx = kx + N * (ky + N * kz);
          this.u[0][idx] = Math.sin(x) * Math.cos(y) * Math.cos(z);
          this.u[1][idx] = -Math.cos(x) * Math.sin(y) * Math.cos(z);
          this.u[2][idx] = 0;
        }
      }
    }
    this.toSpectral();
    this.E0 = this.energy();
  }

  toSpectral() {
    const N = this.N;
    for (let c = 0; c < 3; c++) {
      this.re[c].set(this.u[c]);
      this.im[c].fill(0);
      fft3(this.re[c], this.im[c], N, false);
    }
  }

  /** Inverse transform of the spectral state into `this.u` (state preserved). */
  toReal() {
    const N = this.N;
    for (let c = 0; c < 3; c++) {
      this.reU[c].set(this.re[c]);
      this.imU[c].set(this.im[c]);
      fft3(this.reU[c], this.imU[c], N, true);
      for (let i = 0; i < this.n3; i++) this.u[c][i] = this.reU[c][i];
    }
  }

  energy() {
    let e = 0;
    for (let i = 0; i < this.n3; i++) e += this.u[0][i] ** 2 + this.u[1][i] ** 2 + this.u[2][i] ** 2;
    return 0.5 * e / this.n3;
  }

  /** ω̂ = i k × û, written into outR/outI (Fourier side). */
  vorticityHat(reIn, imIn, outR, outI) {
    const N = this.N, k = this.k;
    for (let kz = 0; kz < N; kz++) {
      const az = k[kz];
      for (let ky = 0; ky < N; ky++) {
        const ay = k[ky];
        for (let kx = 0; kx < N; kx++) {
          const ax = k[kx];
          const i = kx + N * (ky + N * kz);
          const ur = reIn[0][i], ui = imIn[0][i];
          const vr = reIn[1][i], vi = imIn[1][i];
          const sr = reIn[2][i], si = imIn[2][i];
          const cr = ay * sr - az * vr, ci = ay * si - az * vi;
          const dr = az * ur - ax * sr, di = az * ui - ax * si;
          const er = ax * vr - ay * ur, ei = ax * vi - ay * ui;
          outR[0][i] = -ci; outI[0][i] = cr;
          outR[1][i] = -di; outI[1][i] = dr;
          outR[2][i] = -ei; outI[2][i] = er;
        }
      }
    }
  }

  /**
   * Right-hand side:  ∂u/∂t = P[u × ω] − ν k² u
   * because (u·∇)u = ∇(|u|²/2) − u×ω and the gradient part is absorbed
   * by the pressure; P removes the residual longitudinal component.
   */
  rhs(reIn, imIn, nu) {
    const N = this.N, n3 = this.n3, k = this.k, k2 = this.k2;

    // u in real space (work arrays — the spectral state is untouched)
    for (let c = 0; c < 3; c++) {
      this.reU[c].set(reIn[c]);
      this.imU[c].set(imIn[c]);
      fft3(this.reU[c], this.imU[c], N, true);
      for (let i = 0; i < n3; i++) this.u[c][i] = this.reU[c][i];
    }

    // ω in real space
    this.vorticityHat(reIn, imIn, this.reW, this.imW);
    for (let c = 0; c < 3; c++) {
      fft3(this.reW[c], this.imW[c], N, true);
      for (let i = 0; i < n3; i++) this.w[c][i] = this.reW[c][i];
    }

    // the nonlinear term: u × ω in real space
    for (let i = 0; i < n3; i++) {
      const u1 = this.u[0][i], u2 = this.u[1][i], u3 = this.u[2][i];
      const w1 = this.w[0][i], w2 = this.w[1][i], w3 = this.w[2][i];
      this.cross[0][i] = u2 * w3 - u3 * w2;
      this.cross[1][i] = u3 * w1 - u1 * w3;
      this.cross[2][i] = u1 * w2 - u2 * w1;
    }

    // Fourier transform + 2/3 dealiasing
    for (let c = 0; c < 3; c++) {
      const r = this.tmp[c], m = this.tmpI[c];
      r.set(this.cross[c]);
      m.fill(0);
      fft3(r, m, N, false);
      for (let i = 0; i < n3; i++) {
        if (!this.mask[i]) { r[i] = 0; m[i] = 0; }
        this.reR[c][i] = r[i];
        this.imR[c][i] = m[i];
      }
    }

    // the Leray projection, applied jointly to the three components
    for (let kz = 0; kz < N; kz++) {
      const az = k[kz];
      for (let ky = 0; ky < N; ky++) {
        const ay = k[ky];
        for (let kx = 0; kx < N; kx++) {
          const ax = k[kx];
          const i = kx + N * (ky + N * kz);
          const kk = k2[i];
          if (kk > 1e-12 && this.mask[i]) {
            const dr = ax * this.reR[0][i] + ay * this.reR[1][i] + az * this.reR[2][i];
            const di = ax * this.imR[0][i] + ay * this.imR[1][i] + az * this.imR[2][i];
            const inv = 1 / kk;
            this.reR[0][i] -= ax * dr * inv;
            this.reR[1][i] -= ay * dr * inv;
            this.reR[2][i] -= az * dr * inv;
            this.imR[0][i] -= ax * di * inv;
            this.imR[1][i] -= ay * di * inv;
            this.imR[2][i] -= az * di * inv;
          } else {
            this.reR[0][i] = this.imR[0][i] = 0;
            this.reR[1][i] = this.imR[1][i] = 0;
            this.reR[2][i] = this.imR[2][i] = 0;
          }
        }
      }
    }

    // viscous term
    for (let c = 0; c < 3; c++) {
      for (let i = 0; i < n3; i++) {
        const d = -nu * k2[i];
        this.reR[c][i] += d * reIn[c][i];
        this.imR[c][i] += d * imIn[c][i];
      }
    }
  }

  /**
   * The continuous b-rotation of the repository protocol:
   *   u′ = u∥ + cos θ · u⊥ + sin θ · (ω̂ × u⊥),  θ = dt · θ_b,
   * with the axis taken from the low-pass filtered vorticity.
   */
  applyRotation(dt, thetaB) {
    const N = this.N, n3 = this.n3;
    const theta = dt * thetaB;
    if (theta === 0) return;

    this.vorticityHat(this.re, this.im, this.reW, this.imW);
    for (let c = 0; c < 3; c++) {
      for (let i = 0; i < n3; i++) {
        const m = this.smooth[i] ? 1 : 0;
        this.reW[c][i] *= m; this.imW[c][i] *= m;
      }
      fft3(this.reW[c], this.imW[c], N, true);
      for (let i = 0; i < n3; i++) this.w[c][i] = this.reW[c][i];
    }

    // the quadratic weight of the pinned protocol
    let wmax = 1e-12;
    for (let i = 0; i < n3; i++) {
      const wl = Math.hypot(this.w[0][i], this.w[1][i], this.w[2][i]);
      if (wl > wmax) wmax = wl;
    }

    let maxDE = 0;
    for (let i = 0; i < n3; i++) {
      const wx = this.w[0][i], wy = this.w[1][i], wz = this.w[2][i];
      const wl = Math.hypot(wx, wy, wz);
      const u1 = this.u[0][i], u2 = this.u[1][i], u3 = this.u[2][i];
      const e0 = 0.5 * (u1 * u1 + u2 * u2 + u3 * u3);
      if (wl < 1e-12) continue;
      const wr = wl / wmax;
      const w = wr * wr;
      const cT = Math.cos(theta * w), sT = Math.sin(theta * w);
      const nx = wx / wl, ny = wy / wl, nz = wz / wl;
      const dot = u1 * nx + u2 * ny + u3 * nz;
      const p1 = nx * dot, p2 = ny * dot, p3 = nz * dot;
      const q1 = u1 - p1, q2 = u2 - p2, q3 = u3 - p3;
      const c1 = ny * q3 - nz * q2;
      const c2 = nz * q1 - nx * q3;
      const c3 = nx * q2 - ny * q1;
      const v1 = p1 + cT * q1 + sT * c1;
      const v2 = p2 + cT * q2 + sT * c2;
      const v3 = p3 + cT * q3 + sT * c3;
      this.u[0][i] = v1; this.u[1][i] = v2; this.u[2][i] = v3;
      const e1 = 0.5 * (v1 * v1 + v2 * v2 + v3 * v3);
      const de = Math.abs(e1 - e0);
      if (de > maxDE) maxDE = de;
    }
    this.toSpectral();
    this.project();
    this.dErot = Math.max(this.dErot, maxDE);
  }

  /**
   * The Leray projection of the spectral state: the longitudinal part
   * is removed, so that the field stays divergence free.
   */
  project() {
    const N = this.N, n3 = this.n3, k = this.k, k2 = this.k2;
    for (let kz = 0; kz < N; kz++) {
      const az = k[kz];
      for (let ky = 0; ky < N; ky++) {
        const ay = k[ky];
        for (let kx = 0; kx < N; kx++) {
          const ax = k[kx];
          const i = kx + N * (ky + N * kz);
          const kk = k2[i];
          if (kk > 1e-12 && this.mask[i]) {
            const dr = ax * this.re[0][i] + ay * this.re[1][i] + az * this.re[2][i];
            const di = ax * this.im[0][i] + ay * this.im[1][i] + az * this.im[2][i];
            const inv = 1 / kk;
            this.re[0][i] -= ax * dr * inv;
            this.re[1][i] -= ay * dr * inv;
            this.re[2][i] -= az * dr * inv;
            this.im[0][i] -= ax * di * inv;
            this.im[1][i] -= ay * di * inv;
            this.im[2][i] -= az * di * inv;
          } else {
            this.re[0][i] = this.im[0][i] = 0;
            this.re[1][i] = this.im[1][i] = 0;
            this.re[2][i] = this.im[2][i] = 0;
          }
        }
      }
    }
  }

  /** One explicit midpoint (RK2) step. */
  step(dt, nu, thetaB, useB) {
    const n3 = this.n3;
    const re1 = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];
    const im1 = [new Float64Array(n3), new Float64Array(n3), new Float64Array(n3)];

    this.rhs(this.re, this.im, nu);
    for (let c = 0; c < 3; c++) {
      for (let i = 0; i < n3; i++) {
        re1[c][i] = this.re[c][i] + 0.5 * dt * this.reR[c][i];
        im1[c][i] = this.im[c][i] + 0.5 * dt * this.imR[c][i];
      }
    }
    this.rhs(re1, im1, nu);
    for (let c = 0; c < 3; c++) {
      for (let i = 0; i < n3; i++) {
        this.re[c][i] += dt * this.reR[c][i];
        this.im[c][i] += dt * this.imR[c][i];
      }
    }
    this.toReal();
    if (useB) this.applyRotation(dt, thetaB);
    this.updateVorticity();
    this.t += dt;
    return this.diagnostics(dt);
  }

  /** Refresh the real-space vorticity from the current spectral state. */
  updateVorticity() {
    const N = this.N, n3 = this.n3;
    this.vorticityHat(this.re, this.im, this.reW, this.imW);
    for (let c = 0; c < 3; c++) {
      fft3(this.reW[c], this.imW[c], N, true);
      for (let i = 0; i < n3; i++) this.w[c][i] = this.reW[c][i];
    }
  }

  diagnostics(dt) {
    const n3 = this.n3, N = this.N;
    let E = 0, Om = 0, wmax = 0;
    for (let i = 0; i < n3; i++) {
      const u1 = this.u[0][i], u2 = this.u[1][i], u3 = this.u[2][i];
      const w1 = this.w[0][i], w2 = this.w[1][i], w3 = this.w[2][i];
      E += 0.5 * (u1 * u1 + u2 * u2 + u3 * u3);
      Om += 0.5 * (w1 * w1 + w2 * w2 + w3 * w3);
      const wl = Math.hypot(w1, w2, w3);
      if (wl > wmax) wmax = wl;
    }
    E /= n3; Om /= n3;
    this.bkm += wmax * dt;
    let div = 0;
    for (let kz = 0; kz < N; kz++) {
      const az = this.k[kz];
      for (let ky = 0; ky < N; ky++) {
        const ay = this.k[ky];
        for (let kx = 0; kx < N; kx++) {
          const ax = this.k[kx];
          const i = kx + N * (ky + N * kz);
          const dr = ax * this.re[0][i] + ay * this.re[1][i] + az * this.re[2][i];
          const di = ax * this.im[0][i] + ay * this.im[1][i] + az * this.im[2][i];
          const d = Math.hypot(dr, di);
          if (d > div) div = d;
        }
      }
    }
    this.divMax = div / (n3 * n3);
    return { t: this.t, E, Om, wmax, bkm: this.bkm, dErot: this.dErot, div: this.divMax };
  }
}

/* ---------------------------------------------------------------
   2D forced cascade solver
   --------------------------------------------------------------- */

export class Solver2D {
  constructor(N = 64) {
    this.N = N;
    const n2 = N * N;
    this.n2 = n2;
    this.k = waveNumbers(N);
    this.kx = new Float64Array(n2);
    this.ky = new Float64Array(n2);
    this.k2 = new Float64Array(n2);
    for (let j = 0; j < N; j++) {
      for (let i = 0; i < N; i++) {
        const idx = i + N * j;
        this.kx[idx] = this.k[i];
        this.ky[idx] = this.k[j];
        this.k2[idx] = this.k[i] ** 2 + this.k[j] ** 2;
      }
    }
    // spectral vorticity (persistent) and work areas
    this.wre = new Float64Array(n2);
    this.wim = new Float64Array(n2);
    this.ur = new Float64Array(n2); this.ui = new Float64Array(n2);
    this.vr = new Float64Array(n2); this.vi = new Float64Array(n2);
    this.wr = new Float64Array(n2); this.wi = new Float64Array(n2);
    this.dxr = new Float64Array(n2); this.dxi = new Float64Array(n2);
    this.dyr = new Float64Array(n2); this.dyi = new Float64Array(n2);
    this.u = new Float64Array(n2); this.v = new Float64Array(n2); this.w = new Float64Array(n2);
    this.rR = new Float64Array(n2); this.rI = new Float64Array(n2);
    this.t = 0;
    this.init();
  }

  init() {
    const N = this.N;
    let seed = 20260916;
    const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff - 0.5; };
    for (let j = 0; j < N; j++) {
      for (let i = 0; i < N; i++) {
        const idx = i + N * j;
        const kk = Math.hypot(this.kx[idx], this.ky[idx]) + 1e-9;
        const amp = Math.exp(-kk / 6) / (kk * kk);
        this.wre[idx] = rnd() * amp;
        this.wim[idx] = rnd() * amp;
      }
    }
  }

  /** Velocity and vorticity in real space, from the spectral state. */
  velocity() {
    const N = this.N, n2 = this.n2;
    for (let i = 0; i < n2; i++) {
      const kk = this.k2[i];
      const ar = this.wre[i], ai = this.wim[i];
      if (kk < 1e-12) { this.ur[i] = this.ui[i] = this.vr[i] = this.vi[i] = 0; continue; }
      const inv = 1 / kk;
      // û = −i ky ω̂ / k² ; v̂ = i kx ω̂ / k²
      this.ur[i] = this.ky[i] * ai * inv;
      this.ui[i] = -this.ky[i] * ar * inv;
      this.vr[i] = -this.kx[i] * ai * inv;
      this.vi[i] = this.kx[i] * ar * inv;
    }
    fft2(this.ur, this.ui, N, true);
    fft2(this.vr, this.vi, N, true);
    this.wr.set(this.wre); this.wi.set(this.wim);
    fft2(this.wr, this.wi, N, true);
    for (let i = 0; i < n2; i++) {
      this.u[i] = this.ur[i]; this.v[i] = this.vr[i]; this.w[i] = this.wr[i];
    }
  }

  step(dt, nu, eps, kForce) {
    const N = this.N, n2 = this.n2;
    this.velocity();

    // spectral derivatives of ω (the spectral state stays in wre/wim)
    for (let i = 0; i < n2; i++) {
      this.dxr[i] = -this.kx[i] * this.wim[i];
      this.dxi[i] = this.kx[i] * this.wre[i];
    }
    fft2(this.dxr, this.dxi, N, true);
    for (let i = 0; i < n2; i++) {
      this.dyr[i] = -this.ky[i] * this.wim[i];
      this.dyi[i] = this.ky[i] * this.wre[i];
    }
    fft2(this.dyr, this.dyi, N, true);

    for (let i = 0; i < n2; i++) {
      this.rR[i] = -(this.u[i] * this.dxr[i] + this.v[i] * this.dyr[i]);
      this.rI[i] = 0;
    }
    fft2(this.rR, this.rI, N, false);

    // viscous term
    for (let i = 0; i < n2; i++) {
      const d = -nu * this.k2[i];
      this.rR[i] += d * this.wre[i];
      this.rI[i] += d * this.wim[i];
    }
    // forcing: a shear mode at k = kForce (a fixed cosine pattern)
    for (let j = 0; j < N; j++) {
      if (this.ky[j] !== 0) continue;
      for (let i = 0; i < N; i++) {
        const idx = i + N * j;
        if (Math.abs(Math.abs(this.kx[idx]) - kForce) < 0.01) {
          this.rR[idx] += eps * (this.kx[idx] > 0 ? 1 : -1);
        }
      }
    }

    for (let i = 0; i < n2; i++) {
      this.wre[i] += dt * this.rR[i];
      this.wim[i] += dt * this.rI[i];
    }
    this.t += dt;
    return this.spectrum();
  }

  /** Shell energy spectrum E(k) = Σ ½|ω̂_k|². */
  spectrum() {
    const N = this.N, n2 = this.n2;
    const kmax = Math.floor(N / 2);
    const E = new Float64Array(kmax + 1);
    for (let j = 0; j < N; j++) {
      for (let i = 0; i < N; i++) {
        const idx = i + N * j;
        const kk = Math.round(Math.hypot(this.kx[idx], this.ky[idx]));
        if (kk <= kmax) E[kk] += 0.5 * (this.wre[idx] ** 2 + this.wim[idx] ** 2) / (n2 * n2);
      }
    }
    const out = [];
    for (let k = 1; k <= kmax; k++) out.push([k, E[k]]);
    let etot = 0;
    for (let k = 1; k <= kmax; k++) etot += E[k];
    return { t: this.t, E: etot, spectrum: out, etot };
  }
}