# SESSION — журнал восстановления сессии (structure map for session restore)

> Назначение: при любом обрыве сессии (контекст потерян, процесс убит,
> новая сессия с нуля) этот файл + `runstate/state.json` восстанавливают
> полную структуру работы за один просмотр. Машина читает `state.json`,
> человек — этот файл.

## Где что лежит (карта структуры)

| Путь | Что это |
|---|---|
| `verification/pipeline/run_pipeline.py` | оркестратор прогона, 14 шагов, чекпоинты |
| `verification/pipeline/steps/derive_constants.py` | канонический реестр констант, 80 знаков (mpmath) |
| `verification/pipeline/steps/lean_static_audit.py` | статический аудит Lean без тулчейна |
| шаг `S07b_lean_build` | НАСТОЯЩАЯ компиляция: `lake build` + аудит аксиом + `lake exe check`; без тулчейна — честный `executed:false` |
| `verification/pipeline/steps/crosscheck_numbers.py` | рационализация: каждый литерал в источниках выводится заново |
| `verification/pipeline/steps/map_closure.py` | замыкание карты формализации |
| `verification/pipeline/steps/make_complex_plane_figure.py` | регенерация + проверка рисунка |
| `verification/pipeline/runstate/state.json` | **авторитетный статус**: шаг/статус/хэши/время |
| `verification/pipeline/runstate/logs/*.log` | stdout/stderr каждого шага |
| `verification/pipeline/runstate/artifacts/*.json` | константы, аудиты, кроссчеки |
| `verification/lean4/docs/formalization_map.json` | находка аудита → Lean-объект → проверка → число |
| `verification/lean4/docs/AUDIT_FIXES.md` | человеческий отчёт по 6 находкам + комплексная плоскость |
| `papers/correction-b/derivation/{kirchhoff_triad,verify_capture_cycle}.py` | исполнители артефактов (JSON рядом) |

## Состояние задачи (обновляется вручную при смене фазы)

- [x] Шесть находок аудита исправлены (b=доля радиуса; топология через
      Irrational(π²); настоящие проверки вместо пустых; двойная временная
      конвенция; регистр гипотез P1–P4; дедупликация AxiomAudit).
- [x] Комплексно-плоскостное доказательство «торможение задаётся радиусом»
      (§8 CaptureCycle.lean + `assets/complex_plane_braking.png`).
- [x] Конвейер с чекпоинтами: `run_pipeline.py` S01–S13, resume по хэшам.
- [x] Рационализация: найден и исправлен дрейф числа η_b/η в docstring
      (`1.00146361` → `1.00146320`, верно 1.0014631961643…).
- [x] Полный прогон `--fresh` S01–S13: **13/13 PASS** — статусы в `state.json`
      (`python3 verification/pipeline/run_pipeline.py --status`);
      рационализация 72/72, карта 8 единиц (28 Lean-символов, 35 проверок,
      24 доказательства), чистая комната (клон+патч+внутренний прогон) — PASS.
- [x] Отчёт `docs/AUDIT_FIXES.md` дополнен разделом 7 «формализованный прогон».
- [x] Патч и zip обновлены в `../download/` шагами S11–S13 (шаги упаковки
      всегда перезапускаются — `RERUN_ALWAYS` в `run_pipeline.py`).
- [x] **Lean 4 скомпилирован НАСТОЯЩИМ тулчейном (декабрь 2026):**
      elan + `leanprover/lean4:v4.14.0` + mathlib v4.14.0 (пин
      `4bbdccd9…`, oleans через `lake exe cache get`); `lake build` — 13/13
      модулей + exe; 41 ошибка в `CaptureCycle.lean` найдена и исправлена
      (§8 `docs/AUDIT_FIXES.md`: Irrational↔Set.range, нет Real.cos_pos,
      ℂ-литералы в ofReal-форме, sqrt_mul/sqrt_eq_iff_eq_sq, R ≠ 0 в
      chordShare_eq); аудит аксиом — 93 строки, все ⊆ {propext,
      Classical.choice, Quot.sound}, без sorryAx; `lake exe check` —
      `Lean 4 type-check OK`, 272 теоремы.
