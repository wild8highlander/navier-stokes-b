# Пакет самостоятельного пуша — b-bridge Research №1/№2

Ветка **`research/no2-b-response`** репозитория
`wild8highlander/navier-stokes-b`. Пакет содержит все 8 файлов ветки
в точности в том виде, в каком они существуют на GitHub (побайтно;
проверьте по `MANIFEST.sha256`).

## Состав пакета

```
nsb_no2_push_package/
├── README_PUSH.md          ← этот файл (инструкция)
├── apply_and_push.sh       ← автоматический скрипт применения и пуша
├── PR_TEMPLATE.md          ← готовые заголовок и описание PR (англ.)
├── MANIFEST.sha256         ← SHA-256 всех файлов пакета
└── files/                  ← сами файлы с правильной структурой путей
    └── research_col_smar/code/python/
        ├── 01_audit_kappa.py            №1: исполняемый аудит κ_S
        ├── 01_cs_moment_closure_audit.md №1: аудит моментного замыкания
        ├── 02_b_response_experiment.py   №2: численный эксперимент (all_pass=true)
        ├── 02_b_theta_response.md        №2: теория отклика B_θ
        ├── README.md                     документация трека (изменён)
        ├── p1a_kappa_audit.json          №1: закреплённый протокол
        ├── p2b_b_response.json           №2: закреплённый протокол (SHA-256 кода)
        └── sk_core_kappa.py              №1: κ_S-явное ядро master relation
```

## Быстрый путь (скрипт)

Требования: `git`; для автоматического создания PR — `gh`
(GitHub CLI, авторизованный). Без `gh` скрипт напечатает готовую
ссылку на открытие PR вручную.

```bash
cd nsb_no2_push_package
chmod +x apply_and_push.sh

# посмотреть, что сделает скрипт, ничего не меняя:
./apply_and_push.sh /путь/к/navier-stokes-b --dry-run

# применить и запушить:
./apply_and_push.sh /путь/к/navier-stokes-b
```

Опции: `--no-push` (только локальный коммит), `--no-pr` (не создавать PR).

Скрипт идемпотентен и безопасен:
- проверяет, что `origin` указывает на `navier-stokes-b`;
- если ветка уже есть на remote — переключается на неё и
  fast-forward'ит к remote-состоянию;
- если ветки нет — создаёт её от `origin/main`;
- копирует файлы, ставит в индекс **только эти 8 путей** (ничего
  лишнего из рабочего дерева не попадёт в коммит);
- если рабочее дерево уже совпадает с пакетом — коммит пропускается;
- делает `git push -u origin research/no2-b-response`;
- создаёт PR через `gh` (или печатает ссылку compare).

## Ручной путь (без скрипта)

```bash
cd /путь/к/navier-stokes-b

# 1. проверить целостность пакета (из каталога пакета):
sha256sum -c MANIFEST.sha256

# 2. ветка (она уже существует на GitHub):
git fetch origin
git checkout research/no2-b-response   # или: git checkout -b research/no2-b-response origin/main

# 3. скопировать файлы (из каталога пакета):
cp -r files/research_col_smar /путь/к/navier-stokes-b/

# 4. закоммитить ровно эти пути:
git add research_col_smar/code/python/{01_audit_kappa.py,01_cs_moment_closure_audit.md,02_b_response_experiment.py,02_b_theta_response.md,README.md,p1a_kappa_audit.json,p2b_b_response.json,sk_core_kappa.py}
git commit -m "b-bridge No.1/No.2: kappa_S closure audit + B_theta response theory (all_pass=true, pinned protocol)"

# 5. запушить и открыть PR:
git push -u origin research/no2-b-response
# PR: https://github.com/wild8highlander/navier-stokes-b/compare/main...research/no2-b-response
#     заголовок и описание — из PR_TEMPLATE.md
```

## Состояние на момент сборки пакета

- Ветка `research/no2-b-response` **уже существует на GitHub** (4 коммита
  от 2026-12-10, автор `Isaev <aslan08_05@mail.ru>`): `8b5e013` (README),
  `b19168f` (теория), `ec2a2da` (эксперимент), `e6bbd12` (протокол).
- Все 8 файлов пакета побайтно совпадают с файлами ветки — пуш с их
  использованием будет no-op («Everything up-to-date»); пакет полезен как
  эталон для восстановления ветки, для клона на другой машине и для
  открытия PR.
- На момент сборки **PR для ветки не открыт**; готовые заголовок и
  описание — в `PR_TEMPLATE.md`.
- Протокол №2: сетка 48³, seed 20261210, `s ∈ {±1,±2,±3}·b` +
  пробы `{±0.002, ±0.01, ±0.03}`, `all_pass = true`; нечётность
  третьих порядков подтверждена до 3·10⁻⁸ относительных, чётный сектор
  (Δκ_S/κ_S ≤ 0.32 % ⇒ ΔC_s/C_s ≤ 0.16 % по маршруту A).
