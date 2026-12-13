/* ============================================================
   physics/karman — 2D pseudo-spectral flow past a bluff body
   · vorticity–streamfunction Navier–Stokes on a periodic unit box
   · Bruley–Kadoch–Schneider volume penalization (immersed body):
     ∂t ω + (u·∇)ω = ν∇²ω + ∇×f,  f = λ·χ·(u_target − u)
   · velocity from ω through ψ̂ = −ω̂/k², packed complex IFFTs
     (4 transforms per RHS evaluation instead of 8)
   · Strouhal / lift / drag from the penalization force integral
   · masks: a smooth cylinder and the two-pier bridge section
   Coordinate convention: row-major arrays, index = j·N + i,
   i is the x index, j the y index; physical box [0,1]².
   ============================================================ */

import { fft, fft2, waveNumbers } from './fft.js';

/* smoothstep mask helper: 1 inside the body, 0 outside */
function smoothstep(x) {
  const t = Math.min(1, Math.max(0, x));
  return t * t * (3 - 2 * t);
}

/** Distance to an axis-aligned rounded rectangle (for piers). */
function distRoundedRect(x, y, cx, cy, hw, hh, r) {
  const dx = Math.abs(x - cx) - (hw - r);
  const dy = Math.abs(y - cy) - (hh - r);
  const ox = Math.max(dx, 0), oy = Math.max(dy, 0);
  return Math.sqrt(ox * ox + oy * oy) + Math.min(Math.max(dx, dy), 0) - r;
}

/** Smooth cylinder penalization mask. D is the diameter in box units. */
export function cylinderMask(N, { cx = 0.32, cy = 0.5, D = 0.2, soft = 3 } = {}) {
  const chi = new Float64Array(N * N);
  const h = 1 / N;
  const softDist = soft * h;
  for (let j = 0; j < N; j++) {
    const y = (j + 0.5) * h;
    for (let i = 0; i < N; i++) {
      const x = (i + 0.5) * h;
      const d = Math.hypot(x - cx, y - cy) - D / 2;
      chi[j * N + i] = 1 - smoothstep((d + softDist) / (2 * softDist));
    }
  }
  return chi;
}

/**
 * Two bridge piers in plan view: rounded-rect footprints separated by
 * `gap` in y, both centred at x = cx. The flow runs along +x.
 */
export function piersMask(N, { cx = 0.30, cy = 0.5, w = 0.10, h = 0.14, gap = 0.22, soft = 3 } = {}) {
  const chi = new Float64Array(N * N);
  const hCell = 1 / N;
  const softDist = soft * hCell;
  const y1 = cy - gap / 2, y2 = cy + gap / 2;
  for (let j = 0; j < N; j++) {
    const y = (j + 0.5) * hCell;
    for (let i = 0; i < N; i++) {
      const x = (i + 0.5) * hCell;
      const d1 = distRoundedRect(x, y, cx, y1, w / 2, h / 2, Math.min(w, h) * 0.25);
      const d2 = distRoundedRect(x, y, cx, y2, w / 2, h / 2, Math.min(w, h) * 0.25);
      const d = Math.min(d1, d2);
      chi[j * N + i] = 1 - smoothstep((d + softDist) / (2 * softDist));
    }
  }
  return chi;
}

