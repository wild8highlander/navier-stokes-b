/* ============================================================
   main — application shell: routing, theme, language, search
   ============================================================ */

import { $, el, clear, debounce, toast } from './util.js';
import { t, setLang, lang, onLangChange, applyI18n, STRINGS } from './i18n.js';
import { redrawCharts } from './charts.js';
import { openLightbox } from './ui.js';
import { PROGRAMS } from './data/programs.js';
import { LABS } from './data/labs.js';
import { FIGURES, CHARTS, ANIMATIONS } from './data/media.js';
import { DOCUMENTS } from './data/publications.js';
import { VERIFICATION } from './data/verification.js';
import { FLOWS } from './data/flows.js';
import { GLOSSARY } from './data/glossary.js';

import { renderOverview } from './sections/overview.js';
import { renderConstant } from './sections/constant.js';
import { renderDerivation } from './sections/derivation.js';
import { renderPrograms } from './sections/programs.js';
import { renderLabs } from './sections/labs.js';
import { renderVerification } from './sections/verification.js';
import { renderBKM } from './sections/bkm.js';
import { renderSpectrum } from './sections/spectrum.js';
import { renderLab3D } from './sections/lab3d.js';
import { renderBBridge } from './sections/bbridge.js';
import { renderShapes } from './sections/shapes.js';
import { renderFlows } from './sections/flows.js';
import { renderAtlas } from './sections/atlas.js';
import { renderLive } from './sections/live.js';
import { renderFigures } from './sections/figures.js';
import { renderArchitecture } from './sections/architecture.js';
import { renderManifest } from './sections/manifest.js';
import { renderPapers } from './sections/papers.js';
import { renderReproduce } from './sections/reproduce.js';
import { renderTimeline } from './sections/timeline.js';
import { renderGlossary } from './sections/glossary.js';
import { renderSlides } from './sections/slides.js';
import { renderDocs } from './sections/docs.js';
import { renderLicense } from './sections/license.js';

import { createMegaMenu } from './megamenu.js';
import { toggle as toggleConsole } from './console.js';

export const ROUTES = [
  { id: 'overview', shortKey: 'nav.s.overview', labelKey: 'nav.overview', render: renderOverview },
  { id: 'constant', shortKey: 'nav.s.constant', labelKey: 'nav.constant', render: renderConstant },
  { id: 'derivation', shortKey: 'nav.s.derivation', labelKey: 'nav.derivation', render: renderDerivation },
  { id: 'programs', shortKey: 'nav.s.programs', labelKey: 'nav.programs', render: renderPrograms, count: 'P1–P7' },
  { id: 'labs', shortKey: 'nav.s.labs', labelKey: 'nav.labs', render: renderLabs, count: '13' },
  { id: 'verification', shortKey: 'nav.s.verification', labelKey: 'nav.verification', render: renderVerification },
  { id: 'bkm', shortKey: 'nav.s.bkm', labelKey: 'nav.bkm', render: renderBKM },
  { id: 'spectrum', shortKey: 'nav.s.spectrum', labelKey: 'nav.spectrum', render: renderSpectrum },
  { id: 'lab3d', shortKey: 'nav.s.lab3d', labelKey: 'nav.lab3d', render: renderLab3D },
  { id: 'bbridge', shortKey: 'nav.s.bbridge', labelKey: 'nav.bbridge', render: renderBBridge, count: '21' },
  { id: 'shapes', shortKey: 'nav.s.shapes', labelKey: 'nav.shapes', render: renderShapes },
  { id: 'flows', shortKey: 'nav.s.flows', labelKey: 'nav.flows', render: renderFlows, count: '20' },
  { id: 'atlas', shortKey: 'nav.s.atlas', labelKey: 'nav.atlas', render: renderAtlas, count: '8' },
  { id: 'live', shortKey: 'nav.s.live', labelKey: 'nav.live', render: renderLive },
  { id: 'figures', shortKey: 'nav.s.figures', labelKey: 'nav.figures', render: renderFigures },
  { id: 'architecture', shortKey: 'nav.s.architecture', labelKey: 'nav.architecture', render: renderArchitecture },
  { id: 'manifest', shortKey: 'nav.s.manifest', labelKey: 'nav.manifest', render: renderManifest },
  { id: 'papers', shortKey: 'nav.s.papers', labelKey: 'nav.papers', render: renderPapers },
  { id: 'reproduce', shortKey: 'nav.s.reproduce', labelKey: 'nav.reproduce', render: renderReproduce },
  { id: 'timeline', shortKey: 'nav.s.timeline', labelKey: 'nav.timeline', render: renderTimeline },
  { id: 'glossary', shortKey: 'nav.s.glossary', labelKey: 'nav.glossary', render: renderGlossary },
  { id: 'slides', shortKey: 'nav.s.slides', labelKey: 'nav.slides', render: renderSlides },
  { id: 'docs', shortKey: 'nav.s.docs', labelKey: 'nav.docs', render: renderDocs },
  { id: 'license', shortKey: 'nav.s.license', labelKey: 'nav.license', render: renderLicense }
];

