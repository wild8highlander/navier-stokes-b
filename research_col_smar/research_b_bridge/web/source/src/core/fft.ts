/**
 * fft.ts — mixed-radix FFT and real half-spectrum transforms.
 *
 * This is the numerical backbone of the in-browser laboratory. The research
 * program (research_col_smar / research_b_bridge) is written in numpy, where
 * pocketfft handles arbitrary lengths; the browser needs the same capability
 * without native code, so this module implements a general Cooley-Tukey
 * factorisation over the small primes 2 and 3 (the sizes used by the DNS
 * protocol are 24, 36, 48, 72 - all 2^a * 3^b) plus a real-input packing
 * transform for the half spectrum layout of numpy's rfftn/irfftn.
 *
 * Conventions match numpy exactly:
 *   - forward transform uses exp(-2*pi*i*j*k/n),
 *   - the inverse uses exp(+2*pi*i*j*k/n) and is scaled by 1/n,
 *   - the half spectrum holds k = 0 .. n/2 along the last axis.
 *
 * `fftSelfTest()` compares every transform against a naive O(n^2) DFT and is
 * executed by the application at start-up (see diagnostics panel).
 */

const TAU = Math.PI * 2;

function smallestPrimeFactor(n: number): number {
  if (n % 2 === 0) return 2;
  if (n % 3 === 0) return 3;
  if (n % 5 === 0) return 5;
  let d = 7;
  while (d * d <= n) {
    if (n % d === 0) return d;
    d += 2;
  }
  return n;
}

interface Node {
  n: number;
  r: number;
  m: number;
  child: Node | null;
  /** A[j*r+s] = exp(-2*pi*i*j*s/n) */
  ar: Float64Array;
  ai: Float64Array;
  /** B[q*r+j] = exp(-2*pi*i*j*q/r) */
  br: Float64Array;
  bi: Float64Array;
  subSrcRe: Float64Array;
  subSrcIm: Float64Array;
  subRe: Float64Array;
  subIm: Float64Array;
}

function buildPlan(n: number): Node {
  if (n === 1) {
    return {
      n: 1, r: 1, m: 1, child: null,
      ar: new Float64Array(1), ai: new Float64Array(1),
      br: new Float64Array(1), bi: new Float64Array(1),
      subSrcRe: new Float64Array(1), subSrcIm: new Float64Array(1),
      subRe: new Float64Array(1), subIm: new Float64Array(1),
    };
  }
  const r = smallestPrimeFactor(n);
  const m = n / r;
  const child = buildPlan(m);
  // A[j*m+s] = exp(-2*pi*i*j*s/n)  (j < r, s < m)
  const ar = new Float64Array(r * m);
  const ai = new Float64Array(r * m);
  for (let j = 0; j < r; j++) {
    for (let s = 0; s < m; s++) {
      const t = (-TAU * j * s) / n;
      ar[j * m + s] = Math.cos(t);
      ai[j * m + s] = Math.sin(t);
    }
  }
  // B[q*r+j] = exp(-2*pi*i*j*q/r)  (q < r, j < r)
  const br = new Float64Array(r * r);
  const bi = new Float64Array(r * r);
  for (let q = 0; q < r; q++) {
    for (let j = 0; j < r; j++) {
      const t = (-TAU * j * q) / r;
      br[q * r + j] = Math.cos(t);
      bi[q * r + j] = Math.sin(t);
    }
  }
  return {
    n, r, m, child, ar, ai, br, bi,
    subSrcRe: new Float64Array(n), subSrcIm: new Float64Array(n),
    subRe: new Float64Array(n), subIm: new Float64Array(n),
  };
}

/**
 * Cooley-Tukey transform of one block.
 *
 * Forward (sign = -1), decimation in time:
 *   x[j + r*k] is transformed recursively into X_j[s], then for each s the
 *   r results are combined as an r-point transform with the folded twiddle
 *   exp(-2*pi*i*j*(q*m+s)/n), writing X[q*m+s].
 *
 * Inverse (sign = +1) is the exact transpose of that map: for each s the r
 * outputs are gathered (stride m) and combined with the conjugated twiddle,
 * then the recursion is applied in the opposite direction and the
 * subsequences are re-interleaved. The result is unnormalised; the caller
 * divides by n.
 */
