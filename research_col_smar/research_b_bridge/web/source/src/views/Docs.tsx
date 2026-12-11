/**
 * Docs.tsx - the reading room of the module.
 *
 * The twelve theory notes and the reference documents are shipped verbatim
 * from the repository, in both languages. Switching the interface language
 * switches the document as well; nothing here is rewritten for the web.
 */

import { useMemo, useState } from 'react';
import { useI18n, type Lang } from '../i18n';
import { Markdown } from '../ui/markdown';
import { store, useAppState } from '../app/store';

const theoryEn = import.meta.glob('../content/theory/*.md', { query: '?raw', eager: true, import: 'default' }) as Record<string, string>;
const theoryRu = import.meta.glob('../content/theory/ru/*.md', { query: '?raw', eager: true, import: 'default' }) as Record<string, string>;
const docsEn = import.meta.glob('../content/docs/*.md', { query: '?raw', eager: true, import: 'default' }) as Record<string, string>;

function fileOf(path: string): string {
  const parts = path.split('/');
  return parts[parts.length - 1];
}

function titleOf(source: string, fallback: string): string {
  for (const line of source.split('\n')) {
    if (line.startsWith('# ')) return line.slice(2).trim();
  }
  return fallback;
}

function wordsOf(source: string): number {
  return source.split(/\s+/).filter(Boolean).length;
}

export interface DocItem {
  id: string;
  group: 'theory' | 'reference';
  titleEn: string;
  titleRu: string;
  words: number;
  body: (lang: Lang) => string;
}

function buildDocs(): DocItem[] {
  const out: DocItem[] = [];

  const theoryKeys = Object.keys(theoryEn).sort();
  theoryKeys.forEach((key, index) => {
    const name = fileOf(key);
    const en = theoryEn[key];
    const ru = theoryRu['../content/theory/ru/' + name];
    out.push({
      id: 'theory/' + name.replace(/\.md$/, ''),
      group: 'theory',
      titleEn: titleOf(en, name),
      titleRu: ru ? titleOf(ru, name) : titleOf(en, name),
      words: wordsOf(en),
      body: (lang) => (lang === 'ru' && ru ? ru : en),
    });
  });

  const docKeys = Object.keys(docsEn).sort();
  for (const key of docKeys) {
    const name = fileOf(key);
    if (/_RU\.md$/.test(name)) continue;
    const en = docsEn[key];
    const ruName = name.replace(/\.md$/, '_RU.md');
    const ru = docsEn['../content/docs/' + ruName];
    out.push({
      id: 'docs/' + name.replace(/\.md$/, ''),
      group: 'reference',
      titleEn: titleOf(en, name),
      titleRu: ru ? titleOf(ru, name) : titleOf(en, name),
      words: wordsOf(en),
      body: (lang) => (lang === 'ru' && ru ? ru : en),
    });
  }
  return out;
}

export const DOCS = buildDocs();

export function Docs() {
  const { t, lang } = useI18n();
  const [query, setQuery] = useState('');
  const state = useAppState();
  const current = state.doc ?? DOCS[0].id;

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase();
    if (!q) return DOCS;
    return DOCS.filter((d) => {
      const hay = (d.titleEn + ' ' + d.titleRu + ' ' + d.id).toLowerCase();
      return hay.includes(q);
    });
  }, [query]);

  const active = DOCS.find((d) => d.id === current) ?? DOCS[0];
  const activeIndex = DOCS.findIndex((d) => d.id === active.id);
  const prev = activeIndex > 0 ? DOCS[activeIndex - 1] : null;
  const next = activeIndex >= 0 && activeIndex < DOCS.length - 1 ? DOCS[activeIndex + 1] : null;

  const open = (id: string) => store.set({ view: 'docs', doc: id });

  const groups: { key: DocItem['group']; label: string }[] = [
    { key: 'theory', label: t('docs.theory') },
    { key: 'reference', label: t('docs.reference') },
  ];

  return (
    <>
      <div className='page-head'>
        <div className='eyebrow'>research_col_smar / research_b_bridge</div>
        <h1>{t('docs.title')}</h1>
        <p>{t('docs.sub')}</p>
      </div>

      <div className='grid docs-layout' style={{ alignItems: 'start' }}>
        <div className='card card-pad' style={{ position: 'sticky', top: 0 }}>
          <div className='search-box' style={{ width: '100%', minWidth: 0, marginBottom: 12 }}>
            <span className='muted'>⌕</span>
            <input
              placeholder={t('docs.search')}
              value={query}
              onChange={(e) => setQuery(e.target.value)}
            />
          </div>
          {groups.map((group) => {
            const items = filtered.filter((d) => d.group === group.key);
            if (!items.length) return null;
            return (
              <div key={group.key} style={{ marginBottom: 14 }}>
                <div className='rail-title' style={{ padding: '0 0 6px' }}>{group.label}</div>
                {items.map((d) => (
                  <button
                    key={d.id}
                    className={'rail-item' + (d.id === active.id ? ' active' : '')}
                    style={{ display: 'block' }}
                    onClick={() => open(d.id)}
                  >
                    <span className='small'>{lang === 'ru' ? d.titleRu : d.titleEn}</span>
                  </button>
                ))}
              </div>
            );
          })}
          {!filtered.length ? <div className='small muted'>{t('pal.noResults')}</div> : null}
        </div>

        <div className='card'>
          <div className='card-head'>
            <div>
              <h3 style={{ fontSize: 17 }}>{lang === 'ru' ? active.titleRu : active.titleEn}</h3>
              <p className='card-sub'>
                <span className='mono tiny'>{active.id}</span>
              </p>
            </div>
            <span className='spacer' />
            <span className='chip'>
              {active.words} {t('docs.words')} / {Math.max(1, Math.round(active.words / 200))} {t('docs.reading')}
            </span>
          </div>
          <div className='card-pad'>
            <Markdown source={active.body(lang)} />
            <div className='row' style={{ marginTop: 28, gap: 10 }}>
              <button className='btn' disabled={!prev} onClick={() => prev && open(prev.id)}>
                &larr; {prev ? (lang === 'ru' ? prev.titleRu : prev.titleEn) : ''}
              </button>
              <span className='spacer' />
              {next ? (
                <button className='btn' onClick={() => open(next.id)}>
                  {lang === 'ru' ? next.titleRu : next.titleEn} &rarr;
                </button>
              ) : null}
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
