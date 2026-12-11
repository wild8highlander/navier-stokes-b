/**
 * studies.ts - the twelve measured studies of the program.
 *
 * The narrative comes from the module README (English and Russian); the
 * numbers come from the pinned protocol files in src/protocols, which are
 * imported verbatim so that the laboratory never invents a measurement.
 */

import p1Raw from '../protocols/p1a_kappa_audit.json?raw';
import p2Raw from '../protocols/p2b_b_response.json?raw';
import p3Raw from '../protocols/p3c_joint_universality.json?raw';
import p4Raw from '../protocols/p4d_dns_functional.json?raw';
import p5Raw from '../protocols/p5e_filter_scaling.json?raw';
import p6Raw from '../protocols/p6f_dynamic_b_procedure.json?raw';
import p7Raw from '../protocols/p7g_ensemble_robustness.json?raw';
import p8Raw from '../protocols/p8h_multistream.json?raw';
import p9Raw from '../protocols/p9i_viscosity_ladder.json?raw';
import p10Raw from '../protocols/p10j_error_budget.json?raw';
import p11Raw from '../protocols/p11k_b_response_filter_axis.json?raw';
import p12Raw from '../protocols/p12l_stream_extension.json?raw';

export const PROTOCOL_RAW: Record<string, string> = {
  'p1a_kappa_audit': p1Raw,
  'p2b_b_response': p2Raw,
  'p3c_joint_universality': p3Raw,
  'p4d_dns_functional': p4Raw,
  'p5e_filter_scaling': p5Raw,
  'p6f_dynamic_b_procedure': p6Raw,
  'p7g_ensemble_robustness': p7Raw,
  'p8h_multistream': p8Raw,
  'p9i_viscosity_ladder': p9Raw,
  'p10j_error_budget': p10Raw,
  'p11k_b_response_filter_axis': p11Raw,
  'p12l_stream_extension': p12Raw,
};

export interface Bilingual {
  en: string;
  ru: string;
}

export interface Study {
  id: string;
  n: number;
  code: string;
  file: string;
  title: Bilingual;
  question: Bilingual;
  result: Bilingual;
  method: Bilingual;
  data: Record<string, unknown>;
}

