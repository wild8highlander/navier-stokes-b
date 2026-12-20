/* backtest_forecast.js — the SAME leave-one-out experiment as
 * src/backtest_forecast.py (experiment A), but executed through the CLIENT
 * code: Cyclone_3D_lab/src/forecast.js is the module that the browser
 * laboratory loads, so this proves that the numbers the user sees in the
 * page are the numbers the offline backtest reports.
 *
 * The held-out run is removed from its family, the client surrogate is asked
 * for the held-out point, and the error against the archived truth is
 * measured with the same definition on both sides.
 *
 * Usage:  node src/backtest_forecast.js        (JSON on stdout)
 */
'use strict';
const fs = require('fs');
const path = require('path');

const HERE = __dirname;
const ATLAS = path.dirname(path.dirname(HERE));

/* load the client module into this node context */
const forecastSrc = fs.readFileSync(
  path.join(ATLAS, 'Cyclone_3D_lab', 'src', 'forecast.js'), 'utf-8');
const sandbox = { window: undefined, module: undefined };
(0, eval)(forecastSrc);
const NSB_FORECAST = sandbox.window ? sandbox.window.NSB_FORECAST
  : (typeof globalThis.NSB_FORECAST !== 'undefined' ? globalThis.NSB_FORECAST : null);
if (!NSB_FORECAST) { console.error('forecast.js did not export NSB_FORECAST'); process.exit(2); }

const dataset = JSON.parse(fs.readFileSync(
  path.join(HERE, '..', 'data', 'forecast_dataset.json'), 'utf-8'));

function famKey(reg) {
  const family = reg.family || 'taylor_green';
  const mode = reg.mode, gain = reg.gain;
  if (family === 'dipole') {
    const g = (gain === undefined || gain === null) ? (mode === 'ctrl' ? 0 : 1) : gain;
    return family + '|' + mode + '_g' + g;
  }
  if (gain !== undefined && gain !== null && gain > 0) return family + '|' + mode + '_g' + gain;
  if (mode === 'ctrl') return family + '|ctrl_g0';
  return family + '|' + mode + '_g0';
}

function axisOf(members) {
  return members.every(function (r) { return r.Ro !== undefined && r.Ro !== null; }) ? 'Ro' : 'Re';
}

const byFamily = {};
dataset.regimes.forEach(function (r) {
  const k = famKey(r);
  (byFamily[k] = byFamily[k] || []).push(r);
});

const rows = [];
Object.keys(byFamily).sort().forEach(function (key) {
  const members = byFamily[key];
  if (members.length < 2) return;
  const axis = axisOf(members);
  members.sort(function (a, b) { return a[axis] - b[axis]; });
  members.forEach(function (held) {
    // the reduced archive: the held-out run is not there any more
    const reduced = Object.assign({}, dataset, {
      regimes: dataset.regimes.filter(function (r) { return r.id !== held.id; }),
    });
    const FC = NSB_FORECAST.create(reduced);
    const q = { family: held.family, mode: held.mode, gain: held.gain };
    q[axis] = held[axis];
    const sur = FC.surrogate(q);
    if (!sur.ok) { console.error('surrogate failed for ' + held.id + ': ' + sur.reason); process.exit(3); }
    const n = Math.min(sur.full.Omega.length, held.trajectory.Omega.length);
    const errs = [];
    let rel = 0;
    for (let i = 0; i < n; i++) {
      const e = sur.full.Omega[i] - held.trajectory.Omega[i];
      errs.push(e);
      rel += Math.abs(e) / Math.max(Math.abs(held.trajectory.Omega[i]), 1e-12);
    }
    const mae = errs.reduce(function (a, b) { return a + Math.abs(b); }, 0) / n;
    const rmse = Math.sqrt(errs.reduce(function (a, b) { return a + b * b; }, 0) / n);
    const trueMean = held.trajectory.Omega.slice(0, n)
      .reduce(function (a, b) { return a + Math.abs(b); }, 0) / n;
    rows.push({
      family: key,
      axis: axis,
      held_out: held.id,
      omega: {
        n: n,
        mae: mae,
        rmse: rmse,
        nrmse: rmse / Math.max(trueMean, 1e-12),
      },
      mean_rel_pct: 100 * rel / n,
      peak_pred: sur.targets.Omega_peak,
      peak_true: held.targets.Omega_peak,
      peak_rel_pct: 100 * (sur.targets.Omega_peak - held.targets.Omega_peak)
        / Math.max(Math.abs(held.targets.Omega_peak), 1e-12),
    });
  });
});

process.stdout.write(JSON.stringify({
  source: 'Cyclone_3D_lab/src/forecast.js (the client module)',
  surrogate_leave_one_out: rows,
}, null, 2));
