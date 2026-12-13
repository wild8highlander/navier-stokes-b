/* ============================================================
   labs — the NSB-96 scoreboard and the verdict tables
   ============================================================ */

import { el, sci } from '../util.js';
import { t } from '../i18n.js';
import { LABS } from '../data/labs.js';
import { sectionHead, card, grid, tile, badge, verdictBadge, dataTable, accordion, codeBlock } from '../ui.js';
import { bar, palette, themeColor } from '../charts.js';

const ORDER = ['L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'L8', 'L11', 'L12', 'L13', 'L16', 'L17'];

const GROUPS = {
  L1: 'labs', L2: 'labs', L3: 'labs', L4: 'labs', L5: 'labs',
  L6: 'ups', L7: 'ups', L8: 'ups', L11: 'ups', L12: 'ups', L13: 'ups', L16: 'ups',
  L17: 'audit'
};

const RESOLUTIONS = {
  L1: '112³', L2: '—', L3: '48³', L4: '48³ → 96³', L5: '96³ → 112³',
  L6: '96³', L7: '96³', L8: '48³ / 96³', L11: '48³ vs 96³', L12: '48³ vs 96³',
  L13: '512 → 1024', L16: '24³ → 72³ → 96³', L17: '—'
};

export function renderLabs(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({ kicker: '§4', title: t('labs.title'), lead: t('labs.lead') }));

  const score = LABS.score || {};
  let win = 0, draw = 0, loss = 0, total = 0;
  Object.values(score).forEach(s => { win += s.win; draw += s.draw; loss += s.loss; total += s.total; });

  /* ---- scoreboard tiles ---- */
  wrap.append(grid([
    tile({ k: t('common.win'), v: String(win), sub: 'pre-registered checks passed', accent: 'var(--teal)' }),
    tile({ k: t('common.draw'), v: String(draw), sub: 'honest neutrals, recorded as such', accent: 'var(--amber)' }),
    tile({ k: t('common.loss'), v: String(loss), sub: 'documented corrections I3–I4', accent: 'var(--rose)' }),
    tile({ k: 'laboratories', v: String(ORDER.length), sub: 'L1–L17, gaps are unused lab numbers', accent: 'var(--cyan)' }),
    tile({ k: 'assertions', v: String(total), sub: 'every verdict pinned in a CSV record', accent: 'var(--violet)' })
  ], 'grid--kpi'));

  /* ---- stacked bar ---- */
  const chartCard = el('div', { class: 'chart' });
  chartCard.append(el('div', { class: 'chart__head' },
    el('div', { class: 'chart__title' }, t('labs.score.title')),
    el('div', { class: 'chart__sub' }, t('labs.chartSub'))
  ));
  const canvas = el('canvas', { height: 300 });
  const legend = el('div', { class: 'chart__legend' });
  chartCard.append(canvas, legend);
  wrap.append(chartCard);

  requestAnimationFrame(() => {
    bar(canvas, {
      categories: ORDER,
      series: [
        { name: t('common.win'), color: themeColor('--teal'), data: ORDER.map(l => score[l]?.win || 0) },
        { name: t('common.draw'), color: themeColor('--amber'), data: ORDER.map(l => score[l]?.draw || 0) },
        { name: t('common.loss'), color: themeColor('--rose'), data: ORDER.map(l => score[l]?.loss || 0) }
      ],
      stacked: true,
      height: 300,
      valueFormat: v => String(Math.round(v)),
      legendEl: legend
    });
  });

  /* ---- filters ---- */
  const filters = el('div', { class: 'toolbar' });
  const fg = el('div', { class: 'filter-group' });
  const mk = (id, label) => {
    const b = el('button', { class: 'filter', type: 'button', 'aria-pressed': id === 'all' ? 'true' : 'false' }, label);
    b.addEventListener('click', () => {
      fg.querySelectorAll('.filter').forEach(x => x.setAttribute('aria-pressed', 'false'));
      b.setAttribute('aria-pressed', 'true');
      cards.forEach(c => { c.style.display = (!id || id === 'all' || c.dataset.group === id) ? '' : 'none'; });
    });
    return b;
  };
  fg.append(mk('all', t('common.all')), mk('labs', t('labs.labsOnly')), mk('ups', t('labs.upsOnly')), mk('audit', t('labs.audit')));
  filters.append(fg);
  wrap.append(filters);

  /* ---- lab cards ---- */
  const cards = [];
  const gridHost = el('div', { class: 'grid grid--3' });
  ORDER.forEach(id => {
    const s = score[id] || { win: 0, draw: 0, loss: 0, total: 0 };
    const c = el('div', { class: 'lab-card', dataset: { group: GROUPS[id] || 'ups' } });
    c.append(el('div', { class: 'lab-card__top' },
      el('span', { class: 'lab-card__name' }, id),
      el('span', { class: 'lab-pill' }, RESOLUTIONS[id])
    ));
    c.append(el('div', { class: 'small muted' }, t('labs.l' + id.slice(1))));
    const barEl = el('div', { class: 'lab-card__bar' });
    const tot = Math.max(1, s.total);
    barEl.append(el('i', { class: 'w', style: { width: (s.win / tot * 100) + '%' } }));
    barEl.append(el('i', { class: 'd', style: { width: (s.draw / tot * 100) + '%' } }));
    barEl.append(el('i', { class: 'l', style: { width: (s.loss / tot * 100) + '%' } }));
    c.append(barEl);
    c.append(el('div', { class: 'lab-card__meta' },
      s.win + ' ' + t('common.win') + ' · ' + s.draw + ' ' + t('common.draw') + ' · ' + s.loss + ' ' + t('common.loss')
    ));
    gridHost.append(c);
    cards.push(c);
  });
  wrap.append(gridHost);

  /* ---- verdict tables ---- */
  const tables = el('section', { class: 'mt-6' });
  tables.append(sectionHead({ title: t('labs.grid.title') }));
  ORDER.forEach(id => {
    const rows = (LABS.labs && LABS.labs[id]) || [];
    if (!rows.length) return;
    const s = score[id];
    const body = [
      dataTable({
        cols: [
          { key: 'test', label: t('common.test') },
          { key: 'value', label: t('common.value'), cls: 'num' },
          { key: 'verdict', label: t('common.verdict'), render: r => verdictBadge(r.verdict) },
          { key: 'note', label: t('common.note'), cls: 'small muted' }
        ],
        rows
      })
    ];
    tables.append(accordion({
      title: id + ' — ' + t('labs.l' + id.slice(1)),
      meta: [
        el('span', { class: 'lab-pill' }, RESOLUTIONS[id]),
        badge('win', s.win + ' ' + t('common.win')),
        s.draw ? badge('draw', s.draw + ' ' + t('common.draw')) : null,
        s.loss ? badge('loss', s.loss + ' ' + t('common.loss')) : null
      ].filter(Boolean),
      body,
      open: id === 'L17'
    }));
  });
  wrap.append(tables);

  /* ---- resolution coverage ---- */
  const res = el('section', {});
  res.append(sectionHead({ title: t('labs.matrix.title'), lead: t('labs.matrix.lead') }));
  const matrix = el('div', { class: 'grid grid--3' });
  [['48³', 'smoke48 · main96 · gradstats · flux · match', 'var(--cyan)'],
   ['96³', 'main96 · bfamily96 · bprotocol96 · gradstats · flux · kdvb', 'var(--teal)'],
   ['112³', 'matrix112 · dns112 — balances and early-time match', 'var(--violet)']
  ].forEach(([res0, desc, col]) => {
    matrix.append(el('div', { class: 'tile', style: { '--tile-accent': col } },
      el('div', { class: 'tile__v' }, res0),
      el('div', { class: 'tile__k' }, t('labs.gridRes')),
      el('div', { class: 'tile__sub', style: { marginTop: '6px' } }, desc)
    ));
  });
  res.append(matrix);
  wrap.append(res);

  /* ---- §16.29 protocol ---- */
  const sec = LABS.sec1629;
  if (sec && sec.rows && sec.rows.length) {
    const s = el('section', {});
    s.append(sectionHead({ title: t('labs.1629.title'), lead: t('labs.1629.lead') }));
    s.append(grid([
      tile({ k: t('common.win'), v: String(sec.score.win), accent: 'var(--teal)' }),
      tile({ k: t('common.draw'), v: String(sec.score.draw), accent: 'var(--amber)' }),
      tile({ k: t('common.loss'), v: String(sec.score.loss), accent: 'var(--rose)' }),
      tile({ k: 'Hirota collision', v: '4.9e-8', sub: '|u_num − u_Hirota|∞', accent: 'var(--cyan)' })
    ], 'grid--kpi'));
    s.append(el('div', { class: 'mt-4' }, dataTable({
      cols: [
        { key: 'test', label: t('common.test') },
        { key: 'value', label: t('common.value'), cls: 'num' },
        { key: 'verdict', label: t('common.verdict'), render: r => verdictBadge(r.verdict) },
        { key: 'note', label: t('common.note'), cls: 'small muted' }
      ],
      rows: sec.rows
    })));
    s.append(el('div', { class: 'mt-4' }, codeBlock('python3 papers/kdv/kdv/kdv_improved.py\npython3 research_col_smar/tools/nsb_extra_research.py --run all')));
    wrap.append(s);
  }

  view.append(wrap);
}