export const STUDIES: Study[] = [
  {
    id: 'p1a',
    n: 1,
    code: 'No.1',
    file: 'p1a_kappa_audit.json',
    title: {
      en: 'Audit of the kappa_S closure',
      ru: 'Аудит замыкания kappa_S',
    },
    question: {
      en: 'Where does the master relation hide a moment closure?',
      ru: 'Где главное соотношение прячет моментное замыкание?',
    },
    result: {
      en: 'Corrected hub C_s = 1/(pi (3C_K/2)^(3/4) sqrt(kappa_S)); exact Gaussian benchmark kappa_S = 1.1418394; C_s(kappa_S = 1) = 0.17327 against Lilly 0.17326 (difference 6e-6); the two routes are separated - A (Lilly flux, amplitude statistics) and B (a priori Germano, signed third-order correlation).',
      ru: 'Исправленный хаб C_s = 1/(pi (3C_K/2)^(3/4) sqrt(kappa_S)); точный гауссов бенчмарк kappa_S = 1.1418394; C_s(kappa_S = 1) = 0.17327 против Lilly 0.17326 (разница 6e-6); разведены два маршрута - A (лиллиевский поток, амплитудная статистика) и B (a priori Германо, знаковая корреляция третьего порядка).',
    },
    method: {
      en: 'Exact closed forms plus a Monte-Carlo cross-check of the weighted chi^2 decomposition of |S|^2.',
      ru: 'Точные замкнутые формы плюс проверка Монте-Карло разложения |S|^2 по взвешенному хи-квадрат.',
    },
    data: JSON.parse(p1Raw) as Record<string, unknown>,
  },
  {
    id: 'p2b',
    n: 2,
    code: 'No.2',
    file: 'p2b_b_response.json',
    title: {
      en: 'The B_theta response theory',
      ru: 'Теория отклика B_theta',
    },
    question: {
      en: 'What changes when the triad sector is rotated?',
      ru: 'Что меняет фазовое вращение триада?',
    },
    result: {
      en: 'Odd-even splitting: every third-order statistic acquires an O(s) response on any field, including a Gaussian one (verified to 3e-8); kappa_S and E(k) respond only at O(b^2) - the kappa_S shield is at most 0.32%, so C_s shifts by at most 0.16% along route A; all first-order coefficients A2, A3, B2, B3, L1, L2, M3 are derived in closed form and reduced to one functional.',
      ru: 'Правила нечётно-чётного расщепления: каждая статистика третьего порядка получает O(s)-отклик на любом поле, включая гауссово (верифицировано до 3e-8); kappa_S и E(k) отвечают только на O(b^2) - экран kappa_S не превышает 0.32%, значит сдвиг C_s по маршруту A не более 0.16%; все коэффициенты первого порядка A2, A3, B2, B3, L1, L2, M3 выведены в замкнутой форме и сведены к одному функционалу.',
    },
    method: {
      en: '48^3 protocol grid, seed 20261210, four fields: Gaussian random-phase and one quadratic coherent step.',
      ru: 'Сетка протокола 48^3, seed 20261210, четыре поля: гауссово со случайными фазами и один квадратичный когерентный шаг.',
    },
    data: JSON.parse(p2Raw) as Record<string, unknown>,
  },
  {
    id: 'p3c',
    n: 3,
    code: 'No.3',
    file: 'p3c_joint_universality.json',
    title: {
      en: 'Joint universality of (C_s, C_K)',
      ru: 'Совместная универсальность (C_s, C_K)',
    },
    question: {
      en: 'What exactly does b determine?',
      ru: 'Что именно определяет b?',
    },
    result: {
      en: 'J1 the two-route curve C_s(s) = sqrt(B(s)) is determined by C_K(s) to 6.7e-16; J2 the response is linear (fit and prediction agree to 1.00000003); J3 the balance angle s* = 1.21-1.38 lies outside the rotation window; J4 at theta_b the two routes differ by a factor 52-2080: route A moves by at most 0.06%, while route B injects C_s = 0.0338-0.0365, that is 21-22% of the route A value.',
      ru: 'J1 двухмаршрутная кривая C_s(s) = sqrt(B(s)) детерминирована значением C_K(s) с точностью 6.7e-16; J2 отклик кривой линеен (фит и предсказание совпадают до 1.00000003); J3 угол баланса s* = 1.21-1.38 лежит вне окна вращения; J4 при theta_b маршруты расходятся в 52-2080 раз: маршрут A сдвигается не более чем на 0.06%, тогда как маршрут B инжектирует C_s = 0.0338-0.0365, то есть 21-22% от значения маршрута A.',
    },
    method: {
      en: 'The same four protocol fields, a 23-point sweep of s = sin(theta) and a sharp test filter of Delta = 4 dx.',
      ru: 'Те же четыре протокольных поля, развёртка из 23 точек по s = sin(theta) и резкий тест-фильтр Delta = 4 dx.',
    },
    data: JSON.parse(p3Raw) as Record<string, unknown>,
  },
  {
    id: 'p4d',
    n: 4,
    code: 'No.4',
    file: 'p4d_dns_functional.json',
    title: {
      en: 'The unified functional on the P4 DNS fields',
      ru: 'Единый функционал на полях P4 DNS',
    },
    question: {
      en: 'Does any of this survive on the real cascade?',
      ru: 'Выживает ли всё это на реальном каскаде?',
    },
    result: {
      en: 'One pass of germano/kappa/m3 over a stationary DNS ensemble (48^3, Re_lambda = 167.6): the linear response is verified to 4e-5; the base numerator N_G(0) = +2.58e-4 on 24 of 24 snapshots (100% forward); the b-shift is O(1) - the coherence channel competes with the dynamical base; the kappa_S shield stays below 7e-5; route B gives C_s = 0.0334-0.0347 and an implied C_K around 11.7-12.4; there is no inertial range on a 48^3 grid (slope -3.35), a quantified resolution limit rather than a failure.',
      ru: 'Один проход germano/kappa/m3 по стационарному DNS-ансамблю (48^3, Re_lambda = 167.6): линейный отклик верифицирован до 4e-5; базовый числитель N_G(0) = +2.58e-4 на 24 из 24 снимков (100% форвард); b-сдвиг имеет порядок единицы - канал когерентности сопоставим с динамической базой; экран kappa_S не превышает 7e-5; маршрут B даёт C_s = 0.0334-0.0347 и подразумеваемую C_K около 11.7-12.4; инерционного диапазона на сетке 48^3 нет (наклон -3.35) - это квантифицированный предел разрешения, а не провал.',
    },
    method: {
      en: '48^3 pseudo-spectral DNS, RK2, 2/3 rule, white-in-time solenoidal forcing, 1600 steps, seed 424242, bitwise deterministic.',
      ru: 'Псевдо-спектральный DNS 48^3, РК2, правило 2/3, белое по времени солиноидальное принуждение, 1600 шагов, seed 424242, бит-в-бит детерминирован.',
    },
    data: JSON.parse(p4Raw) as Record<string, unknown>,
  },
  {
    id: 'p5e',
    n: 5,
    code: 'No.5',
    file: 'p5e_filter_scaling.json',
    title: {
      en: 'Filter-width scaling of the two routes',
      ru: 'Масштабирование маршрутов по ширине фильтра',
    },
    question: {
      en: 'How do the routes depend on Delta?',
      ru: 'Как маршруты зависят от Delta?',
    },
    result: {
      en: 'Ten filter configurations (Delta/dx in {1,2,3,4,6} x {sharp, gaussian} x 24 snapshots): gate G1 - bitwise reproduction of the No.4 ensemble (max abs diff 0.0 in the producing environment; in another environment the same gate diverges at machine precision, 8.5e-14 - see the addendum); the kappa_S plateau [1.1385, 1.1467] sits close to the Gaussian value on every resolved filter; the route B share C_s^B/C_s,A grows from 0.125 to 0.335 with Delta (sharp), while the implied C_K falls from 4562 to 6.4 - the resolution limit becomes a directed curve; the structural zero of Leonard N_G(Delta = dx) = +5.3e-9.',
      ru: 'Десять конфигураций фильтра (Delta/dx в {1,2,3,4,6} x {резкий, гауссов} x 24 снимка): ворота G1 - бит-в-бит воспроизведение ансамбля No.4 (max abs diff 0.0 в породившем окружении; в другом окружении тот же гейт расходится на уровне машинной точности, 8.5e-14 - см. оговорку); плато kappa_S [1.1385, 1.1467] близко к гауссову на каждом разрешённом фильтре; доля маршрута B C_s^B/C_s,A растёт с 0.125 до 0.335 по Delta (резкий), тогда как подразумеваемая C_K падает с 4562 до 6.4 - предел разрешения становится направленной кривой; структурный ноль Леонарда N_G(Delta = dx) = +5.3e-9.',
    },
    method: {
      en: 'The measured axis of filter widths on the real cascade: 10 configurations, 24 snapshots each, sharp and Gaussian test filters.',
      ru: 'Измеренная ось ширин фильтра на реальном каскаде: 10 конфигураций, по 24 снимка, резкие и гауссовы тест-фильтры.',
    },
    data: JSON.parse(p5Raw) as Record<string, unknown>,
  },
  {
    id: 'p6f',
    n: 6,
    code: 'No.6',
    file: 'p6f_dynamic_b_procedure.json',
    title: {
      en: 'The b-response of the dynamic procedure',
      ru: 'b-отклик динамической процедуры',
    },
    question: {
      en: 'What does b do to the Germano-Lilly constant?',
      ru: 'Что b делает с константой Германо-Лилли?',
    },
    result: {
      en: 'A new theorem T-6B: the exact O(s) response of the dynamic constant dC = (A1 D - A D1)/D^2 with explicit insertion functionals for the L and M kernels at both filter levels, verified on DNS to 1.1e-7 (T-6A on 2Delta: 6.9e-9); the measured shift dC b is about -1e-4 and exceeds the dynamical base by a factor 8.4-136; the even channel stays below 0.3%; the raw C_dyn^2(0) is negative on 21 of 24 snapshots - backscatter is detected and reported without clipping.',
      ru: 'Новая теорема T-6B: точный O(s)-отклик динамической константы dC = (A1 D - A D1)/D^2 с явными функционалами вставки для ядер L и M на обоих уровнях фильтрации, верифицирована на DNS до 1.1e-7 (T-6A на 2Delta: 6.9e-9); измеренный сдвиг dC b порядка -1e-4 превышает динамическую базу в 8.4-136 раз; чётный канал не превышает 0.3%; сырая C_dyn^2(0) отрицательна на 21 из 24 снимков - backscatter обнаружен и сообщён без отсечения.',
    },
    method: {
      en: '24 snapshots of the P4 protocol, the exact O(s) expansion of the dynamic procedure and a seven-point s sweep.',
      ru: '24 снимка протокола P4, точное O(s)-разложение динамической процедуры и развёртка из семи точек по s.',
    },
    data: JSON.parse(p6Raw) as Record<string, unknown>,
  },
  {
    id: 'p7g',
    n: 7,
    code: 'No.7',
    file: 'p7g_ensemble_robustness.json',
    title: {
      en: 'Ensemble robustness: sixteen realisations',
      ru: 'Ансамблевая робастность: шестнадцать реализаций',
    },
    question: {
      en: 'Are the headline numbers facts of an ensemble?',
      ru: 'Являются ли заголовочные числа фактами ансамбля?',
    },
    result: {
      en: 'Eight Gaussian plus eight coherent fresh realisations (seed 20261211): probe linearity within 3e-8 on 16 of 16; the forward sign on 16 of 16; the manufactured constant C_s^inj/C_s,A = 0.208 +/- 0.011, inside the pre-registered band on 16 of 16; the w^3 reversal c_3 = -0.432 +/- 0.030 - candidate No.3 confirmed as an ensemble fact; the spread of the even channel is quantified (median 0.66, range [0.10, 2.59]).',
      ru: 'Восемь гауссовых и восемь когерентных свежих реализаций (seed 20261211): пробная линейность не хуже 3e-8 на 16 из 16; форвард-знак на 16 из 16; изготовленная константа C_s^inj/C_s,A = 0.208 +/- 0.011, в пре-регистрированной полосе на 16 из 16; разворот w^3 c_3 = -0.432 +/- 0.030 - кандидат No.3 подтверждён как факт ансамбля; разброс чётного канала квантифицирован (медиана 0.66, диапазон [0.10, 2.59]).',
    },
    method: {
      en: 'One rng stream, sixteen independent realisations, a seventeen-point s sweep and the pre-registered selection rules.',
      ru: 'Один поток генератора, шестнадцать независимых реализаций, развёртка из семнадцати точек по s и пре-регистрированные правила отбора.',
    },
    data: JSON.parse(p7Raw) as Record<string, unknown>,
  },
  {
    id: 'p8h',
    n: 8,
    code: 'No.8',
    file: 'p8h_multistream.json',
    title: {
      en: 'The between-run ensemble of the P4 protocol',
      ru: 'Межпрогонный ансамбль протокола P4',
    },
    question: {
      en: 'Do the DNS numbers survive a different forcing sample?',
      ru: 'Выживают ли DNS-числа при другой выборке принуждения?',
    },
    result: {
      en: 'Four committed forcing streams, 96 snapshots: gate S1 - stream 0 reproduces the pinned No.4 ensemble bitwise (diff 0.0); the forward base holds on 96 of 96 snapshots; the magnitude of the base depends on the stream - N_G(0) = +1.84e-4 +/- 1.0e-4 pooled; the b-shift ratio is 2.30 +/- 1.70 (per stream 0.92-5.13, O(1) and larger everywhere); epsilon and Re_lambda are robust to the stream (within 4.3% and 9%).',
      ru: 'Четыре закоммиченных потока принуждения, 96 снимков: ворота S1 - поток 0 воспроизводит закреплённый ансамбль No.4 бит-в-бит (diff 0.0); форвард-база держится на 96 из 96 снимков; величина базы зависит от потока - N_G(0) = +1.84e-4 +/- 1.0e-4 в пуле; отношение b-сдвига 2.30 +/- 1.70 (по потокам 0.92-5.13, O(1) и больше везде); epsilon и Re_lambda робастны к потоку (в пределах 4.3% и 9%).',
    },
    method: {
      en: 'Four forcing streams replayed through the pinned P4 protocol with 24 snapshots each.',
      ru: 'Четыре потока принуждения, воспроизведённые через закреплённый протокол P4, по 24 снимка на поток.',
    },
    data: JSON.parse(p8Raw) as Record<string, unknown>,
  },
  {
    id: 'p9i',
    n: 9,
    code: 'No.9',
    file: 'p9i_viscosity_ladder.json',
    title: {
      en: 'The viscosity ladder',
      ru: 'Лестница вязкости',
    },
    question: {
      en: 'How do resolution and Reynolds number trade against each other?',
      ru: 'Как меняются разрешение и число Рейнольдса?',
    },
    result: {
      en: 'The P4 protocol re-run at four viscosities (nu = 0.0035 / 0.005 / 0.0075 / 0.01) with gates V1-V3: the canonical rung reproduces the pinned No.4 rows snapshot by snapshot to machine precision (8.5e-14), Re_lambda decreases strictly (166.9 -> 61.7) and k_max/k_eta grows strictly (1.24 -> 3.32); a negative result: resolving the dissipation range makes the band steep rather than Kolmogorov (slope -3.34 -> -9.73, the fitted C_K collapses 3.19 -> 0.11), the coherent base falls by a factor 18.7 (the sign survives 48 of 48 snapshots) and the route B share falls 0.208 -> 0.138 - the resolution claim becomes a directed curve with a price.',
      ru: 'Протокол P4 заново на четырёх вязкостях (nu = 0.0035 / 0.005 / 0.0075 / 0.01) с воротами V1-V3: каноническая ступень воспроизводит закреплённые строки No.4 снимок за снимком до машинной точности (8.5e-14), Re_lambda строго убывает (166.9 -> 61.7), а k_max/k_eta строго растёт (1.24 -> 3.32); отрицательный результат: разрешение диапазона диссипации делает полосу круче, а не колмогоровской (наклон -3.34 -> -9.73, фитир C_K схлопывается 3.19 -> 0.11), когерентная база падает в 18.7 раза (знак переживает 48 из 48 снимков), доля маршрута B падает 0.208 -> 0.138 - утверждение о разрешении становится направленной кривой с ценой.',
    },
    method: {
      en: 'Four rungs of the pinned protocol, twelve snapshots per rung, the resolution limit measured rather than assumed.',
      ru: 'Четыре ступени закреплённого протокола, по двенадцать снимков на ступень; предел разрешения измеряется, а не предполагается.',
    },
    data: JSON.parse(p9Raw) as Record<string, unknown>,
  },
  {
    id: 'p10j',
    n: 10,
    code: 'No.10',
    file: 'p10j_error_budget.json',
    title: {
      en: 'The statistical error budget',
      ru: 'Статистический бюджет ошибок',
    },
    question: {
      en: 'What are the honest intervals of the DNS numbers?',
      ru: 'Каковы честные интервалы DNS-чисел?',
    },
    result: {
      en: 'Nested ANOVA over the pinned population of 96 snapshots: the between-stream share eta^2 = 0.98-1.00 for all coherent quantities (against 0.056 for epsilon); the cluster bootstrap is anti-conservative at k = 4 (measured ratio 0.430), so the recommended interval is the two-level Student interval with 3 degrees of freedom; the sign of the coherent base is resolved (96 of 96, 100% of 4000 replicas, all four leave-one-out subsets positive), but its magnitude is not: the two-level 95% interval of N_G(0) is [-1.80e-4, +5.48e-4]; the filtered kappa_S interval contains the exact Gaussian benchmark.',
      ru: 'Декомпозиция вложенного ANOVA по закреплённой популяции из 96 снимков: межпотоковая доля eta^2 = 0.98-1.00 для всех когерентных величин (против 0.056 для epsilon); кластерный бутстрэп антиконсервативен при k = 4 (измеренное отношение 0.430), поэтому рекомендован двухуровневый интервал Стьюдента с 3 степенями свободы; знак когерентной базы разрешён (96 из 96, 100% из 4000 реплик, все четыре LOO-подмножества положительны), а её величина - нет: двухуровневый 95% интервал N_G(0) равен [-1.80e-4, +5.48e-4]; интервал фильтрованного kappa_S содержит точный гауссов бенчмарк.',
    },
    method: {
      en: 'Nested ANOVA, hierarchical cluster bootstrap and two-level Student intervals over the pinned 96-row population.',
      ru: 'Вложенный ANOVA, иерархический кластерный бутстрэп и двухуровневые интервалы Стьюдента по закреплённой популяции из 96 строк.',
    },
    data: JSON.parse(p10Raw) as Record<string, unknown>,
  },
  {
    id: 'p11k',
    n: 11,
    code: 'No.11',
    file: 'p11k_b_response_filter_axis.json',
    title: {
      en: 'The b-response along the filter axis',
      ru: 'b-отклик вдоль оси фильтра',
    },
    question: {
      en: 'Does the coherence channel survive the whole filter family?',
      ru: 'Сохраняется ли канал когерентности на всём семействе фильтров?',
    },
    result: {
      en: 'The ratio r(Delta) = b N^(1)(Delta) / N_G(Delta) measured on the real cascade in eight test-filter configurations (sharp Delta/dx = 1...6, gaussian 2/4/6) with gates K1-K6: reproduction of the pinned No.4 rows at machine precision (8.5e-14, relatively 3.5e-15), a 100% forward base at every width, linearity of the odd channel at small s (within 4.5e-5), a residual on the physical angle (within 4.4e-2), a kappa_S shield (within 9.4e-4) and the size of the channel on the resolved widths (r = 1.93 / 1.87 / 1.10 for sharp at Delta = 2/3/4 dx, 0.88 / 0.94 / 0.91 for gaussian at 2/4/6 dx) - and the finding that refuted the first design: the channel decays with Delta, r = 0.334 at Delta = 6 dx sharp, which refutes the blanket hypothesis and is recorded in the protocol rather than hidden.',
      ru: 'Отношение r(Delta) = b N^(1)(Delta) / N_G(Delta), измеренное на реальном каскаде в восьми конфигурациях тест-фильтра (резкий Delta/dx = 1...6, гауссов 2/4/6) с воротами K1-K6: воспроизведение закреплённых строк No.4 на уровне машинной точности (8.5e-14, относительно 3.5e-15), 100% форвард-база при каждой ширине, линейность нечётного канала при малых s (не хуже 4.5e-5), остаток на физическом угле (не хуже 4.4e-2), экран kappa_S (не хуже 9.4e-4) и размер канала на разрешённых ширинах (r = 1.93 / 1.87 / 1.10 для резкого при Delta = 2/3/4 dx, 0.88 / 0.94 / 0.91 для гауссова при 2/4/6 dx) - и находка, опровергшая первый дизайн: канал затухает с Delta, r = 0.334 при Delta = 6 dx резкого, что опровергает сплошную гипотезу и зафиксировано в протоколе, а не скрыто.',
    },
    method: {
      en: 'Eight test-filter configurations on the real cascade, the forward base and the odd-channel linearity checked at every width.',
      ru: 'Восемь конфигураций тест-фильтра на реальном каскаде; форвард-база и линейность нечётного канала проверяются при каждой ширине.',
    },
    data: JSON.parse(p11Raw) as Record<string, unknown>,
  },
  {
    id: 'p12l',
    n: 12,
    code: 'No.12',
    file: 'p12l_stream_extension.json',
    title: {
      en: 'Closing the interval on N_G(0)',
      ru: 'Закрытие интервала на N_G(0)',
    },
    question: {
      en: 'Is the magnitude of the coherent channel resolvable with more realisations?',
      ru: 'Разрешима ли величина когерентного канала бо́льшим числом реализаций?',
    },
    result: {
      en: 'Streams S5-S10 pooled with the pinned S1-S4 give k = 10 and 240 snapshots: the hierarchical t(9) interval of the coherent base is CLOSED, N_G(0) = +1.864e-4 [+0.799, +2.930]e-4 (t = 3.96 against 2.262; at k = 4 it was open at [-1.80, +5.48]e-4) - and the closure cascades: C_s^B = +2.73e-2 [+1.67, +3.79]e-2 and C_s^B/C_s,A = 0.168 [0.103, 0.234] are now resolved. The first FILED finding of the program: one realisation out of ten is in a full backscatter state (S5: N_G(0) < 0 on 24 of 24 snapshots with healthy kappa_S = 1.1403 and Re_lambda = 166.8) - the forward base depends on the realisation; the response ratio stays open (+0.825 [-2.02, +3.67]).',
      ru: 'Потоки S5-S10, объединённые с закреплёнными S1-S4, дают k = 10 и 240 снимков: иерархический интервал t(9) когерентной базы ЗАКРЫТ, N_G(0) = +1.864e-4 [+0.799, +2.930]e-4 (t = 3.96 против 2.262; при k = 4 он был открыт [-1.80, +5.48]e-4) - и закрытие каскадом: C_s^B = +2.73e-2 [+1.67, +3.79]e-2 и C_s^B/C_s,A = 0.168 [0.103, 0.234] теперь разрешены. Первая ПОДШИТАЯ находка программы: одна реализация из десяти находится в полном состоянии backscatter (S5: N_G(0) < 0 на 24 из 24 снимков при здоровых kappa_S = 1.1403 и Re_lambda = 166.8) - форвард-база зависит от реализации; отношение отклика остаётся открытым (+0.825 [-2.02, +3.67]).',
    },
    method: {
      en: 'Six further forcing streams, pooled with the pinned four, a hierarchical t interval with 9 degrees of freedom and 240 snapshots.',
      ru: 'Ещё шесть потоков принуждения, объединённых с четырьмя закреплёнными; иерархический интервал t с 9 степенями свободы и 240 снимков.',
    },
    data: JSON.parse(p12Raw) as Record<string, unknown>,
  },
];

export function studyById(id: string): Study | undefined {
  return STUDIES.find((s) => s.id === id);
}

/** All protocol files shipped with the module. */
export const PROTOCOL_FILES = STUDIES.map((s) => ({ id: s.id, file: s.file, data: s.data }));
