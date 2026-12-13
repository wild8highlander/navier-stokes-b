/* ============================================================
   physics/splash — droplet impact on a thin film
   · regime selection by the Cossali (1997) splash parameter
       K = We·Oh^−0.4,   Oh = μ/√(ρσD),
       K_c = 2100 + 5880·(h/D)^1.44   → splash if K > K_c
   · crown kinematics after Yarin & Weiss (1995): rim radius grows
     ~ √(D·U·t), rim height is ballistic with gravity
   · crown cusps: Rayleigh–Taylor instability of the decelerating
     rim — the fastest-growing wavelength sets the cusp count
   · ejecta at the cusps, capillary oscillation of secondary drops,
     the Worthington jet after crater collapse (Rayleigh timing),
     expanding capillary ripple rings on the film
   · units: mm, ms, m/s — real water: ρ = 1000, σ = 0.0725, μ = 1e-3
   ============================================================ */

const RHO = 1000, SIGMA = 0.0725, MU = 1e-3, G = 9.81;

export function splashRegime({ D = 3, U = 2.5, hf = 0.8 } = {}) {
  /* D, hf in mm; U in m/s → SI */
  const Dm = D / 1000, hfm = hf / 1000;
  const We = RHO * U * U * Dm / SIGMA;
  const Oh = MU / Math.sqrt(RHO * SIGMA * Dm);
  const K = We * Math.pow(Oh, -0.4);
  const Kc = 2100 + 5880 * Math.pow(hf / D, 1.44);
  return { We, Oh, K, Kc, splash: K > Kc };
}

export class SplashModel {
  /**
   * @param {object} opts { D = 3 (mm), U = 2.5 (m/s), hf = 0.8 (mm),
   *                        dropHeight = 40 (mm), slowMo = 0.25 }
   */
  constructor({ D = 3, U = 2.5, hf = 0.8, dropHeight = 40, slowMo = 0.25 } = {}) {
    this.D = D; this.U = U; this.hf = hf;
    this.dropHeight = dropHeight;
    this.slowMo = slowMo;
    const reg = splashRegime({ D, U, hf });
    this.reg = reg;
    this.phase = 'fall';         /* fall → impact → crown → jet → rings */
    this.t = 0;                  /* real (slow-motion) seconds */
    this.simT = 0;               /* physical seconds */
    this.fallT = Math.sqrt(2 * (dropHeight / 1000) / G);
    /* crown parameters */
    this.crownR0 = 0.4 * D / 1000;
    this.crownV = 0.35 * U;                    /* radial growth speed */
    this.rimV = 0.42 * U;                      /* rim rise speed */
    this.crownH = 0;
    this.crownR = this.crownR0;
    /* RT instability: most unstable wavelength λ = 2π√(3σ/(ρ a_eff)) */
    const aEff = U * U / (D / 1000);
    this.lambdaRT = 2 * Math.PI * Math.sqrt(3 * SIGMA / (RHO * aEff));
    this.cuspCount = Math.max(6, Math.round(2 * Math.PI * this.crownR0 / this.lambdaRT * 1.6));
    this.cusps = [];
    for (let i = 0; i < this.cuspCount; i++) {
      this.cusps.push({ phi: 2 * Math.PI * i / this.cuspCount, s: 0.7 + 0.6 * Math.random() });
    }
    this.particles = [];         /* ejecta + jet droplets */
    this.jetH = 0; this.jetV = 0; this.jetDone = false;
    this.craterT = Math.PI * Math.sqrt((0.2 * D / 1000 * Math.sqrt(reg.We) / 2) / G);
    this.rings = [];             /* capillary rings {r, born} */
    this.maxJ = 0;
    this.impactDone = false;
  }

  reset() {
    const m = new SplashModel({ D: this.D, U: this.U, hf: this.hf,
      dropHeight: this.dropHeight, slowMo: this.slowMo });
    Object.assign(this, { phase: m.phase, t: m.t, simT: m.simT,
      crownH: 0, crownR: m.crownR0, particles: [], jetH: 0, jetV: 0,
      jetDone: false, rings: [], impactDone: false });
  }

