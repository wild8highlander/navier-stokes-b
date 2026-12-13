/* ============================================================
   programs — the executed open problems P1–P7
   Every number comes from the pinned JSON protocols.
   ============================================================ */

import { el, sci, group } from '../util.js';
import { t, pick } from '../i18n.js';
import { PROGRAMS } from '../data/programs.js';
import { sectionHead, card, grid, tile, badge, dataTable, codeBlock, btn } from '../ui.js';
import { line, bar, palette, themeColor } from '../charts.js';

const P = Object.fromEntries(PROGRAMS.map(p => [p.label, p]));
P.P7 = {
  label: 'P7',
  file: 'verification/lean4/',
  title_ru: 'Реестр формализации Lean 4: 352 теоремы, 0 sorry, 0 проектных аксиом',
  command: 'cd verification/lean4 && lake build && lake env lean Tests/AxiomAudit.lean',
  params: { toolchain: 'Lean 4 v4.14 + Mathlib v4.14.0', theorems: 352, sorry: 0, project_axioms: 0, audited: 128 },
  doc: {}
};

/* --- headline copy, kept in sync with the registered protocol --- */
const META = {
  P1: { figure: 'assets/figures/fig_b_anatomy.png', effect: false,
        metrics: [['prog.m.p1a', '1.5e-16'], ['prog.m.p1b', '0.00e+00'], ['prog.m.p1c', '1.17e-7 m (0.010 %)']] },
  P2: { figure: 'assets/figures/fig_convergence_l16.png', effect: true,
        metrics: [['prog.m.p2a', '3.994'], ['prog.m.p2b', '0.9999978567'], ['prog.m.p2c', '3.3e-16']] },
  P3: { figure: 'assets/charts/chart_timeline.png', effect: false,
        metrics: [['prog.m.p3a', '19.64'], ['prog.m.p3b', '≤ 2.1e-11'], ['prog.m.p3c', '0.246']] },
  P4: { figure: 'assets/charts/chart_universality.png', effect: false,
        metrics: [['prog.m.p4a', '9.3e-7'], ['prog.m.p4b', '4.8 %'], ['prog.m.p4c', '2000 × 4']] },
  P5: { figure: 'assets/figures/fig_kdv_bfamily.png', effect: true,
        metrics: [['prog.m.p5a', '4.2135 → 3.8746'], ['prog.m.p5b', '1.16 %'], ['prog.m.p5c', '0.75 %']] },
  P6: { figure: 'assets/figures/fig_p6_universality.png', effect: false,
        metrics: [['prog.m.p6a', '9.5e-15'], ['prog.m.p6b', '4.4e-16'], ['prog.m.p6c', '200 000']] },
  P7: { figure: 'assets/figures/fig_verification_matrix.png', effect: true,
        metrics: [['prog.m.p7a', '0'], ['prog.m.p7b', '0'], ['prog.m.p7c', '128']] }
};

