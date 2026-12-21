<div align="center">

<img src="../../../brand/modules/plate-30-avatar.svg" alt="plate-30" width="118"/>
<img src="graphics/animations/real-cascade-turbulence.gif" alt="реальный каскад под поворотом" width="62%"/>

# ⬢ Пластина Ⅲ · Спектр отклика на реальном каскаде

### **№30 · русская тезка `Phases/EN/P30EN` — точные щиты выживают в реальной турбулентности, а почти-щит энстрофии ЛОМАЕТСЯ**

**`Ω₁/Ω₀ = −0.289` на 24/24 снимках · разделение фиксированных точек `35.4 % / 64.6 %` · 11/11 ворот пройдены · прогон ~7 мин**

[![Gates](https://img.shields.io/badge/ворота-11%2F11_PASS-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Survives](https://img.shields.io/badge/точные_щиты-ВЫЖИВАЮТ_·_10⁻¹⁵-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Breaks](https://img.shields.io/badge/почти--щит_энстрофии-ЛОМАЕТСЯ_·_−0.289-9B2C2C?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Split](https://img.shields.io/badge/фикс.точки-35.4%25_%2F_64.6%25-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Protocol](https://img.shields.io/badge/протокол-p30z_·_SHA--256_источников-013243?style=for-the-badge&labelColor=0B0F1A)](results/p30z_dns_response_spectrum.json)

**Навигация:** [📜 полный текст](results/30_dns_response_spectrum_ru.md) · [🇬🇧 EN-зеркало](results/30_dns_response_spectrum.md) · [📄 протокол](results/p30z_dns_response_spectrum.json) · [🇬🇧 EN-пластина](../../EN/P30EN/README.md) · [Пластина Ⅳ →](../P31/README.ru.md)

</div>

---

> ### Однострочные константы атласа
>
> **`b = 1/(4π + 2√3) = 0.06238119412102824`** — универсальная поляризационная поправка
> **`θ_b = arcsin b = 0.062421723636155446 рад ≈ 3.5765°`** — фазовый угол поворота

## 🧭 Что здесь

Пластина Ⅰ измерила спектр отклика на аналитических полях. Но аналитические поля не турбулентны. Это исследование применяет **тот же спектр к реальному каскаду**: 24 стационарных снимка закреплённого P4-DNS (`48³`, seed 424242, воспроизводится побитово — DNS-протокол №4), сырой поворот Родрига вокруг локальной завихренности, измерение всех инвариантов на каждом снимке. Вопрос: **выживают ли точные щиты в реальной турбулентности — и что происходит с почти-щитом энстрофии, когда поле — реальное?** Если бы щиты были универсальны, разделение маршрутов `O(b)`/`O(b²)` исчезло бы.

## 🔢 Ключевые числа

| 🟦 вердикт | измерение | что это значит |
|---|---:|---|
| 🟩 **энергетический щит ВЫЖИВАЕТ** | точность `10⁻¹⁵`-уровня на всех 24 снимках | изометрия не зависит от поля — даже в реальной турбулентности |
| 🟩 **спиральный щит (1-й порядок) ВЫЖИВАЕТ** | `H₁` на уровне шумов округления | первый порядок по `b` по-прежнему нулевой |
| 🟥 **почти-щит энстрофии ЛОМАЕТСЯ** | **`Ω₁/Ω₀ = −0.289`** на **24/24** снимках | `2.3·10⁻⁶` на гауссовом поле (№28) → `−0.289` в реальном каскаде: **пять порядков пробоя** |
| 🟦 разделение фиксированных точек | **`35.4 % / 64.6 %`** | снимки разделяются между двумя фиксированными точками отклика |
| 🟪 знак стабилен | отрицательный на 24/24 | отклик — не шум, а систематический эффект |

## ✅ Ворота

**11/11 пройдены** — полный леджер: [`results/30_dns_response_spectrum_ru.md`](results/30_dns_response_spectrum_ru.md) · протокол [`results/p30z_dns_response_spectrum.json`](results/p30z_dns_response_spectrum.json) (пишется скриптом со SHA-256 источников).

```mermaid
flowchart TD
    A["закреплённый P4-DNS<br/>48³ · seed 424242 · 24 снимка"] --> B["сырой поворот B_θ<br/>вокруг локальной ω̂"]
    B --> C["🟩 точные щиты<br/>ВЫЖИВАЮТ"]
    B --> D["🟥 почти-щит энстрофии<br/>ЛОМАЕТСЯ: −0.289"]
    D --> E["вердикт: разделение O(b)/O(b²)<br/>реально — щиты не универсальны"]
    style C fill:#0d3320,stroke:#2EA043,color:#fff
    style D fill:#3d1515,stroke:#9B2C2C,color:#fff
```

## 🎞 Визуальная сюита

| 🖼 артефакт | что показывает |
|---|---|
| [`animations/real-cascade-turbulence.gif`](graphics/animations/real-cascade-turbulence.gif) | живой каскад под поворотом: щиты и пробой в движении |
| [`renders/render-real-cascade.png`](graphics/renders/render-real-cascade.png) | 3D-рендер каскадного поля |
| [`fig30_dns_response_spectrum_ru.png`](graphics/fig30_dns_response_spectrum_ru.png) | закреплённая фигура исследования (RU) |
| [`pack-real-cascade_ruA.png`](graphics/pack-real-cascade_ruA.png) | пластина одним взглядом |
| [`pack-real-cascade_ruB.png`](graphics/pack-real-cascade_ruB.png) | леджер 11 ворот |

## 🗂 Структура папки

| 📁 раздел | 📖 README | содержимое |
|---|---|---|
| [`code/`](code/README.ru.md) | [→](code/README.ru.md) | [`30_dns_response_spectrum.py`](code/30_dns_response_spectrum.py) — движок протокола · [`make_fig30.py`](code/make_fig30.py) — фигуры |
| [`results/`](results/README.ru.md) | [→](results/README.ru.md) | [`p30z_dns_response_spectrum.json`](results/p30z_dns_response_spectrum.json) — закреплённый протокол · [`30_dns_response_spectrum_ru.md`](results/30_dns_response_spectrum_ru.md) — полный RU-текст · [`30_dns_response_spectrum.md`](results/30_dns_response_spectrum.md) — EN-зеркало |
| [`graphics/`](graphics/README.ru.md) | [→](graphics/README.ru.md) | фигура + pack-чарты · [`animations/`](graphics/animations/README.ru.md) · [`renders/`](graphics/renders/README.ru.md) |

## ⚙️ Воспроизведение

```bash
python3 code/30_dns_response_spectrum.py   # протокол: 11/11 ворот, ~7 мин
python3 code/make_fig30.py                 # закреплённая фигура + pack-чарты
```

---

<div align="center">

**Дуга атласа:** [← Ⅱ Кручение Френе](../P29/README.ru.md) · [Ⅲ · вы здесь] → [Ⅳ Транспортный аудит](../P31/README.ru.md) → … → [Ⅷ Полевые данные](../../../GYRE_Research/README.ru.md)

[⬆ Phases/RU](../README.ru.md) · [🇬🇧 EN-пластина](../../EN/P30EN/README.md) · [⬆ Атлас](../../../README.ru.md)

</div>
