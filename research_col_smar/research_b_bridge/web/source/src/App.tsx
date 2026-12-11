/**
 * App.tsx - the shell of the laboratory.
 *
 * Top bar, navigation rail, the command palette (Ctrl/Cmd+K), the footer and
 * the router between the seven pages of the application.
 */

import { useCallback, useEffect, useMemo, useState } from 'react';
import { useI18n } from './i18n';
import { store, useAppState, applyTheme, type ViewKey } from './app/store';
import { Dashboard } from './views/Dashboard';
import { Lab } from './views/Lab';
import { Explorers } from './views/Explorers';
import { Studies } from './views/Studies';
import { Docs, DOCS } from './views/Docs';
import { Gallery, FIGURES } from './views/Gallery';
import { Provenance } from './views/Provenance';
import { STUDIES } from './data/studies';

interface NavItem {
  key: ViewKey;
  icon: string;
  label: string;
  hint: string;
}

const NAV: NavItem[] = [
  { key: 'dashboard', icon: '◎', label: 'nav.dashboard', hint: 'overview' },
  { key: 'lab', icon: '◈', label: 'nav.lab', hint: 'DNS in the browser' },
  { key: 'explorers', icon: '⧉', label: 'nav.explorers', hint: 'sliders' },
  { key: 'studies', icon: '▤', label: 'nav.studies', hint: '12 protocols' },
  { key: 'docs', icon: '✎', label: 'nav.docs', hint: 'theory notes' },
  { key: 'gallery', icon: '▦', label: 'nav.gallery', hint: 'figures' },
  { key: 'provenance', icon: '✓', label: 'nav.provenance', hint: 'sha-256' },
];

interface PaletteItem {
  id: string;
  label: string;
  alt: string;
  group: string;
  hint?: string;
  run: () => void;
}

function CommandPalette({ onClose }: { onClose: () => void }) {
  const { t, lang } = useI18n();
  const [query, setQuery] = useState('');
  const [cursor, setCursor] = useState(0);

  const items = useMemo<PaletteItem[]>(() => {
    const out: PaletteItem[] = [];
    for (const nav of NAV) {
      out.push({
        id: 'view:' + nav.key,
        label: t(nav.label),
        alt: nav.hint,
        group: t('pal.pages'),
        hint: nav.hint,
        run: () => store.set({ view: nav.key, study: undefined, doc: undefined, figure: undefined }),
      });
    }
    for (const study of STUDIES) {
      out.push({
        id: 'study:' + study.id,
        label: study.code + ' ' + (lang === 'ru' ? study.title.ru : study.title.en),
        alt: study.title.en + ' ' + study.title.ru,
        group: t('pal.studies'),
        hint: study.file,
        run: () => store.set({ view: 'studies', study: study.id }),
      });
    }
    for (const doc of DOCS) {
      out.push({
        id: 'doc:' + doc.id,
        label: lang === 'ru' ? doc.titleRu : doc.titleEn,
        alt: doc.titleEn + ' ' + doc.titleRu,
        group: t('pal.docs'),
        hint: doc.id,
        run: () => store.set({ view: 'docs', doc: doc.id }),
      });
    }
    for (const figure of FIGURES) {
      const panel = figure.panels[0];
      out.push({
        id: 'fig:' + figure.stem,
        label: (lang === 'ru' ? panel.ru : panel.en),
        alt: figure.panels.map((p) => p.en + ' ' + p.ru).join(' '),
        group: t('pal.figures'),
        hint: figure.stem,
        run: () => store.set({ view: 'gallery', figure: figure.stem }),
      });
    }
    return out;
  }, [t, lang]);

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return items;
    return items.filter((i) => (i.label + ' ' + i.alt + ' ' + (i.hint ?? '')).toLowerCase().includes(q));
  }, [items, query]);

  useEffect(() => {
    setCursor(0);
  }, [query]);

  const run = useCallback(
    (item: PaletteItem | undefined) => {
      if (!item) return;
      item.run();
      onClose();
    },
    [onClose],
  );

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        setCursor((c) => Math.min(c + 1, Math.max(0, filtered.length - 1)));
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        setCursor((c) => Math.max(0, c - 1));
      } else if (e.key === 'Enter') {
        e.preventDefault();
        run(filtered[cursor]);
      } else if (e.key === 'Escape') {
        e.preventDefault();
        onClose();
      }
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, [filtered, cursor, run, onClose]);

  let lastGroup = '';

  return (
    <div className='overlay' onMouseDown={onClose}>
      <div className='overlay-panel' onMouseDown={(e) => e.stopPropagation()}>
        <div className='overlay-input'>
          <span className='muted'>⌕</span>
          <input
            autoFocus
            value={query}
            placeholder={t('pal.search')}
            onChange={(e) => setQuery(e.target.value)}
          />
          <span className='kbd'>esc</span>
        </div>
        <div className='overlay-list'>
          {filtered.map((item, i) => {
            const header = item.group !== lastGroup ? item.group : null;
            lastGroup = item.group;
            return (
              <div key={item.id}>
                {header ? (
                  <div className='rail-title' style={{ padding: '8px 11px 4px' }}>{header}</div>
                ) : null}
                <button
                  className={'overlay-item' + (i === cursor ? ' on' : '')}
                  onMouseEnter={() => setCursor(i)}
                  onClick={() => run(item)}
                >
                  <span className='small'>{item.label}</span>
                  {item.hint ? <span className='hint'>{item.hint}</span> : null}
                </button>
              </div>
            );
          })}
          {!filtered.length ? <div className='overlay-item muted'>{t('pal.noResults')}</div> : null}
        </div>
      </div>
    </div>
  );
}

