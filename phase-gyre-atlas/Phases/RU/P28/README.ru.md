<div align="center">

<img src="../../../brand/modules/plate-28-avatar.svg" alt="plate-28" width="118"/>
<img src="graphics/animations/field-taylor-green.gif" alt="поле Taylor–Green под поворотом" width="62%"/>

# ⬢ Пластина Ⅰ · Спектр отклика фазового поворота

### **№28 · русская тезка `Phases/EN/P28EN` — два точных щита, один почти-щит и один кубический канал: геометрический аудит самого оператора `B_θ`**

**14/14 ворот пройдены · один детерминированный прогон · побитовая воспроизводимость**

[![Gates](https://img.shields.io/badge/ворота-14%2F14_PASS-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-ворота)
[![Shield](https://img.shields.io/badge/энергия-щит_точный_·_9.0·10⁻¹⁶-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Near](https://img.shields.io/badge/почти--щит_энстрофии-2.27·10⁻⁶-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Channel](https://img.shields.io/badge/кубический_канал-Джермано_·_O(b)-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![NoGo](https://img.shields.io/badge/Beltrami-запрет_точной_точки_·_2.8·10⁻¹⁵-9B2C2C?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Protocol](https://img.shields.io/badge/протокол-p28x_·_SHA--256-013243?style=for-the-badge&labelColor=0B0F1A)](results/p28x_response_spectrum.json)

**Навигация:** [📜 полный текст](results/28_response_spectrum_ru.md) · [🇬🇧 EN-зеркало](results/28_response_spectrum.md) · [📄 протокол](results/p28x_response_spectrum.json) · [🇬🇧 EN-пластина](../../EN/P28EN/README.md) · [Пластина Ⅱ →](../P29/README.ru.md)

</div>

---

> ### Однострочные константы атласа
>
> **`b = 1/(4π + 2√3) = 0.06238119412102824`** — универсальная поляризационная поправка
> **`θ_b = arcsin b = 0.062421723636155446 рад ≈ 3.5765°`** — фазовый угол поворота

## 🧭 Что здесь

№2 установил разделение двух маршрутов: маршрут A (поток Лилли, амплитудные статистики деформации) экранирован от `B_θ` на `O(b²)`, тогда как маршрут B (числитель Джермано, знаковая корреляция третьего порядка) откликается на `O(b)` на любом поле. №26 показал, что тот же оператор — точный фазовый сдвиг для направляемой волны. Это исследование задаёт вопрос, на который не ответил ни один из них: **какие инварианты `B_θ` сохраняет точно, какие лишь подавляет и где на самом деле живёт линейный отклик?** Ответ — спектр отклика из четырёх строк, измеренный на четырёх аналитических полях (течение ABC Бельтрами, течение Тейлора–Грина, спиральное и гауссово). Без DNS, без ввода из закреплённых протоколов: геометрический аудит самого оператора.

## 🔢 Ключевые числа

| 🟦 вердикт | измерение | ворота |
|---|---:|---|
| 🟥 **запрет неподвижной точки (точный)** | Beltrami-поле неподвижно тождественно: `max\|B_θu − u\| = 2.8·10⁻¹⁵`, `max\|n×u\| = 4.5·10⁻¹⁴` | R1 |
| 🟩 **энергетический щит (точный)** | `\|B_θ u\|² = \|u\|²` поточечно — поворот есть изометрия в каждой точке, худшее `9.0·10⁻¹⁶` | R3 |
| 🟩 **спиральный щит 1-го порядка** | `max \|H₁\|/H_scale = 1.28·10⁻¹⁸`; показатель нечётной части **3.00** (третий порядок, не первый!) | R4 |
| 🟦 **почти-щит энстрофии** | `max \|Ω₁\|/Ω₀ = 2.27·10⁻⁶`, нечёт/чёт `≤ 1.80·10⁻⁴` — подавлен, но не обнулён | R5 |
| 🟪 **кубический канал (Джермано)** | линейный по `b` отклик числителя Джермано на всех четырёх полях | R9 |
| ⚪ побитовый нуль | `\|B_θ\|` на `α ∈ {0.5, 2.0}`: **0.0** побитово | R2 |

## ✅ Ворота

**14/14 пройдены** — полный леджер и формулировки ворот: [`results/28_response_spectrum_ru.md`](results/28_response_spectrum_ru.md) · протокол [`results/p28x_response_spectrum.json`](results/p28x_response_spectrum.json).

```mermaid
flowchart LR
    A["B_θ · сырой поворот Родрига<br/>вокруг локальной оси ω̂"] --> B["🟥 Beltrami no-go<br/>точная неподвижная точка"]
    A --> C["🟩 точные щиты<br/>энергия · спираль (1-й порядок)"]
    A --> D["🟦 почти-щит<br/>энстрофия: Ω₁/Ω₀ ~ 2.3·10⁻⁶"]
    A --> E["🟪 кубический канал<br/>Джермано: линейный O(b) отклик"]
    style B fill:#3d1515,stroke:#9B2C2C,color:#fff
    style C fill:#0d3320,stroke:#2EA043,color:#fff
    style E fill:#2c1a47,stroke:#7B2FF7,color:#fff
```

## 🎞 Визуальная сюита

| 🖼 артефакт | что показывает |
|---|---|
| [`animations/field-abc-beltrami.gif`](graphics/animations/field-abc-beltrami.gif) | ABC/Beltrami: неподвижная точка в движении — запрет наглядно |
| [`animations/field-taylor-green.gif`](graphics/animations/field-taylor-green.gif) | Taylor–Green: поворот вокруг локальной завихренности |
| [`renders/render-abc-beltrami.png`](graphics/renders/render-abc-beltrami.png) | 3D-рендер поля ABC |
| [`renders/render-helical.png`](graphics/renders/render-helical.png) | спиральное течение — направляемая волна |
| [`renders/render-taylor-green.png`](graphics/renders/render-taylor-green.png) | 3D-рендер поля Тейлора–Грина |
| [`fig28_response_spectrum_ru.png`](graphics/fig28_response_spectrum_ru.png) | закреплённая фигура исследования (RU) |
| [`pack-response-spectrum_ruA.png`](graphics/pack-response-spectrum_ruA.png) | пластина одним взглядом |
| [`pack-response-spectrum_ruB.png`](graphics/pack-response-spectrum_ruB.png) | леджер 14 ворот |

## 🗂 Структура папки

| 📁 раздел | 📖 README | содержимое |
|---|---|---|
| [`code/`](code/README.ru.md) | [→](code/README.ru.md) | [`28_response_spectrum.py`](code/28_response_spectrum.py) — движок протокола · [`make_fig28.py`](code/make_fig28.py) — фигуры |
| [`results/`](results/README.ru.md) | [→](results/README.ru.md) | [`p28x_response_spectrum.json`](results/p28x_response_spectrum.json) — закреплённый протокол · [`28_response_spectrum_ru.md`](results/28_response_spectrum_ru.md) — полный RU-текст · [`28_response_spectrum.md`](results/28_response_spectrum.md) — EN-зеркало |
| [`graphics/`](graphics/README.ru.md) | [→](graphics/README.ru.md) | фигура + pack-чарты · [`animations/`](graphics/animations/README.ru.md) · [`renders/`](graphics/renders/README.ru.md) |

## ⚙️ Воспроизведение

```bash
python3 code/28_response_spectrum.py   # протокол: 14/14 ворот, один прогон
python3 code/make_fig28.py             # закреплённая фигура + pack-чарты
```

---

<div align="center">

**Дуга атласа:** [Ⅰ · вы здесь] → [Ⅱ Кручение Френе](../P29/README.ru.md) → [Ⅲ Реальный каскад](../P30/README.ru.md) → … → [Ⅷ Полевые данные](../../../GYRE_Research/README.ru.md)

[⬆ Phases/RU](../README.ru.md) · [🇬🇧 EN-пластина](../../EN/P28EN/README.md) · [⬆ Атлас](../../../README.ru.md)

</div>
