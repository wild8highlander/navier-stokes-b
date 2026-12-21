<div align="center">

<img src="../../../brand/modules/plate-31-avatar.svg" alt="plate-31" width="118"/>
<img src="graphics/animations/response-surface_ru.gif" alt="поверхность транспортного отклика" width="62%"/>

# ⬢ Пластина Ⅳ · Транспортный аудит фазового поворота

### **№31 · русская тезка `Phases/EN/P31EN` — куда девается энергия: поток в ядре `−1.52 %` при `θ_b`, нечётный и со знаком тормоза**

**10/10 ворот пройдены · конвенции коэффициентов №30 подтверждены · тот же закреплённый каскад**

[![Gates](https://img.shields.io/badge/ворота-10%2F10_PASS-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Core](https://img.shields.io/badge/поток_в_ядре-−1.52%25_при_θ_b-9B2C2C?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Odd](https://img.shields.io/badge/знак-нечётный_·_24%2F24_отрицат.-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Band](https://img.shields.io/badge/разброс-[−1.66,_−1.39]%25-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Protocol](https://img.shields.io/badge/протокол-p31a_·_SHA--256-013243?style=for-the-badge&labelColor=0B0F1A)](results/p31a_transport_audit.json)

**Навигация:** [📜 полный текст](results/31_transport_audit_ru.md) · [🇬🇧 EN-зеркало](results/31_transport_audit.md) · [📄 протокол](results/p31a_transport_audit.json) · [🇬🇧 EN-пластина](../../EN/P31EN/README.md) · [Пластина Ⅴ →](../P32/README.ru.md)

</div>

---

> ### Однострочные константы атласа
>
> **`b = 1/(4π + 2√3) = 0.06238119412102824`** — универсальная поляризационная поправка
> **`θ_b = arcsin b = 0.062421723636155446 рад ≈ 3.5765°`** — фазовый угол поворота

## 🧭 Что здесь

Пластина Ⅲ показала, **что** ломается (почти-щит энстрофии), но не **куда** девается энергия. Это исследование — транспортный аудит: тот же закреплённый каскад (24 снимка P4-DNS `48³`), тот же сырой поворот, но теперь измеряются **бюджеты**: спектральный поток `Π(k)` по волновым числам, диссипация по масштабам, энергетический баланс до/после поворота. Вопрос: где именно в спектре поворот изымает (или добавляет) энергию — и каков знак эффекта.

## 🔢 Ключевые числа

| 🟦 измерение | значение | ворота |
|---|---:|---|
| 🟩 **точные щиты** | энергия на уровне `10⁻¹⁵` на 24/24 | транспортный аудит подтверждает №30 |
| 🟥 **поток в ядре (инерционный диапазон)** | **`−1.52 %` при `θ_b`** — полоса `Π₀ ≥ 0.4·max`, `kc ≈ 2–11` | TN6 |
| 🟦 **знак** | **нечётный, отрицательный 24/24** — разброс `[−1.66, −1.39] %` | TN6 |
| 🟦 сходимость конвенций с №30 | коэффициенты согласованы в полосе ворот 5 % | TN-группа |
| 🟪 перераспределение по масштабам | изъятие сосредоточено в инерционном ядре | леджер |

## ✅ Ворота

**10/10 пройдены** — полный леджер: [`results/31_transport_audit_ru.md`](results/31_transport_audit_ru.md) · протокол [`results/p31a_transport_audit.json`](results/p31a_transport_audit.json).

```mermaid
flowchart LR
    A["закреплённый каскад<br/>24 снимка P4-DNS 48³"] --> B["транспортный аудит:<br/>Π(k) · диссипация · балансы"]
    B --> C["🟩 щиты держатся<br/>энергия точная"]
    B --> D["🟥 поток в ядре −1.52 %<br/>нечётный · 24/24 отрицат."]
    D --> E["знак = тормозной<br/>поворот изымает энергию<br/>из инерционного ядра"]
    style C fill:#0d3320,stroke:#2EA043,color:#fff
    style D fill:#3d1515,stroke:#9B2C2C,color:#fff
```

## 🎞 Визуальная сюита

| 🖼 артефакт | что показывает |
|---|---|
| [`animations/response-surface_ru.gif`](graphics/animations/response-surface_ru.gif) | поверхность транспортного отклика по `k` и `θ` |
| [`renders/render-response-surface_ru.png`](graphics/renders/render-response-surface_ru.png) | 3D-рендер поверхности отклика |
| [`fig31_transport_audit_ru.png`](graphics/fig31_transport_audit_ru.png) | закреплённая фигура исследования (RU) |
| [`pack-transport-audit_ruA.png`](graphics/pack-transport-audit_ruA.png) | пластина одним взглядом |
| [`pack-transport-audit_ruB.png`](graphics/pack-transport-audit_ruB.png) | леджер 10 ворот |

## 🗂 Структура папки

| 📁 раздел | 📖 README | содержимое |
|---|---|---|
| [`code/`](code/README.ru.md) | [→](code/README.ru.md) | [`31_transport_audit.py`](code/31_transport_audit.py) — движок протокола · [`make_fig31.py`](code/make_fig31.py) — фигуры |
| [`results/`](results/README.ru.md) | [→](results/README.ru.md) | [`p31a_transport_audit.json`](results/p31a_transport_audit.json) — закреплённый протокол · [`31_transport_audit_ru.md`](results/31_transport_audit_ru.md) — полный RU-текст · [`31_transport_audit.md`](results/31_transport_audit.md) — EN-зеркало |
| [`graphics/`](graphics/README.ru.md) | [→](graphics/README.ru.md) | фигура + pack-чарты · [`animations/`](graphics/animations/README.ru.md) · [`renders/`](graphics/renders/README.ru.md) |

## ⚙️ Воспроизведение

```bash
python3 code/31_transport_audit.py   # протокол: 10/10 ворот
python3 code/make_fig31.py           # закреплённая фигура + pack-чарты
```

---

<div align="center">

**Дуга атласа:** [← Ⅲ Реальный каскад](../P30/README.ru.md) · [Ⅳ · вы здесь] → [Ⅴ Динамический тормоз](../P32/README.ru.md) → … → [Ⅷ Полевые данные](../../../GYRE_Research/README.ru.md)

[⬆ Phases/RU](../README.ru.md) · [🇬🇧 EN-пластина](../../EN/P31EN/README.md) · [⬆ Атлас](../../../README.ru.md)

</div>
