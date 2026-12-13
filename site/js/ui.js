/* ============================================================
   ui — shared UI components
   ============================================================ */

import { el, copyText, toast } from './util.js';
import { t } from './i18n.js';

/* ---------- layout helpers ---------- */

export function sectionHead({ kicker, title, lead, extra }) {
  return el('header', { class: 'section-head' },
    kicker ? el('div', { class: 'section-head__kicker' }, kicker) : null,
    el('h1', { html: title }),
    lead ? el('p', { html: lead }) : null,
    extra || null
  );
}

export function card(children, cls = '') {
  return el('div', { class: 'card ' + cls }, ...(Array.isArray(children) ? children : [children]));
}

export function grid(children, cols = 'grid--3') {
  return el('div', { class: 'grid ' + cols }, ...(Array.isArray(children) ? children : [children]));
}

export function stack(children, cls = '') {
  return el('div', { class: 'stack ' + cls }, ...(Array.isArray(children) ? children : [children]));
}

/* ---------- tiles ---------- */

export function tile({ k, v, sub, accent, title }) {
  const node = el('div', { class: 'tile', title: title || '' },
    el('div', { class: 'tile__k' }, k),
    el('div', { class: 'tile__v' }, v),
    sub ? el('div', { class: 'tile__sub' }, sub) : null
  );
  if (accent) node.style.setProperty('--tile-accent', accent);
  return node;
}

/* ---------- badges ---------- */

export function badge(kind, text) {
  return el('span', { class: 'badge badge--' + kind }, el('span', { class: 'badge__dot' }), text);
}

export function verdictBadge(v) {
  const k = String(v || '').toUpperCase();
  if (k === 'WIN') return badge('win', t('common.win'));
  if (k === 'DRAW') return badge('draw', t('common.draw'));
  if (k === 'LOSS') return badge('loss', t('common.loss'));
  return badge('muted', v || '—');
}

/* ---------- tables ---------- */

export function dataTable({ cols, rows, caption, cls = '' }) {
  const table = el('table', { class: 'data ' + cls });
  if (caption) table.append(el('caption', {}, caption));
  const thead = el('thead');
  const tr = el('tr');
  cols.forEach(c => tr.append(el('th', { class: c.cls || '', scope: 'col' }, c.label)));
  thead.append(tr);
  table.append(thead);
  const tbody = el('tbody');
  rows.forEach(r => {
    const row = el('tr');
    if (r._cls) row.className = r._cls;
    cols.forEach(c => {
      const cell = el('td', { class: c.cls || '' });
      const v = typeof c.render === 'function' ? c.render(r) : r[c.key];
      if (v instanceof Node) cell.append(v);
      else if (Array.isArray(v)) v.forEach(x => { if (x instanceof Node) cell.append(x); else if (x != null) cell.append(document.createTextNode(String(x))); });
      else cell.textContent = v === undefined || v === null || v === '' ? '—' : String(v);
      row.append(cell);
    });
    tbody.append(row);
  });
  table.append(tbody);
  return el('div', { class: 'table-wrap' }, table);
}

/* ---------- accordion ---------- */

export function accordion({ title, meta, body, open = false }) {
  const details = el('details', { class: 'acc' });
  if (open) details.open = true;
  const summary = el('summary', { class: 'acc__head' });
  summary.append(el('span', { class: 'acc__chev', html: '&#9656;' }));
  summary.append(el('span', { html: title }));
  if (meta) summary.append(el('span', { style: { marginLeft: 'auto', display: 'flex', gap: '8px', alignItems: 'center' } }, ...(Array.isArray(meta) ? meta : [meta])));
  details.append(summary);
  const bodyNode = el('div', { class: 'acc__body' });
  (Array.isArray(body) ? body : [body]).forEach(b => b && bodyNode.append(b));
  details.append(bodyNode);
  return details;
}

/* ---------- code ---------- */

export function codeBlock(code, { label, copy = true } = {}) {
  const pre = el('pre');
  pre.append(el('code', {}, code));
  const wrap = el('div', { class: 'codeblock' }, pre);
  if (label) wrap.append(el('div', { class: 'tiny dim', style: { marginTop: '6px' } }, label));
  if (copy) {
    const btn = el('button', { class: 'copy', type: 'button' }, t('common.copy'));
    btn.addEventListener('click', () => copyText(code, t('common.copied')));
    wrap.append(btn);
  }
  return wrap;
}

/* ---------- buttons & links ---------- */

export function btn(label, href, { cls = 'btn', icon = false, external = false } = {}) {
  const node = el('a', { class: cls, href }, label);
  if (external) { node.target = '_blank'; node.rel = 'noopener noreferrer'; }
  if (icon) node.append(el('span', { class: 'btn__arrow', html: '&rarr;' }));
  return node;
}

