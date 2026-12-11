import { DNS, DNS_DEFAULTS } from '../src/core/dns.ts';
const dns = new DNS({ ...DNS_DEFAULTS, n: 12, steps: 2 });
const anyDns = dns as any;
const nl = anyDns.nonlinear();
let nan = 0;
let inf = 0;
for (let i = 0; i < nl.re.length; i++) {
  if (Number.isNaN(nl.re[i])) nan++;
  if (!Number.isFinite(nl.re[i])) inf++;
}
console.log('NL nan', nan, 'nonfinite', inf, 'of', nl.re.length);
const f = anyDns.forcing();
nan = 0;
inf = 0;
for (let i = 0; i < f.re.length; i++) {
  if (Number.isNaN(f.re[i])) nan++;
  if (!Number.isFinite(f.re[i])) inf++;
}
console.log('forcing nan', nan, 'nonfinite', inf);
const pre = anyDns.pre;
nan = 0;
for (let i = 0; i < pre.length; i++) {
  if (!Number.isFinite(pre[i])) nan++;
}
console.log('padded pre nonfinite', nan);
const pphys = anyDns.pphys;
nan = 0;
for (let i = 0; i < pphys.length; i++) {
  if (!Number.isFinite(pphys[i])) nan++;
}
console.log('padded phys nonfinite', nan);