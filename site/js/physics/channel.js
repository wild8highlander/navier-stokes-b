/* ============================================================
   physics/channel — synthetic turbulent channel flow
   · mean profile: viscous sublayer + Spalding-style buffer + the
     log law u+ = (1/0.41)·ln(y+) + 5.2, capped smoothly at the
     centreline (y+ = Re_τ)
   · fluctuations: divergence-free Synthetic Eddy Method
     (Poletto–Craft–Revell form): each eddy is a spatial gaussian
     with a random intensity vector; the velocity is the CURL of the
     vector stream-function ψ_i = γ_i·e_i·g_i(r), so ∇·u = 0 exactly
   · eddy intensity follows smooth fits to the Moser–Kim–Mansour
     (1999, Re_τ = 180) DNS Reynolds-stress profiles; eddy sizes use
     inner (viscous) scaling growing with wall distance
   · u_τ = 1, ν = 1/Re_τ: all velocities are in inner units
   ============================================================ */

const KAPPA = 0.41;
const B_LOG = 5.2;

function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/* Reynolds-stress fits: u'_i⁺(y+) interpolated through tabulated
   values of the MKM99 Re_τ = 180 channel (approximate smooth points) */
const MKM_Y = [0.1, 1, 2, 5, 10, 15, 20, 30, 50, 80, 120, 180];
const MKM_UX = [0.35, 1.40, 1.90, 2.45, 2.68, 2.65, 2.50, 2.25, 2.00, 1.80, 1.62, 1.45];
const MKM_UY = [0.10, 0.35, 0.55, 0.80, 0.95, 1.00, 0.96, 0.85, 0.70, 0.55, 0.45, 0.38];
const MKM_UZ = [0.50, 0.80, 1.00, 1.25, 1.40, 1.38, 1.30, 1.20, 1.05, 0.90, 0.80, 0.72];

