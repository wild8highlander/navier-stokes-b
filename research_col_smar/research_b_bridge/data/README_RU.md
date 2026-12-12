<div align="center">

# 📋 `data/` — закреплённые протоколы

### **21 JSON-файлов из 22: ground truth модуля — каждое число в каждом README приходит отсюда**

[⬆ родительский README](../README_RU.md) · [English](README.md) · **Русский** · [исследования, их породившие →](../code/) · [реестр утверждений →](../docs/CLAIMS.json)

[![Protocols](https://img.shields.io/badge/протоколов-21_исследований-7B2FF7?style=flat-square&labelColor=0B0F1A)](#-полка)

</div>

---

## 🗄️ Полка

| Протокол | Исследование | Ворота | Статус |
|---|---|---|---|
| `p1a_kappa_audit.json` | №1 аудит замыкания κ_S | аудит (без ворот) | ✅ опорная точка |
| `p2b_b_response.json` | №2 исчисление отклика B_θ | T1–T5 × 4 блока | ✅ `all_pass = true` |
| `p3c_joint_universality.json` | №3 J1–J4 | J1–J4 × 4 поля | ✅ `all_pass = true` |
| `p4d_dns_functional.json` | №4 единый функционал | T-D0…T-D4 | ✅ `all_pass = true` |
| `p5e_filter_scaling.json` | №5 ось ширины фильтра | G1–G4 | ✅ `all_pass = true` |
| `p5e_filter_scaling_rerun_2026-12-11.json` | №5 перезапуск (другой FFT) | G1–G4 | ⚠️ `all_pass = false` — квалификатор окружения, хранится как доказательство |
| `p6f_dynamic_b_procedure.json` | №6 динамическая процедура | T-6A…T-6C | ✅ `all_pass = true` |
| `p7g_ensemble_robustness.json` | №7 16 реализаций | G1–G5 | ✅ `all_pass = true` |
| `p8h_multistream.json` | №8 4 форсирующих потока | S1–S4 | ✅ `all_pass = true` |
| `p9i_viscosity_ladder.json` | №9 лестница вязкости | V1–V3 | ✅ `all_pass = true` |
| `p10j_error_budget.json` | №10 бюджет ошибок | E1–E6 | ✅ `all_pass = true` |
| `p11k_b_response_filter_axis.json` | №11 ось b-отклика | K1–K6 | ✅ `all_pass = true` |
| `p12l_stream_extension.json` | №12 закрытие k = 10 | X0…X5 | 📋 `all_pass = false` — X2 filed (бекскаттер-дро) |
| `p13m_resolution_96.json` | №13 каскад 96³ | W0…W5 | 📋 W2/W3 pass; W1/W4/W4b/W5 filed |
| `p14n_stream_campaign.json` | №14 кампания k = 16 | 7 ворот | ✅ `all_pass = true` |
| `p15o_state_conditional_r.json` | №15 условное r | Z1–Z5 | ✅ `all_pass = true` |
| `p16p_backtransfer_state.json` | №16 анатомия X2 | 5 ворот | ✅ `all_pass = true` |
| `p17q_cross_method.json` | №17 кросс-методная проверка | R1–R6 | 📋 R1/R5 pass; R2/R3/R4/R6 filed |
| `p18r_control_b.json` | №18 контрольные константы | C1–C4 | ✅ `all_pass = true` |
| `p19s_forced_stationary.json` | №19 форсируемо-стационарный протокол (R7, этап 1) | B0–B2, B4, W4, W4b, W5, D1 | 📋 B0/D1/W5 держатся; B1/B2/B4/W4/W4b подшиты (баланс первого порядка перелетает) |
| `p20t_forced_stationary_stage2.json` | №20 форсируемо-стационарный этап 2 (R7, Re-таргетированная калибровка) | C0–C3, W4, W4b, W5, D1 | 📋 C0/D1/W5 держатся; C1/C2/C3/W4/W4b подшиты (полоса [150, 180] недостижима одним P-скейлингом; карта и выход на записи) |
| `p21u_natural_forcing.json` | №21 отклик на природный форсинг (солнце, луна, ветер, круговорот воды) | N0–N8 по профилям | вердикты по профилям — см. протокол и `theory/ru/21_natural_forcing.md` |

> ✅ Решено (2026-12-12): устаревший входной хэш №18 (p15o), отмеченный
> аудитом 2026-12-12 (A3), закрыт. №18 перезапущена против текущих байтов
> p15o своим производящим скриптом — все 50 измеренных значений
> воспроизводятся побитово, свежий протокол записан скриптом (никогда
> вручную), и `tests/test_provenance_chain.py` теперь блокирует цепочку
> провенанса. История: [`docs/AUDIT_2026-12-12.md`](../docs/AUDIT_2026-12-12.md) A3.

Детали:
> [`docs/AUDIT_2026-12-12.md`](../docs/AUDIT_2026-12-12.md).

## 🔒 Запирание

* Каждый протокол несёт `integrity.sha256_of_code` — SHA-256 точного файла
  `code/`, который его породил (проверено для всех 18 исследований).
* Протоколы, принимающие другие протоколы на вход, записывают их хэши в
  `provenance` / `integrity.inputs`.
* `constants.b` заново проверяется против `1/(4π+2√3)` слоями фигур/GIF и
  движком при старте.
* Манифест файлов этой папки (и всех остальных файлов модуля) лежит уровнем
  выше: [`MANIFEST.sha256`](../MANIFEST.sha256).

## 🧪 Проверка без доверия

```bash
cd ../engine && python3 bb_cli.py verify && python3 bb_cli.py claims
python3 bb_cli.py show 12
python3 -c "import json; print(json.load(open('../data/p12l_stream_extension.json'))['intervals']['NG0']['two_stage_hierarchical'])"
```

Эти файлы — **единственный** источник истины. Если README, фигура, GIF и
протокол когда-нибудь разойдутся — выигрывает протокол, а всё остальное
перегенерируется (`make figures`, `make_gifs_v2.py`, `bb export`,
`bb claims`).
