/* dns_solver.js — the archived 32³ pseudo-spectral solver, shared by the
 * interactive 3-D laboratory (Cyclone_3D_lab/lab_3d).
 *
 * Part 1 (verbatim, byte-for-byte port of Cyclone_3D_lab/src/simulate_dns.py):
 *   3-D pseudo-spectral incompressible rotating Navier–Stokes on an f-plane,
 *   2/3 dealiasing, RK2 Heun + exact viscous integrating factor, and the
 *   adaptive phase-gyre BKM brake (ctrl / const_bkm / pulsed_bkm).
 *   Every pinned constant is carried over verbatim:
 *     f* = 1/Ro, nu = 1/Re, c_bkm = 3.2, pulsed window [0.75, 2.15] (edge 0.15),
 *     gate = clip((|w| - 0.52*c_bkm)/(0.48*c_bkm + 1e-8), 0, 1),
 *     a_defl = 0.18*(1 + 0.15*min(f*, 4)), a_brake = 0.14*max(1, |w|_inf/c_bkm),
 *     F = -g*gate*(a_brake*u + a_defl*(z_hat x w)), gyre_power = -<u.F>,
 *     I_BKM = int |w|_inf dt (trapezoid), R_eps = (eps_nu + eps_gyre)/ctrl.eps_nu.
 *   theta_b = arcsin(1/(4*pi + 2*sqrt(3))) — the universal phase-gyroscope angle.
 *
 * Part 2 (added for lab_3d): a Web-Worker shell that steps the solver off the
 *   main thread, exports the physical-space vorticity field (|w|, w_z) as an
 *   RG32F volume for the WebGL2 raymarcher, and advects Lagrangian tracer
 *   particles through the very same velocity field (RK2, periodic box).
 */
'use strict';
/* dns_solver.js — faithful JS port of Cyclone_3D_lab/src/simulate_dns.py
 * 3D pseudo-spectral incompressible rotating Navier–Stokes on an f-plane,
 * grid N³ (2/3-dealiased), RK2 Heun + exact viscous integrating factor,
 * adaptive phase-gyre BKM brake (ctrl / const_bkm / pulsed_bkm).
 * Every constant and every accumulation order mirrors the Python original:
 *   f* = 1/Ro, ν = 1/Re, c_bkm = 3.2, pulsed window [0.75, 2.15] (edge 0.15),
 *   gate = clip((|ω| − 0.52·c_bkm)/(0.48·c_bkm + 1e-8), 0, 1),
 *   α_defl = 0.18·(1 + 0.15·min(f*, 4)), α_brake = 0.14·max(1, ‖ω‖∞/c_bkm),
 *   F = −g·gate·(α_brake·u + α_defl·(ẑ×ω)), gyre_power = −⟨u·F⟩,
 *   I_BKM = ∫‖ω‖∞ dt (trapezoid), R_ε = (eps_nu + eps_gyre)/ctrl.eps_nu.
 */
'use strict';

// ---------------- radix-2 complex FFT ----------------
function makeFFT(N) {
  const levels = Math.round(Math.log2(N));
  if (1 << levels !== N) throw new Error('FFT size must be a power of two');
  const rev = new Uint32Array(N);
  for (let i = 0; i < N; i++) {
    let r = 0, x = i;
    for (let j = 0; j < levels; j++) { r = (r << 1) | (x & 1); x >>= 1; }
    rev[i] = r;
  }
  const cosT = new Float64Array(N / 2), sinT = new Float64Array(N / 2);
  for (let i = 0; i < N / 2; i++) {
    cosT[i] = Math.cos(2.0 * Math.PI * i / N);
    sinT[i] = Math.sin(2.0 * Math.PI * i / N);
  }
  function fft(re, im, inverse) {
    for (let i = 0; i < N; i++) {
      const j = rev[i];
      if (j > i) {
        let t = re[i]; re[i] = re[j]; re[j] = t;
        t = im[i]; im[i] = im[j]; im[j] = t;
      }
    }
    for (let size = 2; size <= N; size *= 2) {
      const half = size / 2, step = N / size;
      for (let base = 0; base < N; base += size) {
        for (let j = base, k = 0; j < base + half; j++, k += step) {
          const l = j + half;
          const c = cosT[k], s = inverse ? sinT[k] : -sinT[k];
          const tre = re[l] * c - im[l] * s;
          const tim = re[l] * s + im[l] * c;
          re[l] = re[j] - tre; im[l] = im[j] - tim;
          re[j] += tre; im[j] += tim;
        }
      }
    }
    if (inverse) {
      const s = 1.0 / N;
      for (let i = 0; i < N; i++) { re[i] *= s; im[i] *= s; }
    }
  }
  return fft;
}