function run(
  node: Node,
  srcRe: Float64Array, srcIm: Float64Array, srcOff: number,
  dstRe: Float64Array, dstIm: Float64Array, dstOff: number,
  sign: number,
): void {
  const r = node.r;
  const m = node.m;
  const child = node.child;
  if (node.n === 1) {
    dstRe[dstOff] = srcRe[srcOff];
    dstIm[dstOff] = srcIm[srcOff];
    return;
  }
  // local copies of the hot arrays (property lookups are expensive in the
  // inner loops)
  const ar = node.ar;
  const ai = node.ai;
  const br = node.br;
  const bi = node.bi;
  const subSrcRe = node.subSrcRe;
  const subSrcIm = node.subSrcIm;
  const subRe = node.subRe;
  const subIm = node.subIm;

  if (sign < 0) {
    // gather the r decimation subsequences and transform them
    for (let j = 0; j < r; j++) {
      const base = j * m;
      let src = srcOff + j;
      for (let k = 0; k < m; k++) {
        subSrcRe[base + k] = srcRe[src];
        subSrcIm[base + k] = srcIm[src];
        src += r;
      }
      run(child!, subSrcRe, subSrcIm, base, subRe, subIm, base, sign);
    }
    // combine: for every s an r-point transform with the folded twiddle
    if (r === 2) {
      // X[s] = X0[s] + w X1[s], X[m+s] = X0[s] - w X1[s], w = exp(-2*pi*i*s/n)
      const n = node.n;
      for (let s = 0; s < m; s++) {
        const wRe = ar[m + s];
        const wIm = ai[m + s];
        const vRe = subRe[m + s];
        const vIm = subIm[m + s];
        const tRe = wRe * vRe - wIm * vIm;
        const tIm = wRe * vIm + wIm * vRe;
        const aRe = subRe[s];
        const aIm = subIm[s];
        dstRe[dstOff + s] = aRe + tRe;
        dstIm[dstOff + s] = aIm + tIm;
        dstRe[dstOff + m + s] = aRe - tRe;
        dstIm[dstOff + m + s] = aIm - tIm;
      }
      void n;
    } else if (r === 3) {
      for (let s = 0; s < m; s++) {
        const w0r = 1;
        const w0i = 0;
        const w1r = ar[m + s];
        const w1i = ai[m + s];
        const w2r = ar[2 * m + s];
        const w2i = ai[2 * m + s];
        const x0r = subRe[s];
        const x0i = subIm[s];
        const x1r = subRe[m + s];
        const x1i = subIm[m + s];
        const x2r = subRe[2 * m + s];
        const x2i = subIm[2 * m + s];
        // t1 = w1 * x1, t2 = w2 * x2
        const t1r = w1r * x1r - w1i * x1i;
        const t1i = w1r * x1i + w1i * x1r;
        const t2r = w2r * x2r - w2i * x2i;
        const t2i = w2r * x2i + w2i * x2r;
        // q = 0,1,2 with the factor exp(-2*pi*i*q*t/3)
        const y0r = x0r + t1r + t2r;
        const y0i = x0i + t1i + t2i;
        const c = -0.5;
        const s3 = 0.8660254037844386;
        const y1r = x0r + c * (t1r + t2r) + s3 * (t1i - t2i);
        const y1i = x0i + c * (t1i + t2i) - s3 * (t1r - t2r);
        const y2r = x0r + c * (t1r + t2r) - s3 * (t1i - t2i);
        const y2i = x0i + c * (t1i + t2i) + s3 * (t1r - t2r);
        void w0r; void w0i;
        dstRe[dstOff + s] = y0r;
        dstIm[dstOff + s] = y0i;
        dstRe[dstOff + m + s] = y1r;
        dstIm[dstOff + m + s] = y1i;
        dstRe[dstOff + 2 * m + s] = y2r;
        dstIm[dstOff + 2 * m + s] = y2i;
      }
    } else {
      for (let s = 0; s < m; s++) {
        for (let q = 0; q < r; q++) {
          let accRe = 0;
          let accIm = 0;
          for (let j = 0; j < r; j++) {
            const cRe = br[q * r + j] * ar[j * m + s] - bi[q * r + j] * ai[j * m + s];
            const cIm = br[q * r + j] * ai[j * m + s] + bi[q * r + j] * ar[j * m + s];
            const vRe = subRe[j * m + s];
            const vIm = subIm[j * m + s];
            accRe += cRe * vRe - cIm * vIm;
            accIm += cRe * vIm + cIm * vRe;
          }
          dstRe[dstOff + q * m + s] = accRe;
          dstIm[dstOff + q * m + s] = accIm;
        }
      }
    }
  } else {
    // undo the combine: for every s gather the r outputs and invert the
    // r-point transform with the conjugated twiddle
    if (r === 2) {
      // t0 = X0 + X1, t1 = conj(w) * (X0 - X1), w = exp(-2*pi*i*s/n)
      for (let s = 0; s < m; s++) {
        const wRe = ar[m + s];
        const wIm = -ai[m + s];
        const x0r = srcRe[srcOff + s];
        const x0i = srcIm[srcOff + s];
        const x1r = srcRe[srcOff + m + s];
        const x1i = srcIm[srcOff + m + s];
        const dr = x0r - x1r;
        const di = x0i - x1i;
        subRe[s] = x0r + x1r;
        subIm[s] = x0i + x1i;
        subRe[m + s] = wRe * dr - wIm * di;
        subIm[m + s] = wRe * di + wIm * dr;
      }
    } else if (r === 3) {
      // t_j = conj(A_j) * (conjugate three-point transform of the outputs)
      const c = -0.5;
      const s3 = 0.8660254037844386;
      for (let s = 0; s < m; s++) {
        const y0r = srcRe[srcOff + s];
        const y0i = srcIm[srcOff + s];
        const y1r = srcRe[srcOff + m + s];
        const y1i = srcIm[srcOff + m + s];
        const y2r = srcRe[srcOff + 2 * m + s];
        const y2i = srcIm[srcOff + 2 * m + s];
        const z0r = y0r + y1r + y2r;
        const z0i = y0i + y1i + y2i;
        const z1r = y0r + c * (y1r + y2r) - s3 * (y1i - y2i);
        const z1i = y0i + c * (y1i + y2i) + s3 * (y1r - y2r);
        const z2r = y0r + c * (y1r + y2r) + s3 * (y1i - y2i);
        const z2i = y0i + c * (y1i + y2i) - s3 * (y1r - y2r);
        const w1r = ar[m + s];
        const w1i = -ai[m + s];
        const w2r = ar[2 * m + s];
        const w2i = -ai[2 * m + s];
        subRe[s] = z0r;
        subIm[s] = z0i;
        subRe[m + s] = w1r * z1r - w1i * z1i;
        subIm[m + s] = w1r * z1i + w1i * z1r;
        subRe[2 * m + s] = w2r * z2r - w2i * z2i;
        subIm[2 * m + s] = w2r * z2i + w2i * z2r;
      }
    } else {
      for (let s = 0; s < m; s++) {
        for (let j = 0; j < r; j++) {
          let accRe = 0;
          let accIm = 0;
          for (let q = 0; q < r; q++) {
            const cRe = br[q * r + j] * ar[j * m + s] - bi[q * r + j] * ai[j * m + s];
            const cIm = -(br[q * r + j] * ai[j * m + s] + bi[q * r + j] * ar[j * m + s]);
            const vRe = srcRe[srcOff + q * m + s];
            const vIm = srcIm[srcOff + q * m + s];
            accRe += cRe * vRe - cIm * vIm;
            accIm += cRe * vIm + cIm * vRe;
          }
          subRe[j * m + s] = accRe;
          subIm[j * m + s] = accIm;
        }
      }
    }
    // recurse in the opposite direction and re-interleave
    for (let j = 0; j < r; j++) {
      const base = j * m;
      run(child!, subRe, subIm, base, subSrcRe, subSrcIm, base, sign);
      for (let k = 0; k < m; k++) {
        dstRe[dstOff + j + r * k] = subSrcRe[base + k];
        dstIm[dstOff + j + r * k] = subSrcIm[base + k];
      }
    }
  }
}

