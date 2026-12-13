/* ============================================================
   publications — the typeset documents of the tree
   `path` is relative to the repository root; the site links out
   to GitHub because Pages publishes only site/.
   ============================================================ */

export const REPO = 'https://github.com/wild8highlander/navier-stokes-b';
export const RAW = 'https://raw.githubusercontent.com/wild8highlander/navier-stokes-b/main';

export function repoUrl(path) { return REPO + '/blob/main/' + path; }
export function rawUrl(path) { return RAW + '/' + path; }

export const DOCUMENTS = [
  {
    group: 'preprint', label: 'papers.preprint', path: 'papers/preprint/preprint_v3.pdf', fmt: 'PDF', size: 65284,
    en: 'The compact preprint — the shortest complete statement of the result: the correction, the angle, the Leray-absorption argument, the regularity conclusion and the BKM analysis.',
    ru: 'Компактный препринт — кратчайшее полное изложение результата: коррекция, угол, аргумент о поглощении Лерэ, вывод о регулярности и анализ БКМ.',
    highlight: true
  },
  {
    group: 'preprint', label: 'papers.preprint', path: 'papers/preprint/preprint_v2.pdf', fmt: 'PDF', size: 119850,
    en: 'The previous preprint edition — the fifteen-minute path of the reading guide.',
    ru: 'Предыдущее издание препринта — маршрут на пятнадцать минут из руководства по чтению.'
  },
  {
    group: 'full', label: 'papers.full', path: 'papers/correction-b/main.pdf', fmt: 'PDF', size: 80532,
    en: 'The full paper: the derivation of b from the Kirchhoff point-vortex system, the regularity argument and the numerical stress tests.',
    ru: 'Полная статья: вывод b из системы точечных вихрей Кирхгоффа, аргумент о регулярности и численные стресс-тесты.'
  },
  {
    group: 'full', label: 'papers.full', path: 'papers/correction-b/derivation/wave_coupling.pdf', fmt: 'PDF', size: 180664,
    en: 'Derivation paper — the wave-coupling identity and its role in the proof chain.',
    ru: 'Выводная статья — тождество волнового сопряжения и его роль в цепочке доказательств.'
  },
  {
    group: 'whitepaper', label: 'papers.whitepaper', path: 'papers/whitepapers/navier-stokes-b-whitepaper-en.pdf', fmt: 'PDF', size: 379013, lang: 'EN',
    en: 'The English white paper — a one-hour orientation document for reviewers.',
    ru: 'Английский white paper — часовой ориентирующий документ для рецензентов.'
  },
  {
    group: 'whitepaper', label: 'papers.whitepaper', path: 'papers/whitepapers/navier-stokes-b-whitepaper-ru.pdf', fmt: 'PDF', size: 420541, lang: 'RU',
    en: 'The Russian white paper — the same orientation document in Russian.',
    ru: 'Русский white paper — тот же ориентирующий документ на русском языке.'
  },
  {
    group: 'monograph', label: 'papers.monograph', path: 'monograph/MONOGRAPH_EN.pdf', fmt: 'PDF', size: 1978526, lang: 'EN',
    en: 'The monograph, English edition — the book-length treatment with every run and its parameter tables.',
    ru: 'Монография, английское издание — книжная постановка со всеми прогонами и их таблицами параметров.'
  },
  {
    group: 'monograph', label: 'papers.monograph', path: 'monograph/MONOGRAPH_RU.pdf', fmt: 'PDF', size: 1941731, lang: 'RU',
    en: 'The monograph, Russian edition.',
    ru: 'Монография, русское издание.'
  },
  {
    group: 'monograph', label: 'papers.monograph', path: 'monograph/MONOGRAPH_EN.docx', fmt: 'DOCX', size: 1419349, lang: 'EN',
    en: 'The monograph in Word format, English edition — editable.',
    ru: 'Монография в формате Word, английское издание — редактируемая.'
  },
  {
    group: 'monograph', label: 'papers.monograph', path: 'monograph/MONOGRAPH_RU.docx', fmt: 'DOCX', size: 1422380, lang: 'RU',
    en: 'The monograph in Word format, Russian edition — editable.',
    ru: 'Монография в формате Word, русское издание — редактируемая.'
  },
  {
    group: 'kdv', label: 'papers.kdv', path: 'papers/kdv/KdV_b_correction_Chapter16_EN.pdf', fmt: 'PDF', size: 7494309, lang: 'EN',
    en: 'KdV chapter 16, English edition — including the §16.29 exact-solver protocol.',
    ru: 'Глава 16 по KdV, английское издание — включая протокол точного решателя §16.29.'
  },
  {
    group: 'kdv', label: 'papers.kdv', path: 'papers/kdv/KdV_b_correction_Chapter16_RU.pdf', fmt: 'PDF', size: 7677073, lang: 'RU',
    en: 'KdV chapter 16, Russian edition.',
    ru: 'Глава 16 по KdV, русское издание.'
  },
  {
    group: 'kdv', label: 'papers.kdv', path: 'papers/kdv/KdV_b_correction_Chapter16_EN.docx', fmt: 'DOCX', size: 8872630, lang: 'EN',
    en: 'KdV chapter 16 in Word format, English edition.',
    ru: 'Глава 16 по KdV в формате Word, английское издание.'
  },
  {
    group: 'kdv', label: 'papers.kdv', path: 'papers/kdv/KdV_b_correction_Chapter16_RU.docx', fmt: 'DOCX', size: 8911275, lang: 'RU',
    en: 'KdV chapter 16 in Word format, Russian edition.',
    ru: 'Глава 16 по KdV в формате Word, русское издание.'
  },
  {
    group: 'constants', label: 'papers.constants', path: 'research_col_smar/monograph/research_col_smar/MONOGRAPH_EN.pdf', fmt: 'PDF', size: 3110872, lang: 'EN',
    en: 'The Smagorinsky–Kolmogorov monograph, English edition — the constants program in book form.',
    ru: 'Монография по Смагоринскому–Колмогорову, английское издание — программа констант в книжной форме.'
  },
  {
    group: 'constants', label: 'papers.constants', path: 'research_col_smar/monograph/research_col_smar/MONOGRAPH_RU.pdf', fmt: 'PDF', size: 3186245, lang: 'RU',
    en: 'The Smagorinsky–Kolmogorov monograph, Russian edition.',
    ru: 'Монография по Смагоринскому–Колмогорову, русское издание.'
  }
];

