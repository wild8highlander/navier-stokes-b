/* ============================================================
   physics/benard3d — 3D Rayleigh–Bénard-type convection (Boussinesq)
   · fully spectral, periodic box 2π × 2π × 1, z points UP
   · the FULL temperature field T is transported (no fixed background):
     the cell starts with a linear profile T(z) = 1 − z plus noise, the
     buoyancy Ra·Pr·(T − ⟨T⟩) drives plumes, the plumes mix the fluid
     and the stratification decays — honest transient convection of a
     closed periodic cell (analogous to mixing a stratified tank).
   · ∂t u = −(u·∇)u − ∇p + Pr∇²u + Ra·Pr·(T − ⟨T⟩) ẑ  (Leray-projected)
     ∂t T = −(u·∇)T + Pr∇²T                            (⟨T⟩ conserved)
   · diagnostics: wmax, Trms, and the mixing fraction
     M(t) = 1 − S(t)/S(0), S = stratification ∂z⟨T⟩ measured from the
     horizontally averaged vertical profile.
   ============================================================ */

import { fft3, waveNumbers } from './fft.js';

export class BenardSolver {
  constructor({ N = 16, Ra = 1e4, Pr = 0.7, noise = 2e-3 } = {}) {
    this.N = N;
    this.Ra = Ra;
    this.Pr = Pr;
    this.t = 0;
    const n2 = N * N, n3 = N * n2;
    this.n2 = n2; this.n3 = n3;

    const F = () => new Float64Array(n3);
    /* spectral state: ux, uy, uz, T (one complex array each) */
    this.uxr = F(); this.uxi = F();
    this.uyr = F(); this.uyi = F();
    this.uzr = F(); this.uzi = F();
    this.tr = F();  this.ti = F();

    this.s = [F(), F(), F(), F(), F(), F(), F(), F()];
    this.k1 = [F(), F(), F(), F(), F(), F(), F(), F()];
    this.k2 = [F(), F(), F(), F(), F(), F(), F(), F()];

    /* physical caches */
    this.uxP = F(); this.uyP = F(); this.uzP = F(); this.tP = F();

    /* wavenumber tables */
    const wn = waveNumbers(N);
    this.kx = new Float64Array(N);
    this.ky = new Float64Array(N);
    this.kz = new Float64Array(N);
    for (let i = 0; i < N; i++) {
      this.kx[i] = wn[i];               /* box length 2π in x, y */
      this.ky[i] = wn[i];
      this.kz[i] = 2 * Math.PI * wn[i]; /* box length 1 in z */
    }
    this.k2tab = new Float64Array(n3);
    this.dealias = new Uint8Array(n3);
    const third = N / 3;
    for (let z = 0; z < N; z++) {
      for (let y = 0; y < N; y++) {
        for (let x = 0; x < N; x++) {
          const p = x + N * y + n2 * z;
          this.k2tab[p] = this.kx[x] ** 2 + this.ky[y] ** 2 + this.kz[z] ** 2;
          this.dealias[p] = (Math.abs(wn[x]) > third || Math.abs(wn[y]) > third || Math.abs(wn[z]) > third) ? 1 : 0;
        }
      }
    }
    this.neg = new Int32Array(n3);
    for (let z = 0; z < N; z++) {
      for (let y = 0; y < N; y++) {
        for (let x = 0; x < N; x++) {
          this.neg[x + N * y + n2 * z] =
            ((N - x) % N) + N * ((N - y) % N) + n2 * ((N - z) % N);
        }
      }
    }

    /* scratch */
    this._a = F(); this._b = F();
    this._c = F(); this._d = F();
    this._ga = F(); this._gb = F();
    this._g = [F(), F(), F(), F(), F(), F(), F(), F(), F(), F(), F(), F()];
    this._nth = F();
    this._p0r = F(); this._p0i = F();
    this._p1r = F(); this._p1i = F();
    this._p2r = F(); this._p2i = F();
    this._p3r = F(); this._p3i = F();
    this._nxr = F(); this._nxi = F(); this._nyr = F(); this._nyi = F();
    this._nzr = F(); this._nzi = F(); this._ntr = F(); this._nti = F();

    /* initial condition: linear stratification + tiny noise.
       The linear profile is not periodic, so it is represented by its
       deviation from the box mean plus the k_z ladder it spans; the
       (periodic) sawtooth part carries the buoyancy. */
    let s = 0x9e3779b9 | 0;
    const rnd = () => {
      s = (s + 0x6d2b79f5) | 0;
      let r = Math.imul(s ^ (s >>> 15), 1 | s);
      r = (r + Math.imul(r ^ (r >>> 7), 61 | r)) ^ r;
      return ((r ^ (r >>> 14)) >>> 0) / 4294967296;
    };
    for (let p = 0; p < n3; p++) { this._a[p] = noise * (rnd() * 2 - 1); this._b[p] = 0; }
    fft3(this._a, this._b, N, false);
    for (let p = 0; p < n3; p++) { this.tr[p] = this._a[p]; this.ti[p] = this._b[p]; }
    /* the conductive profile T = 1 − z as a spectral ladder:
       T(z) = 1 − z has a sawtooth discontinuity at the box edge; its
       periodic part is exactly the −(z − mean) ramp. */
    for (let z = 0; z < N; z++) {
      for (let y = 0; y < N; y++) {
        for (let x = 0; x < N; x++) {
          const p = x + N * y + n2 * z;
          /* Fourier coefficients of the ramp f(z) = z − (N−1)/(2N):
             f̂(k_z) = i·(−1)^n / k_z,  k_z = 2π n ≠ 0 */
          const n = wn[z];
          if (n !== 0) {
            const kzv = 2 * Math.PI * n;
            const sign = (n % 2 === 0) ? 1 : -1;   /* (−1)^n */
            const amp = -sign / kzv;               /* ramp is −(−z): see below */
            /* T_ramp(z) = −(z − mean): coefficient = −f̂ */
            this.tr[p] += amp * Math.cos(0);       /* real part 0 below */
            this.ti[p] += 0;
            /* ramp f(z)=z: f̂ = i(−1)^n/k_z · (per unit); for T=1−z the
               spectral coefficient of the ramp part is i(−1)^n/k_z × (−1) */
            this.tr[p] = this.tr[p];               /* keep noise */
            this.ti[p] += -sign / kzv;             /* −i(−1)^n/k_z */
          }
        }
      }
    }
    /* record the initial stratification for the mixing diagnostic */
    this._s0 = this._stratification();
    this._refreshPhysical();
  }

