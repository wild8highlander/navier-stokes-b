/**
 * dns.ts - the in-browser pseudo-spectral DNS of the master track.
 *
 * Port of research_b_bridge/code/p4_dns_les.py:
 *   * forced 3D DNS on a periodic box, 2/3-rule dealiasing, RK2 (Heun),
 *   * white-in-time solenoidal forcing restricted to |k| <= f_cut,
 *   * the 3/2 rule for the non-linear term (1.5N padded grid),
 *   * the Leray projection that keeps the field divergence-free in time,
 *   * stationary diagnostics: eps, u', Taylor microscale, Re_lambda,
 *   * the kinetic-energy spectrum and the Kolmogorov-constant fit,
 *   * the a priori Smagorinsky test C_s^2 = -<L_ij Sbar_ij>/(Delta^2<|Sbar|^3>),
 *   * the dynamic Germano-Lilly procedure with a 2Delta test filter.
 *
 * The grid sizes offered in the browser (16, 24, 32, 48) are powers of two
 * times three so that the mixed-radix FFT of core/fft.ts can run them.
 */

import { fft3, irfftn3, rfftn3 } from "./fft";
import { Rng } from "./rng";

export interface DnsParams {
  n: number;
  nu: number;
  dt: number;
  steps: number;
  statSkip: number;
  sampleEvery: number;
  fcut: number;
  pInject: number;
  seed: number;
}

export const DNS_DEFAULTS: DnsParams = {
  n: 24,
  nu: 0.0035,
  dt: 0.004,
  steps: 240,
  statSkip: 60,
  sampleEvery: 4,
  fcut: 2.5,
  pInject: 0.1,
  seed: 424242,
};

/** A compact volumetric payload for the 3D viewer. */
export interface FieldVolume {
  size: number;
  /** R: vorticity magnitude, G: strain magnitude, B: Q-criterion, A: speed */
  data: Uint8Array;
}

/** The q-quantile of a non-negative field, from a 256-bin histogram. */
function percentile(field: Float64Array, max: number, q: number): number {
  if (!(max > 0)) return 1;
  const bins = new Int32Array(256);
  for (let i = 0; i < field.length; i++) {
    const b = Math.min(255, Math.max(0, Math.floor((field[i] / max) * 255)));
    bins[b]++;
  }
  const target = q * field.length;
  let seen = 0;
  for (let b = 0; b < 256; b++) {
    seen += bins[b];
    if (seen >= target) return ((b + 1) / 256) * max;
  }
  return max;
}

export interface DnsDiagnostics {
  energy: number;
  eps: number;
  uRms: number;
  lambda: number;
  reLambda: number;
  step: number;
  time: number;
}

export class DNS {
  readonly n: number;
  readonly npad: number;
  readonly crit: number;
  readonly nz: number;
  readonly npnz: number;
  readonly nu: number;
  readonly dt: number;
  readonly params: DnsParams;
  private readonly rng: Rng;

  /** velocity spectrum, half layout: 3 * n * n * nz */
  readonly ure: Float64Array;
  readonly uim: Float64Array;

  /** padded scratch */
  private readonly pre: Float64Array;
  private readonly pim: Float64Array;
  private readonly pphys: Float64Array;
  private readonly up: Float64Array[];
  private readonly grad: Float64Array[];
  private readonly nlPhys: Float64Array;

  /** wave numbers of the N-grid (numpy fftfreq with d = 1/n) */
  readonly kx: Float64Array;
  readonly ky: Float64Array;
  readonly kz: Float64Array;
  readonly kmag: Float64Array;
  private readonly mask: Uint8Array;

  /** accumulators */
  private eAccum: Float64Array;
  private eCount = 0;
  private epsSamples: number[] = [];
  private upSamples: number[] = [];

