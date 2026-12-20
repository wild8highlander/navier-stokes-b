<div align="center">

# ⚙️ phase-gyre-py-julia — Python- и Julia-движки лаборатории Phase Gyre Atlas

### **Точные порты `dns_solver.js` на NumPy/SciPy и FFTW.jl: сетка N³ — любая степень двойки (не 32³), чекпоинты, свипы в параллель, самообучающийся архив прогноза, автономный 3D-HTML (Plotly) и VTI для ParaView**

**Верификация: 13 архивных кейсов, 0 расхождений — скаляры и ряды метрик совпадают с эталоном разряд-в-разряд (rel = 0.0)**

[![parity](https://img.shields.io/badge/верификация-13_кейсов_·_0_сбоев-2EA043?style=for-the-badge&labelColor=0B0F1A)](#-верификация)
[![speed](https://img.shields.io/badge/скорость-5.8×_JS_на_32³-38BDF8?style=for-the-badge&labelColor=0B0F1A)](BENCHMARKS.md)
[![grid](https://img.shields.io/badge/сетка-32³_→_256³+_-7B2FF7?style=for-the-badge&labelColor=0B0F1A)](#-что-починено)
[![EN](https://img.shields.io/badge/English-below-3776AB?style=for-the-badge&labelColor=0B0F1A)](README.md)

</div>

---

## Зачем этот пакет

Браузерный движок лаборатории (`Cyclone_3D_lab/src/dns_solver.js`) привязан к
сетке `32³`: нарисовать и посчитать интерактивно на сильном железе больше он не
позволяет — наивный FFT, Web Worker и пошаговый режим «для кадра» не дают
ни разрешения, ни производительности. Этот пакет — тот же солвер (та же физика,
те же константы фазового гироскопа БКМ) на **Python (NumPy/SciPy)** и
**Julia (FFTW.jl)**, где всё, что мешало росту, стало параметром:

| Было (JS-движок) | Стало (pygyre / GyreLab) |
|---|---|
| `N = 32` жёстко | `--N` любая степень двойки: 64³, 128³, 256³… |
| наивный FFT построчно | `scipy.fft` (workers = все ядра) / `FFTW` с MEASURE-планами и потоками |
| только `float64` JS | `--dtype float32` (≈2× скорость, вдвое меньше память) |
| интерактивный реалтайм, шаг = кадр | `run_all()` без рендера + `--checkpoint-every` / `checkpoint!` |
| прогон в одном процессе браузера | свипы 3×3 протоколов параллельно (`ProcessPoolExecutor`) |
| архив прогноза фиксирован | `--update-dataset`: новый прогон дописывается в `forecast_dataset.json`, степенные законы перефитуются |
| WebGL-лучмарчер в браузере | автономный `lab3d.html` (Plotly, изоповерхность + срезы + прогноз-полоса) и `.vti` для ParaView |

Физика не тронута: f-плоскость, 2/3-деалиасинг кубом, RK2-Heun с точным
вязким интегрирующим множителем (диполь) и классический RK4 (Тейлор–Грин),
тормоз БКМ `ctrl / const_bkm / pulsed_bkm`, оператор отклонения `B_θ` с
`θ_b = arcsin(1/(4π+2√3))`, гейт `clip((‖ω‖−0.52·c_bkm)/(0.48·c_bkm+1e-8), 0, 1)`,
`α_defl = 0.18·(1+0.15·min(f*,4))`, `α_brake = 0.14·max(1, ‖ω‖∞/3.2)` — всё
перенесено из `dns_solver.js` дословно, включая архивную бухгалтерию
`Math.round` в рядах метрик.

## 🧪 Верификация

Эталон `dns_solver.js` исполнен под Node на этой же машине
(`data/js_reference/`), архивный ledger — из `forecast_dataset.json`.
`python3 run_lab.py verify` (или `julia --project=jl jl/run_lab.jl verify`):

- **9 дипольных прогонов** (Ro 0.25/0.60/1.50 × ctrl/const_bkm/pulsed_bkm, Re 800/1000/1400): Ω_peak, ‖ω‖∞_peak, I_BKM — **rel = 0.0** против архива **и** против Node;
- **Taylor–Green Re=500, ctrl**: разряд-в-разряд;
- **Taylor–Green с пинками** (bkm ×0.5/×1.0, enstrophy ×0.5): совпадение в пределах хаотической чувствительности — возмущение 1e-14 двигает Ω_peak на ~0.2% и счётчик пинков на ±2 (у самого JS-vs-архив в `tg_lab_verification.json` задокументировано отклонение до 6.3e-2 и допуск ±1 пинка). Число пинков: 22/22, 23±2/23, 28/28;
- итог: **0 сбоев на 13 кейсов** в обоих портах (Python и Julia проверены отдельно, Julia — 27/27 проверок rel=0.0).

## 🚀 Быстрый старт

```bash
pip install -r requirements.txt

# диполь 128³, импульсный тормоз, rFFT, автономный 3D-HTML + срезы + фигуры
python3 run_lab.py run --family dipole --N 128 --Ro 0.6 --Re 1000 \
    --mode pulsed_bkm --out out/dip128 --html --slices --figures \
    --checkpoint-every 20 --progress

# Тейлор–Грин 64³ с пинками, прогнозная полоса из архива внутри HTML
python3 run_lab.py run --family taylor_green --N 64 --Re 1600 \
    --mode bkm --gain 0.5 --out out/tg64 --html

# свип 3×3 архивных протоколов параллельно + уточнение архива
python3 run_lab.py sweep --family dipole --N 64 --out out/sweep --update-dataset

# прогноз без прогона: суррогат + степенные законы
python3 run_lab.py forecast --family dipole --Ro 0.9 --mode const_bkm

# сходимость: N→2N и лестница rk2_if/rk3/rk4 по dt с бюджетным остатком
python3 run_lab.py convergence --N 32 --N-hi 64 --T 2 --dt 0.05

# верификация по архивным ledgerам (strict, full-FFT)
python3 run_lab.py verify
python3 run_lab.py verify --fft rfft   # быстрый путь, допуски хаоса
```

Julia:

```bash
cd jl
julia --project=. -e 'using Pkg; Pkg.instantiate()'
julia --project=. run_lab.jl run --family dipole --N 128 --Ro 0.6 --Re 1000 \
      --mode pulsed_bkm --out out/dip128 --csv --summary --vti
julia --project=. run_lab.jl verify
julia --project=. run_lab.jl convergence --N 32 --T 1 --dt 0.05 --study dt
```

## ⚡ Скорость и точность (v1.1)

- **`--fft rfft` (по умолчанию для `run`)** — вещественные трансформы: ~×2
  скорость и вдвое меньше памяти спектра; на детерминированных кейсах ряды
  метрик совпадают с архивом разряд-в-разряд (полные плоскости kz=0 и
  k_Nyquist в E(k) учитываются корректно). `--fft full` — архивный путь
  строгой проверки.
- **`--scheme rk2_if|rk3|rk4`** — порядок интегрирования по времени. Архивная
  `rk2_if` оставлена по умолчанию (бит-точность ledgerов); `rk3`/`rk4`
  снижают бюджетный остаток dE/dt = −⟨u·F⟩ − 2νΩ в 4–10 раз
  (1.5e-3 → 3.7e-4 при dt=0.025, см. `run_lab.py convergence`).
- **Рецепт для N ≥ 64³**: архивная rk2_if с dt=0.025 нарушает CFL
  (dt·‖u‖∞·k_max ≫ 1) и взрывается на 64³+ — берите `--scheme rk4`
  (проверено: 64³ T=4, бюджет 4.4e-4) или `--dt 0.0125`.
- **`--dealias hou_li`** — экспоненциальный фильтр Хоу–Ли σ(k)=exp(−36(|k|/k_N)³⁶)
  вместо кубической 2/3-маски: изотропное обрезание без угловой анизотропии
  (по умолчанию архивный `cube`).
- **`--fast-rhs`** — numba-параллельное ядро тормоза (CPU, та же математика).
- **Память**: CLI печатает рабочий-set перед прогоном; 128³ float64 rFFT
  ≈ 12 GiB, 256³ — берите `--dtype float32` или GPU-бэкенд.

## 🌊 Реалистичная физика (v1.2): семейство forced_boussinesq

Новая семья — вращающаяся вынужденная стратифицированная турбулентность
(стандартный геофизический DNS, без phase-gyre brake):

    ∂u/∂t + (u·∇)u + f ẑ×u = −∇p + b ẑ + F + ν∇²u − μ(k) u
    ∂b/∂t + u·∇b + N² w = κ∇²b

* **F** — белый по времени дивергентный форсинг в целочисленной оболочке
  4 ≤ k² ≤ 18; случайность — splitmix64 на чистой целочисленной арифметике
  (без трансцендентных функций), поэтому **Python и Julia тянут одни и те же
  числа разряд-в-разряд**: `verify-physics` подтверждает кросс-языковое
  совпадение E_mean с rel = 0.0.
* **μ(k)** — донное трение Экмана (|k| ≤ ke), входит в точный интегрирующий
  множитель.
* **Boussinesq**: +b ẑ в импульсе, −N²w в скаляре; N² = 0 — строго пассивная
  примесь. Линейные члены (νk²+μ, κk²) интегрируются точно; rk3/rk4 — в
  integrating-factor форме.
* **Бюджеты в каждом прогоне** (точное замыкание — измеритель точности):
  dE/dt = B − ε_ν + ε_f;  d⟨b²⟩/dt = −2N²B − 2χ;  d(E+⟨b²⟩/2N²)/dt = −ε_ν+ε_f−χ/N²,
  где B = ⟨w·b⟩. На 32³ остатки 1e-3–2e-2 (см. `run_lab.py verify-physics`).
* 64³, amp=0.5–1.0, T=3: спектр E(k) в окне k∈[4,16] даёт α ≈ 2.4–2.9
  (развитие излучённого каскада; чистые 5/3 требуют бо́льших Re и времени).

```bash
python3 run_lab.py run --family forced_boussinesq --N 64 --Ro 0.6 --Re 1000 \
    --T 3 --scheme rk4 --fft rfft --nbsq 0.25 --kappa 0.08 --force-amp 0.5 \
    --out out/forced64 --html
python3 run_lab.py verify-physics --out data/physics_reference_py.json
julia --project=. run_lab.jl verify-physics   # кросс-языковое сравнение с Python
```

### Phase-gyre brake на forced-физике + лабораторный атлас

Семья подключена к фирменному устройству: `--mode const_bkm|pulsed_bkm`
(тот же гейт |ω| против C_BKM, α_brake/α_defl, пульс-окно [t_on, t_off] с
рампами 0.15 — формулы разряд-в-разряд как в dipole). Бюджеты замкнуты
вместе с работой тормоза: dE/dt = B − ε_ν + ε_f − ε_gyre. На 64³
pulsed (gain 2, окно 1.2–2.8) снимает с вынужденной стратифицированной
турбулентности ~60% энергии (E_mean 0.47 → 0.18).

Новая секция `physics_regimes` в **лабораторном атласе**
(`data/forecast_dataset.json`): три кейса 32³ (ctrl / const_bkm /
pulsed_bkm, rk2_if, T=2) с замороженными целями. Оба движка проходят их
через `run_lab.py verify` / `run_lab.jl verify` с rel = 0.0 —
то есть Julia воспроизводит замороженные цели разряд-в-разряд,
включая работу тормоза ε_gyre = 0.10745.

## 📈 Прогнозный слой (как в лаборатории, но обучается)

`pygyre/forecast.py` — порт `forecast.js` с тремя честными предсказаниями:

1. **Суррогат** — интерполяция между двумя соседними архивными прогонами
   своей семьи протоколов (ось Ro для диполя, Re для Тейлора–Грина — читается
   из данных); полоса = настоящий разброс архива; доверие 1.0 в архивной
   точке, ~0.5 в середине кронштейна, 0 вне коридора;
2. **Степенные законы** `y = a·x^p` с границами применимости;
3. **Q–R guard** — живые инварианты Q, R против архивного конверта
   (p99/экстремумы, доля вихревого растяжения D = 27R²/4 + Q³ > 0).

Обновление: `add_run()` дописывает режим в датасет, перефитует законы
(лог-лог МНК с r²) и сохраняет JSON. Конвенции архива, которые новый прогон
не может воспроизвести байт-в-байт (каденция траектории, `R_eps_mean`),
сохраняются из архивной записи с пометкой `kept_archived_r_eps` /
`trajectory_source` — прогноз не смешивает разные соглашения молча.

## 📦 Состав

```
├── run_lab.py            CLI: run / verify / sweep / forecast
├── pygyre/
│   ├── spectral.py       сетка N³, backends (numpy/scipy/cupy), операторы
│   ├── initfields.py     init_dipole (asymmetry 1.22), init_taylor_green
│   ├── rhs.py            правые части, тормоз БКМ, B_θ-kick, RK4
│   ├── runs.py           DipoleRun / TaylorGreenRun, чекпоинты
│   ├── diagnostics.py    Q–R, спектр E(k), выравнивание ω̂–e₂
│   ├── forecast.py       суррогат / законы / Q–R guard / самообновление
│   ├── render3d.py       автономный lab3d.html (Plotly) + срезы PNG
│   ├── vti.py            ParaView .vti (|ω|, ω_z)
│   ├── figures.py        панели метрик / спектр / Q–R scatter
│   ├── video.py          кадры + MP4 (ffmpeg, если есть)
│   ├── sweep.py          параллельные свипы + refresh архива
│   └── verify.py         ledger-верификация (13 кейсов)
├── data/                 forecast_dataset.json, эталоны Node
├── jl/                   Julia-пакет GyreLab (FFTW), CLI run_lab.jl
├── examples/             демо-выводы: lab3d.html, PNG, VTI, summary.json
└── BENCHMARKS.md         замеры на одной машине: Node vs Python vs Julia
```

## Честные оговорки

- **Пинки = хаос.** Совпадение с архивом разряд-в-разряд гарантировано только
  для детерминированных прогонов (все дипольные + TG ctrl). Прогоны с пинками
  B_θ чувствительны к последним битам плавающей точки — допуск ±2 пинка и
  ~2% по метрикам (аргументировано экспериментом с возмущением 1e-14,
  см. `pygyre/verify.py`).
- **`align_e2`.** В JS-порте функция выравнивания получает физические поля, но
  считает градиенты «спектральным трюком» `computeQR` (особенность порта).
  Здесь выравнивание считается корректно по спектру; в строгий ledger оно не
  входит.
- **`R_eps_mean` архива** — соглашение исходного `build_forecast_dataset.py`;
  самообновление сохраняет архивное значение при замене режима
  (`kept_archived_r_eps`).
- Прогон `b_gyre` (фазовое отклонение как «сопротивление») перенесён, но в
  архивных ledgerах его нет — сравнение только с собою.