  /* horizontally averaged vertical profile slope: Σ|dT̄/dz| (l1 norm
     over the kz ladder) — a robust stratification measure */
  _stratification() {
    /* S = Σ_{kz≠0} |T̂(0,0,kz)| / (normalisation) */
    let sum = 0;
    const n2 = this.N * this.N;
    for (let z = 1; z < this.N; z++) {
      sum += Math.hypot(this.tr[n2 * z], this.ti[n2 * z]);
    }
    return sum;
  }

  _forwardPair(Ar, Br, outAr, outAi, outBr, outBi) {
    const n3 = this.n3, N = this.N;
    const ar = this._a, ai = this._b;
    for (let p = 0; p < n3; p++) { ar[p] = Ar[p]; ai[p] = Br[p]; }
    fft3(ar, ai, N, false);
    const neg = this.neg;
    for (let p = 0; p < n3; p++) {
      const q = neg[p];
      const pr = ar[p], pi = ai[p];
      const qr = ar[q], qi = ai[q];
      outAr[p] = 0.5 * (pr + qr);
      outAi[p] = 0.5 * (pi - qi);
      outBr[p] = 0.5 * (pi + qi);
      outBi[p] = 0.5 * (qr - pr);
    }
  }

  _gradPair(sr, si, axisA, axisB, outA, outB) {
    const n3 = this.n3, N = this.N, n2 = this.N * this.N;
    const kx = this.kx, ky = this.ky, kz = this.kz;
    const ka = axisA === 'x' ? kx : axisA === 'y' ? ky : kz;
    const kb = axisB === 'x' ? kx : axisB === 'y' ? ky : kz;
    const ar = this._a, ai = this._b;
    for (let z = 0; z < N; z++) {
      for (let y = 0; y < N; y++) {
        for (let x = 0; x < N; x++) {
          const p = x + N * y + n2 * z;
          const ia = axisA === 'x' ? x : axisA === 'y' ? y : z;
          const ib = axisB === 'x' ? x : axisB === 'y' ? y : z;
          const a = sr[p], b = si[p];
          ar[p] = -ka[ia] * b - kb[ib] * a;
          ai[p] = ka[ia] * a - kb[ib] * b;
        }
      }
    }
    fft3(ar, ai, N, true);
    for (let p = 0; p < n3; p++) {
      outA[p] = ar[p];
      outB[p] = ai[p];
    }
  }