export class KarmanSolver {
  /**
   * @param {object} opts { N, Re, mask, baseU, lambda }
   *   N        grid points per side (N×N, power of two — the FFT is
   *            radix-2),
   *   Re       Reynolds number on the reference diameter D = 0.2,
   *   mask     Float64Array(N²) penalization fraction, or null (cylinder),
   *   baseU    uniform inflow speed,
   *   lambda   penalization stiffness (leakage ε = 1/λ; 100 keeps
   *            the explicit RK2 stable at dt = 0.003).
   */
  constructor({ N = 128, Re = 100, mask = null, baseU = 1, lambda = 100 } = {}) {
    this.N = N;
    this.baseU = baseU;
    this.lambda = lambda;
    this.D = 0.2;
    this.nu = baseU * this.D / Re;
    this.t = 0;
    this.mask = mask || cylinderMask(N);
    this.chi = this.mask;

    const n2 = N * N;
    this.n2 = n2;
    this.h = 1 / N;

    /* spectral workspace */
    this.wre = new Float64Array(n2);   // vorticity, real
    this.wim = new Float64Array(n2);   // vorticity, imag
    this.k1re = new Float64Array(n2);  // RK2 stage buffers (spectral)
    this.k1im = new Float64Array(n2);
    this.k2re = new Float64Array(n2);
    this.k2im = new Float64Array(n2);
    this.sre = new Float64Array(n2);   // stage state
    this.sim = new Float64Array(n2);

    /* physical caches */
    this.ux = new Float64Array(n2);    // perturbation velocity
    this.uy = new Float64Array(n2);
    this.wx = new Float64Array(n2);    // ∂xω, ∂yω
    this.wy = new Float64Array(n2);
    this.wr = new Float64Array(n2);    // physical vorticity

    /* wavenumbers (periodic unit box: k = 2π·integer) */
    const kx = new Float64Array(N), ky = new Float64Array(N);
    const wn = waveNumbers(N);
    const TAU = Math.PI * 2;
    for (let i = 0; i < N; i++) { kx[i] = TAU * wn[i]; ky[i] = TAU * wn[i]; }
    this.kx = kx; this.ky = ky;
    this.k2 = new Float64Array(n2);
    this.dealias = new Uint8Array(n2);
    const third = N / 3;
    for (let j = 0; j < N; j++) {
      for (let i = 0; i < N; i++) {
        const p = j * N + i;
        const k2v = kx[i] * kx[i] + ky[j] * ky[j];
        this.k2[p] = k2v > 1e-12 ? k2v : 1;
        this.dealias[p] = (Math.abs(wn[i]) > third || Math.abs(wn[j]) > third) ? 1 : 0;
      }
    }
    this.kxS = kx; this.kyS = ky;

    /* shared transform workspaces */
    this.are = new Float64Array(n2);
    this.aim = new Float64Array(n2);
    this.bre = new Float64Array(n2);
    this.bim = new Float64Array(n2);

    /* lift history ring buffer for the Strouhal fit */
    this.histLen = 4096;
    this.hist = new Float64Array(this.histLen);
    this.histHead = 0;
    this.histFill = 0;
    this.cdSum = 0; this.cdN = 0; this.clSqSum = 0; this.clN = 0;
    this._st = null;
    this._clRms = null; this._cdMean = null;
    this._histDirty = 0;

    /* impulsive start: small asymmetric noise so the wake develops fast */
    this._seedNoise();
    this._toSpectral();
    this._rhs(this.wre, this.wim, this.k1re, this.k1im, false);
  }

  _seedNoise() {
    /* two counter-rotating spots behind the body — breaks the symmetry
       and shortens the transient from ~6 cycles to ~1.5. The seed goes
       into the PHYSICAL array; _toSpectral() reads it. */
    const N = this.N, h = this.h;
    const spots = [
      { x: 0.50, y: 0.40, s: 1.5 },
      { x: 0.50, y: 0.60, s: -1.0 },
      { x: 0.56, y: 0.47, s: 0.8 }
    ];
    for (const sp of spots) {
      for (let j = 0; j < N; j++) {
        for (let i = 0; i < N; i++) {
          const x = (i + 0.5) * h, y = (j + 0.5) * h;
          const d2 = ((x - sp.x) ** 2 + (y - sp.y) ** 2) / (0.02 * 0.02);
          this.wr[j * N + i] += sp.s * Math.exp(-d2);
        }
      }
    }
  }

  _toSpectral() {
    /* physical → spectral of the current real vorticity */
    const N = this.N, n2 = this.n2;
    for (let p = 0; p < n2; p++) { this.wre[p] = this.wr[p]; this.wim[p] = 0; }
    fft2(this.wre, this.wim, N, false);
  }

  _toPhysical() {
    const N = this.N, n2 = this.n2;
    const ar = this.are, ai = this.aim;
    for (let p = 0; p < n2; p++) { ar[p] = this.wre[p]; ai[p] = this.wim[p]; }
    fft2(ar, ai, N, true);
    for (let p = 0; p < n2; p++) this.wr[p] = ar[p];
  }

