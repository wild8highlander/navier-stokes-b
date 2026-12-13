/* Auto-generated from research_col_smar/research_b_bridge/web/data/bundle.json
   (engine/bb_export.py). Do not edit by hand — regenerate instead.
   Every number below is machine-checked by `bb claims` (125/125). */
export const BB = {
 "meta": {
  "module": "research_b_bridge",
  "title": "B-Bridge - the phase-coherence program",
  "subtitle": "b -> phase coherence -> transport statistics -> (C_K, C_s)",
  "generated_by": "engine/bb_export.py",
  "n_studies": 21,
  "n_gates": 149,
  "n_gates_pass": 125,
  "n_studies_pass": 15
 },
 "constants": {
  "b": 0.06238119412102824,
  "theta_b": 0.062421723636155446,
  "theta_b_deg": 3.5765013142837216,
  "kappa_s_gaussian": 1.1418394343377734,
  "C_K_prior": 1.5,
  "C_K_sreenivasan": 1.5,
  "C_s_lilly": 0.17326,
  "C_s_master_kappa1_sharp": 0.1732659558297058,
  "C_s_master_kappaG_sharp": 0.1621476727985864
 },
 "studies": [
  {
   "no": 1,
   "key": "p1a_kappa_audit",
   "title_en": "Audit of the Smagorinsky moment closure: the hidden kappa_S",
   "title_ru": "Аудит моментного замыкания kappa_S",
   "question_en": "Where does the master relation hide a moment closure?",
   "question_ru": "Где мастер-соотношение прячет моментное замыкание?",
   "date": "2026-12-10",
   "script": "code/01_audit_kappa.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "kappa_S (Gaussian, exact)",
     "value": 1.1418394343377734,
     "note": "closed form 2^(3/2) Gamma(4)/(Gamma(5/2) 5^(3/2))"
    },
    {
     "label": "C_s at kappa_S = 1 (sharp)",
     "value": 0.1732659558297058,
     "note": "the historic master relation"
    },
    {
     "label": "C_s at kappa_S = Gaussian",
     "value": 0.1621476727985864,
     "note": "corrected hub"
    }
   ]
  },
  {
   "no": 2,
   "key": "p2b_b_response",
   "title_en": "Response of the triad sector, kappa_S and the Germano numerator to the polarization rotation B_theta",
   "title_ru": "Теория отклика B_theta",
   "question_en": "What does the phase rotation change?",
   "question_ru": "Что меняет поворот фазы?",
   "date": "2026-12-10",
   "script": "code/02_b_response_experiment.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "T1 master expansion identity",
     "value": 3.6046834268105814e-16,
     "note": "the expansion is exact to machine precision"
    },
    {
     "label": "T2 divergence identity (L2)",
     "value": 1.3450118981265693e-15,
     "note": "div B_theta[u] = -sin(theta) omega"
    },
    {
     "label": "T4 mirror equivariance (O(3))",
     "value": 7.322013210708993e-16,
     "note": "the symmetry theorems hold exactly"
    }
   ]
  },
  {
   "no": 3,
   "key": "p3c_joint_universality",
   "title_en": "Joint universality of (C_s, C_K) under B_theta: the two-route curve, its b-response, the balance angle and the physical-angle verdict",
   "title_ru": "Совместная универсальность (C_s, C_K)",
   "question_en": "What exactly does b determine on the two-route curve?",
   "question_ru": "Что именно определяет b?",
   "date": "2026-12-10",
   "script": "code/03_joint_universality.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "J1 inversion residual",
     "value": 6.661338147750939e-16,
     "note": "the two-route curve is deterministic"
    },
    {
     "label": "beta_1 (coherent r0)",
     "value": 0.018892080537774813,
     "note": "the linear response of C_s^2"
    },
    {
     "label": "s* (balance angle, coherent r0)",
     "value": 1.3834576560283116,
     "note": "outside the rotation range (s <= 1)"
    }
   ]
  },
  {
   "no": 4,
   "key": "p4d_dns_functional",
   "title_en": "The unified coherent functional on P4 DNS fields: response coefficients, the b-shift of the Germano numerator and the position of the real cascade on the universality curve",
   "title_ru": "Единый функционал на DNS",
   "question_en": "Does the unified functional survive a real cascade?",
   "question_ru": "Выживает ли он в реальном каскаде?",
   "date": "2026-12-10",
   "script": "code/04_dns_unified_functional.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "N_G(0) (ensemble mean)",
     "value": 0.00025823481002956,
     "note": "the coherent base of the real cascade"
    },
    {
     "label": "kappa_S(4dx sharp)",
     "value": 1.1384951158326144,
     "note": "near-Gaussian"
    },
    {
     "label": "C_s Route B (mean)",
     "value": 0.03408715790623575,
     "note": "sqrt(N_G/(Delta^2 <|Sbar|^3>))"
    }
   ]
  },
  {
   "no": 5,
   "key": "p5e_filter_scaling",
   "title_en": "Filter-width scaling of the two routes on the real cascade: kappa_S(Delta), N_G(Delta) and the Route-A/B consistency gap per filter width",
   "title_ru": "Масштабирование по ширине фильтра",
   "question_en": "How do the two routes scale with the filter width?",
   "question_ru": "Как маршруты масштабируются с Delta?",
   "date": "2026-12-11",
   "script": "code/05_filter_scaling.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "kappa_S at Delta = 4dx (sharp)",
     "value": 1.1384951158326144,
     "note": "the plateau"
    },
    {
     "label": "N_G at Delta = 4dx (sharp)",
     "value": 0.00025823481002956,
     "note": "the coherent base"
    },
    {
     "label": "Route-B share at Delta = 4dx",
     "value": 0.20991486057404737,
     "note": "C_s^B / C_s^A"
    }
   ]
  },
  {
   "no": 6,
   "key": "p6f_dynamic_b_procedure",
   "title_en": "The b-response of the dynamic Germano-Lilly procedure: the exact O(s) insertion theorem and the measured b-shift of the dynamic constant on the P4 DNS ensemble",
   "title_ru": "b-отклик динамической процедуры",
   "question_en": "What does b do to the dynamic Germano-Lilly constant?",
   "question_ru": "Что b делает с константой Germano-Lilly?",
   "date": "2026-12-11",
   "script": "code/06_dynamic_b_procedure.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "C_dyn^2 (raw, unclamped)",
     "value": -5.822709269845122e-06,
     "note": "negative means backscatter"
    },
    {
     "label": "backscatter fraction",
     "value": 0.875,
     "note": "reported unclamped"
    },
    {
     "label": "T-6A residual",
     "value": 6.939424146423789e-09,
     "note": "numerator linearity at 2Delta"
    }
   ]
  },
  {
   "no": 7,
   "key": "p7g_ensemble_robustness",
   "title_en": "Ensemble robustness of the coherence response: 16 realizations, the distribution of the manufactured constant, the w3-turnover coefficient and the even-channel spread",
   "title_ru": "Прочность вывода на ансамбле (16 реализаций)",
   "question_en": "Are the headline numbers ensemble facts or single draws?",
   "question_ru": "Заголовки - свойства ансамбля или четырех розыгрышей?",
   "date": "2026-12-11",
   "script": "code/07_ensemble_robustness.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "c_s^inj / C_s,A",
     "value": {
      "gauss": {
       "mean": 0.21392861110362624,
       "std": 0.005770896136290943,
       "median": 0.21344885316518508,
       "min": 0.20607909832348545,
       "max": 0.22590051567304417,
       "n": 8,
       "values": [
        0.22590051567304417,
        0.21033386735294762,
        0.2168218436435187,
        0.20849722676285964,
        0.21689863074278412,
        0.20607909832348545,
        0.21260911428137055,
        0.21428859204899958
       ]
      },
      "coherent": {
       "mean": 0.20209138379195626,
       "std": 0.012559917301734407,
       "median": 0.20381990786061766,
       "min": 0.18240249173427667,
       "max": 0.22245948611029345,
       "n": 8,
       "values": [
        0.18583710297090536,
        0.204499432802764,
        0.18240249173427667,
        0.2088443858776263,
        0.22245948611029345,
        0.2031403829184713,
        0.21278652821872535,
        0.19676125970258757
       ]
      },
      "pooled": {
       "mean": 0.20800999744779125,
       "std": 0.011426170400802226,
       "median": 0.20958912661528695,
       "min": 0.18240249173427667,
       "max": 0.22590051567304417,
       "n": 16
      }
     },
     "note": "the manufactured constant, ensemble value"
    },
    {
     "label": "c_3 (w^3 turnover)",
     "value": {
      "gauss": {
       "mean": -0.4218568669645232,
       "std": 0.033405801546538605,
       "median": -0.4207235434311057,
       "min": -0.4671162143342308,
       "max": -0.35449480626791174,
       "n": 8,
       "values": [
        -0.40151352688570996,
        -0.35449480626791174,
        -0.4283455330528295,
        -0.41310155380938185,
        -0.44227558575600007,
        -0.4574227843224094,
        -0.4105849312877121,
        -0.4671162143342308
       ]
      },
      "coherent": {
       "mean": -0.4419619955063855,
       "std": 0.023016054353972505,
       "median": -0.4512623311323408,
       "min": -0.4759474757225766,
       "max": -0.40927029867691833,
       "n": 8,
       "values": [
        -0.4214762020430782,
        -0.4585556539387016,
        -0.411426850334027,
        -0.40927029867691833,
        -0.4501348720436596,
        -0.4759474757225766,
        -0.45238979022102205,
        -0.4564948210711002
       ]
      },
      "pooled": {
       "mean": -0.43190943123545433,
       "std": 0.03039567758608237,
       "median": -0.43531055940441477,
       "min": -0.4759474757225766,
       "max": -0.35449480626791174,
       "n": 16
      }
     },
     "note": "the No.3 universality candidate"
    },
    {
     "label": "even-channel median",
     "value": {
      "gauss": {
       "mean": 0.7746497354534791,
       "std": 0.7297223255198272,
       "median": 0.6624171649095818,
       "min": 0.0986192421833602,
       "max": 2.5897309630800254,
       "n": 8,
       "values": [
        0.7190131691678169,
        0.14745107056001006,
        0.8241023977939818,
        0.4934467110234753,
        0.7135722667472797,
        2.5897309630800254,
        0.6112620630718838,
        0.0986192421833602
       ]
      },
      "coherent": {
       "mean": 0.53428947057008,
       "std": 0.0968365442996642,
       "median": 0.5615832635838324,
       "min": 0.29433124545377665,
       "max": 0.608558077442135,
       "n": 8,
       "values": [
        0.527968136928693,
        0.608558077442135,
        0.5977178142428585,
        0.5239517822055713,
        0.29433124545377665,
        0.5941729319303909,
        0.5289935952372739,
        0.5986221811199415
       ]
      },
      "pooled": {
       "mean": 0.6544696030117796,
       "std": 0.534209002704641,
       "median": 0.5959453730866247,
       "min": 0.0986192421833602,
       "max": 2.5897309630800254,
       "n": 16
      }
     },
     "note": "the documented spread of the even channel"
    }
   ]
  },
  {
   "no": 8,
   "key": "p8h_multistream",
   "title_en": "The between-run ensemble of the P4 protocol: the forcing-stream axis, population statistics of the forward base and the b-shift",
   "title_ru": "Ансамбль между прогонами (4 потока возбуждения)",
   "question_en": "Do the DNS numbers survive a different forcing draw?",
   "question_ru": "Переживают ли DNS-числа другую реализацию возбуждения?",
   "date": "2026-12-11",
   "script": "code/08_multistream_ensemble.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "N_G(0) pooled",
     "value": 0.0001840656697244909,
     "note": "96 snapshots, 4 streams"
    },
    {
     "label": "N_G(0) spread",
     "value": 9.984375453535261e-05,
     "note": "the forcing stream is a first-order input"
    },
    {
     "label": "b-shift ratio pooled",
     "value": 2.2995401406960116,
     "note": "b N^(1)/N_G(0)"
    }
   ]
  },
  {
   "no": 9,
   "key": "p9i_viscosity_ladder",
   "title_en": "The viscosity ladder of the P4 protocol: the resolution / Reynolds-number trade-off and the Route-A/B pair as a function of the resolution",
   "title_ru": "Лестница вязкости",
   "question_en": "How do resolution and Re_lambda trade off along the viscosity ladder?",
   "question_ru": "Как меняется разрешение и Re_lambda вдоль лестницы nu?",
   "date": "2026-12-11",
   "script": "code/09_viscosity_ladder.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "nu = None: k_max/k_eta",
     "value": null,
     "note": "Re_lambda None"
    },
    {
     "label": "nu = None: k_max/k_eta",
     "value": null,
     "note": "Re_lambda None"
    },
    {
     "label": "nu = None: k_max/k_eta",
     "value": null,
     "note": "Re_lambda None"
    }
   ]
  },
  {
   "no": 10,
   "key": "p10j_error_budget",
   "title_en": "The statistical error budget of the b-bridge: the two-level bootstrap and ANOVA decomposition of the DNS-side headline numbers, the anti-conservativeness of the cluster bootstrap at k = 4 and the propagated uncertainty on (C_s, C_K)",
   "title_ru": "Статистический бюджет ошибок",
   "question_en": "What are the honest intervals of the DNS-side numbers?",
   "question_ru": "Каковы настоящие интервалы для DNS-чисел?",
   "date": "2026-12-11",
   "script": "code/10_error_budget.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "N_G(0) 95% interval",
     "value": [
      -0.00017988358764478915,
      0.000548014927093771
     ],
     "note": "two-stage t(3): includes zero"
    },
    {
     "label": "b-shift ratio 95% interval",
     "value": [
      -3.9049826779953856,
      8.504062959387408
     ],
     "note": "the magnitude is not resolved"
    },
    {
     "label": "eta^2 (between-stream share), N_G(0)",
     "value": 0.9838316297427334,
     "note": "the forcing stream dominates"
    }
   ]
  },
  {
   "no": 11,
   "key": "p11k_b_response_filter_axis",
   "title_en": "The b-response of Route B along the filter-width axis: the coherence channel r(Delta) = b*N^(1)/N_G(0) measured on the real cascade over eight test-filter configurations",
   "title_ru": "b-отклик Route B по оси ширины фильтра",
   "question_en": "Does the coherence channel survive the whole filter family?",
   "question_ru": "Канал когерентности сохраняется на всей оси Delta?",
   "date": "2026-12-11",
   "script": "code/11_b_response_filter_axis.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "r(Delta) sharp D=1",
     "value": 24.091415493713157,
     "note": "b N^(1)/N_G(0)"
    },
    {
     "label": "r(Delta) sharp D=2",
     "value": 1.925493852304557,
     "note": "b N^(1)/N_G(0)"
    },
    {
     "label": "r(Delta) sharp D=3",
     "value": 1.874359118094354,
     "note": "b N^(1)/N_G(0)"
    }
   ]
  },
  {
   "no": 13,
   "key": "p13m_resolution_96",
   "title_en": "Research No. 13 - the resolved cascade: the 96^3 execution of the P5b plan (W1-W5)",
   "title_ru": "Разрешённый каскад: исполнение плана 96^3 (P5b)",
   "question_en": "Does Route A become well-posed on the resolved 96^3 cascade (the P5b plan)?",
   "question_ru": "Становится ли Route A корректной на разрешённом каскаде 96^3 (план P5b)?",
   "date": "2026-12-11",
   "script": "code/13_resolution_96.py",
   "all_pass": false,
   "highlights": [
    {
     "label": "k_max/k_eta (Nyquist)",
     "value": 4.344138781289808,
     "note": "the resolution corner is reached (W2)"
    },
    {
     "label": "k_max/k_eta (dealias)",
     "value": 2.896092520859872,
     "note": "the 2/3-limited resolution"
    },
    {
     "label": "N_G(0) forward fraction",
     "value": 1.0,
     "note": "the forward base survives 24/24 at lower energy (W3)"
    }
   ]
  },
  {
   "no": 14,
   "key": "p14n_stream_campaign",
   "title_en": "Research No. 14 - the forcing-stream campaign S11-S16: the N_G(0) interval at k = 16",
   "title_ru": "Кампания потоков возбуждения S11-S16 (k = 16)",
   "question_en": "Does the N_G(0) interval close tighter at k = 16 forcing streams?",
   "question_ru": "Сужается ли интервал N_G(0) при k = 16 потоках?",
   "date": "2026-12-11",
   "script": "code/14_stream_campaign.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "N_G(0) pooled (k = 16)",
     "value": 0.0002233469085821386,
     "note": "six fresh forward streams S11-S16"
    },
    {
     "label": "hierarchical lo",
     "value": 0.0001392087132624433,
     "note": "the closed interval"
    },
    {
     "label": "hierarchical hi",
     "value": 0.0003074851039018339,
     "note": "t = 5.66 at df = 15"
    }
   ]
  },
  {
   "no": 15,
   "key": "p15o_state_conditional_r",
   "title_en": "Research No. 15 - the state-conditional response ratio and the backscatter census",
   "title_ru": "Условное по состоянию отношение отклика r",
   "question_en": "Does grouping the response ratio by state close its interval?",
   "question_ru": "Закрывает ли группировка по состоянию интервал отношения отклика?",
   "date": "2026-12-11",
   "script": "code/15_state_conditional_r.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "forward-class r (k = 10)",
     "value": 1.7661643942105942,
     "note": "the state-conditional grouping"
    },
    {
     "label": "forward-class r (k = 16)",
     "value": 1.5025834915218783,
     "note": "the campaign pair"
    },
    {
     "label": "c* = N_G(0)/N^(1)",
     "value": 0.04853182843549414,
     "note": "the b-free data-selected constant"
    }
   ]
  },
  {
   "no": 16,
   "key": "p16p_backtransfer_state",
   "title_en": "Research No. 16 - the anatomy of the X2 backscatter state: windows, extension, state diagnostics",
   "title_ru": "Анатомия X2-состояния обратного переноса",
   "question_en": "What is the X2 backscatter state: large-scale shear, initial conditions, or a persistent attractor?",
   "question_ru": "Что такое состояние обратного переноса X2: крупномасштабный сдвиг, начальные условия или устойчивый аттрактор?",
   "date": "2026-12-11",
   "script": "code/16_backtransfer_state.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "S5 forward fraction, window A",
     "value": 0.0,
     "note": "the filed X2 state"
    },
    {
     "label": "S5 forward fraction, window B",
     "value": 1.0,
     "note": "after +1600 steps: the state returns forward"
    },
    {
     "label": "S5 NG0 mean, window A",
     "value": -3.666610208838129e-05,
     "note": "the backscatter sign"
    }
   ]
  },
  {
   "no": 17,
   "key": "p17q_cross_method",
   "title_en": "Research No. 17 - the cross-method check: an independent RK4/rotation-form spectral solver on the pinned protocol",
   "title_ru": "Кросс-методная проверка независимым решателем",
   "question_en": "Do the structural claims survive a completely independent solver?",
   "question_ru": "Переживают ли структурные выводы полностью независимый решатель?",
   "date": "2026-12-11",
   "script": "code/17_cross_method_check.py",
   "all_pass": false,
   "highlights": [
    {
     "label": "cross-method forward fraction",
     "value": 1.0,
     "note": "the sign claim survives an independent solver"
    },
    {
     "label": "cross-method N_G(0)",
     "value": 0.0004193164352854213,
     "note": "RK4 + rotation form + full-complex FFT"
    },
    {
     "label": "cross-method kappa_S",
     "value": 1.1651708425583662,
     "note": "vs the engine 1.1418 (the filed magnitude note)"
    }
   ]
  },
  {
   "no": 18,
   "key": "p18r_control_b",
   "title_en": "Research No. 18 - the control-constant study: is the pinned b selected by the data?",
   "title_ru": "Контрольные константы: выделена ли b данными?",
   "question_en": "Is the pinned b selected by the data?",
   "question_ru": "Выделена ли закреплённая b данными?",
   "date": "2026-12-11",
   "script": "code/18_control_b_nulls.py",
   "all_pass": true,
   "highlights": [
    {
     "label": "r(b) = b/c*",
     "value": 1.2853666579643073,
     "note": "inside the conditional interval"
    },
    {
     "label": "selection percentile",
     "value": 0.1456,
     "note": "uniform controls on [0, 3b] fitting at least as well"
    },
    {
     "label": "c* / b",
     "value": 0.04853182843549414,
     "note": "the data-implied constant"
    }
   ]
  },
  {
   "no": 12,
   "key": "p12l_stream_extension",
   "title_en": "Research No. 12 - closing the interval on N_G(0): the forcing-stream extension S5-S10 (k = 10)",
   "title_ru": "Закрытие интервала на величину N_G(0)",
   "question_en": "Can the interval on the coherence channel's magnitude be closed with more independent forcing draws?",
   "question_ru": "Закрывается ли интервал на величину когерентного канала с большим числом независимых потоков?",
   "date": "2026-12-11",
   "script": "code/12_stream_extension.py",
   "all_pass": false,
   "highlights": []
  },
  {
   "no": 19,
   "key": "p19s_forced_stationary",
   "title_en": "The forced-stationary protocol variant (ROADMAP R7, stage 1: 48^3) - the injection raised to balance the measured loss; a NEW pre-registered protocol, the pinned P4 machinery untouched",
   "title_ru": "Форсируемо-стационарный протокол (R7, этап 48^3)",
   "question_en": "Does a forced-stationary variant (R7) hold the pinned diagnostics at 48^3?",
   "question_ru": "Держит ли форсируемо-стационарный вариант (R7) закреплённые диагностики на 48^3?",
   "date": "2026-12-12",
   "script": "code/19_forced_stationary.py",
   "all_pass": false,
   "highlights": []
  },
  {
   "no": 20,
   "key": "p20t_forced_stationary_stage2",
   "title_en": "The forced-stationary protocol variant, stage 2 (ROADMAP R7) - the Re-targeted two-point calibration on the achieved state and the W-block re-run at the frozen P_STAR; a NEW pre-registered protocol",
   "title_ru": "Форсируемо-стационарный протокол, этап 2 (R7): двухточечная калибровка по Re_lambda",
   "question_en": "Does the Re-targeted two-point calibration (R7 stage 2) bring the held state into the [150, 180] band?",
   "question_ru": "Приводит ли Re-таргетированная двухточечная калибровка (R7, этап 2) удерживаемое состояние в полосу [150, 180]?",
   "date": "2026-12-12",
   "script": "code/20_forced_stationary_stage2.py",
   "all_pass": false,
   "highlights": []
  },
  {
   "no": 21,
   "key": "p21u_natural_forcing",
   "title_en": "The natural-forcing response study: literature-anchored modulation of the forced-stationary protocol by the sun, the moon, the wind and the water cycle; the headline claims measured under realistic non-stationarity",
   "title_ru": "Отклик на природный форсинг (солнце, луна, ветер, круговорот воды)",
   "question_en": "Do the headline claims survive literature-anchored modulation of the stationary protocol by the sun, the moon, the wind and the water cycle?",
   "question_ru": "Переживают ли главные выводы литературно-обоснованную модуляцию стационарного протокола солнцем, луной, ветром и круговоротом воды?",
   "date": "2026-12-12",
   "script": "code/21_natural_forcing.py",
   "all_pass": false,
   "highlights": []
  }
 ],
 "claims": {
  "n_claims": 125,
  "n_ok": 125,
  "n_drift": 0,
  "n_missing": 0,
  "top": [
   {
    "id": "n1_cs_kappa1",
    "label": "No.1 C_s(kappa_S=1), sharp",
    "expected": 0.17327,
    "actual": 0.1732659558297058,
    "status": "OK"
   },
   {
    "id": "n1_lilly",
    "label": "No.1 Lilly 1966/67 reference",
    "expected": 0.17326,
    "actual": 0.17326,
    "status": "OK"
   },
   {
    "id": "n1_lilly_gap",
    "label": "No.1 |C_s - Lilly|",
    "expected": 6e-06,
    "actual": 5.955829705805993e-06,
    "status": "OK"
   },
   {
    "id": "n1_kappa_gaussian",
    "label": "No.1 kappa_S Gaussian (exact)",
    "expected": 1.1418394,
    "actual": 1.1418394343377734,
    "status": "OK"
   },
   {
    "id": "n2_t1",
    "label": "No.2 T1 master expansion identity",
    "expected": 3.6e-16,
    "actual": 3.6046834268105814e-16,
    "status": "OK"
   },
   {
    "id": "n2_t2",
    "label": "No.2 T2 div identity (L2)",
    "expected": 1.4e-15,
    "actual": 1.3450118981265693e-15,
    "status": "OK"
   },
   {
    "id": "n2_t4",
    "label": "No.2 T4 mirror equivariance (O(3))",
    "expected": 8.2e-16,
    "actual": 7.322013210708993e-16,
    "status": "OK"
   },
   {
    "id": "n2_ng_probe",
    "label": "No.2 linear response of N_G",
    "expected": 4.3e-10,
    "actual": 4.29975002434399e-10,
    "status": "OK"
   },
   {
    "id": "n3_j1",
    "label": "No.3 J1 two-route determinism",
    "expected": 6.7e-16,
    "actual": 6.661338147750939e-16,
    "status": "OK"
   },
   {
    "id": "n3_beta1",
    "label": "No.3 J2 beta_1 fit/pred",
    "expected": 1.00000002,
    "actual": 1.0000000242504004,
    "status": "OK"
   },
   {
    "id": "n3_sstar",
    "label": "No.3 J3 balance angle s* (coherent r0)",
    "expected": 1.38,
    "actual": 1.3834576560283116,
    "status": "OK"
   },
   {
    "id": "n3_cs_inj",
    "label": "No.3 J4 injected C_s (Route B)",
    "expected": 0.0338,
    "actual": 0.033814000190635594,
    "status": "OK"
   }
  ]
 },
 "glossary": [
  {
   "term": "b",
   "text": "the geometric constant of the parent program `b = 1/(4π + 2√3) = 0.0623811941…` — the single numeric input of the whole module. Re-asserted by `make_figures.py` against all six pinned protocols at startup. (Introduced: root README §2; used everywhere.)"
  },
  {
   "term": "θ_b",
   "text": "the physical rotation angle `θ_b = arcsin(b) = 0.0624217236 rad ≈ 3.577°`; `sin θ_b = b` by construction; `1 − cos θ_b = 1.9476·10⁻³ ≈ b²/2` is the size of the even (compressive) channel at the physical angle."
  },
  {
   "term": "B_θ",
   "text": "the polarization rotation `B_θ[u](x) = u∥ + cos θ·u⊥ + sin θ·(ω̂×u⊥)` — a pointwise rotation of the velocity by the angle θ about the **local vorticity axis** `ω̂ = ω/|ω|` (ε-regularized: `ω̂ = ω/√(|ω|² + (10⁻¹²·rms|ω|)²)`, odd and O(3)-equivariant, so it does"
  },
  {
   "term": "s",
   "text": "the sweep variable `s = sin θ`; the response calculus is a Taylor expansion in s at s = 0; odd/even selection rules (T3) govern which statistics respond at O(s) and which at O(s²)."
  },
  {
   "term": "Route A",
   "text": "Lilly flux matching (amplitude statistics) `C_s² = 1/(π²·(3C_K/2)^{3/2}·κ_S(Δ))` — the corrected master relation. Lives on ⟨|S̄|³⟩ (the *absolute* third moment of the filtered strain). Responds to B_θ only at O(b²) (shielded). (No. 1 §4; measured No. 5.)"
  },
  {
   "term": "Route B",
   "text": "Germano a priori (signed third-order correlation) `C_s² = N_G/(Δ²⟨|S̄|³⟩)` with the Leonard numerator `N_G = −⟨L_ij S̄_ij⟩`, `L_ij = wide(u_i u_j) − ū_i ū_j`. Vanishes identically on random-phase fields; responds to B_θ at O(b) on any field (the coherence chan"
  },
  {
   "term": "κ_S",
   "text": "strain-amplitude intermittency `κ_S(Δ) = ⟨|S̄|³⟩/⟨|S̄|²⟩^{3/2} ≥ 1` (Lyapunov). Convention-free (the √2 of `|S̄| = √(2S:S)` cancels). Exact Gaussian benchmark: `2^{3/2}Γ(4)/(Γ(5/2)5^{3/2}) = 1.1418394` (No. 1 §4 — the filtered strain has exactly 5 degrees of f"
  },
  {
   "term": "N_G",
   "text": "the Germano numerator `−⟨L_ij S̄_ij⟩`, a signed third-order correlation; the carrier of the dynamical phase coherence. On the DNS ensemble at Δ = 4 dx: `+2.58·10⁻⁴`, positive on 24/24 snapshots (No. 4 §1.2). Response coefficient `N⁽¹⁾ = −⟨𝓛[u,w]:S̄ + L:S̄^w⟩` "
  },
  {
   "term": "M3",
   "text": "the one-point triad density `⟨(∂_j u_i)(∂_j u_l) u_l⟩` — the 4/5-law carrier at zero separation; response coefficient `M3⁽¹⁾` (No. 2 §3.3)."
  },
  {
   "term": "c_s^{inj}",
   "text": "the manufactured constant `√(b·N⁽¹⁾/(Δ²⟨|S̄|³⟩))` — the a-priori constant B_θ manufactures from a field with zero Germano correlation. Ensemble value on the synthetic protocol class: `0.208 ± 0.011` of Route A, 16/16 realizations in the pre-registered band [0."
  }
 ]
};