- [x] Шаг `S07b_lean_build` добавлен в pipeline (артефакт
      `lean_build.json`, честный skip без тулчейна); патч теперь строится
      от `origin/main` (S11/S12) — применяется на свежем клоне;
      `.github/workflows/lean-verify.yml` — компиляция в CI при каждом push.
- [x] Причина отказа патча у пользователя выяснена: upstream main уже
      содержит все 16 файлов правок (запушены автором); патч был от старой
      базы `6cdb365`. Новый патч (S11) — только дельта поверх `34e59dc`:
      pipeline + S07b + CI + исправленная компиляцией CaptureCycle.lean.

### Эпизод 2026-12-07: «патч не применяется» — диагноз и хардненинг

- [x] **Диагноз** (`git apply --check` на свежем клоне GitHub — PASS):
      патч корректен; у пользователя клон отстал — его `origin/main` ещё
      указывает на коммит ДО пуша round-1 (`34e59dc`), поэтому файлов базы
      (`docs/AUDIT_FIXES.md`, d6bbc3f; `CaptureCycle.lean`, d6bbc3f) в его
      дереве нет → «No such file or directory», а mode 100755 — эффект FUSE
      Android (/storage/emulated/0). Лечение: `git fetch` +
      `git reset --hard origin/main` + `git clean -fd` + `git apply`.
- [x] **Репозиторий сандбокса погиб при перезапуске среды** (каталог
      опустел); восстановлен ПОЛНОСТЬЮ: свежий клон `34e59dc` + патч
      round-2 + реестр `state.json`/артефакты/логи из git-blob'ов
      предыдущей сессии (sha256 совпали) → resume-механика подтверждена
      на практике.
- [x] **Хардненинг S11**: перед генерацией патча — `git ls-remote origin`
      (live upstream), fetch при расхождении; `--full-index` в патче
      (полные blob-SHA → доступен `git apply -3` после fetch); base и
      base_source пишутся в сводку шага.
- [x] **Хардненинг S12**: чистая комната теперь клонирует НАСТОЯЩИЙ
      upstream (URL из `git remote get-url origin`), file://self-clone —
      только офлайн-фолбэк; фиксация base между S11 и S12 по SHA.
- [x] **Хардненинг S13**: zip создаётся всегда (python zipfile, без
      внешнего `zip`), полный каталог файлов + `runstate/state.json`
      (журнал сессии), без `.lake`/logs/artifacts.

## Как восстановить после обрыва

1. `python3 verification/pipeline/run_pipeline.py --status` — что уже прошло.
2. Если какой-то шаг в статусе `running`/`fail` — просто
   `python3 verification/pipeline/run_pipeline.py` (resume): завершённые шаги
   с неизменными хэшами будут пропущены, сломанный — перезапущен.
3. Лог упавшего шага: `runstate/logs/<id>.log` (полный stdout/stderr).
4. Канонические числа: `runstate/artifacts/constants.json` (80 знаков);
   никакие числа не вводятся руками — только из этого реестра.
5. Lean без тулчейна: шаг `S07b_lean_build` записывает честный
   `executed:false` (это НЕ считается проверкой). В этой среде тулчейн
   УСТАНОВЛЕН: `ELAN_HOME=/home/z/my-project/tools/elan`,
   `PATH=$ELAN_HOME/bin:$PATH`, mathlib — shallow-клон тега v4.14.0 в
   `verification/lean4/.lake/packages/mathlib` + oleans (`lake exe cache get`);
   артефакт: `runstate/artifacts/lean_build.json`. Если .lake удалён —
   восстановление: клон mathlib + `lake exe cache get` + `lake build` (см.
   RUNBOOK «Honest scope»); в CI это делает `.github/workflows/lean-verify.yml`.

## Ключевые числа (всегда из constants.json, не из головы)

b = R/P = 1/(4π+2√3) = 0.0623811941210282…; chordShare = 2√3/(4π+2√3) =
0.2160947953… = 2√3·b; торможение за цикл 0.19476033 %, за оборот
0.07638206 %; e-fold 1308.7 оборотов; остаток живого протокола 7.6128e−12;
жёсткость ствола 2.2e−16; транзит P1 = 16.0304722295 радиус ядра.