const view = $('#view');
let currentCleanup = null;
let currentRoute = null;

/* ---------------- theme ---------------- */
function initTheme() {
  let saved = null;
  try { saved = localStorage.getItem('nsb.theme'); } catch { /* noop */ }
  const prefersLight = window.matchMedia && window.matchMedia('(prefers-color-scheme: light)').matches;
  document.documentElement.setAttribute('data-theme', saved || (prefersLight ? 'light' : 'dark'));
}

function toggleTheme() {
  const next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
  document.documentElement.setAttribute('data-theme', next);
  try { localStorage.setItem('nsb.theme', next); } catch { /* noop */ }
  redrawCharts();
  toast(next === 'dark' ? t('theme.dark') : t('theme.light'));
}

/* ---------------- navigation ---------------- */
function renderTabs() {
  const inner = $('#tabsInner');
  clear(inner);
  ROUTES.forEach(r => {
    const b = el('button', {
      class: 'tab', type: 'button', role: 'tab', id: 'tab-' + r.id,
      'aria-selected': 'false', 'aria-controls': 'view',
      onclick: () => { location.hash = '#/' + r.id; }
    }, t(r.shortKey || r.labelKey));
    b.title = t(r.labelKey);
    if (r.count) b.append(el('span', { class: 'tab__count' }, r.count));
    inner.append(b);
  });
}

function markTab(id) {
  document.querySelectorAll('.tab').forEach(b => {
    const on = b.id === 'tab-' + id;
    b.setAttribute('aria-selected', on ? 'true' : 'false');
  });
  const active = document.getElementById('tab-' + id);
  if (active && window.innerWidth < 720) {
    active.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' });
  }
}

function renderFooter() {
  const cols = $('#footerCols');
  if (!cols) return;
  clear(cols);
  const groups = [
    { title: t('footer.program'), ids: ['overview', 'constant', 'derivation', 'programs', 'timeline'] },
    { title: t('footer.evidence'), ids: ['labs', 'verification', 'bkm', 'spectrum', 'figures'] },
    { title: t('footer.library'), ids: ['lab3d', 'bbridge', 'shapes', 'flows', 'atlas', 'live', 'slides', 'docs'] },
    { title: t('footer.about'), ids: ['architecture', 'manifest', 'papers', 'reproduce', 'glossary', 'license'] }
  ];
  groups.forEach(g => {
    const col = el('div', { class: 'footer__col' }, el('h5', {}, g.title));
    const ul = el('ul');
    g.ids.forEach(id => {
      const r = ROUTES.find(x => x.id === id);
      if (!r) return;
      ul.append(el('li', {}, el('a', { href: '#/' + id }, t(r.labelKey))));
    });
    col.append(ul);
    cols.append(col);
  });
  const meta = $('#footerMeta');
  if (meta) meta.textContent = t('footer.built');
}