  constructor(params: DnsParams) {
    this.params = params;
    const n = params.n;
    this.n = n;
    this.npad = Math.round((3 * n) / 2);
    this.crit = Math.floor(n / 3);
    this.nz = (n >> 1) + 1;
    this.npnz = (this.npad >> 1) + 1;
    this.nu = params.nu;
    this.dt = params.dt;
    this.rng = new Rng(params.seed);

    const size = 3 * n * n * this.nz;
    this.ure = new Float64Array(size);
    this.uim = new Float64Array(size);

    this.pre = new Float64Array(3 * this.npad * this.npad * this.npnz);
    this.pim = new Float64Array(3 * this.npad * this.npad * this.npnz);
    const pvol = this.npad * this.npad * this.npad;
    this.pphys = new Float64Array(pvol);
    this.up = [
      new Float64Array(pvol),
      new Float64Array(pvol),
      new Float64Array(pvol),
    ];
    this.grad = [];
    for (let i = 0; i < 9; i++) this.grad.push(new Float64Array(pvol));
    this.nlPhys = new Float64Array(3 * pvol);

    this.kx = new Float64Array(n);
    this.ky = new Float64Array(n);
    this.kz = new Float64Array(this.nz);
    for (let i = 0; i < n; i++) this.kx[i] = i < n / 2 ? i : i - n;
    for (let j = 0; j < n; j++) this.ky[j] = j < n / 2 ? j : j - n;
    for (let k = 0; k < this.nz; k++) this.kz[k] = k;
    this.kmag = new Float64Array(n * n * this.nz);
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < n; j++) {
        for (let k = 0; k < this.nz; k++) {
          const x = this.kx[i];
          const y = this.ky[j];
          const z = this.kz[k];
          this.kmag[(i * n + j) * this.nz + k] = Math.sqrt(x * x + y * y + z * z);
        }
      }
    }
    this.mask = new Uint8Array(n * n * this.nz);
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < n; j++) {
        for (let k = 0; k < this.nz; k++) {
          const ok =
            Math.abs(this.kx[i]) <= this.crit &&
            Math.abs(this.ky[j]) <= this.crit &&
            this.kz[k] <= this.crit;
          this.mask[(i * n + j) * this.nz + k] = ok ? 1 : 0;
        }
      }
    }
    this.eAccum = new Float64Array(this.nz);
    this.initField();
  }

  /** Random solenoidal initial condition with a k^(-5/6) amplitude law. */
  private initField(): void {
    const { n } = this;
    const size = n * n * this.nz;
    for (let c = 0; c < 3; c++) {
      for (let i = 0; i < n; i++) {
        for (let j = 0; j < n; j++) {
          for (let k = 0; k < this.nz; k++) {
            const idx = (i * n + j) * this.nz + k;
            const amp = 1 / (1 + this.kmag[idx]) ** (5 / 6);
            this.ure[c * size + idx] = this.rng.normal() * amp;
            this.uim[c * size + idx] = this.rng.normal() * amp;
          }
        }
      }
    }
    // remove the mean mode, apply the dealiasing mask and project to a
    // solenoidal field (the pinned protocol does all three)
    for (let c = 0; c < 3; c++) {
      for (let idx = 0; idx < size; idx++) {
        if (!this.mask[idx]) {
          this.ure[c * size + idx] = 0;
          this.uim[c * size + idx] = 0;
        }
      }
      this.ure[c * size] = 0;
      this.uim[c * size] = 0;
    }
    this.projectSolenoidal();
    // normalise to unit physical energy
    let e = 0;
    for (let c = 0; c < 3; c++) {
      for (let idx = 0; idx < size; idx++) {
        e += this.ure[c * size + idx] ** 2 + this.uim[c * size + idx] ** 2;
      }
    }
    const scale = Math.sqrt(n ** 6 / (2 * Math.max(e, 1e-300)));
    for (let c = 0; c < 3; c++) {
      for (let idx = 0; idx < size; idx++) {
        this.ure[c * size + idx] *= scale;
        this.uim[c * size + idx] *= scale;
      }
    }
  }

  /** The Leray projection of the current spectrum (k.U = 0 at every mode). */
  private projectSolenoidal(): void {
    const { n } = this;
    const size = n * n * this.nz;
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < n; j++) {
        for (let k = 0; k < this.nz; k++) {
          const idx = (i * n + j) * this.nz + k;
          const kx = this.kx[i];
          const ky = this.ky[j];
          const kz = this.kz[k];
          const k2 = kx * kx + ky * ky + kz * kz || 1;
          const dotR =
            kx * this.ure[idx] +
            ky * this.ure[size + idx] +
            kz * this.ure[2 * size + idx];
          const dotI =
            kx * this.uim[idx] +
            ky * this.uim[size + idx] +
            kz * this.uim[2 * size + idx];
          const pr = (kx * dotR) / k2;
          const pi = (kx * dotI) / k2;
          this.ure[idx] -= pr;
          this.uim[idx] -= pi;
          const qr = (ky * dotR) / k2;
          const qi = (ky * dotI) / k2;
          this.ure[size + idx] -= qr;
          this.uim[size + idx] -= qi;
          const rr = (kz * dotR) / k2;
          const ri = (kz * dotI) / k2;
          this.ure[2 * size + idx] -= rr;
          this.uim[2 * size + idx] -= ri;
        }
      }
    }
  }

  /** White-in-time solenoidal forcing with physical power pInject. */
  private forcing(): { re: Float64Array; im: Float64Array } {
    const { n } = this;
    const size = n * n * this.nz;
    const re = new Float64Array(3 * size);
    const im = new Float64Array(3 * size);
    let nmodes = 0;
    for (let idx = 0; idx < size; idx++) {
      if (this.kmag[idx] <= this.params.fcut && this.kmag[idx] > 0.5 && this.mask[idx]) {
        nmodes++;
      }
    }
    nmodes *= 3;
    const amp = Math.sqrt((this.params.pInject * n ** 6) / (2 * nmodes)) / Math.SQRT2;
    for (let c = 0; c < 3; c++) {
      for (let idx = 0; idx < size; idx++) {
        if (this.kmag[idx] <= this.params.fcut && this.kmag[idx] > 0.5 && this.mask[idx]) {
          re[c * size + idx] = this.rng.normal() * amp;
          im[c * size + idx] = this.rng.normal() * amp;
        }
      }
    }
    // project the forcing to a solenoidal field
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < n; j++) {
        for (let k = 0; k < this.nz; k++) {
          const idx = (i * n + j) * this.nz + k;
          const kx = this.kx[i];
          const ky = this.ky[j];
          const kz = this.kz[k];
          const k2 = kx * kx + ky * ky + kz * kz || 1;
          const dotR =
            kx * re[idx] + ky * re[size + idx] + kz * re[2 * size + idx];
          const dotI =
            kx * im[idx] + ky * im[size + idx] + kz * im[2 * size + idx];
          const pr = (kx * dotR) / k2;
          const pi = (kx * dotI) / k2;
          re[idx] -= pr;
          im[idx] -= pi;
          const qr = (ky * dotR) / k2;
          const qi = (ky * dotI) / k2;
          re[size + idx] -= qr;
          im[size + idx] -= qi;
          const rr = (kz * dotR) / k2;
          const ri = (kz * dotI) / k2;
          re[2 * size + idx] -= rr;
          im[2 * size + idx] -= ri;
        }
      }
    }
    return { re, im };
  }

  /**
   * The dealiased non-linear term -u.grad(u) through the 3/2 rule:
   * the field is truncated to |k| <= N/3, evaluated on the 1.5N grid and
   * transformed back, then projected to a solenoidal field.
   */
  private nonlinear(): { re: Float64Array; im: Float64Array } {
    const { n, npad, crit, npnz } = this;
    const size = n * n * this.nz;
    const psize = npad * npad * npnz;
    const pvol = npad * npad * npad;

    // 1. truncated spectrum on the padded grid
    this.pre.fill(0);
    this.pim.fill(0);
    for (let c = 0; c < 3; c++) {
      for (let i = 0; i < crit; i++) {
        for (let j = 0; j < crit; j++) {
          for (let k = 0; k <= crit; k++) {
            const src = (i * n + j) * this.nz + k;
            const dst = (c * npad * npad + i * npad + j) * npnz + k;
            this.pre[dst] = this.ure[c * size + src];
            this.pim[dst] = this.uim[c * size + src];
          }
        }
      }
    }
    // 2. physical velocity on the padded grid
    for (let c = 0; c < 3; c++) {
      const off = c * npad * npad * npnz;
      const h = { re: this.pre.subarray(off, off + psize), im: this.pim.subarray(off, off + psize) };
      const phys = irfftn3(h.re, h.im, npad, npad, npad, this.pphys);
      this.up[c].set(phys);
    }
    // 3. gradients of the padded field (spectral, exact for the truncated band)
    for (let a = 0; a < 3; a++) {
      for (let b = 0; b < 3; b++) {
        this.pre.fill(0);
        this.pim.fill(0);
        // explicit loop over the truncated cube (clear and fast enough)
        for (let i = 0; i < crit; i++) {
          for (let j = 0; j < crit; j++) {
            for (let k = 0; k <= crit; k++) {
              const src = (i * n + j) * this.nz + k;
              const kv = a === 0 ? this.kx[i] : a === 1 ? this.ky[j] : this.kz[k];
              const dst = (i * npad + j) * npnz + k;
              // multiply by i * kv
              this.pre[dst] = -kv * this.uim[b * size + src];
              this.pim[dst] = kv * this.ure[b * size + src];
            }
          }
        }
        const h = { re: this.pre.subarray(0, psize), im: this.pim.subarray(0, psize) };
        const phys = irfftn3(h.re, h.im, npad, npad, npad, this.pphys);
        this.grad[a * 3 + b].set(phys);
      }
    }
    // 4. products on the padded grid
    this.nlPhys.fill(0);
    for (let b = 0; b < 3; b++) {
      for (let a = 0; a < 3; a++) {
        const ua = this.up[a];
        const gb = this.grad[a * 3 + b];
        for (let idx = 0; idx < pvol; idx++) {
          this.nlPhys[b * pvol + idx] -= ua[idx] * gb[idx];
        }
      }
    }
    // 5. back to the spectrum on the N-grid
    const outRe = new Float64Array(3 * size);
    const outIm = new Float64Array(3 * size);
    for (let c = 0; c < 3; c++) {
      const field = this.nlPhys.subarray(c * pvol, (c + 1) * pvol);
      const h = rfftn3(field, npad, npad, npad);
      for (let i = 0; i < crit; i++) {
        for (let j = 0; j < crit; j++) {
          for (let k = 0; k <= crit; k++) {
            const src = (i * npad + j) * (npad >> 1) + k;
            const dst = (i * n + j) * this.nz + k;
            outRe[c * size + dst] = h.re[src];
            outIm[c * size + dst] = h.im[src];
          }
        }
      }
    }
    // 6. Leray projection of the truncated result
    for (let i = 0; i < n; i++) {
      for (let j = 0; j < n; j++) {
        for (let k = 0; k < this.nz; k++) {
          const idx = (i * n + j) * this.nz + k;
          const kx = this.kx[i];
          const ky = this.ky[j];
          const kz = this.kz[k];
          const k2 = kx * kx + ky * ky + kz * kz || 1;
          const dotR =
            kx * outRe[idx] + ky * outRe[size + idx] + kz * outRe[2 * size + idx];
          const dotI =
            kx * outIm[idx] + ky * outIm[size + idx] + kz * outIm[2 * size + idx];
          outRe[idx] -= (kx * dotR) / k2;
          outIm[idx] -= (kx * dotI) / k2;
          outRe[size + idx] -= (ky * dotR) / k2;
          outIm[size + idx] -= (ky * dotI) / k2;
          outRe[2 * size + idx] -= (kz * dotR) / k2;
          outIm[2 * size + idx] -= (kz * dotI) / k2;
        }
      }
    }
    return { re: outRe, im: outIm };
  }

  /** One Heun step of the solver. */
  step(): void {
    const size = this.n * this.n * this.nz;
    const nl1 = this.nonlinear();
    const f = this.forcing();
    const k1re = new Float64Array(3 * size);
    const k1im = new Float64Array(3 * size);
    for (let c = 0; c < 3; c++) {
      for (let idx = 0; idx < size; idx++) {
        const visc = -this.nu * this.k2At(idx) * this.ure[c * size + idx];
        const visci = -this.nu * this.k2At(idx) * this.uim[c * size + idx];
        k1re[c * size + idx] = nl1.re[c * size + idx] + visc + f.re[c * size + idx];
        k1im[c * size + idx] = nl1.im[c * size + idx] + visci + f.im[c * size + idx];
      }
    }
    // predictor
    const pre = new Float64Array(3 * size);
    const pim = new Float64Array(3 * size);
    for (let idx = 0; idx < size; idx++) {
      pre[idx] = this.ure[idx] + this.dt * k1re[idx];
      pim[idx] = this.uim[idx] + this.dt * k1im[idx];
    }
    const savedRe = Float64Array.from(this.ure);
    const savedIm = Float64Array.from(this.uim);
    this.ure.set(pre);
    this.uim.set(pim);
    const nl2 = this.nonlinear();
    const f2 = this.forcing();
    for (let c = 0; c < 3; c++) {
      for (let idx = 0; idx < size; idx++) {
        const visc = -this.nu * this.k2At(idx) * this.ure[c * size + idx];
        const visci = -this.nu * this.k2At(idx) * this.uim[c * size + idx];
        const k2re = nl2.re[c * size + idx] + visc + f2.re[c * size + idx];
        const k2im = nl2.im[c * size + idx] + visci + f2.im[c * size + idx];
        this.ure[c * size + idx] =
          savedRe[c * size + idx] + 0.5 * this.dt * (k1re[c * size + idx] + k2re);
        this.uim[c * size + idx] =
          savedIm[c * size + idx] + 0.5 * this.dt * (k1im[c * size + idx] + k2im);
      }
    }
    // keep only the dealiased modes and remove the mean mode
    for (let c = 0; c < 3; c++) {
      for (let idx = 0; idx < size; idx++) {
        if (!this.mask[idx]) {
          this.ure[c * size + idx] = 0;
          this.uim[c * size + idx] = 0;
        }
      }
      this.ure[c * size] = 0;
      this.uim[c * size] = 0;
    }
  }

  private k2At(idx: number): number {
    const n = this.n;
    const k = idx % this.nz;
    const j = Math.floor(idx / this.nz) % n;
    const i = Math.floor(idx / (this.nz * n));
    const x = this.kx[i];
    const y = this.ky[j];
    const z = this.kz[k];
    return x * x + y * y + z * z;
  }

  /** Kinetic-energy spectrum E(k) of the current field. */
  spectrum(): Float64Array {
    const { n } = this;
    const size = n * n * this.nz;
    const e = new Float64Array(this.nz);
    const shell = new Int32Array(size);
    for (let idx = 0; idx < size; idx++) {
      shell[idx] = Math.round(this.kmag[idx]);
    }
    for (let c = 0; c < 3; c++) {
      for (let idx = 0; idx < size; idx++) {
        const s = shell[idx];
        if (s > 0 && s < this.nz) {
          e[s] += this.ure[c * size + idx] ** 2 + this.uim[c * size + idx] ** 2;
        }
      }
    }
    for (let s = 1; s < this.nz; s++) e[s] = (2 * e[s]) / n ** 6;
    return e;
  }

  /** The dissipation rate eps = nu <|omega|^2>. */
  dissipation(): number {
    const size = this.n * this.n * this.nz;
    let total = 0;
    for (let c = 0; c < 3; c++) {
      for (let idx = 0; idx < size; idx++) {
        total +=
          this.k2At(idx) * (this.ure[c * size + idx] ** 2 + this.uim[c * size + idx] ** 2);
      }
    }
    return (this.nu * 2 * total) / this.n ** 6;
  }

  /** Physical energy of the field. */
  energy(): number {
    const size = this.n * this.n * this.nz;
    let e = 0;
    for (let c = 0; c < 3; c++) {
      for (let idx = 0; idx < size; idx++) {
        e += this.ure[c * size + idx] ** 2 + this.uim[c * size + idx] ** 2;
      }
    }
    return (2 * e) / this.n ** 6;
  }

  /** Diagnostics of the current state. */
  diagnostics(step: number): DnsDiagnostics {
    const eps = this.dissipation();
    const e = this.spectrum();
    let up2 = 0;
    for (let k = 1; k < e.length; k++) up2 += 2 * e[k];
    const upr = Math.sqrt(up2);
    const lambda = Math.sqrt((15 * this.nu * upr ** 2) / Math.max(eps, 1e-300));
    return {
      energy: this.energy(),
      eps,
      uRms: upr,
      lambda,
      reLambda: (upr * lambda) / this.nu,
      step,
      time: step * this.dt,
    };
  }

  /** Accumulate the spectrum over the stationary window. */
  accumulateSpectrum(): void {
    const e = this.spectrum();
    for (let k = 0; k < e.length; k++) this.eAccum[k] += e[k];
    this.eCount++;
  }

  /** The averaged spectrum of the stationary window. */
  meanSpectrum(): Float64Array {
    const out = new Float64Array(this.eAccum.length);
    for (let k = 0; k < out.length; k++) out[k] = this.eAccum[k] / Math.max(this.eCount, 1);
    return out;
  }

  /** Physical velocity field of the current state (3 * n^3). */
  physical(): Float64Array {
    const { n } = this;
    const size = n * n * this.nz;
    const out = new Float64Array(3 * n * n * n);
    const full = new Float64Array(3 * n * n * n);
    const fim = new Float64Array(3 * n * n * n);
    const nz = this.nz;
    for (let c = 0; c < 3; c++) {
      for (let i = 0; i < n; i++) {
        for (let j = 0; j < n; j++) {
          for (let k = 0; k < nz; k++) {
            const src = (i * n + j) * nz + k;
            const dst = (c * n * n + i * n + j) * n + k;
            full[dst] = this.ure[c * size + src];
            fim[dst] = this.uim[c * size + src];
          }
          for (let k = nz; k < n; k++) {
            const kk = n - k;
            const mi = (n - i) % n;
            const mj = (n - j) % n;
            const src = (mi * n + mj) * nz + kk;
            const dst = (c * n * n + i * n + j) * n + k;
            full[dst] = this.ure[c * size + src];
            fim[dst] = -this.uim[c * size + src];
          }
        }
      }
    }
    fft3(full, fim, n, n, n, +1);
    const scale = 1 / (n * n * n);
    for (let idx = 0; idx < out.length; idx++) out[idx] = full[idx] * scale;
    return out;
  }

  /**
   * A compact volumetric payload for the 3D viewer: vorticity magnitude,
   * strain magnitude, the Q-criterion and the speed, normalised to [0, 1].
   */
  volume(target: number): FieldVolume {
    const { n } = this;
    const u = this.physical();
    const n1 = n * n;
    const w = new Float64Array(n1 * n);
    const s = new Float64Array(n1 * n);
    const q = new Float64Array(n1 * n);
    const speed = new Float64Array(n1 * n);
    const kx = new Float64Array(n);
    const ky = new Float64Array(n);
    const kz = new Float64Array(n);
    for (let i = 0; i < n; i++) {
      kx[i] = i < n / 2 ? i : i - n;
      ky[i] = kx[i];
      kz[i] = kx[i];
    }
    // spectral derivatives of the physical field: the half spectra of the
    // three components are stacked, exactly as numpy's rfftn over the axes
    // (1, 2, 3) of a (3, n, n, n) field lays them out
    const size = n * n * ((n >> 1) + 1);
    const nz = (n >> 1) + 1;
    const hre = new Float64Array(3 * size);
    const him = new Float64Array(3 * size);
    for (let c = 0; c < 3; c++) {
      const hc = rfftn3(u.subarray(c * n1 * n, (c + 1) * n1 * n), n, n, n);
      hre.set(hc.re, c * size);
      him.set(hc.im, c * size);
    }
    const deriv = (comp: number, dir: number): Float64Array => {
      const re = new Float64Array(size);
      const im = new Float64Array(size);
      for (let i = 0; i < n; i++) {
        for (let j = 0; j < n; j++) {
          for (let k = 0; k < nz; k++) {
            const idx = (i * n + j) * nz + k;
            const kv = dir === 0 ? kx[i] : dir === 1 ? ky[j] : kz[k];
            const sr = hre[comp * size + idx];
            const si = him[comp * size + idx];
            re[idx] = -kv * si;
            im[idx] = kv * sr;
          }
        }
      }
      return irfftn3(re, im, n, n, n);
    };
    const g: Float64Array[][] = [[], [], []];
    for (let dir = 0; dir < 3; dir++) {
      for (let comp = 0; comp < 3; comp++) g[dir][comp] = deriv(comp, dir);
    }
    let maxW = 0;
    let maxS = 0;
    let maxSpeed = 0;
    let maxQ = 0;
    for (let idx = 0; idx < n1 * n; idx++) {
      const wx = g[1][2][idx] - g[2][1][idx];
      const wy = g[2][0][idx] - g[0][2][idx];
      const wz = g[0][1][idx] - g[1][0][idx];
      const wm = Math.sqrt(wx * wx + wy * wy + wz * wz);
      let sm = 0;
      for (let a = 0; a < 3; a++) {
        for (let b = 0; b < 3; b++) {
          const sab = 0.5 * (g[a][b][idx] + g[b][a][idx]);
          sm += sab * sab;
        }
      }
      const sm2 = 2 * sm;
      w[idx] = wm;
      s[idx] = sm2;
      // Q = (|omega|^2 - |S|^2) / 4 with the Frobenius convention
      q[idx] = (wm * wm - sm2) / 4;
      const sp = Math.sqrt(
        u[idx] ** 2 + u[n1 * n + idx] ** 2 + u[2 * n1 * n + idx] ** 2,
      );
      speed[idx] = sp;
      maxW = Math.max(maxW, wm);
      maxS = Math.max(maxS, sm2);
      maxSpeed = Math.max(maxSpeed, sp);
      maxQ = Math.max(maxQ, Math.abs(q[idx]));
    }
    // the field is normalised by a high percentile instead of the maximum, so
    // that the filaments of the cascade fill the whole dynamic range
    const scale = percentile(w, maxW, 0.98);
    const data = new Uint8Array(target * target * target * 4);
    const step = n / target;
    for (let ti = 0; ti < target; ti++) {
      for (let tj = 0; tj < target; tj++) {
        for (let tk = 0; tk < target; tk++) {
          const si = Math.min(n - 1, Math.floor(ti * step));
          const sj = Math.min(n - 1, Math.floor(tj * step));
          const sk = Math.min(n - 1, Math.floor(tk * step));
          const src = (si * n + sj) * n + sk;
          // the 3D texture of WebGL expects x to be the fastest axis
          const dst = (tk * target + tj) * target + ti;
          data[dst * 4] = Math.round(255 * Math.min(1, w[src] / scale));
          data[dst * 4 + 1] = Math.round(255 * Math.min(1, s[src] / (maxS || 1)));
          data[dst * 4 + 2] = Math.round(255 * Math.min(1, Math.abs(q[src]) / (maxQ || 1)));
          data[dst * 4 + 3] = Math.round(255 * Math.min(1, speed[src] / (maxSpeed || 1)));
        }
      }
    }
    return { size: target, data };
  }
}
