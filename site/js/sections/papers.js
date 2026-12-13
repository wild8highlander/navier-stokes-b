/* ============================================================
   papers — publications, LaTeX sources and citation
   ============================================================ */

import { el, bytes, copyText, toast } from '../util.js';
import { t, pick } from '../i18n.js';
import { DOCUMENTS, LATEX, BIBTEX, APA, IDENTIFIERS, repoUrl, rawUrl } from '../data/publications.js';
import { sectionHead, card, grid, tile, btn, codeBlock, dataTable } from '../ui.js';

const GROUP_ORDER = ['preprint', 'whitepaper', 'full', 'monograph', 'kdv', 'constants'];
const GROUP_LABEL = {
  preprint: 'papers.preprint',
  whitepaper: 'papers.whitepaper',
  full: 'papers.full',
  monograph: 'papers.monograph',
  kdv: 'papers.kdv',
  constants: 'papers.constants'
};

export function renderPapers(view) {
  const wrap = el('div', { class: 'stack', style: { gap: 'var(--sp-6)' } });
  wrap.append(sectionHead({ kicker: '§9 · §17', title: t('papers.title'), lead: t('papers.lead') }));

  /* ---- documents by group ---- */
  GROUP_ORDER.forEach(g => {
    const docs = DOCUMENTS.filter(d => d.group === g);
    if (!docs.length) return;
    const section = el('section', {});
    section.append(el('h3', { style: { marginBottom: 'var(--sp-3)' } }, t(GROUP_LABEL[g])));
    docs.forEach(d => {
      const actions = el('div', { class: 'pub__actions' },
        el('a', { class: 'btn btn--sm', href: rawUrl(d.path), target: '_blank', rel: 'noopener' }, t('common.download')),
        el('a', { class: 'btn btn--sm btn--plain', href: repoUrl(d.path), target: '_blank', rel: 'noopener' }, t('common.view'))
      );
      section.append(el('div', { class: 'pub' },
        el('div', { class: 'pub__icon' + (d.fmt === 'DOCX' ? ' pub__icon--docx' : '') }, d.fmt),
        el('div', {},
          el('div', { class: 'pub__title' }, d.en),
          el('div', { class: 'pub__meta' }, d.path + ' · ' + bytes(d.size) + (d.lang ? ' · ' + d.lang : '')),
          el('div', { class: 'small muted', style: { marginTop: '4px' } }, d.ru)
        ),
        actions
      ));
    });
    wrap.append(section);
  });

  /* ---- LaTeX sources ---- */
  const src = el('section', {});
  src.append(el('h3', { style: { marginBottom: 'var(--sp-3)' } }, t('papers.assets')));
  src.append(dataTable({
    cols: [
      { key: 'path', label: t('th.sourceFile'), cls: 'lab' },
      { key: 'en', label: t('th.what') },
      { key: 'go', label: '', render: r => el('a', { class: 'btn btn--sm btn--plain', href: repoUrl(r.path), target: '_blank', rel: 'noopener' }, t('common.view')) }
    ],
    rows: LATEX
  }));
  wrap.append(src);

  /* ---- citation ---- */
  const cite = el('section', {});
  cite.append(sectionHead({ title: t('papers.cite'), lead: t('papers.citeLead') }));

  cite.append(grid([
    card([
      el('div', { class: 'card__kicker' }, t('papers.bibtex')),
      codeBlock(BIBTEX)
    ]),
    card([
      el('div', { class: 'card__kicker' }, t('papers.apa')),
      codeBlock(APA)
    ])
  ], 'grid--2'));

  const idGrid = el('div', { class: 'grid grid--3 mt-4' });
  IDENTIFIERS.forEach(i => {
    idGrid.append(el('a', { class: 'tile', href: i.href, target: '_blank', rel: 'noopener', style: { textDecoration: 'none' } },
      el('div', { class: 'tile__k' }, t(i.key)),
      el('div', { class: 'tile__v', style: { fontSize: '1.05rem' } }, i.value)
    ));
  });
  cite.append(idGrid);

  cite.append(el('div', { class: 'row mt-4' },
    btn('CITATION.cff', repoUrl('CITATION.cff'), { cls: 'btn btn--plain btn--sm', external: true }),
    btn('Zenodo record', 'https://zenodo.org/records/21825394', { cls: 'btn btn--plain btn--sm', external: true }),
    btn('Releases + SHA256SUMS.txt', repoUrl('RELEASE_PASSPORT.md'), { cls: 'btn btn--plain btn--sm', external: true })
  ));
  wrap.append(cite);

  view.append(wrap);
}