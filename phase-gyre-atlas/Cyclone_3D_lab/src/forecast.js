/* forecast.js — the forecast layer of the unified predicting laboratory.
 *
 * It turns the compact archive artefact (data/forecast_dataset.json, built by
 * Pulsed_BKM_study/src/build_forecast_dataset.py) into three predictions:
 *
 *   1. SURROGATE   - nearest-regime forecast: the archived sweep is
 *                    interpolated inside one protocol family, and the spread
 *                    between the two bracketing archived runs is returned as
 *                    an honest band (never narrower than the archive itself).
 *   2. SCALING     - the fitted power laws Omega_peak ~ a * x^p of the same
 *                    artefact, with the applicability bounds of the archive.
 *   3. QR GUARD    - the live Q-R invariants of the running field against
 *                    the archived envelope (Vieillefosse discriminant
 *                    D = 27R^2/4 + Q^3 and the p99 percentiles).
 *
 * WORKER CONTRACT (see dns_solver.js, the same file the lab runs):
 *
 *   main -> worker : {type:'qr', id:<n>}           ask for the live invariants
 *   worker -> main : {type:'qr', id:<n>, qr:{...}}  the answer
 *
 *   The worker owns the fields; the forecast layer is pure data and lives on
 *   the main thread, where it costs nothing per frame.
 *
 * Zero dependencies, zero network.
 */
