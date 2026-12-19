<div align="center">

# 🧬 `Pulsed_BKM_study/src/`

### **движки: солвер Taylor–Green, свип 12 прогонов, (Q,R)/E(k), видео**

<kbd>6 файлов</kbd> <kbd>70 KB</kbd> <kbd>Python 3</kbd>

[⬆ Pulsed_BKM_study](../README.md)

</div>

---

> Шесть движков: `protocolith_plate07_creative_atlas.py` — спектральный солвер и оператор `B_θ` (архивный движок P34EN); `run_bkm_sweep.py` — многопараметрический свип на 12 прогонов (Re = 500/1000/1600 × g = 0/0.5/1.0); `run_v2_pulsed_qr_spectrum.py` — инварианты (Q, R) и спектр E(k); `render_v2_video_and_fig.py` — видеорендер из полей |ω|; `generate_figures.py` — графики.

## Инвентарь

| файл | размер | роль |
|---|---:|---|
| [`generate_figures.py`](generate_figures.py) | 6.1 KB | генератор графиков figures/ |
| [`protocolith_plate07_creative_atlas.py`](protocolith_plate07_creative_atlas.py) | 24.3 KB | спектральный солвер + оператор B_θ (движок P34EN) |
| [`render_v2_video_and_fig.py`](render_v2_video_and_fig.py) | 7.7 KB | рендер video/vortex_gyre_dns_3d.mp4 из 3D-полей |ω| |
| [`run_bkm_empirical_study.py`](run_bkm_empirical_study.py) | 13.8 KB | базовое BKM-объединение и прогон Re = 1600 |
| [`run_bkm_sweep.py`](run_bkm_sweep.py) | 7.3 KB | многопараметрический свип: 12 прогонов, 32³, t ∈ [0, 10] |
| [`run_v2_pulsed_qr_spectrum.py`](run_v2_pulsed_qr_spectrum.py) | 10.3 KB | инварианты (Q, R) + энергетический спектр E(k) |

## Место в атласе

```mermaid
flowchart TD
    A["src/"] --> B["Pulsed_BKM_study"]
    B --> C["Атлас"]
```

---

<div align="center">

[⬆ Pulsed_BKM_study](../README.md) · [⬆⬆ Атлас](../../README.md)

</div>
