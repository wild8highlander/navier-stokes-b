/* ============================================================
   megamenu — the grouped navigation panel
   ------------------------------------------------------------
   The tab strip carries the thirteen primary sections; the mega
   menu carries the whole programme — every section, grouped by
   the role it plays in the argument, with a one-line description.
   ============================================================ */

import { el, clear } from './util.js';
import { t } from './i18n.js';

export const GROUPS = [
  { id: 'programme', labelKey: 'mega.group.programme', ids: ['overview', 'constant', 'derivation', 'programs', 'timeline'] },
  { id: 'evidence', labelKey: 'mega.group.evidence', ids: ['labs', 'verification', 'bkm', 'spectrum'] },
  { id: 'figures', labelKey: 'mega.group.figures', ids: ['shapes', 'figures', 'slides', 'docs'] },
  { id: 'laboratory', labelKey: 'mega.group.laboratory', ids: ['lab3d', 'bbridge', 'flows', 'atlas', 'live'] },
  { id: 'repository', labelKey: 'mega.group.repository', ids: ['architecture', 'manifest', 'papers', 'reproduce', 'license'] },
  { id: 'reference', labelKey: 'mega.group.reference', ids: ['glossary'] }
];

export function createMegaMenu({ routes, onNavigate }) {
  const panel = el('div', { class: 'mega', id: 'megaPanel', hidden: true });
  const grid = el('div', { class: 'mega__grid' });
  panel.append(grid);

  let open = false;

  function render() {
    clear(grid);
    GROUPS.forEach(g => {
      const col = el('div', { class: 'mega__col' });
      col.append(el('h4', { class: 'mega__grouptitle' }, t(g.labelKey)));
      const list = el('ul', { class: 'mega__list' });
      g.ids.forEach(id => {
        const r = routes.find(x => x.id === id);
        if (!r) return;
        const item = el('li', {});
        const btn = el('button', { class: 'mega__item', type: 'button', 'data-id': r.id },
          el('span', { class: 'mega__itemtitle' }, t(r.labelKey)),
          r.count ? el('span', { class: 'mega__count' }, r.count) : null,
          el('span', { class: 'mega__desc' }, t('mega.desc.' + r.id))
        );
        btn.addEventListener('click', () => { close(); onNavigate(r.id); });
        item.append(btn);
        list.append(item);
      });
      col.append(list);
      grid.append(col);
    });
  }

  function show() {
    render();
    panel.hidden = false;
    open = true;
    requestAnimationFrame(() => panel.classList.add('is-open'));
    document.dispatchEvent(new CustomEvent('nsb:mega', { detail: { open: true } }));
  }

  function close() {
    if (!open) return;
    open = false;
    panel.classList.remove('is-open');
    setTimeout(() => { if (!open) panel.hidden = true; }, 220);
    document.dispatchEvent(new CustomEvent('nsb:mega', { detail: { open: false } }));
  }

  function toggle() { if (open) close(); else show(); }

  document.addEventListener('click', e => {
    if (!open) return;
    if (panel.contains(e.target)) return;
    if (e.target.closest('[data-mega-toggle]')) return;
    close();
  });

  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && open) close();
  });

  return { element: panel, open, close, toggle, show, isOpen: () => open, refresh: render };
}
