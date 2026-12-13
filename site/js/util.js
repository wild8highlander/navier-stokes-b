/* ============================================================
   util — tiny DOM + formatting helpers
   ============================================================ */

/** Create an element with props and children. */
export function el(tag, props = {}, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k === 'class') node.className = v;
    else if (k === 'html') node.innerHTML = v;
    else if (k === 'text') node.textContent = v;
    else if (k === 'dataset') Object.assign(node.dataset, v);
    else if (k === 'style' && typeof v === 'object') Object.assign(node.style, v);
    else if (k.startsWith('on') && typeof v === 'function') node.addEventListener(k.slice(2).toLowerCase(), v);
    else if (v === true) node.setAttribute(k, '');
    else node.setAttribute(k, v);
  }
  for (const c of children.flat(4)) {
    if (c === null || c === undefined || c === false) continue;
    node.append(c instanceof Node ? c : document.createTextNode(String(c)));
  }
  return node;
}

export const $  = (sel, root = document) => root.querySelector(sel);
export const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

export function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); return node; }

/* ---------------- numbers ---------------- */

const SI = [
  { v: 1e12, s: 'T' }, { v: 1e9, s: 'G' }, { v: 1e6, s: 'M' },
  { v: 1e3, s: 'k' }
];

/** Compact numeric label: 1234 -> 1.23k */
export function compact(n, digits = 2) {
  if (n === null || n === undefined || Number.isNaN(n)) return '—';
  const a = Math.abs(n);
  if (a === 0) return '0';
  if (a < 1e-4 || a >= 1e6) return n.toExponential(digits);
  for (const { v, s } of SI) {
    if (a >= v) return (n / v).toFixed(digits) + s;
  }
  return Number(n.toPrecision(6)).toString();
}

/** Scientific notation with a fixed mantissa precision: 4.4e-16 */
export function sci(n, digits = 2) {
  if (n === null || n === undefined || Number.isNaN(n)) return '—';
  if (n === 0) return '0';
  const a = Math.abs(n);
  if (a >= 1e-4 && a < 1e6) return String(Number(n.toPrecision(6)));
  return n.toExponential(digits);
}

/** Group the integer part with thin spaces: 1234567 -> 1 234 567 */
export function group(n) {
  if (n === null || n === undefined) return '—';
  return Number(n).toLocaleString('en-US').replace(/,/g, '\u2009');
}

export function bytes(n) {
  if (!n) return '—';
  const u = ['B', 'KB', 'MB', 'GB'];
  let i = 0, v = n;
  while (v >= 1024 && i < u.length - 1) { v /= 1024; i++; }
  return (i === 0 ? v : v.toFixed(1)) + ' ' + u[i];
}

export function pct(n, digits = 2) { return (n * 100).toFixed(digits) + '%'; }

/* ---------------- misc ---------------- */

export function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }

export function debounce(fn, ms = 120) {
  let t;
  return (...a) => { clearTimeout(t); t = setTimeout(() => fn(...a), ms); };
}

export function raf(fn) { return requestAnimationFrame(fn); }

let toastTimer;
export function toast(msg) {
  const t = document.getElementById('toast');
  if (!t) return;
  t.textContent = msg;
  t.classList.add('is-visible');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => t.classList.remove('is-visible'), 2200);
}

export async function copyText(text, okMsg) {
  try {
    await navigator.clipboard.writeText(text);
  } catch {
    const ta = el('textarea', { style: { position: 'fixed', opacity: '0' } });
    ta.value = text;
    document.body.append(ta);
    ta.select();
    try { document.execCommand('copy'); } catch { /* noop */ }
    ta.remove();
  }
  if (okMsg) toast(okMsg);
}

/** Format a value coming from the pinned protocols (string | number). */
export function fmtValue(v, kind) {
  if (v === null || v === undefined || v === '') return '—';
  const n = typeof v === 'number' ? v : Number(v);
  if (kind === 'sci') return sci(n);
  if (kind === 'group') return group(n);
  if (kind === 'compact') return compact(n);
  if (Number.isFinite(n)) {
    if (Math.abs(n) !== 0 && (Math.abs(n) < 1e-4 || Math.abs(n) >= 1e7)) return sci(n);
    return String(Number(n.toPrecision(8)));
  }
  return String(v);
}

/** Load a JSON file next to the site (works over http(s); skipped on file://). */
export async function loadJSON(path) {
  try {
    const r = await fetch(path, { cache: 'no-cache' });
    if (!r.ok) throw new Error(r.status);
    return await r.json();
  } catch { return null; }
}