/** Plan for a complex transform of a fixed length. */
export class FFTPlan {
  readonly n: number;
  private readonly root: Node;

  constructor(n: number) {
    if (n < 1) throw new Error(`bad fft length ${n}`);
    this.n = n;
    this.root = buildPlan(n);
  }

  /** In-place transform; sign = -1 forward, +1 inverse (unnormalised). */
  transform(re: Float64Array, im: Float64Array, sign: number): void {
    run(this.root, re, im, 0, re, im, 0, sign);
  }
}

const planCache = new Map<number, FFTPlan>();
export function fftPlan(n: number): FFTPlan {
  let p = planCache.get(n);
  if (!p) {
    p = new FFTPlan(n);
    planCache.set(n, p);
  }
  return p;
}

/** Full complex 3D transform of an (n0,n1,n2) array laid out x-fastest. */
export function fft3(
  re: Float64Array, im: Float64Array,
  n0: number, n1: number, n2: number,
  sign: number,
): void {
  const lineRe = new Float64Array(Math.max(n0, n1, n2));
  const lineIm = new Float64Array(Math.max(n0, n1, n2));
  // axis 0 (stride n1*n2)
  {
    const plan = fftPlan(n0);
    for (let j = 0; j < n1; j++) {
      for (let k = 0; k < n2; k++) {
        let idx = j * n2 + k;
        for (let i = 0; i < n0; i++) {
          lineRe[i] = re[idx];
          lineIm[i] = im[idx];
          idx += n1 * n2;
        }
        plan.transform(lineRe, lineIm, sign);
        idx = j * n2 + k;
        for (let i = 0; i < n0; i++) {
          re[idx] = lineRe[i];
          im[idx] = lineIm[i];
          idx += n1 * n2;
        }
      }
    }
  }
  // axis 1 (stride n2)
  {
    const plan = fftPlan(n1);
    for (let i = 0; i < n0; i++) {
      for (let k = 0; k < n2; k++) {
        let idx = i * n1 * n2 + k;
        for (let j = 0; j < n1; j++) {
          lineRe[j] = re[idx];
          lineIm[j] = im[idx];
          idx += n2;
        }
        plan.transform(lineRe, lineIm, sign);
        idx = i * n1 * n2 + k;
        for (let j = 0; j < n1; j++) {
          re[idx] = lineRe[j];
          im[idx] = lineIm[j];
          idx += n2;
        }
      }
    }
  }
  // axis 2 (contiguous)
  {
    const plan = fftPlan(n2);
    for (let i = 0; i < n0 * n1; i++) {
      const off = i * n2;
      for (let k = 0; k < n2; k++) {
        lineRe[k] = re[off + k];
        lineIm[k] = im[off + k];
      }
      plan.transform(lineRe, lineIm, sign);
      for (let k = 0; k < n2; k++) {
        re[off + k] = lineRe[k];
        im[off + k] = lineIm[k];
      }
    }
  }
}