// ---------------- solver ----------------
function makeSolver(N) {
  const N3 = N * N * N;
  const fft = makeFFT(N);
  const k1 = new Float64Array(N);
  for (let i = 0; i < N; i++) k1[i] = i < N / 2 ? i : i - N;  // np.fft.fftfreq(N, d=1/N)
  const kmax = N / 3.0;
  // pinned Phase-Gyre Atlas constants (real_gyre.py L13-14):
  //   b   = 1/(4π + 2√3) = 0.06238119412102824
  //   θ_b = arcsin(b)    = 3.5765013142837216° — the phase-gyroscope deflection window
  const THETA_B = Math.asin(1.0 / (4.0 * Math.PI + 2.0 * Math.sqrt(3.0)));
  const cosTB = Math.cos(THETA_B), sinTB = Math.sin(THETA_B);
  const k1x = new Float64Array(N3), k1y = new Float64Array(N3), k1z = new Float64Array(N3);
  const k2 = new Float64Array(N3), kmag = new Float64Array(N3);
  const dealias = new Uint8Array(N3);
  for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) for (let k = 0; k < N; k++) {
    const idx = i * N * N + j * N + k;
    const kx = k1[i], ky = k1[j], kz = k1[k];
    k1x[idx] = kx; k1y[idx] = ky; k1z[idx] = kz;
    k2[idx] = kx * kx + ky * ky + kz * kz;
    kmag[idx] = Math.sqrt(k2[idx]);
    dealias[idx] = (Math.abs(kx) <= kmax && Math.abs(ky) <= kmax && Math.abs(kz) <= kmax) ? 1 : 0;
  }

  const mkField = () => ({ re: new Float64Array(N3), im: new Float64Array(N3) });
  const mk3 = () => [mkField(), mkField(), mkField()];
  const copy3 = (a) => [ { re: a[0].re.slice(), im: a[0].im.slice() },
                         { re: a[1].re.slice(), im: a[1].im.slice() },
                         { re: a[2].re.slice(), im: a[2].im.slice() } ];

  const tre = new Float64Array(N), tim = new Float64Array(N);
  function transform3(f, inverse) {
    const nc = f.length;
    for (let j = 0; j < N; j++) for (let k = 0; k < N; k++) {
      const off = j * N + k;
      for (let c = 0; c < nc; c++) {
        const re = f[c].re, im = f[c].im;
        for (let i = 0; i < N; i++) { const id = i * N * N + off; tre[i] = re[id]; tim[i] = im[id]; }
        fft(tre, tim, inverse);
        for (let i = 0; i < N; i++) { const id = i * N * N + off; re[id] = tre[i]; im[id] = tim[i]; }
      }
    }
    for (let i = 0; i < N; i++) for (let k = 0; k < N; k++) {
      const base = i * N * N + k;
      for (let c = 0; c < nc; c++) {
        const re = f[c].re, im = f[c].im;
        for (let j = 0; j < N; j++) { const id = base + j * N; tre[j] = re[id]; tim[j] = im[id]; }
        fft(tre, tim, inverse);
        for (let j = 0; j < N; j++) { const id = base + j * N; re[id] = tre[j]; im[id] = tim[j]; }
      }
    }
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
      const base = i * N * N + j * N;
      for (let c = 0; c < nc; c++) {
        const re = f[c].re, im = f[c].im;
        for (let k = 0; k < N; k++) { tre[k] = re[base + k]; tim[k] = im[base + k]; }
        fft(tre, tim, inverse);
        for (let k = 0; k < N; k++) { re[base + k] = tre[k]; im[base + k] = tim[k]; }
      }
    }
  }
  const fftn3 = (f) => transform3(f, false);
  const ifftn3 = (f) => transform3(f, true);

  function projectSolenoidal(f) {
    for (let idx = 0; idx < N3; idx++) {
      const inv = k2[idx] === 0 ? 1.0 : 1.0 / k2[idx];   // k2_safe; origin mode zeroed below
      const kdr = k1x[idx] * f[0].re[idx] + k1y[idx] * f[1].re[idx] + k1z[idx] * f[2].re[idx];
      const kdi = k1x[idx] * f[0].im[idx] + k1y[idx] * f[1].im[idx] + k1z[idx] * f[2].im[idx];
      const kv = [k1x[idx], k1y[idx], k1z[idx]];
      for (let c = 0; c < 3; c++) {
        f[c].re[idx] -= kv[c] * kdr * inv;
        f[c].im[idx] -= kv[c] * kdi * inv;
      }
    }
    for (let c = 0; c < 3; c++) { f[c].re[0] = 0.0; f[c].im[0] = 0.0; }
  }

  function curlHat(uh, wh) {
    for (let idx = 0; idx < N3; idx++) {
      const kx = k1x[idx], ky = k1y[idx], kz = k1z[idx];
      // ω = i k × u:  Re(i·k·û) = −k·Im(û),  Im(i·k·û) = +k·Re(û)
      wh[0].re[idx] = -(ky * uh[2].im[idx] - kz * uh[1].im[idx]);
      wh[0].im[idx] =  (ky * uh[2].re[idx] - kz * uh[1].re[idx]);
      wh[1].re[idx] = -(kz * uh[0].im[idx] - kx * uh[2].im[idx]);
      wh[1].im[idx] =  (kz * uh[0].re[idx] - kx * uh[2].re[idx]);
      wh[2].re[idx] = -(kx * uh[1].im[idx] - ky * uh[0].im[idx]);
      wh[2].im[idx] =  (kx * uh[1].re[idx] - ky * uh[0].re[idx]);
    }
  }

  // exact port of init_cyclone_anticyclone (asymmetry_ratio = 1.22)
  function initDipole() {
    const asymmetryRatio = 1.22;
    const TWO_PI = 2.0 * Math.PI;
    const dx0 = TWO_PI / N;
    const u = new Float64Array(N3), v = new Float64Array(N3), w = new Float64Array(N3);
    const rc = 0.72, ra = 0.88;
    const gammaC = 1.65 * asymmetryRatio, gammaA = 1.65;
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) for (let k = 0; k < N; k++) {
      const idx = i * N * N + j * N + k;
      const x = i * dx0, y = j * dx0, z = k * dx0;
      const tiltX = 0.22 * Math.sin(z), tiltY = 0.16 * Math.cos(z);
      const vertEnv = 0.78 + 0.22 * Math.cos(z - 0.6);
      const xc = 2.15 + tiltX, yc = 3.14 + tiltY;
      const dxc = (((x - xc + Math.PI) % TWO_PI) + TWO_PI) % TWO_PI - Math.PI;
      const dyc = (((y - yc + Math.PI) % TWO_PI) + TWO_PI) % TWO_PI - Math.PI;
      const r2c = dxc * dxc + dyc * dyc;
      const psiC = -gammaC * Math.exp(-r2c / (2.0 * rc * rc));
      const xa = 4.15 - 0.7 * tiltX, ya = 3.14 - 0.5 * tiltY;
      const dxa = (((x - xa + Math.PI) % TWO_PI) + TWO_PI) % TWO_PI - Math.PI;
      const dya = (((y - ya + Math.PI) % TWO_PI) + TWO_PI) % TWO_PI - Math.PI;
      const r2a = dxa * dxa + dya * dya;
      const psiA = gammaA * Math.exp(-r2a / (2.0 * ra * ra));
      const uC = (dyc / (rc * rc)) * psiC, vC = -(dxc / (rc * rc)) * psiC;
      const uA = (dya / (ra * ra)) * psiA, vA = -(dxa / (ra * ra)) * psiA;
      u[idx] = (uC + uA) * vertEnv;
      v[idx] = (vC + vA) * vertEnv;
      w[idx] = 0.42 * (Math.exp(-r2c / (2.0 * 0.85 * 0.85)) - 0.78 * Math.exp(-r2a / (2.0 * 1.05 * 1.05))) * Math.sin(z);
      u[idx] += 0.14 * Math.sin(2.0 * y) * Math.cos(z);
      v[idx] += 0.14 * Math.sin(2.0 * x) * Math.sin(z);
      w[idx] += 0.10 * Math.cos(2.0 * x) * Math.sin(2.0 * y);
    }
    const uh = mk3();
    uh[0].re.set(u); uh[1].re.set(v); uh[2].re.set(w);
    fftn3(uh);
    for (let idx = 0; idx < N3; idx++) {
      if (!dealias[idx]) for (let c = 0; c < 3; c++) { uh[c].re[idx] = 0; uh[c].im[idx] = 0; }
    }
    projectSolenoidal(uh);
    const ur = [ { re: uh[0].re.slice(), im: uh[0].im.slice() },
                 { re: uh[1].re.slice(), im: uh[1].im.slice() },
                 { re: uh[2].re.slice(), im: uh[2].im.slice() } ];
    ifftn3(ur);
    let sum2 = 0.0;
    for (let idx = 0; idx < N3; idx++) {
      sum2 += ur[0].re[idx] * ur[0].re[idx] + ur[1].re[idx] * ur[1].re[idx] + ur[2].re[idx] * ur[2].re[idx];
    }
    const E0 = 0.5 * sum2 / N3;
    const scale = Math.sqrt(0.50 / E0);
    for (let c = 0; c < 3; c++) for (let idx = 0; idx < N3; idx++) { uh[c].re[idx] *= scale; uh[c].im[idx] *= scale; }
    return uh;
  }

  // velocity-space RHS: u×ω (rotational form) + Coriolis + phase-gyre brake
  // ur, wr are the REAL velocity/vorticity fields (already transformed)
  function evalRhs(ur, wr, fCor, gCoeff, mode, t, tOn, tOff) {
    let gEff = 0.0;
    if (mode === 'const_bkm' || mode === 'b_gyre') gEff = gCoeff;
    else if (mode === 'pulsed_bkm' && t >= tOn && t <= tOff) {
      const edge = 0.15;
      const rampIn = Math.min(Math.max((t - tOn) / edge, 0.0), 1.0);
      const rampOut = Math.min(Math.max((tOff - t) / edge, 0.0), 1.0);
      gEff = gCoeff * Math.min(rampIn, rampOut);
    }
    const cbkm = 3.2;
    let wmax = 0.0;
    for (let idx = 0; idx < N3; idx++) {
      const m = Math.sqrt(wr[0].re[idx] ** 2 + wr[1].re[idx] ** 2 + wr[2].re[idx] ** 2);
      if (m > wmax) wmax = m;
    }
    const alphaDefl = 0.18 * (1.0 + 0.15 * Math.min(fCor, 4.0));
    const alphaBrake = 0.14 * Math.max(1.0, wmax / cbkm);
    const rhs = mk3();
    let gyreSum = 0.0;
    const brakeOn = gEff > 1e-6;
    const gateDenom = 0.48 * cbkm + 1e-8;
    const bPhase = mode === 'b_gyre';  // P33EN phase-gyroscope deflection with the pinned θ_b
    let brakeFx = 0.0, brakeFy = 0.0, gated = 0;
    for (let idx = 0; idx < N3; idx++) {
      const ux = ur[0].re[idx], uy = ur[1].re[idx], uz = ur[2].re[idx];
      const wx = wr[0].re[idx], wy = wr[1].re[idx], wz = wr[2].re[idx];
      let r0 = uy * wz - uz * wy + fCor * uy;   // (u×ω)_x + f·v
      let r1 = uz * wx - ux * wz - fCor * ux;   // (u×ω)_y − f·u
      let r2 = ux * wy - uy * wx;               // (u×ω)_z
      if (brakeOn) {
        const wmag = Math.sqrt(wx * wx + wy * wy + wz * wz);
        const gate = Math.min(Math.max((wmag - 0.52 * cbkm) / gateDenom, 0.0), 1.0);
        if (gate > 0.0) {
          const common = -gEff * gate;
          let drag0 = ux, drag1 = uy, drag2 = uz;
          if (bPhase) {
            // B_θ[u] = u_∥ + u_⊥·cosθ_b + (ẑ×u_⊥)·sinθ_b,  u_∥ = ((u·ω)/|ω|²)·ω
            const udotw = (ux * wx + uy * wy + uz * wz) / (wmag * wmag);
            const px = ux - wx * udotw, py = uy - wy * udotw, pz = uz - wz * udotw;
            drag0 = wx * udotw + px * cosTB - py * sinTB;
            drag1 = wy * udotw + py * cosTB + px * sinTB;
            drag2 = wz * udotw + pz * cosTB;
          }
          const fg0 = common * (alphaBrake * drag0 + alphaDefl * (-wy));
          const fg1 = common * (alphaBrake * drag1 + alphaDefl * (+wx));
          const fg2 = common * (alphaBrake * drag2);
          r0 += fg0; r1 += fg1; r2 += fg2;
          gyreSum += ux * fg0 + uy * fg1 + uz * fg2;
          brakeFx += fg0; brakeFy += fg1; gated++;
        }
      }
      rhs[0].re[idx] = r0; rhs[1].re[idx] = r1; rhs[2].re[idx] = r2;
    }
    const gyrePower = brakeOn ? -gyreSum / N3 : 0.0;
    const brakeDiag = brakeOn ? { fx: brakeFx / N3, fy: brakeFy / N3, gateFrac: gated / N3 } : null;
    return { rhs, gyrePower, gEff, wmax, brakeDiag };
  }

  // QR invariants at a spectral state (Q = −½Tr(A²), R = −det(A)) — full field
  function computeQR(uh) {
    // A[i][j] = ∂u_i/∂x_j = Re(ifft(i k_j û_i))
    const A = [];
    for (let i = 0; i < 3; i++) {
      A.push([]);
      for (let j = 0; j < 3; j++) {
        const f = mkField();
        for (let idx = 0; idx < N3; idx++) {
          const k = [k1x[idx], k1y[idx], k1z[idx]][j];
          // i·k·û → re: −k·Im, im: k·Re
          f.re[idx] = -k * uh[i].im[idx];
          f.im[idx] =  k * uh[i].re[idx];
        }
        ifftn3([f]);
        A[i].push(f.re);  // real part in .re
      }
    }
    const Q = new Float64Array(N3), R = new Float64Array(N3);
    for (let idx = 0; idx < N3; idx++) {
      let trA2 = 0.0;
      for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) trA2 += A[i][j][idx] * A[j][i][idx];
      const a00 = A[0][0][idx], a01 = A[0][1][idx], a02 = A[0][2][idx];
      const a10 = A[1][0][idx], a11 = A[1][1][idx], a12 = A[1][2][idx];
      const a20 = A[2][0][idx], a21 = A[2][1][idx], a22 = A[2][2][idx];
      const detA = a00 * (a11 * a22 - a12 * a21) - a01 * (a10 * a22 - a12 * a20) + a02 * (a10 * a21 - a11 * a20);
      Q[idx] = -0.5 * trA2;
      R[idx] = -detA;
    }
    return { Q, R };
  }

  // shell energy spectrum E(k), k = 1..N/2 (formula carried verbatim)
  function energySpectrum(uh) {
    const kInt = new Int16Array(N3);
    for (let idx = 0; idx < N3; idx++) kInt[idx] = Math.round(kmag[idx]);
    const kMax = N >> 1;
    const ks = [], Ek = [];
    const norm = 0.5 / Math.pow(N, 6);
    for (let k = 1; k <= kMax; k++) {
      let s = 0.0;
      for (let idx = 0; idx < N3; idx++) {
        if (kInt[idx] === k) {
          s += uh[0].re[idx] * uh[0].re[idx] + uh[0].im[idx] * uh[0].im[idx]
             + uh[1].re[idx] * uh[1].re[idx] + uh[1].im[idx] * uh[1].im[idx]
             + uh[2].re[idx] * uh[2].re[idx] + uh[2].im[idx] * uh[2].im[idx];
        }
      }
      ks.push(k); Ek.push(s * norm);
    }
    return { ks, Ek };
  }


  // ======================= the Taylor-Green family ========================
  // The pulsed BKM study of Pulsed_BKM_study: the Taylor-Green vortex
  // u = (sin X cos Y cos Z, -cos X sin Y cos Z, 0) on the 32^3 pseudo-spectral
  // grid, integrated with RK4 (no Coriolis term) and tamed by the phase
  // gyroscope B_theta: at every archived sample the velocity is rotated by
  // gain * theta_b about the LOCAL vorticity axis when the trigger metric
  // grows (||w||_inf for the "bkm" protocol, Omega for "enstrophy").
  // The port mirrors Pulsed_BKM_study/src/run_bkm_sweep.py exactly:
  //   uh   = leray(fft(u0)) * dealias
  //   rhs  = leray(fft(u x w) * dealias) - nu * k^2 * uh
  //   kick = leray(fft(apply_B(u, gain * theta_b))) * dealias
  function initTaylorGreen() {
    const u = new Float64Array(N3), v = new Float64Array(N3), w = new Float64Array(N3);
    const dx = 2.0 * Math.PI / N;
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) for (let k = 0; k < N; k++) {
      const idx = i * N * N + j * N + k;
      const X = i * dx, Y = j * dx, Z = k * dx;
      u[idx] = Math.sin(X) * Math.cos(Y) * Math.cos(Z);
      v[idx] = -Math.cos(X) * Math.sin(Y) * Math.cos(Z);
      w[idx] = 0.0;
    }
    const uh = mk3();
    uh[0].re.set(u); uh[1].re.set(v); uh[2].re.set(w);
    fftn3(uh);
    for (let idx = 0; idx < N3; idx++) {
      if (!dealias[idx]) for (let c = 0; c < 3; c++) { uh[c].re[idx] = 0; uh[c].im[idx] = 0; }
    }
    projectSolenoidal(uh);
    return uh;
  }

  // u + s*b in spectral space
  function axpy3(a, b, s) {
    const out = mk3();
    for (let c = 0; c < 3; c++) for (let idx = 0; idx < N3; idx++) {
      out[c].re[idx] = a[c].re[idx] + s * b[c].re[idx];
      out[c].im[idx] = a[c].im[idx] + s * b[c].im[idx];
    }
    return out;
  }

  // the archive's rhs_hat: leray(fft(u x w) * dealias) - nu k^2 uh
  function rhsTG(uh, nu) {
    const uhD = mk3();
    for (let c = 0; c < 3; c++) for (let idx = 0; idx < N3; idx++) {
      const d = dealias[idx] ? 1 : 0;
      uhD[c].re[idx] = uh[c].re[idx] * d;
      uhD[c].im[idx] = uh[c].im[idx] * d;
    }
    const u = copy3(uhD); ifftn3(u);
    const wh = mk3(); curlHat(uhD, wh);
    const w = copy3(wh); ifftn3(w);
    const nl = mk3();
    for (let idx = 0; idx < N3; idx++) {
      const u0 = u[0].re[idx], u1 = u[1].re[idx], u2 = u[2].re[idx];
      const w0 = w[0].re[idx], w1 = w[1].re[idx], w2 = w[2].re[idx];
      nl[0].re[idx] = u1 * w2 - u2 * w1;
      nl[1].re[idx] = u2 * w0 - u0 * w2;
      nl[2].re[idx] = u0 * w1 - u1 * w0;
    }
    fftn3(nl);
    for (let idx = 0; idx < N3; idx++) {
      if (!dealias[idx]) for (let c = 0; c < 3; c++) { nl[c].re[idx] = 0; nl[c].im[idx] = 0; }
    }
    projectSolenoidal(nl);
    for (let c = 0; c < 3; c++) for (let idx = 0; idx < N3; idx++) {
      nl[c].re[idx] -= nu * k2[idx] * uh[c].re[idx];
      nl[c].im[idx] -= nu * k2[idx] * uh[c].im[idx];
    }
    return nl;
  }

  function rk4TG(uh, dt, nu) {
    const k1 = rhsTG(uh, nu);
    const k2 = rhsTG(axpy3(uh, k1, 0.5 * dt), nu);
    const k3 = rhsTG(axpy3(uh, k2, 0.5 * dt), nu);
    const k4 = rhsTG(axpy3(uh, k3, dt), nu);
    const out = mk3();
    for (let c = 0; c < 3; c++) for (let idx = 0; idx < N3; idx++) {
      out[c].re[idx] = uh[c].re[idx] + (dt / 6.0) * (k1[c].re[idx] + 2 * k2[c].re[idx] + 2 * k3[c].re[idx] + k4[c].re[idx]);
      out[c].im[idx] = uh[c].im[idx] + (dt / 6.0) * (k1[c].im[idx] + 2 * k2[c].im[idx] + 2 * k3[c].im[idx] + k4[c].im[idx]);
    }
    return out;
  }

  // apply_B: rotate u about the local vorticity axis by theta
  function applyBRotation(uh, theta) {
    const u = copy3(uh); ifftn3(u);
    const wh = mk3(); curlHat(uh, wh);
    const w = copy3(wh); ifftn3(w);
    const out = mk3();
    const ct = Math.cos(theta), st = Math.sin(theta);
    for (let idx = 0; idx < N3; idx++) {
      const u0 = u[0].re[idx], u1 = u[1].re[idx], u2 = u[2].re[idx];
      const w0 = w[0].re[idx], w1 = w[1].re[idx], w2 = w[2].re[idx];
      const wm = Math.sqrt(w0 * w0 + w1 * w1 + w2 * w2);
      let ax = 0, ay = 0, az = 0, th = 0;
      if (wm > 1e-30) { ax = w0 / wm; ay = w1 / wm; az = w2 / wm; th = theta; }
      const dot = u0 * ax + u1 * ay + u2 * az;
      const p0 = u0 - ax * dot, p1 = u1 - ay * dot, p2 = u2 - az * dot;
      const c0 = ay * p2 - az * p1, c1 = az * p0 - ax * p2, c2 = ax * p1 - ay * p0;
      out[0].re[idx] = p0 * ct + c0 * st + ax * dot;
      out[1].re[idx] = p1 * ct + c1 * st + ay * dot;
      out[2].re[idx] = p2 * ct + c2 * st + az * dot;
    }
    fftn3(out);
    for (let idx = 0; idx < N3; idx++) {
      if (!dealias[idx]) for (let c = 0; c < 3; c++) { out[c].re[idx] = 0; out[c].im[idx] = 0; }
    }
    projectSolenoidal(out);
    return out;
  }

  // the symmetric 3x3 eigen solver (closed form) — the archive uses numpy's
  // eigh on the strain tensor; this is the analytic equivalent
  function symEig3(a00, a01, a02, a11, a12, a22) {
    const p1 = a01 * a01 + a02 * a02 + a12 * a12;
    const q = (a00 + a11 + a22) / 3.0;
    if (p1 === 0) {
      const d = [a00, a11, a22].sort(function (x, y) { return x - y; });
      return [d[2], d[1], d[0]];
    }
    const p2 = (a00 - q) * (a00 - q) + (a11 - q) * (a11 - q) + (a22 - q) * (a22 - q) + 2 * p1;
    const p = Math.sqrt(p2 / 6.0);
    const b00 = (a00 - q) / p, b11 = (a11 - q) / p, b22 = (a22 - q) / p;
    const b01 = a01 / p, b02 = a02 / p, b12 = a12 / p;
    let det = b00 * (b11 * b22 - b12 * b12) - b01 * (b01 * b22 - b12 * b02) + b02 * (b01 * b12 - b11 * b02);
    det = Math.max(-1, Math.min(1, det / 2.0));
    const phi = Math.acos(det) / 3.0;
    const e1 = q + 2 * p * Math.cos(phi);
    const e3 = q + 2 * p * Math.cos(phi + 2.0 * Math.PI / 3.0);
    const e2 = 3 * q - e1 - e3;
    return [e1, e2, e3];
  }

  function cross3(a, b) {
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
  }

  // the eigenvector of S for a given eigenvalue (the middle one = e2)
  function eigVec(a00, a01, a02, a11, a12, a22, lam) {
    const r0 = [a00 - lam, a01, a02];
    const r1 = [a01, a11 - lam, a12];
    const r2 = [a02, a12, a22 - lam];
    const cands = [cross3(r0, r1), cross3(r0, r2), cross3(r1, r2)];
    for (let i = 0; i < cands.length; i++) {
      const v = cands[i];
      const n = Math.sqrt(v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
      if (n > 1e-12) return [v[0] / n, v[1] / n, v[2] / n];
    }
    return [0, 0, 0];
  }

  // mean |cos| between w_hat and the intermediate strain axis e2
  // (the archive's alignment_pdfs "e2" mean_abs_cos)
  function alignE2(ur, wr) {
    const G = [];
    for (let i = 0; i < 3; i++) {
      G.push([]);
      for (let j = 0; j < 3; j++) {
        const f = mkField();
        for (let idx = 0; idx < N3; idx++) {
          const k = j === 0 ? k1x[idx] : (j === 1 ? k1y[idx] : k1z[idx]);
          f.re[idx] = -k * ur[i].im[idx];
          f.im[idx] = k * ur[i].re[idx];
        }
        ifftn3([f]);
        G[i].push(f.re);
      }
    }
    // rms of |w| for the mask
    let sum2 = 0;
    for (let idx = 0; idx < N3; idx++) {
      const a = wr[0].re[idx], b = wr[1].re[idx], c = wr[2].re[idx];
      sum2 += a * a + b * b + c * c;
    }
    const wrms = Math.sqrt(sum2 / N3);
    const thr = 0.2 * wrms;
    let acc = 0, cnt = 0;
    for (let idx = 0; idx < N3; idx++) {
      const a = wr[0].re[idx], b = wr[1].re[idx], c = wr[2].re[idx];
      const wm = Math.sqrt(a * a + b * b + c * c);
      if (wm <= thr) continue;
      const S00 = 0.5 * (G[0][0][idx] + G[0][0][idx]);
      const S01 = 0.5 * (G[0][1][idx] + G[1][0][idx]);
      const S02 = 0.5 * (G[0][2][idx] + G[2][0][idx]);
      const S11 = 0.5 * (G[1][1][idx] + G[1][1][idx]);
      const S12 = 0.5 * (G[1][2][idx] + G[2][1][idx]);
      const S22 = 0.5 * (G[2][2][idx] + G[2][2][idx]);
      const ev = symEig3(S00, S01, S02, S11, S12, S22);
      const e2 = eigVec(S00, S01, S02, S11, S12, S22, ev[1]);
      const wn0 = a / wm, wn1 = b / wm, wn2 = c / wm;
      acc += Math.abs(wn0 * e2[0] + wn1 * e2[1] + wn2 * e2[2]);
      cnt++;
    }
    return cnt ? acc / cnt : null;
  }

  return { N, N3, k2, kmag, dealias, THETA_B, mk3, mkField, copy3, fftn3, ifftn3,
           projectSolenoidal, curlHat, initDipole, evalRhs, computeQR, energySpectrum,
           initTaylorGreen, rhsTG, rk4TG, applyBRotation, alignE2, axpy3 };
}