export const LATEX = [
  { path: 'papers/src/preprint/preprint_v3.tex', en: 'Preprint source', ru: 'Исходник препринта' },
  { path: 'papers/src/preprint/preprint.tex', en: 'Preprint source (v2)', ru: 'Исходник препринта (v2)' },
  { path: 'papers/src/main/main_v3.tex', en: 'Main paper source', ru: 'Исходник основной статьи' },
  { path: 'papers/src/main/main_v2.tex', en: 'Main paper source (v2)', ru: 'Исходник основной статьи (v2)' },
  { path: 'papers/src/main/main.tex', en: 'Main paper source (v1)', ru: 'Исходник основной статьи (v1)' },
  { path: 'papers/kdv/kdv/kdv_improved.py', en: 'The §16.29 improved KdV solver', ru: 'Улучшенный решатель KdV из §16.29' }
];

export const BIBTEX = `@misc{isaev2026navierstokesb,
  author       = {Isaev, Iskhak Khamzatovich},
  title        = {Correction b as Polarization Twisting:
                  Analytical Proof of 3D Navier--Stokes Regularity
                  without Dissipation},
  year         = {2026},
  howpublished = {GitHub repository navier-stokes-b},
  url          = {https://github.com/wild8highlander/navier-stokes-b},
  doi          = {10.5281/zenodo.21825394}
}`;

export const APA = `Isaev, I. K. (2026). Correction b as Polarization Twisting: Analytical
Proof of 3D Navier–Stokes Regularity without Dissipation. GitHub repository
navier-stokes-b. https://doi.org/10.5281/zenodo.21825394`;

export const IDENTIFIERS = [
  { key: 'papers.doi', value: '10.5281/zenodo.21825394', href: 'https://doi.org/10.5281/zenodo.21825394' },
  { key: 'papers.zenodo', value: 'Zenodo record', href: 'https://zenodo.org/records/21825394' },
  { key: 'papers.orcid', value: '0009-0003-7299-0701', href: 'https://orcid.org/0009-0003-7299-0701' }
];

/** Documents live in the repository root — Pages publishes only site/. */
export const LIVE_LABS = [
  {
    id: 'fluid',
    path: 'research_webapp_fluid/index.html',
    titleKey: 'live.fluid.h',
    descKey: 'live.fluid.p'
  },
  {
    id: 'multilang',
    path: 'nsb-lab-multilang/webapp/index.html',
    titleKey: 'live.multilang.h',
    descKey: 'live.multilang.p'
  },
  {
    id: 'julia',
    path: 'verification/scripts/julia_lab/',
    titleKey: 'live.julia.h',
    descKey: 'live.julia.p',
    dir: true
  },
  {
    id: 'anim',
    path: 'verification/scripts/make_animations.py',
    titleKey: 'live.anim.h',
    descKey: 'live.anim.p'
  }
];