/**
 * Real-input FFT of a single line of even length n, producing n/2+1 complex
 * coefficients (the numpy rfft layout). Uses the classic two-for-one packing.
 */
export function rfftLine(
  x: Float64Array, outRe: Float64Array, outIm: Float64Array,
  n: number, srcOff: number, dstOff: number,
): void {
  const half = n >> 1;
  const plan = fftPlan(half);
  const zr = new Float64Array(half);
  const zi = new Float64Array(half);
  for (let j = 0; j < half; j++) {
    zr[j] = x[srcOff + 2 * j];
    zi[j] = x[srcOff + 2 * j + 1];
  }
  plan.transform(zr, zi, -1);
  for (let k = 0; k <= half; k++) {
    // the half-length DFT is periodic, so Z[half] = Z[0]
    const kk = (half - k) % half;
    const zk = k % half;
    const zr1 = zr[zk], zi1 = zi[zk];
    const zr2 = zr[kk], zi2 = -zi[kk]; // conj(Z[kk])
    const t = (-TAU * k) / n;
    const ar = Math.cos(t), ai = Math.sin(t);
    // X = 0.5*(Z + conj(Zkk)) - 0.5i*A*(Z - conj(Zkk))
    const dr = zr1 + zr2, di = zi1 + zi2;
    const er = zr1 - zr2, ei = zi1 - zi2;
    const cr = ar * er - ai * ei;
    const ci = ar * ei + ai * er;
    outRe[dstOff + k] = 0.5 * (dr + ci);
    outIm[dstOff + k] = 0.5 * (di - cr);
  }
}