export function chip(text, variant = '') {
  return el('span', { class: 'chip ' + variant }, text);
}

export function tag(text) { return el('span', { class: 'tag' }, text); }

/* ---------- panels & controls ---------- */

export function panel({ title, actions, body, cls = '' }) {
  const head = el('div', { class: 'panel__head' }, el('h4', {}, title));
  if (actions) head.append(el('div', { class: 'row' }, ...(Array.isArray(actions) ? actions : [actions])));
  const bodyNode = el('div', { class: 'panel__body' });
  (Array.isArray(body) ? body : [body]).forEach(b => b && bodyNode.append(b));
  return el('div', { class: 'panel ' + cls }, head, bodyNode);
}

export function slider({ label, min, max, step = 0.001, value, format = v => String(v), onInput, hint }) {
  const out = el('span', { class: 'ctrl__value' }, format(value));
  const input = el('input', { type: 'range', min, max, step, value });
  const paint = () => {
    const pct = ((input.value - min) / (max - min)) * 100;
    input.style.setProperty('--pct', pct + '%');
  };
  paint();
  input.addEventListener('input', () => {
    out.textContent = format(Number(input.value));
    paint();
    onInput(Number(input.value));
  });
  const node = el('div', { class: 'ctrl' },
    el('div', { class: 'ctrl__row' }, el('span', { class: 'ctrl__label' }, label), out),
    input,
    hint ? el('div', { class: 'ctrl__hint' }, hint) : null
  );
  node.setValue = v => { input.value = v; out.textContent = format(Number(v)); paint(); };
  node.input = input;
  return node;
}

export function switchRow({ label, checked = false, onChange }) {
  const input = el('input', { type: 'checkbox' });
  input.checked = checked;
  input.addEventListener('change', () => onChange(input.checked));
  return el('label', { class: 'switch' }, input, el('span', { class: 'switch__track' }), el('span', {}, label));
}

export function selectRow({ label, options, value, onChange }) {
  const sel = el('select', { class: 'picker' });
  options.forEach(o => {
    const opt = el('option', { value: o.value }, o.label);
    if (o.value === value) opt.selected = true;
    sel.append(opt);
  });
  sel.addEventListener('change', () => onChange(sel.value));
  return el('div', { class: 'ctrl' },
    label ? el('div', { class: 'ctrl__row' }, el('span', { class: 'ctrl__label' }, label)) : null,
    sel
  );
}

/* ---------- figures ---------- */

export function figureCard({ src, caption, name, onOpen, kind = 'figure' }) {
  const media = el('div', { class: 'figure-card__media' });
  if (kind === 'animation') media.append(el('img', { src, alt: caption, loading: 'lazy', decoding: 'async' }));
  else media.append(el('img', { src, alt: caption, loading: 'lazy', decoding: 'async' }));
  const node = el('figure', { class: 'figure-card', style: { margin: '0' } },
    media,
    el('figcaption', { class: 'figure-card__cap' }, caption, name ? el('span', { class: 'figure-card__name' }, name) : null)
  );
  node.addEventListener('click', () => onOpen && onOpen({ src, caption }));
  return node;
}

/* ---------- misc ---------- */

export function callout(children, variant = '') {
  const node = el('div', { class: 'callout ' + variant });
  (Array.isArray(children) ? children : [children]).forEach(c => {
    if (c instanceof Node) node.append(c);
    else node.append(el('p', { html: c }));
  });
  return node;
}

export function kv(pairs) {
  const dl = el('dl', { class: 'kv' });
  pairs.forEach(([k, v]) => {
    dl.append(el('dt', {}, k));
    const dd = el('dd');
    if (v instanceof Node) dd.append(v);
    else dd.textContent = v;
    dl.append(dd);
  });
  return dl;
}

export function progressBar(ratio, color) {
  const bar = el('span');
  if (color) bar.style.background = color;
  return el('div', { class: 'progress' }, bar);
}

export function statStrip(items) {
  return el('div', { class: 'stat-strip' }, ...items.map(i =>
    el('div', {}, el('div', { class: 'tile__k' }, i.k), el('div', { class: 'tile__v', style: { fontSize: '1.1rem' } }, i.v))
  ));
}

export function labPill(id) { return el('span', { class: 'lab-pill' }, id); }
/* ---------- lightbox (shared) ---------- */
export function openLightbox(src, caption) {
  const lb = document.getElementById('lightbox');
  const img = document.getElementById('lightboxImg');
  const cap = document.getElementById('lightboxCap');
  if (!lb) return;
  img.src = src;
  img.alt = caption || '';
  cap.textContent = caption || '';
  lb.hidden = false;
}
