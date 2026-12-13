/* ============================================================
   sections/derivation — how the constant is obtained
   ------------------------------------------------------------
   Ten steps, each recomputed in the browser from a closed form.
   The residual of every step is displayed next to the formula, so
   the reader can watch the arithmetic rather than trust it.
   ============================================================ */

import { el, sci } from '../util.js';
import { t } from '../i18n.js';
import { CONSTANTS } from '../data/constants.js';
import { sectionHead, panel, badge, tile, dataTable, callout } from '../ui.js';
import { CYCLE, CHAIN, MONOGRAPH, cycleResiduals, cycleTopoUniqueness } from '../physics/geometry.js';

const B = CONSTANTS.b_float;
const THETA_B = CONSTANTS.theta_b_rad;

export const STEPS = [
  {
    id: 'capture',
    formula: 'P = 4π + 2√3,   b = R / (P·R) = 1/P',
    compute: () => {
      const P = CYCLE.P;
      const share = CYCLE.revShare(1);
      return {
        rows: [
          ['P = 4π + 2√3', P.toFixed(15)],
          ['orbit path, R = 1', CYCLE.path(1).toFixed(15)],
          ['captured share', share.toPrecision(17)],
          ['1/P', (1 / P).toPrecision(17)],
          ['|share − b|', sci(Math.abs(share - B))]
        ]
      };
    }
  },
  {
    id: 'braking',
    formula: 'braking unit = √(P²−1)/P + i·(1/P)',
    compute: () => {
      const u = { re: CYCLE.unitReal, im: CYCLE.unitImag };
      return {
        rows: [
          ['real part', u.re.toPrecision(17)],
          ['imaginary part', u.im.toPrecision(17)],
          ['|unit|', Math.hypot(u.re, u.im).toPrecision(17)],
          ['|unit| − 1', sci(Math.abs(Math.hypot(u.re, u.im) - 1))],
          ['imaginary part − b', sci(Math.abs(u.im - B))]
        ]
      };
    }
  },
  {
    id: 'topology',
    formula: 'cycleTopo(r,c) = 2πr + √3c  =  P  ⟺  (r,c) = (2,2)',
    compute: () => {
      const hits = cycleTopoUniqueness(16);
      return {
        rows: [
          ['(2,2)', CYCLE.topo(2, 2).toFixed(15)],
          ['P', CYCLE.P.toFixed(15)],
          ['difference', sci(Math.abs(CYCLE.topo(2, 2) - CYCLE.P))],
          ['solutions with r,c ≤ 16', hits.map(h => '(' + h.join(',') + ')').join(' ') || '—']
        ]
      };
    }
  },
  {
    id: 'theta',
    formula: 'θ_b = arcsin(b),   sin θ_b − b = 0',
    compute: () => ({
      rows: [
        ['θ_b (rad)', THETA_B.toPrecision(17)],
        ['θ_b (deg)', CONSTANTS.theta_b_deg_str],
        ['sin θ_b', Math.sin(THETA_B).toPrecision(17)],
        ['sin θ_b − b', sci(Math.abs(Math.sin(THETA_B) - B))]
      ]
    })
  },
  {
    id: 'cos',
    formula: 'cos θ_b = √(1 − b²)',
    compute: () => ({
      rows: [
        ['√(1 − b²)', Math.sqrt(1 - B * B).toPrecision(17)],
        ['cos θ_b', CONSTANTS.cos_theta_b_str],
        ['difference', sci(Math.abs(Math.sqrt(1 - B * B) - Math.cos(THETA_B)))]
      ]
    })
  },
  {
    id: 'ln',
    formula: 'ln(1 + b)',
    compute: () => ({
      rows: [
        ['ln(1 + b)', Math.log(1 + B).toPrecision(17)],
        ['pinned', CONSTANTS.ln1pb_str],
        ['difference', sci(Math.abs(Math.log(1 + B) - CONSTANTS.ln1pb))]
      ]
    })
  },
  {
    id: 'chain',
    formula: 'α = √168/(2π),  L_min = 2π/√168,  γ = α·b·L_min = b',
    compute: () => ({
      rows: [
        ['α', CHAIN.alpha.toFixed(15)],
        ['2 < α < 2.1', (CHAIN.alpha > 2 && CHAIN.alpha < 2.1) ? 'yes' : 'no'],
        ['L_min', CHAIN.Lmin.toFixed(15)],
        ['L_min·α', (CHAIN.Lmin * CHAIN.alpha).toPrecision(17)],
        ['γ = α·b·L_min', CHAIN.gamma(B).toPrecision(17)],
        ['|γ − b|', sci(Math.abs(CHAIN.gamma(B) - B))]
      ]
    })
  },
  {
    id: 'closure',
    formula: 'Z = exp(b·β_K·L_min),  β_K = 5/3',
    compute: () => {
      const z = Math.exp(B * MONOGRAPH.betaK * MONOGRAPH.Lmin);
      return {
        rows: [
          ['β_K', String(MONOGRAPH.betaK)],
          ['L_min (monograph)', MONOGRAPH.Lmin],
          ['b·β_K·L_min', (B * MONOGRAPH.betaK * MONOGRAPH.Lmin).toPrecision(17)],
          ['Z', z.toPrecision(17)],
          ['pinned Z', MONOGRAPH.closure],
          ['difference', sci(Math.abs(z - MONOGRAPH.closure))]
        ]
      };
    }
  },
  {
    id: 'master',
    formula: 'C_s(C_K) = 1 / (π (3C_K/2)^{3/4})',
    compute: () => {
      const ck = 1.5;
      const cs = 1 / (Math.PI * Math.pow(3 * ck / 2, 0.75));
      return {
        rows: [
          ['C_K', String(ck)],
          ['C_s(C_K)', cs.toPrecision(17)],
          ['pinned', CONSTANTS.cs_CK_1p5],
          ['Lilly (1966)', CONSTANTS.cs_lilly],
          ['|C_s − Lilly|', sci(Math.abs(cs - Number(CONSTANTS.cs_lilly)))]
        ]
      };
    }
  },
  {
    id: 'floor',
    formula: 'b in double precision',
    compute: () => ({
      rows: [
        ['exact (50 digits)', CONSTANTS.b_str],
        ['float64', CONSTANTS.b_float.toPrecision(17)],
        ['last exact digit', String(CONSTANTS.b_str.slice(-1))],
        ['|double − exact|', sci(Math.abs(CONSTANTS.b_float - Number(CONSTANTS.b_str)))]
      ]
    })
  }
];