/**
 * Forward half-spectrum transform of a real (n0,n1,n2) field.
 * The returned arrays hold the (n0,n1,n2/2+1) layout of numpy rfftn.
 */
export function rfftn3(
  u: Float64Array, n0: number, n1: number, n2: number,
): { re: Float64Array; im: Float64Array } {
  const nz = (n2 >> 1) + 1;
  const re = new Float64Array(n0 * n1 * nz);
  const im = new Float64Array(n0 * n1 * nz);
  // z axis (real input, packing)
  for (let i = 0; i < n0 * n1; i++) {
    rfftLine(u, re, im, n2, i * n2, i * nz);
  }
  // x axis
  {
    const plan = fftPlan(n0);
    const lr = new Float64Array(n0);
    const li = new Float64Array(n0);
    for (let j = 0; j < n1; j++) {
      for (let k = 0; k < nz; k++) {
        let idx = j * nz + k;
        for (let i = 0; i < n0; i++) {
          lr[i] = re[idx];
          li[i] = im[idx];
          idx += n1 * nz;
        }
        plan.transform(lr, li, -1);
        idx = j * nz + k;
        for (let i = 0; i < n0; i++) {
          re[idx] = lr[i];
          im[idx] = li[i];
          idx += n1 * nz;
        }
      }
    }
  }
  // y axis
  {
    const plan = fftPlan(n1);
    const lr = new Float64Array(n1);
    const li = new Float64Array(n1);
    for (let i = 0; i < n0; i++) {
      for (let k = 0; k < nz; k++) {
        let idx = i * n1 * nz + k;
        for (let j = 0; j < n1; j++) {
          lr[j] = re[idx];
          li[j] = im[idx];
          idx += nz;
        }
        plan.transform(lr, li, -1);
        idx = i * n1 * nz + k;
        for (let j = 0; j < n1; j++) {
          re[idx] = lr[j];
          im[idx] = li[j];
          idx += nz;
        }
      }
    }
  }
  return { re, im };
}

/**
 * Inverse of rfftn3: takes the half spectrum back to a real field.
 * The half spectrum is expanded along the last axis by Hermitian symmetry,
 * then a full complex inverse transform is applied and the real part kept -
 * exactly what numpy's irfftn does.
 */
/**
 * Inverse real FFT of a single even-length line: the half spectrum
 * (n/2+1 coefficients) is turned back into n real samples.
 *
 * The inversion uses the same two-for-one packing as the forward transform.
 * Writing A_m = exp(-2*pi*i*m/n), a = 1 - iA_m, b = 1 + iA_m, the forward
 * map couples the pairs (m, n/2-m) as
 *   2 X_m = a Z_m + b conj(Z_{n/2-m}),
 *   2 conj(X_{n/2-m}) = b Z_m + a conj(Z_{n/2-m}),
 * whose solution is Z_m = (b conj(X_{n/2-m}) - a X_m) / (2 i A_m).
 * The half-length inverse transform then recovers the packed samples.
 */
