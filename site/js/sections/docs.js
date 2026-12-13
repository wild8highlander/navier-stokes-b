/* ============================================================
   sections/docs — materials & downloads
   ------------------------------------------------------------
   The programme summary as shareable artefacts: the universal
   b-correction program as a PDF, a slide deck and three
   infographics. Every file is served from assets/docs/, opens
   offline and carries no third-party watermarks or metadata.
   ============================================================ */

import { el } from '../util.js';
import { t, pick } from '../i18n.js';
import { sectionHead, panel, tile, badge, callout, figureCard, openLightbox } from '../ui.js';

const INFOGRAPHICS = [
  {
    file: 'b-correction-infographic-portrait',
    alt: { en: 'Vertical infographic: the universal b-correction program in ten blocks', ru: 'Вертикальная инфографика: программа универсальной b-коррекции в десяти блоках' },
    cap: { en: 'The one-pager of the program: ten numbered blocks from the closed constant b to the honest limits and the open questions P1–P7.', ru: 'Одна страница программы: десять нумерованных блоков — от замкнутой константы b до честных границ и открытых вопросов P1–P7.' },
    size: { en: '≈ 4.8 MB · 1530×2720', ru: '≈ 4,8 МБ · 1530×2720' }
  },
  {
    file: 'b-correction-infographic-landscape',
    alt: { en: 'Wide infographic: the b-correction program for wide screens', ru: 'Горизонтальная инфографика: программа b-коррекции для широких экранов' },
    cap: { en: 'The wide-screen edition: verification, the cascade, the FLUID LAB and the applicability limits in nine blocks.', ru: 'Широкоэкранная редакция: верификация, каскад Смагоринского–Колмогорова, FLUID LAB и границы применимости в девяти блоках.' },
    size: { en: '≈ 4.8 MB · 2720×1530', ru: '≈ 4,8 МБ · 2720×1530' }
  },
  {
    file: 'b-correction-infographic-square',
    alt: { en: 'Square infographic: the b-telemetry online report', ru: 'Квадратная инфографика: репортаж b-телеметрии онлайн' },
    cap: { en: 'The square summary: the same ten blocks arranged for feeds and messaging apps.', ru: 'Квадратная сводка: те же десять блоков, скомпонованные для лент и мессенджеров.' },
    size: { en: '≈ 4.9 MB · 2048×2048', ru: '≈ 4,9 МБ · 2048×2048' }
  }
];

const DOCUMENTS = [
  {
    file: 'b-correction-program.pdf',
    name: { en: 'Universal b-correction of Navier–Stokes — program (PDF)', ru: 'Универсальная b-коррекция Навье–Стокса — программа (PDF)' },
    desc: { en: 'Ten pages, one per block of the program: the constant, the blow-up mechanism, the rotation origin, the energy identity, the NSB-96 scoreboard, the Smagorinsky–Kolmogorov cascade and the honest limits.', ru: 'Десять страниц — по одной на блок программы: константа, механизм blow-up, происхождение вращения, тождество энергии, табло NSB-96, каскад Смагоринского–Колмогорова и честные границы.' },
    size: { en: '≈ 12 MB · 10 pages', ru: '≈ 12 МБ · 10 страниц' }
  },
  {
    file: 'b-correction-slides.pptx',
    name: { en: 'Universal b-correction of Navier–Stokes — slides (PPTX)', ru: 'Универсальная b-коррекция Навье–Стокса — презентация (PPTX)' },
    desc: { en: 'The same ten blocks as an editable deck — convenient for talks and seminars; opens in PowerPoint, Keynote and LibreOffice.', ru: 'Те же десять блоков в редактируемой колоде — удобно для докладов и семинаров; открывается в PowerPoint, Keynote и LibreOffice.' },
    size: { en: '≈ 12 MB · 10 slides', ru: '≈ 12 МБ · 10 слайдов' }
  }
];

const asset = f => 'assets/docs/' + f;

function downloadCard(doc) {
  const body = el('div', { class: 'docs__card' });
  body.append(el('div', { class: 'docs__cardhead' },
    el('span', { class: 'docs__icon', html: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"><path d="M14 2H7a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7z"/><path d="M14 2v5h5M12 18v-6M9.5 14.5 12 17l2.5-2.5"/></svg>' }),
    el('div', {},
      el('h4', {}, pick(doc.name)),
      el('span', { class: 'tiny dim' }, pick(doc.size))
    )
  ));
  body.append(el('p', { class: 'tiny dim' }, pick(doc.desc)));
  const row = el('div', { class: 'row', style: { gap: '10px', flexWrap: 'wrap' } });
  row.append(el('a', {
    class: 'btn btn--sm', href: asset(doc.file), download: doc.file
  }, t('docs.download')));
  row.append(el('a', {
    class: 'btn btn--sm btn--plain', href: asset(doc.file), target: '_blank', rel: 'noopener'
  }, t('docs.open')));
  body.append(row);
  return panel({ title: doc.file, body, cls: 'docs__panel' });
}

export function renderDocs(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({
    kicker: '§16 · materials',
    title: t('docs.title'),
    lead: t('docs.lead')
  }));

  wrap.append(el('div', { class: 'grid grid--4' },
    tile({ k: t('docs.tile.pdf'), v: 'PDF · 10', sub: t('docs.tile.pdfSub') }),
    tile({ k: t('docs.tile.pptx'), v: 'PPTX · 10', sub: t('docs.tile.pptxSub') }),
    tile({ k: t('docs.tile.infographics'), v: '3 × PNG', sub: t('docs.tile.infographicsSub') }),
    tile({ k: t('docs.tile.clean'), v: '0', sub: t('docs.tile.cleanSub'), accent: true })
  ));

  /* ---------- downloads ---------- */
  wrap.append(el('div', { class: 'grid grid--2' },
    DOCUMENTS.map(downloadCard)
  ));
  wrap.append(callout(t('docs.note'), 'callout--warn'));

  /* ---------- gallery ---------- */
  wrap.append(sectionHead({
    kicker: t('docs.galleryKicker'),
    title: t('docs.gallery'),
    lead: t('docs.galleryLead')
  }));
  const gallery = el('div', { class: 'gallery' });
  INFOGRAPHICS.forEach(item => {
    const card = figureCard({
      src: asset(item.file + '-preview.jpg'),
      caption: pick(item.cap) + ' · ' + pick(item.size),
      name: item.file + '.png',
      onOpen: () => openLightbox(asset(item.file + '.png'), pick(item.alt))
    });
    gallery.append(card);
  });
  wrap.append(gallery);
  wrap.append(el('div', { class: 'row', style: { gap: '10px', flexWrap: 'wrap' } },
    badge('muted', t('docs.badge.preview')),
    badge('muted', t('docs.badge.original'))
  ));

  view.append(wrap);
}