export function renderPrograms(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({ kicker: '§3 · §10', title: t('prog.title'), lead: t('prog.lead') }));

  const list = el('div', { class: 'stack stack--tight' });

  const filters = el('div', { class: 'toolbar' });
  const group = el('div', { class: 'filter-group' });
  const mkFilter = (id, label) => {
    const b = el('button', { class: 'filter', type: 'button', 'aria-pressed': id === 'all' ? 'true' : 'false' }, label);
    b.addEventListener('click', () => {
      group.querySelectorAll('.filter').forEach(x => x.setAttribute('aria-pressed', 'false'));
      b.setAttribute('aria-pressed', 'true');
      applyFilter(id);
    });
    return b;
  };
  group.append(mkFilter('all', t('common.all')), mkFilter('effect', t('common.effect')), mkFilter('bound', t('common.bound')));
  filters.append(group);
  filters.append(el('div', { class: 'toolbar__spacer' }));
  filters.append(el('div', { class: 'row' },
    badge('info', t('prog.badgeExecuted')),
    badge('bound', t('prog.badgeSummary'))
  ));
  wrap.append(filters);

  const items = [];
  ['P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7'].forEach((id, idx) => {
    const node = buildProgram(id, idx);
    items.push({ id, node, meta: META[id] });
    list.append(node);
  });
  wrap.append(list);

  function applyFilter(kind) {
    items.forEach(it => {
      const isEffect = it.meta.effect;
      const show = kind === 'all' || (kind === 'effect' ? isEffect : !isEffect);
      it.node.style.display = show ? '' : 'none';
    });
  }

  /* ---- headline residuals chart ---- */
  const resid = el('section', { class: 'mt-6' });
  resid.append(sectionHead({ title: t('prog.chart.residuals'), lead: t('prog.residuals.note') }));
  const chartCard = el('div', { class: 'chart' });
  chartCard.append(el('div', { class: 'chart__head' },
    el('div', { class: 'chart__title' }, t('prog.chart.residuals')),
    el('div', { class: 'chart__sub' }, 'log₁₀ · machine-identity floor ≈ 1e-16')
  ));
  const canvas = el('canvas', { height: 300 });
  const legend = el('div', { class: 'chart__legend' });
  chartCard.append(canvas, legend);
  resid.append(chartCard);
  wrap.append(resid);

  const residuals = [
    ['P1 growth vs analytics', 1.5e-16],
    ['P1 signed injection', 0],
    ['P2 grid agreement', 3.3e-16],
    ['P2 RK4 order error', 6e-3],
    ['P3 |ΔNu|/Nu', 2.1e-11],
    ['P4 |Δσ_y|/σ_y', 9.3e-7],
    ['P5 vapour balance', 7.5e-3],
    ['P6 worst angle', 9.5e-15],
    ['L2 RᵀR − I', 4.4e-16],
    ['L3 RK4 order', 4.0008],
    ['L4 energy error', 2.2e-16]
  ];
  // log scale cannot show 0 — clamp to the double floor and mark it
  const floor = 1e-18;
  requestAnimationFrame(() => {
    line(canvas, {
      series: [{
        name: t('prog.chart.residuals'),
        data: residuals.map((r, i) => [i + 1, Math.max(r[1], floor)]),
        color: themeColor('--teal'), fill: true, width: 0
      }, {
        name: 'double-precision floor',
        data: [[1, 2.22e-16], [residuals.length, 2.22e-16]],
        color: themeColor('--rose'), dash: [5, 4], width: 1.6
      }],
      logY: true,
      xLabel: 'recorded value',
      yLabel: 'residual',
      xTickFormat: v => String(Math.round(v)),
      yTickFormat: v => sci(v, 0),
      height: 300,
      legendEl: legend,
      markers: true
    });
  });

  view.append(wrap);
}

/* ---------------- one program card ---------------- */

function buildProgram(id, index) {
  const data = P[id];
  const meta = META[id];
  const q = t('prog.' + id.toLowerCase() + '.q');
  const crit = t('prog.' + id.toLowerCase() + '.crit');
  const out = t('prog.' + id.toLowerCase() + '.out');

  const node = el('article', { class: 'prog' });

  const head = el('button', { class: 'prog__head', type: 'button', 'aria-expanded': 'false' });
  head.append(el('div', { class: 'prog__id' }, id));
  const mid = el('div', {});
  mid.append(el('div', { class: 'prog__title' }, q));
  mid.append(el('div', { class: 'prog__sub' }, data.title_ru || ''));
  head.append(mid);
  head.append(el('div', { class: 'row' },
    meta.effect ? badge('win', t('common.effect')) : badge('bound', t('common.bound')),
    el('span', { class: 'acc__chev', html: '&#9662;' })
  ));
  node.append(head);

  const body = el('div', { class: 'prog__body' });
  body.hidden = true;
  head.addEventListener('click', () => {
    body.hidden = !body.hidden;
    head.setAttribute('aria-expanded', String(!body.hidden));
  });

  const inner = el('div', { class: 'prog__grid' });

  // metrics
  inner.append(el('div', {},
    el('div', { class: 'tile__k mb-3' }, t('common.metrics')),
    grid(meta.metrics.map(m => tile({ k: t(m[0]), v: m[1] })), 'grid--4')
  ));

  // criteria & outcome
  inner.append(el('div', {},
    el('div', { class: 'tile__k mb-3' }, t('common.criteria')),
    el('p', { class: 'small' }, crit),
    el('div', { class: 'tile__k mb-3', style: { marginTop: '14px' } }, t('common.outcome')),
    el('p', { class: 'small' }, out)
  ));

  body.append(inner);

  // figure
  if (meta.figure) {
    body.append(el('figure', { style: { margin: '0 0 18px', textAlign: 'center' } },
      el('img', { src: meta.figure, alt: '', loading: 'lazy', style: { maxHeight: '320px', margin: '0 auto', border: '1px solid var(--line)', borderRadius: 'var(--r-md)' } })
    ));
  }

  // chart
  const chartHost = el('div', { class: 'mt-4' });
  body.append(chartHost);
  requestAnimationFrame(() => buildChart(id, chartHost));

  // parameters
  const params = data.params || {};
  const rows = Object.entries(params).map(([k, v]) => ({
    k,
    v: typeof v === 'number' ? (Number.isInteger(v) ? group(v) : sci(v, 6)) : String(v)
  }));
  if (rows.length) {
    body.append(el('div', { class: 'tile__k mt-5 mb-3' }, t('prog.params')));
    body.append(dataTable({
      cols: [{ key: 'k', label: 'parameter', cls: 'num' }, { key: 'v', label: 'value', cls: 'num' }],
      rows
    }));
  }

  // command + source
  body.append(el('div', { class: 'row mt-4' },
    codeBlock(data.command || '', { copy: true }),
    el('a', { class: 'btn btn--sm btn--plain', href: 'https://github.com/wild8highlander/navier-stokes-b/blob/main/' + data.file, target: '_blank', rel: 'noopener' }, t('common.source'))
  ));

  node.append(body);
  return node;
}

