/* ============================================================
   physics/ocean — real sea-state machinery for the wave scenes
   · JONSWAP spectrum (Hasselmann 1973) with the Komen peak law:
       S(ω) = α g² ω⁻⁵ (ω₀/ω)⁴ exp(−1.25 (ω₀/ω)⁴) γ^Γ,
       Γ = exp(−(ω−ω₀)²/(2σ²ω₀²)), σ = 0.07 / 0.09,
       α = 0.076 (U₁₀²/(F g))^0.22,  ω₀ = 22 (g²/(U₁₀ F))^(1/3)
   · directional spreading D(θ) ∝ cos^(2s)(θ/2), deep-water
     dispersion ω² = g·k
   · a Gerstner (trochoidal) component set sampled from the spectrum:
     x = x₀ + Σ QᵢAᵢDₓ cos(φᵢ), y = Σ Aᵢ sin(φᵢ), steepness-capped
   · RippleSolver — linear capillary–gravity waves on an FFT height
     field: every mode oscillates at its EXACT frequency
       ω(k) = √(g·k + (σ/ρ)·k³)   (σ/ρ = 7.4·10⁻⁵ m³/s²)
     with viscous decay; cursor drops inject gaussian packets
   · ShallowWater1D — beach run-up: Saint-Venant equations solved
     with the Rusanov (local Lax–Friedrichs) flux and the Audusse
     hydrostatic reconstruction (well-balanced on the slope, wet/dry)
   ============================================================ */

import { fft2 } from './fft.js';

export const G = 9.81;
export const SURFACE_TENSION = 7.4e-5;   /* σ/ρ, m³/s² */

/* ---------------- JONSWAP + Gerstner ---------------- */

/**
 * JONSWAP sea-state parameters for a wind U10 blowing over a fetch F.
 * Komen peak-evolution law:  ω₀ = 22·(g²/(U₁₀·F))^(1/3),
 * equilibrium range α = 0.076·(U₁₀²/(F·g))^0.22.
 * @param {object} opts { U10 = 8 (m/s), fetchKm = 120 }
 * @returns {object} { U10, fetchKm, F, omegaP, alpha }
 */
export function jonswapParams({ U10 = 8, fetchKm = 120 } = {}) {
  const F = fetchKm * 1000;
  const omegaP = 22 * Math.pow(G * G / (U10 * F), 1 / 3);
  const alpha = 0.076 * Math.pow(U10 * U10 / (F * G), 0.22);
  return { U10, fetchKm, F, omegaP, alpha };
}

/**
 * The JONSWAP energy density S(ω) (m²·s) at angular frequency ω:
 *   S = α g² ω⁻⁵ (ω₀/ω)⁴ exp(−1.25 (ω₀/ω)⁴) · γ^Γ,
 *   Γ = exp(−(ω−ω₀)²/(2σ²ω₀²)),  σ = 0.07 (ω ≤ ω₀) / 0.09,  γ = 3.3.
 */
export function jonswapEnergy(w, p) {
  const r = p.omegaP / w;
  const sig = w <= p.omegaP ? 0.07 : 0.09;
  const Gamma = Math.exp(-Math.pow((w - p.omegaP) / (sig * p.omegaP), 2) / 2);
  return p.alpha * G * G / Math.pow(w, 5) * Math.pow(r, 4) *
    Math.exp(-1.25 * Math.pow(r, 4)) * Math.pow(3.3, Gamma);
}

/**
 * Numeric significant wave height and peak period of a JONSWAP sea:
 * Hs = 4·√m₀ with m₀ = ∫S dω (trapezoid, 240 bands around the peak).
 */
export function jonswapSeaState(p) {
  let m0 = 0;
  const nFreq = 240;
  const wlo = p.omegaP * 0.55, whi = p.omegaP * 5.0;
  const dw = (whi - wlo) / nFreq;
  for (let i = 0; i < nFreq; i++) {
    const w = wlo + (i + 0.5) * dw;
    m0 += jonswapEnergy(w, p) * dw;
  }
  return { Hs: 4 * Math.sqrt(m0), Tp: 2 * Math.PI / p.omegaP, m0 };
}

