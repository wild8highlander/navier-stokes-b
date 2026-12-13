<div align="center">

# 🔧 `tools/` — якоря на внешние данные

### **Мост к данным, которые модуль не производит: компараторы JHTDB, офлайн по умолчанию**

[⬆ родительский README](../README.ru.md) · [English](README.md) · **Русский** · [роадмап →](../docs/ROADMAP.md)

[![Scripts](https://img.shields.io/badge/скриптов-1-3776AB?style=flat-square&labelColor=0B0F1A)](#jhtdb_comparepy)
[![Network](https://img.shields.io/badge/сеть-офлайн_по_умолчанию-3FB950?style=flat-square&labelColor=0B0F1A)](#jhtdb_comparepy)
[![Protocols](https://img.shields.io/badge/протоколы-не_изменяются-3FB950?style=flat-square&labelColor=0B0F1A)](#jhtdb_comparepy)

</div>

---

## `jhtdb_compare.py` — якорь на внешний референс (ROADMAP R9)

Сравнивает измеренные спектры/статистики модуля с **JHTDB**-референсом
(Johns Hopkins Turbulence Database).

**Инструмент никогда не встраивает и не запрашивает токен JHTDB.**
Пользователь сам экспортирует референсные данные (например, энергетический
спектр и градиентные статистики `isotropic1024coarse`) в CSV:

```text
k,E_k            шелловый спектр (k в единицах бокса, E(k) на массу)
```

плюс, опционально: `Re_lambda`, `skewness_dudx`, `kholmyanskaya` …

```bash
# с референсным набором
python tools/jhtdb_compare.py --ref путь/к/jhtdb_spectrum.csv

# офлайн-режим отчёта (без аргументов): печатает собственную измеренную
# кривую модуля и рецепт сравнения, код выхода 0
python tools/jhtdb_compare.py
```

**Правила честности этой папки:**

* читает `data/p13m_resolution_96.json` и `data/p12l_stream_extension.json`
  — только чтение;
* **никогда** не изменяет закреплённый протокол — сравнение это отчёт;
* не касается сети; скачивание с токеном JHTDB — шаг пользователя вне
  этого модуля.

---

## `build_release.py` — конвейер сборки бандла одной командой (v4.2+)

Порядок шагов: `verify → docx → pptx → polish_docx → polish_pptx → pdf → scrub → latex`.
Требования: `python-docx`, `python-pptx`, `pikepdf`, LibreOffice (`soffice`),
`tectonic` для четырёх LaTeX-PDF.

### Скрипты конвейера

| Скрипт | Назначение |
|---|---|
| `patch_release_docx.py` | вставляет главы №20/№21 и статистику v4.2 (идемпотентно) |
| `patch_release_pptx.py` | вставляет два слайда R7 и колофон v4.2 (идемпотентно) |
| `polish_release_docx.py` | **v3** — редакторская полировка docx: цветные титульные плашки боксов-утверждений, autofit таблиц + зебра + повтор шапки + запрет разрыва строк, колонтитул `v4.2`, красные строки абзацев, удаление артефактов Word, обновление устаревших штампов обложки |
| `polish_release_pptx.py` | **v3** — свойства документов колод: автор `wild8highlander`, корректные заголовки, без следов инструментов |
| `scrub_pdf_metadata.py` | **v3** — нейтральные DocInfo + XMP у каждого PDF бандла |
| `gen_release_latex.py` | **v3** — пересобирает `latex/*.tex` из финальных мастеров: академический титул (двойная рамка, ссылка на репозиторий, лицензия IPL-RP-1.0), колонтитулы (глава слева / номер справа), пять цветных разрывных окружений-утверждений `tcolorbox`, цветные квадратные маркеры списков, длинные таблицы `xltabular`, настоящие выключные формулы, колоды Beamer с титульным и колофонным кадрами |

Все шаги полировки и зачистки идемпотентны и безопасны для повторного запуска.