// ---------------- createRun: incremental stepper (live lab) ----------------
function createRun(solver, opts) {
  if ((opts.family || 'dipole') === 'taylor_green') return createRunTG(solver, opts);
  const { Ro, Re, mode, gCoeff = 1.0, T = 4.0, dt = 0.025, tOn = 0.75, tOff = 2.15 } = opts;
  const N3 = solver.N3;
  const fCor = 1.0 / Ro, nu = 1.0 / Re;
  const nsteps = Math.round(T / dt);
  const uHat = solver.initDipole();
  const wHat = solver.mk3();
  const ur = solver.mk3(), wr = solver.mk3();
  const viscHalf = new Float64Array(N3);
  for (let idx = 0; idx < N3; idx++) viscHalf[idx] = Math.exp(-nu * solver.k2[idx] * dt);

  const hists = { t: [], E: [], Omega: [], wmax: [], I_BKM: [], cyc: [], anti: [], asym: [], eps_nu: [], g_eff: [] };
  const st = {
    Ro, Re, mode, fCor, nu, nsteps, dt, tOn, tOff,
    step: 0, t: 0.0, done: false, hists,
    ibkm: 0.0, epsNuCum: 0.0, epsGyreCum: 0.0,
    peakOmega: -1.0, peakT: 0.0, peakUHat: null, summary: null,
    // live fields (physical space) refreshed by stepOnce for rendering
    ur, wr, uHat, wHat,
  };

  st.stepOnce = function () {
    if (st.done) return;
    const step = st.step, t = step * dt;
    st.t = t;
    // metrics: ω = curl(u) in spectral space, both fields to physical space
    solver.curlHat(uHat, wHat);
    for (let c = 0; c < 3; c++) { ur[c].re.set(uHat[c].re); ur[c].im.set(uHat[c].im); }
    for (let c = 0; c < 3; c++) { wr[c].re.set(wHat[c].re); wr[c].im.set(wHat[c].im); }
    solver.ifftn3(ur); solver.ifftn3(wr);
    let E = 0.0, Om2 = 0.0, cyc = -Infinity, wzMin = Infinity;
    for (let idx = 0; idx < N3; idx++) {
      const u0 = ur[0].re[idx], u1 = ur[1].re[idx], u2 = ur[2].re[idx];
      const w0 = wr[0].re[idx], w1 = wr[1].re[idx], w2 = wr[2].re[idx];
      E += u0 * u0 + u1 * u1 + u2 * u2;
      Om2 += w0 * w0 + w1 * w1 + w2 * w2;
      if (w2 > cyc) cyc = w2;
      if (w2 < wzMin) wzMin = w2;
    }
    E = 0.5 * E / N3;
    const Omega = 0.5 * Om2 / N3;
    let wmax = 0.0;
    for (let idx = 0; idx < N3; idx++) {
      const m = Math.sqrt(wr[0].re[idx] ** 2 + wr[1].re[idx] ** 2 + wr[2].re[idx] ** 2);
      if (m > wmax) wmax = m;
    }
    const anti = Math.abs(wzMin);  // python: abs(np.min(wz)) — anticyclone strength
    const asym = cyc / Math.max(anti, 1e-8);
    const epsNu = 2.0 * nu * Omega;
    if (step > 0) {
      st.ibkm += 0.5 * (hists.wmax[hists.wmax.length - 1] + wmax) * dt;
      st.epsNuCum += 0.5 * (hists.eps_nu[hists.eps_nu.length - 1] + epsNu) * dt;
    }
    if (Omega > st.peakOmega) { st.peakOmega = Omega; st.peakT = t; st.peakUHat = solver.copy3(uHat); }
    // gyre power at the CURRENT state (python: steps ≥ 1, incl. the final one)
    let gpNow = 0.0, gEffNow = 0.0;
    if (step > 0) {
      const r = solver.evalRhs(ur, wr, fCor, gCoeff, mode, t, tOn, tOff);
      gpNow = r.gyrePower; gEffNow = r.gEff;
      st.brakeDiag = r.brakeDiag;  // {fx, fy, gateFrac} — θ_b dial, live
      st.epsGyreCum += gpNow * dt;
    }
    hists.t.push(Math.round(t * 10000) / 10000);
    hists.E.push(Math.round(E * 100000) / 100000);
    hists.Omega.push(Math.round(Omega * 100000) / 100000);
    hists.wmax.push(Math.round(wmax * 100000) / 100000);
    hists.I_BKM.push(Math.round(st.ibkm * 100000) / 100000);
    hists.cyc.push(Math.round(cyc * 100000) / 100000);
    hists.anti.push(Math.round(anti * 100000) / 100000);
    hists.asym.push(Math.round(asym * 10000) / 10000);
    hists.eps_nu.push(Math.round(epsNu * 1000000) / 1000000);
    hists.g_eff.push(Math.round(gEffNow * 10000) / 10000);
    if (step === nsteps) { st.done = true; return; }
    // RK2 (Heun) with exact integrating factor — k1 reuses the metrics fields
    const k1r = solver.evalRhs(ur, wr, fCor, gCoeff, mode, t, tOn, tOff);
    const k1 = k1r.rhs;
    solver.fftn3(k1);
    for (let idx = 0; idx < N3; idx++) {
      if (!solver.dealias[idx]) for (let c = 0; c < 3; c++) { k1[c].re[idx] = 0; k1[c].im[idx] = 0; }
    }
    solver.projectSolenoidal(k1);
    const uPred = solver.mk3();
    for (let c = 0; c < 3; c++) for (let idx = 0; idx < N3; idx++) {
      uPred[c].re[idx] = (uHat[c].re[idx] + dt * k1[c].re[idx]) * viscHalf[idx];
      uPred[c].im[idx] = (uHat[c].im[idx] + dt * k1[c].im[idx]) * viscHalf[idx];
    }
    solver.projectSolenoidal(uPred);
    const wPredHat = solver.mk3();
    solver.curlHat(uPred, wPredHat);
    const uPredR = solver.copy3(uPred);
    const wPredR = solver.copy3(wPredHat);
    solver.ifftn3(uPredR); solver.ifftn3(wPredR);
    const k2r = solver.evalRhs(uPredR, wPredR, fCor, gCoeff, mode, t + dt, tOn, tOff);
    const k2h = k2r.rhs;
    solver.fftn3(k2h);
    for (let idx = 0; idx < N3; idx++) {
      if (!solver.dealias[idx]) for (let c = 0; c < 3; c++) { k2h[c].re[idx] = 0; k2h[c].im[idx] = 0; }
    }
    solver.projectSolenoidal(k2h);
    for (let c = 0; c < 3; c++) for (let idx = 0; idx < N3; idx++) {
      uHat[c].re[idx] = uHat[c].re[idx] * viscHalf[idx] + 0.5 * dt * (k1[c].re[idx] * viscHalf[idx] + k2h[c].re[idx]);
      uHat[c].im[idx] = uHat[c].im[idx] * viscHalf[idx] + 0.5 * dt * (k1[c].im[idx] * viscHalf[idx] + k2h[c].im[idx]);
    }
    solver.projectSolenoidal(uHat);
    st.step++;
  };

  st.finish = function () {
    if (!st.done || st.summary) return st.summary;
    const qr = solver.computeQR(st.peakUHat);
    let fracQpos = 0, fracVortexStretch = 0, fracStrainStretch = 0, dPos = 0;
    for (let idx = 0; idx < N3; idx++) {
      const D = (27.0 / 4.0) * qr.R[idx] ** 2 + qr.Q[idx] ** 3;
      if (qr.Q[idx] > 0) fracQpos++;
      if (qr.Q[idx] > 0 && qr.R[idx] < 0) fracVortexStretch++;
      if (qr.Q[idx] < 0 && qr.R[idx] > 0) fracStrainStretch++;
      if (D > 0) dPos++;
    }
    const spec = solver.energySpectrum(st.peakUHat);
    const hists = st.hists;
    const antiPeak = Math.max(...hists.anti);
    st.summary = {
      Ro: st.Ro, Re: st.Re, f_star: Math.round(st.fCor * 10000) / 10000, mode: st.mode,
      g_coeff: st.mode === 'ctrl' ? 0.0 : 1.0,
      t_on: st.mode === 'pulsed_bkm' ? st.tOn : null, t_off: st.mode === 'pulsed_bkm' ? st.tOff : null,
      E0: hists.E[0], E_final: hists.E[hists.E.length - 1],
      Omega_peak: Math.round(st.peakOmega * 100000) / 100000,
      t_peak: Math.round(st.peakT * 10000) / 10000,
      wmax_peak: Math.round(Math.max(...hists.wmax) * 100000) / 100000,
      I_BKM: Math.round(st.ibkm * 100000) / 100000,
      cyc_peak: Math.round(Math.max(...hists.cyc) * 100000) / 100000,
      anti_peak: Math.round(antiPeak * 100000) / 100000,
      asym_peak: Math.round(Math.max(...hists.cyc) / Math.max(antiPeak, 1e-8) * 10000) / 10000,
      eps_nu_cum: Math.round(st.epsNuCum * 1000000) / 1000000,
      eps_gyre_cum: Math.round(st.epsGyreCum * 1000000) / 1000000,
      frac_Q_pos: Math.round(fracQpos / N3 * 10000) / 10000,
      frac_vortex_stretch: Math.round(fracVortexStretch / N3 * 10000) / 10000,
      frac_strain_stretch: Math.round(fracStrainStretch / N3 * 10000) / 10000,
      D_pos_frac: Math.round(dPos / N3 * 10000) / 10000,
      timeseries: hists,
      spectrum: { k: spec.ks, E_k: spec.Ek },
      qr_live: qr,
    };
    return st.summary;
  };
  return st;
}


