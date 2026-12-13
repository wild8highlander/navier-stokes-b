/* ============================================================
   sections/flows — the atlas of twenty real flows
   ------------------------------------------------------------
   The catalogue NSB_FLOWS of the Julia edition of the laboratory
   ships twenty measured ocean and atmosphere flows.  Each one is
   shown with its recorded parameters and with the dimensionless
   numbers derived from them: Reynolds, Ekman, Rossby, Strouhal,
   Froude and the Kolmogorov scale.
   ============================================================ */

import { el, sci, clamp, group } from '../util.js';
import { t, lang } from '../i18n.js';
import { FLOWS } from '../data/flows.js';
import { sectionHead, panel, badge, tile, dataTable, selectRow, callout } from '../ui.js';
import { dimless, profile, catalogueSummary, regimeOf } from '../physics/flows-model.js';
import { line, bar } from '../charts.js';

const CATS = [
  { id: 'all', labelKey: 'flows.filter.all' },
  { id: 'hurricane', labelKey: 'flows.cat.hurricane' },
  { id: 'current', labelKey: 'flows.cat.current' },
  { id: 'jet', labelKey: 'flows.cat.jet' },
  { id: 'wave', labelKey: 'flows.cat.wave' },
  { id: 'space', labelKey: 'flows.cat.space' },
  { id: 'storm', labelKey: 'flows.cat.storm' },
  { id: 'lab', labelKey: 'flows.cat.lab' }
];

const MEDIUMS = [
  { id: 'all', labelKey: 'flows.filter.all' },
  { id: 'air', labelKey: 'flows.medium.air' },
  { id: 'water', labelKey: 'flows.medium.water' },
  { id: 'gas', labelKey: 'flows.medium.gas' }
];

/** The name of a flow in the active language. */
function nameOf(f) { return lang === 'ru' ? f.ru : f.en; }

/** A small SVG of the cross-stream velocity profile of a flow. */
function profileSVG(f, w = 260, h = 74) {
  const pts = [];
  const half = f.model === 'wave' ? 0.5 : 1;
  for (let i = 0; i <= 60; i++) {
    const xi = -half + (2 * half * i) / 60;
    pts.push([xi, profile(f, xi)]);
  }
  const maxV = Math.max(...pts.map(p => p[1]), 1e-6);
  const px = (x) => (x + half) / (2 * half) * (w - 12) + 6;
  const py = (v) => h - 12 - (v / maxV) * (h - 24);
  const d = pts.map((p, i) => (i ? 'L' : 'M') + px(p[0]).toFixed(1) + ' ' + py(p[1]).toFixed(1)).join(' ');
  const area = d + ' L' + px(half).toFixed(1) + ' ' + (h - 12) + ' L' + px(-half).toFixed(1) + ' ' + (h - 12) + ' Z';
  return `<svg viewBox="0 0 ${w} ${h}" width="100%" height="${h}" preserveAspectRatio="none" aria-hidden="true">
    <path d="${area}" fill="url(#flowgrad)" opacity=".45"/>
    <path d="${d}" fill="none" stroke="#2dd4bf" stroke-width="2" stroke-linejoin="round"/>
    <defs><linearGradient id="flowgrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#2dd4bf" stop-opacity=".55"/><stop offset="1" stop-color="#2dd4bf" stop-opacity="0"/>
    </linearGradient></defs>
  </svg>`;
}

