/**
 * fields.ts - the spectral field machinery of the triad sector.
 *
 * Port of research_b_bridge/code/02_b_response_experiment.py (study No.2)
 * and the shared filtering/strain/Germano blocks of the master track:
 *
 *   * zero-Nyquist derivative convention,
 *   * sharp and Gaussian test filters,
 *   * |Sbar| = sqrt(2 S_ij S_ij) (kinetic convention),
 *   * the Leonard tensor L_ij = widehat(u_i u_j) - ubar_i ubar_j,
 *   * the Germano numerator N_G = -<L_ij Sbar_ij>,
 *   * the one-point triad density M3,
 *   * the B_theta rotation of the triad sector,
 *   * the Gaussian and coherent synthetic fields of the protocol.
 *
 * Everything runs on the half-spectrum layout of numpy's rfftn:
 * the spectrum arrays hold (n0, n1, n2/2+1) entries.
 */

import { fft3, irfftn3, rfftn3 } from "./fft";
import { Rng } from "./rng";
import { GAMMA_23 } from "./constants";

export interface Grid {
  n0: number;
  n1: number;
  n2: number;
  nz: number;
  /** integer wave numbers with the zero-Nyquist convention */
  kx: Float64Array;
  ky: Float64Array;
  kz: Float64Array;
  /** |k| on the half-spectrum grid */
  kmag: Float64Array;
  /** true (non-zeroed) wave numbers, used by the Leray projection */
  kfx: Float64Array;
  kfy: Float64Array;
  kfz: Float64Array;
}

export function makeGrid(n0: number, n1: number, n2: number): Grid {
  const kfx = new Float64Array(n0);
  const kfy = new Float64Array(n1);
  const nz = (n2 >> 1) + 1;
  const kfz = new Float64Array(nz);
  for (let i = 0; i < n0; i++) kfx[i] = i < n0 / 2 ? i : i - n0;
  for (let j = 0; j < n1; j++) kfy[j] = j < n1 / 2 ? j : j - n1;
  for (let k = 0; k < nz; k++) kfz[k] = k;
  const kx = Float64Array.from(kfx);
  const ky = Float64Array.from(kfy);
  const kz = Float64Array.from(kfz);
  kx[n0 >> 1] = 0;
  ky[n1 >> 1] = 0;
  kz[nz - 1] = 0;
  const kmag = new Float64Array(n0 * n1 * nz);
  for (let i = 0; i < n0; i++) {
    for (let j = 0; j < n1; j++) {
      for (let k = 0; k < nz; k++) {
        const x = kfx[i];
        const y = kfy[j];
        const z = kfz[k];
        kmag[(i * n1 + j) * nz + k] = Math.sqrt(x * x + y * y + z * z);
      }
    }
  }
  return { n0, n1, n2, nz, kx, ky, kz, kmag, kfx, kfy, kfz };
}

export interface Half {
  re: Float64Array;
  im: Float64Array;
}

/** Half spectrum of a real field. */
export function halfSpectrum(u: Float64Array, grid: Grid): Half {
  const { re, im } = rfftn3(u, grid.n0, grid.n1, grid.n2);
  return { re, im };
}

/** Physical field from a half spectrum (real part, as numpy's irfftn). */
export function physicalFromHalf(h: Half, grid: Grid, out?: Float64Array): Float64Array {
  return irfftn3(h.re, h.im, grid.n0, grid.n1, grid.n2, out);
}

/** In-place multiplication of a half spectrum by a real transfer function. */
export function applyTransfer(h: Half, gh: Float64Array): void {
  for (let i = 0; i < h.re.length; i++) {
    h.re[i] *= gh[i];
    h.im[i] *= gh[i];
  }
}

/** Sharp test filter: G(k) = 1 for k <= pi/Delta. */
export function sharpFilterHat(grid: Grid, delta: number): Float64Array {
  const kc = Math.PI / delta;
  const gh = new Float64Array(grid.kmag.length);
  for (let i = 0; i < gh.length; i++) gh[i] = grid.kmag[i] <= kc ? 1 : 0;
  return gh;
}

