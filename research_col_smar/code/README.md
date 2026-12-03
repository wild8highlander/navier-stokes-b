
<!-- nsb-brand:v1 -->
<p align="center">
  <img src="../../assets/brand/header_multilang.svg" alt="eleven verification lanes converging into one checksum node" width="100%"/>
</p>

# `code/` — Three-Language Verification Tracks

The analytical core of the program (the master relation, the closures and
the spectral identities) is deliberately tiny, so it is implemented three
times and the outputs must agree:

| Directory | Language | Covers | Runtime |
|---|---|---|---|
| `python/` | Python 3.11+ | everything: P1-P5 + figures | ~25 min |
| `cpp/` | C++17 (no external libraries) | P1, P2, P3-sensitivity, P5 | ~1 min |
| `julia/` | Julia 1.10+ (no packages at all) | P1, P2, P5 | ~30 s |

Cross-language agreement at `C_K = 1.50`: `C_s` sharp = 0.17327 (Python) =
0.173266 (C++, long double) = 0.17327 (Julia). A relative divergence above
1e-5 in any shared quantity is a hard failure of the program. The P5
smoothness extension adds its own three-language verdict:
`results/p5_cross_language.json` (status PASS: analytic block ≤ 2.3·10⁻¹²,
snapshot diagnostics ≤ 3.3·10⁻¹², miniature DNS machine-precise at t = 0
and ≤ 8.1·10⁻⁶ at t = 1, the growth being the chaotic amplification of
floating-point noise).

Run instructions: see the parent README, section 8.




<div align="center">

# KASKAD-LAB · ACLL · Atmospheric Cascade Laboratory

**Лаборатория атмосферного каскада: b-поворот, константы Смагоринского и Колмогорова, вихри, град — в одной программе.**

Python- и Julia-версии — зеркальные: одинаковые формулы, одинаковые пороги, одинаковые отчёты.

