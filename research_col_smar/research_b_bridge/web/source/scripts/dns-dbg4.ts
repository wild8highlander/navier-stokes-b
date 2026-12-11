import { DNS, DNS_DEFAULTS } from '../src/core/dns.ts';
const dns = new DNS({ ...DNS_DEFAULTS, n: 24, steps: 3 });
const show = (tag: string) => {
  const e = dns.spectrum();
  console.log(tag, 'E=', dns.energy().toFixed(4), 'E(k):', Array.from(e.slice(1, 10)).map(v => v.toExponential(2)).join(' '));
};
show('init ');
dns.step();
show('step1');
dns.step();
show('step2');
const a = dns as any;
console.log('crit', a.crit, 'npad', a.npad, 'npnz', a.npnz, 'nz', a.nz);
console.log('kmax', Math.max(...a.kmag));