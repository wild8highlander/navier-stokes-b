/* ============================================================
   figures — the gallery of figures, charts and animations
   ------------------------------------------------------------
   Four collections: the figures of the programme, its charts, the
   animations rendered by the repository's own solvers, and the
   fourteen figures of the research_col_smar monograph.
   ============================================================ */

import { el } from '../util.js';
import { t, pick } from '../i18n.js';
import { FIGURES, CHARTS, ANIMATIONS } from '../data/media.js';
import { RESEARCH_FIGURES } from '../data/research-figures.js';
import { sectionHead, figureCard, openLightbox, badge, tile } from '../ui.js';

export function renderFigures(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({ kicker: '§15', title: t('fig.title'), lead: t('fig.lead') }));

  const research = RESEARCH_FIGURES.map(f => ({
    file: 'research/' + f.file,
    en: f.en,
    ru: f.ru
  }));

  const filters = el('div', { class: 'toolbar' });
  const fg = el('div', { class: 'filter-group' });
  const gallery = el('div', { class: 'gallery' });

  const sets = {
    all: [...FIGURES, ...research, ...CHARTS, ...ANIMATIONS],
    figures: FIGURES,
    research,
    charts: CHARTS,
    animations: ANIMATIONS
  };

  const mk = (id, label, count) => {
    const b = el('button', { class: 'filter', type: 'button', 'aria-pressed': id === 'all' ? 'true' : 'false' },
      label + ' · ' + count);
    b.addEventListener('click', () => {
      fg.querySelectorAll('.filter').forEach(x => x.setAttribute('aria-pressed', 'false'));
      b.setAttribute('aria-pressed', 'true');
      render(id);
    });
    return b;
  };

  fg.append(mk('all', t('fig.all'), sets.all.length));
  fg.append(mk('figures', t('fig.figures'), FIGURES.length));
  fg.append(mk('research', t('fig.research'), research.length));
  fg.append(mk('charts', t('fig.charts'), CHARTS.length));
  fg.append(mk('animations', t('fig.animations'), ANIMATIONS.length));
  filters.append(fg);
  filters.append(el('div', { class: 'toolbar__spacer' }));
  filters.append(el('div', { class: 'row' },
    badge('info', '300 dpi PNG'),
    badge('muted', t('fig.gifNote'))
  ));
  wrap.append(filters);

  wrap.append(el('div', { class: 'grid grid--4' },
    tile({ k: t('fig.tile.total'), v: String(sets.all.length), sub: t('fig.tile.totalSub') }),
    tile({ k: t('fig.tile.programme'), v: String(FIGURES.length), sub: t('fig.tile.programmeSub') }),
    tile({ k: t('fig.tile.research'), v: String(research.length), sub: t('fig.tile.researchSub') }),
    tile({ k: t('fig.tile.motion'), v: String(ANIMATIONS.length), sub: t('fig.tile.motionSub') })
  ));

  function render(kind) {
    gallery.innerHTML = '';
    sets[kind].forEach(item => {
      const isAnim = kind === 'animations' || (kind === 'all' && item.file.includes('animations/'));
      const cap = pick(item);
      const card = figureCard({
        src: 'assets/' + item.file,
        caption: cap,
        name: item.file,
        kind: isAnim ? 'animation' : 'figure',
        onOpen: ({ src, caption }) => openLightbox(src, caption)
      });
      gallery.append(card);
    });
  }
  render('all');
  wrap.append(gallery);

  view.append(wrap);
}
