# Пакет самостоятельного пуша — b-bridge Research №4

Ветка **`research/no4-dns-functional`** репозитория
`wild8highlander/navier-stokes-b`, построенная **поверх**
`research/no3-joint-universality`.

⚠️ **Порядок обязателен:** сначала примените пакет №3
(`nsb_no3_push_package/apply_and_push.sh`) — он создаёт базовую ветку
`research/no3-joint-universality`; затем этот пакет. Скрипт №4
останавливается с понятной ошибкой, если базовой ветки на remote ещё нет.
Пакет №4 содержит 4 файла (3 новых + обновлённый README), целостность —
по `MANIFEST.sha256`.

## Состав пакета

```
nsb_no4_push_package/
├── README_PUSH.md          ← этот файл (инструкция)
├── apply_and_push.sh       ← автоматический скрипт применения и пуша
├── PR_TEMPLATE.md          ← готовые заголовок и описание PR (англ.)
├── MANIFEST.sha256         ← SHA-256 всех файлов пакета
└── files/
    └── research_col_smar/code/python/
        ├── 04_dns_unified_functional.md    теоремы T-D0..T-D4 + числа DNS
        ├── 04_dns_unified_functional.py    измерение (~7 мин, детерминировано)
        ├── p4d_dns_functional.json         закреплённый протокол (all_pass=true)
        └── README.md                       таблица трека дополнена строкой №4
```

## Быстрый путь (скрипт)

```bash
cd nsb_no4_push_package
chmod +x apply_and_push.sh

# посмотреть, что сделает скрипт, ничего не меняя:
./apply_and_push.sh /путь/к/navier-stokes-b --dry-run

# применить и запушить:
./apply_and_push.sh /путь/к/navier-stokes-b
```

Опции: `--no-push` (только локальный коммит), `--no-pr` (не создавать PR).

Скрипт идемпотентен и безопасен:
- проверяет, что `origin` указывает на `navier-stokes-b`;
- требует наличия базовой ветки `research/no3-joint-universality`
  (если её нет — останавливается до применения пакета №3);
- если ветка `research/no4-dns-functional` уже есть на remote —
  переключается на неё и fast-forward'ит;
- если нет — создаёт её **от `origin/research/no3-joint-universality`**;
- копирует файлы и ставит в индекс **только эти 4 пути**;
- при совпадении дерева — коммит пропускается;
- `git push -u origin research/no4-dns-functional`;
- PR на базу `research/no3-joint-universality` через `gh` (или ссылка
  compare).

## Ручной путь (без скрипта)

```bash
cd /путь/к/navier-stokes-b

# 0. база: ветка №3 должна существовать (пакет №3), затем:
sha256sum -c MANIFEST.sha256          # из каталога пакета
git fetch origin research/no3-joint-universality
git checkout -b research/no4-dns-functional FETCH_HEAD

# скопировать файлы (из каталога пакета):
cp -r files/research_col_smar /путь/к/navier-stokes-b/

git add research_col_smar/code/python/{04_dns_unified_functional.py,04_dns_unified_functional.md,p4d_dns_functional.json,README.md}
git commit -m "b-bridge No.4: the unified functional on P4 DNS — response coefficients of a real cascade, O(1) b-shift of the Germano numerator (all_pass=true, pinned protocol)"
git push -u origin research/no4-dns-functional
# PR (база = research/no3-joint-universality):
# https://github.com/wild8highlander/navier-stokes-b/compare/research/no3-joint-universality...research/no4-dns-functional
```

## Проверка перед пушем (опционально, ~7 мин)

```bash
cd research_col_smar/code/python
python3 04_dns_unified_functional.py   # -> p4d_dns_functional.json, ALL_PASS = True
```

## Состояние на момент сборки пакета

- Ветки `research/no4-dns-functional` на GitHub нет; база — пакет №3
  (`research/no3-joint-universality`, применять первым).
- Протокол №4: детерминизм коммитнутого P4 — бит-в-бит (0.0e+00);
  линейный отклик на реальном каскаде до 4·10⁻⁵; `b·N⁽¹⁾/N_G(0)` =
  1.08–1.13 (O(1)-сдвиг форвард-знака); экранировка κ_S ≤ 7·10⁻⁵;
  Route B `C_s^B = 0.0334–0.0347`, `C_K-implied ≈ 11.7–12.4`;
  наклон полосы 4–9 = −3.35 (нет инерциального диапазона на 48³ —
  задокументировано как ограничение разрешения); расхождение с
  `p4_run.log` задокументировано (`T-D0_log_mismatch`) — `all_pass = true`.
- PR готовыми заголовком/описанием — в `PR_TEMPLATE.md` (база PR —
  `research/no3-joint-universality`).