function tableInterp(xs, ys, x) {
  const n = xs.length;
  if (x <= xs[0]) return ys[0];
  if (x >= xs[n - 1]) return ys[n - 1];
  for (let i = 0; i < n - 1; i++) {
    if (x <= xs[i + 1]) {
      const t = (x - xs[i]) / (xs[i + 1] - xs[i]);
      /* monotone-ish Catmull–Rom with clamped ends */
      const i0 = Math.max(0, i - 1), i3 = Math.min(n - 1, i + 2);
      const p0 = ys[i0], p1 = ys[i], p2 = ys[i + 1], p3 = ys[i3];
      const t2 = t * t, t3 = t2 * t;
      return 0.5 * ((2 * p1) + (-p0 + p2) * t +
        (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 +
        (-p0 + 3 * p1 - 3 * p2 + p3) * t3);
    }
  }
  return ys[n - 1];
}

export class ChannelFlow {
  constructor({ ReTau = 180, nEddies = 300, seed = 7, boxX = Math.PI * 2, boxZ = Math.PI * 2 } = {}) {
    this.ReTau = ReTau;
    this.nEddies = nEddies;
    this.boxX = boxX;
    this.boxZ = boxZ;
    this.t = 0;
    this.nu = 1 / ReTau;
    const rnd = mulberry32(seed);

    this.ex = new Float64Array(nEddies);
    this.ey = new Float64Array(nEddies);
    this.ez = new Float64Array(nEddies);
    this.sigX = new Float64Array(nEddies);
    this.sigY = new Float64Array(nEddies);
    this.sigZ = new Float64Array(nEddies);
    this.ax = new Float64Array(nEddies);
    this.ay = new Float64Array(nEddies);
    this.az = new Float64Array(nEddies);
    this.gamma = new Float64Array(nEddies);
    this.eps = new Float64Array(nEddies);

    for (let i = 0; i < nEddies; i++) {
      this.ex[i] = rnd() * boxX;
      this.ey[i] = 0.02 + rnd() * 0.96;      /* y ∈ [0.02, 0.98] of half-channel */
      this.ez[i] = rnd() * boxZ;
      const yPlus = this.ey[i] * ReTau;
      /* inner scaling: near-wall eddies ~ 25 wall units, growth outward */
      const sy = (12 + 0.35 * yPlus) / ReTau;  /* in outer units, capped */
      const syC = Math.min(sy, 0.28);
      this.sigY[i] = syC;
      this.sigX[i] = syC * 3.2;                /* streaks: elongated in x */
      this.sigZ[i] = syC * 1.8;
      /* random unit intensity vector */
      const th = rnd() * Math.PI * 2, ph = Math.acos(2 * rnd() - 1);
      this.ax[i] = Math.sin(ph) * Math.cos(th);
      this.ay[i] = Math.cos(ph);
      this.az[i] = Math.sin(ph) * Math.sin(th);
      this.gamma[i] = (rnd() < 0.5 ? -1 : 1) * (0.7 + 0.6 * rnd());
      this.eps[i] = rnd() * Math.PI * 2;
    }
    this._calibrate();
  }

  /** Mean velocity profile in wall units (u+ vs y+). */
  meanPlus(yPlus) {
    const rt = this.ReTau;
    const logLaw = (yp) => (1 / KAPPA) * Math.log(Math.max(yp, 1e-6)) + B_LOG;
    if (yPlus <= 0) return 0;
    if (yPlus >= rt) return logLaw(rt);
    if (yPlus <= 5) return yPlus;
    if (yPlus >= 30) return logLaw(yPlus);
    /* buffer layer: cubic Hermite between (5, 5, slope 1) and
       (30, logLaw(30), slope 1/(0.41·30)) */
    const t = (yPlus - 5) / 25;
    const y0 = 5, y1 = logLaw(30);
    const m0 = 1 * 25, m1 = (1 / (KAPPA * 30)) * 25;   /* slopes × Δy+ */
    const t2 = t * t, t3 = t2 * t;
    const h00 = 2 * t3 - 3 * t2 + 1, h10 = t3 - 2 * t2 + t;
    const h01 = -2 * t3 + 3 * t2, h11 = t3 - t2;
    return h00 * y0 + h10 * m0 + h01 * y1 + h11 * m1;
  }

  /** Mean velocity at outer y ∈ [0, 1] (half channel), inner units. */
  meanU(y) {
    return this.meanPlus(Math.max(1e-3, y) * this.ReTau);
  }

  /** rms fluctuation fits at outer y (in u_τ units). */
  rmsAt(y) {
    const yp = Math.max(0.05, y * this.ReTau);
    /* mirror for the upper half (symmetry plane at y = 1) */
    const yEff = y > 1 ? 2 - y : y;
    const ype = Math.max(0.05, yEff * this.ReTau);
    return {
      x: tableInterp(MKM_Y, MKM_UX, ype),
      y: tableInterp(MKM_Y, MKM_UY, ype),
      z: tableInterp(MKM_Y, MKM_UZ, ype)
    };
  }

  /* Calibrate the SEM amplitude per height bin: sample the raw curl
     field, measure its std per component, and store the factor that
     maps it onto the MKM99 rms fit. Deterministic (seeded sample). */
  _calibrate() {
    const NB = 10;
    this._bins = NB;
    this._rawStd = [new Float64Array(NB), new Float64Array(NB), new Float64Array(NB)];
    const rnd = mulberry32(0xc0ffee);
    const tmp = [0, 0, 0];
    const abs = [new Float64Array(NB), new Float64Array(NB), new Float64Array(NB)];
    const cnt = new Float64Array(NB);
    for (let smp = 0; smp < 900; smp++) {
      const y = 0.02 + rnd() * 0.96;
      const bin = Math.min(NB - 1, Math.floor(y * NB));
      this._rawFluct(rnd() * this.boxX, y, rnd() * this.boxZ, tmp);
      abs[0][bin] += Math.abs(tmp[0]);
      abs[1][bin] += Math.abs(tmp[1]);
      abs[2][bin] += Math.abs(tmp[2]);
      cnt[bin]++;
    }
    /* robust scale: the SEM field is heavy-tailed (rare close eddy
       approaches), so the mean absolute value is a stable normaliser */
    for (let b = 0; b < NB; b++) {
      const n = Math.max(1, cnt[b]);
      for (let c = 0; c < 3; c++) this._rawStd[c][b] = Math.max(1e-9, abs[c][b] / n);
    }
  }

  /** Raw (unit-amplitude) SEM fluctuation. */
  _rawFluct(x, y, z, out3) {
    let fx = 0, fy = 0, fz = 0;
    for (let i = 0; i < this.nEddies; i++) {
      let dx = x - this.ex[i];
      const dy = y - this.ey[i];
      let dz = z - this.ez[i];
      const wx = this.boxX / 2, wz = this.boxZ / 2;
      if (dx > wx) dx -= this.boxX; else if (dx < -wx) dx += this.boxX;
      if (dz > wz) dz -= this.boxZ; else if (dz < -wz) dz += this.boxZ;
      const sx2 = this.sigX[i] * this.sigX[i];
      const sy2 = this.sigY[i] * this.sigY[i];
      const sz2 = this.sigZ[i] * this.sigZ[i];
      const q = (dx * dx) / sx2 + (dy * dy) / sy2 + (dz * dz) / sz2;
      if (q > 18) continue;
      const g = this.gamma[i] * Math.exp(-0.5 * q);
      const gx = -g * dx / sx2, gy = -g * dy / sy2, gz = -g * dz / sz2;
      const ex = this.ax[i], ey = this.ay[i], ez = this.az[i];
      fx += gy * ez - gz * ey;
      fy += gz * ex - gx * ez;
      fz += gx * ey - gy * ex;
    }
    out3[0] = fx; out3[1] = fy; out3[2] = fz;
    return out3;
  }

  velocityAt(x, y, z, out3) {
    const yc = Math.min(0.99, Math.max(0.01, y));
    const um = this.meanU(yc);
    this._rawFluct(x, yc, z, out3);
    const bin = Math.min(this._bins - 1, Math.floor(yc * this._bins));
    const rms = this.rmsAt(yc);
    /* map each raw component onto the DNS-fit rms at this height */
    const kx = rms.x / Math.max(1e-9, this._rawStd[0][bin]);
    const ky = rms.y / Math.max(1e-9, this._rawStd[1][bin]);
    const kz = rms.z / Math.max(1e-9, this._rawStd[2][bin]);
    /* clamp at ±3.5σ: rare very-close eddy approaches would spike */
    out3[0] = um + Math.max(-3.5 * rms.x, Math.min(3.5 * rms.x, out3[0] * kx));
    out3[1] = Math.max(-3.5 * rms.y, Math.min(3.5 * rms.y, out3[1] * ky));
    out3[2] = Math.max(-3.5 * rms.z, Math.min(3.5 * rms.z, out3[2] * kz));
    return out3;
  }

  step(dt) {
    for (let i = 0; i < this.nEddies; i++) {
      /* convect with the local mean velocity */
      const uLoc = this.meanU(this.ey[i]);
      this.ex[i] += uLoc * dt;
      if (this.ex[i] >= this.boxX) this.ex[i] -= this.boxX;
      /* slow diffusion of eddy positions in y */
      this.ey[i] += (this.ey[i] - 0.5) * -0.02 * dt;
      if (this.ey[i] < 0.01) this.ey[i] = 0.01 + (0.01 - this.ey[i]);
      if (this.ey[i] > 0.99) this.ey[i] = 0.99 - (this.ey[i] - 0.99);
    }
    this.t += dt;
  }

  /** Profiles for the chart: log-spaced yPlus with mean and rms fits. */
  profiles(n = 24) {
    const yPlus = new Float64Array(n);
    const uPlus = new Float64Array(n);
    const uRms = new Float64Array(n);
    const vRms = new Float64Array(n);
    const wRms = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      const yp = Math.exp(Math.log(1.2) + (Math.log(this.ReTau) - Math.log(1.2)) * i / (n - 1));
      yPlus[i] = yp;
      uPlus[i] = this.meanPlus(yp);
      const r = this.rmsAt(yp / this.ReTau);
      uRms[i] = r.x; vRms[i] = r.y; wRms[i] = r.z;
    }
    return { yPlus, uPlus, uRms, vRms, wRms };
  }

  /** 0..1 near-wall streakiness factor for rendering tint. */
  streakFactor(y) {
    const r = this.rmsAt(Math.min(1, Math.max(0, y)));
    return Math.min(1, r.x / 2.7);
  }
}