/**
 * Sample a directional JONSWAP sea and return Gerstner components.
 * @param {object} opts { U10 = 8 (m/s), fetchKm = 120, nComp = 24,
 *                        spread = 3, theta0 = 0, seed = 11 }
 * @returns {object} { comps: [{kx, kz, k, omega, A, Q, phase}],
 *                     Hs, Tp, Lp, alpha, omegaP }
 */
export function jonswapComponents({ U10 = 8, fetchKm = 120, nComp = 24, spread = 3, theta0 = 0, seed = 11 } = {}) {
  const p = jonswapParams({ U10, fetchKm });
  const omegaP = p.omegaP;
  const S = (w) => jonswapEnergy(w, p);
  const D = (th) => {
    const c = Math.cos(Math.max(-Math.PI / 2, Math.min(Math.PI / 2, th)));
    return Math.pow(Math.max(0, c), 2 * spread) * (spread + 1) / (2 * Math.PI);
  };
  /* numeric m0 for the significant height (the SAME jonswapEnergy
     as the spectrum instrument — one formula, one Hs everywhere) */
  const { Hs, m0 } = jonswapSeaState(p);
  const Lp = 2 * Math.PI * G / (omegaP * omegaP);

  let s = seed >>> 0;
  const rnd = () => {
    s |= 0; s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };

  const comps = [];
  const wmin = omegaP * 0.62, wmax = omegaP * 3.6;
  for (let i = 0; i < nComp; i++) {
    const w = wmin * Math.pow(wmax / wmin, i / (nComp - 1)) *
      (1 + 0.06 * (rnd() - 0.5));
    const dth = 2.4;                       /* directional window (rad) */
    /* the log-spaced band width around ωᵢ */
    const dw = w * Math.log(wmax / wmin) / (nComp - 1);
    const dS = S(w) * dw;
    const theta = theta0 + (rnd() - 0.5) * dth;
    const k = w * w / G;
    /* amplitude from the band energy density: E = ½·a² (ρg = 1) */
    const a = Math.sqrt(2 * Math.max(0, dS * D(theta - theta0) * dth / Math.PI));
    comps.push({
      kx: k * Math.sin(theta),
      kz: -k * Math.cos(theta),
      k,
      omega: w,
      A: a,
      Q: 0,                                 /* filled below */
      phase: rnd() * Math.PI * 2
    });
  }
  /* Gerstner steepness: Qᵢ·kᵢ·aᵢ·n ≤ 1 to avoid looping crests */
  const n = comps.length;
  comps.forEach(c => { c.Q = 0.35 / (c.k * c.A * n); });
  return { comps, Hs, Tp: 2 * Math.PI / omegaP, Lp, alpha: p.alpha, omegaP, m0 };
}

/** Surface height of the Gerstner set at (x, z), time t. */
export function gerstnerHeight(comps, x, z, t) {
  let h = 0;
  for (const c of comps) {
    const ph = c.kx * x + c.kz * z - c.omega * t + c.phase;
    h += c.A * Math.sin(ph);
  }
  return h;
}

/* ---------------- capillary–gravity ripple field ---------------- */

/**
 * Linear waves on an FFT height field: each mode evolves with its exact
 * dispersion ω(k) = √(g k + (σ/ρ) k³) and viscous damping exp(−damp·t).
 * The domain is a square patch of `size` meters with N² cells.
 */
export class RippleSolver {
  constructor({ N = 128, size = 8, damp = 0.35 } = {}) {
    this.N = N;
    this.size = size;
    this.h = size / N;
    this.damp = damp;
    this.hre = new Float64Array(N * N);
    this.him = new Float64Array(N * N);
    this.vre = new Float64Array(N * N);   /* mode velocity ∂t h */
    this.vim = new Float64Array(N * N);
    this.omega = new Float64Array(N * N);
    const half = N / 2;
    for (let j = 0; j < N; j++) {
      for (let i = 0; i < N; i++) {
        const ni = i <= half ? i : i - N;
        const nj = j <= half ? j : j - N;
        const kx = 2 * Math.PI * ni / size;
        const kz = 2 * Math.PI * nj / size;
        const k = Math.sqrt(kx * kx + kz * kz);
        this.omega[j * N + i] = Math.sqrt(G * k + SURFACE_TENSION * k * k * k);
      }
    }
    this.t = 0;
    this.height = null;
  }