export function App() {
  const { t, lang, setLang } = useI18n();
  const state = useAppState();

  useEffect(() => {
    applyTheme(state.theme);
  }, [state.theme]);

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      const target = e.target as HTMLElement | null;
      const typing = target && (target.tagName === 'INPUT' || target.tagName === 'TEXTAREA');
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        store.set({ paletteOpen: !store.get().paletteOpen });
        return;
      }
      if (typing) return;
      if (e.key >= '1' && e.key <= '7') {
        const nav = NAV[Number(e.key) - 1];
        if (nav) {
          e.preventDefault();
          store.set({ view: nav.key, study: undefined, doc: undefined, figure: undefined });
        }
        return;
      }
      if (e.key === '/') {
        e.preventDefault();
        store.set({ paletteOpen: true });
      }
    };
    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, []);

  const view = state.view;
  const title = t(NAV.find((n) => n.key === view)?.label ?? 'nav.dashboard');

  return (
    <div className='app'>
      <header className='topbar'>
        <div className='brand' onClick={() => store.set({ view: 'dashboard' })}>
          <span className='brand-mark'>
            B<span>·</span>BRIDGE
          </span>
          <span className='brand-sub'>{t('app.subtitle')}</span>
        </div>

        <nav className='topbar-nav'>
          {NAV.map((n) => (
            <button
              key={n.key}
              className={'nav-item' + (view === n.key ? ' active' : '')}
              onClick={() => store.set({ view: n.key, study: undefined, doc: undefined, figure: undefined })}
            >
              {t(n.label)}
            </button>
          ))}
        </nav>

        <div className='topbar-right'>
          <button className='search-box' onClick={() => store.set({ paletteOpen: true })} title={t('app.openMenu')}>
            <span className='muted'>⌕</span>
            <span className='small muted'>{t('common.search')}</span>
            <span className='kbd'>⌘K</span>
          </button>
          <div className='seg'>
            <button className={lang === 'en' ? 'on' : ''} onClick={() => setLang('en')}>EN</button>
            <button className={lang === 'ru' ? 'on' : ''} onClick={() => setLang('ru')}>RU</button>
          </div>
          <button
            className='icon-btn'
            title={t('app.theme')}
            onClick={() => store.set({ theme: state.theme === 'dark' ? 'light' : 'dark' })}
          >
            {state.theme === 'dark' ? '☾' : '☀'}
          </button>
        </div>
      </header>

      <div className='shell'>
        <aside className='rail'>
          <div className='rail-group'>
            <div className='rail-title'>{t('rail.explore')}</div>
            {NAV.slice(0, 3).map((n) => (
              <button
                key={n.key}
                className={'rail-item' + (view === n.key ? ' active' : '')}
                onClick={() => store.set({ view: n.key, study: undefined, doc: undefined, figure: undefined })}
              >
                <span className='ico'>{n.icon}</span>
                <span>{t(n.label)}</span>
              </button>
            ))}
          </div>
          <div className='rail-group'>
            <div className='rail-title'>{t('rail.protocol')}</div>
            {NAV.slice(3, 4).map((n) => (
              <button
                key={n.key}
                className={'rail-item' + (view === n.key ? ' active' : '')}
                onClick={() => store.set({ view: n.key, study: undefined, doc: undefined, figure: undefined })}
              >
                <span className='ico'>{n.icon}</span>
                <span>{t(n.label)}</span>
                <span className='count'>{STUDIES.length}</span>
              </button>
            ))}
          </div>
          <div className='rail-group'>
            <div className='rail-title'>{t('rail.reference')}</div>
            {NAV.slice(4).map((n) => (
              <button
                key={n.key}
                className={'rail-item' + (view === n.key ? ' active' : '')}
                onClick={() => store.set({ view: n.key, study: undefined, doc: undefined, figure: undefined })}
              >
                <span className='ico'>{n.icon}</span>
                <span>{t(n.label)}</span>
                {n.key === 'docs' ? <span className='count'>{DOCS.length}</span> : null}
                {n.key === 'gallery' ? <span className='count'>{FIGURES.length}</span> : null}
              </button>
            ))}
          </div>
          <div className='rail-foot'>
            <div className='mono'>research_col_smar</div>
            <div>research_b_bridge</div>
            <div style={{ marginTop: 6 }}>
              {STUDIES.length} {t('foot.protocols')}
            </div>
            <div style={{ marginTop: 6 }}>{t('foot.digests')}</div>
          </div>
        </aside>

        <main className='canvas'>
          <div className='canvas-inner'>
            {view === 'dashboard' ? <Dashboard /> : null}
            {view === 'lab' ? <Lab /> : null}
            {view === 'explorers' ? <Explorers /> : null}
            {view === 'studies' ? <Studies /> : null}
            {view === 'docs' ? <Docs /> : null}
            {view === 'gallery' ? <Gallery /> : null}
            {view === 'provenance' ? <Provenance /> : null}
          </div>
        </main>
      </div>

      <footer className='footer'>
        <span>{title}</span>
        <span>·</span>
        <span>github.com/wild8highlander/navier-stokes-b</span>
        <span className='spacer' style={{ marginLeft: 'auto' }} />
        <span>{t('foot.shortcuts')}</span>
        <span className='kbd'>1–7</span>
      </footer>

      {state.paletteOpen ? <CommandPalette onClose={() => store.set({ paletteOpen: false })} /> : null}
    </div>
  );
}