// ---------------- createRunTG: the Taylor-Green pulsed-BKM run ------------
function createRunTG(solver, opts) {
  const {
    Re, mode = 'ctrl', gain = 0.0, T = 10.0, dt = 0.025,
    tArm = 0.4, sampleEvery = 10
  } = opts;
  const N3 = solver.N3;
  const nu = 1.0 / Re;
  const nsteps = Math.round(T / dt);
  let uHat = solver.initTaylorGreen();
  const wHat = solver.mk3();
  const ur = solver.mk3(), wr = solver.mk3();
  const hists = {
    t: [], E: [], Omega: [], wmax: [], I_BKM: [], C_BKM: [], eps: [], R_eps: [],
    align2: [], kicks: [], cyc: [], anti: [], asym: [], g_eff: [],
  };
  const st = {
    family: 'taylor_green', Re: Re, mode: mode, gain: gain, nu: nu,
    nsteps: nsteps, dt: dt, tArm: tArm, sampleEvery: sampleEvery,
    step: 0, t: 0, done: false, hists: hists,
    ibkm: 0.0, epsNuCum: 0.0, epsGyreCum: 0.0,
    kicks: 0, peakOmega: -1.0, peakT: 0.0, align2: null, summary: null,
    prevSampleW: null, prevSampleOm: null, prevE: null, prevT: null,
    ur: ur, wr: wr, uHat: uHat,
  };

  st.stepOnce = function () {
    if (st.done) return;
    const step = st.step, t = step * dt;
    st.t = t;
    st.uHat = uHat;
    solver.curlHat(uHat, wHat);
    for (let c = 0; c < 3; c++) { ur[c].re.set(uHat[c].re); ur[c].im.set(uHat[c].im); }
    for (let c = 0; c < 3; c++) { wr[c].re.set(wHat[c].re); wr[c].im.set(wHat[c].im); }
    solver.ifftn3(ur); solver.ifftn3(wr);
    let E = 0.0, Om2 = 0.0, wmax = 0.0;
    for (let idx = 0; idx < N3; idx++) {
      const u0 = ur[0].re[idx], u1 = ur[1].re[idx], u2 = ur[2].re[idx];
      const w0 = wr[0].re[idx], w1 = wr[1].re[idx], w2 = wr[2].re[idx];
      E += u0 * u0 + u1 * u1 + u2 * u2;
      Om2 += w0 * w0 + w1 * w1 + w2 * w2;
      const m = Math.sqrt(w0 * w0 + w1 * w1 + w2 * w2);
      if (m > wmax) wmax = m;
    }
    E = 0.5 * E / N3;
    const Omega = 0.5 * Om2 / N3;
    const epsNu = 2.0 * nu * Omega;
    const cBKM = wmax / Math.sqrt(Math.max(2.0 * Omega, 1e-30));
    if (step > 0) {
      st.ibkm += 0.5 * (hists.wmax[hists.wmax.length - 1] + wmax) * dt;
      st.epsNuCum += 0.5 * (hists.eps[hists.eps.length - 1] + epsNu) * dt;
    }
    if (Omega > st.peakOmega) { st.peakOmega = Omega; st.peakT = t; }
    const isSample = (step % sampleEvery) === 0;
    let rEps = null;
    if (isSample) {
      if (st.prevE !== null && t > st.prevT) {
        const epsVis = Math.max(epsNu, 1e-30);
        rEps = (-(E - st.prevE) / (t - st.prevT)) / epsVis;
      }
      // the phase-gyre brake: one kick per archived sample, only on a trigger
      if (gain > 0.0 && t >= tArm) {
        let trigger = false;
        if (mode === 'bkm' && st.prevSampleW !== null && wmax > st.prevSampleW) trigger = true;
        else if (mode === 'enstrophy' && st.prevSampleOm !== null && Omega > st.prevSampleOm) trigger = true;
        if (trigger) {
          uHat = solver.applyBRotation(uHat, gain * solver.THETA_B);
          st.uHat = uHat;
          st.kicks += 1;
        }
      }
      st.prevSampleW = wmax;
      st.prevSampleOm = Omega;
      st.prevE = E;
      st.prevT = t;
      st.align2 = solver.alignE2(ur, wr);
    }
    hists.t.push(Math.round(t * 10000) / 10000);
    hists.E.push(Math.round(E * 100000) / 100000);
    hists.Omega.push(Math.round(Omega * 100000) / 100000);
    hists.wmax.push(Math.round(wmax * 100000) / 100000);
    hists.I_BKM.push(Math.round(st.ibkm * 100000) / 100000);
    hists.C_BKM.push(Math.round(cBKM * 10000) / 10000);
    hists.eps.push(Math.round(epsNu * 1000000) / 1000000);
    hists.R_eps.push(rEps === null ? 0 : Math.round(rEps * 10000) / 10000);
    hists.align2.push(st.align2 === null ? 0 : Math.round(st.align2 * 100000) / 100000);
    hists.kicks.push(st.kicks);
    if (step === nsteps) { st.done = true; return; }
    uHat = solver.rk4TG(uHat, dt, nu);
    st.step++;
  };

  st.finish = function () {
    if (!st.done || st.summary) return st.summary;
    const h = st.hists;
    const OmArr = h.Omega, wArr = h.wmax, tArr = h.t;
    const rEps = h.R_eps.filter(function (v) { return v !== 0; });
    const mean = (a) => (a.length ? a.reduce(function (s, v) { return s + v; }, 0) / a.length : 0);
    st.summary = {
      family: 'taylor_green', Re: st.Re, mode: st.mode, gain: st.gain,
      E0: h.E[0], E_final: h.E[h.E.length - 1],
      Omega_peak: Math.round(st.peakOmega * 100000) / 100000,
      t_peak: Math.round(st.peakT * 10000) / 10000,
      w_inf_peak: Math.round(Math.max.apply(null, wArr) * 100000) / 100000,
      I_BKM: Math.round(st.ibkm * 100000) / 100000,
      C_BKM_max: Math.round(Math.max.apply(null, h.C_BKM) * 10000) / 10000,
      E_retention_pct: Math.round(100 * h.E[h.E.length - 1] / h.E[0] * 1000) / 1000,
      R_eps_mean: Math.round(mean(rEps) * 10000) / 10000,
      kicks: st.kicks,
      align_e2: st.align2 === null ? null : Math.round(st.align2 * 100000) / 100000,
      eps_nu_cum: Math.round(st.epsNuCum * 1000000) / 1000000,
      timeseries: h,
    };
    return st.summary;
  };
  return st;
}