/** Gaussian filter: G(k) = exp(-k^2 Delta^2/24). */
export function gaussianFilterHat(grid: Grid, delta: number): Float64Array {
  const gh = new Float64Array(grid.kmag.length);
  const f = (delta * delta) / 24;
  for (let i = 0; i < gh.length; i++) gh[i] = Math.exp(-(grid.kmag[i] ** 2) * f);
  return gh;
}

export function filterHat(grid: Grid, delta: number, type: "sharp" | "gaussian"): Float64Array {
  return type === "sharp" ? sharpFilterHat(grid, delta) : gaussianFilterHat(grid, delta);
}

/** Filter a physical field with a transfer function. */
export function filterField(u: Float64Array, gh: Float64Array, grid: Grid): Float64Array {
  const h = halfSpectrum(u, grid);
  applyTransfer(h, gh);
  return physicalFromHalf(h, grid);
}

/**
 * The half spectra of a three-component field, stacked component by
 * component. numpy's rfftn over the axes (1, 2, 3) of a (3, n, n, n) field
 * produces exactly this layout, and every derivative below is taken from it.
 */
export function halfSpectrum3(u: Float64Array, grid: Grid): Half {
  const n = grid.n0 * grid.n1 * grid.n2;
  const half = grid.n0 * grid.n1 * grid.nz;
  const re = new Float64Array(3 * half);
  const im = new Float64Array(3 * half);
  for (let c = 0; c < 3; c++) {
    const h = halfSpectrum(u.subarray(c * n, (c + 1) * n), grid);
    re.set(h.re, c * half);
    im.set(h.im, c * half);
  }
  return { re, im };
}

/** The filtered three-component field (the test filter of the protocol). */
export function filterField3(u: Float64Array, gh: Float64Array, grid: Grid): Float64Array {
  const n = grid.n0 * grid.n1 * grid.n2;
  const out = new Float64Array(3 * n);
  for (let c = 0; c < 3; c++) {
    const h = halfSpectrum(u.subarray(c * n, (c + 1) * n), grid);
    applyTransfer(h, gh);
    out.set(physicalFromHalf(h, grid), c * n);
  }
  return out;
}

/**
 * Spectral derivative of one component along one direction.
 * The result is the physical field d_dir u_comp.
 */
export function derivative(h: Half, comp: number, dir: number, grid: Grid): Float64Array {
  const { n0, n1, nz } = grid;
  const half = n0 * n1 * nz;
  const re = new Float64Array(half);
  const im = new Float64Array(half);
  for (let i = 0; i < n0; i++) {
    for (let j = 0; j < n1; j++) {
      for (let k = 0; k < nz; k++) {
        const idx = (i * n1 + j) * nz + k;
        const kv = dir === 0 ? grid.kx[i] : dir === 1 ? grid.ky[j] : grid.kz[k];
        const sr = h.re[comp * half + idx];
        const si = h.im[comp * half + idx];
        // multiply by i * kv
        re[idx] = -kv * si;
        im[idx] = kv * sr;
      }
    }
  }
  return physicalFromHalf({ re, im }, grid);
}