  /**
   * One RHS evaluation in spectral space.
   * in/out: (sre, sim) spectral vorticity → (kre, kim) spectral dω/dt.
   * Also refreshes the physical velocity caches from the LAST evaluation
   * (second RK stage), so step() leaves ux/uy/wr consistent with the state.
   */
  _rhs(sre, sim, kre, kim, cacheOut) {
    const N = this.N, n2 = this.n2;
    const kx = this.kx, ky = this.ky, k2 = this.k2;
    const ar = this.are, ai = this.aim, br = this.bre, bi = this.bim;

    /* --- velocity from ψ̂ = ω̂/k² (ω = −∇²ψ), packed bundle ux + i·uy - */
    for (let p = 0; p < n2; p++) {
      const psi = 1 / k2[p];
      /* F(ux + i uy) = ψ̂·(kx + i·ky) */
      ar[p] = psi * (sre[p] * kx[p % N] - sim[p] * ky[(p / N) | 0]);
      ai[p] = psi * (sre[p] * ky[(p / N) | 0] + sim[p] * kx[p % N]);
    }
    this._dealias(ar, ai);
    fft2(ar, ai, N, true);
    const ux = this.ux, uy = this.uy;
    for (let p = 0; p < n2; p++) {
      ux[p] = ar[p];
      uy[p] = ai[p];
    }

    /* --- ∇ω, packed bundle ωx + i·ωy: F = ω̂·(i·kx − ky) ----------- */
    for (let p = 0; p < n2; p++) {
      const i = p % N, j = (p / N) | 0;
      const a = sre[p], b = sim[p];
      /* (a+ib)·(i·kx − ky) = (−ky·a − kx·b) + i(kx·a − ky·b) */
      ar[p] = -ky[j] * a - kx[i] * b;
      ai[p] = kx[i] * a - ky[j] * b;
    }
    fft2(ar, ai, N, true);
    const wx = this.wx, wy = this.wy, wr = this.wr;
    for (let p = 0; p < n2; p++) {
      wx[p] = ar[p];
      wy[p] = ai[p];
    }
    if (cacheOut !== false) {
      for (let p = 0; p < n2; p++) {
        br[p] = sre[p]; bi[p] = sim[p];
      }
      fft2(br, bi, N, true);
      for (let p = 0; p < n2; p++) wr[p] = br[p];
    }

    /* --- advection −(u·∇)ω in physical space + penalization force ---
       f = λχ(u_target − u) with u_target = 0; its curl enters the RHS
       (Kadoch–Schneider volume penalization, vorticity form) */
    const U = this.baseU, chi = this.chi;
    let fxInt = 0, fyInt = 0;
    const h2 = this.h * this.h;
    for (let p = 0; p < n2; p++) {
      const uTotX = U + ux[p], uTotY = uy[p];
      br[p] = -(uTotX * wx[p] + uTotY * wy[p]);
      bi[p] = 0;
      /* force density on the fluid + reaction on the body */
      ar[p] = -this.lambda * chi[p] * uTotX;
      ai[p] = -this.lambda * chi[p] * uTotY;
      fxInt += this.lambda * chi[p] * uTotX * h2;
      fyInt += this.lambda * chi[p] * uTotY * h2;
    }
    fft2(br, bi, N, false);          /* spectral advection */
    this._dealias(br, bi);

    /* ∇×f from the packed F(fx + i·fy):
       F(fx) = (P+P*(−k))/2, F(fy) = (P−P*(−k))/(2i)
       curl = i·kx·F(fy) − i·ky·F(fx) */
    fft2(ar, ai, N, false);
    for (let p = 0; p < n2; p++) {
      const i = p % N, j = (p / N) | 0;
      const q = ((N - j) % N) * N + ((N - i) % N);
      const pr = ar[p], pi = ai[p], qr = ar[q], qi = ai[q];
      const Fxr = 0.5 * (pr + qr), Fxi = 0.5 * (pi - qi);
      const Fyr = 0.5 * (pi + qi), Fyi = 0.5 * (qr - pr);
      kre[p] = br[p] - this.nu * k2[p] * sre[p] + (-kx[i] * Fyi + ky[j] * Fxi);
      kim[p] = bi[p] - this.nu * k2[p] * sim[p] + (kx[i] * Fyr - ky[j] * Fxr);
      if (this.dealias[p]) { kre[p] = 0; kim[p] = 0; }
    }

    /* force coefficients: Cd = Fx/(½U²D), Cl = Fy/(½U²D) —
       valid in every evaluation, independent of the wr cache */
    {
      const den = 0.5 * this.baseU * this.baseU * this.D;
      this._lastCd = fxInt / den;
      this._lastCl = fyInt / den;
    }
  }

