<div align="center">

# 🎨 `brand/` — фирменные материалы атласа Phase-Gyre

### **Логотип · аватар · анимированный герой · спиннер гиры · 8 сенсорных панелей — вся визуальная система атласа в одном месте**

[![Assets](https://img.shields.io/badge/артефакты-9_брендовых_+_8_сенсорных-0B0F1A?style=for-the-badge&labelColor=0B0F1A)](#-инвентарь)
[![Sensors](https://img.shields.io/badge/датчики-4_deck_×_RU/EN-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-сенсорные-панели)
[![Bilingual](https://img.shields.io/badge/языки-RU_·_EN-3776AB?style=for-the-badge&labelColor=0B0F1A)](#-english)

</div>

---

## 🧭 Инвентарь

| Файл | Что это | Где используется |
|---|---|---|
| [`phase-gyre-atlas-logo.svg`](phase-gyre-atlas-logo.svg) | логотип: пять дуг пластин вокруг золотой гиры | шапки документов |
| [`phase-gyre-atlas-hero.svg`](phase-gyre-atlas-hero.svg) | широкий герой-баннер | [корневой README](../README.md) |
| [`phase-gyre-atlas-avatar.svg`](phase-gyre-atlas-avatar.svg) | квадратный аватар (иконка репо) | аватар репозитория |
| [`gyre-spinner.gif`](gyre-spinner.gif) | анимированный спиннер: клин фазы θ бежит по дугам пластин | [README §5](../README.md#5-the-gallery) |
| [`avatar-512.png`](avatar-512.png) | аватар 512×512 (PNG-экспорт) | соцсети/OG-картинки |
| [`sensors/deck_phases_{ru,en}.png`](sensors/deck_phases_ru.png) | сенсорная панель пластин: реестр 74 ворот в донатах | [Phases](../Phases/README.md), [RU/P33](../Phases/RU/P33/README_ru.md) |
| [`sensors/deck_cyclone_{ru,en}.png`](sensors/deck_cyclone_ru.png) | датчики BKM-тормоза циклона: подавление I_BKM, цена R_ε | [Cyclone_3D_lab](../Cyclone_3D_lab/README.md) |
| [`sensors/deck_gyre_{ru,en}.png`](sensors/deck_gyre_ru.png) | датчики полевой экспедиции: штормы, буи, 175 лет | [GYRE_Research](../GYRE_Research/README.md) |
| [`sensors/deck_bkm_{ru,en}.png`](sensors/deck_bkm_ru.png) | датчики интеграла БКМ: I_BKM, Ω_peak, кики тормоза | [Pulsed_BKM_study](../Pulsed_BKM_study/README.md) |

## 🌈 Палитра

| Токен | HEX | Роль |
|---|---|---|
| `BB_DEEP` | `#16324F` | основной текст, тёмные заголовки |
| `BB_TEAL` | `#0E6E6E` | Пластина Ⅱ, точные щиты |
| `BB_VIO` | `#54318C` | Пластина Ⅲ, реальный каскад |
| `BB_AMB` | `#8A4B08` | Пластина Ⅳ, транспорт |
| `BB_RED` | `#9B2C2C` | Пластина Ⅴ, тормоз; подшитые ворота |
| `SKY` | `#38BDF8` | Пластина Ⅰ; ссылки |
| `GOLD` | `#F7B733` | гира; нечётные каналы |
| `GREEN` | `#2EA043` | PASS-ворота; пульсный режим |
| `P6` | `#0B7285` | Пластина Ⅵ (№33) |
| `P7` | `#862E9C` | Пластина Ⅶ (№34) |

Шрифт всех диаграмм — **DejaVu Sans** (кириллица + математика без подмен).

## 🖥 Сенсорные панели

Каждый deck рисуется скриптами папок **только из закреплённых данных** —
никаких декоративных чисел:

```mermaid
flowchart LR
    P1["pinned protocols<br/>(Phases/*/results/*.json)"] --> G1["deck_phases"]
    P2["dns_summary.json<br/>(Cyclone_3D_lab)"] --> G2["deck_cyclone"]
    P3["real_gyre_summary.json<br/>(GYRE_Research)"] --> G3["deck_gyre"]
    P4["v2_pulsed_summary.csv<br/>(Pulsed_BKM_study)"] --> G4["deck_bkm"]
    G1 & G2 & G3 & G4 --> S["brand/sensors/*_{ru,en}.png"]
```

Правило то же, что и для всей визуальной системы: **каждое нарисованное
число — из закреплённого протокола**.

---

<!-- #################### ENGLISH #################### -->

<div align="center">

## 🇬🇧 English

# 🎨 `brand/` — the Phase-Gyre Atlas brand kit

### **Logo · avatar · animated hero · gyre spinner · 8 sensor decks — the atlas's whole visual system in one folder**

</div>

**Inventory.** [`phase-gyre-atlas-logo.svg`](phase-gyre-atlas-logo.svg) (the
five plate arcs around the golden gyre) · [`phase-gyre-atlas-hero.svg`](phase-gyre-atlas-hero.svg)
(the wide banner on the [root README](../README.md)) ·
[`phase-gyre-atlas-avatar.svg`](phase-gyre-atlas-avatar.svg) + [`avatar-512.png`](avatar-512.png)
(the repository icon) · [`gyre-spinner.gif`](gyre-spinner.gif) (the animated
emblem: the phase wedge θ sweeping the plate arcs).

**The sensor decks.** [`sensors/`](sensors/) carries four control-room panels,
each in RU and EN (`deck_{phases,cyclone,gyre,bkm}_{ru,en}.png`). Every gauge
is drawn **from the pinned data files only** — the plate protocols, the
cyclone `dns_summary.json`, the gyre `real_gyre_summary.json`, the BKM
`v2_pulsed_summary.csv`. Same rule as the whole visual suite: *every drawn
number is the pinned protocol's.*

**Palette.** `BB_DEEP #16324F` (deep navy) · `BB_TEAL #0E6E6E` · `BB_VIO #54318C` ·
`BB_AMB #8A4B08` · `BB_RED #9B2C2C` · `SKY #38BDF8` · `GOLD #F7B733` ·
`GREEN #2EA043` · Plate Ⅵ `#0B7285` · Plate Ⅶ `#862E9C`. All charts use
**DejaVu Sans** (Cyrillic + math, no font substitution).

<div align="center">

**[↑ Атлас](../README.md)** · [📜 MANIFEST](../MANIFEST.md)

</div>