function runCase(solver, opts) {
  const run = createRun(solver, opts);
  while (!run.done) run.stepOnce();
  run.finish();
  return run.summary;
}

/* ===========================================================================
 * lab_3d engine layer — transport agnostic.
 *
 * The very same code drives the Web Worker (the fast path) and the in-page
 * fallback (used when a browser refuses blob: workers from a file:// page),
 * so the laboratory never depends on the transport to stay faithful.
 * =========================================================================== */
function createLabEngine(cfg, emit) {
  const TP = Math.PI * 2;
  const solver = makeSolver(cfg.N || 32);
  const cell = TP / solver.N;
  let run = null, playing = false, speed = 1, loopTimer = null, lastPost = 0;
  const family = cfg.family || 'dipole';
  let tracers = null, trail = null, nTracers = 0;
  let seed = cfg.seed || 424242;

  function rnd() { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; }

  function initTracers(n) {
    nTracers = n;
    tracers = new Float32Array(n * 3);
    trail = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      if (family !== 'dipole') {
        // the Taylor-Green vortex has no cyclone core: seed uniformly
        tracers[i * 3] = rnd() * TP;
        tracers[i * 3 + 1] = rnd() * TP;
        tracers[i * 3 + 2] = rnd() * TP;
      } else if (i % 4 !== 0) {
        const cyc = (i & 1) === 0;
        const cx = cyc ? 2.15 : 4.15, cy = 3.14;
        const rr = 0.30 + 1.25 * Math.sqrt(rnd());
        const th = rnd() * TP;
        tracers[i * 3] = cx + rr * Math.cos(th);
        tracers[i * 3 + 1] = cy + rr * Math.sin(th);
        tracers[i * 3 + 2] = rnd() * TP;
      } else {
        tracers[i * 3] = rnd() * TP;
        tracers[i * 3 + 1] = rnd() * TP;
        tracers[i * 3 + 2] = rnd() * TP;
      }
      trail[i * 3] = tracers[i * 3];
      trail[i * 3 + 1] = tracers[i * 3 + 1];
      trail[i * 3 + 2] = tracers[i * 3 + 2];
    }
  }

  // trilinear sample of the physical velocity field (periodic box)
  function sampleVelocity(x, y, z, out) {
    const N = solver.N, N2 = N * N;
    const wrap = (a) => { const r = a % N; return r < 0 ? r + N : r; };
    const fx = wrap(x / TP * N), fy = wrap(y / TP * N), fz = wrap(z / TP * N);
    const i0 = Math.floor(fx), j0 = Math.floor(fy), k0 = Math.floor(fz);
    const tx = fx - i0, ty = fy - j0, tz = fz - k0;
    const i1 = (i0 + 1) % N, j1 = (j0 + 1) % N, k1 = (k0 + 1) % N;
    const ur = run.ur;
    for (let c = 0; c < 3; c++) {
      const f = ur[c].re;
      const v000 = f[i0 * N2 + j0 * N + k0], v100 = f[i1 * N2 + j0 * N + k0];
      const v010 = f[i0 * N2 + j1 * N + k0], v110 = f[i1 * N2 + j1 * N + k0];
      const v001 = f[i0 * N2 + j0 * N + k1], v101 = f[i1 * N2 + j0 * N + k1];
      const v011 = f[i0 * N2 + j1 * N + k1], v111 = f[i1 * N2 + j1 * N + k1];
      const a = v000 + (v100 - v000) * tx, b = v010 + (v110 - v010) * tx;
      const c2 = v001 + (v101 - v001) * tx, d = v011 + (v111 - v011) * tx;
      const e = a + (b - a) * ty, g = c2 + (d - c2) * ty;
      out[c] = e + (g - e) * tz;
    }
    return out;
  }

  function advectTracers(dt) {
    const u1 = [0, 0, 0], u2 = [0, 0, 0];
    for (let i = 0; i < nTracers; i++) {
      const x = tracers[i * 3], y = tracers[i * 3 + 1], z = tracers[i * 3 + 2];
      sampleVelocity(x, y, z, u1);
      sampleVelocity(x + 0.5 * dt * u1[0], y + 0.5 * dt * u1[1], z + 0.5 * dt * u1[2], u2);
      let nx = x + dt * u2[0], ny = y + dt * u2[1], nz = z + u2[2] * dt;
      nx = ((nx % TP) + TP) % TP; ny = ((ny % TP) + TP) % TP; nz = ((nz % TP) + TP) % TP;
      tracers[i * 3] = nx; tracers[i * 3 + 1] = ny; tracers[i * 3 + 2] = nz;
    }
  }

  // RGBA volume: (|w|, w_z, w_x, w_y).
  // The magnitude and the signed vertical vorticity go through a separable
  // 1-2-1 binomial filter (two passes per axis). It is a DISPLAY filter, not
  // a change of the physics - every metric is computed from the raw DNS
  // fields. Without it the 32^3 turbulent field yields a fractal isosurface
  // instead of a readable 3-D vortex body.
  let smA = null, smB = null, smC = null, smD = null;
  function smoothChannel(src, dst, N, axis) {
    const N3 = N * N * N;
    for (let i = 0; i < N3; i++) {
      const x = (i / (N * N)) | 0, y = ((i / N) | 0) % N, z = i % N;
      let c = 0, w = 0;
      for (let d = -1; d <= 1; d++) {
        let cc;
        if (axis === 0) cc = src[(((x + d + N) % N) * N + y) * N + z];
        else if (axis === 1) cc = src[(x * N + ((y + d + N) % N)) * N + z];
        else cc = src[(x * N + y) * N + ((z + d + N) % N)];
        const ww = d === 0 ? 2 : 1;
        c += cc * ww; w += ww;
      }
      dst[i] = c / w;
    }
  }
  function smoothVolume(src, N, passes, bufA, bufB) {
    let cur = src;
    let a = bufA, b = bufB;
    for (let pass = 0; pass < passes; pass++) {
      for (let axis = 0; axis < 3; axis++) {
        smoothChannel(cur, a, N, axis);
        cur = a;
        const spare = a; a = b; b = spare;
      }
    }
    return cur;
  }
  function packField() {
    const N = solver.N, N3 = solver.N3;
    const data = new Float32Array(N3 * 4);
    const wr = run.wr;
    const rawMag = new Float32Array(N3);
    const rawSign = new Float32Array(N3);
    for (let i = 0; i < N3; i++) {
      const wx = wr[0].re[i], wy = wr[1].re[i], wz = wr[2].re[i];
      rawMag[i] = Math.sqrt(wx * wx + wy * wy + wz * wz);
      rawSign[i] = wz;
    }
    const passes = cfg.smooth === 0 ? 0 : (cfg.smooth || 2);
    if (!smA) {
      smA = new Float32Array(N3); smB = new Float32Array(N3);
      smC = new Float32Array(N3); smD = new Float32Array(N3);
    }
    const smMag = passes ? smoothVolume(rawMag, N, passes, smA, smB) : rawMag;
    const smSign = passes ? smoothVolume(rawSign, N, passes, smC, smD) : rawSign;
    for (let i = 0; i < N3; i++) {
      data[4 * i] = smMag[i];
      data[4 * i + 1] = smSign[i];
      data[4 * i + 2] = wr[0].re[i];
      data[4 * i + 3] = wr[1].re[i];
    }
    return data;
  }

  function metrics() {
    const h = run.hists;
    const last = (a) => (a && a.length ? a[a.length - 1] : 0);
    return {
      t: run.t, step: run.step, done: run.done,
      E: last(h.E), Omega: last(h.Omega), wmax: last(h.wmax), I_BKM: last(h.I_BKM),
      cyc: last(h.cyc), anti: last(h.anti), asym: last(h.asym),
      cBKM: last(h.C_BKM), align2: last(h.align2) || null,
      kicks: run.kicks || 0,
      epsNu: run.epsNuCum, epsGyre: run.epsGyreCum, gEff: last(h.g_eff),
      brake: run.brakeDiag || null,
      hists: {
        t: h.t.slice(), Omega: h.Omega.slice(), I_BKM: h.I_BKM.slice(),
        wmax: h.wmax.slice(), cyc: h.cyc.slice(), anti: h.anti.slice(),
        asym: h.asym.slice(), g_eff: h.g_eff.slice(),
      }
    };
  }

  function postField(force) {
    const now = Date.now();
    if (!force && now - lastPost < 70) return;
    lastPost = now;
    const field = packField();
    const seg = new Float32Array(nTracers * 6);
    for (let i = 0; i < nTracers; i++) {
      seg[6 * i] = trail[i * 3]; seg[6 * i + 1] = trail[i * 3 + 1]; seg[6 * i + 2] = trail[i * 3 + 2];
      seg[6 * i + 3] = tracers[i * 3]; seg[6 * i + 4] = tracers[i * 3 + 1]; seg[6 * i + 5] = tracers[i * 3 + 2];
    }
    emit({ type: 'field', field: field, seg: seg, m: metrics() }, [field.buffer, seg.buffer]);
  }

  function loop() {
    if (!playing) { loopTimer = null; return; }
    const steps = Math.max(1, Math.round(speed));
    for (let s = 0; s < steps; s++) {
      if (run.done) break;
      run.stepOnce();
      advectTracers(run.dt);
    }
    if (run.step % 6 === 0) trail.set(tracers);
    postField(false);
    if (run.done) {
      playing = false;
      emit({ type: 'done', m: metrics() }, []);
      return;
    }
    loopTimer = setTimeout(loop, 0);
  }

  function start() {
    if (loopTimer !== null) { clearTimeout(loopTimer); loopTimer = null; }
    playing = true;
    loop();
  }

  function pause() {
    playing = false;
    if (loopTimer !== null) { clearTimeout(loopTimer); loopTimer = null; }
  }

  function restart(opts) {
    const c = Object.assign({}, cfg, opts || {});
    cfg = c;
    run = createRun(solver, {
      family: c.family || 'dipole',
      Ro: c.Ro, Re: c.Re, mode: c.mode, gain: c.gain, gCoeff: 1.0,
      T: c.T, dt: c.dt, tOn: c.tOn, tOff: c.tOff, tArm: c.tArm,
    });
    seed = c.seed || 424242;
    initTracers(c.nTracers || 1400);
    run.stepOnce();
    advectTracers(run.dt);
    trail.set(tracers);
    postField(true);
  }

  // Live Q-R invariants of the current field.
  // A_ij = du_i/dx_j is taken with 4th-order central differences on the
  // periodic physical grid (the archive's envelope is spectral; on a 32^3
  // grid the two agree to the percent level). Q = -1/2 Tr(A^2),
  // R = -det(A), and the Vieillefosse discriminant D = 27R^2/4 + Q^3 marks
  // the vortex-stretching part of the field.
  function qrStats() {
    const N = solver.N, N3 = solver.N3;
    const h = TP / N;
    const ur = run.ur;
    const A = [];
    for (let i = 0; i < 3; i++) {
      A.push([new Float64Array(N3), new Float64Array(N3), new Float64Array(N3)]);
    }
    for (let i = 0; i < 3; i++) {
      const f = ur[i].re;
      for (let axis = 0; axis < 3; axis++) {
        const d = A[i][axis];
        for (let x = 0; x < N; x++) {
          const xp = (x + 1) % N, xm = (x + N - 1) % N, xp2 = (x + 2) % N, xm2 = (x + N - 2) % N;
          for (let y = 0; y < N; y++) {
            for (let z = 0; z < N; z++) {
              let p1, m1, p2, m2;
              if (axis === 0) {
                p1 = ((xp * N + y) * N + z); m1 = ((xm * N + y) * N + z);
                p2 = ((xp2 * N + y) * N + z); m2 = ((xm2 * N + y) * N + z);
              } else if (axis === 1) {
                p1 = ((x * N + ((y + 1) % N)) * N + z); m1 = ((x * N + ((y + N - 1) % N)) * N + z);
                p2 = ((x * N + ((y + 2) % N)) * N + z); m2 = ((x * N + ((y + N - 2) % N)) * N + z);
              } else {
                p1 = ((x * N + y) * N + ((z + 1) % N)); m1 = ((x * N + y) * N + ((z + N - 1) % N));
                p2 = ((x * N + y) * N + ((z + 2) % N)); m2 = ((x * N + y) * N + ((z + N - 2) % N));
              }
              const base = ((x * N + y) * N + z);
              d[base] = (8 * (f[p1] - f[m1]) - (f[p2] - f[m2])) / (12 * h);
            }
          }
        }
      }
    }
    const qv = new Float64Array(N3), rv = new Float64Array(N3);
    let dPos = 0, qPos = 0, vortex = 0;
    for (let idx = 0; idx < N3; idx++) {
      const a00 = A[0][0][idx], a01 = A[0][1][idx], a02 = A[0][2][idx];
      const a10 = A[1][0][idx], a11 = A[1][1][idx], a12 = A[1][2][idx];
      const a20 = A[2][0][idx], a21 = A[2][1][idx], a22 = A[2][2][idx];
      const trA2 = a00 * a00 + a11 * a11 + a22 * a22 + 2 * (a01 * a10 + a02 * a20 + a12 * a21);
      const det = a00 * (a11 * a22 - a12 * a21) - a01 * (a10 * a22 - a12 * a20) + a02 * (a10 * a21 - a11 * a20);
      const Q = -0.5 * trA2, R = -det;
      qv[idx] = Q; rv[idx] = R;
      if (Q > 0) qPos++;
      if (Q > 0 && R < 0) vortex++;
      if ((27.0 / 4.0) * R * R + Q * Q * Q > 0) dPos++;
    }
    const stats = (arr) => {
      const v = Array.prototype.slice.call(arr).sort(function (a, b) { return a - b; });
      const n = v.length;
      const at = (p) => {
        const k = (p / 100) * (n - 1), lo = Math.floor(k), hi = Math.min(lo + 1, n - 1);
        return v[lo] + (v[hi] - v[lo]) * (k - lo);
      };
      let mean = 0;
      for (let i = 0; i < n; i++) mean += v[i];
      mean /= n;
      return {
        p01: at(1), p05: at(5), p50: at(50), p95: at(95), p99: at(99),
        min: v[0], max: v[n - 1], mean: mean,
      };
    };
    // The archive samples 3000 random cells of the final field
    // (simulate_dns.py: default_rng(42).choice(..., 3000, replace=False)).
    // A percentile over 32768 cells is NOT comparable with a percentile over
    // 3000, so the live side repeats the archive's protocol: a deterministic
    // 3000-cell subsample with the same size.
    const NS = Math.min(3000, N3);
    const qS = new Float64Array(NS), rS = new Float64Array(NS);
    let seed = 42;
    const next = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
    let dPosS = 0;
    for (let i = 0; i < NS; i++) {
      const idx = Math.min(N3 - 1, Math.floor(next() * N3));
      qS[i] = qv[idx]; rS[i] = rv[idx];
      if ((27.0 / 4.0) * rS[i] * rS[i] + qS[i] * qS[i] * qS[i] > 0) dPosS++;
    }
    return {
      Q: stats(qv),
      R: stats(rv),
      sample: { n: NS, Q: stats(qS), R: stats(rS), D_pos_frac: dPosS / NS },
      D_pos_frac: dPos / N3,
      frac_Q_pos: qPos / N3,
      vortex_stretch_frac: vortex / N3,
      method: "4th-order central differences on the 32^3 physical grid; "
        + "the percentile comparison uses a 3000-cell subsample, as the archive does",
      t: run.t,
    };
  }

  restart({});
  return {
    solver: solver,
    qrStats: qrStats,
    play: start,
    pause: pause,
    setSpeed: function (s) { speed = s; },
    restart: restart,
    metrics: metrics,
  };
}

