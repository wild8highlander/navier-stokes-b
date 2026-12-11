/**
 * store.ts - the application state.
 *
 * A tiny external store (no dependency) shared through useSyncExternalStore:
 * theme, language, the active view and the command palette.
 */

import { useSyncExternalStore } from 'react';
import type { Lang } from '../i18n';

export type ViewKey =
  | 'dashboard'
  | 'lab'
  | 'explorers'
  | 'studies'
  | 'docs'
  | 'gallery'
  | 'provenance';

export interface AppState {
  theme: 'dark' | 'light';
  lang: Lang;
  view: ViewKey;
  paletteOpen: boolean;
  study?: string;
  doc?: string;
  figure?: string;
}

const STORAGE_KEY = 'b-bridge-studio-v4';

const VIEWS: ViewKey[] = ['dashboard', 'lab', 'explorers', 'studies', 'docs', 'gallery', 'provenance'];

function parseHash(): Partial<AppState> {
  const out: Partial<AppState> = {};
  const hash = location.hash.replace('#/', '');
  if (!hash) return out;
  const [view, arg] = hash.split('/');
  if (view && VIEWS.indexOf(view as ViewKey) >= 0) out.view = view as ViewKey;
  if (out.view === 'studies' && arg) out.study = arg;
  if (out.view === 'docs' && arg) out.doc = arg;
  if (out.view === 'gallery' && arg) out.figure = arg;
  return out;
}

function initial(): AppState {
  const state: AppState = {
    theme: 'dark',
    lang: 'ru',
    view: 'dashboard',
    paletteOpen: false,
  };
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) {
      const saved = JSON.parse(raw) as Partial<AppState>;
      Object.assign(state, saved);
    }
    Object.assign(state, parseHash());
  } catch {
    /* ignore malformed storage */
  }
  return state;
}

let state: AppState = initial();
const listeners = new Set<() => void>();

function persist(): void {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  } catch {
    /* storage unavailable */
  }
}

function emit(): void {
  for (const l of listeners) l();
}

export const store = {
  get(): AppState {
    return state;
  },
  subscribe(fn: () => void): () => void {
    listeners.add(fn);
    return () => listeners.delete(fn);
  },
  set(patch: Partial<AppState>): void {
    const next = { ...state, ...patch };
    if (
      next.theme === state.theme &&
      next.lang === state.lang &&
      next.view === state.view &&
      next.paletteOpen === state.paletteOpen &&
      next.study === state.study &&
      next.doc === state.doc &&
      next.figure === state.figure
    ) {
      return;
    }
    state = next;
    persist();
    if (next.view !== 'dashboard') {
      const extra = next.study ?? next.doc ?? next.figure ?? '';
      history.replaceState(null, '', `#/${next.view}${extra ? '/' + extra : ''}`);
    } else {
      history.replaceState(null, '', '#/dashboard');
    }
    emit();
  },
};

export function useAppState(): AppState {
  return useSyncExternalStore(store.subscribe, store.get, store.get);
}

// The hash is a deep link: editing it or using the back button navigates.
if (typeof window !== 'undefined') {
  window.addEventListener('hashchange', () => {
    const patch = parseHash();
    if (Object.keys(patch).length) store.set(patch);
  });
}

/** Toggle the theme and keep the document in sync. */
export function applyTheme(theme: 'dark' | 'light'): void {
  document.documentElement.setAttribute('data-theme', theme);
}