/** Vorticity of a solenoidal field (physical). */
export function curlOf(u: Float64Array, grid: Grid): [Float64Array, Float64Array, Float64Array] {
  const { n0, n1, nz } = grid;
  const size = n0 * n1 * nz;
  const hs = n0 * n1 * nz;
  const h = halfSpectrum3(u, grid);
  const comps: Float64Array[] = [];
  for (let a = 0; a < 3; a++) {
    const rr = new Float64Array(size);
    const ii = new Float64Array(size);
    const b = (a + 1) % 3;
    const c = (a + 2) % 3;
    for (let i = 0; i < n0; i++) {
      for (let j = 0; j < n1; j++) {
        for (let k = 0; k < nz; k++) {
          const idx = (i * n1 + j) * nz + k;
          const kb = a === 0 ? grid.ky[j] : a === 1 ? grid.kz[k] : grid.kx[i];
          const kc = a === 0 ? grid.kz[k] : a === 1 ? grid.kx[i] : grid.ky[j];
          const br = h.re[b * hs + idx];
          const bi = h.im[b * hs + idx];
          const cr = h.re[c * hs + idx];
          const ci = h.im[c * hs + idx];
          // omega_a = i (k_b u_c - k_c u_b)
          const pr = kb * cr - kc * ci;
          const pi = kb * ci - kc * cr;
          rr[idx] = -pi;
          ii[idx] = pr;
        }
      }
    }
    comps.push(physicalFromHalf({ re: rr, im: ii }, grid));
  }
  return [comps[0], comps[1], comps[2]];
}

/** |S|^2 in the Frobenius convention (sum_ab S_ab^2). */
export function strainNorm2(u: Float64Array, grid: Grid): Float64Array {
  const n = grid.n0 * grid.n1 * grid.n2;
  const s2 = new Float64Array(n);
  const g: Float64Array[][] = [[], [], []];
  const h = halfSpectrum3(u, grid);
  for (let dir = 0; dir < 3; dir++) {
    for (let comp = 0; comp < 3; comp++) {
      g[dir][comp] = derivative(h, comp, dir, grid);
    }
  }
  for (let idx = 0; idx < n; idx++) {
    let acc = 0;
    for (let a = 0; a < 3; a++) {
      for (let b = a; b < 3; b++) {
        const s = 0.5 * (g[a][b][idx] + g[b][a][idx]);
        acc += a === b ? s * s : 2 * s * s;
      }
    }
    s2[idx] = acc;
  }
  return s2;
}

/** The nine strain components S_ab (physical). */
export function strainTensor(u: Float64Array, grid: Grid): Float64Array[] {
  const n = grid.n0 * grid.n1 * grid.n2;
  const g: Float64Array[][] = [[], [], []];
  const h = halfSpectrum3(u, grid);
  for (let dir = 0; dir < 3; dir++) {
    for (let comp = 0; comp < 3; comp++) {
      g[dir][comp] = derivative(h, comp, dir, grid);
    }
  }
  const out: Float64Array[] = [];
  for (let a = 0; a < 3; a++) {
    for (let b = 0; b < 3; b++) {
      const s = new Float64Array(n);
      for (let idx = 0; idx < n; idx++) {
        s[idx] = 0.5 * (g[a][b][idx] + g[b][a][idx]);
      }
      out.push(s);
    }
  }
  return out;
}

/** kappa_S = <|S|^3> / <|S|^2>^(3/2) from a |S|^2 field. */
export function kappaSFromS2(s2: Float64Array): number {
  let m2 = 0;
  let m3 = 0;
  for (let i = 0; i < s2.length; i++) {
    m2 += s2[i];
    m3 += s2[i] ** 1.5;
  }
  m2 /= s2.length;
  m3 /= s2.length;
  return m3 / m2 ** 1.5;
}

/**
 * The Leonard tensor L_ij = widehat(u_i u_j) - ubar_i ubar_j for a given
 * test filter. The nine components are returned in the (a,b) row-major order.
 */
export function leonardTensor(
  u: Float64Array,
  gh: Float64Array,
  grid: Grid,
  ubar?: Float64Array,
): Float64Array[] {
  const n = grid.n0 * grid.n1 * grid.n2;
  const bar = ubar ?? filterField3(u, gh, grid);
  const out: Float64Array[] = [];
  for (let a = 0; a < 3; a++) {
    for (let b = 0; b < 3; b++) {
      const prod = new Float64Array(n);
      for (let idx = 0; idx < n; idx++) prod[idx] = u[a * n + idx] * u[b * n + idx];
      const wide = filterField(prod, gh, grid);
      const l = new Float64Array(n);
      for (let idx = 0; idx < n; idx++) {
        l[idx] = wide[idx] - bar[a * n + idx] * bar[b * n + idx];
      }
      out.push(l);
    }
  }
  return out;
}

