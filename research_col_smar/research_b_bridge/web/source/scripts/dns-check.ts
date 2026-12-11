import { DNS, DNS_DEFAULTS } from '../src/core/dns.ts';
import { fitKolmogorovConstant } from '../src/core/skCore.ts';

const n = Number(process.argv[2] || 24);
const steps = Number(process.argv[3] || 60);
const t0 = Date.now();
const dns = new DNS({ ...DNS_DEFAULTS, n, steps, statSkip: Math.floor(steps / 3) });
console.log('grid', n, 'padded', dns.npad, 'crit', dns.crit);
for (let s = 0; s < steps; s++) {
  dns.step();
  if (s % 10 === 0 || s === steps - 1) {
    const d = dns.diagnostics(s);
    console.log('step', s, 'E=', d.energy.toFixed(5), 'eps=', d.eps.toExponential(3), 'uRMS=', d.uRms.toFixed(4), 'ReLam=', d.reLambda.toFixed(1));
  }
}
const t1 = Date.now();
console.log('elapsed', ((t1 - t0) / 1000).toFixed(2), 's,', ((t1 - t0) / steps).toFixed(1), 'ms per step');
const e = dns.spectrum();
const k = Array.from(e.keys());
const fit = fitKolmogorovConstant(k, e, 3, Math.min(8, Math.floor(n / 3)), dns.dissipation());
console.log('E(k):', Array.from(e.slice(1, 9)).map(v => v.toExponential(2)).join(' '));
console.log('C_K fit', fit.ck.toFixed(3), 'free slope', fit.slopeFree.toFixed(3));