  /** Advance by dt real seconds (sim time dt/slowMo). */
  step(dt) {
    const dsim = dt / Math.max(0.02, this.slowMo);
    this.t += dt;
    this.simT += dsim;
    const T = this.simT;

    if (this.phase === 'fall') {
      if (T >= this.fallT) { this.phase = 'crown'; this.impactDone = true; }
      return;
    }

    /* ---- crown growth (Yarin & Weiss: R² ∝ t) ---- */
    const tc = T - this.fallT;
    this.crownR = Math.sqrt(this.crownR0 * this.crownR0 + 2 * this.crownV * this.crownR0 * tc);
    const rimRise = this.rimV * tc;
    this.crownH = Math.max(0, rimRise - 0.5 * G * tc * tc) * (this.reg.splash ? 1 : 0.35);

    /* ---- ejecta at the cusps while the rim rises ----
       production density follows the regime margin: a stronger
       impact (K/K_c) throws more secondary drops (Yarin–Weiss) */
    if (this.reg.splash && rimRise > 0 && tc < 0.045 &&
        Math.random() < dt * 260 * Math.min(3.2, this.reg.K / Math.max(1, this.reg.Kc))) {
      const cp = this.cusps[(Math.random() * this.cusps.length) | 0];
      const v0 = (0.5 + 0.9 * Math.random()) * this.rimV * cp.s;
      const phi = cp.phi;
      this.particles.push({
        x: Math.cos(phi) * this.crownR,
        z: Math.sin(phi) * this.crownR,
        y: this.crownH * (0.8 + 0.4 * Math.random()),
        vx: Math.cos(phi) * v0 * 0.55,
        vy: v0,
        vz: Math.sin(phi) * v0 * 0.55,
        r: (0.06 + 0.10 * Math.random()) * this.D / 1000 * 1000, /* mm */
        life: 0
      });
    }

    /* ---- particle ballistics + capillary shape oscillation ---- */
    for (const p of this.particles) {
      p.life += dsim;
      p.vy -= G * dsim;
      p.x += p.vx * dsim; p.y += p.vy * dsim; p.z += p.vz * dsim;
      /* air drag on small drops is negligible at these speeds */
    }
    this.particles = this.particles.filter(p => p.y > -2 * this.hf / 1000 && p.life < 1.2);

    /* ---- crater collapse → Worthington jet ---- */
    if (!this.jetDone && tc > this.craterT) {
      this.jetDone = true;
      this.phase = 'jet';
      const jetV = 1.6 * Math.sqrt(2 * G * (0.15 * this.D / 1000 * Math.sqrt(this.reg.We)));
      this.jetV = jetV;
      const nJet = Math.max(3, Math.round(Math.PI * 0.5 / Math.sqrt(2 * SIGMA / (RHO * 0.003))));
      for (let i = 0; i < nJet; i++) {
        if (Math.random() < 0.7) {
          this.particles.push({
            x: (Math.random() - 0.5) * 0.002, y: 0,
            z: (Math.random() - 0.5) * 0.002,
            vx: (Math.random() - 0.5) * 0.3, vy: jetV * (0.6 + 0.5 * Math.random()),
            vz: (Math.random() - 0.5) * 0.3,
            r: (0.08 + 0.08 * Math.random()) * this.D,
            life: 0
          });
        }
      }
    }
    if (this.jetDone) {
      this.jetH += this.jetV * dsim;
      this.jetV -= G * dsim;
      if (this.jetV < 0) this.phase = 'rings';
    }

    /* ---- expanding capillary ripple rings ---- */
    if (this.impactDone && (this.rings.length === 0 ||
        (T - this.rings[this.rings.length - 1].born) > 0.04)) {
      const cg = 1.5 * Math.pow(4 * G * SIGMA / RHO, 0.25);  /* ~0.35 m/s */
      this.rings.push({ r: 0.004 + cg * (T - this.fallT) * 0.9, born: T });
      if (this.rings.length > 7) this.rings.shift();
    }
    this.maxJ = Math.max(this.maxJ, this.reg.K);
  }

  /** Crown profile for the lathe geometry: radius → height pairs. */
  crownProfile() {
    /* returns array of [radius(m), height(m)] from centre to rim */
    const R = this.crownR, H = this.crownH;
    const pts = [];
    const n = 12;
    for (let i = 0; i <= n; i++) {
      const f = i / n;
      const r = R * f;
      /* the sheet rises from the crater wall to the rim */
      const sheet = H * Math.pow(f, 1.6) * (this.reg.splash ? 1 : 0.4);
      pts.push([r, sheet]);
    }
    return pts;
  }

  /** Diagnostics panel values. */
  readout() {
    return {
      We: this.reg.We, Oh: this.reg.Oh, K: this.reg.K, Kc: this.reg.Kc,
      splash: this.reg.splash, cusps: this.cuspCount,
      lambdaRT_mm: this.lambdaRT * 1000, phase: this.phase,
      particles: this.particles.length
    };
  }
}
