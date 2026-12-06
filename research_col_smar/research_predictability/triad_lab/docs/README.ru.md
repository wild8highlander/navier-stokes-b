<div align="center">

# 🗐 docs/ — теория forge-слоя (P7 METHODFORGE)

### **Двухъязычные документы: полный вывод генератора методов GENA и методов F01–F14**

[![RU](https://img.shields.io/badge/методforge_theory_RU-40_КБ-0969DA?style=flat-square)](#methodforge_theory_RUmd)
[![EN](https://img.shields.io/badge/methodforge_theory_EN-27_КБ-0969DA?style=flat-square)](#methodforge_theory_ENmd)

[⬅ README лаборатории](../README.md) · [⚒ forge](../forge/README.md) · [📐 theory](../theory/README.md)

</div>

---

## 📄 Состав папки

| файл | язык | объём | о чём |
|---|---|---|---|
| [methodforge_theory_RU.md](methodforge_theory_RU.md) | русский | 40 КБ (~490 строк) | полный документ: метододвигатель P7, все разделы §0–§9 |
| [methodforge_theory_EN.md](methodforge_theory_EN.md) | английский | 27 КБ | тот же документ на английском (структура зеркальна) |

Оба документа соответствуют модулю [forge/p7_methodforge.py](../forge/p7_methodforge.py)
(версия 2.0.0-forge) и протоколу [forge/methodforge_protocol.json](../forge/methodforge_protocol.json):
все числа в документах пересчитываются модулем или зафиксированы в протоколе.

---

<a id="methodforge_theory_RUmd"></a>

## 🇷🇺 methodforge_theory_RU.md — карта разделов

| раздел | содержание |
|---|---|
| **§0. Что это за документ** | дисциплина TRX-13 → P7: «скан — теория», off-тесты, DENSIFY, два регистра, аудит регистрации |
| **§1. Пять операций метододвигателя (GENA)** | O1 LIMIT · O2 OFF-TEST · O3 DENSIFY · O4 COUPLE · O5 CONVEXIFY — таблица операций с примерами; ценз V44 (каждая операция ≥ 2 метода); честная рамка новизны |
| **§2. Слой ROST-FORGE** | §2.1 барьерная спектроскопия (F01, V45): уравнение M1 √C_K·ξ^(2/3)·e^(−βξ²) = ξ², универсальная ξ\* = 0.5945025 (разброс 3.3e-16); §2.2 спектр Π(k) (F02–F03, V46–V47); далее DNS-фронт и вентиль (F04–F06) |
| **§3. Слой MERA-FORGE** | контроллер spread-skill (F07/F08), ось качества зонда (F09), дрейф CAPE 2-го порядка (F10), сцепка CRPS→ценность (F11) |
| **§4. Слой ANTIGRAD-FORGE** | закон неоднородных потерь — «налог Дженсена на посев» (F12), свип семейств правдоподобия (F13), теорема бюджета (F14) |
| **§5. Метагейты генератора** | V43 (реестр полон и исполним), V44 (перепись операций) |
| **§6. Аудит регистрации** | каждый опровергнутый черновик проверки цитируется (например, монотонный черновик F11, фальсифицированный сканом) |
| **§7. Протокол и воспроизводимость** | JSON-протокол, seed, сетки, как перегенерировать |
| **§8. Ограничения** | что осталось provisional, где DNS-контекст |
| **§9. Ссылки** | литература: Murphy 1977, Richardson 2000, Hersbach 2000, Talagrand & Vautard 1997, TRX-13, P6 |

---

<a id="methodforge_theory_ENmd"></a>

## 🇬🇧 methodforge_theory_EN.md — краткая карта

Английская версия структурирована зеркально (§0–§9), поэтому сюда — только отличия и
якоря: разделы носят те же заголовки («The five GENA operations», «ROST-FORGE layer»,
«MERA-FORGE layer», «ANTIGRAD-FORGE layer», «Meta-gates», «Registration audit»,
«Protocol & reproducibility», «Limitations», «References»); формулы M1, Π(k), η(s) и
таблицы полос идентичны дословно.

---

## 🔗 Как документы связаны с остальным

```text
docs/methodforge_theory_RU.md ──описывает──▶ forge/p7_methodforge.py
                │                                   │
                │ проверяется                        │ проверяется
                ▼                                   ▼
      forge/methodforge_protocol.json      гейты V43–V58 (+ крюк L13 лаборатории)
```

- числа §2–§4 = измерения, которые пересчитывает `python3 forge/p7_methodforge.py --self-test`;
- полосы методов = строки `"band"` реестра `METHODS` модуля;
- протокол = [methodforge_protocol.json](../forge/methodforge_protocol.json) (перезаписывается при `--self-test --protocol ...`);
- смежная теория (без forge): [../theory/unified_theory_RU.md](../theory/unified_theory_RU.md).

<div align="center">

**2 документа · 2 языка · 1 модуль · 0 расхождений чисел**

[⬅ README лаборатории](../README.md) · [⚒ forge](../forge/README.md) · [📐 theory](../theory/README.md)

</div>
