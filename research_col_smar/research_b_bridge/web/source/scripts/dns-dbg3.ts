import { DNS, DNS_DEFAULTS } from '../src/core/dns.ts';
const dns = new DNS({ ...DNS_DEFAULTS, n: 12, steps: 2 });
const a = dns as any;
let nmodes = 0;
let minKm = 1e9;
let maxKm = -1e9;
let maskOn = 0;
for (let idx = 0; idx < a.kmag.length; idx++) {
  if (a.kmag[idx] <= 2.5 && a.kmag[idx] > 0.5 && a.mask[idx]) nmodes++;
  if (a.mask[idx]) maskOn++;
  minKm = Math.min(minKm, a.kmag[idx]);
  maxKm = Math.max(maxKm, a.kmag[idx]);
}
console.log('nmodes', nmodes, 'maskOn', maskOn, 'kmag range', minKm, maxKm);
console.log('crit', a.crit, 'nz', a.nz, 'n', a.n);
const kx = a.kx;
console.log('kx', Array.from(kx));
console.log('kz', Array.from(a.kz));