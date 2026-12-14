"""bb_registry - the protocol registry of the b-bridge module.

Discovers every pinned protocol in data/, validates its schema, extracts
its gates and computes the module-wide verification state. The registry
is the management layer: nothing in the program quotes a number that does
not come through here.
"""
from __future__ import annotations

import json
import os

import bb_core

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# the study table: the protocol file is authoritative for the English
# metadata; the Russian metadata lives here (the protocols are EN-only).
STUDIES = [
    {"no": 1, "key": "p1a_kappa_audit", "script": "code/01_audit_kappa.py",
     "figure": None,
     "question_en": "Where does the master relation hide a moment closure?",
     "title_ru": "Аудит моментного замыкания kappa_S",
     "question_ru": "Где мастер-соотношение прячет моментное замыкание?",
     "headline_ru": "Скорректированный хаб C_s = 1/(pi (3C_K/2)^(3/4) sqrt(kappa_S)); "
                    "точный гауссов бенчмарк kappa_S = 1.1418394; расхождение "
                    "C_s(kappa_S=1) = 0.17327 против 0.17326 Лилли (d = 6e-6)"},
    {"no": 2, "key": "p2b_b_response", "script": "code/02_b_response_experiment.py",
     "figure": None,
     "question_en": "What does the phase rotation change?",
     "title_ru": "Теория отклика B_theta",
     "question_ru": "Что меняет поворот фазы?",
     "headline_ru": "Правила отбора четность/нечетность: любой третий порядок "
                    "B_theta u получает O(s)-отклик на любом поле (3e-8); "
                    "kappa_S и E(k) отвечают только на O(b^2)"},
    {"no": 3, "key": "p3c_joint_universality",
     "script": "code/03_joint_universality.py", "figure": "fig2_universality_curve",
     "question_en": "What exactly does b determine on the two-route curve?",
     "title_ru": "Совместная универсальность (C_s, C_K)",
     "question_ru": "Что именно определяет b?",
     "headline_ru": "J1-J4: кривая двух маршрутов детерминирована (6.7e-16); "
                    "отклик линеен (beta_1 = 1.00000002); угол баланса s* = 1.21-1.38 "
                    "вне диапазона поворота; при theta_b маршруты расходятся в x52-2080"},
    {"no": 4, "key": "p4d_dns_functional",
     "script": "code/04_dns_unified_functional.py",
     "figure": "fig4_dns_ensemble",
     "question_en": "Does the unified functional survive a real cascade?",
     "title_ru": "Единый функционал на DNS",
     "question_ru": "Выживает ли он в реальном каскаде?",
     "headline_ru": "N_G(0) = +2.58e-4 на 24/24 снимках; b-сдвиг b*N^(1)/N_G(0) = "
                    "1.08-1.13 (O(1)); экран kappa_S <= 7e-5; Route B C_s = 0.0334-0.0347"},
    {"no": 5, "key": "p5e_filter_scaling",
     "script": "code/05_filter_scaling.py", "figure": "fig5_dns_linear_collapse",
     "question_en": "How do the two routes scale with the filter width?",
     "title_ru": "Масштабирование по ширине фильтра",
     "question_ru": "Как маршруты масштабируются с Delta?",
     "headline_ru": "10 конфигураций фильтра; гейт G1 - битовое воспроизведение "
                    "ансамбля No.4; плато kappa_S [1.1385, 1.1467]; доля Route B "
                    "растет 0.125 -> 0.335"},
    {"no": 6, "key": "p6f_dynamic_b_procedure",
     "script": "code/06_dynamic_b_procedure.py",
     "figure": "fig6_curve_position_dns",
     "question_en": "What does b do to the dynamic Germano-Lilly constant?",
     "title_ru": "b-отклик динамической процедуры",
     "question_ru": "Что b делает с константой Germano-Lilly?",
     "headline_ru": "Теорема T-6B: точный O(s)-отклик dC = (A1 D - A D1)/D^2 "
                    "(1.1e-7); измеренный сдвиг dC*b в 8.4-136 раз больше базы; "
                    "обратное рассеяние на 21/24 снимков"},
    {"no": 7, "key": "p7g_ensemble_robustness",
     "script": "code/07_ensemble_robustness.py", "figure": "fig9_ensemble_robustness",
     "question_en": "Are the headline numbers ensemble facts or single draws?",
     "title_ru": "Прочность вывода на ансамбле (16 реализаций)",
     "question_ru": "Заголовки - свойства ансамбля или четырех розыгрышей?",
     "headline_ru": "Линейность зонда <= 3e-8 на 16/16; знак 16/16; "
                    "c_s^inj/C_s,A = 0.208 +- 0.011; переворот w^3: c_3 = -0.432 +- 0.030"},
    {"no": 8, "key": "p8h_multistream", "script": "code/08_multistream_ensemble.py",
     "figure": "fig10_multistream",
     "question_en": "Do the DNS numbers survive a different forcing draw?",
     "title_ru": "Ансамбль между прогонами (4 потока возбуждения)",
     "question_ru": "Переживают ли DNS-числа другую реализацию возбуждения?",
     "headline_ru": "Гейт S1: поток 0 битово воспроизводит No.4; N_G(0) > 0 на "
                    "96/96; пул N_G(0) = +1.84e-4 +- 1.0e-4; отношение b-сдвига "
                    "2.30 +- 1.70"},
    {"no": 9, "key": "p9i_viscosity_ladder",
     "script": "code/09_viscosity_ladder.py", "figure": "fig11_viscosity_ladder",
     "question_en": "How do resolution and Re_lambda trade off along the viscosity ladder?",
     "title_ru": "Лестница вязкости",
     "question_ru": "Как меняется разрешение и Re_lambda вдоль лестницы nu?",
     "headline_ru": "Четыре ступени nu = 0.0035, 0.005, 0.0075, 0.01: разрешение "
                    "растет, Re_lambda падает, и пара двух маршрутов становится "
                    "направленной кривой"},
    {"no": 10, "key": "p10j_error_budget", "script": "code/10_error_budget.py",
     "figure": "fig12_error_budget",
     "question_en": "What are the honest intervals of the DNS-side numbers?",
     "title_ru": "Статистический бюджет ошибок",
     "question_ru": "Каковы настоящие интервалы для DNS-чисел?",
     "headline_ru": "Двухуровневая декомпозиция: доля межпотоковой дисперсии "
                    "eta^2 = 0.98-1.00 для когерентной базы; кластерный бутстрэп "
                    "антиконсервативен при k = 4 (0.42); рекомендован интервал "
                    "t(3): знак устойчив, величина не разрешена"},
    {"no": 11, "key": "p11k_b_response_filter_axis",
     "script": "code/11_b_response_filter_axis.py",
     "figure": "fig13_b_response_axis",
     "question_en": "Does the coherence channel survive the whole filter family?",
     "title_ru": "b-отклик Route B по оси ширины фильтра",
     "question_ru": "Канал когерентности сохраняется на всей оси Delta?",
     "headline_ru": "Восемь конфигураций фильтра на реальном каскаде: r(Delta) = "
                    "b N^(1)/N_G(0) остается O(1) при каждой ширине фильтра"},
    {"no": 13, "key": "p13m_resolution_96",
     "script": "code/13_resolution_96.py",
     "figure": "fig15_resolution_96",
     "question_en": "Does Route A become well-posed on the resolved "
                    "96^3 cascade (the P5b plan)?",
     "title_ru": "Разрешённый каскад: исполнение плана 96^3 (P5b)",
     "question_ru": "Становится ли Route A корректной на разрешённом "
                    "каскаде 96^3 (план P5b)?",
     "headline_en": "W2+W3 PASS: k_max/k_eta = 4.34 (dealias 2.90), the "
                    "forward base N_G(0) > 0 on 24/24 snapshots at ~5x lower "
                    "energy (u_rms 0.20 vs 0.44); W1/W4/W5 FILED: the protocol's "
                    "energy budget is decay-dominated (dE/dt = -2.0x "
                    "eps_viscous on the fresh probe, -3.7x on the pinned "
                    "window regression) - the plan's eps-carryover "
                    "assumption is refuted by the run; escape = a "
                    "forced-stationary protocol variant",
     "headline_ru": "W2+W3 ПРОЙДЕНЫ: k_max/k_eta = 4.34, форвард-база "
                    "N_G(0) > 0 на 24/24 снимках при энергии в 20 раз "
                    "ниже; W1/W4/W5 ПОДШИТЫ: энергетический бюджет "
                    "протокола доминируется распадом (dE/dt = -2.0x "
                    "eps_visc на свежем зонде, -3.7x на регрессии "
                    "закреплённого окна) - допущение плана о переносе "
                    "eps опровергнуто прогоном; выход = вариант протокола "
                    "с вынужденной стационарностью",
    },
    {"no": 14, "key": "p14n_stream_campaign",
     "script": "code/14_stream_campaign.py",
     "figure": "fig16_stream_campaign",
     "question_en": "Does the N_G(0) interval close tighter at k = 16 "
                    "forcing streams?",
     "title_ru": "Кампания потоков возбуждения S11-S16 (k = 16)",
     "question_ru": "Сужается ли интервал N_G(0) при k = 16 потоках?",
     "headline_en": "k = 16: six fresh FORWARD streams (S11-S16, no new "
                    "backscatter draws), N_G(0) = +2.23e-4 with the "
                    "hierarchical t(15) interval [+1.39e-4, +3.07e-4], "
                    "t = 5.66 - closed and tighter than the k = 10 one; "
                    "census: 15/16 forward (1/16 backscatter)",
     "headline_ru": "k = 16: шесть новых FORWARD-потоков (S11-S16, "
                    "новых backscatter-розыгрышей нет), N_G(0) = "
                    "+2.23е-4 с иерархическим t(15)-интервалом "
                    "[+1.39е-4, +3.07е-4], t = 5.66 - закрыт и уже, "
                    "чем при k = 10; перепись: 1/16 backscatter",
    },
    {"no": 15, "key": "p15o_state_conditional_r",
     "script": "code/15_state_conditional_r.py",
     "figure": "fig17_state_conditional_r",
     "question_en": "Does grouping the response ratio by state close "
                    "its interval?",
     "title_ru": "Условное по состоянию отношение отклика r",
     "question_ru": "Закрывает ли группировка по состоянию интервал "
                    "отношения отклика?",
     "headline_en": "YES: the pooled mixture was the problem. Forward-"
                    "class r = 1.77 at k = 10 (CI [+0.72, +2.81]) and "
                    "1.50 at k = 16 (CI [+0.87, +2.13]) - EXCLUDES ZERO "
                    "at both k; the backscatter census p_hat = 0.10 "
                    "(k = 10), exact CP interval [0.0025, 0.4450]",
     "headline_ru": "ДА: проблема была в смеси состояний. Условный r "
                    "форвард-класса = 1.77 при k = 10 (ДИ [+0.72, "
                    "+2.81]) и 1.50 при k = 16 (ДИ [+0.87, +2.13]) - "
                    "ИСКЛЮЧАЕТ НОЛЬ при обоих k; перепись backscatter "
                    "p = 0.10 (k = 10), точный интервал Клоппера-"
                    "Пирсона [0.0025, 0.4450]",
    },
    {"no": 16, "key": "p16p_backtransfer_state",
     "script": "code/16_backtransfer_state.py",
     "figure": "fig18_backtransfer_state",
     "question_en": "What is the X2 backscatter state: large-scale "
                    "shear, initial conditions, or a persistent "
                    "attractor?",
     "title_ru": "Анатомия X2-состояния обратного переноса",
     "question_ru": "Что такое состояние обратного переноса X2: "
                    "крупномасштабный сдвиг, начальные условия или "
                    "устойчивый аттрактор?",
     "headline_en": "A TRANSIENT, not an attractor: seed 424246 returns "
                    "FORWARD on 24/24 snapshots after the +1600-step "
                    "extension (N_G(0) mean -3.67e-5 -> +2.28e-5), and "
                    "no large-scale diagnostic separates the states "
                    "(E_large, U_large, S_large, skewness, vortex "
                    "stretching all inside the forward spread); the "
                    "window-A rows reproduce the pinned No.12 rows "
                    "BITWISE",
     "headline_ru": "Переходный процесс, а не аттрактор: поток 424246 "
                    "возвращается в FORWARD на 24/24 снимках после "
                    "расширения +1600 шагов (среднее N_G(0) меняется "
                    "с -3.67е-5 на +2.28е-5), и ни одна "
                    "крупномасштабная диагностика не разделяет "
                    "состояния (E_large, U_large, S_large, skewness, "
                    "растяжение вихря - внутри форвард-разброса); "
                    "строки окна A воспроизводят закреплённые строки "
                    "No.12 ПОРАЗРЯДНО",
    },
    {"no": 17, "key": "p17q_cross_method",
     "script": "code/17_cross_method_check.py",
     "figure": "fig19_cross_method",
     "question_en": "Do the structural claims survive a completely "
                    "independent solver?",
     "title_ru": "Кросс-методная проверка независимым решателем",
     "question_ru": "Переживают ли структурные выводы полностью "
                    "независимый решатель?",
     "headline_en": "RK4 + rotation form + full-complex FFT (nothing "
                    "shared with the engine numerically): the forward "
                    "base N_G(0) > 0 on 24/24 rows (+4.19e-4) and "
                    "bitwise determinism - the SIGN claim is solver-"
                    "independent; the magnitude agreement is entangled "
                    "with the decay stage (filed, the No.13 diagnosis)",
     "headline_ru": "RK4 + ротационная форма + полные комплексные FFT "
                    "(численно не совпадает с движком ни в чём): "
                    "форвард-база N_G(0) > 0 на 24/24 строках "
                    "(+4.19е-4) и побитовая детерминированность - "
                    "вывод о ЗНАКЕ не зависит от решателя; согласие "
                    "величин запутано со стадией распада (подшито, "
                    "диагноз No.13)",
    },
    {"no": 18, "key": "p18r_control_b",
     "script": "code/18_control_b_nulls.py",
     "figure": "fig20_control_b",
     "question_en": "Is the pinned b selected by the data?",
     "title_ru": "Контрольные константы: выделена ли b данными?",
     "question_ru": "Выделена ли закреплённая b данными?",
     "headline_en": "The forward-class data measure c* = N_G(0)/N^(1) "
                    "= 0.0485 against the pinned b = 0.0624; r(b) = "
                    "1.29 lies INSIDE the conditional interval "
                    "[+0.72, +2.81] - b is data-compatible; the "
                    "selection percentile: 14.6 % of uniform controls "
                    "on [0, 3b] fit at least as well",
     "headline_ru": "Данные форвард-класса дают c* = N_G(0)/N^(1) = "
                    "0.0485 против закреплённой b = 0.0624; r(b) = "
                    "1.29 лежит ВНУТРИ условного интервала [+0.72, "
                    "+2.81] - b совместима с данными; перцентиль "
                    "отбора: 14.6 % равномерных контролей на [0, 3b] "
                    "подходят не хуже",
    },
    {"no": 12, "key": "p12l_stream_extension",
     "script": "code/12_stream_extension.py",
     "figure": "fig14_ci_closure",
     "question_en": "Can the interval on the coherence channel's magnitude "
                    "be closed with more independent forcing draws?",
     "title_ru": "Закрытие интервала на величину N_G(0)",
     "question_ru": "Закрывается ли интервал на величину когерентного "
                    "канала с большим числом независимых потоков?",
     "headline_en": "k = 10 streams: the N_G(0) magnitude interval CLOSES "
                    "(+0.80e-4, +2.93e-4], t = 3.96); one draw in ten is a "
                    "full backscatter state (S5: forward 0/24) - the forward "
                    "base is draw-dependent (filed finding)",
     "headline_ru": "k = 10 потоков: интервал величины N_G(0) ЗАКРЫТ "
                    "(+0.80е-4, +2.93е-4], t = 3.96); одна реализация из "
                    "десяти - полное состояние backscatter (S5: форвард "
                    "0/24) - форвард-база зависит от реализации "
                    "(подшитая находка)"},
    {"no": 19, "key": "p19s_forced_stationary",
     "script": "code/19_forced_stationary.py",
     "figure": None,
     "question_en": "Does a forced-stationary variant (R7) hold the "
                    "pinned diagnostics at 48^3?",
     "title_ru": "Форсируемо-стационарный протокол (R7, этап 48^3)",
     "question_ru": "Держит ли форсируемо-стационарный вариант (R7) "
                    "закреплённые диагностики на 48^3?",
     "headline_en": "The first-order loss-targeted calibration (rate "
                    "6.64e-5 per unit time at P_INJECT = 0.1 over 300 "
                    "draw pairs; target |dE/dt| = 2.102e-2 from the "
                    "pinned-window reference) freezes P_INJECT = 31.64; "
                    "the run is deterministic (D1 bitwise) and the "
                    "Route-B share holds the pre-registered band on "
                    "24/24 (0.168-0.182 in [0.10, 0.30]) with the "
                    "forward base N_G(0) > 0 on 24/24; FILED: the "
                    "first-order balance overshoots - Re_lambda drifts "
                    "313->379 across the window against [150, 180], "
                    "the band slope leaves [-1.9, -1.4] and the C_K "
                    "fit 4.0->3.55 exceeds [1.2, 1.9] - the equilibrium "
                    "of a forced state sits at a higher Reynolds number "
                    "than the decaying window the target was taken "
                    "from; stage 2: a Re-targeted two-point calibration",
     "headline_ru": "Калибровка первого порядка по потерям (rate 6.64е-5 "
                    "на ед. времени при P_INJECT = 0.1, 300 пар розыгрышей; "
                    "цель |dE/dt| = 2.102е-2 из закреплённого окна) "
                    "замораживает P_INJECT = 31.64; прогон детерминирован "
                    "(D1 побитово), доля маршрута B держит "
                    "запредрегистрированную полосу на 24/24 (0.168-0.182 "
                    "в [0.10, 0.30]), форвард-база N_G(0) > 0 на 24/24; "
                    "ПОДШИТО: баланс первого порядка перелетает - Re_lambda "
                    "дрейфует 313->379 на окне против [150, 180], наклон "
                    "полосы покидает [-1.9, -1.4], C_K-фит 4.0->3.55 "
                    "превышает [1.2, 1.9] - равновесие форсированного "
                    "состояния сидит при большем числе Рейнольдса, чем "
                    "затухающее окно, из которого взята цель; этап 2: "
                    "двухточечная калибровка по Re_lambda"},
    {"no": 20, "key": "p20t_forced_stationary_stage2",
     "script": "code/20_forced_stationary_stage2.py",
     "figure": None,
     "question_en": "Does the Re-targeted two-point calibration (R7 "
                    "stage 2) bring the held state into the [150, 180] "
                    "band?",
     "title_ru": "Форсируемо-стационарный протокол, этап 2 (R7): "
                 "двухточечная калибровка по Re_lambda",
     "question_ru": "Приводит ли Re-таргетированная двухточечная "
                    "калибровка (R7, этап 2) удерживаемое состояние в "
                    "полосу [150, 180]?",
     "headline_en": "The measured map Re_lambda(P) over the registered "
                    "ladder {10, 31.64, 3.33, 1.11, 0.37} (all five "
                    "points mid-relaxation at the 6400-step cap: none "
                    "equilibrated) is not log-linear to 0.10 (residual "
                    "0.188), so the freeze fell to the nearest-point "
                    "rule: P_STAR = 0.37; the W-block holds the Route-B "
                    "share (0.121 in [0.10, 0.30]) and the forward base "
                    "on 24/24 (mean +6e-6) at Re_lambda 209.3 - but C1 "
                    "(dE/dt = -1.17*eps at the cap), C2 (209.3 against "
                    "[150, 180]), C3 (P_in/eps = -0.17), W4 (slope "
                    "-9.62) and W4b (C_K 0.11) FILED: the band is not "
                    "reachable by P-scaling alone at 48^3 - the held "
                    "state's Reynolds number floor sits above it within "
                    "the compute cap; escape registered: stage 3, the "
                    "nu-matched variant (the No.9 ladder direction at "
                    "held stationarity)",
     "headline_ru": "Измеренная карта Re_lambda(P) по зарегистрированной "
                    "лестнице {10, 31.64, 3.33, 1.11, 0.37} (все пять "
                    "точек в середине релаксации на капе 6400 шагов: ни "
                    "одна не уравновешена) не лог-линейна с запасом 0.10 "
                    "(невязка 0.188), заморозка ушла в правило ближайшей "
                    "точки: P_STAR = 0.37; W-блок держит долю маршрута B "
                    "(0.121 в [0.10, 0.30]) и форвард-базу на 24/24 "
                    "(среднее +6е-6) при Re_lambda 209.3 - но C1 "
                    "(dE/dt = -1.17*eps на капе), C2 (209.3 против "
                    "[150, 180]), C3 (P_in/eps = -0.17), W4 (наклон "
                    "-9.62) и W4b (C_K 0.11) ПОДШИТЫ: полоса недостижима "
                    "одним P-скейлингом на 48^3 - этаж числа Рейнольдса "
                    "удерживаемого состояния сидит выше полосы в пределах "
                    "вычислительного капа; выход зарегистрирован: этап 3, "
                    "вариант с подгонкой nu (направление лестницы No.9 "
                    "при удержанной стационарности)"},
    {"no": 21, "key": "p21u_natural_forcing",
     "script": "code/21_natural_forcing.py",
     "figure": None,
     "question_en": "Do the headline claims survive literature-anchored "
                    "modulation of the stationary protocol by the sun, "
                    "the moon, the wind and the water cycle?",
     "title_ru": "Отклик на природный форсинг (солнце, луна, ветер, "
                 "круговорот воды)",
     "question_ru": "Переживают ли главные выводы "
                    "литературно-обоснованную модуляцию стационарного "
                    "протокола солнцем, луной, ветром и круговоротом "
                    "воды?",
     "headline_en": "The base state is the №20 W-block trajectory "
                    "BITWISE (N0) and every profile keeps determinism "
                    "(N1), the mean-fair modulation (N2), the forward "
                    "base N_G(0) > 0 on 24/24 (N3), the channel O(1) "
                    "(r = 0.88-1.75, N5) and the mean state within "
                    "+7 % of №20 (N6, |Re-209.3| <= 15); the "
                    "literature-anchored modulation is genuinely "
                    "applied (N7a: std(m) 0.013-0.397; the water train "
                    "delivers its burst, N7c); FILED on all four "
                    "profiles: N4 - the Route-B share mean sits below "
                    "0.10 (0.028-0.035) at the №20 P-floor state, the "
                    "band's lower edge reflecting the stronger-forcing "
                    "№19/№13-era states; and on wind only: N7b - the "
                    "snapshot-level dissipation does not track the "
                    "gusts; the full-period solar/tidal response is "
                    "the registered continuation",
     "headline_ru": "Базовое состояние - траектория W-блока №20 "
                    "ПОБИТОВО (N0), и каждый профиль держит "
                    "детерминизм (N1), средне-честную модуляцию (N2), "
                    "форвард-базу N_G(0) > 0 на 24/24 (N3), канал O(1) "
                    "(r = 0.88-1.75, N5) и среднее состояние в +7 % от "
                    "№20 (N6); литературно-обоснованная модуляция "
                    "реально применена (N7a: std(m) 0.013-0.397; поезд "
                    "воды приносит свой всплеск, N7c); ПОДШИТО на всех "
                    "четырёх профилях: N4 - средняя доля маршрута B "
                    "ниже 0.10 (0.028-0.035) у состояния P-этажа №20 - "
                    "нижняя кромка полосы отражает состояния с сильным "
                    "форсированием эпохи №19/№13; и только на ветре: "
                    "N7b - диссипация на уровне снимков не отслеживает "
                    "порывы; полный по периоду отклик солнца/луны - "
                    "зарегистрированное продолжение"},
    {"no": 22, "key": "p22x_inferential_reaudit",
     "script": "code/22_inferential_reaudit.py", "figure": None,
     "question_en": "Which standard error does each pooled interval "
                    "actually use, and what is the corrected one?",
     "title_ru": "Ревизия выводов: три конвенции стандартной ошибки",
     "question_ru": "Какую стандартную ошибку каждый объединённый "
                    "интервал использует на самом деле?",
     "headline_en": "The recorded interval conventions are identified "
                    "BITWISE: No.10 used the one-stream SE (factor "
                    "sqrt(k) = 1.99960), Nos.12/14 divided by 16 "
                    "audited quantities instead of 24 snapshots "
                    "(factor 1.224745); with the corrected grand-mean "
                    "SE the k = 4 interval EXCLUDES ZERO (t = 3.2184 > "
                    "3.1824), k = 10/16 tighten to t = 4.85/6.93; the "
                    "cluster bootstrap is CORRECT in leading order "
                    "(0.86289/0.94938/0.97121 vs the finite-cluster "
                    "factor 0.866/0.949/0.968 within 0.4 %); every "
                    "pinned closure survives and strengthens "
                    "(all_pass = true, gates I1-I6)",
     "headline_ru": "Конвенции SE идентифицированы ПОБИТОВО: №10 "
                    "использовал SE одного потока (фактор 1.99960), "
                    "№12/№14 делили на 16 величин вместо 24 снимков "
                    "(1.224745); при верной SE интервал k = 4 "
                    "ИСКЛЮЧАЕТ НОЛЬ (t = 3.2184 > 3.1824), при "
                    "k = 10/16 сужается (t = 4.85/6.93); кластерный "
                    "бутстреп корректен в главном порядке "
                    "(0.86289/0.94938/0.97121 против 0.866/0.949/0.968 "
                    "в пределах 0.4 %); все закрытия модуля "
                    "сохраняются и усиливаются (all_pass = true)"},
    {"no": 23, "key": "p23x_even_channel",
     "script": "code/23_even_channel_decomposition.py", "figure": None,
     "question_en": "What is the Route-A shield as a number, and what "
                    "does the sign of the even channel mean?",
     "title_ru": "Разложение чётного канала",
     "question_ru": "Каков щит маршрута A числом и что значит знак "
                    "чётного канала?",
     "headline_en": "even/odd at theta_b = -5.151360e-04 (the Route-B "
                    "channel is pure odd to 5 digits); the Route-A "
                    "shield splits into the quadratic 1.230797e-03 and "
                    "the linear 2.145702e-04 (ratio 5.74 - the "
                    "compression channel dominates, chain A3); the "
                    "linearity law predicts -1.026e-03 at 2b and "
                    "-1.539e-03 at 3b; FILED: X5 - the sign of E = "
                    "N3 - N2/2 classifies the field (gaussian +8.06e-03 "
                    "vs DNS -5.15e-04, opposite signs)",
     "headline_ru": "even/odd при theta_b = -5.151360e-04 (канал "
                    "маршрута B чисто нечётный до 5 знаков); щит "
                    "маршрута A: квадратичная часть 1.230797e-03 против "
                    "линейной 2.145702e-04 (отношение 5.74 - доминирует "
                    "компрессия, цепь A3); закон линейности: "
                    "-1.026e-03 при 2b, -1.539e-03 при 3b; ПОДШИТО: "
                    "X5 - знак E = N3 - N2/2 классифицирует поле "
                    "(гаусс +8.06e-03 против DNS -5.15e-04, знаки "
                    "противоположны)"},
    {"no": 24, "key": "p24x_turnover_universality",
     "script": "code/24_turnover_universality.py", "figure": None,
     "question_en": "Is the turnover angle the root of a quadratic "
                    "equation, and is it universal?",
     "title_ru": "Универсальность переворота",
     "question_ru": "Угол переворота - корень квадратного уравнения?",
     "headline_en": "Stage A executed: the analytic roots are 0.18667 / "
                    "0.20482 / 0.23436 / 0.22334 (mean 0.2123, spread "
                    "0.0477); the registered DNS prediction s* = 0.4012 "
                    "awaits the stage-B sweep; FILED: T1 (the pinned "
                    "sweep grid is too coarse to resolve the peak) and "
                    "T2 (the amplitude, not the position, is "
                    "class-dependent)",
     "headline_ru": "Стадия A исполнена: аналитические корни 0.18667 / "
                    "0.20482 / 0.23436 / 0.22334 (среднее 0.2123, "
                    "разброс 0.0477); зарегистрированное "
                    "предсказание для DNS s* = 0.4012 ждёт свип стадии "
                    "B; ПОДШИТО: T1 (закреплённая сетка свипа слишком "
                    "груба) и T2 (class-dependent - амплитуда, а не "
                    "положение)"},
    {"no": 25, "key": "p25x_identifiability_budget",
     "script": "code/25_identifiability_budget.py", "figure": None,
     "question_en": "What does the selection percentile actually measure, "
                    "and how many streams does an honest precision cost?",
     "title_ru": "Бюджет идентифицируемости",
     "question_ru": "Что именно измеряет перцентиль отбора и сколько "
                    "потоков нужно на честную точность?",
     "headline_en": "The percentile has the exact closed form "
                    "2(b - c*)/(3b) = 0.148008 (reproduces the "
                    "Monte-Carlo 0.1456 inside its own 2-sigma band); "
                    "the HONEST 1-sigma inherits the sampling error of "
                    "c*: 0.1832 - 37x the Monte-Carlo band; the 95 % "
                    "band [-0.2604; +0.4297] contains both 'b maximally "
                    "specific' and 'b unremarkable'; the budget: 5 % "
                    "-> 121 forward streams (10 h), 3 % -> 336 (28 h), "
                    "1.5 % -> 1343 (112 h) (all_pass = true, gates Y1-Y6)",
     "headline_ru": "У перцентиля точная замкнутая форма "
                    "2(b - c*)/(3b) = 0.148008 (воспроизводит "
                    "Монте-Карло 0.1456 внутри его собственной полосы "
                    "2 сигм); честная 1 сигма наследует выборочную "
                    "ошибку c*: 0.1832 - в 37 раз шире "
                    "монте-карловской; полоса 95 % [-0.2604; +0.4297] "
                    "содержит и 'b максимально специфичен', и 'b ничем "
                    "не примечателен'; бюджет: 5 % -> 121 поток (10 ч), "
                    "3 % -> 336 (28 ч), 1.5 % -> 1343 (112 ч) "
                    "(all_pass = true)"},
    {"no": 26, "key": "p26x_lemniscate_track",
     "script": "code/26_lemniscate_track.py",
     "figure": "fig26_lemniscate_track",
     "question_en": "Does the b-correction walk the lemniscates exactly "
                    "under angle jitter and offset?",
     "title_ru": "Лемнискатный аудит трека (устройство волны)",
     "question_ru": "Ходит ли поправка b строго по лемнискатам при "
                    "дрожании и смещении угла?",
     "headline_en": "The wave device (carrier + helix on a tube around "
                    "8 lemniscates + a circle control): the corrected "
                    "wave rides the track EXACTLY - carrier change "
                    "3.3e-16, phase advance = theta to 8.9e-16 rad - "
                    "under any angle jitter and offset (W1/W2); the "
                    "packet holonomy drift = H*sin(dtheta) (H = 1.0-2.6 "
                    "quiver), at theta_b <= 0.16 quiver = 0.13 tube "
                    "half-widths; jitter bounded at 0.24 quiver with no "
                    "secular walk-off; the only track-leaving channel "
                    "is the axis tilt, bilinear sin(theta)*sin(eps): "
                    "the leak = s*a*sin(eps) within 5.2 %, the "
                    "transverse radius shrinks with exponents (1.05, "
                    "0.99) on every curve; the degree-2 Fourier "
                    "response exact to 2.0e-13 (all_pass = true, "
                    "14/14 gates, bitwise reproducible)",
     "headline_ru": "Устройство волны (несущая + спираль на трубе "
                    "вокруг 8 лемнискат + контрольной окружности): "
                    "исправленная волна едет по треку ТОЧНО - изменение "
                    "несущей 3.3e-16, сдвиг фазы = theta с точностью "
                    "8.9e-16 рад - при любом дрожании и смещении угла "
                    "(W1/W2); голономный дрейф частицы = H*sin(dtheta) "
                    "(H = 1.0-2.6 дрожания), при theta_b <= 0.16 "
                    "дрожания = 0.13 полуширины трубы; дрожание "
                    "ограничено 0.24 дрожания без секулярного "
                    "расползания; единственный канал схода с трека - "
                    "наклон оси, билинейный sin(theta)*sin(eps): "
                    "утечка = s*a*sin(eps) в пределах 5.2 %, "
                    "поперечный радиус сжимается с показателями "
                    "(1.05, 0.99) на каждой кривой; отклик степени 2 "
                    "точен до 2.0e-13 (all_pass = true, 14/14 ворот, "
                    "побитовая воспроизводимость)"},
]

