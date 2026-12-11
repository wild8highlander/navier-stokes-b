/**
 * main.tsx - the entry point.
 *
 * Fonts, KaTeX and the design system are loaded here, the interface language
 * is bound to the store, and the shell is mounted.
 */

import { StrictMode, useMemo, useSyncExternalStore } from 'react';
import { createRoot } from 'react-dom/client';

import '@fontsource/inter/400.css';
import '@fontsource/inter/500.css';
import '@fontsource/inter/600.css';
import '@fontsource/inter/700.css';
import '@fontsource/jetbrains-mono/400.css';
import '@fontsource/jetbrains-mono/600.css';
import 'katex/dist/katex.min.css';
import './styles/app.css';

import { App } from './App';
import { I18nContext, translate, type Lang } from './i18n';
import { store, applyTheme } from './app/store';

function Root() {
  const state = useSyncExternalStore(store.subscribe, store.get, store.get);
  const value = useMemo(
    () => ({
      lang: state.lang,
      setLang: (lang: Lang) => store.set({ lang }),
      t: (key: string) => translate(key, state.lang),
    }),
    [state.lang],
  );
  return (
    <I18nContext.Provider value={value}>
      <App />
    </I18nContext.Provider>
  );
}

applyTheme(store.get().theme);
document.documentElement.setAttribute('lang', store.get().lang);

const container = document.getElementById('root');
if (container) {
  container.innerHTML = '';
  createRoot(container).render(
    <StrictMode>
      <Root />
    </StrictMode>,
  );
}