/* ---------------- per-program charts ---------------- */

function buildChart(id, host) {
  const data = P[id];
  const f = data.doc || {};
  const mkChart = (title, sub, draw) => {
    const card = el('div', { class: 'chart' });
    card.append(el('div', { class: 'chart__head' },
      el('div', { class: 'chart__title' }, title),
      sub ? el('div', { class: 'chart__sub' }, sub) : null
    ));
    const canvas = el('canvas', { height: 260 });
    const legend = el('div', { class: 'chart__legend' });
    card.append(canvas, legend);
    host.append(card);
    requestAnimationFrame(() => draw(canvas, legend));
  };

  const pair = (a, b) => a.map((v, i) => [b[i], v]);

  if (id === 'P1') {
    const t1 = f['modes.true_nse.t_series'], s1 = f['modes.true_nse.sigma_perp_series'];
    const t2 = f['modes.b_rotation.t_series'], s2 = f['modes.b_rotation.sigma_perp_series'];
    if (t1 && s1 && t2 && s2) {
      mkChart('σ⊥(t) — droplet growth, both modes', 'paired seeds · N = 64³', (c, lg) => {
        line(c, {
          series: [
            { name: 'true NSE', data: pair(s1, t1), color: themeColor('--cyan'), width: 2.2 },
            { name: 'b-rotation', data: pair(s2, t2), color: themeColor('--teal'), width: 2.2, dash: [4, 3] }
          ],
          xLabel: 't (s)', yLabel: 'σ⊥ (m)', height: 260, legendEl: lg,
          xTickFormat: v => v.toFixed(2), yTickFormat: v => v.toExponential(2)
        });
      });
    }
  }

  if (id === 'P2') {
    const c = data.doc;
    const ns = ['N32', 'N64', 'N128'];
    const vals = ns.map(n => c['convergence.' + n + '.I_om']).filter(v => v !== undefined);
    if (vals.length) {
      mkChart(t('prog.chart.convergence'), 'I_Ω at N = 32, 64, 128', (cv, lg) => {
        line(cv, {
          series: [{ name: 'I_Ω(N)', data: ns.map((n, i) => [i + 1, vals[i]]), color: themeColor('--teal'), width: 2.4, fill: true, pointLabel: String(vals[vals.length - 1]) }],
          xLabel: 'grid N (index)', yLabel: 'I_Ω',
          xTickFormat: v => String(Math.round(v)),
          yTickFormat: v => v.toFixed(6),
          height: 260, legendEl: lg, markers: true
        });
      });
    }
    const factorRows = Object.keys(c).filter(k => k.startsWith('factor.') && k.endsWith('.factor_b_on_off')).map(k => ({
      k: k.replace('factor.', '').replace('.factor_b_on_off', ''),
      v: c[k]
    }));
    if (factorRows.length) {
      host.append(el('div', { class: 'tile__k mt-4 mb-3' }, t('prog.factorTitle')));
      host.append(dataTable({
        cols: [{ key: 'k', label: 'configuration' }, { key: 'v', label: 'F', cls: 'num' }],
        rows: factorRows
      }));
    }
  }

  if (id === 'P3') {
    const tA = f['runs.true_nse.t_series'], nA = f['runs.true_nse.Nu_series'];
    const tB = f['runs.b_rotation.t_series'], nB = f['runs.b_rotation.Nu_series'];
    if (tA && nA) {
      mkChart(t('prog.chart.nu'), 'Boussinesq · free slip · 72×144 · Gr = 10⁶', (c, lg) => {
        line(c, {
          series: [
            { name: 'true NSE', data: pair(nA, tA), color: themeColor('--cyan'), width: 2.2 },
            ...(tB && nB ? [{ name: 'b-rotation', data: pair(nB, tB), color: themeColor('--teal'), width: 2, dash: [4, 3] }] : [])
          ],
          xLabel: 't', yLabel: 'Nu', height: 260, legendEl: lg,
          xTickFormat: v => v.toFixed(3), yTickFormat: v => v.toFixed(1)
        });
      });
    }
  }

  if (id === 'P4') {
    const runs = (data.doc && data.doc.runs) || [];
    const byMode = {};
    runs.forEach(r => { (byMode[r.mode] = byMode[r.mode] || []).push(r); });
    const keys = Object.keys(byMode);
    if (keys.length) {
      mkChart(t('prog.chart.sigma'), 'Re = 2000 · 128² · 2000 tracers · 4 seeds', (c, lg) => {
        const series = [];
        keys.forEach((m, mi) => {
          byMode[m].forEach((r, si) => {
            if (!r.t || !r.sigma2) return;
            series.push({
              name: m + ' · seed ' + (r.seed ?? (si + 1)),
              data: r.sigma2.map((v, i) => [r.t[i], v]),
              color: palette(mi * 4 + si),
              width: 1.6
            });
          });
        });
        line(c, { series, xLabel: 't', yLabel: 'σ²', height: 260, legendEl: lg, xTickFormat: v => v.toFixed(2), yTickFormat: v => v.toExponential(1) });
      });
    }
    const a = f['analysis.mean_sigma_y_base'], b = f['analysis.mean_sigma_y_b'];
    if (a !== undefined && b !== undefined) {
      host.append(el('div', { class: 'tile__k mt-4 mb-3' }, t('prog.ensembleTitle')));
      host.append(dataTable({
        cols: [
          { key: 'k', label: t('th.quantity') },
          { key: 'v', label: 'value', cls: 'num' }
        ],
        rows: [
          { k: t('prog.meanBase'), v: sci(a, 6) },
          { k: t('prog.meanB'), v: sci(b, 6) },
          { k: t('prog.deltaSigma'), v: sci(f['analysis.delta_sigma_y'], 3) },
          { k: t('prog.threshold'), v: sci(f['analysis.2s_over_sigma'], 3) }
        ]
      }));
    }
  }

  if (id === 'P5') {
    const tA = f['runs.one_way.t_series'], sA = f['runs.one_way.S_min_series'];
    const tB = f['runs.two_way.t_series'], sB = f['runs.two_way.S_min_series'];
    if (tA && sA) {
      mkChart(t('prog.chart.smin'), 'vapour sink + Stokes reaction, two-way feedback', (c, lg) => {
        line(c, {
          series: [
            { name: 'one-way', data: pair(sA, tA), color: themeColor('--cyan'), width: 2.2 },
            ...(tB && sB ? [{ name: 'two-way feedback', data: pair(sB, tB), color: themeColor('--amber'), width: 2.2 }] : [])
          ],
          xLabel: 't (s)', yLabel: 'S_min', height: 260, legendEl: lg,
          xTickFormat: v => v.toFixed(2), yTickFormat: v => v.toFixed(2)
        });
      });
    }
  }

  if (id === 'P6') {
    const g = (data.doc && data.doc.geometries) || {};
    const keys = Object.keys(g);
    const rows = keys.map(k => ({
      k,
      ang: g[k].max_abs_angle_minus_theta_b,
      nrm: g[k].max_norm_deviation
    }));
    host.append(el('div', { class: 'tile__k mb-3' }, t('prog.chart.geom')));
    host.append(dataTable({
      cols: [
        { key: 'k', label: 'geometry', cls: 'lab' },
        { key: 'ang', label: 'max |angle − θ_b|', cls: 'num' },
        { key: 'nrm', label: 'max |‖u′‖ − ‖u‖|', cls: 'num' }
      ],
      rows
    }));
    const c = el('div', { class: 'chart mt-4' });
    c.append(el('div', { class: 'chart__head' },
      el('div', { class: 'chart__title' }, t('prog.chart.geom')),
      el('div', { class: 'chart__sub' }, '200 000 points per geometry · log scale')
    ));
    const canvas = el('canvas', { height: 260 });
    c.append(canvas);
    host.append(c);
    requestAnimationFrame(() => {
      bar(canvas, {
        categories: rows.map(r => r.k),
        series: [{
          name: 'max |angle − θ_b|',
          color: themeColor('--teal'),
          data: rows.map(r => r.ang)
        }],
        horizontal: true,
        height: 260,
        valueFormat: v => sci(v, 0)
      });
    });
  }

  if (id === 'P7') {
    host.append(el('div', { class: 'callout' }, el('p', { html: t('prog.p7.out') })));
    host.append(el('div', { class: 'row mt-4' },
      btn(t('nav.verification'), '#/verification', { cls: 'btn btn--ghost btn--sm' })
    ));
  }
}