<div align="center">

# 🗂 sessions/ — append-only журнал сессий лаборатории

### **Каждый прогон `--self-test` = одна строка JSON. Записи не редактируются. Полосы не правятся задним числом.**

[![формат](https://img.shields.io/badge/формат_JSONL+LATEST-7C3AED?style=flat-square)](#-файлы)
[![сессий](https://img.shields.io/badge/записей_в_журнале-5-0969DA?style=flat-square)](#history)
[![digest](https://img.shields.io/badge/digest_a92fd53d742d-3FB950?style=flat-square)](#digest)

[⬅ README лаборатории](../README.md) · [📦 пакет](../triad_lab/README.md)

</div>

---

<a id="files"></a>

## 📄 Файлы

| файл | что это | как обновляется |
|---|---|---|
| [sessions.jsonl](sessions.jsonl) | полный журнал: **одна строка JSON = одна сессия** (5 записей) | `sessions.save()` дописывает строку в конец — append-only |
| [LATEST.json](LATEST.json) | последняя сессия целиком, красиво отформатированная (indent=1) | перезаписывается при каждом прогоне с записью |

Журнал ведёт модуль [`triad_lab/sessions.py`](../triad_lab/sessions.py); CLI-доступ —
через `python3 run_lab.py --session show | diff | resume`.

---

<a id="schema"></a>

## 🧬 Схема записи

```jsonc
{
  "id": "s20261205T193236Z",              // 's' + штамп UTC
  "iso_utc": "2026-12-05T19:32:36+00:00",
  "python": "3.12.16",                    // среда прогона
  "numpy": "2.1.3",
  "platform": "Linux-…-x86_64-with-glibc2.41",
  "cwd": "/…/research_predictability/triad_lab",
  "argv": ["--self-test", "--note", "…"], // полный argv — «чем был вызван прогон»
  "note": "v1.0.0-unified финальная запись: …",
  "lab_version": "1.0.0-unified",
  "summary": {"pass": 32, "fail": 0, "skip": 1, "info": 2},
  "gates": [                              // КАЖДЫЙ гейт со статусом/значением/полосой
    {"id": "L01", "title": "лемма D: …", "tier": "registered",
     "status": "PASS", "value": "8.88e-16", "band": "<= 1e-12 …"},
    …
  ],
  "digest": "a92fd53d…"                   // sha256 канонической записи гейтов
}
```

<a id="digest"></a>

### Что гарантирует digest

`digest` — sha256 от `json.dumps(rec["gates"], sort_keys=True)` — **канонической**
записи всех 35 гейтов (id, title, tier, status, value, band). Свойства:

- **стабилен между запусками**: детерминированные seed ⇒ одинаковые значения ⇒ одинаковый digest;
- «digest совпадает: состояние гейтов не изменилось (детерминированный прогон)» — это
  то, что печатает `--session diff` при равенстве;
- правка **полосы** или **названия** гейта меняет digest — правка полос задним числом
  становится видимой при сравнении сессий.

---

<a id="history"></a>

## 📖 История: 5 записанных сессий

| id | время (UTC) | сводка | примечание (поле note) |
|---|---|---|---|
| `s20261205T072746Z` | 07:27:46 | PASS 16 · FAIL 0 · SKIP 1 · INFO 2 | v0.2: L13 SKIP снят (P6 найден в code/), зарегистрированы L18 (качка measured) и L19 (критерий плавности стопки) |
| `s20261205T073258Z` | 07:32:58 | PASS 16 · FAIL 0 · SKIP 1 · INFO 2 | повторный прогон v0.2 — проверка стабильности |
| `s20261205T192329Z` | 19:23:29 | PASS 32 · FAIL 0 · SKIP 1 · INFO 2 | **v1.0.0-unified**: methodforge + triad_lab объединены в одну лабораторию; +10 гейтов единой теории L20–L29 |
| `s20261205T192549Z` | 19:25:49 | PASS 32 · FAIL 0 · SKIP 1 · INFO 2 | v1.0.0-unified (запись 2): E02 переведён на единое правило выбора даты |
| `s20261205T193236Z` | 19:32:36 | PASS 32 · FAIL 0 · SKIP 1 · INFO 2 | **v1.0.0-unified финальная запись**: документация теории EN/RU, README, HISTORY 9–12 |

```mermaid
flowchart LR
    A["s20261205T072746Z<br/>v0.2 · 19 гейтов<br/>PASS 16"] --> B["s20261205T073258Z<br/>стабильность · PASS 16"]
    B --> C["s20261205T192329Z<br/>v1.0.0-unified · 35 гейтов<br/>PASS 32"]
    C --> D["s20261205T192549Z<br/>единое правило E02 · PASS 32"]
    D --> E["s20261205T193236Z<br/>финал · digest a92fd53d<br/>PASS 32 · FAIL 0"]
```

Прыжок 16 → 32 PASS — это добавление гейтов L20–L29 (единая теория) и E01–E06
(эмпирика) **с полосами, объявленными в том же коммите до прогона**; единственный
SKIP (L12) во всех сессиях — отсутствие подключённого архива polyvortex.

---

<a id="cli"></a>

## ⌨️ Работа с журналом из CLI

| команда | вывод |
|---|---|
| `python3 run_lab.py --session show` | последние 10 сессий: id, время, сводка, digest, note, списки FAIL/SKIP |
| `python3 run_lab.py --session show --last 2` | только 2 последние |
| `python3 run_lab.py --session diff` | сравнение двух последних: смены статусов, «**ПОЛОСА ИЗМЕНИЛАСЬ**» (красный флаг), дрейфы значений без смены статуса |
| `python3 run_lab.py --session resume` | «с чего продолжать»: каждый FAIL/SKIP с подсказкой снятия (RESUME_HINTS); INFO — с пометкой «вердикт не требуется» |

Пример реального diff двух соседних v1.0.0-сессий:

```text
SESSION DIFF · s20261205T192549Z -> s20261205T193236Z
  сводка: PASS 32 · FAIL 0 · SKIP 1 · INFO 2  ->  PASS 32 · FAIL 0 · SKIP 1 · INFO 2
  digest совпадает: состояние гейтов не изменилось (детерминированный прогон)
  изменений статусов нет
  значений без смены статуса: нет
```

Пример resume-подсказок:

```text
  с чего продолжать:
    [SKIP] L12 -- сверка с polyvortex (формулы + таблица T_comp W7)
        как снять: SKIP снимается заданием POLYVORTEX_DIR: папка polyvortex (python/polyvortex/__init__.py)
    [INFO] L15 -- наблюдение: в пресете TRX-13 Gamma_tot(t) на части цикла < 0 (наблюдение, вердикт не требуется)
```

Полная таблица RESUME_HINTS: L12 → `POLYVORTEX_DIR`; L13 → `P7_DIR` + `P6_DIR`
(в этом репозитории находятся автоматически); E01–E06 → `python3 fetch_empirical.py`.

---

<a id="rules"></a>

## ⚖️ Правила журнала (дисциплина, та же, что у HISTORY.md)

1. **Append-only:** записи прошлых сессий не редактируются и не удаляются.
2. **Новая сессия = новая строка** — и никак иначе.
3. **Полосы копируются в запись как есть** — их правка между сессиями видна в diff.
4. **Сессия = снимок состояния лаборатории:** статусы/значения/полосы всех гейтов,
   сводка, digest и среда (python, numpy, платформа, время, cwd, argv).
5. Программный доступ: `from triad_lab import sessions; sessions.load()`,
   `sessions.diff(prev, cur)` — см. [README пакета](../triad_lab/README.md#sessions).

<div align="center">

**5 записей · 0 удалений · 0 правок полос · digest стабилен**

[⬅ README лаборатории](../README.md) · [🌍 data_empirical](../data_empirical/README.md) · [📐 theory](../theory/README.md)

</div>
