/* ============================================================
   license — IPL-RP-1.0 summary and contribution policy
   ============================================================ */

import { el } from '../util.js';
import { t } from '../i18n.js';
import { repoUrl } from '../data/publications.js';
import { sectionHead, card, grid, tile, btn, callout } from '../ui.js';

export function renderLicense(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({ kicker: '§16', title: t('lic.title'), lead: t('lic.lead') }));

  wrap.append(grid([
    card([
      el('div', { class: 'card__kicker' }, t('lic.permitted')),
      el('ul', { class: 'small' }, ...permittedList().map(x => el('li', {}, x)))
    ]),
    card([
      el('div', { class: 'card__kicker', style: { color: 'var(--rose)' } }, t('lic.prohibited')),
      el('ul', { class: 'small' }, ...prohibitedList().map(x => el('li', {}, x)))
    ])
  ], 'grid--2'));

  wrap.append(callout(el('p', {}, t('lic.exception'))));

  /* ---- editions ---- */
  const editions = el('section', {});
  editions.append(el('h3', { style: { marginBottom: 'var(--sp-3)' } }, t('lic.editions')));
  editions.append(grid([
    tile({ k: 'English — authoritative', v: 'LICENSE.md', sub: 'the binding text', accent: 'var(--cyan)' }),
    tile({ k: 'Русский', v: 'LICENSE.ru.md', sub: 'русское издание', accent: 'var(--teal)' }),
    tile({ k: '中文', v: 'LICENSE.zh.md', sub: 'китайское издание', accent: 'var(--violet)' })
  ], 'grid--kpi'));
  editions.append(el('div', { class: 'row mt-4' },
    btn('LICENSE.md', repoUrl('LICENSE.md'), { cls: 'btn btn--sm', external: true }),
    btn('LICENSE.ru.md', repoUrl('LICENSE.ru.md'), { cls: 'btn btn--sm btn--plain', external: true }),
    btn('LICENSE.zh.md', repoUrl('LICENSE.zh.md'), { cls: 'btn btn--sm btn--plain', external: true }),
    btn('NOTICE.md', repoUrl('NOTICE.md'), { cls: 'btn btn--sm btn--plain', external: true })
  ));
  wrap.append(editions);

  /* ---- contributing ---- */
  const contrib = el('section', {});
  contrib.append(sectionHead({ title: t('lic.contribute'), lead: t('lic.contributeLead') }));
  contrib.append(grid([
    card([el('h4', {}, 'Reproduction reports'), el('p', { class: 'small' }, 'Rerun P1–P6, the NSB-96 laboratories or L1–L5, confirm or refute the numbers, file a verification request.')]),
    card([el('h4', {}, 'New verification ports'), el('p', { class: 'small' }, 'A section port in a new language, following the output contract.')]),
    card([el('h4', {}, 'Formal proof work'), el('p', { class: 'small' }, 'Closing a `sorry` from the Lean ledger — including the Section-7 items.')]),
    card([el('h4', {}, 'Documentation'), el('p', { class: 'small' }, 'Improvements to the READMEs, the protocol descriptions and the site itself.')])
  ], 'grid--2'));
  contrib.append(el('div', { class: 'row mt-4' },
    btn('CONTRIBUTING.md', repoUrl('CONTRIBUTING.md'), { cls: 'btn btn--plain btn--sm', external: true }),
    btn('SECURITY.md', repoUrl('SECURITY.md'), { cls: 'btn btn--plain btn--sm', external: true }),
    btn('Open an issue', 'https://github.com/wild8highlander/navier-stokes-b/issues/new?template=feature_request.yml', { cls: 'btn btn--sm', external: true, icon: true })
  ));
  wrap.append(contrib);

  view.append(wrap);
}

function permittedList() {
  const ru = document.documentElement.lang === 'ru';
  return ru
    ? ['Просмотр публичного репозитория.', 'Хранение одной личной неизменённой копии.', 'Цитирование с полной академической атрибуцией.', 'Гиперссылки на материалы.']
    : ['Viewing the public repository.', 'Keeping one personal unmodified backup.', 'Citing with full scholarly attribution.', 'Hyperlinking the materials.'];
}

function prohibitedList() {
  const ru = document.documentElement.lang === 'ru';
  return ru
    ? ['Копирование и распространение сверх перечисленного.', 'Производные работы.', 'Коммерческое использование.', 'Зеркала репозитория.', 'Обучение AI/ML-моделей на содержимом.', 'Скрапинг.', 'Удаление уведомлений об авторских правах.']
    : ['Copying and redistribution beyond the permitted list.', 'Derivative works.', 'Commercial use.', 'Mirrors of the repository.', 'Training AI/ML models on the content.', 'Scraping.', 'Removal of copyright notices.'];
}