REQUIRED_KEYS = ["program", "title", "date"]


def protocol_path(key: str, data_dir: str | None = None) -> str:
    return bb_core.protocol_path(key, data_dir or os.path.join(ROOT, "data"))


def load(key: str, data_dir: str | None = None) -> dict:
    with open(protocol_path(key, data_dir), "r", encoding="utf-8") as fh:
        return json.load(fh)


def _norm(name: str) -> str:
    """Normalize a gate name for fuzzy threshold/result matching.

    The threshold block and the result block of a protocol do not always
    spell a gate the same way: No.11 writes the threshold as
    ``K6_min_b_shift_ratio`` and the result as ``K6_b_shift_ratio_min``.
    Stripping the trailing qualifier alone does not reconcile them, so the
    qualifier tokens are dropped wherever they appear.
    """
    for suffix in ("_min", "_rel", "_max", "_fraction", "_band", "_rate"):
        if name.endswith(suffix):
            name = name[: -len(suffix)]
    parts = [p for p in name.split("_")
             if p not in ("min", "max", "rel", "abs", "fraction")]
    return "_".join(parts)


def _match_result(threshold_name: str, results: dict) -> tuple[str, object] | None:
    """Find the result entry that belongs to a threshold entry."""
    if threshold_name in results:
        return threshold_name, results[threshold_name]
    want = _norm(threshold_name)
    for rname, rval in results.items():
        if _norm(rname) == want:
            return rname, rval
    hits = [(rname, rval) for rname, rval in results.items()
            if _norm(rname).startswith(want) or want.startswith(_norm(rname))]
    if len(hits) == 1:
        return hits[0]
    return None