  _dealias(re, im) {
    const d = this.dealias, n2 = this.n2;
    for (let p = 0; p < n2; p++) {
      if (d[p]) { re[p] = 0; im[p] = 0; }
    }
  }

  /** One RK2 (Heun) step of size dt (penalization is inside the RHS). */
  step(dt) {
    const n2 = this.n2;
    this._rhs(this.wre, this.wim, this.k1re, this.k1im, false);
    for (let p = 0; p < n2; p++) {
      this.sre[p] = this.wre[p] + dt * this.k1re[p];
      this.sim[p] = this.wim[p] + dt * this.k1im[p];
    }
    this._rhs(this.sre, this.sim, this.k2re, this.k2im, false);
    for (let p = 0; p < n2; p++) {
      this.wre[p] += 0.5 * dt * (this.k1re[p] + this.k2re[p]);
      this.wim[p] += 0.5 * dt * (this.k1im[p] + this.k2im[p]);
    }
    this.t += dt;
    this._lastDt = dt;
    this._toPhysical();

    /* lift/drag history (per step) */
    const cd = this._lastCd || 0, cl = this._lastCl || 0;
    this.hist[this.histHead] = cl;
    this.histHead = (this.histHead + 1) % this.histLen;
    if (this.histFill < this.histLen) this.histFill++;
    this.cdSum += cd; this.cdN++;
    this.clSqSum += cl * cl; this.clN++;
    this._histDirty++;

    if (this._histDirty >= 64) { this._statsFromHistory(); this._histDirty = 0; }
    return dt;
  }

  /**
   * Advance by T simulated seconds in budgeted steps.
   * Returns the number of steps actually taken.
   */
  advance(T, { maxSteps = 200, dtMax = 0.0015 } = {}) {
    let steps = 0, left = T;
    while (left > 1e-9 && steps < maxSteps) {
      const dt = Math.min(dtMax, left);
      this.step(dt);
      left -= dt;
      steps++;
    }
    return steps;
  }

  _statsFromHistory() {
    if (this.histFill < 256) return;
    const W = Math.min(this.histFill, this.histLen);
    const W2 = 2048 >= W ? 2048 : 4096;
    /* use the most recent 2048 (or 4096) samples */
    const use = Math.min(W, W2);
    const re = new Float64Array(W2);
    const im = new Float64Array(W2);
    let mean = 0;
    for (let i = 0; i < use; i++) {
      const idx = (this.histHead - 1 - i + 2 * this.histLen) % this.histLen;
      re[i] = this.hist[idx];
      mean += re[i];
    }
    mean /= use;
    /* Hann window + mean removal + linear detrend (the shedding grows
       out of a transient — a trend would mask the oscillation peak) */
    let sx = 0, sy = 0, sxy = 0, sxx = 0;
    for (let i = 0; i < use; i++) {
      sy += re[i] - mean; sx += i; sxy += i * (re[i] - mean); sxx += i * i;
    }
    const slope = (use * sxy - sx * sy) / Math.max(1e-12, use * sxx - sx * sx);
    for (let i = 0; i < use; i++) {
      re[i] = (re[i] - mean - slope * i) *
        (0.5 - 0.5 * Math.cos(2 * Math.PI * i / (use - 1)));
    }
    fft(re, im, W2, false);
    /* peak of |Cl̂|² over resolvable frequencies */
    let best = 0, bestK = 0;
    for (let k = 2; k < use / 2; k++) {
      const p = re[k] * re[k] + im[k] * im[k];
      if (p > best) { best = p; bestK = k; }
    }
    /* bin → Hz: the history is sampled once per step (dt = _lastDt) */
    const f = bestK / (W2 * Math.max(1e-9, this._lastDt || 0.0015));
    this._st = f * this.D / this.baseU;
    this._clRms = Math.sqrt(this.clSqSum / Math.max(1, this.clN));
    this._cdMean = this.cdSum / Math.max(1, this.cdN);
    if (this.clN > 40000) { this.clSqSum = this.clSqSum / 2; this.clN /= 2; this.cdSum /= 2; this.cdN /= 2; }
  }

  /** Instantaneous hydrodynamic force on the body (dimensionless). */
  force() { return { Cd: this._lastCd || 0, Cl: this._lastCl || 0 }; }