[![version](https://img.shields.io/badge/version-5.0.0--acll-2ea44f)](#)
[![python](https://img.shields.io/badge/Python-3.8%2B-3776AB)](#)
[![julia](https://img.shields.io/badge/Julia-1.10-9558B2)](#)
[![license](https://img.shields.io/badge/license-IPL--RP--1.0-blue)](#-лицензия)
[![tests](https://img.shields.io/badge/self--test-25%2F25-2ea44f)](#-верификация-v1--v26)
[![thresholds](https://img.shields.io/badge/пороги-81%20·%20HARD%2057-orange)](#-реестр-порогов-verifica)

</div>

---

> **b = 1/(4π+2√3) = 0.0623811941210282** · **C_K = 1.50 ⇒ C_s = 0.17327**
>
> Каждая формула лаборатории проверяется на **реальных данных**, а не «на глаз»:
> единый реестр порогов **VERIFICA** (81 порог, режимы NORM/HARD), каталог **ETALON**
> (8 семейств, 80 тестов, счёт 0–100 против публикаций) и аудит **AUDIT** с цепочкой
> хранения SHA-256. Тихий пропуск проверки или подгонка порога делают проверку красной.

| Спектр K41 и решение Гейзенберга | Мастер-соотношение C_s(C_K): 3 фильтра |
| --- | --- |
| ![Спектр K41](assets/volna_p2_spectra.png) | ![Мастер-кривые](assets/kvant_p1_master.png) |

| Профили вихрей: Ренкин/Лэмб–Озеен/Бюргерс | Риск града по CAPE |
| --- | --- |
| ![Профили вихрей](assets/vikhr_profiles.png) | ![Градовый риск](assets/grad_risk.png) |

**Живые GIF (генерируются лабораторией — задачи 10 и 18):**

| Затухание вихря (KRASKA) | Радарная развёртка (LUCH) |
| --- | --- |
| ![Затухание вихря](assets/vikhr_decay.gif) | ![Радарная развёртка](assets/radar_cell.gif) |

---

## Содержание

1. [Что внутри каталога](#что-внутри-каталога)
2. [Быстрый старт](#быстрый-старт)
3. [Интерактивное меню](#интерактивное-меню)
4. [25 задач лаборатории](#25-задач-лаборатории)
5. [Архитектура движков](#архитектура-движков)
6. [Жизненный цикл прогона и блокировки](#жизненный-цикл-прогона-и-блокировки)
7. [CLI-справочник](#cli-справочник)
8. [Верификация V1–V26](#верификация-v1--v26)
9. [Реестр порогов VERIFICA](#реестр-порогов-verifica)
10. [ETALON: формулы ↔ реальные данные](#etalon-формулы--реальные-данные)
11. [AUDIT и BALANS: провенанс](#audit-и-balans-провенанс)
12. [Физика и формулы](#физика-и-формулы)
13. [Артефакты прогона](#артефакты-прогона)
14. [Рецепты, профили, пресеты](#рецепты-профили-пресеты)
15. [Диагностика (--doctor)](#диагностика---doctor)
16. [Совместимость](#совместимость)
17. [Лицензия](#лицензия)

---

## Что внутри каталога

```
research_col_smar/code/
├── master_kaskad_v5.py    ← Python-версия (≈9 100 строк, stdlib-only)
├── master_kaskad_v5.jl    ← Julia-версия (зеркало, ≈9 100 строк, stdlib-only)
├── README.md              ← этот файл
├── assets/                ← PNG/GIF-иллюстрации (сгенерированы лабораторией)
└── etalon/                ← эталонные выкладки: формулы ↔ данные
    ├── etalon_formula_vs_data.png
    └── etalon_kalibrovka.csv
```

Связанные каталоги репозитория (на них ссылается реестр данных):

```
research_col_smar/reference/   p5_regularity.json · p5_bfamily.csv ·
                               p5b_resolution_96.json · phi_monograph_extract.txt
research_col_smar/tools/       nsb_extra_research.py (L17-аудит)
research_col_smar/monograph/   монография (PDF)
```

Каждый внешний файл зафиксирован **SHA-256** внутри лаборатории (`EtalonPhi.DATASETS`) —
подмена данных делает проверку ETALON недоверенной.

**23 движка** в одном файле: TSIFRA (высокоточная арифметика) · PALITRA (UI/темы) ·
PROTOKOL (журналы/отчёты/MANIFEST/FINAL_REPORT/golden) · KURS (CLI/конфиг) ·
VERIFICA (реестр порогов) · KVANT (константы) · VOLNA (волны/гипердиссипация) ·
VIKHR (вихри) · GRAD (град) · KRASKA (PNG/GIF без внешних библиотек) · ZOND (зондирование) ·
KARTA (синоптическая карта) · PROGNOZ (ансамбль) · ATLAS (каталог вихрей) · LUCH (радар) ·
HODO (годограф) · ETALON/ETALON-PHI (формулы против данных) · PHI (φ-аудит монографии) ·
AUDIT (цепочка SHA-256) · BALANS (взвешенный счёт) · MONITOR/PROGRESS (доска состояния).

---

## Быстрый старт

### Python (без зависимостей — только stdlib)

```bash
# интерактивное меню
python3 master_kaskad_v5.py

# быстрый машинный прогон (fast-задачи, prec 30)
python3 master_kaskad_v5.py --ci --no-menu --task fast --profile fast --prec 30

# самопроверка всех гейтов V1–V26
python3 master_kaskad_v5.py --self-test
```

### Julia 1.10

```bash
julia master_kaskad_v5.jl                 # меню
julia master_kaskad_v5.jl --self-test     # самопроверка: 25/25
julia master_kaskad_v5.jl --task fast --prec 50
```

### Переменные окружения

| Переменная | Назначение |
| --- | --- |
| `KSK_RUNS` | каталог для run-каталогов (по умолчанию `.`) |
| `KSK_CACHE` | каталог settings-кэша (по умолчанию `./.cache`) |
| `KSK_HEARTBEAT=0` | выключить heartbeat «…стадия: Ns» в stderr |

Настройки (`prec`, `seed`, `theme`, `test_mode`, …) сохраняются между запусками
в `.cache/settings.json`; CLI-флаги имеют приоритет над кэшем.

---

## Интерактивное меню

Меню-first: при запуске без аргументов лаборатория показывает баннер ACLL и меню задач.

| Клавиша | Действие | | Клавиша | Действие |
| --- | --- | --- | --- | --- |
| `1..25` | запустить задачу | | `p` / `S` / `n` | точность / seed / пресет |
| `a` / `f` / `s` | все / fast / storm задачи | | `t` / `L` | тема (Гроза/Ледник/Вулкан) / язык ru⇄en |
| `x` | dry-run: план и ETA без вычислений | | `b` / `d` | баннер ACLL / диагностика окружения |
| `r` | рецепты (сценарии задач) | | `v` | самопроверка V1–V26 |
| `A` / `B` / `M` | жёсткий аудит / баланс / монитор | | `z` / `m` / `g` | зонд / карта / ансамбль |
| `T` | режим испытаний NORM ⇄ HARD | | `E` / `H` | ЭТАЛОН / годограф |
| `q` | выход | | `h` | справка |

Темы оформления — 256-цветные, «Гроза» (тёмная), «Ледник» (светлая), «Вулкан»;
`NO_COLOR`/`TERM=dumb` корректно отключают цвет.

---

## 25 задач лаборатории

| # | Задача | Метка | Что делает |
| --- | --- | --- | --- |
| 1 | КОНСТАНТЫ | fast | b, θ_b, мастер-соотношение C_s(C_K), тождество 0.17327 |
| 2 | МОСТ-B | fast | оператор b-поворота: нейтральность энергии, норма S, F(b)=1 |
| 3 | ФИЛЬТРЫ | fast | таблица 4.1: срез 0.17327 · гаусс 0.16967 · прямоуг. 0.15714 |
| 4 | СРЕЗ-Δ/η | fast | кривые C_s(Δ/η) для среза и гаусса (P1 + гл. 8) |
| 5 | ПАО-ГЕЙЗЕНБЕРГ | fast | β=2.895, нормировка диссипации, наклоны −1.67/−7.00, C_K(α) |
| 6 | СИНТЕЗ-ПОЛЕЙ | storm | P3-lite: синтетические K41-Пао поля, C_s-согласование |
| 7 | ВИХРИ | fast | стенд: смерч/ураган/циклон/антициклон/ванна/Карман |
| 8 | ГРАД | fast | CAPE→w_max→D→плавление→GRI |
| 9 | ГИПЕР | fast | гипердиссипация: η_b, β_b, x*(b), k_d против таблицы 12.3 |
| 10 | ГРАФИКА | fast | KRASKA: PNG (спектр, C_s(C_K), вихрь, град) + GIF |
| 11 | РЕКОРД-ТОЧНОСТЬ | storm | TSIFRA: C_s на prec знаков (до 1000) |
| 12 | ОТЧЁТ | fast | PROTOKOL: results/MANIFEST/FINAL_REPORT/golden |
| 13 | MINI-DNS | storm | Тейлор–Грин 16³: E(t), Ω(t), спектральный сертификат σ |
| 14 | ЗОНД | fast | МСА-фон, подъём частицы, CAPE/CIN, LCL/LFC/EL → мост в GRAD |
| 15 | КАРТА | fast | гауссовы барические центры, геострофический ветер, H/L-карта + PNG |
| 16 | АНСАМБЛЬ | fast | N-членный ансамбль града, P(D≥d), Brier/BSS, полосы P10/P50/P90 |
| 17 | АТЛАС | fast | каталог 10 вихрей с Ro, EF, Саффир–Симпсон, Бофорт + CSV |
| 18 | РАДАР | fast | Маршалл–Палмер Z=200R^1.6, dBZ, порог 55 dBZ, ASCII-обзор + GIF |
| 19 | ЭТАЛОН | fast | формулы против РЕАЛЬНЫХ данных (8 семейств, счёт 0..100) |
| 20 | ГОДОГРАФ | fast | Bunkers RM/LM, SRH(0–1/0–3/0–6), EHI, пороги SPC + PNG |
| 21 | ФИ-АУДИТ | fast | независимая репликация монографии: φ-алгебра, дрейф, LES (C_s≡0) |
| 22 | b-СЕМЕЙСТВО | fast | β_b, x*(b), η_b против реальных данных p5 + балансы |
| 23 | АУДИТ-РЕЕСТР | fast | цепочка хранения SHA-256, провенанс, заземлённость, экспорт |
| 24 | БАЛАНС | fast | взвешенный счёт, энтропия доказательств, Фишер |
| 25 | МОНИТОР | fast | живая доска состояния, прогресс-бар, JSONL-журнал |

---

## Архитектура движков

```mermaid
flowchart LR
    subgraph CORE["Математическое ядро"]
        TSIFRA["TSIFRA<br/>BigFloat/Decimal<br/>π, b, θ_b, Γ(2/3)"]
        KVANT["KVANT<br/>b-поворот<br/>C_s(C_K)"]
        VOLNA["VOLNA<br/>K41·Пао<br/>гипердиссипация"]
    end
    subgraph ATM["Атмосфера"]
        VIKHR["VIKHR<br/>Ренкин·Лэмб–Озеен·Бюргерс"]
        GRAD["GRAD<br/>CAPE→w_max→плавление"]
        ZOND["ZOND<br/>МСА·CAPE/CIN·LCL/LFC/EL"]
        KARTA["KARTA<br/>геострофия·H/L"]
        PROGNOZ["PROGNOZ<br/>ансамбль·Brier/BSS"]
        ATLAS["ATLAS<br/>Ro·EF·Саффир–Симпсон"]
        LUCH["LUCH<br/>Z=200R^1.6·dBZ"]
        HODO["HODO<br/>Bunkers·SRH·EHI"]
    end
    subgraph OUT["Представление"]
        KRASKA["KRASKA<br/>PNG·GIF·LZW·CRC"]
        PROTOKOL["PROTOKOL<br/>logs·MANIFEST<br/>FINAL_REPORT·golden"]
        MONITOR["MONITOR·PROGRESS<br/>JSONL-доска"]
    end
    subgraph GOV["Достоверность"]
        VERIFICA["VERIFICA<br/>81 порог<br/>NORM/HARD"]
        ETALON["ETALON·PHI<br/>формулы ↔ данные"]
        AUDIT["AUDIT<br/>цепочка SHA-256"]
        BALANS["BALANS<br/>взвешенный счёт"]
        KONTROL["KONTROL<br/>гейты V1–V26"]
    end
    TSIFRA --> KVANT --> VOLNA
    TSIFRA --> VIKHR & GRAD & ZOND
    ZOND --> GRAD --> PROGNOZ
    VIKHR --> ATLAS
    CORE --> ATM
    ATM --> OUT
    ATM --> GOV
    VERIFICA --> KONTROL
    ETALON --> AUDIT --> BALANS
    OUT --> GOV
```

---

## Жизненный цикл прогона и блокировки

```mermaid
sequenceDiagram
    participant M as Меню / CLI
    participant E as RunEngine
    participant L as .flock (flock)
    participant T as Задачи T1..T25
    participant P as Protokol
    M->>E: новый run-каталог run-<штамп>-<pid>-<N>
    E->>L: flock LOCK_EX|LOCK_NB
    alt lock занят живым прогоном
        L-->>E: EWOULDBLOCK
        E->>E: читать PID владельца<br/>kill(pid,0)
        alt владелец мёртв (обрыв прогона)
            E->>L: удалить протухший .flock, захватить заново
        else владелец жив
            L-->>M: отказ + «PID N держит lock — kill N»
        end
    else ФС без flock (NFS/EINVAL/ENOLCK)
        L-->>M: предупреждение, работа без блокировки
    end
    E->>T: прогон (two-pass опционально)
    T->>P: события, метрики, результаты
    P->>P: results.json · MANIFEST · FINAL_REPORT · golden
    E->>L: flock LOCK_UN + close
```

Ключевые свойства блокировки (одинаковы в Python и Julia):

- **уникальный run-каталог** `run-ГГГГММДД-ЧЧMMSS-<pid>-<N>-p<prec>` — два запуска в одну
  секунду (даже из одного процесса) не делят один `.flock`, ложный «другой прогон держит
  lock» исключён по построению;
- **самолечение протухших блокировок**: PID владельца пишется в `.flock`; если процесс
  владельца мёртв, блокировка захватывается повторно (без ручного `rm`);
- **понятный отказ**: при живом владельце печатается его PID и подсказка
  (`живой прогон PID N держит lock — … kill N`);
- **деградация без блокировки**: на файловых системах без `flock` (NFS и т.п.) лаборатория
  печатает предупреждение и работает дальше — ФС не должна блокировать расчёты;
- **PID-защита от само-тупика**: повторный захват из того же процесса честно распознаётся.

> Если вы всё же встретили отказ блокировки — это **не** «катастрофа»: в сообщении указано,
> какой PID держит прогон и что с ним сделать. Фоновых задач при старте лаборатория не
> запускает: до выбора пункта меню ничего не вычисляется.

---

## CLI-справочник

| Группа | Флаги |
| --- | --- |
| выбор задач | `--task N\|all\|fast\|storm\|1,7,9` · `--list-tasks` · `--recipe ИМЯ` |
| режимы прогона | `--ci` (машиночитаемый) · `--jsonl` · `--tsv` · `--dry-run` · `--two-pass` |
| меню | по умолчанию menu-first · `--no-menu` · `--menu` |
| проверка | `--self-test` · `--full` · `--verify` · `--thresholds` · `--audit` · `--balance` · `--monitor` |
| численность | `--prec 30..1000` · `--seed N` · `--preset quick\|full\|deep` · `--profile fast\|balanced\|deep` |
| интерфейс | `--theme groza\|lednik\|vulkan` · `--lang ru\|en` · `--banner` · `--palette` · `--doctor` |
| прикладные | `--sounding` · `--map` · `--forecast` · `--etalon [семейство]` · `--hodo classic\|tropik\|holodnyy` · `--grad-cases` |
| вихрь по заказу | `--vortex smersh\|uragan\|ciklon\|anticiklon\|vanna\|karman\|renkin\|lamboseen\|burgers` + `--lat --rcore --vmax` |
| отчётность | `--golden` · `--no-report` · `--bench` · `--test norm\|hard` |

Примеры:

```bash
python3 master_kaskad_v5.py --task 1,7,19 --prec 50 --seed 42
python3 master_kaskad_v5.py --vortex renkin --rcore 1000 --vmax 80
julia master_kaskad_v5.jl --dry-run --task all --profile deep
```

---

## Верификация V1–V26

Самопроверка — 25 гейтов (V1–V26, V13 доступна в `--full`), покрывающих каждую формулу:

| Группа | Гейты | Проверяют |
| --- | --- | --- |
| Ядро | V1–V5 | b-тождество (невязка ~1e-73), sin θ_b = b, C_s(1.5)=0.17327, инверсия C_K, фильтры и DNS-якоря |
| Турбулентность | V6–V9 | нормировка Пао 2ν∫k²E=ε, решение Гейзенберга (наклон −7.00, C_K(α)), нейтральность b-поворота (дрейф ~7e-16), гиперсемейство |
| Вихри/град | V10–V11 | асимптотика 1/r, стык Ренкина, v_t(1см)≈14 м/с, w_max |
| Вывод | V12, V15, V26 | PNG-CRC и LZW pixel-exact, карта, журнал событий и прогресс-бар |
| Атмосфера | V14, V16–V20 | МСА (216.65 K / 22632 Па), воспроизводимость ансамбля, Саффир–Симпсон, Маршалл–Палмер, Bunkers/SRH/EHI |
| Достоверность | V19, V21–V25 | ETALON-счёт без FAIL, φ-алгебра и Фибоначчи, LES с C_s≡0, b-семейство, цепочка AUDIT, баланс |

```bash
python3 master_kaskad_v5.py --self-test          # NORM
python3 master_kaskad_v5.py --self-test --test hard   # жёсткие допуски
```

Итог прошлого прогона: `✓ self-check passed: 25/25` — в обеих версиях.

---

## Реестр порогов VERIFICA

Единый реестр — 81 порог с `value`, `unit`, `kind`, `rationale`, `source` и фактором `hard`:

- **kind**: `rel`/`abs` — допуск, `max` — верхняя граница, `min` — нижняя, `band` — полоса,
  `count_eq` — точное равенство;
- **NORM**: базовые допуски (ужесточено 0);
- **HARD**: допуски умножаются на `hard` (f<1 ужесточает rel/abs/max; f>1 — min; полоса
  сужается вокруг центра). Ужесточается **57 из 81**; паритет режима сверяется при старте —
  каждый ключ с `hard ≠ 1` обязан ужесточиться, и ни один ключ с `hard == 1` не имеет права
  измениться (тихий пропуск или лишнее ужесточение печатается с именами ключей).

```bash
python3 master_kaskad_v5.py --thresholds          # полный каталог порогов
```

---

## ETALON: формулы ↔ реальные данные

Задача 19 (`--etalon`) — каталог 8 семейств, **80 тестов**, каждая строка — пересчёт формулы
и сопоставление с опубликованным значением или с зафиксированным файлом данных:

| Семейство | Счёт | Тесты | Против чего |
| --- | --- | --- | --- |
| DK.PHI | 90.0 | 15 | монография (φ-алгебра, Фибоначчи, LES) — 3 строки честно REFUTED |
| DK.REG | 100.0 | 22 | reference/p5_regularity.json (b-семейство) |
| DK.TURB | 100.0 | 6 | Сринивасан 1995, Лилли 1967, DNS-якоря |
| DK.CYC | 96.7 | 12 | Atkinson–Holliday 1977, HURDAT2 (12 ураганов) |
| DK.TOR | 90.0 | 4 | DOW 1999, RaXPol 2013 |
| DK.GRAD | 86.7 | 6 | калибровка риска по etalon/etalon_kalibrovka.csv |
| DK.SPC | 100.0 | 9 | спектральный сертификат Тейлора–Грина |
| DK.RADAR | 93.3 | 6 | Маршалл–Палмер, порог 55 dBZ |

Базовый прогон (prec 50, NORM): **счёт 94.4/100 (MARGINAL)** · 80 тестов · FAIL 0.

Зафиксированные SHA-256 источников данных (`EtalonPhi.DATASETS`):

| Файл | SHA-256 |
| --- | --- |
| `reference/p5_regularity.json` | `335d27e1…f9f7b0d1e` |
| `reference/p5_bfamily.csv` | `b36df964…1319dc8e8` |
| `reference/p5b_resolution_96.json` | `d880a876…463d8` |
| `reference/phi_monograph_extract.txt` | `c9714f98…d57c21` |
| `tools/nsb_extra_research.py` | `ff97a96f…7ea71195` |
| `monograph/research_col_smar/MONOGRAPH_RU.pdf` | `89c1f30b…f07a9d5f61` |

![Формулы против данных](assets/etalon_formula_vs_data_repo.png)

---

## AUDIT и BALANS: провенанс

- **AUDIT** (задача 23 / `--audit`): строит реестр утверждений по всем семействам ETALON,
  проверяет **целостность цепочки SHA-256** (каждая запись хранит хеш предыдущей),
  считает **провенанс** (доля утверждений с источником и данными) и **заземлённость**
  (доля, привязанная к реальным измерениям); экспортирует `ledger.jsonl`, `ledger.csv`,
  `manifest.json`. Прогон: 37 утверждений · цепочка цела · провенанс 100 % · заземлено 100 %.
- **BALANS** (задача 24 / `--balance`): взвешенный счёт семейств, энтропия доказательств,
  объединённая статистика Фишера. Прогон: счёт 100.0/100 · энтропия 0.972 · Фишер p=1.

---

## Физика и формулы

Ядро лаборатории — «мост b» из монографии:

$$
b \;=\; \frac{1}{4\pi + 2\sqrt{3}} \;=\; 0.0623811941210282\ldots
$$

Мастер-соотношение Смагоринского (4.4) и К41:

$$
C_s \;=\; \Bigl[\pi\,(3C_K/2)^{3/4}\Bigr]^{-1} \;\approx\; 0.17327, \qquad
E(k) \;=\; C_K\,\varepsilon^{2/3}\,k^{-5/3}
$$

- **Пао–Гейзенберг**: β = 2.895, нормировка диссипации 2ν∫₀^∞ k²E(k)dk = ε, хвост −7.00;
- **гипердиссипация** −Δ^β u: η_b, β_b, x*(b) — сверяются с reference/p5_regularity.json;
- **LES-контроль**: на симметричных конфигурациях C_s ≡ 0 (гейт V22), backscatter
  фиксируется честно;
- **вихри**: Ренкин ζ = Γ/(π r₀²) внутри ядра, Лэмб–Озеен, Бюргерс (стационарный,
  осевое растяжение) — аналитические ζ(r) без численной разности;
- **град**: CAPE → w_max → терминальная скорость C_d(Re) → плавление с критерием
  сходимости |ΔD| < 10⁻³ см → GRI;
- **зонд**: МСА до 11 км (216.65 K, 22632 Па), сухоадиабата до LCL (Россби 125·ΔT),
  CAPE/CIN по фактическому фону;
- **карта**: геострофический ветер по гауссовым барическим центрам, Ц < фон < А;
- **радар**: Z = 200 R^1.6 (Маршалл–Палмер), dBZ = 10 log₁₀(Z/Z₀), градовой порог 55 dBZ;
- **годограф**: Bunkers RM/LM, SRH(0–1/0–3/0–6 км), EHI, пороги SPC.

---

## Артефакты прогона

```
run-<штамп>-p<prec>/
├── .flock                 блокировка прогона (PID владельца)
├── monitor.jsonl          события MONITOR
├── fig/                   KRASKA: volna_p2_spectra.png · kvant_p1_master.png ·
│                          vikhr_profiles.png · grad_risk.png · vikhr_decay.gif ·
│                          karta_atlantika.png · radar_cell.gif
├── audit/                 ledger.jsonl · ledger.csv · manifest.json
├── results.json           результаты задач
├── MANIFEST.json          опись артефактов с SHA-256
└── FINAL_REPORT.md        итоговый отчёт прогона
```

---

## Рецепты, профили, пресеты

| Рецепт | Состав | Описание |
| --- | --- | --- |
| `iskra` | задачи 1,3,5,7,8 | быстрая закалка ядра (< 30 с) |
| `burja` | все задачи, two-pass | ночная буря: prec 300 |
| `smerch` | задачи 7,9,10 | вихревой стенд + гипердиссипация + графика |
| `gradbench` | задачи 8,10 | градовая лаборатория + графика риска |
| `zond` | задачи 14,8,16 | зонд → град → ансамбль |
| `sinoptik` | задачи 15,17,10 | карта + атлас вихрей + графика |

| Профиль | Таймаут | Two-pass | | Пресет | prec | Задачи |
| --- | --- | --- | --- | --- | --- | --- |
| `fast` | 120 с | нет | | `quick` | 30 | fast |
| `balanced` | 600 с | нет | | `full` | 50 | fast + графика |
| `deep` | 3600 с | да | | `deep` | 300 | все |

---

## Диагностика (--doctor)

```bash
python3 master_kaskad_v5.py --doctor
```

Проверяет окружение: точность Decimal/BigFloat, наличие `fcntl` (flock), работу PNG-краш-теста
(KRASKA CRC32 против zlib), состояние settings-кэша, число потоков Julia и т.д. —
удобно приложить к сообщению о проблеме.

---

## Совместимость

| Компонент | Требование | Примечание |
| --- | --- | --- |
| Python | ≥ 3.8 | только stdlib: `decimal`, `argparse`, `json`, `hashlib`, `fcntl` (опционально) |
| Julia | 1.10 | только stdlib: `Dates`, `Printf`, `Random`, `LinearAlgebra` |
| ОС | Linux/macOS/Windows | flock отключается деградацией на неподдерживаемых ФС |
| Терминал | 256 цветов (опционально) | `NO_COLOR`/`TERM=dumb` — честный текстовый режим |

---

## Лицензия

**IPL-RP-1.0** · 2026 · wild8highlander / navier-stokes-b · research_col_smar.

Лаборатория — вычислительное приложение монографии «Двухслойные φ-аттракторы»:
формулы пересчитываются машинно, сверяются с реальными данными и аудируются цепочкой
SHA-256. Опровергнутые строки не прячутся — они помечаются REFUTED прямо в отчёте.
