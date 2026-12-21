<div align="center">

<img src="../../../brand/modules/plate-29-avatar.svg" alt="plate-29" width="118"/>
<img src="graphics/animations/frenet-trihedron.gif" alt="триэдр Френе под b-поворотом" width="62%"/>

# ⬢ Пластина Ⅱ · Трёхмерный канал кручения

### **№29 · русская тезка `Phases/EN/P29EN` — следует ли b-поворот раме Френе точно? Спираль, две 3D-лемнискаты и плоский контроль**

**Вердикт: ДА — точно до `8.9·10⁻¹⁶`; новых утечек кручение не создаёт · 7/7 ворот пройдены**

[![Gates](https://img.shields.io/badge/ворота-7%2F7_PASS-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Phase](https://img.shields.io/badge/фаза-8.9·10⁻¹⁶_точность-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![No leak](https://img.shields.io/badge/утечек_кручения-0-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-числа)
[![Device](https://img.shields.io/badge/устройство-спираль_+_2_лемнискаты_+_плоскость-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](#-что-здесь)
[![Protocol](https://img.shields.io/badge/протокол-p29y_·_SHA--256-013243?style=for-the-badge&labelColor=0B0F1A)](results/p29y_torsion_track.json)

**Навигация:** [📜 полный текст](results/29_torsion_track_ru.md) · [🇬🇧 EN-зеркало](results/29_torsion_track.md) · [📄 протокол](results/p29y_torsion_track.json) · [🇬🇧 EN-пластина](../../EN/P29EN/README.md) · [Пластина Ⅲ →](../P30/README.ru.md)

</div>

---

> ### Однострочные константы атласа
>
> **`b = 1/(4π + 2√3) = 0.06238119412102824`** — универсальная поляризационная поправка
> **`θ_b = arcsin b = 0.062421723636155446 рад ≈ 3.5765°`** — фазовый угол поворота

## 🧭 Что здесь

Пластина Ⅰ установила, что линейный отклик живёт только в кубическом канале (Джермано). Осталась лазейка: **кручение**. Кручение — единственная кинематическая характеристика кривой, не живущая в плоскости; если бы `B_θ` реагировал на кручение рамы Френе, существовал бы второй «порт входа» помимо кубического канала. Это исследование берёт устройство волны из №26 (закреплённый `code/26_lemniscate_track.py`, используется дословно) и прогоняет его по четырём кривым: **спираль** (константное кручение), **две 3D-лемнискаты** (переменное кручение) и **плоскую окружность** (нулевое кручение, контроль). Ось поворота — касательная `T`; вопрос: накапливает ли фаза кручение.

## 🔢 Ключевые числа

| 🟦 измерение | значение | ворота |
|---|---:|---|
| 🟩 **несущая (carrier)** | `4.4·10⁻¹⁶` — худшее по четырём кривым | T1 |
| 🟩 **норма** | `6.7·10⁻¹⁶` | T1 |
| 🟩 **фаза** | `8.9·10⁻¹⁶` — **точность машинного уровня** | T1 |
| 🟦 отклонение при масштабировании устройства | `2.0·10⁻¹³` | T5 |
| 🟩 **новых утечек** | **0** — кручение не просачивается ни в один инвариант | весь леджер |

Ворота используют модуль, поэтому вердикт не зависит от конвенций ориентации рамы.

## ✅ Ворота

**7/7 пройдены** — полный леджер: [`results/29_torsion_track_ru.md`](results/29_torsion_track_ru.md) · протокол [`results/p29y_torsion_track.json`](results/p29y_torsion_track.json).

```mermaid
flowchart LR
    A["устройство волны №26<br/>спираль · 2 3D-лемнискаты · плоскость"] --> B["b-поворот вокруг T<br/>(касательная Френе)"]
    B --> C["🟩 фаза не копит кручение<br/>худшее 8.9·10⁻¹⁶"]
    B --> D["🟩 новых утечек: 0<br/>порт входа один — кубический канал"]
    style C fill:#0d3320,stroke:#2EA043,color:#fff
    style D fill:#0d3320,stroke:#2EA043,color:#fff
```

## 🎞 Визуальная сюита

| 🖼 артефакт | что показывает |
|---|---|
| [`animations/frenet-trihedron.gif`](graphics/animations/frenet-trihedron.gif) | триэдр Френе `T·N·B`, бегущий по кривой под b-поворотом |
| [`renders/render-frenet-trihedron.png`](graphics/renders/render-frenet-trihedron.png) | 3D-рендер триэдра на всех четырёх кривых |
| [`fig29_torsion_track_ru.png`](graphics/fig29_torsion_track_ru.png) | закреплённая фигура исследования (RU) |
| [`pack-frenet-torsion_ruA.png`](graphics/pack-frenet-torsion_ruA.png) | пластина одним взглядом |
| [`pack-frenet-torsion_ruB.png`](graphics/pack-frenet-torsion_ruB.png) | леджер 7 ворот |

## 🗂 Структура папки

| 📁 раздел | 📖 README | содержимое |
|---|---|---|
| [`code/`](code/README.ru.md) | [→](code/README.ru.md) | [`29_torsion_track.py`](code/29_torsion_track.py) — движок протокола · [`make_fig29.py`](code/make_fig29.py) — фигуры |
| [`results/`](results/README.ru.md) | [→](results/README.ru.md) | [`p29y_torsion_track.json`](results/p29y_torsion_track.json) — закреплённый протокол · [`29_torsion_track_ru.md`](results/29_torsion_track_ru.md) — полный RU-текст · [`29_torsion_track.md`](results/29_torsion_track.md) — EN-зеркало |
| [`graphics/`](graphics/README.ru.md) | [→](graphics/README.ru.md) | фигура + pack-чарты · [`animations/`](graphics/animations/README.ru.md) · [`renders/`](graphics/renders/README.ru.md) |

## ⚙️ Воспроизведение

```bash
python3 code/29_torsion_track.py   # протокол: 7/7 ворот, один прогон
python3 code/make_fig29.py         # закреплённая фигура + pack-чарты
```

---

<div align="center">

**Дуга атласа:** [← Ⅰ Спектр отклика](../P28/README.ru.md) · [Ⅱ · вы здесь] → [Ⅲ Реальный каскад](../P30/README.ru.md) → … → [Ⅷ Полевые данные](../../../GYRE_Research/README.ru.md)

[⬆ Phases/RU](../README.ru.md) · [🇬🇧 EN-пластина](../../EN/P29EN/README.md) · [⬆ Атлас](../../../README.ru.md)

</div>