/* ---------------- routing ---------------- */
function routeId() {
  const h = location.hash.replace(/^#\/?/, '').split('?')[0];
  return ROUTES.some(r => r.id === h) ? h : 'overview';
}

function renderRoute(id, { keepScroll = false } = {}) {
  const route = ROUTES.find(r => r.id === id) || ROUTES[0];
  currentRoute = route.id;

  if (typeof currentCleanup === 'function') {
    try { currentCleanup(); } catch { /* noop */ }
    currentCleanup = null;
  }
  clear(view);

  try {
    currentCleanup = route.render(view) || null;
  } catch (err) {
    console.error('[nsb] section failed:', err);
    view.append(el('div', { class: 'callout callout--rose' }, el('p', {}, 'Section failed to render: ' + err.message)));
  }

  markTab(route.id);
  document.title = t(route.labelKey) + ' — navier-stokes-b';
  if (!keepScroll) window.scrollTo({ top: 0, behavior: 'instant' in window ? 'instant' : 'auto' });
}

function onHashChange() {
  renderRoute(routeId());
}

/* ---------------- search ---------------- */
let searchIndex = [];

function buildSearchIndex() {
  searchIndex = [];
  ROUTES.forEach(r => searchIndex.push({ kind: 'section', id: r.id, title: t(r.labelKey), where: t('common.sections'), body: t('mega.desc.' + r.id) }));

  const P = PROGRAMS;
  P.forEach(p => searchIndex.push({ kind: 'program', id: 'programs', title: p.label + ' — ' + (p.title_ru || ''), where: t('nav.programs'), body: p.command || '' }));

  const L = LABS;
  Object.keys(L.labs || {}).forEach(lab => {
    searchIndex.push({ kind: 'lab', id: 'labs', title: lab + ' — ' + t('labs.l' + lab.slice(1)), where: t('nav.labs'), body: '' });
    (L.labs[lab] || []).slice(0, 4).forEach(r => {
      searchIndex.push({ kind: 'test', id: 'labs', title: r.test, where: lab, body: String(r.value) });
    });
  });

  [...FIGURES, ...CHARTS, ...ANIMATIONS].forEach(f => searchIndex.push({ kind: 'figure', id: 'figures', title: f.en, where: t('nav.figures'), body: f.file }));

  const D = DOCUMENTS;
  D.forEach(d => searchIndex.push({ kind: 'document', id: 'papers', title: d.path, where: t('nav.papers'), body: d.en || '' }));
  VERIFICATION.lean.modules.forEach(m => searchIndex.push({ kind: 'module', id: 'verification', title: m.file, where: t('ver.lean.title'), body: m.theorems + ' theorems' }));
  FLOWS.forEach(f => searchIndex.push({ kind: 'flow', id: 'flows', title: f.en + ' / ' + f.ru, where: t('nav.flows'), body: f.src }));
  GLOSSARY.forEach(g => searchIndex.push({ kind: 'term', id: 'glossary', title: g.term.en, where: t('nav.glossary'), body: g.term.ru }));
}

function openSearch() {
  const dlg = $('#searchDialog');
  const input = $('#searchInput');
  const list = $('#searchResults');
  dlg.hidden = false;
  input.value = '';
  input.placeholder = t('search.placeholder');
  renderSearch('');
  input.focus();
  list.onclick = ev => {
    const li = ev.target.closest('li');
    if (!li) return;
    location.hash = '#/' + li.dataset.id;
    closeSearch();
  };
}

function closeSearch() {
  const dlg = $('#searchDialog');
  if (dlg) dlg.hidden = true;
}

function renderSearch(q) {
  const list = $('#searchResults');
  clear(list);
  const query = q.trim().toLowerCase();
  const hits = (query
    ? searchIndex.filter(i => (i.title + ' ' + i.body + ' ' + i.where).toLowerCase().includes(query))
    : searchIndex.filter(i => i.kind === 'section')
  ).slice(0, 40);

  if (!hits.length) {
    list.append(el('li', { style: { color: 'var(--dim)' } }, t('common.noResults')));
    return;
  }
  hits.forEach((h, i) => {
    const li = el('li', { 'data-id': h.id, role: 'option', 'aria-selected': i === 0 ? 'true' : 'false' },
      el('span', { class: 'tag' }, h.kind.slice(0, 4).toUpperCase()),
      el('span', {}, h.title),
      el('span', { class: 's-where' }, h.where)
    );
    list.append(li);
  });
}

/* ---------------- boot ---------------- */
function boot() {
  initTheme();
  renderTabs();
  renderFooter();
  applyI18n(document);

  document.querySelectorAll('[data-lang]').forEach(b => {
    b.addEventListener('click', () => {
      setLang(b.dataset.lang);
    });
  });

  onLangChange(() => {
    renderTabs();
    renderFooter();
    applyI18n(document);
    buildSearchIndex();
    renderRoute(routeId(), { keepScroll: true });
  });

  /* the mega menu and the laboratory console */
  const mega = createMegaMenu({
    routes: ROUTES,
    onNavigate: id => { location.hash = '#/' + id; }
  });
  document.body.append(mega.element);

  const actions = document.querySelector('.topbar__actions');
  if (actions) {
    const megaBtn = el('button', {
      class: 'iconbtn only-desktop', type: 'button', 'data-mega-toggle': '',
      'aria-haspopup': 'true', 'aria-expanded': 'false',
      title: t('mega.open'), 'aria-label': t('mega.open')
    }, el('span', { html: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M4 6h16M4 12h16M4 18h10"/></svg>' }));
    megaBtn.addEventListener('click', e => {
      e.stopPropagation();
      mega.toggle();
      megaBtn.setAttribute('aria-expanded', mega.isOpen() ? 'true' : 'false');
    });
    actions.insertBefore(megaBtn, actions.firstChild);

    const consoleBtn = el('button', {
      class: 'iconbtn', type: 'button', id: 'consoleBtn',
      title: t('console.title'), 'aria-label': t('console.title')
    }, el('span', { html: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><path d="M5 7h14M5 12h14M5 17h14"/><circle cx="9" cy="7" r="2" fill="currentColor" stroke="none"/><circle cx="15" cy="12" r="2" fill="currentColor" stroke="none"/><circle cx="8" cy="17" r="2" fill="currentColor" stroke="none"/></svg>' }));
    consoleBtn.addEventListener('click', () => toggleConsole());
    actions.append(consoleBtn);
  }

  $('#themeBtn').addEventListener('click', toggleTheme);
  $('#searchBtn').addEventListener('click', openSearch);
  $('#searchInput').addEventListener('input', debounce(e => renderSearch(e.target.value), 110));
  $('#searchDialog').addEventListener('click', e => { if (e.target.id === 'searchDialog') closeSearch(); });
  $('#lightboxClose').addEventListener('click', () => { $('#lightbox').hidden = true; });
  $('#lightbox').addEventListener('click', e => { if (e.target.id === 'lightbox') $('#lightbox').hidden = true; });

  const navBtn = $('#navBtn');
  navBtn.addEventListener('click', () => {
    const tabs = $('#tabs');
    const open = tabs.classList.toggle('tabs--open');
    navBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  document.addEventListener('keydown', e => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); openSearch(); }
    if (e.key === 'Escape') { closeSearch(); $('#lightbox').hidden = true; }
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName) || e.target.isContentEditable;
    if (typing) return;
    if (e.key === 'm' || e.key === 'M' || e.key === 'ь') { mega.toggle(); }
    if (e.key === 'c' || e.key === 'C' || e.key === 'с') { toggleConsole(); }
    if (e.key === 'p' || e.key === 'P' || e.key === 'з') { location.hash = '#/slides'; }
  });

  // scroll progress
  const bar = $('#scrollBar');
  const onScroll = () => {
    const h = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.width = (h > 0 ? (window.scrollY / h) * 100 : 0) + '%';
  };
  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', debounce(redrawCharts, 180));

  window.addEventListener('hashchange', onHashChange);
  if (!location.hash) location.replace('#/overview');
  renderRoute(routeId());
  buildSearchIndex();
}

if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot);
else boot();