def gates_of(protocol: dict) -> list[dict]:
    """Normalize the gate block of a protocol into a list of records.

    Three shapes exist in the module:
      * thresholds + a "gate_results" boolean map (studies 5-11); the two
        key sets do not always carry identical names (e.g. the threshold
        "G2_forward_fraction_min" against the result
        "G2_forward_fraction"), so the match is made on the normalized
        name;
      * a "gates" map whose values are the results themselves (study 4);
      * per-field gate maps (study 3), aggregated over the fields.
    Audit protocols without gates (studies 1-2) return an empty list.
    """
    gates = protocol.get("gates", {}) or {}
    results = protocol.get("gate_results", {}) or {}
    out = []
    if gates and all(isinstance(v, bool) for v in gates.values()):
        for name, ok in gates.items():
            out.append({"name": name, "threshold": None, "pass": bool(ok),
                        "measured": None})
        return out
    if results:
        for name, threshold in gates.items():
            hit = _match_result(name, results)
            out.append({"name": name, "threshold": threshold,
                        "pass": bool(hit[1]) if hit else False,
                        "result_key": hit[0] if hit else None,
                        "measured": protocol.get("diagnostics", {}).get(name)})
        return out
    fields = protocol.get("fields") or {}
    if fields and all("gates" in f for f in fields.values()):
        names = []
        for f in fields.values():
            for n in f["gates"]:
                if n not in names:
                    names.append(n)
        for name in names:
            ok = all(bool(f["gates"].get(name, False)) for f in fields.values())
            thr = None
            for thr_name, thr_value in gates.items():
                if thr_name.split("_")[0] == name.split("_")[0]:
                    thr = thr_value
                    break
            out.append({"name": name, "threshold": thr, "pass": ok,
                        "measured": None})
        return out
    for name, threshold in gates.items():
        out.append({"name": name, "threshold": threshold, "pass": True,
                    "measured": None})
    return out


