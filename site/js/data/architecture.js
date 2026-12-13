/* ============================================================
   architecture — the repository tree, the modules and the flow
   Counts are measured from the tree this site was built from.
   ============================================================ */

export const TREE = [
  { name: '.github', files: 30, en: 'CI, Pages, Release and security workflows; issue forms; repository scripts.',
    ru: 'CI, Pages, Release и security-воркфлоу; формы issues; скрипты репозитория.' },
  { name: 'assets', files: 72, en: 'SVG brand marks, the 300 dpi academic figure set, charts and eight physics animations.',
    ru: 'SVG-знаки бренда, академический набор фигур 300 dpi, графики и восемь физических анимаций.' },
  { name: 'data', files: 23, en: 'The evidence layer: JSON protocols of every run, the pinned L1–L5 baseline and the publication plots.',
    ru: 'Слой доказательств: JSON-протоколы всех прогонов, закреплённая база L1–L5 и публикационные графики.' },
  { name: 'docs', files: 2, en: 'The toolkit guide and the documentation index.',
    ru: 'Руководство по инструментарию и указатель документации.' },
  { name: 'monograph', files: 7, en: 'The two-language monograph (RU/EN, PDF + DOCX) with its covers.',
    ru: 'Двуязычная монография (RU/EN, PDF + DOCX) с обложками.' },
  { name: 'nsb-lab-multilang', files: 33, en: 'The same laboratory in eight editions — Julia, Python, C, C++, Rust, Go, PHP and the browser.',
    ru: 'Та же лаборатория в восьми изданиях — Julia, Python, C, C++, Rust, Go, PHP и браузер.' },
  { name: 'nsb-lab-research', files: 72, en: 'The research-side laboratory: monitors, monographs and scripts of the dynamic programme.',
    ru: 'Исследовательская лаборатория: мониторы, монографии и скрипты динамической программы.' },
  { name: 'nsb_kit', files: 27, en: 'The installable Python toolkit: constants, rotation, spectral solver, KdV, Smagorinsky, audit and plotting.',
    ru: 'Устанавливаемый Python-инструментарий: константы, поворот, спектральный решатель, KdV, Смагоринский, аудит и графики.' },
  { name: 'papers', files: 87, en: 'The typeset articles, the KdV chapter, the white papers and the compilable LaTeX sources.',
    ru: 'Свёрстанные статьи, глава по KdV, white papers и компилируемые исходники LaTeX.' },
  { name: 'research_col_smar', files: 1481, en: 'Satellite: the Smagorinsky–Kolmogorov constants programme — three-language code, 13 laboratories, reports, reference states and a monograph.',
    ru: 'Спутник: программа констант Смагоринского–Колмогорова — код на трёх языках, 13 лабораторий, отчёты, эталонные состояния и монография.' },
  { name: 'research_lab', files: 20, en: 'The dynamics laboratory: a 3D pseudo-spectral NSE solver with BKM monitors and extrapolation protocols.',
    ru: 'Лаборатория динамики: 3D псевдоспектральный решатель NSE с мониторами БКМ и протоколами экстраполяции.' },
  { name: 'research_webapp_fluid', files: 24, en: 'Satellite: the browser-native 2D Navier–Stokes laboratory.',
    ru: 'Спутник: браузерная 2D-лаборатория Навье–Стокса на нативном JS.' },
  { name: 'verification', files: 280, en: 'The verification framework: the Lean 4 core, the Python and Julia chains, the monolith, the pytest layer and the whole-tree auditor.',
    ru: 'Фреймворк верификации: ядро Lean 4, цепочки Python и Julia, монолит, слой pytest и аудитор всего дерева.' },
  { name: 'site', files: 4, en: 'This site — published by GitHub Pages on every push that touches it.',
    ru: 'Этот сайт — публикуется GitHub Pages при каждом push, который его затрагивает.' }
];

export const ROOT_FILES = [
  { name: 'README.md', en: 'The programme guide — the full narrative of the repository.', ru: 'Руководство программы — полный рассказ о репозитории.' },
  { name: 'VERIFICATION.md', en: 'The verification and provenance hub: claim inventory, entry points, dispute protocol.', ru: 'Хаб верификации и происхождения: инвентарь утверждений, точки входа, протокол споров.' },
  { name: 'MANIFEST.json', en: 'The sha256 and byte size of every file in the build.', ru: 'sha256 и размер в байтах каждого файла сборки.' },
  { name: 'CITATION.cff', en: 'Machine-readable citation metadata.', ru: 'Машиночитаемые метаданные цитирования.' },
  { name: 'Makefile', en: 'Every verification target behind one entry point.', ru: 'Все цели верификации за одной точкой входа.' },
  { name: 'LICENSE.md / .ru / .zh', en: 'IPL-RP-1.0 in three languages.', ru: 'IPL-RP-1.0 на трёх языках.' },
  { name: 'NOTICE.md', en: 'The copyright notice.', ru: 'Уведомление об авторских правах.' },
  { name: 'CONTRIBUTING.md', en: 'How to contribute as an offer of rights.', ru: 'Как участвовать: предложение прав.' },
  { name: 'SECURITY.md', en: 'The security policy.', ru: 'Политика безопасности.' },
  { name: 'RELEASE_PASSPORT.md', en: 'The release passport — what is pinned in every tagged archive.', ru: 'Паспорт релиза — что закреплено в каждом архиве тега.' }
];

