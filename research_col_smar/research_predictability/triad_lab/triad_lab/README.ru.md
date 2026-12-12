<div align="center">

# 📦 Пакет `triad_lab/` — 14 модулей единой лаборатории

### **Ядро физики · конвейер данных · единая теория · дисциплина гейтов**

`__init__.py` экспортирует все модули сразу: `from triad_lab import laws, state, detect, kirchhoff, chain, stack, ml, bridges, gates, sessions` · версия `1.0.0-unified`

[![модулей](https://img.shields.io/badge/модулей-14-8957E5?style=flat-square)](#-карта-модулей)
[![законов](https://img.shields.io/badge/замкнутые_формы-34-3FB950?style=flat-square)](#laws)
[![зависимостей](https://img.shields.io/badge/зависимости_numpy+stdlib-3776AB?style=flat-square)](#-инварианты-пакета)

[⬅ назад в README лаборатории](../README.md)

</div>

---

<a id="map"></a>

## 🗺 Карта модулей

```mermaid
flowchart LR
    subgraph phys["физическое ядро"]
        LAWS["laws.py"]
        STATE["state.py"]
        CHAIN["chain.py"]
        KIRC["kirchhoff.py"]
        UNI["unified.py"]
    end
    subgraph data["конвейер данных"]
        DET["detect.py"]
        STACK["stack.py"]
        EMPIR["empirical.py"]
        ML["ml.py"]
    end
    subgraph disc["дисциплина и вывод"]
        GATES["gates.py"]
        BRIDGES["bridges.py"]
        SES["sessions.py"]
        VIZ["viz.py"]
    end
    DET -->|"Snapshot → TriadState"| STATE
    STATE --> CHAIN
    LAWS --> CHAIN & UNI
    KIRC --> CHAIN
    CHAIN --> STACK & ML & UNI
    DET --> EMPIR & STACK
    UNI & EMPIR & ML & STACK & BRIDGES & LAWS & STATE & DET & KIRC --> GATES
    GATES --> SES
    DET & STACK --> VIZ
```

| модуль | роль | размер | главный экспорт |
|---|---|---|---|
| [laws.py](#laws) | замкнутые формы всех законов | 7.3 КБ | `k_unified`, `lagrange_omega`, `pi_spectrum` |
| [state.py](#state) | объекты состояния | 4.3 КБ | `TriadState`, `Breathing`, `fit_breathing` |
| [chain.py](#chain) | мастер-цепочка «снимок → оборот» | 3.8 КБ | `evaluate`, `omega_eff_range` |
| [detect.py](#detect) | снимок поля → триада | 5.2 КБ | `detect_triad`, `synthetic_snapshot` |
| [kirchhoff.py](#kirchhoff) | динамика RK4 | 2.0 КБ | `integrate`, `equilateral` |
| [stack.py](#stack) | стопка уровней | 6.5 КБ | `VerticalStack`, `k_slope_max` |
| [ml.py](#ml) | ML-остаток | 3.9 КБ | `ResidualRidge`, `ClassifierSlot` |
| [unified.py](#unified) | единая теория U1–U10 | 22.1 КБ | `cycle_moments`, `triad_to_barrier` |
| [empirical.py](#empirical) | реальный слой | 34.2 КБ | `select_real_triad`, `real_ensemble_stats` |
| [bridges.py](#bridges) | мосты к архивам | 5.6 КБ | `polyvortex_crosscheck`, `p7_hook` |
| [gates.py](#gates) | 35 гейтов + BANDS | 52.2 КБ | `run_all`, `BANDS` |
| [sessions.py](#sessions) | журнал сессий | 11.3 КБ | `record`, `save`, `diff` |
| [viz.py](#viz) | демонстрация | 4.5 КБ | `demo` |
| `__init__.py` | точка сборки | 0.3 КБ | версия `1.0.0-unified` |

---

<a id="laws"></a>

## ⚛️ laws.py — законы с замкнутыми формами

Модуль-«свод законов»: каждая функция — либо заверённый чужой архив закон, либо
собственное расширение (обозначено прямо в докстринге модуля — «что чьё»).

| функция | формула | источник | статус |
|---|---|---|---|
| `lagrange_omega(γ_tot, a)` | ω₀ = Γ_tot/(2πa²) | TRX-13 E3 | registered |
| `ngon_omega(γ, R, n)` | ω_N = Γ(N−1)/(4πR²) | классика / polyvortex | registered |
| `k_pulsation(ea)` | (1−ea²)^(−3/2) | лемма D (polyvortex) | registered |
| `k_unified(ea, eg, ψ)` | (1−ea²)^(−3/2)·(1−eg·ea·cos ψ) | **здесь** | provisional (кинематика; динамика — срез ea=0) |
| `k_quadrature(ea, eg, ψ)` | среднее по фазе (трапеция 2¹⁶) | независимая проверка | registered |
| `gauge_amplitude(C_Ch)` | ε = 1/(e^(C/π) − 1) | polyvortex H1 | registered |
| `gauge_frequency(C_Ch, T)` | (2π/T)·e^(C/π) | polyvortex H1 | registered |
| `is_admissible(C_Ch)` | C_Ch > C\* = π·ln2 | polyvortex теор. B | registered |
| `t_comp(n, C_Ch, γ)` | T_comp = 2π·e^(C/π)·4π·C·(1−ε²)^(3/2)/(γ(N−1)) | polyvortex W7 (D1) | registered |
| `gamma_breathing(Γᵢ, ε_b, лаги)` | эффективное (eg, ψ) суммы циркуляций | здесь (для TRX-13 пресета) | observation (L15) |
| `jensen_gap(f, x₀, Σ)` | ½·Tr(H·Σ), гессиан конечными разностями | P7 M7 | registered |
| `omega_jensen_rel(σ_a_rel)` | 3σ² | P7 M7 | registered |
| `pi_spectrum(k, k\*)` | Π(k) = 3k^(2/3)(k\*^(1/3)−k^(1/3)) | P7 M2/M3 | registered |
| `pi_argmax(k\*)` / `pi_max(k\*)` | (8/27)k\* / (4/9)k\* | P7 V46/V47 | registered |
| `C_STAR` | π·ln2 | polyvortex | registered |

```python
from triad_lab import laws
laws.k_unified(0.37, 0.52, 0.80)        # 1.079905...
laws.lagrange_omega(1.4, 1.0)           # 0.222817054...  (якорь TRX-13)
laws.is_admissible(0.5)                 # False — вне области, законы откажутся
laws.k_pulsation(1.05)                  # InadmissibleError — честный отказ
```

---

<a id="state"></a>

## 🧿 state.py — объекты состояния

### `TriadState(xy, gamma, level_hpa=None, meta={})`

Три точечных вихря. Производные свойства:

| свойство | определение |
|---|---|
| `sides` | три длины сторон (пары 1-2, 2-0, 0-1) |
| `a` | средняя сторона |
| `deficit` | (max−min)/mean сторон — отклонение от равносторонности |
| `gamma_tot` | ΣΓᵢ |
| `centroid` | среднее xy |
| `area` | площадь треугольника |
| `is_degenerate` | area < 0.05·a² (почти коллинеарная/схлопнутая) |
| `sign_pattern` | '+++' / '++−' / '+−−' / '−−−' по числу Γ>0 |
| `omega_lagrange` | ω₀ = Γ_tot/(2πa²) |

### `Breathing(ea, eg, psi, source)`

Параметры качки **за цикл** — их нельзя взять из одного снимка:

| source | смысл | откуда |
|---|---|---|
| `"none"` | качка не задана | цепочка ответит `NO_BREATHING` (честный отказ) |
| `"declared"` | объявлена пользователем | эксперимент/конвенция |
| `"gauge"` | гипотеза G: ea = eps(C), C = (R/ℓ)² | `breathing_from_gauge`; ℓ — объявленная единица |
| `"measured"` | МНК по ряду снимков | `fit_breathing(t, a, Γ_tot, period)` |

`fit_breathing` — МНК по базису [1, cos, sin]; ψ = θ_Γ − θ_a; требует ≥ 4 точек на цикл
и известного периода (период подбирает `unified.period_scan` — гейты L28/E03).

---

<a id="chain"></a>

## ⛓ chain.py — мастер-цепочка

```text
w0    = Γ_tot / (2πa²)                     [TRX-13, E3]
K     = (1−ea²)^(−3/2) (1 − eg·ea·cos ψ)   [лемма D + расширение]
J     = 3 (σ_a/a)²                         [P7 M7, 2-й порядок]
w_eff = w0 · K · (1 + J)
```

| функция | контракт |
|---|---|
| `evaluate(state, br, sigma_a_rel=0.0) → ChainResult` | статусы: **OK** (считает w_eff), **INADMISSIBLE** (\|ea\| ≥ 1 — отказ), **NO_BREATHING** (source=none — отказ) |
| `omega_eff_range(state, br) → (min, max, ill)` | честный интервал при неизвестной фазе цикла; `ill=True` — знаменатель подходит к нулю (eg ≥ 1) |
| `regime_label(state, br) → str` | правило, не обучение: `++−/equilateral/pulsation-admissible` — каркас признаков для ML |

`ChainResult(status, omega0, K, J, omega_eff, reason, breathing_source)`.

---

<a id="detect"></a>

## 🔍 detect.py — снимок → триада

Прозрачный алгоритм **без обучения**: сглаживание → локальные экстремумы \|ζ\| →
подавление не-максимумов → три сильнейших → субъячеечное уточнение → циркуляция
как интеграл raw-ζ по диску (r_int = 0.45·min sep).

| функция | назначение |
|---|---|
| `vorticity_from_uv(u, v, dx, dy)` | ζ = ∂v/∂x − ∂u/∂y (оси [iy, ix]) |
| `gaussian_smooth(f, σ_cells)` | рефлект-паддинг, разделимое ядро |
| `detect_triad(snap, σ=2, rel=0.2, min_sep=6, r_frac=0.45)` | → `DetectionResult(ok, state, reason, n_candidates)`; отклоняет вырожденные (почти коллинеарные) триады |
| `synthetic_snapshot(xy, γ, shape, dx, blob)` | **синтетика**: ζ = G/(πs²)·e^(−r²/s²) (интеграл пятна = G) — проверка проводки, не физика |

⚠️ Снимок должен быть **полем завихренности** (из u/v реанализа через
`vorticity_from_uv` или `empirical.real_vorticity`); фотография облаков не годится —
из неё не получить ни центров, ни циркуляций.

---

<a id="kirchhoff"></a>

## 🌀 kirchhoff.py — динамика (RK4)

```text
dz_k/dt = (i/2π) Σ_{j≠k} Γ_j (z_k − z_j)/|z_k − z_j|²     — уравнения E1 (TRX-13)
```

| функция | назначение |
|---|---|
| `integrate(z₀, γ_fun(t), t_end, dt)` | RK4 с Γᵢ(t); → (t, Z[n+1, 3] complex) |
| `equilateral(a, phase)` | равносторонний старт: R = a/√3, углы 0/120/240° |
| `orientation_angle(Z)` | развёрнутый угол стороны z₂−z₁ (не требует центра завихренности — он особый при Γ_tot(t)=0) |
| `side_deviation(Z)` | (max−min)/mean сторон по всей траектории — метрика сохранения формы (гейт L06: 5.5e-11) |

---

<a id="stack"></a>

## 🏛 stack.py — стопка триад по высоте

**Допущение (не подтверждено автором):** «восходящие вверх треугольники» = триады на
уровнях давления; параметры между уровнями интерполируются линейно по ln p. Вертикальная
связь — только то, что выводится из цепочки: кручение τ = dω_eff/dln p и наклон центроидов.

| метод `VerticalStack` | назначение |
|---|---|
| `__init__(levels)` | сортирует низ→верх, **сопоставляет вихри** между уровнями (минимум суммарного смещения при совпадении знаков) |
| `at(p_hpa)` | интерполированный уровень (xy, γ, Breathing) |
| `fine(n=64)` | n уровней лог-равномерно |
| `chain(σ)` | ChainResult по каждому уровню |
| `twist_and_tilt(σ)` | τ = (ω₂−ω₁)/Δln p и наклон центроида между соседними уровнями |
| `smoothness(n)` | max\|Δln K\| и max\|Δln w_eff\| (гейт L10) |
| `k_slope_max(n)` | κ = max\|d ln K/d ln p\| — разрешение-инвариантная «плавность» (гейт L19); у скачка она велика на любом разрешении |

---

<a id="ml"></a>

## 🤖 ml.py — ML-остаток (физика = базовая линия)

Правила честности модуля: у датасета обязательно поле `provenance`
("synthetic" \| "real"); для synthetic все метрики печатаются с пометкой
`SYNTHETIC (проверка проводки, не умение)`.

| элемент | назначение |
|---|---|
| `FEATURE_NAMES` | `["ln_a", "gamma_tot", "deficit", "ea", "eg", "cos_psi", "sin_psi", "ln_K", "ln_abs_omega_eff", "valid"]` |
| `features(state, br, σ)` | вектор признаков из цепочки (0.0 на месте ln K, если статус не OK) |
| `Dataset(X, y_true, y_phys, provenance)` | валидирует provenance |
| `physics_rotation(state, br, horizon, σ)` | базовая линия: угол = ω_eff·horizon |
| `ResidualRidge(alpha)` | y_true ~ y_phys + w·standardized(X); только numpy; `fit`/`predict` |
| `ClassifierSlot(estimator)` | обёртка любой sklearn-совместимой модели; реальный пример — `empirical.EmpiricalCentroid` (E06) |
| `rmse(a, b)` | корень из среднего квадрата |

---

<a id="unified"></a>

## 🔗 unified.py — единая теория U1–U10

```mermaid
flowchart LR
    JFAM["j_family(ea)<br/>J₀ J₁ J₂ J₃"] --> MOM["cycle_moments(ea,eg,ψ)<br/>mean=K · mean² · σ · CV²"]
    MOM --> QUAD["cycle_moments_quadrature<br/>независимая проверка (L21)"]
    ROOTS["_stationary_points<br/>бисекция 1e-14"] --> RANGE["cycle_range(ea,eg,ψ)<br/>min/max/n_stations (L22)<br/>eg≥1 → ILL_POSED"]
    HE["jensen_bias_exact<br/>Гаусс–Эрмит 128"] & SER["jensen_bias_series<br/>3σ²+15σ⁴(+105σ⁶)"] & MC["jensen_bias_mc 4·10⁶<br/>seed 20261205"] --> L23["гейт L23"]
    MOM -->|"CV²"| BRIDGE["triad_to_barrier(w_eff,a,ν_eff)<br/>ε · k* · k*direct (L24)"]
    BRIDGE --> PCH["pi_horizon_chain(k,k*,ε)<br/>γ · Π · t_h (L25)"] & NUM["horizon_numeric<br/>интеграл 8000 узлов"]
    PCH --> VC["value_curve(α_grid)<br/>V* · CRPS (L26)"]
    MOM -->|"CV²"| AN["α_need = √(1+CV²)"]
    PSE["phase_ensemble_talagrand<br/>2000×32 seed 20261205"] --> L27["гейт L27"]
    R2["_harmonic_r2"] --> PS["period_scan(t,a,Γ,grid)<br/>лучший P по R² (L28)"]
```

| закон | функции | гейт |
|---|---|---|
| U1 цикл-моменты | `j_family`, `cycle_moments`, `cycle_moments_quadrature` | L21 |
| U2 точный диапазон | `_stationary_points`, `cycle_range` | L22 |
| U3 Дженсен-2 | `jensen_bias_series`, `jensen_bias_exact`, `jensen_bias_mc` | L23 |
| U4 мост | `triad_to_barrier` (ν_eff > 0 обязателен — иначе `ValueError`) | L24 |
| U5 замыкание | `pi_horizon_chain`, `horizon_numeric` | L25 |
| U6 ценность | `value_curve` (MERA-конструкция объявлена: климат μ~U[0;3], σ~U[0.2;0.8], событие = 70-й процентиль, r = 0.025) | L26 |
| U7 ансамбль фаз | `phase_ensemble_talagrand` | L27 |
| U8 период | `_harmonic_r2`, `period_scan` | L28 |

`C_K_DEFAULT = 1.5` — конвенция P6, не меняется; в замкнутой форме k\* она выпадает.

---

<a id="empirical"></a>

## 🌍 empirical.py — реальный слой (E01–E06)

Честность слоя: гейты читают **только кэш** `data_empirical/` (никогда сеть); без кэша —
SKIP с причиной. Единицы: NCEP u/v м/с, сетка 2.5°; ζ на сфере с одобренной равномерной
метрикой (dx = R·cos(lat_mid)·dlon, dy = R·dlat).

### Объявленные константы (до прогона)

| константа | значение | где используется |
|---|---|---|
| `LAT_BOX, LON_BOX` | 30–80N, −20–70E | все NCEP-гейты |
| `E01_DATE` | 2025-01-15 | целевая дата |
| `E01_SCAN_DAYS` | 14 | окно выбора даты по длинному треку |
| `E03_WINDOW_DAYS` | 45 | ± окно трекинга |
| `E03_TOL_KM` | 2500 | допуск суточного дрейфа вихря |
| `E03_MIN_DAYS` | 8 | минимальная длина трека |
| `E03_PERIOD_GRID` | 3.0…60.0 сут шаг 0.5 | R²-скан |
| `E03_R2_FLOOR` | 0.15 | полоса фитта |
| `IBTRACS_BOX` | 30–20N, 98–85W | Мексиканский залив |
| `IBTRACS_SEASONS` | 2022, 2023, 2024 | климатология |
| `ANTIGRAD` | C=1.0, L=40.0, κ=0.4 | конвенции P6 (не менялись) |

### Конвейеры

| функция | гейт | что делает |
|---|---|---|
| `cache_status()`, `load_ncep()` | все E | доступность кэша |
| `real_vorticity(u, v, lat, lon)` | E01/E02 | ζ на сфере → (ζ, dx, dy) |
| `detect_real_triad(ζ, dx, dy, level)` | E01/E02 | детектор лаборатории с реальными порогами (σ=2, min_sep=3 яч. ≈ 800 км, rel=0.15) |
| `select_real_triad()` | E01–E03 | единое правило: максимум длины трека среди 14 дат |
| `track_lifespan(d, ref, i)` / `_track_one_dir` | E03 | секвенциальный трек день-к-дню, тот же знак, допуск 2500 км/сут |
| `real_breathing()` | E03 | период-скан → fit_breathing → K → w_eff (source=measured) |
| `real_vertical_stack()` | E02 | детекция 850/500/250 + сопоставление + кручение/наклоны |
| `real_ensemble_stats()` | E04 | ICON-EPS vs ERA5: spread/RMSE/ratio, Talagrand, CRPS двумя точными способами, контроллер α |
| `_crps_piecewise_exact` / `_crps_absorption` | E04 | интеграл по breakpoints == замкнутая форма поглощения (согласие 1e-16) |
| `real_climatology()` | E05 | IBTrACS → p_clim против p\* = C/(eL) |
| `real_labels_pipeline()` | E06 | признаки трека → статус {TD,TS,HU} → ClassifierSlot, разрез по SID |
| `EmpiricalCentroid` | E06 | ближайший центроид (stdlib numpy), совместим с `ml.ClassifierSlot` |

---

<a id="bridges"></a>

## 🌉 bridges.py — мосты к чужим архивам

Дисциплина: **ничего не копируется** из чужих модулей; если архив не найден — гейт
честно SKIP с причиной.

| функция | ищет | даёт |
|---|---|---|
| `find_polyvortex()` | `POLYVORTEX_DIR` или папку `polyvortex` (нужен `python/polyvortex/__init__.py`) | путь или None |
| `polyvortex_crosscheck()` | — | сверка: C\*, ω_N, ε(C), ω(C,T), таблица T_comp (W7) → полоса 1e-12 (L12) |
| `find_p7()` | `forge/` (штатно), `methodforge/`, `work/…`, `P7_DIR` | путь к `p7_methodforge.py` |
| `find_p6(p7_root)` | рядом с P7, `code/`, `P6_DIR` | путь к `p6_predictability.py` |
| `p7_hook()` | — | прогон V43–V58 fast: `{"total": 16, "passed": 13, "failed": 0, "skipped": 3}` (L13) |

---

<a id="gates"></a>

## 🧪 gates.py — реестр гейтов L01–L29 + E01–E06

Полосы объявлены в `BANDS` **до прогона** и после прогона не правятся. Если гейт падает,
запись переносится в журнал сессий с цитатой (а не удаляется).

```python
BANDS = dict(
    L01=1e-12, L02=1e-12, L03_exact=1e-15, L03_series=3e-12,
    L04_threshold=1e-14, L05_trx=5e-7, L05_rel=1e-14, ...
    L20_dev=1e-12, ..., L27_chi2=2.0, L27_det=0.48,
    E04_crps=1e-10, E04_min_cases=3, E05_recount=0, E05_e=1e-15, E06_floor=0.5,
)
```

| API | назначение |
|---|---|
| `run_all(verbose=True) → list[Gate]` | прогон всех 35; печатает статус/значение/полосу каждого и сводку |
| `Gate(id, title, tier, status, value, band)` | `status ∈ PASS/FAIL/SKIP/INFO` |
| `ALL` | список функций гейтов в порядке исполнения |
| выходной код `run_lab.py --self-test` | 0 если нет FAIL, иначе 1 |

Полный разбор каждого гейта — в [корневом README](../README.md#gates-core)
(каталог I–IV с полосами, значениями реального прогона и смыслом FAIL).

---

<a id="sessions"></a>

## 🗂 sessions.py — append-only журнал

| API | назначение |
|---|---|
| `record(results, note, argv)` | собирает запись: id = s+UTC, среда (python/numpy/platform/cwd/argv), сводка, гейты, digest |
| `digest(rec)` | sha256 канонической JSON записи гейтов (стабилен между запусками) |
| `save(rec)` | дописывает `sessions/sessions.jsonl` + перезаписывает `LATEST.json` |
| `load(limit)` | читает журнал хронологически |
| `diff(prev, cur)` | смены статусов, «ПОЛОСА ИЗМЕНИЛАСЬ» (красный флаг), дрейфы значений |
| `print_show / print_diff / print_resume` | консольные представления |
| `RESUME_HINTS` | подсказка снятия каждого SKIP (L12 → POLYVORTEX_DIR, E01–E06 → fetch_empirical.py) |

Подробности — в [sessions/README.md](../sessions/README.md).

---

<a id="viz"></a>

## 🖼 viz.py — демонстрация `--demo`

`demo(png_path="tower.png")`: берёт демо-стопку → на каждом уровне делает синтетический
снимок (сдвиг +3.2, +2.6) → детекция → стопка → цепочка с σ_a = 0.03 → печатает таблицу
уровней (a, Γ_tot, deficit, знаки, w₀, K, w_eff, статус, интервал ω_eff), кручение/наклон,
плавность → рисует `tower.png` (3D Poly3DCollection, цвет = viridis от K, красные + / синие −,
плюс профиль w₀ и w_eff по высоте).

---

<a id="invariants"></a>

## 🧷 Инварианты пакета

1. **Отказы честные:** `InadmissibleError` (законы), `NO_BREATHING` (нет качки),
   `INADMISSIBLE` (цепочка), `SKIP` (гейты) — ни одна ситуация «нельзя вычислить»
   не притворяется числом.
2. **Detерминизм:** все MC используют seed 20261205 (или 20260929 для P7-конфигурации);
   сетки фаз 2¹⁴–2¹⁸; периодическая трапеция — стандартный квадратурный якорь.
3. **Никаких сетевых вызовов во время гейтов:** эмпирика — только зафиксированный кэш.
4. **Изоляция от мастера:** модули ничего не импортируют из master_col_smar.py
   (та же дисциплина, что у P6/P7).
5. **Provenance обязателен** у любых данных ML: `Dataset.provenance ∈ {synthetic, real}`.

<div align="center">

**14 модулей · 34 замкнутые формы · 35 гейтов · нулевой «hand-waving»**

[⬅ README лаборатории](../README.md) · [🌍 data_empirical](../data_empirical/README.md) · [⚒ forge](../forge/README.md) · [📐 theory](../theory/README.md)

</div>