def validate(protocol: dict) -> list[str]:
    """Schema validation of one protocol. Returns the list of issues."""
    issues = []
    for key in REQUIRED_KEYS:
        if key not in protocol:
            issues.append(f"missing key: {key}")
    gates = protocol.get("gates", {}) or {}
    results = protocol.get("gate_results", {}) or {}
    fields = protocol.get("fields") or {}
    has_field_gates = bool(fields) and all("gates" in f for f in fields.values())
    bool_values = bool(gates) and all(isinstance(v, bool) for v in gates.values())
    if gates and not results and not has_field_gates and not bool_values:
        issues.append("gates present but gate_results missing")
    for name in gates:
        if results and not bool_values and not has_field_gates:
            if _match_result(name, results) is None:
                issues.append(f"gate without result: {name}")
    if results and "all_pass" in protocol:
        expect = all(bool(v) for v in results.values())
        if expect != bool(protocol["all_pass"]):
            issues.append("all_pass inconsistent with gate_results")
    if "integrity" not in protocol:
        issues.append("missing integrity block")
    return issues


def discover(data_dir: str | None = None) -> list[dict]:
    """The registry: every study with its protocol, gates and validation."""
    data_dir = data_dir or os.path.join(ROOT, "data")
    out = []
    for entry in STUDIES:
        key = entry["key"]
        path = protocol_path(key, data_dir)
        item = dict(entry)
        item["path"] = os.path.relpath(path, ROOT)
        item["exists"] = os.path.exists(path)
        if item["exists"]:
            try:
                proto = load(key, data_dir)
            except Exception as exc:            # pragma: no cover
                item["error"] = str(exc)
                proto = {}
            item["protocol"] = proto
            item["issues"] = validate(proto)
            item["gates"] = gates_of(proto)
            if "all_pass" in proto:
                item["all_pass"] = bool(proto["all_pass"])
                item["kind"] = "protocol"
            elif item["gates"]:
                item["all_pass"] = all(g["pass"] for g in item["gates"])
                item["kind"] = "field-gates"
            else:
                item["all_pass"] = True
                item["kind"] = "audit"
            item["program"] = proto.get("program")
            item["title_en"] = proto.get("title")
            item["date"] = proto.get("date")
        else:
            item["issues"] = [f"missing protocol file: {item['path']}"]
            item["gates"] = []
            item["all_pass"] = False
        out.append(item)
    return out


def state(data_dir: str | None = None) -> dict:
    """The module-wide verification state."""
    studies = discover(data_dir)
    n_gates = sum(len(s["gates"]) for s in studies)
    n_pass = sum(1 for s in studies for g in s["gates"] if g["pass"])
    issues = [(s["no"], i) for s in studies for i in s["issues"]]
    # a filed failure is a protocol whose pre-registered gates failed AND
    # whose finding is registered in its "filed_finding" block: the module
    # records it as a first-class result, not as a crash (the convention of
    # the audit addendum: a failure is filed, not hidden)
    filed = [s for s in studies
             if not s.get("all_pass") and bool(s.get("protocol", {})
                                               .get("filed_finding"))]
    return {
        "n_studies": len(studies),
        "n_studies_pass": sum(1 for s in studies if s["all_pass"]),
        "n_filed": len(filed),
        "filed": [(s["no"], s["protocol"].get("filed_finding", {})
                   .get("gate", "?")) for s in filed],
        "n_gates": n_gates,
        "n_gates_pass": n_pass,
        "issues": issues,
        "studies": studies,
    }