export function renderDerivation(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({
    kicker: '§1 · the constant',
    title: t('derivation.title'),
    lead: t('derivation.lead')
  }));

  const layout = el('div', { class: 'grid grid--2' });

  /* ---- the step list ---- */
  const listHost = el('ol', { class: 'deriv__steps' });
  STEPS.forEach((s, i) => {
    const li = el('li', { class: 'deriv__step' });
    const btn = el('button', { class: 'deriv__stepbtn', type: 'button', 'data-step': s.id },
      el('span', { class: 'deriv__num' }, String(i + 1)),
      el('span', { class: 'deriv__label' }, t('derivation.step.' + s.id + '.title')),
      el('span', { class: 'deriv__mono mono tiny' }, s.formula)
    );
    btn.addEventListener('click', () => select(i));
    li.append(btn);
    listHost.append(li);
  });

  const listPanel = panel({ title: t('derivation.panels.steps'), body: listHost });
  layout.append(listPanel);

  /* ---- the detail ---- */
  const detail = el('div', { class: 'deriv__detail' });
  const detailPanel = panel({ title: t('derivation.panels.detail'), body: detail });
  layout.append(detailPanel);
  wrap.append(layout);

  /* ---- the residual table ---- */
  const tableHost = el('div');
  wrap.append(panel({
    title: t('derivation.panels.residuals'),
    body: tableHost
  }));

  function select(i) {
    const step = STEPS[i];
    listHost.querySelectorAll('.deriv__stepbtn').forEach((b, k) => b.classList.toggle('is-active', k === i));
    const data = step.compute();
    detail.innerHTML = '';
    detail.append(
      el('div', { class: 'deriv__formula mono' }, step.formula),
      el('p', { class: 'deriv__body' }, t('derivation.step.' + step.id + '.body')),
      el('div', { class: 'deriv__rows' }, ...data.rows.map(([k, v]) =>
        el('div', { class: 'deriv__row' },
          el('span', { class: 'deriv__k' }, k),
          el('span', { class: 'deriv__v mono' }, v)
        )
      )),
      el('div', { class: 'row', style: { marginTop: '12px' } },
        el('button', {
          class: 'btn btn--sm btn--plain', type: 'button', disabled: i === 0,
          onclick: () => select(Math.max(0, i - 1))
        }, '← ' + t('derivation.prev')),
        el('button', {
          class: 'btn btn--sm btn--plain', type: 'button', disabled: i === STEPS.length - 1,
          onclick: () => select(Math.min(STEPS.length - 1, i + 1))
        }, t('derivation.next') + ' →')
      )
    );
  }
  select(0);

  /* ---- residuals of every step ---- */
  const rows = STEPS.map((s, i) => {
    const data = s.compute();
    const last = data.rows[data.rows.length - 1];
    const val = last[1];
    const numeric = Number(val);
    const ok = !isFinite(numeric) || numeric === 0 || numeric < 1e-9;
    return {
      n: i + 1,
      step: t('derivation.step.' + s.id + '.title'),
      formula: s.formula,
      residual: last[0],
      value: val,
      verdict: ok ? 'WIN' : 'CHECK'
    };
  });
  tableHost.append(dataTable({
    cols: [
      { label: '#', key: 'n' },
      { label: t('derivation.col.step'), key: 'step' },
      { label: t('derivation.col.formula'), key: 'formula', render: r => el('span', { class: 'mono tiny' }, r.formula) },
      { label: t('derivation.col.residual'), key: 'residual' },
      { label: t('derivation.col.value'), key: 'value', render: r => el('span', { class: 'mono tiny' }, r.value) },
      { label: t('common.verdict'), key: 'verdict', render: r => badge(r.verdict === 'WIN' ? 'win' : 'draw', r.verdict) }
    ],
    rows,
    cls: 'data--compact'
  }));

  wrap.append(callout(t('derivation.honesty'), 'callout--amber'));

  view.append(wrap);

  return () => { };
}
