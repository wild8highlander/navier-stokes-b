# PUSH_REPORT — интеграция атласа v2 (2026-12-14)

Готовый к пушу снимок репозитория `wild8highlander/navier-stokes-b` с
полностью интегрированным аналитическим атласом и исследованием №26
(устройство волны / лемнискатный аудит трека).

## Что вошло (58 файлов: 37 новых, 21 изменено)

### 1. Атласные исследования №22–№25 (исполнены, закреплены)

| Файлы | Статус |
|---|---|
| `code/22_inferential_reaudit.py`, `data/p22x_inferential_reaudit.json`, `theory/(ru/)22_…` | all_pass = true (6/6 ворот) |
| `code/23_even_channel_decomposition.py`, `data/p23x_even_channel.json`, `theory/(ru/)23_…` | 5/6, X5 подшит (знак E классифицирует поле) |
| `code/24_turnover_universality.py`, `data/p24x_turnover_universality.json`, `theory/(ru/)24_…` | 3/5, T1/T2 подшиты; предсказание s* = 0.4012 зарегистрировано |
| `code/25_identifiability_budget.py`, `data/p25x_identifiability_budget.json`, `theory/(ru/)25_…` | all_pass = true (6/6); эррата §B4 атласа записана в theory/25 |

Примечание: p22x воспроизводит бутстреп-блок до 2.2e-16 (машинная эпсилон,
зависит от сборки numpy); все вердикты ворот побитово совпадают с
поставленными в атласе. В `code/24_turnover_universality.py` добавлен ключ
`filed_finding.gate` (метка для движка реестра), в
`code/25_identifiability_budget.py` ключи `se_pct_0.05` → `se_pct_0_05`
(JSON-безопасные для указателей claims). Протоколы перегенерированы
скриптами, ни один закреплённый протокол не правлен.

### 2. Исследование №26 — устройство волны (новое)

* `code/26_lemniscate_track.py` — девять треков (8 лемнискат + окружность):
  закон W1 (инвариантность трека, точно: 3.3e-16), W2 (чисто-фазовое
  действие; отклик степени 2 точен до 2.0e-13), W4 (голономия
  H·sin(Δθ); при θ_b дрейф ≤ 0.16 дрожания = 0.13 трубы; дрожание
  ограничено 0.24 без расползания), W3 (наклон оси — единственный канал
  схода, билинейный sin θ·sin ε: утечка = s·a·sin ε в пределах 5.2 %,
  сжатие радиуса с показателями (1.05; 0.99)). **14/14 ворот,
  all_pass = true, побитовая воспроизводимость.**
* `data/p26x_lemniscate_track.json`, `theory/(ru/)26_…`,
  `assets/fig26_*.{png,svg}` (EN+RU), `code/make_fig26.py`.

### 3. Машина честности

* `code/atlas_check.py` + `code/_common.py` — 41/41 проверок чисел атласа.
* `docs/CLAIMS.json` — 125 → **151** записей (n22_*…n26_*); `bb claims` — 151/151.
* `engine/bb_registry.py` — реестр расширен до 26 исследований.
* `docs/DERIVATIONS.md` — ревизия D6R (аудит №22, без молчаливой правки) + выводы D9–D12.
* `docs/GLOSSARY.md` — словарь атласа (E, even/odd, щит, s*, percentile, устройство волны…).
* `docs/ROADMAP.md` — R8 переписан по бюджету №25 (121/336/1343 потоков), добавлен R9a.
* `tests/test_atlas_studies.py` — 6 тестов; pytest — 24/24.
* Makefile — цель `studies-atlas` (№22–№26 + atlas_check).
* Движок: **18/26 pass (8 filed), 159/186 ворот, 917 файлов в манифесте, VERIFY: OK**.

### 4. Монография (часть VII + глава 25)

* `b_bridge_release/latex/monograph_{ru,en}.tex` — часть VII «Аналитический
  атлас» (главы 20–24 из atlas_{ru,en}.tex) + новая глава 25 «Лемнискатный
  аудит трека: устройство волны (№26)» с теоремами W1–W2, численным
  результатом, честной калибровкой и фигурой fig26; PDF пересобраны
  тектоником (50 и 48 страниц); оглавление, аннотация (26 исследований),
  реестровые счётчики обновлены.
* `b_bridge_release/README.md` — состояние 2026-12-14.

### 5. Атлас как часть репозитория

* `atlas/B-BRIDGE_ATLAS_{RU,EN}.md` — атлас с аддендумом v2 §8 (устройство
  волны, №26, интеграция, эррата §B4);
* `atlas/latex/atlas_{ru,en}.tex` + пересобранные PDF;
* `atlas/README.md`, `atlas/MANIFEST.sha256`.

## Как запушить

```bash
cd navier-stokes-b           # ваш рабочий клон
# распаковать ZIP поверх рабочего дерева (ZIP содержит дерево БЕЗ .git)
unzip -o navier-stokes-b_atlas-push.zip -d .
git add -A
git commit -m "atlas v2: studies No.22-26 integrated, wave device (No.26), monograph part VII + ch.25, claims 151/151"
git push origin main
```

Проверки после пуша: `make studies-atlas` (секунды), `make test` (24/24),
`cd engine && python3 bb_cli.py verify` → `VERIFY: OK`.

## Честные границы

* Стадия B №24 не исполнена (нужен DNS-прогон); предсказание s* = 0.4012 зарегистрировано.
* Проверка целостности p21u (SHA-256 протокола против текущего code/21_natural_forcing.py) — на решении автора; атлас не правил её молча (см. atlas §7.4).
* Формальный слой Lean 4 и закреплённые протоколы №1–№21 не тронуты.