/** The Germano numerator N_G = -<L_ij Sbar_ij> for a given test filter. */
export function germanoNumerator(
  u: Float64Array,
  gh: Float64Array,
  grid: Grid,
): { ng: number; s3Filt: number; kappaFilt: number; ubar: Float64Array } {
  const n = grid.n0 * grid.n1 * grid.n2;
  const ubar = filterField3(u, gh, grid);
  const sb = strainTensor(ubar, grid);
  const l = leonardTensor(u, gh, grid, ubar);
  let num = 0;
  for (let a = 0; a < 3; a++) {
    for (let b = 0; b < 3; b++) {
      const la = l[a * 3 + b];
      const s = sb[a * 3 + b];
      let acc = 0;
      for (let idx = 0; idx < n; idx++) acc += la[idx] * s[idx];
      num += acc / n;
    }
  }
  // |Sbar|^2 in the repo convention: 2 * sum_ab S_ab^2
  const s2 = new Float64Array(n);
  for (let idx = 0; idx < n; idx++) {
    let acc = 0;
    for (let a = 0; a < 3; a++) {
      for (let b = 0; b < 3; b++) acc += sb[a * 3 + b][idx] ** 2;
    }
    s2[idx] = 2 * acc;
  }
  let m3 = 0;
  for (let idx = 0; idx < s2.length; idx++) m3 += s2[idx] ** 1.5;
  m3 /= s2.length;
  return { ng: -num, s3Filt: m3, kappaFilt: kappaSFromS2(s2), ubar };
}

/** One-point triad density M3 = <(d_j u_i)(d_j u_l) u_l>. */
export function m3Coefficient(u: Float64Array, grid: Grid): number {
  const h = halfSpectrum3(u, grid);
  const g: Float64Array[][] = [[], [], []];
  for (let dir = 0; dir < 3; dir++) {
    for (let comp = 0; comp < 3; comp++) {
      g[dir][comp] = derivative(h, comp, dir, grid);
    }
  }
  let m3 = 0;
  const n = grid.n0 * grid.n1 * grid.n2;
  for (let i = 0; i < 3; i++) {
    for (let l = 0; l < 3; l++) {
      for (let j = 0; j < 3; j++) {
        let acc = 0;
        for (let idx = 0; idx < n; idx++) {
          acc += g[j][i][idx] * g[j][l][idx] * u[l * n + idx];
        }
        m3 += acc / n;
      }
    }
  }
  return m3;
}

/**
 * The B_theta rotation of the triad sector:
 *   B_theta[u] = u_par + cos(th) u_perp + sin(th) (omega_hat x u_perp)
 * with omega_hat the regularised local vorticity direction. The regulariser
 * is odd in u and O(3)-equivariant, so the symmetry theorems are untouched.
 */
