'use strict';
/* run_reference.js — Node driver for the archived JS solver (dns_solver.js).
 *
 * Produces the reference ledger used to verify the Python (pygyre) and
 * Julia (GyreLab) ports on the same machine:
 *
 *   node run_reference.js <out.json> '<opts-json>'
 *   opts: { family: 'dipole'|'taylor_green', N, Ro, Re, mode, gain, T, dt }
 *
 * The summary is the archived createRun/createRunTG summary (scalars +
 * timeseries + spectrum); qr_live field arrays are dropped (their scalar
 * fractions are already in the summary).
 */
const fs = require('fs');
const path = require('path');
const S = require(path.join(__dirname, 'dns_solver.js'));

const [, , outPath, optsJson] = process.argv;
const opts = JSON.parse(optsJson);
const N = opts.N || 32;

const solver = S.makeSolver(N);
const t0 = process.hrtime.bigint();
const run = S.createRun(solver, opts);
while (!run.done) run.stepOnce();
const summary = run.finish();
const wall = Number(process.hrtime.bigint() - t0) / 1e9;

const clean = {};
for (const k of Object.keys(summary)) {
  if (k === 'qr_live') continue; // field arrays; scalar fractions kept in summary
  clean[k] = summary[k];
}
const out = { opts, N, wall_seconds: Math.round(wall * 100) / 100, summary: clean };
fs.writeFileSync(outPath, JSON.stringify(out));
console.log('done', outPath, 'wall_s', out.wall_seconds,
  'Omega_peak', clean.Omega_peak !== undefined ? clean.Omega_peak : clean.summary);
