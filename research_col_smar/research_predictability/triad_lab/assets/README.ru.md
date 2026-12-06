<div align="center">

# 🖼 assets/ — галерея README лаборатории

### **Все изображения вычислены кодом лаборатории: реальный seed, реальные конфигурации гейтов, никаких «художественных» данных**

[![фигур](https://img.shields.io/badge/графиков-11-0969DA?style=flat-square)](#figures)
[![анимаций](https://img.shields.io/badge/GIF-2-8957E5?style=flat-square)](#animations)
[![логотип](https://img.shields.io/badge/логотип-PNG+SVG-3FB950?style=flat-square)](#logo)

[⬅ README лаборатории](../README.md)

</div>

---

<a id="figures"></a>

## 📊 Графики (PNG)

| файл | что вычислено | какими модулями/гейтами подтверждено |
|---|---|---|
| [fig_master_formula.png](fig_master_formula.png) | семейство K(ea, eg, ψ) + слой Дженсена (1-й/2-й/3-й порядки против точного Гаусса–Эрмита и MC 4·10⁶) | `laws.k_unified`, `laws.k_quadrature`, `unified.jensen_bias_*` · гейты L01/L02/L08/L23 |
| [fig_cycle_w.png](fig_cycle_w.png) | цикл оборота W(φ) для пресета (0.37, 0.52, 0.80): ⟨W⟩ = K = 1.0799, σ = 0.440, точные max/min = 1.891/0.609, запас Поповициу 1.46 | `unified.cycle_moments`, `unified.cycle_range` · гейты L21/L22/L29 |
| [fig_pi_spectrum.png](fig_pi_spectrum.png) | Π(k) с argmax (8/27)k\* и max (4/9)k\*; горизонт t_h(k): замкнутая форма против численного интеграла | `unified.triad_to_barrier`, `unified.pi_horizon_chain`, `unified.horizon_numeric` · гейты L09/L24/L25 |
| [fig_ensemble_period.png](fig_ensemble_period.png) | Talagrand-ранги фазового ансамбля (2000×32, χ²/k = 0.87); восстановление периода P = 12.0 сут из шумного ряда + негативный контроль | `unified.phase_ensemble_talagrand`, `unified.period_scan` · гейты L27/L28 |
| [fig_stack.png](fig_stack.png) | κ-метрика плавности стопки (демо 0.0168 против контроль-скачка 14.44); профиль w₀/w_eff по высоте | `stack.VerticalStack.k_slope_max`, `chain.evaluate` · гейты L10/L19 |
| [fig_detector.png](fig_detector.png) | синтетический снимок → шум 2% пика (seed 20261205) → детекция: центр 0.09 яч., Γ-ошибка 4.1% | `detect.synthetic_snapshot`, `detect.detect_triad` · гейты L07/L17 |
| [fig_value.png](fig_value.png) | ценность V\*(α): зарегистрированная ось P7 (F11-D) + широкая ось с CRPS; α_need = 1.080 → −3.9% ценности | `unified.value_curve`, сцепка гейта L26 · гейты L26 |
| [fig_sessions.png](fig_sessions.png) | append-only журнал: 5 сессий, рост 16 → 35 гейтов | `sessions.jsonl` |
| [fig_empirical.png](fig_empirical.png) | **РЕАЛЬНОЕ** поле 500 гПа NCEP/NCAR R1 за 2025-01-25 + детекция (a = 3039 км, Γ_tot = 5.51e7 м²/с); реальная стопка 850/500/250 (кручение −2.010) | `empirical.select_real_triad`, `empirical.real_vorticity`, `empirical.real_vertical_stack` · гейты E01/E02 |
| [fig_empirical_breathing.png](fig_empirical_breathing.png) | **РЕАЛЬНЫЙ** трек жизни (9 дн): ряды a(t), Γ_tot(t); R²-скан → P\* = 7.0 сут, ea = 0.155, eg = 0.418, K = 1.067 | `empirical.track_lifespan`, `unified.period_scan`, `state.fit_breathing` · гейт E03 |
| [../tower.png](../tower.png) | выход `--demo`: 3D-стопка + профиль поправки по высоте | `viz.demo` |

<a id="animations"></a>

## 🎬 Анимации (GIF)

| файл | что показывает | как вычислено |
|---|---|---|
| [anim_tower.gif](anim_tower.gif) | 3D-стопка триад 850→500→250 гПа, 40 уровней, цвет = поправка K, обход камеры 360° | `_demo_stack()` + `chain.evaluate` + `Poly3DCollection` |
| [anim_kirchhoff.gif](anim_kirchhoff.gif) | RK4-динамика трёх вихрей с дыханием Γᵢ(t) (конфигурация гейта L06): сохранение сторон + фаза качки TRX-13 с заходом Γ_tot в минус (наблюдение L15) | `kirchhoff.integrate` (реальное интегрирование, dt = T/2400) |

<a id="logo"></a>

## 🧪 Логотип

| файл | описание |
|---|---|
| [logo.png](logo.png) | растровая версия (прозрачный фон): три вихря (два + , один −), орбиты дыхания с тремя амплитудами ea, стрелка вращения |
| [logo.svg](logo.svg) | векторная версия того же мотива |

---

## 🔁 Перегенерация

Все изображения воспроизводимы: полный `self-test` лаборатории даёт те же числа,
`--demo` перегенерирует `tower.png`. Галерея README генерируется скриптом
`make_assets.py` (входит в сборку документации): он вызывает модули лаборатории
напрямую и рисует только то, что вычислил. Если вы правите пресеты гейтов —
перегенерируйте галерею, чтобы картинки соответствовали новым значениям.

Правила: подписи осей и заголовки — русский (внутренние документы лаборатории
двуязычны); цветовые коды: 🔵/🟠 = знак циркуляции, viridis = поправка K,
красные пунктиры = полосы и негативные контроли.

<div align="center">

**11 графиков · 2 анимации · 1 логотип · 0 подставленных данных**

[⬅ README лаборатории](../README.md) · [📦 пакет](../triad_lab/README.md) · [🗂 sessions](../sessions/README.md)

</div>