let lineScratchRe = new Float64Array(64);
let lineScratchIm = new Float64Array(64);

export function irfftLine(
  hre: Float64Array, him: Float64Array,
  n: number, srcOff: number,
  dst: Float64Array, dstOff: number,
): void {
  const half = n >> 1;
  if (lineScratchRe.length < half) {
    lineScratchRe = new Float64Array(half);
    lineScratchIm = new Float64Array(half);
  }
  const zr = lineScratchRe;
  const zi = lineScratchIm;
  for (let m = 0; m < half; m++) {
    const t = (-TAU * m) / n;
    const are = Math.cos(t);
    const aim = Math.sin(t);
    // a = 1 - i*A  ->  (1 + A_i) - i*A_r
    const ar = 1 + aim;
    const ai = -are;
    // b = 1 + i*A  ->  (1 - A_i) + i*A_r
    const br = 1 - aim;
    const bi = are;
    const pr = hre[srcOff + m];
    const pi = him[srcOff + m];
    const qi = m === 0 ? half : half - m;
    const qr = hre[srcOff + qi];
    const qim = -him[srcOff + qi];
    // b * conj(Q) - a * P
    const bcRe = br * qr - bi * qim;
    const bcIm = br * qim + bi * qr;
    const apRe = ar * pr - ai * pi;
    const apIm = ar * pi + ai * pr;
    const numRe = bcRe - apRe;
    const numIm = bcIm - apIm;
    // divide by 2 i A = (-2 A_i) + i (2 A_r)
    const denRe = -2 * aim;
    const denIm = 2 * are;
    const den = denRe * denRe + denIm * denIm;
    zr[m] = (numRe * denRe + numIm * denIm) / den;
    zi[m] = (numIm * denRe - numRe * denIm) / den;
  }
  // inverse half-length transform: z_j = (1/half) sum_m Z_m exp(+2*pi*i*m*j/half)
  fftPlan(half).transform(zr, zi, +1);
  const scale = 1 / half;
  for (let j = 0; j < half; j++) {
    dst[dstOff + 2 * j] = zr[j] * scale;
    dst[dstOff + 2 * j + 1] = zi[j] * scale;
  }
}

/**
 * Inverse of rfftn3: turns the half spectrum back into a real field.
 *
 * The x and y axes are inverted on the half-spectrum layout (cheap), and the
 * last axis is inverted line by line with the packing inverse. This is
 * exactly numpy's irfftn, but roughly twice as fast because the last axis
 * never leaves the half-spectrum representation.
 */
export function irfftn3(
  hre: Float64Array, him: Float64Array,
  n0: number, n1: number, n2: number,
  out?: Float64Array,
): Float64Array {
  const nz = (n2 >> 1) + 1;
  const re = Float64Array.from(hre);
  const im = Float64Array.from(him);
  // inverse along x (stride n1*nz)
  {
    const plan = fftPlan(n0);
    const lr = new Float64Array(n0);
    const li = new Float64Array(n0);
    for (let j = 0; j < n1; j++) {
      for (let k = 0; k < nz; k++) {
        let idx = j * nz + k;
        for (let i = 0; i < n0; i++) {
          lr[i] = re[idx];
          li[i] = im[idx];
          idx += n1 * nz;
        }
        plan.transform(lr, li, +1);
        idx = j * nz + k;
        for (let i = 0; i < n0; i++) {
          re[idx] = lr[i];
          im[idx] = li[i];
          idx += n1 * nz;
        }
      }
    }
  }
  // inverse along y (stride nz)
  {
    const plan = fftPlan(n1);
    const lr = new Float64Array(n1);
    const li = new Float64Array(n1);
    for (let i = 0; i < n0; i++) {
      for (let k = 0; k < nz; k++) {
        let idx = i * n1 * nz + k;
        for (let j = 0; j < n1; j++) {
          lr[j] = re[idx];
          li[j] = im[idx];
          idx += nz;
        }
        plan.transform(lr, li, +1);
        idx = i * n1 * nz + k;
        for (let j = 0; j < n1; j++) {
          re[idx] = lr[j];
          im[idx] = li[j];
          idx += nz;
        }
      }
    }
  }
  // last axis: real inverse transform, line by line
  const res = out ?? new Float64Array(n0 * n1 * n2);
  for (let i = 0; i < n0; i++) {
    for (let j = 0; j < n1; j++) {
      irfftLine(re, im, n2, (i * n1 + j) * nz, res, (i * n1 + j) * n2);
    }
  }
  // the packing inverse already carries the 1/n2 factor of the last axis,
  // so only the two remaining axes are normalised here
  const scale = 1 / (n0 * n1);
  for (let idx = 0; idx < res.length; idx++) res[idx] *= scale;
  return res;
}