  /** Rolling statistics: Strouhal number, Cl rms, Cd mean. */
  stats() {
    return { St: this._st, Cl_rms: this._clRms, Cd_mean: this._cdMean, t: this.t };
  }

  /** Total velocity at physical (x, y) ∈ [0,1)², bilinear. */
  velAt(x, y) {
    const N = this.N, h = this.h;
    let gx = x * N - 0.5, gy = y * N - 0.5;
    gx = ((gx % N) + N) % N;
    gy = ((gy % N) + N) % N;
    const i0 = Math.floor(gx), j0 = Math.floor(gy);
    const i1 = (i0 + 1) % N, j1 = (j0 + 1) % N;
    const fx = gx - i0, fy = gy - j0;
    const p00 = j0 * N + i0, p10 = j0 * N + i1, p01 = j1 * N + i0, p11 = j1 * N + i1;
    const vx = (this.ux[p00] * (1 - fx) + this.ux[p10] * fx) * (1 - fy) +
               (this.ux[p01] * (1 - fx) + this.ux[p11] * fx) * fy;
    const vy = (this.uy[p00] * (1 - fx) + this.uy[p10] * fx) * (1 - fy) +
               (this.uy[p01] * (1 - fx) + this.uy[p11] * fx) * fy;
    return { x: vx + this.baseU, y: vy };
  }

  vorticity() { return this.wr; }

  /**
   * Route B protocol step (nsb_kit/constants l5): rotate the RESOLVED
   * velocity by `angle` (2D Rodrigues about ẑ: u′ = R(angle)·u), then
   * rebuild the spectral vorticity as ω̂ = curl(u′) with the Leray
   * projection.  The box-mean vorticity mode is preserved; the physical
   * caches are refreshed.  With angle = dt·θ_b per step this is the
   * continuous b-rotation of the repository protocol.
   */
  rotateVelocity(angle) {
    const N = this.N, n2 = this.n2;
    if (!angle) return;
    const c = Math.cos(angle), s = Math.sin(angle);
    const ar = this.are, ai = this.aim;
    const U = this.baseU, ux = this.ux, uy = this.uy;
    for (let p = 0; p < n2; p++) {
      const tx = U + ux[p], ty = uy[p];
      ar[p] = tx * c - ty * s;      /* rotated TOTAL velocity, perturbation part */
      ai[p] = tx * s + ty * c;
    }
    /* ω̂ = curl(u′) = i·kx·F(uy′) − i·ky·F(ux′), unpacked from P = F(ux′+i·uy′) */
    fft2(ar, ai, N, false);
    const kx = this.kx, ky = this.ky;
    const meanWre = this.wre[0], meanWim = this.wim[0];
    for (let p = 0; p < n2; p++) {
      const i = p % N, j = (p / N) | 0;
      const q = ((N - j) % N) * N + ((N - i) % N);
      const pr = ar[p], pi = ai[p], qr = ar[q], qi = ai[q];
      const Fxr = 0.5 * (pr + qr), Fxi = 0.5 * (pi - qi);
      const Fyr = 0.5 * (pi + qi), Fyi = 0.5 * (qr - pr);
      const k2p = kx[i] * kx[i] + ky[j] * ky[j];
      let fxr = Fxr, fxi = Fxi, fyr = Fyr, fyi = Fyi;
      if (k2p > 1e-12) {
        /* Leray projection before the curl (curl is insensitive to it,
           but the projection keeps the velocity bookkeeping consistent) */
        const dotR = kx[i] * Fxr + ky[j] * Fyr;
        const dotI = kx[i] * Fxi + ky[j] * Fyi;
        const gr = dotR / k2p, gi = dotI / k2p;
        fxr -= kx[i] * gr; fxi -= kx[i] * gi;
        fyr -= ky[j] * gr; fyi -= ky[j] * gi;
      } else { fxr = 0; fxi = 0; fyr = 0; fyi = 0; }
      this.wre[p] = -kx[i] * fyi + ky[j] * fxi;
      this.wim[p] = kx[i] * fyr - ky[j] * fxr;
      if (this.dealias[p]) { this.wre[p] = 0; this.wim[p] = 0; }
    }
    this.wre[0] = meanWre;
    this.wim[0] = meanWim;
    /* refresh the velocity caches: u = K[ω_new] */
    this._rhs(this.wre, this.wim, this.k1re, this.k1im, false);
    this._toPhysical();
  }
}
