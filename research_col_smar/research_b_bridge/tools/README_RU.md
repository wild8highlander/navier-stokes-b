<div align="center">

# 🔧 `tools/` — якоря на внешние данные

### **Мост к данным, которые модуль не производит: компараторы JHTDB, офлайн по умолчанию**

[⬆ родительский README](../README_RU.md) · [English](README.md) · **Русский** · [роадмап →](../docs/ROADMAP.md)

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
