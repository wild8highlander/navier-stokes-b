/* ============================================================
   timeline — the four milestones of the programme
   ============================================================ */

import { el } from '../util.js';
import { t } from '../i18n.js';
import { sectionHead, card, grid, tile } from '../ui.js';

const MILESTONES = [
  { date: '2026-09-16', key: 'time.1', tag: 'assembly + execution' },
  { date: '2026-09-30 → 10-01', key: 'time.2', tag: 'NSB-96 upgrade' },
  { date: '2026-10-01', key: 'time.3', tag: 'consolidation' },
  { date: '2026-10 →', key: 'time.4', tag: 'programme state' }
];

export function renderTimeline(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({ kicker: '§13', title: t('time.title'), lead: t('time.lead') }));

  const tl = el('div', { class: 'timeline' });
  MILESTONES.forEach(m => {
    tl.append(el('div', { class: 'timeline__item' },
      el('div', { class: 'timeline__date' }, m.date + ' · ' + m.tag),
      el('div', { class: 'timeline__title' }, t(m.key + '.h')),
      el('p', { class: 'small' }, t(m.key + '.p'))
    ));
  });
  wrap.append(tl);

  wrap.append(grid([
    tile({ k: 'programs executed', v: 'P1–P7', sub: '2026-09-16 — pre-registered', accent: 'var(--teal)' }),
    tile({ k: 'laboratories', v: 'L1–L17', sub: '2026-09-30 → 10-01 — 67 WIN · 7 DRAW · 2 LOSS', accent: 'var(--amber)' }),
    tile({ k: 'resolution ladder', v: '48³ → 96³ → 112³', sub: 'the headline protocol, re-run three times', accent: 'var(--cyan)' }),
    tile({ k: 'monographs', v: 'RU + EN', sub: 'PDF and DOCX, with compilable LaTeX sources', accent: 'var(--violet)' })
  ], 'grid--kpi'));

  view.append(wrap);
}