  /** A drop: gaussian packet of amplitude `amp` and radius `r` metres. */
  addDrop(x, z, r, amp) {
    const N = this.N, h = this.h;
    const i0 = Math.floor((x / this.size + 0.5) * N);
    const j0 = Math.floor((z / this.size + 0.5) * N);
    const ri = Math.max(1, Math.round(r / h));
    for (let j = -ri; j <= ri; j++) {
      for (let i = -ri; i <= ri; i++) {
        const ii = (i0 + i + N) % N, jj = (j0 + j + N) % N;
        const d2 = (i * i + j * j) * h * h / (r * r);
        const w = Math.exp(-d2 * 3);
        this.hre[jj * N + ii] += amp * w;
      }
    }
    this._toSpectral();
  }

  _toSpectral() {
    const N = this.N;
    const re = Float64Array.from(this.hre);
    const im = new Float64Array(N * N);
    fft2(re, im, N, false);
    this.hre = re; this.him = im;
  }

  /** Advance by dt (mode-exact rotation, no stiffness). */
  step(dt) {
    const N = this.N, n2 = N * N;
    const c = this.omega;
    const decay = Math.exp(-this.damp * dt);
    for (let p = 0; p < n2; p++) {
      const om = c[p];
      const hr = this.hre[p], hi = this.him[p];
      const vr = this.vre[p], vi = this.vim[p];
      if (om < 1e-9) continue;   /* the box mean carries no waves */
      const w = om * dt;
      const cw = Math.cos(w), sw = Math.sin(w);
      /* harmonic oscillator per mode, exact rotation:
         h(t+dt) = h cos ωdt + (v/ω) sin ωdt
         v(t+dt) = v cos ωdt − h ω sin ωdt */
      const hnr = hr * cw + vr / om * sw;
      const hni = hi * cw + vi / om * sw;
      const vnr = vr * cw - hr * om * sw;
      const vni = vi * cw - hi * om * sw;
      this.hre[p] = hnr * decay; this.him[p] = hni * decay;
      this.vre[p] = vnr * decay; this.vim[p] = vni * decay;
    }
    this.t += dt;
    const re = Float64Array.from(this.hre), im = Float64Array.from(this.him);
    fft2(re, im, N, true);
    this.height = re;
    return this.height;
  }

  /** Height at fractional coords (u, v ∈ [0,1)). */
  at(u, v) {
    if (!this.height) return 0;
    const N = this.N;
    const i = ((Math.floor(u * N) % N) + N) % N;
    const j = ((Math.floor(v * N) % N) + N) % N;
    return this.height[j * N + i];
  }
}

/* ---------------- shallow water run-up ---------------- */

/**
 * 1D Saint-Venant on a plane beach: bed zb(x) = slope·max(0, x − xs).
 * Rusanov flux + the Audusse hydrostatic reconstruction (well-balanced,
 * wet/dry fronts).  The wave group arrives from the deep end, x = 0.
 */
export class ShallowWater1D {
  constructor({ N = 192, length = 14, slope = 0.06, g = G } = {}) {
    this.N = N;
    this.length = length;
    this.dx = length / N;
    this.slope = slope;
    this.g = g;
    this.h = new Float64Array(N);
    this.q = new Float64Array(N);
    this.zb = new Float64Array(N);
    this.depth0 = 0.6;
    for (let i = 0; i < N; i++) {
      const x = (i + 0.5) * this.dx;
      this.zb[i] = slope * Math.max(0, x - length * 0.45);
      /* a still pool of depth0 ahead of the beach (wave-tank setup) */
      this.h[i] = Math.max(0, this.depth0 - this.zb[i]);
    }
    this.t = 0;
    this.maxRunup = 0;
    this.wavePeriod = 4.0;
    this.waveAmp = 0.55;
    this.frontIdx = 0;
  }

