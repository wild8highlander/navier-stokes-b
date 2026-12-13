/* ============================================================
   physics/fft — radix-2 Cooley–Tukey transforms
   Real, allocation-free and fast enough for a live browser solver.
   ============================================================ */

/** In-place 1D complex FFT. `inverse` applies the 1/n scaling. */
export function fft(re, im, n, inverse = false) {
  for (let i = 1, j = 0; i < n; i++) {
    let bit = n >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) {
      let t = re[i]; re[i] = re[j]; re[j] = t;
      t = im[i]; im[i] = im[j]; im[j] = t;
    }
  }
  const sign = inverse ? 1 : -1;
  for (let len = 2; len <= n; len <<= 1) {
    const ang = sign * 2 * Math.PI / len;
    const wr = Math.cos(ang), wi = Math.sin(ang);
    const half = len >> 1;
    for (let i = 0; i < n; i += len) {
      let cr = 1, ci = 0;
      for (let j = 0; j < half; j++) {
        const a = i + j, b = a + half;
        const vr = re[b] * cr - im[b] * ci;
        const vi = re[b] * ci + im[b] * cr;
        re[b] = re[a] - vr; im[b] = im[a] - vi;
        re[a] += vr; im[a] += vi;
        const ncr = cr * wr - ci * wi;
        ci = cr * wi + ci * wr; cr = ncr;
      }
    }
  }
  if (inverse) {
    const s = 1 / n;
    for (let i = 0; i < n; i++) { re[i] *= s; im[i] *= s; }
  }
}

/**
 * In-place ND transform over a flat array with the given strides.
 * `dims` are the axis lengths, `strides` the element strides.
 */
export function transformN(re, im, dims, strides, inverse = false, tmpR = null, tmpI = null) {
  const nd = dims.length;
  const total = dims.reduce((a, b) => a * b, 1);
  const tR = tmpR || new Float64Array(Math.max(...dims));
  const tI = tmpI || new Float64Array(Math.max(...dims));

  for (let axis = 0; axis < nd; axis++) {
    const n = dims[axis];
    const stride = strides[axis];
    const outer = total / (n * stride);
    const inner = stride;
    for (let o = 0; o < outer; o++) {
      for (let i = 0; i < inner; i++) {
        const base = o * n * stride + i;
        for (let k = 0; k < n; k++) {
          const idx = base + k * stride;
          tR[k] = re[idx]; tI[k] = im[idx];
        }
        fft(tR, tI, n, inverse);
        for (let k = 0; k < n; k++) {
          const idx = base + k * stride;
          re[idx] = tR[k]; im[idx] = tI[k];
        }
      }
    }
  }
}

/** 2D transform of an N×N field stored row-major (x = row, y = column). */
export function fft2(re, im, N, inverse = false) {
  transformN(re, im, [N, N], [N, 1], inverse);
}

/**
 * 3D transform of an N³ field stored with x fastest.
 * Three specialised passes (x contiguous, y strided by N, z strided by N²)
 * — measurably faster than the generic strided routine.
 */
export function fft3(re, im, N, inverse = false) {
  const tR = new Float64Array(N);
  const tI = new Float64Array(N);
  const N2 = N * N;

  // pass 1 — along x (contiguous)
  for (let i = 0; i < N2; i++) {
    const base = i * N;
    for (let k = 0; k < N; k++) { tR[k] = re[base + k]; tI[k] = im[base + k]; }
    fft(tR, tI, N, inverse);
    for (let k = 0; k < N; k++) { re[base + k] = tR[k]; im[base + k] = tI[k]; }
  }

  // pass 2 — along y (stride N)
  for (let z = 0; z < N; z++) {
    const zBase = z * N2;
    for (let x = 0; x < N; x++) {
      for (let k = 0; k < N; k++) { tR[k] = re[zBase + x + k * N]; tI[k] = im[zBase + x + k * N]; }
      fft(tR, tI, N, inverse);
      for (let k = 0; k < N; k++) { re[zBase + x + k * N] = tR[k]; im[zBase + x + k * N] = tI[k]; }
    }
  }

  // pass 3 — along z (stride N²)
  for (let y = 0; y < N; y++) {
    const yBase = y * N;
    for (let x = 0; x < N; x++) {
      for (let k = 0; k < N; k++) { tR[k] = re[yBase + x + k * N2]; tI[k] = im[yBase + x + k * N2]; }
      fft(tR, tI, N, inverse);
      for (let k = 0; k < N; k++) { re[yBase + x + k * N2] = tR[k]; im[yBase + x + k * N2] = tI[k]; }
    }
  }
}

/** Wavenumbers for a periodic box of length 2π. */
export function waveNumbers(N) {
  const k = new Float64Array(N);
  for (let i = 0; i < N; i++) k[i] = (i <= N / 2) ? i : i - N;
  return k;
}