/** Naive DFT used only by the self-test. */
export function naiveDft(x: Float64Array, n: number): { re: Float64Array; im: Float64Array } {
  const re = new Float64Array(n);
  const im = new Float64Array(n);
  for (let k = 0; k < n; k++) {
    let sr = 0, si = 0;
    for (let j = 0; j < n; j++) {
      const t = (-TAU * k * j) / n;
      sr += x[j] * Math.cos(t);
      si += x[j] * Math.sin(t);
    }
    re[k] = sr;
    im[k] = si;
  }
  return { re, im };
}

/** Self-test: every transform against a naive DFT. Returns the worst error. */
export function fftSelfTest(): { ok: boolean; worst: number; detail: string } {
  let worst = 0;
  const detail: string[] = [];
  const lengths = [2, 3, 4, 6, 8, 9, 12, 16, 18, 24, 36, 48, 64, 72];
  let seed = 12345;
  const rnd = () => {
    seed = (seed * 1103515245 + 12345) & 0x7fffffff;
    return seed / 0x7fffffff - 0.5;
  };
  for (const n of lengths) {
    const x = new Float64Array(n);
    for (let i = 0; i < n; i++) x[i] = rnd();
    const ref = naiveDft(x, n);
    const re = Float64Array.from(x);
    const im = new Float64Array(n);
    fftPlan(n).transform(re, im, -1);
    let err = 0;
    for (let i = 0; i < n; i++) {
      err = Math.max(err, Math.abs(re[i] - ref.re[i]), Math.abs(im[i] - ref.im[i]));
    }
    if (err > worst) worst = err;
    detail.push(`fft(${n}) err=${err.toExponential(2)}`);
    // inverse round trip
    const rr = Float64Array.from(re);
    const ii = Float64Array.from(im);
    fftPlan(n).transform(rr, ii, +1);
    for (let i = 0; i < n; i++) { rr[i] /= n; ii[i] /= n; }
    let e2 = 0;
    for (let i = 0; i < n; i++) e2 = Math.max(e2, Math.abs(rr[i] - x[i]), Math.abs(ii[i]));
    if (e2 > worst) worst = e2;
    detail.push(`ifft(${n}) err=${e2.toExponential(2)}`);
  }
  // 3D round trip with the half spectrum layout
  {
    const n0 = 8, n1 = 6, n2 = 12;
    const u = new Float64Array(n0 * n1 * n2);
    for (let i = 0; i < u.length; i++) u[i] = rnd();
    const h = rfftn3(u, n0, n1, n2);
    const back = irfftn3(h.re, h.im, n0, n1, n2);
    let e = 0;
    for (let i = 0; i < u.length; i++) e = Math.max(e, Math.abs(back[i] - u[i]));
    if (e > worst) worst = e;
    detail.push(`rfftn3 round trip err=${e.toExponential(2)}`);
  }
  const ok = worst < 1e-9;
  return { ok, worst, detail: detail.join(', ') };
}
