<div align="center">

<img src="../brand/modules/pulsed-avatar.svg" alt="pulsed" width="112"/>
<img src="figures/bkm-pulse-sweep.gif" alt="Импульсное окно: I_BKM(t) при Re = 500/1000/1600" width="72%"/>

# 🧲 Pulsed_BKM_study — расширенное BKM-исследование и 3D-лаборатория

### **Свит Рейнольдса `Re = 500/1000/1600` на Taylor–Green `32³`: адаптивный Bθ-тормоз снижает пики энстрофии на `−13.2…−19.6 %` и держит интеграл БКМ почти без затрат энергии**

**12 DNS-прогонов · t ∈ [0, 10] · диагностика критерия Била–Като–Мажды · интерактивная 3D-лаборатория с ползунками**

[![Sweep](https://img.shields.io/badge/DNS_sweep-12_прогонов_·_32³-38BDF8?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-результаты-многопараметрического-свипа-32³-t--in--0-10)
[![Peak 500](https://img.shields.io/badge/Ω_peak_Re500-−19.6%25-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-результаты-многопараметрического-свипа-32³-t--in--0-10)
[![Peak 1600](https://img.shields.io/badge/Ω_peak_Re1600-−15.8%25-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-результаты-многопараметрического-свипа-32³-t--in--0-10)
[![BKM](https://img.shields.io/badge/I_BKM(10)_Re500-−2.0%25_без_энергозатрат-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-ключевые-результаты-многопараметрического-свипа-32³-t--in--0-10)
[![Lab](https://img.shields.io/badge/3D_лаборатория-offline_·_no_CDN-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](lab_3d/index.html)
[![Refs](https://img.shields.io/badge/эталоны-ETH_·_vanRees_·_JHTDB-013243?style=for-the-badge&labelColor=0B0F1A)](#-проверенные-внешние-эталоны-и-источники)
[![EN](https://img.shields.io/badge/English-версия-3776AB?style=for-the-badge&labelColor=0B0F1A)](README.md)

[⬆ Атлас](../README.md) · [🌀 Cyclone_3D_lab](../Cyclone_3D_lab/README.md) · [📚 Пластины Ⅵ–Ⅶ](../Phases/README.md) · [🛰 Plate Ⅷ](../GYRE_Research/README.md) · [🎨 Бренд-деки](../brand/README.md)

</div>

---

> **TL;DR** — Самодостаточный исследовательский пакет: архивные протоколы **`P33EN`/`P34EN`** (модуль `B·BRIDGE`, оператор фазовой гиры `B_θ[u]` при `b = 0.062381`, `θ_b = 3.5765°`) + явная диагностика **критерия Била–Като–Мажды (BKM)** + многопараметрический 3D DNS-прогон Taylor–Green (`Re = 500, 1000, 1600`) + **интерактивная 3D-лаборатория с панелью ползунков**. При `Re = 500` адаптивный тормоз снижает и пики, и интеграл `I_BKM(10)` одновременно (`−19.6 %` / `−2.0 %`); при `Re = 1000–1600` пики падают на −13…−16 %, а накопленный интеграл дорожает лишь на +1.8…+2.0 %.

| | |
|---|---|
| **Движок** | [`src/run_bkm_sweep.py`](src/README.md) — многопараметрический свип, 12 прогонов (`32³`, `t ∈ [0, 10]`) |
| **Архивный движок** | [`src/protocolith_plate07_creative_atlas.py`](src/README.md) — спектральный солвер и оператор `B_θ` (P34EN) |
| **Данные** | [`data/bkm_multiparam_sweep.json`](data/README.md) (полные траектории) · [`data/bkm_taylor_green_timeseries.csv`](data/README.md) (`Ω`, `‖ω‖∞`, `C_BKM`, `I_BKM`) · [`data/v2_pulsed_summary.csv`](data/README.md) (сырьё сенсорной панели) · [`data/forecast_dataset.json`](data/README.md) (схема прогноза) |
| **Фигуры** | [`figures/`](figures/README.md) — свип-сравнения `I_BKM`, энстрофия/пики, Ашурст+`Re_λ`, инварианты `(Q,R)`+спектр `E(k)` + GIF гонки реестра |
| **3D-лаборатория** | [`lab_3d/index.html`](lab_3d/README.md) — живой DNS 32³ в браузере на общем WebGL2-движке, с панелью прогноза по архиву |
| **Видео** | [`video/vortex_gyre_dns_3d.mp4`](video/README.md) — 1280×720, 20 fps, из полей `\|ω\|` живого прогона |
| **Эталоны** | Lüthi 2005 (ETH) · van Rees 2011 · JHTDB · Kholmyansky 2001 |

**Содержание**

- [Сенсорная панель и связи](#-сенсорная-панель-и-связи)
- [Ключевые результаты свипа](#-ключевые-результаты-многопараметрического-свипа-32³-t--in--0-10)
- [Запуск 3D-лаборатории](#-запуск-3d-лаборатории)
- [3D-видео](#-3d-видеоролик-на-реальных-данных-dns)
- [Воспроизведение](#️-воспроизведение-расчётов-python)
- [Эталоны](#-проверенные-внешние-эталоны-и-источники)

---

## 🖥 Сенсорная панель и связи

![Сенсорная панель Pulsed_BKM_study](../brand/sensors/deck_bkm_ru.png)

Все числа панели — из закреплённого `data/v2_pulsed_summary.csv`; полный deck — [`../brand/sensors/README.md`](../brand/sensors/README.md).

```mermaid
flowchart LR
    A["Cyclone_3D_lab<br/>диполь на f-plane<br/>9 прогонов"] --> B["Pulsed_BKM_study<br/>свит Re = 500/1000/1600<br/>пики −13…−20 %"]
    B --> C["P33EN/P34EN<br/>адрес тормоза и его границы"]
    C --> D["Plate Ⅷ · GYRE_Research<br/>проверка на измеренных данных"]
    B -.->|"архив протоколов"| C
    style B fill:#16324F,stroke:#7B2FF7,color:#fff
    style D fill:#8A4B08,stroke:#F7B733,color:#fff
```

Расширенное исследование опирается на архив `P33EN`/`P34EN` и передаёт эстафету русским тезкам пластин [`../Phases/RU/P33/README.ru.md`](../Phases/RU/P33/README.ru.md) и [`../Phases/RU/P34/README.ru.md`](../Phases/RU/P34/README.ru.md).

## 📊 Ключевые результаты многопараметрического свипа (`32³`, $t \in [0, 10]$)

| Re | Режим | Кики | $\Omega_{\text{peak}}$ ($\Delta$) | $\|\omega\|_\infty^{\text{peak}}$ ($\Delta$) | $I_{\text{BKM}}(10)$ ($\Delta$) | $\langle\lvert\hat\omega\cdot e_2\rvert\rangle$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| 500 | `ctrl` (`g=0.0`) | 0 | 3.077 (0.0%) | 15.39 (0.0%) | 65.33 (0.0%) | 0.5323 |
| 500 | `bkm` (`g=0.5`) | 22 | 2.800 (−9.0%) | 14.86 (−3.5%) | 65.03 (−0.5%) | 0.5519 |
| 500 | 🟥 **`bkm` (`g=1.0`)** | 23 | **2.474 (−19.6%)** | **13.88 (−9.8%)** | **64.05 (−2.0%)** | 0.5485 |
| 1000 | `ctrl` (`g=0.0`) | 0 | 4.518 (0.0%) | 18.22 (0.0%) | 74.07 (0.0%) | 0.5131 |
| 1000 | 🟧 **`bkm` (`g=1.0`)** | 25 | **3.919 (−13.2%)** | **16.79 (−7.9%)** | 75.41 (+1.8%) | 0.5334 |
| 1600 | `ctrl` (`g=0.0`) | 0 | 6.237 (0.0%) | 19.15 (0.0%) | 78.76 (0.0%) | 0.5385 |
| 1600 | 🟧 **`bkm` (`g=1.0`)** | 25 | **5.254 (−15.8%)** | **18.10 (−5.5%)** | 80.29 (+2.0%) | 0.5305 |

> **Физика результата.** При `Re = 500` адаптивный тормоз снижает одновременно пики и интеграл $I_{\text{BKM}}(10)$ — «бесплатный» выигрыш. При `Re = 1000` и `1600` пики энстрофии и максимума завихренности резко падают (−13.2…−15.8 % и −5.5…−7.9 %), но более широкое послепиковое плечо слегка поднимает накопленный интеграл (+1.8…+2.0 %): тормоз пересобирает форму кривой `I_BKM(t)`, а не просто обрезает её.

![Гонка реестра БКМ](figures/bkm-ledger-race.gif)

*Гонка реестра БКМ: `I_BKM(t)` при Re 500 (контроль против адаптивного тормоза) и при Re 1600 (контроль против тормоза БКМ), покадрово построенная из `data/bkm_taylor_green_timeseries.csv` — те же кривые, что в таблице выше.*

## 🎮 Запуск 3D-лаборатории

Файл `lab_3d/index.html` полностью автономен (работает офлайн без внешних CDN и сборщиков). Полный гайд — [`lab_3d/README.md`](lab_3d/README.md).

1. **Быстрый способ:** просто откройте `lab_3d/index.html` двойным кликом в браузере.
2. **Через локальный сервер (рекомендуется):**

```bash
python3 -m http.server 8000 --directory lab_3d
# Откройте http://localhost:8000
```

Внутри доступны ползунки для `Re` (500 / 1000 / 1600), коэффициента тормоза `g`, угла отклонения от оси `e₂`, порога тревоги `C_BKM`, временного скруббера `t*`, скорости, слоёв визуализации (вихревые трубки, частицы, ось `e₂`, сравнение с `ctrl`) и пресетов камеры.

## 🔮 Прогнозный слой

`data/forecast_dataset.json` — компактный артефакт, который превращает этот
архив в предсказание. В нём лежат все архивные прогоны (входы, таргеты,
полная траектория), подобранные масштабные законы, Q–R огибающие **вместе с
протоколом их измерения**, границы применимости и разбиение train/test.
Читают его три движка:

```bash
python3 src/build_forecast_dataset.py   # пересобрать артефакт
python3 src/backtest_forecast.py        # бэктест (MAE / RMSE)
node    src/backtest_forecast.js        # та же таблица, через клиентский код
node    src/verify_tg_lab.js            # браузерный солвер против 12 архивных прогонов
```

| режим | что предсказывает | архив за ним |
|---|---|---|
| **суррогат** | ближайший режим `Ω(t)` внутри одного семейства протоколов, с честной полосой двух обрамляющих прогонов | 12 прогонов Тейлор–Грина + 9 дипольных |
| **масштаб** | `Ω_peak ~ a·x^p` (Тейлор–Грин по `Re`, диполь по `Ro`) | те же подобранные законы |
| **Q–R guard** | остаётся ли живое состояние внутри архивного аттрактора | архивные Q–R огибающие, сопоставленные по протоколу и нормировке самого архива |

Бэктест честно говорит, что работает, а что нет: внутри семейства протоколов
суррогат воспроизводит удержанный прогон с точностью 2–7 % (и 30–46 % на краях
коридора, где он обрезается), масштабный закон переносится между протоколами со
средней ошибкой 7.5 % по пику, локальный тренд бьёт персистентность на всех
горизонтах скользящего окна, а Q–R guard даёт **0 ложных срабатываний** на
двенадцати архивных состояниях.

## 📺 3D-видеоролик на реальных данных DNS

Файл [`video/vortex_gyre_dns_3d.mp4`](video/vortex_gyre_dns_3d.mp4) (`1280×720`, 20 fps, H.264) отрендерен напрямую из сохранённых 3D-полей `|ω(x,y,z,t)|` живого прогона Taylor–Green `32³` при `Re = 1600` — контроль слева vs импульсный `B_θ`-тормоз справа. Копия — в [медиатеке атласа](../media/vortex_gyre_dns_3d.mp4). График инвариантов $(Q, R)$ и энергетического спектра $E(k)$ — в [`figures/fig4_v2_qr_and_spectrum.png`](figures/README.md).

![Импульсное окно: `I_BKM(t)` при Re = 500/1000/1600](figures/bkm-pulse-sweep.gif)

*Рост интеграла БКМ `I_BKM(t)` для `ctrl` / `const_bkm` / `pulsed_bkm` на трёх числах Рейнольдса — данные `data/bkm_taylor_green_timeseries.csv`; импульсный тормоз держит интеграл ниже контроля почти без затрат энергии.*

## ⚙️ Воспроизведение расчётов Python

```bash
pip install -r requirements.txt
python3 src/run_bkm_sweep.py        # многопараметрический свип, 12 прогонов
python3 src/generate_figures.py     # графики figures/
python3 src/render_v2_video_and_fig.py   # видео + (Q,R)/E(k) v2
```

<details>
<summary><b>🗂 Полная структура пакета</b></summary>

```text
Pulsed_BKM_study/
├── README.md / README.ru.md               🇷🇺/🇬🇧 документация
├── requirements.txt                       зависимости Python
├── .gitignore                             исключения Git
├── lab_3d/index.html                      автономная 3D-лаборатория: живой DNS + прогноз (без сборки и CDN)
├── reports/bkm-phase-gyre-report.html     компактный статический отчёт (+ _EN)
├── figures/                               4 PNG + два GIF
├── data/                                  9 файлов: свип, тайм-серии, (Q,R)/E(k), эталоны, схема прогноза
├── src/                                   солвер, свип, фигуры, архивный движок P34EN, прогнозный слой
└── video/vortex_gyre_dns_3d.mp4           видео из 3D-полей завихренности
```

| 🧩 раздел | 📖 README | содержимое |
|---|---|---|
| [`src/`](src/README.md) | [→](src/README.md) | `protocolith_plate07_creative_atlas.py` (солвер + `B_θ`) · `run_bkm_sweep.py` (12 прогонов) · `run_bkm_empirical_study.py` · `run_v2_pulsed_qr_spectrum.py` · `render_v2_video_and_fig.py` · `generate_figures.py` · `build_forecast_dataset.py` · `backtest_forecast.py/.js` · `verify_tg_lab.js` |
| [`data/`](data/README.md) | [→](data/README.md) | `bkm_multiparam_sweep.json/.csv` · `bkm_taylor_green_timeseries.csv` · `bkm_unified_results.json` · `bkm_re_scaling_unified.csv` · `v2_pulsed_qr_spectrum.json` · `v2_pulsed_summary.csv` · `forecast_dataset.json` · `forecast_backtest.json` |
| [`figures/`](figures/README.md) | [→](figures/README.md) | свип `I_BKM` · энстрофия/пики · Ашурст+`Re_λ` · `(Q,R)`+`E(k)` · GIF импульсного свипа и гонки реестра |
| [`lab_3d/`](lab_3d/README.md) | [→](lab_3d/README.md) | автономная лаборатория: живой DNS Тейлор–Грина + панель прогноза |
| [`reports/`](reports/README.md) | [→](reports/README.md) | статические отчёты RU/EN |
| [`video/`](video/README.md) | [→](video/README.md) | 3D-видео из полей `\|ω\|` |

</details>

## 📚 Проверенные внешние эталоны и источники

| источник | что даёт |
|---|---|
| Lüthi, Tsinober & Kinzelbach (2005), ETH Zurich | 3D-PTV эксперимент, $Re_\lambda \approx 50$ — выравнивание в реальном потоке |
| van Rees et al. (2011) | эталонный DNS Taylor–Green $Re = 1600$: $\varepsilon_{\max} = 0.0124 \pm 0.0001$ при $t^* \approx 9$ |
| JHTDB `isotropic1024coarse` | $Re_\lambda \approx 433$, $\nu = 1.85 \times 10^{-4}$, $\eta_K \approx 0.00287$ |
| Kholmyansky, Tsinober & Yorish (2001) | натурные измерения в атмосфере, $Re_\lambda \sim 10^4$ |

---

<div align="center">

**Дуга атласа:** [Cyclone_3D_lab](../Cyclone_3D_lab/README.md) → [Pulsed_BKM_study · вы здесь] → [Пластины Ⅵ–Ⅶ](../Phases/README.md) → [Plate Ⅷ — реальные данные](../GYRE_Research/README.md)

[⬆ Корневой README](../README.md) · [🇬🇧 EN](README.md) · [🇷🇺 RU](README.ru.md)

</div>