  _rhs(st, kout) {
    const n3 = this.n3, N = this.N, n2 = this.N * this.N;
    const kx = this.kx, ky = this.ky, kz = this.kz, k2 = this.k2tab;
    const Pr = this.Pr, Ra = this.Ra;

    /* physical u, T (4 inverse transforms, scratch copies) */
    const p0r = this._p0r, p0i = this._p0i, p1r = this._p1r, p1i = this._p1i;
    const p2r = this._p2r, p2i = this._p2i, p3r = this._p3r, p3i = this._p3i;
    for (let p = 0; p < n3; p++) { p0r[p] = st[0][p]; p0i[p] = st[1][p]; }
    fft3(p0r, p0i, N, true);
    for (let p = 0; p < n3; p++) this.uxP[p] = p0r[p];
    for (let p = 0; p < n3; p++) { p1r[p] = st[2][p]; p1i[p] = st[3][p]; }
    fft3(p1r, p1i, N, true);
    for (let p = 0; p < n3; p++) this.uyP[p] = p1r[p];
    for (let p = 0; p < n3; p++) { p2r[p] = st[4][p]; p2i[p] = st[5][p]; }
    fft3(p2r, p2i, N, true);
    for (let p = 0; p < n3; p++) this.uzP[p] = p2r[p];
    for (let p = 0; p < n3; p++) { p3r[p] = st[6][p]; p3i[p] = st[7][p]; }
    fft3(p3r, p3i, N, true);
    for (let p = 0; p < n3; p++) this.tP[p] = p3r[p];

    const ux = this.uxP, uy = this.uyP, uz = this.uzP, T = this.tP;

    /* gradients */
    const g = this._g;
    this._gradPair(st[0], st[1], 'x', 'y', g[0], g[1]);   /* ux_x, ux_y */
    this._gradPair(st[0], st[1], 'z', 'x', g[2], g[3]);   /* ux_z, uy_x */
    this._gradPair(st[2], st[3], 'y', 'z', g[4], g[5]);   /* uy_y, uy_z */
    this._gradPair(st[4], st[5], 'x', 'y', g[6], g[7]);   /* uz_x, uz_y */
    this._gradPair(st[4], st[5], 'z', 'x', g[8], g[9]);   /* uz_z, T_x  */
    this._gradPair(st[6], st[7], 'y', 'z', g[10], g[11]); /* T_y, T_z   */

    /* nonlinear terms: buoyancy uses T − ⟨T⟩ (k=0 mode removed) */
    const nux = this._c, nuy = this._d, nuz = this._ga;
    const nth = this._nth;
    const Tmean = st[6][0];   /* the box mean of T lives in the k=0 mode */
    const n = n3;
    for (let p = 0; p < n; p++) {
      nux[p] = -(ux[p] * g[0][p] + uy[p] * g[1][p] + uz[p] * g[2][p]);
      nuy[p] = -(ux[p] * g[3][p] + uy[p] * g[4][p] + uz[p] * g[5][p]);
      nuz[p] = -(ux[p] * g[6][p] + uy[p] * g[7][p] + uz[p] * g[8][p]);
      nth[p] = -(ux[p] * g[9][p] + uy[p] * g[10][p] + uz[p] * g[11][p]);
    }

    const NxR = this._nxr, Nxi = this._nxi, NyR = this._nyr, Nyi = this._nyi;
    this._forwardPair(nux, nuy, NxR, Nxi, NyR, Nyi);
    const NzR = this._nzr, Nzi = this._nzi, NtR = this._ntr, Nti = this._nti;
    this._forwardPair(nuz, nth, NzR, Nzi, NtR, Nti);

    for (let z = 0; z < N; z++) {
      for (let y = 0; y < N; y++) {
        for (let x = 0; x < N; x++) {
          const p = x + N * y + n2 * z;
          const k2p = k2[p];
          const deal = this.dealias[p];
          let ax = NxR[p] - Pr * k2p * st[0][p];
          let ay = Nxi[p] - Pr * k2p * st[1][p];
          let by = NyR[p] - Pr * k2p * st[2][p];
          let byi = Nyi[p] - Pr * k2p * st[3][p];
          const Tb = st[6][p] - (p === 0 ? Tmean : 0) - Tmean * 0; /* T − ⟨T⟩ */
          const buoy = (p === 0) ? 0 : Ra * Pr * (st[6][p] - 0);
          let az = NzR[p] - Pr * k2p * st[4][p] + buoy;
          let azi = Nzi[p] - Pr * k2p * st[5][p] + (p === 0 ? 0 : Ra * Pr * st[7][p]);
          if (k2p > 1e-12) {
            const dotR = kx[x] * ax + ky[y] * by + kz[z] * az;
            const dotI = kx[x] * ay + ky[y] * byi + kz[z] * azi;
            const fR = dotR / k2p, fI = dotI / k2p;
            ax -= kx[x] * fR; by -= ky[y] * fR; az -= kz[z] * fR;
            ay -= kx[x] * fI; byi -= ky[y] * fI; azi -= kz[z] * fI;
          }
          kout[0][p] = deal ? 0 : ax;
          kout[1][p] = deal ? 0 : ay;
          kout[2][p] = deal ? 0 : by;
          kout[3][p] = deal ? 0 : byi;
          kout[4][p] = deal ? 0 : az;
          kout[5][p] = deal ? 0 : azi;
          kout[6][p] = deal ? 0 : NtR[p] - Pr * k2p * st[6][p];
          kout[7][p] = deal ? 0 : Nti[p] - Pr * k2p * st[7][p];
        }
      }
    }
    return kout;
  }

