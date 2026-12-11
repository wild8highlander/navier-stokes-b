/**
 * i18n.ts - the bilingual dictionary of the laboratory.
 *
 * The repository ships English and Russian versions of every document, so the
 * interface mirrors that: one dictionary, one switch, instant re-render.
 */

import { createContext, useContext } from "react";

export type Lang = "en" | "ru";

type Entry = { en: string; ru: string };

export const DICT: Record<string, Entry> = {
  // chrome
  "app.title": { en: "B·Bridge Studio", ru: "B·Bridge Studio" },
  "app.subtitle": { en: "phase-coherence laboratory", ru: "лаборатория фазовой когерентности" },
  "nav.dashboard": { en: "Overview", ru: "Обзор" },
  "nav.lab": { en: "3D Lab", ru: "3D-лаборатория" },
  "nav.explorers": { en: "Explorers", ru: "Исследования" },
  "nav.studies": { en: "Studies", ru: "Протоколы" },
  "nav.docs": { en: "Theory", ru: "Теория" },
  "nav.gallery": { en: "Gallery", ru: "Галерея" },
  "nav.provenance": { en: "Provenance", ru: "Происхождение" },
  "rail.explore": { en: "Explore", ru: "Исследовать" },
  "rail.protocol": { en: "Protocol", ru: "Протоколы" },
  "rail.reference": { en: "Reference", ru: "Справка" },
  "common.run": { en: "Run", ru: "Запустить" },
  "common.stop": { en: "Stop", ru: "Стоп" },
  "common.reset": { en: "Reset", ru: "Сброс" },
  "common.loading": { en: "Computing\u2026", ru: "Считаем\u2026" },
  "common.close": { en: "Close", ru: "Закрыть" },
  "common.search": { en: "Search everything", ru: "Поиск по всему" },
  "common.copy": { en: "Copy", ru: "Копировать" },
  "common.copied": { en: "Copied", ru: "Скопировано" },
  "common.pass": { en: "PASS", ru: "ПРОЙДЕНО" },
  "common.fail": { en: "FAIL", ru: "НЕ ПРОЙДЕНО" },
  "common.filed": { en: "FILED", ru: "ПОДШИТО" },
  "common.fraction": { en: "fraction", ru: "доля" },
  "common.mean": { en: "mean", ru: "среднее" },
  "common.std": { en: "std", ru: "разброс" },
  "common.interval": { en: "95% interval", ru: "95% интервал" },
  "common.value": { en: "value", ru: "значение" },
  "common.parameter": { en: "parameter", ru: "параметр" },
  "common.note": { en: "Note", ru: "Примечание" },
  "common.pinned": { en: "pinned protocol", ru: "закреплённый протокол" },
  "common.recomputed": { en: "recomputed in browser", ru: "пересчитано в браузере" },
  "common.basis": { en: "basis", ru: "основание" },

  // overview
  "dash.eyebrow": { en: "research_col_smar / research_b_bridge", ru: "research_col_smar / research_b_bridge" },
  "dash.title": {
    en: "One geometric constant b. Two routes. Twelve measured studies.",
    ru: "Одна геометрическая константа b. Два маршрута. Двенадцать измеренных исследований.",
  },
  "dash.sub": {
    en: "The b-bridge layer derives the Smagorinsky–Kolmogorov constants from the geometric correction b = 1/(4π + 2√3) through the chain b → phase coherence → transport statistics → (C_K, C_s), with the corrected master relation as its hub.",
    ru: "Слой b-bridge выводит константы Смагоринского–Колмогорова из геометрической поправки b = 1/(4π + 2√3) через цепочку b → фазовая когерентность → статистика переноса → (C_K, C_s), с исправленным главным соотношением в качестве хаба.",
  },
  "dash.eqLabel": { en: "the corrected master relation (the hub)", ru: "исправленное главное соотношение (хаб)" },
  "dash.constLabel": { en: "geometric constant", ru: "геометрическая константа" },
  "dash.kpi.ck": { en: "Kolmogorov constant C_K", ru: "Константа Колмогорова C_K" },
  "dash.kpi.cs": { en: "Route A C_s (Lilly)", ru: "Маршрут A: C_s (Лилли)" },
  "dash.kpi.csb": { en: "Route B C_s (a priori)", ru: "Маршрут B: C_s (a priori)" },
  "dash.kpi.kappa": { en: "Filtered κ_S", ru: "Фильтрованное κ_S" },
  "dash.kpi.re": { en: "Re_λ (pinned DNS)", ru: "Re_λ (закреплённый DNS)" },
  "dash.kpi.eps": { en: "Dissipation ε", ru: "Диссипация ε" },
  "dash.arc.title": { en: "The arc of the program", ru: "Драматургия программы" },
  "dash.routes.title": { en: "The two routes", ru: "Два маршрута" },
  "dash.verify.title": { en: "Verification state", ru: "Состояние верификации" },
  "dash.claims.title": { en: "Claims registry", ru: "Реестр утверждений" },
  "dash.live.title": { en: "Live computation", ru: "Живой расчёт" },
  "dash.live.sub": {
    en: "The master relation and the spectrum family are recomputed in your browser as you move the sliders.",
    ru: "Главное соотношение и семейство спектров пересчитываются в браузере по мере движения бегунков.",
  },

  // lab
  "lab.title": { en: "Three-dimensional laboratory", ru: "Трёхмерная лаборатория" },
  "lab.sub": {
    en: "A real pseudo-spectral DNS of the master track, solved in your browser, rendered as a rotatable volumetric field with particle advection, slice planes and a live spectrum.",
    ru: "Настоящий псевдо-спектральный DNS мастер-трека, считаемый в браузере и отрисованный как вращаемый объёмный каскад с адвекцией частиц, плоскостями срезов и живым спектром.",
  },
  "lab.solver": { en: "Solver", ru: "Решатель" },
  "lab.render": { en: "Rendering", ru: "Отрисовка" },
  "lab.diagnostics": { en: "Diagnostics", ru: "Диагностика" },
  "lab.grid": { en: "Grid N³", ru: "Сетка N³" },
  "lab.nu": { en: "Viscosity ν", ru: "Вязкость ν" },
  "lab.dt": { en: "Time step dt", ru: "Шаг времени dt" },
  "lab.steps": { en: "Steps", ru: "Шаги" },
  "lab.forcing": { en: "Forcing power", ru: "Мощность принуждения" },
  "lab.seed": { en: "Random seed", ru: "Зерно генератора" },
  "lab.field": { en: "Field", ru: "Поле" },
  "lab.mode": { en: "Render mode", ru: "Режим отрисовки" },
  "lab.volume": { en: "Volume", ru: "Объём" },
  "lab.particles": { en: "Particles", ru: "Частицы" },
  "lab.slices": { en: "Slices", ru: "Срезы" },
  "lab.slicePos": { en: "Slice position", ru: "Положение среза" },
  "lab.iso": { en: "Iso-value", ru: "Изолиния" },
  "lab.opacity": { en: "Opacity", ru: "Непрозрачность" },
  "lab.threshold": { en: "Threshold", ru: "Порог" },
  "lab.points": { en: "Particles", ru: "Частицы" },
  "lab.speed": { en: "Advection speed", ru: "Скорость адвекции" },
  "lab.trail": { en: "Trail length", ru: "Длина следа" },
  "lab.reset": { en: "Reset camera", ru: "Сброс камеры" },
  "lab.shot": { en: "Snapshot", ru: "Снимок" },
  "lab.ortho": { en: "Orthogonal", ru: "Ортогональные" },
  "lab.persp": { en: "Perspective", ru: "Перспектива" },
  "lab.wire": { en: "Wireframe box", ru: "Каркас домена" },
  "lab.axes": { en: "Axes", ru: "Оси" },
  "lab.streaming": { en: "Live field", ru: "Живое поле" },
  "lab.pending": { en: "Run the solver to fill the volume.", ru: "Запустите решатель, чтобы заполнить объём." },
  "lab.elapsed": { en: "elapsed", ru: "прошло" },
  "lab.perStep": { en: "per step", ru: "на шаг" },
  "lab.eta": { en: "estimated total", ru: "оценка общего времени" },
  "lab.busy": { en: "Solver is running", ru: "Решатель работает" },
  "lab.done": { en: "Run finished", ru: "Расчёт завершён" },
  "lab.field.vorticity": { en: "Vorticity |ω|", ru: "Закрученность |ω|" },
  "lab.field.strain": { en: "Strain |S|", ru: "Деформация |S|" },
  "lab.field.q": { en: "Q-criterion", ru: "Q-критерий" },
  "lab.field.speed": { en: "Speed |u|", ru: "Скорость |u|" },

  // explorers
  "exp.title": { en: "Interactive explorers", ru: "Интерактивные расчёты" },
  "exp.sub": {
    en: "Every panel below recomputes the corresponding piece of the research program live. Move a slider and watch the physics answer.",
    ru: "Каждая панель ниже пересчитывает соответствующую часть исследовательской программы вживую. Сдвиньте бегунок — и физика ответит.",
  },
  "exp.master": { en: "Master relation", ru: "Главное соотношение" },
  "exp.spectrum": { en: "Spectrum laboratory", ru: "Лаборатория спектров" },
  "exp.kappa": { en: "κ_S moment closure", ru: "Моментное замыкание κ_S" },
  "exp.filter": { en: "Filter-width axis", ru: "Ось ширины фильтра" },
  "exp.bresponse": { en: "b-response of the triad", ru: "b-отклик триада" },
  "exp.universality": { en: "Joint universality", ru: "Совместная универсальность" },
  "exp.dynamic": { en: "Dynamic procedure", ru: "Динамическая процедура" },
  "exp.ladder": { en: "Viscosity ladder", ru: "Лестница вязкости" },
  "exp.budget": { en: "Error budget", ru: "Бюджет ошибок" },
  "exp.forcingStreams": { en: "Forcing streams", ru: "Потоки принуждения" },
  "exp.extension": { en: "Stream extension", ru: "Расширение потоков" },
  "exp.dns": { en: "DNS control room", ru: "Пульт DNS" },
  "exp.ck": { en: "Kolmogorov constant C_K", ru: "Константа Колмогорова C_K" },
  "exp.kappaS": { en: "Intermittency κ_S", ru: "Интермиттентность κ_S" },
  "exp.filterType": { en: "Filter family", ru: "Семейство фильтра" },
  "exp.sharp": { en: "sharp", ru: "резкий" },
  "exp.gaussian": { en: "gaussian", ru: "гауссов" },
  "exp.box": { en: "box", ru: "прямоугольный" },
  "exp.delta": { en: "Filter width Δ/dx", ru: "Ширина фильтра Δ/dx" },
  "exp.eps": { en: "Dissipation ε", ru: "Диссипация ε" },
  "exp.alpha": { en: "Transfer constant α", ru: "Константа переноса α" },
  "exp.intermittency": { en: "Intermittency knob", ru: "Ручка интермиттентности" },
  "exp.sweep": { en: "Sweep s = sin θ", ru: "Развёртка s = sin θ" },
  "exp.realizations": { en: "Realisations", ru: "Реализации" },
  "exp.streams": { en: "Streams k", ru: "Потоки k" },
  "exp.bootstrap": { en: "Bootstrap replicas", ru: "Реплики бутстрэпа" },
  "exp.run": { en: "Recompute", ru: "Пересчитать" },
  "exp.computing": { en: "Computing\u2026", ru: "Считаем\u2026" },
  "exp.result": { en: "Result", ru: "Результат" },
  "exp.anchor": { en: "Anchor", ru: "Якорь" },
  "exp.deviation": { en: "Deviation", ru: "Отклонение" },
  "exp.exact": { en: "Exact benchmark", ru: "Точный бенчмарк" },
  "exp.montecarlo": { en: "Monte-Carlo", ru: "Метод Монте-Карло" },

  // studies
  "stud.title": { en: "Twelve measured studies", ru: "Двенадцать измеренных исследований" },
  "stud.sub": {
    en: "Every study of the program with its pinned protocol, its verification gates and the headline numbers read from the shipped protocol files.",
    ru: "Каждое исследование программы с закреплённым протоколом, воротами верификации и ключевыми числами из поставляемых файлов протоколов.",
  },
  "stud.question": { en: "Question", ru: "Вопрос" },
  "stud.result": { en: "Headline result", ru: "Главный результат" },
  "stud.gates": { en: "Verification gates", ru: "Ворота верификации" },
  "stud.protocol": { en: "Protocol file", ru: "Файл протокола" },
  "stud.method": { en: "Method", ru: "Метод" },
  "stud.open": { en: "Open study", ru: "Открыть исследование" },

  // theory
  "docs.title": { en: "Theory and derivations", ru: "Теория и выводы" },
  "docs.sub": {
    en: "The documents of the module: the twelve theory notes in English and Russian, the numbers guide, the glossary and the audit.",
    ru: "Документы модуля: двенадцать теоретических записок на английском и русском, руководство по числам, глоссарий и аудит.",
  },
  "docs.search": { en: "Filter documents", ru: "Фильтр документов" },
  "docs.reading": { en: "min read", ru: "мин чтения" },
  "docs.words": { en: "words", ru: "слов" },
  "docs.theory": { en: "Theory notes", ru: "Теоретические записки" },
  "docs.reference": { en: "Reference", ru: "Справка" },

  // gallery
  "gal.title": { en: "Figure gallery", ru: "Галерея фигур" },
  "gal.sub": {
    en: "Every figure of the module, English and Russian, regenerated from the pinned protocols by the repository's figure script.",
    ru: "Все фигуры модуля, английские и русские, перегенерированные из закреплённых протоколов скриптом репозитория.",
  },
  "gal.all": { en: "All", ru: "Все" },
  "gal.english": { en: "English", ru: "Английские" },
  "gal.russian": { en: "Russian", ru: "Русские" },
  "gal.animations": { en: "Animations", ru: "Анимации" },

  // provenance
  "prov.title": { en: "Provenance and verification", ru: "Происхождение и верификация" },
  "prov.sub": {
    en: "The shipped protocols carry the SHA-256 of the code that produced them. The browser recomputes the digests of the files it serves and compares them with the pinned manifest.",
    ru: "Поставляемые протоколы несут SHA-256 кода, который их создал. Браузер пересчитывает дайджесты обслуживаемых файлов и сравнивает их с закреплённым манифестом.",
  },
  "prov.manifest": { en: "Manifest check", ru: "Проверка манифеста" },
  "prov.hashes": { en: "Pinned digests", ru: "Закреплённые дайджесты" },
  "prov.files": { en: "Files", ru: "Файлы" },
  "prov.verified": { en: "verified", ru: "проверено" },
  "prov.mismatch": { en: "mismatch", ru: "расхождение" },
  "prov.absent": { en: "not served", ru: "не обслуживается" },
  "prov.claims": { en: "Claims", ru: "Утверждения" },
  "prov.gates": { en: "Gates", ru: "Ворота" },
  "prov.claim": { en: "Claim", ru: "Утверждение" },
  "prov.source": { en: "Source", ru: "Источник" },
  "prov.tolerance": { en: "Tolerance", ru: "Допуск" },
  "prov.pending": { en: "checking", ru: "проверяется" },
  "prov.allProtocols": { en: "All protocols", ru: "Все протоколы" },
  "prov.failedOnly": { en: "Failed only", ru: "Только расхождения" },

  // palette
  "pal.pages": { en: "Pages", ru: "Страницы" },
  "pal.studies": { en: "Studies", ru: "Исследования" },
  "pal.docs": { en: "Documents", ru: "Документы" },
  "pal.figures": { en: "Figures", ru: "Фигуры" },
  "pal.hint": { en: "to navigate", ru: "для навигации" },
  "pal.search": { en: "Search pages, studies, figures and terms", ru: "Страницы, исследования, фигуры и термины" },
  "pal.noResults": { en: "Nothing found", ru: "Ничего не найдено" },

  // chrome
  "app.theme": { en: "Theme", ru: "Тема" },
  "app.lang": { en: "Language", ru: "Язык" },
  "app.openMenu": { en: "Open the command palette", ru: "Открыть палитру команд" },
  "foot.repo": { en: "source", ru: "исходники" },
  "foot.protocols": { en: "pinned protocols", ru: "закреплённых протоколов" },
  "foot.shortcuts": { en: "Ctrl+K command palette", ru: "Ctrl+K палитра команд" },
  "foot.digests": { en: "digests verified in the browser", ru: "дайджесты проверены в браузере" },
};

export function translate(key: string, lang: Lang): string {
  const entry = DICT[key];
  if (!entry) return key;
  return entry[lang] ?? entry.en;
}

export interface I18nContextValue {
  lang: Lang;
  setLang: (lang: Lang) => void;
  t: (key: string) => string;
}

export const I18nContext = createContext<I18nContextValue>({
  lang: "en",
  setLang: () => undefined,
  t: (key: string) => key,
});

export function useI18n(): I18nContextValue {
  return useContext(I18nContext);
}
