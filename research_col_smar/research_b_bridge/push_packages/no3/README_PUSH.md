# Пакет самостоятельного пуша — b-bridge Research №3

Ветка **`research/no3-joint-universality`** репозитория
`wild8highlander/navier-stokes-b`, построенная **поверх**
`research/no2-b-response` (№1/№2 уже там). Пакет содержит 4 файла
(3 новых + обновлённый README) в точности в том виде, в каком они должны
лечь на ветку; целостность — по `MANIFEST.sha256`.

## Состав пакета

```
nsb_no3_push_package/
├── README_PUSH.md          ← этот файл (инструкция)
├── apply_and_push.sh       ← автоматический скрипт применения и пуша
├── PR_TEMPLATE.md          ← готовые заголовок и описание PR (англ.)
├── MANIFEST.sha256         ← SHA-256 всех файлов пакета
└── files/
    └── research_col_smar/code/python/
        ├── 03_joint_universality.md    теоремы J1–J4 + измеренные числа
        ├── 03_joint_universality.py    верификация (импортирует 02_*.py)
        ├── p3c_joint_universality.json закреплённый протокол (all_pass=true)
        └── README.md                   таблица трека дополнена строкой №3
```

## Быстрый путь (скрипт)

Требования: `git`; для автоматического создания PR — `gh`
(авторизованный). Без `gh` скрипт напечатает готовую ссылку compare.

```bash
cd nsb_no3_push_package
chmod +x apply_and_push.sh

# посмотреть, что сделает скрипт, ничего не меняя:
./apply_and_push.sh /путь/к/navier-stokes-b --dry-run

# применить и запушить:
./apply_and_push.sh /путь/к/navier-stokes-b
```

Опции: `--no-push` (только локальный коммит), `--no-pr` (не создавать PR).

Скрипт идемпотентен и безопасен:
- проверяет, что `origin` указывает на `navier-stokes-b`;
- если ветка `research/no3-joint-universality` уже есть на remote —
  переключается на неё и fast-forward'ит;
- если нет — создаёт её **от `origin/research/no2-b-response`** (важно:
  база именно №2-ветка, не main);
- копирует файлы и ставит в индекс **только эти 4 пути**;
- при совпадении дерева — коммит пропускается;
- `git push -u origin research/no3-joint-universality`;
- PR на базу `research/no2-b-response` через `gh` (или ссылка compare).

## Ручной путь (без скрипта)

```bash
cd /путь/к/navier-stokes-b

# 1. проверить целостность пакета (из каталога пакета):
sha256sum -c MANIFEST.sha256

# 2. ветка от №2:
git fetch origin research/no2-b-response
git checkout -b research/no3-joint-universality FETCH_HEAD

# 3. скопировать файлы (из каталога пакета):
cp -r files/research_col_smar /путь/к/navier-stokes-b/

# 4. закоммитить ровно эти пути:
git add research_col_smar/code/python/{03_joint_universality.py,03_joint_universality.md,p3c_joint_universality.json,README.md}
git commit -m "b-bridge No.3: joint universality of (C_s, C_K) — theorems J1-J4 (all_pass=true, pinned protocol)"

# 5. запушить и открыть PR:
git push -u origin research/no3-joint-universality
# PR (база = research/no2-b-response):
# https://github.com/wild8highlander/navier-stokes-b/compare/research/no2-b-response...research/no3-joint-universality
# заголовок и описание — из PR_TEMPLATE.md
```

## Проверка перед пушем (опционально, ~2–3 мин)

```bash
cd research_col_smar/code/python
python3 03_joint_universality.py      # -> p3c_joint_universality.json, ALL_PASS = True
```

## Состояние на момент сборки пакета

- Ветки `research/no3-joint-universality` на GitHub пока **нет**; базовая
  ветка `research/no2-b-response` существует (4 коммита, №1+№2).
- Протокол №3: 92 точки свипа (23 угла × 4 поля), J1 инверсия 6.7·10⁻¹⁶,
  β₁-отношения 1.00000002–1.00000003, экранировка Route A ≤ 0.06 %,
  `c_s^inj/C_s,A = 0.209–0.224` при θ_b, угол баланса s* = 1.21–1.38,
  разворот кубическим каналом `c₃ ≈ −0.46` — `all_pass = true`.
- PR готовыми заголовком/описанием — в `PR_TEMPLATE.md` (база PR —
  `research/no2-b-response`).