/** The dependency graph of the programme, drawn as columns. */
export const FLOW = [
  {
    node: { code: 'KIRCHHOFF', en: 'Kirchhoff point-vortex system', ru: 'Система точечных вихрей Кирхгоффа' },
    to: [
      { code: 'b', en: 'b = 1/(4π + 2√3)', ru: 'b = 1/(4π + 2√3)' },
      { code: 'θ_b', en: 'θ_b = arcsin(b)', ru: 'θ_b = arcsin(b)' }
    ]
  },
  {
    node: { code: 'RODRIGUES', en: 'Rodrigues rotation of the velocity field', ru: 'Поворот Родригеса поля скорости' },
    to: [
      { code: 'LERAY', en: 'Leray projection absorbs the gradient', ru: 'Проекция Лерэ поглощает градиент' },
      { code: 'KDV', en: 'KdV chapter 16 · §16.29', ru: 'Глава 16 по KdV · §16.29' },
      { code: 'SK', en: 'Smagorinsky–Kolmogorov programme', ru: 'Программа Смагоринского–Колмогорова' }
    ]
  },
  {
    node: { code: 'REGULARITY', en: 'Analytical regularity argument (BKM under the b-protocol)', ru: 'Аналитический аргумент о регулярности (БКМ при b-протоколе)' },
    to: [
      { code: 'P1–P7', en: 'Open problems P1–P7 — pre-registered, executed', ru: 'Открытые проблемы P1–P7 — зарегистрированы, исполнены' },
      { code: 'NSB96', en: 'NSB-96 laboratories L1–L17', ru: 'Лаборатории NSB-96 L1–L17' },
      { code: 'VERIFY', en: 'Lean 4 · Python · Julia · monolith', ru: 'Lean 4 · Python · Julia · монолит' }
    ]
  },
  {
    node: { code: 'DATA', en: 'data/results/*.json — pinned protocols', ru: 'data/results/*.json — закреплённые протоколы' },
    to: [
      { code: 'MONO', en: 'Monographs RU/EN + KdV chapter', ru: 'Монографии RU/EN + глава по KdV' },
      { code: 'AUDIT', en: 'Whole-tree audit — five evidence groups', ru: 'Аудит дерева — пять групп доказательств' },
      { code: 'SITE', en: 'This site — generated from the protocols', ru: 'Этот сайт — порождён протоколами' }
    ]
  }
];

