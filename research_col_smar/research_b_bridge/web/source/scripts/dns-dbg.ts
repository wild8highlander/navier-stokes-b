import { DNS, DNS_DEFAULTS } from '../src/core/dns.ts';
const dns = new DNS({ ...DNS_DEFAULTS, n: 12, steps: 2 });
console.log('after init: energy', dns.energy(), 'eps', dns.dissipation());
const u = dns.physical();
console.log('physical sample', Array.from(u.slice(0, 6)));
dns.step();
console.log('after 1 step: energy', dns.energy(), 'eps', dns.dissipation());
const sp = dns.spectrum();
console.log('E(k)', Array.from(sp.slice(0, 8)));