export function bTransform(
  u: Float64Array,
  s: number,
  grid: Grid,
  epsRel = 1e-12,
): { v: Float64Array; w: Float64Array; q: Float64Array; nhat: Float64Array } {
  const n = grid.n0 * grid.n1 * grid.n2;
  const omega = curlOf(u, grid);
  const orm2 = new Float64Array(n);
  for (let idx = 0; idx < n; idx++) {
    orm2[idx] = omega[0][idx] ** 2 + omega[1][idx] ** 2 + omega[2][idx] ** 2;
  }
  let mean = 0;
  for (let idx = 0; idx < n; idx++) mean += orm2[idx];
  mean /= n;
  const eps0 = epsRel * Math.sqrt(mean);
  const nhat: Float64Array[] = [];
  const q: Float64Array[] = [];
  const w: Float64Array[] = [];
  for (let a = 0; a < 3; a++) {
    const nh = new Float64Array(n);
    const qq = new Float64Array(n);
    const ww = new Float64Array(n);
    const den = new Float64Array(n);
    for (let idx = 0; idx < n; idx++) den[idx] = Math.sqrt(orm2[idx] + eps0 * eps0);
    nhat.push(nh);
    q.push(qq);
    w.push(ww);
  }
  const uPar: Float64Array[] = [new Float64Array(n), new Float64Array(n), new Float64Array(n)];
  for (let idx = 0; idx < n; idx++) {
    const d0 = u[idx] * nhat[0][idx];
    const d1 = u[n + idx] * nhat[1][idx];
    const d2 = u[2 * n + idx] * nhat[2][idx];
    const dot = d0 + d1 + d2;
    uPar[0][idx] = dot * nhat[0][idx];
    uPar[1][idx] = dot * nhat[1][idx];
    uPar[2][idx] = dot * nhat[2][idx];
    q[0][idx] = u[idx] - uPar[0][idx];
    q[1][idx] = u[n + idx] - uPar[1][idx];
    q[2][idx] = u[2 * n + idx] - uPar[2][idx];
    w[0][idx] = nhat[1][idx] * q[2][idx] - nhat[2][idx] * q[1][idx];
    w[1][idx] = nhat[2][idx] * q[0][idx] - nhat[0][idx] * q[2][idx];
    w[2][idx] = nhat[0][idx] * q[1][idx] - nhat[1][idx] * q[0][idx];
  }
  const cos = Math.sqrt(Math.max(0, 1 - s * s));
  const v = new Float64Array(n * 3);
  for (let idx = 0; idx < n; idx++) {
    for (let a = 0; a < 3; a++) {
      v[a * n + idx] = uPar[a][idx] + cos * q[a][idx] + s * w[a][idx];
    }
  }
  return {
    v,
    w: concat3(w[0], w[1], w[2], n),
    q: concat3(q[0], q[1], q[2], n),
    nhat: concat3(nhat[0], nhat[1], nhat[2], n),
  };
}

function concat3(a: Float64Array, b: Float64Array, c: Float64Array, n: number): Float64Array {
  const out = new Float64Array(3 * n);
  out.set(a, 0);
  out.set(b, n);
  out.set(c, 2 * n);
  return out;
}

/**
 * The exact Leray projection (divergence removal) through the full complex
 * spectrum with the zero-Nyquist derivative convention, as in the protocol.
 */
export function lerayProject(u: Float64Array, grid: Grid): Float64Array {
  const { n0, n1, n2 } = grid;
  const full = expandToFull(u, grid);
  const fim = new Float64Array(full.length);
  for (let i = 0; i < n0; i++) {
    for (let j = 0; j < n1; j++) {
      for (let k = 0; k < n2; k++) {
        const idx = (i * n1 + j) * n2 + k;
        const kx = grid.kfx[i];
        const ky = grid.kfy[j];
        const kz = grid.kfz[k];
        const k2 = kx * kx + ky * ky + kz * kz || 1;
        const kdot =
          kx * full[idx] + ky * full[n1 * n2 + idx] + kz * full[2 * n1 * n2 + idx];
        for (let c = 0; c < 3; c++) {
          const kv = c === 0 ? kx : c === 1 ? ky : kz;
          full[c * n1 * n2 + idx] -= (kv * kdot) / k2;
        }
      }
    }
  }
  // inverse full complex transform
  fft3(full, fim, n0, n1, n2, +1);
  const scale = 1 / (n0 * n1 * n2);
  for (let c = 0; c < 3; c++) {
    const off = c * n1 * n2;
    for (let idx = 0; idx < n1 * n2; idx++) {
      u[off + idx] = full[off + idx] * scale;
    }
  }
  return u;
}