export const MODULES = [
  { code: 'ANALYTIC', en: 'The analytical core', ru: 'Аналитическое ядро',
    d: { en: 'The full derivation of b from the Kirchhoff system, the Rodrigues rotation, the Leray-absorption argument and the regularity conclusion.',
         ru: 'Полный вывод b из системы Кирхгоффа, поворот Родригеса, аргумент о поглощении Лерэ и вывод о регулярности.' },
    link: 'verification/lean4/' },
  { code: 'FORMAL', en: 'Lean 4 core', ru: 'Ядро Lean 4',
    d: { en: 'Structural theorems machine-checked with no `sorry` and no project axioms; the axiom base of 128 core theorems is printed by the audit file.',
         ru: 'Структурные теоремы проверены машиной без `sorry` и проектных аксиом; база аксиом 128 теорем печатается аудит-файлом.' },
    link: 'verification/lean4/' },
  { code: 'COMPUTATIONAL', en: 'Python & Julia chains', ru: 'Цепочки Python и Julia',
    d: { en: 'Two independent arithmetics — mpmath at 50 digits and BigFloat — recompute the numbers from first principles under one output contract.',
         ru: 'Две независимые арифметики — mpmath на 50 цифр и BigFloat — заново считают числа по одному контракту вывода.' },
    link: 'verification/scripts/' },
  { code: 'MONOLITH', en: 'The self-contained monolith', ru: 'Самодостаточный монолит',
    d: { en: 'One stdlib-only file, 22 tasks, two passes, with its own PNG/GIF/SVG/PDF renderer and a Python mirror in Julia.',
         ru: 'Один файл только на стандартной библиотеке, 22 задачи, два прохода, собственный рендерер PNG/GIF/SVG/PDF и зеркало на Julia.' },
    link: 'verification/verify_ns_full.py' },
  { code: 'PHYSICS', en: 'Physics runs P1–P6', ru: 'Физические прогоны P1–P6',
    d: { en: 'Microphysics, grid convergence, buoyancy, ensemble dispersion, droplet feedback and universality — JSON protocols, deterministic seeds.',
         ru: 'Микрофизика, сеточная сходимость, плавучесть, ансамблевая дисперсия, обратная связь капель и универсальность — протоколы с фиксированными сидами.' },
    link: 'verification/code/' },
  { code: 'COLS', en: 'NSB-96 laboratory suite', ru: 'Набор лабораторий NSB-96',
    d: { en: 'Thirteen laboratories at 48³ → 96³ → 112³ with pre-registered pass/fail batteries and pinned verdict records.',
         ru: 'Тринадцать лабораторий на 48³ → 96³ → 112³ с зарегистрированными батареями pass/fail и закреплёнными протоколами вердиктов.' },
    link: 'research_col_smar/tools/' },
  { code: 'SMAG', en: 'Smagorinsky–Kolmogorov satellite', ru: 'Спутник Смагоринского–Колмогорова',
    d: { en: 'The closed relation between the two undetermined constants of turbulence, re-derived in three languages and sealed by its own monograph.',
         ru: 'Замкнутое соотношение двух неопределённых констант турбулентности, перевыведенное на трёх языках и скреплённое собственной монографией.' },
    link: 'research_col_smar/' },
  { code: 'FLUID', en: 'Browser fluid laboratory', ru: 'Браузерная жидкостная лаборатория',
    d: { en: 'A dependency-free 2D Navier–Stokes laboratory in the browser: cascade, spectral slopes, decay and forced regimes.',
         ru: 'Самодостаточная 2D-лаборатория Навье–Стокса в браузере: каскад, спектральные наклоны, затухание и вынужденный режим.' },
    link: 'research_webapp_fluid/' },
  { code: 'MULTI', en: 'Eight language editions', ru: 'Восемь языковых изданий',
    d: { en: 'The same laboratory and the same self-test suite ported to Julia, Python, C, C++, Rust, Go, PHP and the browser.',
         ru: 'Та же лаборатория и тот же набор самопроверок, перенесённые в Julia, Python, C, C++, Rust, Go, PHP и браузер.' },
    link: 'nsb-lab-multilang/' },
  { code: 'DOCS', en: 'Books and papers', ru: 'Книги и статьи',
    d: { en: 'The two-language monograph, the full paper, the compact preprint, the white papers and the KdV chapter — with LaTeX sources.',
         ru: 'Двуязычная монография, полная статья, компактный препринт, white papers и глава по KdV — вместе с исходниками LaTeX.' },
    link: 'papers/' },
  { code: 'AUDIT', en: 'Integrity and CI', ru: 'Целостность и CI',
    d: { en: 'Manifest checksums, the whole-tree auditor, the eight CI gates and the docs-hygiene README gate.',
         ru: 'Контрольные суммы манифеста, аудитор дерева, восемь врат CI и ворот гигиены документации.' },
    link: '.github/workflows/' }
];

export const SERVICES = [
  { en: 'The project site — this page, deployed by the Pages workflow whenever site/ or assets/ change.',
    ru: 'Сайт проекта — эта страница, которую публикует воркфлоу Pages при изменении site/ или assets/.' },
  { en: 'The browser fluid lab — a self-contained in-browser Navier–Stokes laboratory.',
    ru: 'Браузерная жидкостная лаборатория — самодостаточная лаборатория Навье–Стокса в браузере.' },
  { en: 'The Julia laboratory app — an interactive solver, diagnostics and PDF report generator.',
    ru: 'Лабораторное приложение на Julia — интерактивный решатель, диагностика и генерация PDF-отчётов.' },
  { en: 'The animation factory — rebuilds all physics GIFs from the repository’s own solvers in about two minutes.',
    ru: 'Фабрика анимаций — заново создаёт все физические GIF собственными решателями примерно за две минуты.' },
  { en: 'The aggregate runner — executes every verification suite under one output contract and one exit code.',
    ru: 'Агрегатор — исполняет все наборы верификации по одному контракту вывода и одному коду возврата.' },
  { en: 'The installable toolkit nsb_kit — constants, rotation, spectral solver, KdV, Smagorinsky, audit and plotting as a package.',
    ru: 'Устанавливаемый инструментарий nsb_kit — константы, поворот, спектральный решатель, KdV, Смагоринский, аудит и графики как пакет.' }
];