/* ============================================================
   live — the applications that live outside site/
   GitHub Pages publishes only site/, so these open from the
   repository itself. Each one is dependency-free and offline-capable.
   ============================================================ */

import { el } from '../util.js';
import { t, pick } from '../i18n.js';
import { LIVE_LABS, repoUrl, rawUrl } from '../data/publications.js';
import { sectionHead, card, grid, btn, callout } from '../ui.js';

export function renderLive(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({ kicker: '§7 · §14', title: t('live.title'), lead: t('live.lead') }));

  const gridHost = el('div', { class: 'grid grid--2' });
  LIVE_LABS.forEach(lab => {
    const titleKey = lab.titleKey;
    const descKey = lab.descKey;
    const actions = el('div', { class: 'row' });
    if (lab.dir) {
      actions.append(btn(t('live.openRepo'), repoUrl(lab.path), { cls: 'btn btn--sm btn--ghost', external: true, icon: true }));
    } else {
      actions.append(btn(t('live.openRaw'), rawUrl(lab.path), { cls: 'btn btn--sm', external: true, icon: true }));
      actions.append(btn(t('live.openRepo'), repoUrl(lab.path), { cls: 'btn btn--sm btn--plain', external: true }));
    }
    gridHost.append(card([
      el('div', { class: 'card__kicker' }, lab.id),
      el('h3', {}, t(titleKey)),
      el('p', {}, t(descKey)),
      el('div', { class: 'chip-row' }, el('span', { class: 'chip' }, lab.path)),
      el('div', { class: 'mt-4' }, actions)
    ]));
  });
  wrap.append(gridHost);

  wrap.append(callout(el('div', {},
    el('p', { html: '<strong>' + t('live.whyTitle') + '</strong> ' + t('live.whyBody') }),
    el('p', { class: 'tiny dim' }, t('live.whyFoot'))
  )));

  view.append(wrap);
}