/** Expand a physical real field to the full complex spectrum. */
function expandToFull(u: Float64Array, grid: Grid): Float64Array {
  const { n0, n1, n2 } = grid;
  const h = halfSpectrum3(u, grid);
  const nz = (n2 >> 1) + 1;
  const half = n0 * n1 * nz;
  const full = new Float64Array(3 * n0 * n1 * n2);
  for (let c = 0; c < 3; c++) {
    for (let i = 0; i < n0; i++) {
      for (let j = 0; j < n1; j++) {
        for (let k = 0; k < nz; k++) {
          const src = (i * n1 + j) * nz + k;
          const dst = (c * n0 * n1 + i * n1 + j) * n2 + k;
          full[dst] = h.re[c * half + src];
        }
        for (let k = nz; k < n2; k++) {
          const kk = n2 - k;
          const mi = (n0 - i) % n0;
          const mj = (n1 - j) % n1;
          const src = (mi * n1 + mj) * nz + kk;
          const dst = (c * n0 * n1 + i * n1 + j) * n2 + k;
          full[dst] = h.re[c * half + src];
        }
      }
    }
  }
  return full;
}

/**
 * A random solenoidal Gaussian field with a K41-Pao shell spectrum, built on
 * the full complex spectrum with explicit Hermitian symmetrisation (the
 * protocol of study No.2, pitfall-free by construction).
 */
export function makeGaussianField(rng: Rng, grid: Grid, ck = 1.5, nu = 0.036399186030679126): Float64Array {
  const { n0, n1, n2 } = grid;
  const h = halfSpectrumZeros(grid);
  const full = new Float64Array(3 * n0 * n1 * n2);
  const fim = new Float64Array(3 * n0 * n1 * n2);
  const beta = (ck * GAMMA_23) ** 1.5;
  const eta = nu ** 0.75;
  // amplitude of the K41-Pao spectrum, per mode
  const amp = new Float64Array(n0 * n1 * n2);
  for (let i = 0; i < n0; i++) {
    for (let j = 0; j < n1; j++) {
      for (let k = 0; k < n2; k++) {
        const kx = grid.kfx[i];
        const ky = grid.kfy[j];
        const kz = grid.kfz[k];
        const km = Math.sqrt(kx * kx + ky * ky + kz * kz);
        const idx = (i * n1 + j) * n2 + k;
        amp[idx] =
          km > 0
            ? km ** (-11 / 6) * Math.exp(-0.5 * beta * (km * eta) ** 2)
            : 0;
      }
    }
  }
  const raw = new Float64Array(3 * n0 * n1 * n2);
  const iraw = new Float64Array(3 * n0 * n1 * n2);
  for (let c = 0; c < 3; c++) {
    for (let idx = 0; idx < n0 * n1 * n2; idx++) {
      raw[c * n0 * n1 * n2 + idx] = (rng.normal() + 0) / Math.sqrt(2);
      iraw[c * n0 * n1 * n2 + idx] = (rng.normal() + 0) / Math.sqrt(2);
    }
  }
  // Hermitian symmetrisation: u(-k) = conj(u(k))
  const perm = new Int32Array(n0);
  perm[0] = 0;
  for (let i = 1; i < n0; i++) perm[i] = n0 - i;
  const conjIdx = (i: number, j: number, k: number) =>
    (perm[i] * n1 + perm[j]) * n2 + (perm[k] % n2);
  for (let c = 0; c < 3; c++) {
    for (let i = 0; i < n0; i++) {
      for (let j = 0; j < n1; j++) {
        for (let k = 0; k < n2; k++) {
          const idx = (i * n1 + j) * n2 + k;
          const mir = conjIdx(i, j, k);
          const re = 0.5 * (raw[c * n0 * n1 * n2 + idx] + raw[c * n0 * n1 * n2 + mir]);
          const im = 0.5 * (iraw[c * n0 * n1 * n2 + idx] - iraw[c * n0 * n1 * n2 + mir]);
          raw[c * n0 * n1 * n2 + idx] = re;
          iraw[c * n0 * n1 * n2 + idx] = im;
        }
      }
    }
  }
  // amplitude and zero Nyquist planes
  for (let c = 0; c < 3; c++) {
    for (let i = 0; i < n0; i++) {
      for (let j = 0; j < n1; j++) {
        for (let k = 0; k < n2; k++) {
          const idx = (i * n1 + j) * n2 + k;
          const a = amp[idx];
          full[c * n0 * n1 * n2 + idx] = raw[c * n0 * n1 * n2 + idx] * a;
          fim[c * n0 * n1 * n2 + idx] = iraw[c * n0 * n1 * n2 + idx] * a;
        }
      }
    }
  }
  // remove the mean mode and project to a solenoidal field
  for (let c = 0; c < 3; c++) {
    full[c * n0 * n1 * n2] = 0;
    fim[c * n0 * n1 * n2] = 0;
  }
  const projected = projectSolenoidal(full, fim, grid);
  void h;
  // back to the physical field
  const u = new Float64Array(3 * n0 * n1 * n2);
  fft3(projected, fim, n0, n1, n2, +1);
  const scale = 1 / (n0 * n1 * n2);
  for (let idx = 0; idx < u.length; idx++) u[idx] = projected[idx] * scale;
  // unit energy normalisation
  let e = 0;
  for (let idx = 0; idx < n0 * n1 * n2; idx++) {
    e += u[idx] ** 2 + u[n0 * n1 * n2 + idx] ** 2 + u[2 * n0 * n1 * n2 + idx] ** 2;
  }
  const norm = 1 / Math.sqrt(e / (n0 * n1 * n2));
  for (let idx = 0; idx < u.length; idx++) u[idx] *= norm;
  return u;
}

