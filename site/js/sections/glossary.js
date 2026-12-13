/* ============================================================
   sections/glossary — the terms of the programme
   ------------------------------------------------------------
   Sixty-two terms, each with an English and a Russian definition.
   The definitions are written for this site; every number they
   quote comes from the pinned protocols of the repository.
   ============================================================ */

import { el } from '../util.js';
import { t, lang } from '../i18n.js';
import { GLOSSARY } from '../data/glossary.js';
import { sectionHead, panel, badge, tile } from '../ui.js';

export function renderGlossary(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({
    kicker: '§13 · vocabulary',
    title: t('glossary.title'),
    lead: t('glossary.lead')
  }));

  const state = { q: '', letter: 'all' };

  const search = el('input', { class: 'input', type: 'search', placeholder: t('glossary.search') });
  search.addEventListener('input', () => { state.q = search.value.toLowerCase(); render(); });

  const letters = el('div', { class: 'chips' });
  const alphabet = ['all'].concat('ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split(''));
  alphabet.forEach(L => {
    const b = el('button', { class: 'chip chip--btn', type: 'button', 'data-l': L }, L === 'all' ? t('glossary.all') : L);
    b.addEventListener('click', () => {
      state.letter = L;
      letters.querySelectorAll('.chip--btn').forEach(x => x.classList.toggle('is-active', x.dataset.l === L));
      render();
    });
    if (L === 'all') b.classList.add('is-active');
    letters.append(b);
  });

  const listHost = el('div', { class: 'glossary' });
  const count = el('p', { class: 'tiny dim' });

  const filterPanel = panel({
    title: t('glossary.panels.filter'),
    body: [search, letters]
  });
  wrap.append(filterPanel);

  const listPanel = panel({
    title: t('glossary.panels.list'),
    body: el('div', { class: 'stack', style: { gap: '10px' } }, count, listHost)
  });
  wrap.append(listPanel);

  function termOf(g) { return lang === 'ru' ? g.term.ru : g.term.en; }
  function defOf(g) { return lang === 'ru' ? g.def.ru : g.def.en; }

  function render() {
    let list = GLOSSARY;
    if (state.q) {
      list = list.filter(g => (g.term.en + ' ' + g.term.ru + ' ' + g.def.en + ' ' + g.def.ru).toLowerCase().includes(state.q));
    }
    if (state.letter !== 'all') {
      list = list.filter(g => termOf(g).trim().charAt(0).toUpperCase().startsWith(state.letter));
    }
    list = [...list].sort((a, b) => termOf(a).localeCompare(termOf(b)));

    count.textContent = t('glossary.count').replace('{n}', String(list.length));
    listHost.innerHTML = '';
    list.forEach(g => {
      const item = el('article', { class: 'glossary__item', id: 'gl-' + g.id });
      item.append(el('h4', { class: 'glossary__term' }, termOf(g)));
      item.append(el('p', { class: 'glossary__def' }, defOf(g)));
      item.append(el('div', { class: 'glossary__alt' },
        el('span', { class: 'tiny dim' }, lang === 'ru' ? g.term.en : g.term.ru)
      ));
      listHost.append(item);
    });
    if (!list.length) listHost.append(el('p', { class: 'dim' }, t('common.noResults')));
  }

  render();

  view.append(wrap);

  return () => { };
}