  step(dt) {
    const n3 = this.n3;
    const st = [this.uxr, this.uxi, this.uyr, this.uyi, this.uzr, this.uzi, this.tr, this.ti];
    this._rhs(st, this.k1);
    for (let p = 0; p < n3; p++) {
      for (let c = 0; c < 8; c++) this.s[c][p] = st[c][p] + dt * this.k1[c][p];
    }
    this._rhs(this.s, this.k2);
    for (let p = 0; p < n3; p++) {
      for (let c = 0; c < 8; c++) st[c][p] += 0.5 * dt * (this.k1[c][p] + this.k2[c][p]);
    }
    /* ⟨T⟩ is conserved — re-center it exactly (kills drift) */
    const Tm = this.tr[0];
    this.tr[0] = 0; this.ti[0] = 0;
    this._Tmean = Tm;
    this.t += dt;
    this._refreshPhysical();
    return dt;
  }

  advance(T, { maxSteps = 60, dtMax = 0.001 } = {}) {
    let steps = 0, left = T;
    while (left > 1e-9 && steps < maxSteps) {
      const dt = Math.min(dtMax, left);
      this.step(dt);
      left -= dt;
      steps++;
    }
    return steps;
  }

  _refreshPhysical() {
    const N = this.N, n3 = this.n3;
    const p0r = this._p0r, p0i = this._p0i, p1r = this._p1r, p1i = this._p1i;
    const p2r = this._p2r, p2i = this._p2i, p3r = this._p3r, p3i = this._p3i;
    for (let p = 0; p < n3; p++) { p0r[p] = this.uxr[p]; p0i[p] = this.uxi[p]; }
    fft3(p0r, p0i, N, true);
    for (let p = 0; p < n3; p++) { p1r[p] = this.uyr[p]; p1i[p] = this.uyi[p]; }
    fft3(p1r, p1i, N, true);
    for (let p = 0; p < n3; p++) { p2r[p] = this.uzr[p]; p2i[p] = this.uzi[p]; }
    fft3(p2r, p2i, N, true);
    for (let p = 0; p < n3; p++) { p3r[p] = this.tr[p]; p3i[p] = this.ti[p]; }
    fft3(p3r, p3i, N, true);
    for (let p = 0; p < n3; p++) {
      this.uxP[p] = p0r[p]; this.uyP[p] = p1r[p];
      this.uzP[p] = p2r[p]; this.tP[p] = p3r[p];
    }
  }

  /** Mixing fraction M(t) = 1 − S(t)/S(0): 0 → stratified, 1 → mixed. */
  mixing() {
    const S = this._stratification();
    return this._s0 > 0 ? 1 - S / this._s0 : 0;
  }

  diagnostics() {
    let wmax = 0, Trms = 0;
    for (let p = 0; p < this.n3; p++) {
      const w = Math.abs(this.uzP[p]);
      if (w > wmax) wmax = w;
      Trms += this.tP[p] * this.tP[p];
    }
    return { mixing: this.mixing(), wmax, Trms: Math.sqrt(Trms / this.n3), t: this.t };
  }

  _trilinear(F, x, y, z) {
    const N = this.N, n2 = this.N * this.N;
    const gx = (x / (2 * Math.PI)) * N - 0.5;
    const gy = (y / (2 * Math.PI)) * N - 0.5;
    const gz = z * N - 0.5;
    const fx0 = Math.floor(gx), fy0 = Math.floor(gy), fz0 = Math.floor(gz);
    const i0 = ((fx0 % N) + N) % N, j0 = ((fy0 % N) + N) % N, k0 = ((fz0 % N) + N) % N;
    const fx = gx - fx0, fy = gy - fy0, fz = gz - fz0;
    let v = 0;
    for (let dz = 0; dz <= 1; dz++) {
      const wz = dz ? fz : (1 - fz);
      for (let dy = 0; dy <= 1; dy++) {
        const wy = dy ? fy : (1 - fy);
        for (let dx = 0; dx <= 1; dx++) {
          const wx = dx ? fx : (1 - fx);
          v += wx * wy * wz * F[(i0 + dx) % N + N * ((j0 + dy) % N) + n2 * ((k0 + dz) % N)];
        }
      }
    }
    return v;
  }

  velAt(x, y, z, out3) {
    out3[0] = this._trilinear(this.uxP, x, y, z);
    out3[1] = this._trilinear(this.uyP, x, y, z);
    out3[2] = this._trilinear(this.uzP, x, y, z);
    return out3;
  }

  tempAt(x, y, z) {
    /* full temperature: the periodic ramp + fluctuation part + mean */
    return (this._Tmean || 0) + this._trilinear(this.tP, x, y, z);
  }
}