/* ---- worker shell (only active inside a real Web Worker) ---- */
(function () {
  'use strict';
  const isWorker = (typeof WorkerGlobalScope !== 'undefined') && (self instanceof WorkerGlobalScope);
  if (!isWorker) return;
  let engine = null;
  let emit = null;   // the worker's postMessage channel (kept for the qr contract)
  self.onmessage = function (ev) {
    const msg = ev.data || {};
    if (msg.type === 'init') {
      emit = function (payload, transfer) {
        self.postMessage(payload, transfer || []);
      };
      engine = createLabEngine(msg, emit);
      self.postMessage({ type: 'ready', N: engine.solver.N, meta: {
        theta_b: engine.solver.THETA_B,
        b: 1.0 / (4.0 * Math.PI + 2.0 * Math.sqrt(3.0)),
        c_bkm: 3.2,
      } }, []);
      if (msg.autoplay !== false) engine.play();
      return;
    }
    if (!engine) return;
    if (msg.type === 'play') { engine.setSpeed(msg.speed || 1); engine.play(); return; }
    if (msg.type === 'pause') { engine.pause(); return; }
    if (msg.type === 'speed') { engine.setSpeed(msg.speed); return; }
    if (msg.type === 'restart') { engine.restart(msg.opts || {}); if (msg.autoplay !== false) engine.play(); return; }
    if (msg.type === 'qr') { emit({ type: 'qr', id: msg.id, qr: engine.qrStats() }, []); return; }
  };
})();

/* ---- exports ---- */
if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    makeFFT: makeFFT, makeSolver: makeSolver, createRun: createRun, runCase: runCase,
    createLabEngine: createLabEngine, createRunTG: createRunTG,
  };
} else if (typeof self !== 'undefined') {
  self.NSB_DNS = {
    makeFFT: makeFFT, makeSolver: makeSolver, createRun: createRun, runCase: runCase,
    createLabEngine: createLabEngine, createRunTG: createRunTG,
  };
}