(function (global) {
  'use strict';

  /* Protocol families of the archive and their anchors in the dataset.
   * The Taylor-Green sweep stores the protocols under their archive names
   * (ctrl / bkm / enstrophy), the dipole sweep under ctrl / const_bkm /
   * pulsed_bkm. Both are mapped onto the keys used inside the dataset. */
  const FAMILY_ALIAS = {
    ctrl: 'ctrl_g0',
    bkm: 'bkm_g0.5',
    const_bkm: 'bkm_g1',
    pulsed_gate: 'bkm_g0.5',
    enstrophy: 'enstrophy_g0.5',
  };

  function famKey(mode, gain, family) {
    const fam = family || 'taylor_green';
    let base;
    if (fam === 'dipole') {
      // the dipole archive stores the protocols as ctrl / const_bkm /
      // pulsed_bkm with the brake gain 1.0
      const g = (gain === undefined || gain === null)
        ? (mode === 'ctrl' ? 0 : 1) : gain;
      base = mode + '_g' + g;
    } else if (gain !== undefined && gain !== null && gain > 0) {
      // the Taylor-Green sweep keeps the gain inside the protocol name
      // (bkm x 0.5 and bkm x 1.0 are two DIFFERENT archived families)
      base = mode + '_g' + gain;
    } else if (mode === 'ctrl') {
      base = 'ctrl_g0';
    } else if (mode && FAMILY_ALIAS[mode]) {
      base = FAMILY_ALIAS[mode];
    } else {
      base = mode + '_g0';
    }
    return fam + '|' + base;
  }

  function lerp(a, b, t) { return a + (b - a) * t; }

  function create(dataset) {
    if (!dataset || !dataset.regimes) throw new Error('forecast: no dataset');
    const regimes = dataset.regimes;
    const byFamily = {};
    regimes.forEach(function (r) {
      const key = (r.family || 'taylor_green') + '|' + r.mode + '_g' + r.gain;
      (byFamily[key] = byFamily[key] || []).push(r);
    });
    Object.keys(byFamily).forEach(function (key) {
      byFamily[key].sort(function (a, b) { return a.Re - b.Re; });
    });

    const bounds = dataset.bounds || {};

    /* The interpolation axis of a family: the Taylor-Green sweep is a pure
     * Reynolds-number grid (500/1000/1600), the dipole sweep is a
     * Rossby-number grid (0.25/0.60/1.50). Mixing them up would silently
     * interpolate in the wrong variable, so the axis is read from the data. */
    function axisOf(family) {
      const fam = byFamily[family];
      if (!fam || !fam.length) return 'Re';
      const allHaveRo = fam.every(function (r) { return r.Ro !== undefined && r.Ro !== null; });
      return allHaveRo ? 'Ro' : 'Re';
    }

    /* ------------------------------------------------------------------ */
    /* 1. surrogate: interpolate the archived family along its own axis    */
    /* ------------------------------------------------------------------ */
    function surrogate(query) {
      const q = query || {};
      const key = famKey(q.mode, q.gain, q.family);
      const family = byFamily[key];
      if (!family || family.length < 2) {
        return {
          ok: false,
          reason: 'no archived family for ' + key,
          family: key,
        };
      }
      const axis = axisOf(key);
      const x = Number(q[axis] !== undefined && q[axis] !== null ? q[axis] : q.Re);
      if (!isFinite(x)) {
        return { ok: false, reason: 'no ' + axis + ' given', family: key };
      }
      const ax = family.map(function (r) { return Number(r[axis]); });
      const xLo = ax[0], xHi = ax[family.length - 1];
      const inDomain = x >= xLo && x <= xHi;
      const xClamped = Math.min(xHi, Math.max(xLo, x));

      /* Bracketing: always two DISTINCT archived runs, so that the band is
       * the true spread of the archive and never collapses to zero at an
       * exactly archived point. */
      let lo = family[0], hi = family[1], t = 0;
      if (family.length === 2) {
        lo = family[0]; hi = family[1];
        t = (xClamped - ax[0]) / Math.max(1e-9, ax[1] - ax[0]);
      } else {
        let found = false;
        for (let i = 0; i < family.length - 1; i++) {
          if (xClamped >= ax[i] && xClamped <= ax[i + 1]) {
            lo = family[i]; hi = family[i + 1];
            t = (xClamped - ax[i]) / Math.max(1e-9, ax[i + 1] - ax[i]);
            found = true;
            break;
          }
        }
        if (!found) {
          if (xClamped < xLo) { lo = family[0]; hi = family[1]; t = 0; }
          else { lo = family[family.length - 2]; hi = family[family.length - 1]; t = 1; }
        }
      }
      t = Math.max(0, Math.min(1, t));

      const n = lo.trajectory.t.length;
      const tArr = [], om = [], ib = [], winf = [], bandLo = [], bandHi = [];
      for (let i = 0; i < n; i++) {
        const a = lo.trajectory.Omega[i], b = hi.trajectory.Omega[i];
        const v = lerp(a, b, t);
        tArr.push(lo.trajectory.t[i]);
        om.push(v);
        ib.push(lerp(lo.trajectory.I_BKM[i], hi.trajectory.I_BKM[i], t));
        winf.push(lerp(lo.trajectory.w_inf[i], hi.trajectory.w_inf[i], t));
        const spread = Math.abs(b - a);
        bandLo.push(v - 0.5 * spread);
        bandHi.push(v + 0.5 * spread);
      }
      /* Confidence — deliberately concrete: how close the query sits to an
       * archived run, damped when the query leaves the archived corridor.
       * 1.0 means "the query coincides with an archived run"; it falls to
       * ~0.5 in the middle of the widest bracket and to 0 outside the
       * corridor (where the forecast is an extrapolation, not a forecast). */
      const corridor = Math.max(1e-9, ax[ax.length - 1] - ax[0]);
      let nearest = Infinity;
      for (let i = 0; i < ax.length; i++) nearest = Math.min(nearest, Math.abs(x - ax[i]));
      const offset = Math.abs(x - xClamped) / Math.max(1e-9, Math.abs(xHi));
      const dNorm = Math.min(1, nearest / (0.5 * corridor));
      const confidence = Math.max(0, Math.min(1, (1 - dNorm) * (1 - offset)));

      /* the horizon slice (the part the user has not seen yet) */
      let from = 0;
      if (q.tNow !== undefined && q.tNow !== null) {
        for (let i = 0; i < tArr.length; i++) if (tArr[i] >= q.tNow) { from = i; break; }
      }
      const horizon = (q.horizon === undefined || q.horizon === null)
        ? tArr.length - from : Math.min(tArr.length - from, Math.max(1, Math.round(q.horizon)));

      /* the archived expectation at an arbitrary time (linear between the
       * archived samples) — used by the live residual read-out */
      function expectAt(tt) {
        const s = Number(tt);
        if (!isFinite(s)) return null;
        if (s <= tArr[0]) return { Omega: om[0], I_BKM: ib[0], w_inf: winf[0], t: tArr[0] };
        for (let i = 0; i < tArr.length - 1; i++) {
          if (s <= tArr[i + 1]) {
            const f = (s - tArr[i]) / Math.max(1e-9, tArr[i + 1] - tArr[i]);
            return {
              Omega: lerp(om[i], om[i + 1], f),
              I_BKM: lerp(ib[i], ib[i + 1], f),
              w_inf: lerp(winf[i], winf[i + 1], f),
              t: s,
            };
          }
        }
        return { Omega: om[om.length - 1], I_BKM: ib[ib.length - 1], w_inf: winf[winf.length - 1], t: tArr[tArr.length - 1] };
      }

      return {
        ok: true,
        family: key,
        axis: axis,
        x: x,
        xClamped: xClamped,
        inDomain: inDomain,
        confidence: confidence,
        neighbours: [
          { id: lo.id, Re: lo.Re, Ro: lo.Ro, gain: lo.gain, mode: lo.mode, kicks: lo.kicks },
          { id: hi.id, Re: hi.Re, Ro: hi.Ro, gain: hi.gain, mode: hi.mode, kicks: hi.kicks },
        ],
        trajectory: {
          t: tArr.slice(from, from + horizon),
          Omega: om.slice(from, from + horizon),
          I_BKM: ib.slice(from, from + horizon),
          w_inf: winf.slice(from, from + horizon),
          bandLo: bandLo.slice(from, from + horizon),
          bandHi: bandHi.slice(from, from + horizon),
        },
        full: {
          t: tArr, Omega: om, I_BKM: ib, w_inf: winf,
          bandLo: bandLo, bandHi: bandHi,
        },
        expectAt: expectAt,
        targets: {
          Omega_peak: lerp(lo.targets.Omega_peak, hi.targets.Omega_peak, t),
          w_inf_peak: lerp(lo.targets.w_inf_peak, hi.targets.w_inf_peak, t),
          I_BKM_final: lerp(lo.targets.I_BKM_final, hi.targets.I_BKM_final, t),
          dOmega_peak_pct: lerp(lo.targets.dOmega_peak_pct, hi.targets.dOmega_peak_pct, t),
          E_retention_pct: lerp(lo.targets.E_retention_pct, hi.targets.E_retention_pct, t),
          R_eps_mean: lerp(lo.targets.R_eps_mean, hi.targets.R_eps_mean, t),
        },
        note: inDomain
          ? 'interpolated between ' + lo.id + ' and ' + hi.id + ' along ' + axis
          : axis + ' = ' + x + ' is outside the archived range [' + xLo + ', ' + xHi + '] — clamped',
      };
    }

    /* ------------------------------------------------------------------ */
    /* 2. scaling: the fitted power laws                                    */
    /* ------------------------------------------------------------------ */
    function scaling(query) {
      const q = query || {};
      const key = famKey(q.mode, q.gain, q.family);
      const entry = (dataset.scaling && dataset.scaling.per_family) ? dataset.scaling.per_family[key] : null;
      if (!entry) return { ok: false, reason: 'no scaling law for ' + key };
      const variable = entry.variable || 'Re';
      const x = Number(q[variable] !== undefined && q[variable] !== null ? q[variable] : q.Re);
      if (!isFinite(x)) return { ok: false, reason: 'no ' + variable + ' given', family: key };
      const lim = bounds[variable] || bounds.Re || [-Infinity, Infinity];
      const inDomain = x >= lim[0] && x <= lim[1];
      const out = { ok: true, family: key, variable: variable, x: x, inDomain: inDomain, values: {} };
      ['Omega_peak', 'w_inf_peak', 'I_BKM_final', 'E_retention_pct'].forEach(function (f) {
        const law = entry[f] && entry[f].law;
        if (!law) return;
        const value = law.p === 0 ? law.a : law.a * Math.pow(Math.max(x, 1e-9), law.p);
        out.values[f] = {
          value: value,
          law: law,
          /* a flat family has no exponent: the archive is degenerate there
           * and the law must not be presented as a power law */
          flat: (law.r2 === null || law.r2 === undefined),
          r2: law.r2,
        };
      });
      /* the archive's own universal response (Omega1/Omega0 vs Re_lambda) */
      const universal = dataset.scaling && dataset.scaling.omega1_over_omega0_vs_re_lambda;
      if (universal && universal.law) {
        out.omega1_over_omega0 = {
          value: universal.law.a * Math.pow(Math.max(x, 1e-9), universal.law.p),
          law: universal.law,
        };
      }
      out.note = inDomain
        ? 'inside the archived ' + variable + ' corridor'
        : 'extrapolated outside the archived range [' + lim[0] + ', ' + lim[1] + ']';
      return out;
    }

    /* ------------------------------------------------------------------ */
    /* 3. Q-R guard                                                         */
    /* ------------------------------------------------------------------ */
    /* The rule is the archive's own (the QR envelope of the dataset):
     *   ok   : |Q| <= Q_p99 and |R| <= R_p99
     *   warn : between the p99 envelope and the observed extremum
     *   out  : beyond the observed extremum, or a vortex-stretching share
     *          (D = 27R^2/4 + Q^3 > 0) above the archived one.
     *
     * Every envelope run carries a "compare" block that says WHICH statistic
     * may be compared with the live one and in WHICH units:
     *   dipole        - the archive's 3000-cell subsample, RAW invariants;
     *   taylor_green  - the full field at the archive's peak t = 8.0, with the
     *                   NORMALISED invariants Q/(Omega/2), R/(Omega/2)^1.5.
     * The caller must therefore hand over the matching live statistic; the
     * laboratory (lab3d_template.html) does that through LAB.qrProtocol.
     */
    function compareBlock(run) {
      if (run.compare) return run.compare;
      return {
        statistic: 'sample3000',
        normalised: false,
        Q: run.Q || {},
        R: run.R || {},
        D_pos_frac: run.D_pos_frac,
        vortex_stretching_frac: run.vortex_stretching_frac,
      };
    }

    function poolCompare(runs) {
      const acc = { Q: {}, R: {}, D_pos_frac: 0, vortex_stretching_frac: 0, statistic: 'pool' };
      runs.forEach(function (r) {
        const c = compareBlock(r);
        acc.Q.p99 = Math.max(acc.Q.p99 || 0, Math.abs(c.Q.p99 || 0));
        acc.Q.max = Math.max(acc.Q.max || 0, Math.abs(c.Q.max || 0));
        acc.R.p99 = Math.max(acc.R.p99 || 0, Math.abs(c.R.p99 || 0));
        acc.R.max = Math.max(acc.R.max || 0, Math.abs(c.R.max || 0));
        acc.D_pos_frac = Math.max(acc.D_pos_frac || 0, c.D_pos_frac || 0);
        acc.vortex_stretching_frac = Math.max(acc.vortex_stretching_frac || 0,
          c.vortex_stretching_frac || 0);
      });
      return acc;
    }

    function qrGuard(input) {
      const i = input || {};
      const family = i.family || 'dipole';
      const env = (dataset.qr_envelope || {})[family];
      if (!env || !env.runs || !env.runs.length) {
        return { status: 'unknown', reason: 'no envelope for ' + family };
      }
      const Q = Number(i.Q), R = Number(i.R);
      if (!isFinite(Q) || !isFinite(R)) {
        return { status: 'unknown', reason: 'no live invariants yet' };
      }
      /* the reference run: the same protocol if possible, else the family pool */
      let ref = null, kind = 'protocol';
      if (i.refId) ref = env.runs.filter(function (r) { return r.id === i.refId; })[0] || null;
      if (!ref && i.mode) ref = env.runs.filter(function (r) { return r.mode === i.mode; })[0] || null;
      const cmp = ref ? compareBlock(ref) : poolCompare(env.runs);
      if (!ref) { kind = 'pool'; ref = { id: 'pool(' + env.runs.length + ' archived runs)' }; }

      const qP99 = Math.abs(cmp.Q.p99 || 0);
      const qMax = (cmp.Q.max === undefined || cmp.Q.max === null) ? null : Math.abs(cmp.Q.max);
      const rP99 = Math.abs(cmp.R.p99 || 0);
      const rMax = (cmp.R.max === undefined || cmp.R.max === null) ? null : Math.abs(cmp.R.max);

      let status = 'ok', reason = 'inside the archived envelope';
      const beyond = [];
      if (qMax !== null && Math.abs(Q) > qMax) beyond.push('Q');
      if (rMax !== null && Math.abs(R) > rMax) beyond.push('R');
      if (beyond.length) {
        status = 'out';
        reason = 'beyond the archived extremum (' + beyond.join(', ') + ')';
      } else if (Math.abs(Q) > qP99 || Math.abs(R) > rP99) {
        status = 'warn';
        reason = 'between the p99 envelope and the archived extremum';
      }
      /* the vortex-stretching share */
      let dFrac = null;
      if (i.D_pos_frac !== undefined && i.D_pos_frac !== null
          && cmp.D_pos_frac !== undefined && cmp.D_pos_frac !== null) {
        dFrac = Number(i.D_pos_frac);
        if (dFrac > cmp.D_pos_frac + 0.10) {
          status = 'out';
          reason = 'the vortex-stretching share D > 0 (' + (100 * dFrac).toFixed(0)
            + '%) exceeds the archived ' + (100 * cmp.D_pos_frac).toFixed(0) + '%';
        } else if (dFrac > cmp.D_pos_frac + 0.05 && status === 'ok') {
          status = 'warn';
          reason = 'the vortex-stretching share D > 0 is above the archived level';
        }
      }
      let vFrac = null;
      if (i.vortex_frac !== undefined && i.vortex_frac !== null
          && cmp.vortex_stretching_frac !== undefined && cmp.vortex_stretching_frac !== null) {
        vFrac = Number(i.vortex_frac);
        if (vFrac > cmp.vortex_stretching_frac + 0.10) {
          status = 'out';
          reason = 'the vortex-stretching share (' + (100 * vFrac).toFixed(0)
            + '%) exceeds the archived ' + (100 * cmp.vortex_stretching_frac).toFixed(0) + '%';
        } else if (vFrac > cmp.vortex_stretching_frac + 0.05 && status === 'ok') {
          status = 'warn';
          reason = 'the vortex-stretching share is above the archived level';
        }
      }
      return {
        status: status,
        reason: reason,
        Q: Q, R: R,
        D_pos_frac: dFrac,
        vortex_frac: vFrac,
        ref: ref.id,
        refKind: kind,
        envelope: { Q_p99: qP99, Q_max: qMax, R_p99: rP99, R_max: rMax },
        coverage: env.coverage,
        protocol: env.protocol,
        statistic: env.statistic || 'sample3000',
        normalised: !!env.normalised,
      };
    }

    /* the archive's reference curve for one family (for the overlay) */
    function referenceCurve(mode, gain, family) {
      const key = famKey(mode, gain, family);
      const fam = byFamily[key];
      if (!fam || !fam.length) return null;
      const ref = fam[0];
      return {
        id: ref.id, Re: ref.Re, Ro: ref.Ro,
        t: ref.trajectory.t, Omega: ref.trajectory.Omega, I_BKM: ref.trajectory.I_BKM,
      };
    }

    return {
      meta: dataset.meta,
      bounds: bounds,
      regimes: regimes,
      axisOf: axisOf,
      surrogate: surrogate,
      scaling: scaling,
      qrGuard: qrGuard,
      referenceCurve: referenceCurve,
    };
  }

  global.NSB_FORECAST = { create: create, famKey: famKey };
})(typeof window !== 'undefined' ? window : this);