  reset() {
    for (let i = 0; i < this.N; i++) {
      this.h[i] = Math.max(0, this.depth0 - this.zb[i]);
    }
    this.q.fill(0);
    this.t = 0;
    this.maxRunup = 0;
  }

  /** Incoming wave group at the deep boundary. */
  _inflow() {
    const env = Math.min(1, this.t / (2 * this.wavePeriod));
    const eta = this.waveAmp * env * Math.sin(2 * Math.PI * this.t / this.wavePeriod);
    const depth = Math.max(0.05, eta + 0.6);
    return { h: depth, q: eta * Math.sqrt(this.g * depth) };
  }

  step(dt) {
    const N = this.N, g = this.g, dx = this.dx;
    /* interface fluxes (Rusanov) with hydrostatic reconstruction
       (Audusse 2004): left/right corrected momentum fluxes per interface */
    const FLm = new Float64Array(N + 1), FLg = new Float64Array(N + 1);
    const FRm = new Float64Array(N + 1), FRg = new Float64Array(N + 1);
    const flux = (hL, qL, hR, qR) => {
      const uL = hL > 1e-6 ? qL / hL : 0;
      const uR = hR > 1e-6 ? qR / hR : 0;
      const s = Math.max(Math.abs(uL) + Math.sqrt(g * hL),
                         Math.abs(uR) + Math.sqrt(g * hR));
      return [0.5 * (qL + qR) - 0.5 * s * (hR - hL),
              0.5 * (qL * uL + 0.5 * g * hL * hL +
                     qR * uR + 0.5 * g * hR * hR) - 0.5 * s * (qR - qL)];
    };
    for (let i = 0; i < N - 1; i++) {
      const zbL = this.zb[i], zbR = this.zb[i + 1];
      const zmax = Math.max(zbL, zbR);
      const hLs = Math.max(0, this.h[i] + zbL - zmax);
      const hRs = Math.max(0, this.h[i + 1] + zbR - zmax);
      const qLs = this.h[i] > 1e-6 ? this.q[i] * hLs / this.h[i] : 0;
      const qRs = this.h[i + 1] > 1e-6 ? this.q[i + 1] * hRs / this.h[i + 1] : 0;
      const [fm, fg] = flux(hLs, qLs, hRs, qRs);
      FLm[i + 1] = fm;
      FLg[i + 1] = fg + 0.5 * g * (hLs * hLs - this.h[i] * this.h[i]);
      FRm[i + 1] = fm;
      FRg[i + 1] = fg + 0.5 * g * (hRs * hRs - this.h[i + 1] * this.h[i + 1]);
    }
    /* left boundary: the incoming wave group; right: dry ghost */
    const infl = this._inflow();
    FLm[0] = infl.q;
    FLg[0] = infl.q * infl.q / infl.h + 0.5 * g * infl.h * infl.h;
    FRm[0] = FLm[0]; FRg[0] = FLg[0];
    const hLast = this.h[N - 1], qLast = this.q[N - 1];
    const [fRm, fRg] = flux(hLast, qLast, 0, 0);
    FLm[N] = fRm; FLg[N] = fRg + 0.5 * g * (0 - hLast * hLast);
    FRm[N] = fRm; FRg[N] = fRg;

    const hr = new Float64Array(N);
    const qr = new Float64Array(N);
    for (let i = 0; i < N; i++) {
      const fR = i === N - 1 ? FLm[N] : FRm[i + 1];
      const gR = i === N - 1 ? FLg[N] : FRg[i + 1];
      hr[i] = this.h[i] + dt / dx * (FLm[i] - fR);
      qr[i] = this.q[i] + dt / dx * (FLg[i] - gR);
      if (hr[i] < 0) { hr[i] = 0; qr[i] = 0; }
    }
    this.h = hr; this.q = qr;
    this.t += dt;
    /* front position: last wet cell */
    let front = 0;
    for (let i = N - 1; i >= 0; i--) {
      if (this.h[i] > 2e-3) { front = i; break; }
    }
    this.frontIdx = front;
    const xFront = (front + 0.5) * dx;
    const runup = this.h[front] + this.zb[front];
    if (runup > this.maxRunup) this.maxRunup = runup;
    return { frontX: xFront, runup };
  }
}