export function renderFlows(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({
    kicker: '§10 · real flows',
    title: t('flows.title'),
    lead: t('flows.lead')
  }));

  const summary = catalogueSummary(FLOWS);
  wrap.append(el('div', { class: 'grid grid--4' },
    tile({ k: t('flows.tile.count'), v: String(summary.count), sub: t('flows.tile.countSub') }),
    tile({ k: t('flows.tile.span'), v: summary.span.toExponential(2), sub: t('flows.tile.spanSub') }),
    tile({ k: t('flows.tile.minRe'), v: summary.minRe.Re.toExponential(2), sub: summary.minRe.id }),
    tile({ k: t('flows.tile.maxRe'), v: summary.maxRe.Re.toExponential(2), sub: summary.maxRe.id })
  ));

  /* ---------- filters ---------- */
  const state = { cat: 'all', medium: 'all', q: '', sort: 're', view: 'cards' };

  const chipRow = (items, key) => {
    const row = el('div', { class: 'chips' });
    items.forEach(it => {
      const b = el('button', { class: 'chip chip--btn', type: 'button', 'data-v': it.id }, t(it.labelKey));
      b.addEventListener('click', () => {
        state[key] = it.id;
        row.querySelectorAll('.chip--btn').forEach(x => x.classList.toggle('is-active', x.dataset.v === it.id));
        render();
      });
      if (it.id === 'all') b.classList.add('is-active');
      row.append(b);
    });
    return row;
  };

  const search = el('input', { class: 'input', type: 'search', placeholder: t('flows.search') });
  search.addEventListener('input', () => { state.q = search.value.toLowerCase(); render(); });

  const sortSel = selectRow({
    label: t('flows.sort'),
    options: [
      { value: 're', label: t('flows.sortRe') },
      { value: 'reDesc', label: t('flows.sortReDesc') },
      { value: 'name', label: t('flows.sortName') },
      { value: 'ro', label: t('flows.sortRo') }
    ],
    value: state.sort,
    onChange: v => { state.sort = v; render(); }
  });

  const filterPanel = panel({
    title: t('flows.panels.filters'),
    body: [
      el('div', { class: 'ctrl' }, el('div', { class: 'ctrl__row' }, el('span', { class: 'ctrl__label' }, t('flows.category'))), chipRow(CATS, 'cat')),
      el('div', { class: 'ctrl' }, el('div', { class: 'ctrl__row' }, el('span', { class: 'ctrl__label' }, t('flows.medium'))), chipRow(MEDIUMS, 'medium')),
      search, sortSel
    ]
  });
  wrap.append(filterPanel);

  /* ---------- the chart ---------- */
  const chartCanvas = el('canvas', { class: 'chart' });
  const chartHost = el('div', { class: 'card' },
    el('h4', { class: 'card__title' }, t('flows.chartTitle')),
    chartCanvas,
    el('p', { class: 'tiny dim' }, t('flows.chartNote'))
  );
  wrap.append(chartHost);

  /* ---------- the catalogue ---------- */
  const listHost = el('div', { class: 'grid grid--3 flows__grid' });
  wrap.append(listHost);

  const tableHost = el('div');
  const tablePanel = panel({ title: t('flows.panels.table'), body: tableHost });
  wrap.append(tablePanel);

  function visible() {
    let out = FLOWS.filter(f => {
      if (state.cat !== 'all' && f.cat !== state.cat) return false;
      if (state.medium !== 'all' && f.medium !== state.medium) return false;
      if (state.q) {
        const hay = (f.en + ' ' + f.ru + ' ' + f.id + ' ' + f.src).toLowerCase();
        if (!hay.includes(state.q)) return false;
      }
      return true;
    });
    const d = f => dimless(f);
    if (state.sort === 're') out.sort((a, b) => d(a).Re - d(b).Re);
    else if (state.sort === 'reDesc') out.sort((a, b) => d(b).Re - d(a).Re);
    else if (state.sort === 'ro') out.sort((a, b) => d(b).Ro - d(a).Ro);
    else out.sort((a, b) => nameOf(a).localeCompare(nameOf(b)));
    return out;
  }

  function render() {
    const list = visible();

    // chart — the Reynolds spectrum of the visible flows
    const sorted = [...list].sort((a, b) => dimless(b).Re - dimless(a).Re);
    bar(chartCanvas, {
      categories: sorted.map(f => f.id),
      series: [{ name: 'Re', data: sorted.map(f => dimless(f).Re), color: 'var(--cyan)' }],
      horizontal: true,
      height: Math.max(200, sorted.length * 22 + 60),
      valueFormat: v => {
        const e = Math.floor(Math.log10(Math.max(v, 1)));
        return '10^' + e;
      }
    });

    // cards
    listHost.innerHTML = '';
    list.forEach(f => {
      const d = dimless(f);
      const card = el('article', { class: 'flowcard' });
      card.append(el('header', { class: 'flowcard__head' },
        el('h4', {}, nameOf(f)),
        el('span', { class: 'flowcard__id mono' }, f.id)
      ));
      card.append(el('div', { class: 'flowcard__svg', html: profileSVG(f) }));
      card.append(el('div', { class: 'flowcard__badges' },
        badge('muted', t('flows.cat.' + f.cat)),
        badge('muted', t('flows.medium.' + f.medium)),
        badge(d.regime === 'turbulent' || d.regime === 'fullyTurbulent' ? 'amber' : 'win', t('flows.regime.' + d.regime))
      ));
      const kv = el('dl', { class: 'kv kv--tight' });
      [
        ['U', f.U + ' m/s'],
        ['L', group(f.L) + ' m'],
        ['ν', sci(f.nu) + ' m²/s'],
        ['Re', d.Re.toExponential(3)],
        ['Ro', d.Ro ? d.Ro.toFixed(3) : '—'],
        ['Ek', sci(d.Ek)],
        ['η', d.kolmogorov ? sci(d.kolmogorov) : '—']
      ].forEach(([k, v]) => {
        kv.append(el('dt', {}, k));
        kv.append(el('dd', { class: 'mono' }, v));
      });
      card.append(kv);
      if (f.doc && f.doc.length) {
        const listEl = el('ul', { class: 'flowcard__doc' });
        f.doc.forEach(d2 => listEl.append(el('li', {}, el('b', {}, d2.k + ': '), d2.v)));
        card.append(listEl);
      }
      card.append(el('p', { class: 'tiny dim flowcard__src' }, f.src));
      listHost.append(card);
    });

    if (!list.length) {
      listHost.append(el('p', { class: 'dim' }, t('common.noResults')));
    }

    // table
    tableHost.innerHTML = '';
    tableHost.append(dataTable({
      cols: [
        { label: t('flows.col.name'), key: 'en', render: r => nameOf(r) },
        { label: t('flows.col.model'), key: 'model' },
        { label: 'U', key: 'U' },
        { label: 'L', key: 'L', render: r => group(r.L) },
        { label: 'ν', key: 'nu', render: r => sci(r.nu) },
        { label: 'Re', key: 're', render: r => dimless(r).Re.toExponential(3) },
        { label: 'Ro', key: 'ro', render: r => dimless(r).Ro ? dimless(r).Ro.toFixed(3) : '—' },
        { label: 'Ek', key: 'ek', render: r => sci(dimless(r).Ek) },
        { label: t('flows.col.lat'), key: 'lat' },
        { label: t('flows.col.regime'), key: 'regime', render: r => t('flows.regime.' + dimless(r).regime) }
      ],
      rows: list,
      cls: 'data--compact'
    }));
  }

  render();

  wrap.append(callout(t('flows.honesty'), 'callout--amber'));

  view.append(wrap);

  return () => { };
}
