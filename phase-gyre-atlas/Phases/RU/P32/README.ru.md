<div align="center">

<img src="../../../brand/modules/plate-32-avatar.svg" alt="plate-32" width="118"/>
<img src="graphics/animations/brake-twins_ru.gif" alt="динамические близнецы тормоза" width="62%"/>

# ⬢ Пластина Ⅴ · Динамический тормозной тест

### **№32 · русская тезка `Phases/EN/P32EN` — исполненный R13b: повёрнутое начальное условие ЭВОЛЮЦИОНИРУЕТ под закреплённым движком**

**`Δε_odd(0) = −1.80 %` · энергия сохранена `+0.11 %` · `40×` над полем шума · 11/12 ворот, `DB10` подшито**

[![Gates](https://img.shields.io/badge/ворота-11%2F12_·_DB10_подшито-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Diss](https://img.shields.io/badge/Δε_odd(0)-−1.80%25_точно_прогноз_№30-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Energy](https://img.shields.io/badge/ΔE_odd-растёт_до_+0.11%25-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![SNR](https://img.shields.io/badge/сигнал_над_шумом-40×-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Protocol](https://img.shields.io/badge/протокол-p32b_·_SHA--256-013243?style=for-the-badge&labelColor=0B0F1A)](results/p32b_dynamic_brake.json)

**Навигация:** [📜 полный текст](results/32_dynamic_brake_ru.md) · [🇬🇧 EN-зеркало](results/32_dynamic_brake.md) · [📄 протокол](results/p32b_dynamic_brake.json) · [🇬🇧 EN-пластина](../../EN/P32EN/README.md) · [Пластина Ⅵ →](../P33/README.ru.md)

</div>

---

> ### Однострочные константы атласа
>
> **`b = 1/(4π + 2√3) = 0.06238119412102824`** — универсальная поляризационная поправка
> **`θ_b = arcsin b = 0.062421723636155446 рад ≈ 3.5765°`** — фазовый угол поворота

## 🧭 Что здесь

Пластина Ⅳ измерила транспортный отклик **на уровне зонда** — поток был заморожен. Исполняется план **R13b**: повёрнутое начальное условие теперь **эволюционирует** под закреплённым P4-DNS-движком (120 шагов расширения). Это первый **динамический** тест тормоза: близнецы-эксперимент, где одинаковый поток развивает сырой (`raw±`) и декогерентный (`dec±`) контроли, а сигнатура измеряется маскированным зондом на 8 снимках. Вопрос: выживает ли тормозная сигнатура `−1.52 %` из №31 в живой эволюции, и сохраняет ли поворот точные щиты под действием нелинейной динамики.

## 🔢 Ключевые числа

| 🟦 измерение | значение | что это значит |
|---|---:|---|
| 🟩 **`Δε_odd(0)` — леджер диссипации** | **`−1.80 %`** | точно предсказание №30: при `t = 0` нечётная диссипация обнуляется щитом… |
| 🟦 **`ΔE_odd` — эволюция щита** | растёт монотонно до **`+0.11 %`** | …а затем динамика восстанавливает баланс: щит «отпускает» энергию на 0.11 % |
| 🟪 **сигнал над полем шума** | **`40×`** | тормозная сигнатура не тонет в механических флуктуациях |
| 🟦 **`ΔΠ_core_odd(0)`** | воспроизводит `−1.5 %` из №31 | транспортная сигнатура жива и в динамике |
| 🗂 **`DB10`** | подшито | «где живёт отклик» → пластине Ⅵ (№33) |

## ✅ Ворота

**11/12 пройдены, `DB10` подшито** — полный леджер: [`results/32_dynamic_brake_ru.md`](results/32_dynamic_brake_ru.md) · протокол [`results/p32b_dynamic_brake.json`](results/p32b_dynamic_brake.json).

```mermaid
flowchart TD
    A["повёрнутое НУ<br/>+ закреплённый P4-движок"] --> B["120 шагов эволюции<br/>близнецы: raw± · dec± · 8 снимков"]
    B --> C["🟩 Δε_odd(0) = −1.80 %<br/>точный прогноз №30"]
    B --> D["🟦 щит эволюционирует<br/>ΔE_odd → +0.11 %"]
    B --> E["🟪 сигнал 40× над шумом"]
    E --> F["🗂 DB10: где живёт отклик?<br/>→ пластина Ⅵ (№33)"]
    style C fill:#0d3320,stroke:#2EA043,color:#fff
    style F fill:#3a2c10,stroke:#D9A441,color:#fff
```

## 🎞 Визуальная сюита

| 🖼 артефакт | что показывает |
|---|---|
| [`animations/brake-twins_ru.gif`](graphics/animations/brake-twins_ru.gif) | близнецы в эволюции: сигнальные против декогерентных |
| [`renders/render-brake-twins_ru.png`](graphics/renders/render-brake-twins_ru.png) | 3D-рендер пары близнецов |
| [`fig32_dynamic_brake_ru.png`](graphics/fig32_dynamic_brake_ru.png) | закреплённая фигура исследования (RU) |
| [`pack-dynamical-brake_ruA.png`](graphics/pack-dynamical-brake_ruA.png) | пластина одним взглядом |
| [`pack-dynamical-brake_ruB.png`](graphics/pack-dynamical-brake_ruB.png) | леджер ворот |

## 🗂 Структура папки

| 📁 раздел | 📖 README | содержимое |
|---|---|---|
| [`code/`](code/README.ru.md) | [→](code/README.ru.md) | [`32_dynamic_brake.py`](code/32_dynamic_brake.py) — движок протокола · [`make_fig32.py`](code/make_fig32.py) — фигуры |
| [`results/`](results/README.ru.md) | [→](results/README.ru.md) | [`p32b_dynamic_brake.json`](results/p32b_dynamic_brake.json) — закреплённый протокол · [`32_dynamic_brake_ru.md`](results/32_dynamic_brake_ru.md) — полный RU-текст · [`32_dynamic_brake.md`](results/32_dynamic_brake.md) — EN-зеркало |
| [`graphics/`](graphics/README.ru.md) | [→](graphics/README.ru.md) | фигура + pack-чарты · [`animations/`](graphics/animations/README.ru.md) · [`renders/`](graphics/renders/README.ru.md) |

## ⚙️ Воспроизведение

```bash
python3 code/32_dynamic_brake.py   # протокол: 11/12 ворот, близнецы в динамике
python3 code/make_fig32.py         # закреплённая фигура + pack-чарты
```

---

<div align="center">

**Дуга атласа:** [← Ⅳ Транспортный аудит](../P31/README.ru.md) · [Ⅴ · вы здесь] → [Ⅵ Проекционная томография](../P33/README.ru.md) → … → [Ⅷ Полевые данные](../../../GYRE_Research/README.ru.md)

[⬆ Phases/RU](../README.ru.md) · [🇬🇧 EN-пластина](../../EN/P32EN/README.md) · [⬆ Атлас](../../../README.ru.md)

</div>