/** Remove the longitudinal part of a full complex spectrum in place. */
function projectSolenoidal(
  full: Float64Array,
  fim: Float64Array,
  grid: Grid,
): Float64Array {
  const { n0, n1, n2 } = grid;
  const n1n2 = n1 * n2;
  for (let i = 0; i < n0; i++) {
    for (let j = 0; j < n1; j++) {
      for (let k = 0; k < n2; k++) {
        const idx = (i * n1 + j) * n2 + k;
        const kx = grid.kfx[i];
        const ky = grid.kfy[j];
        const kz = grid.kfz[k];
        const k2 = kx * kx + ky * ky + kz * kz || 1;
        const ur = full[idx];
        const ui = fim[idx];
        const vr = full[n1n2 + idx];
        const vi = fim[n1n2 + idx];
        const wr = full[2 * n1n2 + idx];
        const wi = fim[2 * n1n2 + idx];
        const kdotR = kx * ur + ky * vr + kz * wr;
        const kdotI = kx * ui + ky * vi + kz * wi;
        const kv = [kx, ky, kz];
        const uv = [
          [ur, ui],
          [vr, vi],
          [wr, wi],
        ];
        for (let c = 0; c < 3; c++) {
          const pr = (kv[c] * kdotR) / k2;
          const pi = (kv[c] * kdotI) / k2;
          full[c * n1n2 + idx] = uv[c][0] - pr;
          fim[c * n1n2 + idx] = uv[c][1] - pi;
        }
      }
    }
  }
  return full;
}

function halfSpectrumZeros(grid: Grid): Half {
  return {
    re: new Float64Array(grid.n0 * grid.n1 * grid.nz),
    im: new Float64Array(grid.n0 * grid.n1 * grid.nz),
  };
}

/**
 * The L-bilinear Leonard form used by the dynamic procedure:
 *   G*(a_i b_j + b_i a_j) - (a~_i b~_j + b~_i a~_j).
 */
export function bilinearLeonard(
  a: Float64Array,
  b: Float64Array,
  gh: Float64Array,
  grid: Grid,
): Float64Array[] {
  const at = filterField(a, gh, grid);
  const bt = filterField(b, gh, grid);
  const n = grid.n0 * grid.n1 * grid.n2;
  const out: Float64Array[] = [];
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j < 3; j++) {
      const prod = new Float64Array(n);
      for (let idx = 0; idx < n; idx++) {
        prod[idx] = a[i * n + idx] * b[j * n + idx] + b[i * n + idx] * a[j * n + idx];
      }
      const wide = filterField(prod, gh, grid);
      const l = new Float64Array(n);
      for (let idx = 0; idx < n; idx++) {
        l[idx] = wide[idx] - (at[i * n + idx] * bt[j * n + idx] + bt[i * n + idx] * at[j * n + idx]);
      }
      out.push(l);
    }
  }
  return out;
}

