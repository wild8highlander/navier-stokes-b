/* ============================================================
   console — the global laboratory console
   ------------------------------------------------------------
   One store of parameters shared by every interactive section of
   the site: the spectral solvers, the 3D stage and the figure
   renderer all read from it, so a change made in one place is
   visible everywhere.  The values are persisted in localStorage.
   ============================================================ */

import { el, toast } from './util.js';
import { t } from './i18n.js';
import { slider, switchRow, selectRow } from './ui.js';

const KEY = 'nsb.console';

export const DEFAULTS = {
  nu: 0.01,
  N: 16,
  dt: 0.004,
  useB: true,
  bloom: true,
  bloomStrength: 0.85,
  palette: 'viridis',
  particles: 2400,
  autoplay: true,
  quality: 'high'
};

const state = { ...DEFAULTS };
const listeners = new Set();

function load() {
  try {
    const raw = localStorage.getItem(KEY);
    if (!raw) return;
    const saved = JSON.parse(raw);
    for (const k of Object.keys(DEFAULTS)) {
      if (saved[k] !== undefined && typeof saved[k] === typeof DEFAULTS[k]) state[k] = saved[k];
    }
  } catch { /* noop */ }
}
load();

function persist() {
  try { localStorage.setItem(KEY, JSON.stringify(state)); } catch { /* noop */ }
}

export function getParams() { return { ...state }; }

export function setParam(key, value, { silent = false } = {}) {
  if (!(key in DEFAULTS)) return;
  if (state[key] === value) return;
  state[key] = value;
  persist();
  if (!silent) listeners.forEach(fn => { try { fn(state[key], key, getParams()); } catch { /* noop */ } });
}

export function resetParams() {
  Object.assign(state, DEFAULTS);
  persist();
  listeners.forEach(fn => { try { fn(null, null, getParams()); } catch { /* noop */ } });
}

export function subscribe(fn) {
  listeners.add(fn);
  return () => listeners.delete(fn);
}

/* ---------------- the drawer ---------------- */

let drawer = null;
let backdrop = null;
let consoleCloseHook = null;

function buildRow(label, control) {
  return el('div', { class: 'console__row' }, el('label', { class: 'console__label' }, label), control);
}

function open() {
  if (drawer) return;
  backdrop = el('div', { class: 'console__backdrop', onclick: close });
  drawer = el('aside', { class: 'console', role: 'dialog', 'aria-modal': 'false', 'aria-label': t('console.title') });

  const head = el('header', { class: 'console__head' },
    el('div', {},
      el('h4', {}, t('console.title')),
      el('p', { class: 'tiny dim' }, t('console.subtitle'))
    ),
    el('button', { class: 'iconbtn', type: 'button', 'aria-label': t('common.close'), onclick: close },
      el('span', { html: '&times;' })
    )
  );
  drawer.append(head);

  const body = el('div', { class: 'console__body' });

  const nu = slider({
    label: t('console.nu'), min: 0.0002, max: 0.05, step: 0.0002, value: state.nu,
    format: v => v.toExponential(2),
    onInput: v => setParam('nu', v)
  });
  const N = slider({
    label: t('console.N'), min: 8, max: 32, step: 4, value: state.N,
    format: v => v + '³',
    onInput: v => setParam('N', v)
  });
  const dt = slider({
    label: t('console.dt'), min: 0.001, max: 0.02, step: 0.001, value: state.dt,
    format: v => v.toFixed(3),
    onInput: v => setParam('dt', v)
  });
  const particles = slider({
    label: t('console.particles'), min: 400, max: 6000, step: 200, value: state.particles,
    format: v => String(v),
    onInput: v => setParam('particles', v)
  });
  const bloomStrength = slider({
    label: t('console.bloomStrength'), min: 0, max: 2, step: 0.05, value: state.bloomStrength,
    format: v => v.toFixed(2),
    onInput: v => setParam('bloomStrength', v)
  });
  const palette = selectRow({
    label: t('console.palette'),
    options: ['viridis', 'magma', 'inferno', 'ice', 'turbo'].map(p => ({ value: p, label: p })),
    value: state.palette,
    onChange: v => setParam('palette', v)
  });

  body.append(
    el('div', { class: 'console__group' },
      el('h5', {}, t('console.group.solver')),
      nu, N, dt,
      switchRow({
        label: t('console.useB'), checked: state.useB,
        onChange: v => setParam('useB', v)
      })
    ),
    el('div', { class: 'console__group' },
      el('h5', {}, t('console.group.render')),
      switchRow({
        label: t('console.bloom'), checked: state.bloom,
        onChange: v => setParam('bloom', v)
      }),
      bloomStrength,
      particles,
      palette
    ),
    el('div', { class: 'console__group' },
      el('h5', {}, t('console.group.session')),
      el('p', { class: 'tiny dim' }, t('console.persist')),
      el('div', { class: 'row' },
        el('button', { class: 'btn btn--sm btn--plain', type: 'button', onclick: () => { resetParams(); syncUI(); toast(t('console.reset')); } }, t('console.reset')),
        el('button', { class: 'btn btn--sm btn--plain', type: 'button', onclick: close }, t('common.close'))
      )
    )
  );

  drawer.append(body);
  document.body.append(backdrop);
  document.body.append(drawer);
  requestAnimationFrame(() => {
    drawer.classList.add('is-open');
    backdrop.classList.add('is-visible');
  });

  const onKey = e => { if (e.key === 'Escape') close(); };
  document.addEventListener('keydown', onKey);
  consoleCloseHook = () => document.removeEventListener('keydown', onKey);

  function syncUI() {
    nu.setValue(state.nu);
    N.setValue(state.N);
    dt.setValue(state.dt);
    particles.setValue(state.particles);
    bloomStrength.setValue(state.bloomStrength);
  }
}

export function close() {
  if (!drawer) return;
  if (consoleCloseHook) { consoleCloseHook(); consoleCloseHook = null; }
  drawer.classList.remove('is-open');
  backdrop.classList.remove('is-visible');
  const d = drawer, b = backdrop;
  drawer = null; backdrop = null;
  setTimeout(() => { d.remove(); b.remove(); }, 220);
}

export function toggle() { if (drawer) close(); else open(); }
export function isOpen() { return !!drawer; }
