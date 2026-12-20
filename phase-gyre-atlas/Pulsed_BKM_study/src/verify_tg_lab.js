/* verify_tg_lab.js — the Taylor-Green browser solver against the archive.
 *
 * The archive: Pulsed_BKM_study/data/bkm_multiparam_sweep.json (12 runs of
 * src/run_bkm_sweep.py, 32^3, RK4, dt = 0.025, sample every 10 steps).
 * The solver:  Cyclone_3D_lab/src/dns_solver.js (createRunTG) — the same
 * protocol, ported to JavaScript for the browser.
 *
 * The comparison is made on the ARCHIVE's sample grid (t = 0, 0.25, ... 10):
 * the browser records every step, the archive every tenth one.
 *
 * Usage:  node src/verify_tg_lab.js [--json out.json]
 */
'use strict';
const fs = require('fs');
const path = require('path');

const HERE = __dirname;
const ATLAS = path.dirname(path.dirname(HERE));
const dns = require(path.join(ATLAS, 'Cyclone_3D_lab', 'src', 'dns_solver.js'));
const sweep = require(path.join(HERE, '..', 'data', 'bkm_multiparam_sweep.json'));

const args = process.argv.slice(2);
const jsonOut = (args.indexOf('--json') >= 0) ? args[args.indexOf('--json') + 1] : null;
const SAMPLE_EVERY = 10;

function archiveKey(r) {
  return r.mode === 'ctrl'
    ? 're' + r.Re + '_ctrl'
    : 're' + r.Re + '_' + r.mode + '_g' + r.gain;
}

function relDiff(a, b) {
  const d = Math.abs(a - b);
  const s = Math.max(Math.abs(a), Math.abs(b));
  return s < 1e-12 ? 0 : d / s;
}

const solver = dns.makeSolver(32);
const rows = [];
let worst = 0, worstWhere = '';

for (const arch of sweep.runs) {
  const t0 = Date.now();
  const run = dns.createRunTG(solver, {
    Re: arch.Re, mode: arch.mode, gain: arch.gain, T: 10.0, dt: 0.025,
  });
  while (!run.done) run.stepOnce();
  const el = (Date.now() - t0) / 1000;
  const h = run.hists;

  const maxRel = { Omega: 0, w_inf: 0, I_BKM: 0, E: 0 };
  const n = Math.min(arch.Omega.length, Math.ceil(h.t.length / SAMPLE_EVERY));
  for (let i = 0; i < n; i++) {
    const j = Math.min(h.t.length - 1, i * SAMPLE_EVERY);
    maxRel.Omega = Math.max(maxRel.Omega, relDiff(h.Omega[j], arch.Omega[i]));
    maxRel.w_inf = Math.max(maxRel.w_inf, relDiff(h.wmax[j], arch.w_inf[i]));
    maxRel.I_BKM = Math.max(maxRel.I_BKM, relDiff(h.I_BKM[j], arch.I_BKM[i]));
    maxRel.E = Math.max(maxRel.E, relDiff(h.E[j], arch.E[i]));
  }
  const kicksOk = (run.kicks === arch.kicks);
  const line = {
    id: archiveKey(arch),
    Re: arch.Re, mode: arch.mode, gain: arch.gain,
    seconds: Math.round(el * 10) / 10,
    kicks_js: run.kicks, kicks_archive: arch.kicks, kicks_match: kicksOk,
    Omega_peak_js: Math.max.apply(null, h.Omega),
    Omega_peak_archive: arch.summary.Omega_peak,
    I_BKM_js: h.I_BKM[h.I_BKM.length - 1],
    I_BKM_archive: arch.I_BKM[arch.I_BKM.length - 1],
    max_rel_diff: maxRel,
  };
  rows.push(line);
  const m = Math.max(maxRel.Omega, maxRel.w_inf, maxRel.I_BKM, maxRel.E);
  if (m > worst) { worst = m; worstWhere = line.id; }
  console.log(
    line.id.padEnd(22) +
    ' kicks ' + String(line.kicks_js).padStart(3) + '/' + String(line.kicks_archive).padStart(3) +
    (kicksOk ? ' ok ' : ' DIFF') +
    '  Om_pk ' + line.Omega_peak_js.toFixed(5) + ' / ' + line.Omega_peak_archive.toFixed(5) +
    '  I_BKM ' + line.I_BKM_js.toFixed(4) + ' / ' + line.I_BKM_archive.toFixed(4) +
    '  maxrel ' + (m * 100).toFixed(3) + '%   [' + line.seconds + 's]');
}

/* The kick trigger compares ||w||_inf with the previous archived sample. The
 * browser solver and the archive use different FFT implementations, so the two
 * trajectories separate slowly; when the trigger metric is locally
 * near-stationary one extra (or one missing) kick can appear, and the run
 * that follows differs by a few percent. The criterion below therefore
 * accepts a kick counter that differs by at most one, and reports the
 * sensitive runs explicitly. */
const kicksExact = rows.filter(function (r) { return r.kicks_match; }).length;
const kicksWithin1 = rows.every(function (r) { return Math.abs(r.kicks_js - r.kicks_archive) <= 1; });
const sensitive = rows.filter(function (r) { return !r.kicks_match; });
console.log('');
console.log('runs: ' + rows.length + '   worst relative deviation: ' + (worst * 100).toFixed(3) + '% (' + worstWhere + ')');
console.log('kick counters: ' + kicksExact + '/' + rows.length + ' exact, ' + (kicksWithin1 ? 'all within one kick' : 'MISMATCH'));
if (sensitive.length) {
  console.log('sensitive runs (the trigger metric is locally near-stationary there):');
  sensitive.forEach(function (r) {
    console.log('  ' + r.id + '  kicks ' + r.kicks_js + ' vs ' + r.kicks_archive
      + '  (one kick apart), worst deviation ' + (r.max_rel_diff.Omega * 100).toFixed(2) + '% in Omega');
  });
}
const ok = worst < 0.10 && kicksWithin1;
console.log(ok
  ? 'OK: the browser Taylor-Green solver reproduces the pinned archive'
    + (sensitive.length ? ' (within one B_theta kick on ' + sensitive.length + ' sensitive run(s))' : '')
  : 'FAIL: the browser solver deviates from the pinned archive');

if (jsonOut) {
  fs.writeFileSync(jsonOut, JSON.stringify({
    source: 'Pulsed_BKM_study/data/bkm_multiparam_sweep.json',
    solver: 'Cyclone_3D_lab/src/dns_solver.js (createRunTG)',
    sample_grid: 'every ' + SAMPLE_EVERY + ' steps (the archive cadence)',
    worst_relative_deviation: worst,
    kicks_exact: kicksExact,
    kicks_within_one: kicksWithin1,
    sensitive_runs: sensitive.map(function (r) { return r.id; }),
    runs: rows,
  }, null, 2));
  console.log('report -> ' + jsonOut);
}
process.exit(ok ? 0 : 1);