/** Sum over the two axes of a tensor field. */
function contract(t1: Float64Array, t2: Float64Array, n: number): number {
  let acc = 0;
  for (let idx = 0; idx < n; idx++) acc += t1[idx] * t2[idx];
  return acc / n;
}

/**
 * The dynamic Germano-Lilly procedure of the protocol (p4/p6 convention):
 *   C_s^2 = <L_ij M_ij> / <M_ij M_ij>,
 *   L_ij  = wide_{2D}(u_i u_j) - narrow_D(ubar_i ubar_j),
 *   M_ij  = 2 (2D)^2 (wide_{2D}(|Sbar| Sbar_ij) - 4 |S_test| S_test_ij).
 * The raw value is returned without clipping, so that backscatter (a negative
 * coefficient) stays visible, exactly as the pinned protocol reports it.
 */
export function dynamicSmagorinsky(
  u: Float64Array,
  delta: number,
  grid: Grid,
  filterType: "sharp" | "gaussian" = "gaussian",
): number {
  const n = grid.n0 * grid.n1 * grid.n2;
  const gh1 = filterHat(grid, delta, filterType);
  const gh2 = filterHat(grid, 2 * delta, filterType);
  const ubar = filterField3(u, gh1, grid);
  const utest = filterField3(u, gh2, grid);
  const sBar = strainTensor(ubar, grid);
  const sTest = strainTensor(utest, grid);
  const nBar = new Float64Array(n);
  const nTest = new Float64Array(n);
  for (let idx = 0; idx < n; idx++) {
    let b = 0;
    let t = 0;
    for (let a = 0; a < 3; a++) {
      for (let c = 0; c < 3; c++) {
        b += sBar[a * 3 + c][idx] ** 2;
        t += sTest[a * 3 + c][idx] ** 2;
      }
    }
    nBar[idx] = Math.sqrt(2 * b);
    nTest[idx] = Math.sqrt(2 * t);
  }
  let lmAcc = 0;
  let mmAcc = 0;
  for (let a = 0; a < 3; a++) {
    for (let b = 0; b < 3; b++) {
      // L_ij = wide_{2D}(u_a u_b) - narrow_D(ubar_a ubar_b)
      const prod = new Float64Array(n);
      for (let idx = 0; idx < n; idx++) prod[idx] = u[a * n + idx] * u[b * n + idx];
      const wide = filterField(prod, gh2, grid);
      const prodBar = new Float64Array(n);
      for (let idx = 0; idx < n; idx++) prodBar[idx] = ubar[a * n + idx] * ubar[b * n + idx];
      const narrow = filterField(prodBar, gh1, grid);
      const lij = new Float64Array(n);
      for (let idx = 0; idx < n; idx++) lij[idx] = wide[idx] - narrow[idx];
      // M_ij = 2 (2D)^2 ( wide_{2D}(|Sbar| Sbar_ij) - 4 |S_test| S_test_ij )
      const sb = new Float64Array(n);
      for (let idx = 0; idx < n; idx++) sb[idx] = nBar[idx] * sBar[a * 3 + b][idx];
      const sbWide = filterField(sb, gh2, grid);
      const m = new Float64Array(n);
      for (let idx = 0; idx < n; idx++) {
        m[idx] = 2 * (2 * delta) ** 2 * (sbWide[idx] - 4 * nTest[idx] * sTest[a * 3 + b][idx]);
      }
      lmAcc += contract(lij, m, n);
      mmAcc += contract(m, m, n);
    }
  }
  if (mmAcc <= 0) return NaN;
  return lmAcc / mmAcc;
}
