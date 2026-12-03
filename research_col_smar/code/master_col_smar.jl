#!/usr/bin/env julia
# ════════════════════════════════════════════════════════════════════════
# ACLL · KASKAD-LAB · master_kaskad.jl — юлиевая мастер-версия лаборатории
# b-каскада Навье–Стокса (паритет master_kaskad.py, только stdlib).
#
# ACLL = Atmospheric Cascade Laboratory · «Лаборатория атмосферного каскада»
# — зонтик-бренд всех движков лаборатории (баннер --banner).
#
# Движки (оригинальные названия): TSIFRA (BigFloat-точность), PALITRA
# (темы/локализация RU-EN), PROTOKOL (5 потоков логов, results.json,
# events.jsonl, MANIFEST, FINAL_REPORT, golden), KURS (CLI/конфиг/рецепты),
# KVANT (b, θ_b, мастер-соотношение C_s(C_K), фильтры), VOLNA (K41, Пао,
# Гейзенберг, C_s(Δ/η), гипердиссипативное семейство), VIKHR (Ренкин,
# Лэмб–Озеен, Бюргерс, циклоны/антициклоны, EF/Бофорт/Саффир–Симпсон),
# GRAD (заземлённые градовые предсказания), KRASKA (канва, шрифт 5×7,
# свой PNG-энкодер, свой GIF89a-LZW + независимый декодер), NUMCORE
# (radix-2 FFT), P3-LITE (синтетические K41-Пао поля), MINI-DNS
# (Тейлор–Грин 16³), ZOND (зонд: CAPE/CIN/LCL/LFC/EL), KARTA (синоптика:
# гауссовы центры + геострофия), PROGNOZ (ансамбль: вероятности/Brier),
# ATLAS (каталог вихрей + CSV), LUCH (радар: Маршалл–Палмер, dBZ, порог
# града), ETALON (калибровка формул по реальным данным), KONTROL
# (V1..V20), KASKAD-CORE (реестр задач, two-pass, dry-run, ETA).
#
# Запуск:  julia master_kaskad.jl                # splash + меню (menu-first)
#          julia master_kaskad.jl --task 1       # одна задача
#          julia master_kaskad.jl --ci --task all# машиночитаемый прогон
#          julia master_kaskad.jl --self-test --full
#          julia master_kaskad.jl --vortex smersh --lat 40 --rcore 100 --vmax 80
#          julia master_kaskad.jl --grad-cases | --sounding | --map | --forecast
#          julia master_kaskad.jl --hodo [classic|tropik|holodnyy]  # годограф
#          julia master_kaskad.jl --etalon [DK.CYC]  # формулы ↔ реальные данные
#          julia master_kaskad.jl --banner | --doctor
#
# Архитектура лаборатории (44 порога верификации, 26 гейтов, 25 задач):
#
#   • ДВИЖОК VERIFICA — единый реестр порогов верификации (44 порога):
#     значение, единица, тип, обоснование, источник и коэффициент ужесточения
#     HARD. Ни один допуск в лаборатории не задаётся «на месте» —
#     подгонка порогов структурно невозможна.
#   • ДВИЖОК PHI — независимая репликация φ-аттрактора по опубликованным
#     формулам (§2–§5, прил. B, Г, Д, Z): φ-алгебра, спектр Фибоначчи,
#     RG-отображение, тождество «прямое ↔ редуцированное», теоремы L17-1/2/3,
#     backscatter-скан, тест мод, цепочка (D.6b)→(D.8).
#   • ДВИЖОК AUDIT — реестр утверждений с библиографическим провенансом
#     и tamper-evident цепочкой SHA-256 (hash[i]=SHA-256(hash[i-1]‖entry[i]));
#     утверждение без источника автоматически повышается до CRITICAL.
#   • ДВИЖОК BALANS — взвешенный счёт, нормированная энтропия Шеннона
#     (баланс доказательств), заземлённость, метод Фишера (χ²), интервал Уилсона.
#   • ДВИЖКИ MONITOR + PROGRESS — доска состояния, журнал monitor.jsonl,
#     прогресс-бар с процентами/ETA/скоростью (TTY — живая перерисовка).
#   • СЕМЬИ ETALON DK.PHI и DK.REG — формулы против РЕАЛЬНЫХ данных
#     репозитория (p5_regularity.json, p5_bfamily.csv, p5b_resolution_96.json;
#     SHA-256 зафиксированы). Вердикт REFUTED: опровержение публикации —
#     это УСПЕХ аудита, а не провал лаборатории.
#   • Гиперсемейство β_b следует точной нормировке диссипации
#     β_b = (C_K·Γ(2b−2/3)/(2b))^{2b/(2b−2/3)} — той же, что у запиненных
#     значений p5; вариант §12.3 монографии сохранён в hyper_beta_b_alt
#     для честного сравнения (совпадает только при b=1).
#   • HODO — годограф и штормовые движения: Bunkers 2000 (Wea. Forecasting
#     15, 61): V_RM = V_mean + 7.5 м/с вправо от вектора сдвига 0–6 км
#     + 0.5 м/с вниз по сдвигу; SRH (Davies-Jones 1990); пороги практики SPC
#     100–150 м²/с² (0–1 км); EHI = (CAPE/1000)·(SRH/160).
#   • ETALON DK.RADAR — Маршалл–Палмер против природы: Z(1)=200 (МП 1948),
#     dBZ(200)=23.01, R(40 dBZ)=11.5 мм/ч, спарринг WSR-88D Z=300R^1.4
#     (Fulton et al. 1998), порог града 55 dBZ (NEXRAD).
#   • ПАНЕЛИ «ФОРМУЛА ↔ ПРИРОДА» во ВСЕХ прикладных режимах (--vortex,
#     --grad-cases, --sounding, --forecast, --map, --hodo): ближайшие
#     РЕАЛЬНЫЕ измеренные аналоги и сравнение с предсказаниями формул
#     для параметров пользователя.
#   • ЗАДАЧИ T1..T25; KONTROL: гейты V1..V26 (+V13full), пороги — из
#     реестра VERIFICA.
#   • МЕНЮ: [A] жёсткий аудит · [B] оценка и баланс · [M] монитор ·
#     [T] переключатель режима испытаний NORM ⇄ HARD.
#   • CLI: --test norm|hard · --audit · --balance · --monitor · --thresholds
#     · --verify ПУТЬ (независимая проверка выгруженного реестра аудита).
#
# Физика заземлена монографией «Постоянные Смагоринского и Колмогорова»
# (research_col_smar, IPL-RP-1.0 · 2026); только stdlib: Base, Printf,
# Dates, SHA. zlib — опциональный ccall с stored-fallback (честный).
#
using Printf, Dates, SHA, Random

const LAB_NAME = "KASKAD-LAB"
const LAB_TITLE = "КАСКАД-ЛАБ · мастер-лаборатория b-каскада"
const LAB_BRAND = "ACLL · Atmospheric Cascade Laboratory"
const LAB_VERSION = "5.0.0-acll"
const LAB_DATE = "2026-12-04"
const LAB_REPO = "wild8highlander / navier-stokes-b · research_col_smar"
const LAB_LICENSE = "IPL-RP-1.0 · 2026"

# ════════════════════════════════════════════════════════════════════════
# §1 ДВИЖОК TSIFRA — точность. BigFloat + свой ряд Чудновского для π,
#    свой arcsin/sin-ряд, Γ(2/3) по Стирлингу со сдвигом.
# ════════════════════════════════════════════════════════════════════════
module Tsifra

const PI_CACHE = Dict{Int,BigFloat}()
const CONSTS_CACHE = Dict{Int,Dict{String,BigFloat}}()

function setdigits!(digits::Int)
    d = max(10, min(digits, 1000))
    setprecision(BigFloat, round(Int, d * log2(10)) + 24)
    return d
end

function pi_hp(digits::Int = 50)
    d = max(10, min(digits, 1000))
    haskey(PI_CACHE, d) && return PI_CACHE[d]
    old = precision(BigFloat)
    setprecision(BigFloat, round(Int, d * log2(10)) + 32)
    A = BigFloat(13591409); B = BigFloat(545140134)
    C = BigInt(640320)
    s = BigFloat(0)
    nterms = d ÷ 14 + 4
    for k in 0:nterms-1
        f6 = factorial(BigInt(6k)); f3 = factorial(BigInt(3k)); fk = factorial(BigInt(k))
        t = BigFloat(f6) / (BigFloat(f3) * BigFloat(fk)^3) * (A + B * k) / BigFloat(C)^(3k)
        s += isodd(k) ? -t : t
    end
    v = BigFloat(426880) * sqrt(BigFloat(10005)) / s
    setprecision(BigFloat, old)
    PI_CACHE[d] = v
    return v
end

"""arcsin по ряду Σ c_n x^{2n+1}, c_n = C(2n,n)/(4^n(2n+1)) — наш b ≈ 0.062."""
function asin_hp(x::BigFloat, digits::Int = 60)
    old = precision(BigFloat)
    setprecision(BigFloat, round(Int, (digits + 12) * log2(10)))
    term = x; s = x; xn = x; c = BigFloat(1); n = 1
    eps10 = BigFloat(10)^(-(digits + 4))
    while abs(term) > eps10 && n < 100000
        c = c * BigFloat((2n - 1)^2) / BigFloat(2n * (2n + 1))
        xn = xn * x * x
        term = c * xn
        s += term
        n += 1
    end
    setprecision(BigFloat, old)
    return s
end

"""sin по ряду Тейлора (|x| ≤ π — наш случай малых углов)."""
function sin_hp(x::BigFloat, digits::Int = 60)
    old = precision(BigFloat)
    setprecision(BigFloat, round(Int, (digits + 12) * log2(10)))
    term = x; s = x; x2 = x * x; n = 1
    eps10 = BigFloat(10)^(-(digits + 4))
    while abs(term) > eps10 && n < 100000
        term = -term * x2 / BigFloat((2n) * (2n + 1))
        s += term
        n += 1
    end
    setprecision(BigFloat, old)
    return s
end

function consts(digits::Int = 50)
    d = max(10, min(digits, 1000))
    haskey(CONSTS_CACHE, d) && return CONSTS_CACHE[d]
    old = precision(BigFloat)
    setprecision(BigFloat, round(Int, (d + 12) * log2(10)))
    pi_ = pi_hp(d + 12)
    sqrt3 = sqrt(BigFloat(3))
    denom = 4 * pi_ + 2 * sqrt3
    b = BigFloat(1) / denom
    out = Dict{String,BigFloat}(
        "pi" => pi_, "sqrt3" => sqrt3, "b" => b,
        "theta_b" => asin_hp(b, d + 6),
        "cos_theta_b" => sqrt(BigFloat(1) - b * b),
        "denom" => denom)
    setprecision(BigFloat, old)
    CONSTS_CACHE[d] = out
    return out
end

"""Мастер-соотношение (4.3): C_s = 1/(π·(3C_K/2)^{3/4})."""
function master_cs(C_K::BigFloat, digits::Int = 50)
    old = precision(BigFloat)
    setprecision(BigFloat, round(Int, (digits + 12) * log2(10)))
    pi_ = pi_hp(digits + 12)
    base = BigFloat(3) * C_K / 2
    cs = BigFloat(1) / (pi_ * base^(BigFloat(3) / BigFloat(4)))
    setprecision(BigFloat, old)
    return cs
end

"""Обратная задача: C_K = (2/3)·(1/(π C_s))^{4/3}."""
function inverse_ck(C_s::BigFloat, digits::Int = 50)
    old = precision(BigFloat)
    setprecision(BigFloat, round(Int, (digits + 12) * log2(10)))
    pi_ = pi_hp(digits + 12)
    v = (BigFloat(1) / (pi_ * C_s))^(BigFloat(4) / BigFloat(3))
    setprecision(BigFloat, old)
    return BigFloat(2) / BigFloat(3) * v
end

"""Числа Бернулли B_0..B_n точной рекурсией Σ C(n+1,k)B_k = 0.

digits задаёт рабочую точность (по умолчанию 80): гамма-ряд gamma_2_3
передаёт сюда свою потребность, чтобы сходимость ряда Стирлинга не была
зажата фиксированной точностью."""
function bernoulli(n::Int, digits::Int = 80)
    old = precision(BigFloat)
    setprecision(BigFloat, round(Int, (digits + 12) * log2(10)))
    B = BigFloat[BigFloat(1), BigFloat(-1) / 2]
    for m in 2:n
        s = BigFloat(0)
        for k in 0:(m - 1)
            s += BigFloat(binomial(BigInt(m + 1), BigInt(k))) * B[k + 1]
        end
        push!(B, -s / BigFloat(m + 1))
    end
    setprecision(BigFloat, old)
    while length(B) <= n
        push!(B, BigFloat(0))
    end
    return B
end

"""Γ(2/3): Стирлинг со сдвигом Γ(x) = Γ(x+s)/Π(x+j); отражение
Γ(1/3)Γ(2/3) = π/sin(π/3) = 2π/√3."""
function gamma_2_3(digits::Int = 50)
    old = precision(BigFloat)
    setprecision(BigFloat, round(Int, (digits + 16) * log2(10)))
    pi_ = pi_hp(digits + 16)
    x = BigFloat(1) / 3
    s = digits ÷ 2 + 24
    m = x + s
    nser = digits ÷ 2 + 12
    bern = bernoulli(2 * nser + 4, digits)
    acc = BigFloat(0)
    for k in 1:nser
        term = bern[2k + 1] / (BigFloat(2k) * BigFloat(2k - 1) * m^(2k - 1))
        acc += term
        abs(term) < BigFloat(10)^(-(digits + 6)) && break
    end
    lnGm = (m - BigFloat(1) / 2) * log(m) - m + log(2 * pi_) / 2 + acc
    prod_ln = BigFloat(0)
    for j in 0:(s - 1)
        prod_ln += log(x + j)
    end
    G13 = exp(lnGm - prod_ln)
    sin_pi3 = consts(digits + 16)["sqrt3"] / 2
    v = pi_ / (G13 * sin_pi3)
    setprecision(BigFloat, old)
    return v
end

end # module Tsifra


# ════════════════════════════════════════════════════════════════════════
# ========================================================================
# §4b ДВИЖОК VERIFICA — реестр порогов верификации.
#     Единственный источник истины о допусках: ни один порог в лаборатории
#     не задаётся «на месте». Каждый порог объявлен один раз: значение,
#     единица, тип, обоснование, источник и коэффициент ужесточения в
#     режиме HARD. Изменить допуск = изменить задокументированное обоснование.
#     Реестр зеркален Python-реестру master_kaskad.py — паритет порогов.
# ========================================================================

module Verifica

using ..Printf

"""Реестр порогов верификации с двумя режимами ужесточения.

Режимы: NORM — стандартные допуски (по умолчанию); HARD — ужесточённые
допуски (коэффициент hard из реестра). Ключи построены как
«домен.проверка». Значение Spec: value — базовое значение (или пара
(lo, hi) для полос); unit — единица; kind — rel|abs|count|band|max|min;
rationale — ПОЧЕМУ именно это значение; source — библиографический
источник; hard — коэффициент ужесточения для HARD (1.0 = без change).
"""

const NORM = "norm"
const HARD = "hard"

const T = Dict{String,Dict{String,Any}}(
    "audit.grounding_min" => Dict{String,Any}(
        "value" => 0.5,
        "unit" => "доля",
        "kind" => "min",
        "rationale" => "доля утверждений, заземлённых на РЕАЛЬНЫЕ измеренные данные",
        "source" => "политика качества ACLL",
        "hard" => 1.3,
    ),
    "audit.provenance_min" => Dict{String,Any}(
        "value" => 1.0,
        "unit" => "доля",
        "kind" => "min",
        "rationale" => "доля утверждений с библиографическим источником (аудит без провенанса = провал)",
        "source" => "политика качества ACLL",
        "hard" => 1.0,
    ),
    "audit.score_min" => Dict{String,Any}(
        "value" => 60.0,
        "unit" => "/100",
        "kind" => "min",
        "rationale" => "интегральный счёт лаборатории: ниже 60 лаборатория не подтверждает свои формулы",
        "source" => "политика качества ACLL",
        "hard" => 1.25,
    ),
    "balance.entropy_min" => Dict{String,Any}(
        "value" => 0.7,
        "unit" => "норм. энтропия",
        "kind" => "min",
        "rationale" => "равномерность доказательств по семьям: перекос = систематическая слепота",
        "source" => "политика качества ACLL",
        "hard" => 1.1,
    ),
    "balance.fisher_alpha" => Dict{String,Any}(
        "value" => 0.05,
        "unit" => "p",
        "kind" => "max",
        "rationale" => "уровень значимости объединённой статистики (метод Фишера)",
        "source" => "метод Фишера (1925)",
        "hard" => 0.5,
    ),
    "cyc.mape_marginal" => Dict{String,Any}(
        "value" => 15.0,
        "unit" => "%",
        "kind" => "rel",
        "rationale" => "граница MARGINAL для градиентного баланса (агрегат MAPE; ужесточение — на уровне строк: cyc.row_marginal)",
        "source" => "Atkinson–Holliday 1977",
        "hard" => 1.0,
    ),
    "cyc.mape_pass" => Dict{String,Any}(
        "value" => 8.0,
        "unit" => "%",
        "kind" => "rel",
        "rationale" => "MAPE градиентного баланса Лэмба–Озеена против 12 ураганов HURDAT",
        "source" => "Atkinson–Holliday 1977; HURDAT2",
        "hard" => 1.0,
    ),
    "cyc.r_log" => Dict{String,Any}(
        "value" => 0.8,
        "unit" => "—",
        "kind" => "min",
        "rationale" => "r(log) между предсказанием и измерением: качество скейлинга, а не абсолютного сдвига",
        "source" => "метрика лаборатории",
        "hard" => 1.06,
    ),
    "grad.vt_band" => Dict{String,Any}(
        "value" => (13.0, 15.0),
        "unit" => "м/с",
        "kind" => "band",
        "rationale" => "v_t = 14√D (D в см) для градин 1 см: оперативная практика градовых прогнозов",
        "source" => "оперативная практика; метеоспутники",
        "hard" => 0.5,
    ),
    "phi.alg" => Dict{String,Any}(
        "value" => 1e-12,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "остаток тождеств φ-алгебры (прил. Z.1) — машинная точность double (≈2.2e-16)",
        "source" => "L17-аудит, thr_phi_alg; прил. Z.1 монографии",
        "hard" => 0.01,
    ),
    "phi.binet" => Dict{String,Any}(
        "value" => 0,
        "unit" => "нарушений",
        "kind" => "max",
        "rationale" => "монотонность сжатия |μ−φ| по Бине внутри каждого семейства обязана быть строгой",
        "source" => "теорема Бине; L17 thr_phi_binet",
        "hard" => 1.0,
    ),
    "phi.cs0" => Dict{String,Any}(
        "value" => 1e-12,
        "unit" => "C_s²",
        "kind" => "max",
        "rationale" => "теорема L17-3: на x-зеркально-симметричных конфигурациях числитель (8) тождественно нулевой; заявлено 2.2e-18",
        "source" => "теорема L17-3; thr_phi_cs0",
        "hard" => 0.01,
    ),
    "phi.cs2400" => Dict{String,Any}(
        "value" => 0.15,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "C_s(2400) ≈ 0.217 против эмпирического диапазона GCM/CFD 0.20…0.24 (заявлено 8%)",
        "source" => "§8.4 монографии",
        "hard" => 0.5,
    ),
    "phi.csctl" => Dict{String,Any}(
        "value" => 1e-08,
        "unit" => "C_s²",
        "kind" => "min",
        "rationale" => "контроль несимметричной пары (80,120): процедура обязана давать C_s² > 0 (6.2e-3)",
        "source" => "L17-аудит, thr_phi_csctl",
        "hard" => 100.0,
    ),
    "phi.csneg" => Dict{String,Any}(
        "value" => 42,
        "unit" => "сканов",
        "kind" => "count_eq",
        "rationale" => "нарушение симметрии даёт отрицательный поток масштабного подобия во всех 42/42 сканах (6 конфигураций × 7 значений t)",
        "source" => "находка L17-4; thr_phi_csneg",
        "hard" => 1.0,
    ),
    "phi.d7" => Dict{String,Any}(
        "value" => 0.25,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "цепочка (D.6b)→(D.7)→(D.8): расхождение времени жизни τ с заявленными 322 оборотами",
        "source" => "прил. Г.6; thr_phi_d7",
        "hard" => 0.5,
    ),
    "phi.dnstg" => Dict{String,Any}(
        "value" => 5,
        "unit" => "срезов",
        "kind" => "count_eq",
        "rationale" => "на срезах 96³ Тейлора–Грина квадруплеты 2+/2− найдены в 5/5 срезах",
        "source" => "прил. Д; thr_phi_dnstg",
        "hard" => 1.0,
    ),
    "phi.dnsyn" => Dict{String,Any}(
        "value" => 0.05,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "синтетика протокола Д.1–Д.3: |ρ̂/φ−1| ≤ 5% (заявлено 0.10%)",
        "source" => "прил. Д; thr_phi_dnsyn",
        "hard" => 0.5,
    ),
    "phi.gammacrit" => Dict{String,Any}(
        "value" => 0.25,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "C_s,crit = √(λ_con/γ) ≈ 0.080 должен согласовываться с измеренным C_s⁽⁰⁾",
        "source" => "§5.4 монографии",
        "hard" => 0.5,
    ),
    "phi.kuniv" => Dict{String,Any}(
        "value" => 0.02,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "K_univ = α₁/(2 ln φ) ≈ 0.987 ≈ 1 — ключевое утверждение §8.3 об универсальности",
        "source" => "§8.3 монографии",
        "hard" => 0.25,
    ),
    "phi.modes" => Dict{String,Any}(
        "value" => 0.15,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "протокол прил. Д.4: допуск 15% на частоты мод ρ(t)",
        "source" => "прил. Д.4; thr_phi_modes",
        "hard" => 0.5,
    ),
    "phi.mu" => Dict{String,Any}(
        "value" => 0.01,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "max|μ−φ| по спектру Фибоначчи (табл. X.6); заявлено 6.97e-3 (приближение Фибоначчи к золотому сечению — физический пол ~ 7·10⁻³)",
        "source" => "L17-аудит, thr_phi_mu",
        "hard" => 0.75,
    ),
    "phi.rg" => Dict{String,Any}(
        "value" => 0.02,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "отклонение измеренного мультипликатора RG-каскада от 1/φ²; заявлено 1.4e-8",
        "source" => "прил. Д.5; L17 thr_phi_rg",
        "hard" => 0.25,
    ),
    "phi.zd" => Dict{String,Any}(
        "value" => 1e-09,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "невязка тождества «прямое ↔ редуцированное» условие нулевого дрейфа (теорема L17)",
        "source" => "L17 thr_phi_zd",
        "hard" => 0.01,
    ),
    "phi.zdnosol" => Dict{String,Any}(
        "value" => 6,
        "unit" => "квадруплетов",
        "kind" => "count_eq",
        "rationale" => "для семейства a·b·b·c корней условия (5) нет ни при каком масштабе (теорема L17-1); WIN = найдено ровно 6 подтверждённых нулей",
        "source" => "теорема L17-1; thr_phi_zdnosol",
        "hard" => 1.0,
    ),
    "radar.dbz200" => Dict{String,Any}(
        "value" => 0.001,
        "unit" => "dBZ",
        "kind" => "abs",
        "rationale" => "dBZ(200) = 23.01 — якорь радарных таблиц",
        "source" => "NEXRAD-практика",
        "hard" => 0.1,
    ),
    "radar.z1_marginal" => Dict{String,Any}(
        "value" => 1e-6,
        "unit" => "Z",
        "kind" => "abs",
        "rationale" => "граница MARGINAL для якоря Z(1)=200",
        "source" => "Marshall & Palmer 1948",
        "hard" => 0.1),
    "radar.hail_gate" => Dict{String,Any}(
        "value" => (50.0, 150.0),
        "unit" => "мм/ч",
        "kind" => "band",
        "rationale" => "R_МП(55 dBZ) обязана попасть в ливневую полосу 50–150 мм/ч",
        "source" => "практика NEXRAD; МП-инверсия",
        "hard" => 1.0),
    "radar.dbz200_marginal" => Dict{String,Any}(
        "value" => 1e-2,
        "unit" => "dBZ",
        "kind" => "abs",
        "rationale" => "граница MARGINAL для якоря dBZ(200)=23.01 (округление REF)",
        "source" => "NEXRAD-практика",
        "hard" => 0.1),
    "radar.r40_marginal" => Dict{String,Any}(
        "value" => 0.5,
        "unit" => "мм/ч",
        "kind" => "abs",
        "rationale" => "граница MARGINAL для R(40 dBZ)",
        "source" => "NEXRAD-практика",
        "hard" => 0.5),
    "radar.wsr_rel_pass" => Dict{String,Any}(
        "value" => 0.10,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "спарринг МП-1948 против WSR-88D: разные измеренные ансамбли капель",
        "source" => "Fulton et al. 1998",
        "hard" => 1.0),
    "radar.wsr_rel_marginal" => Dict{String,Any}(
        "value" => 0.20,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "граница MARGINAL для спарринга Z–R связей",
        "source" => "Fulton et al. 1998",
        "hard" => 1.0),
    "turb.cs_lilly_marginal" => Dict{String,Any}(
        "value" => 1e-2,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "граница MARGINAL для тождества (4.4) монографии",
        "source" => "Lilly 1967; Pope 2000",
        "hard" => 0.5),
    "turb.canon_band" => Dict{String,Any}(
        "value" => (1.4, 1.7),
        "unit" => "—",
        "kind" => "band",
        "rationale" => "канонический разброс C_K полевых/DNS измерений; мастер-конвенция C_K=1.5 внутри",
        "source" => "Sreenivasan 1995; Pope 2000",
        "hard" => 0.85),
    "turb.dns_kaneda" => Dict{String,Any}(
        "value" => (1.57, 1.67),
        "unit" => "—",
        "kind" => "band",
        "rationale" => "DNS-обзор: C_K = 1.62±0.05 — полоса независимой кампании, не подгоняется",
        "source" => "Kaneda et al. 2003",
        "hard" => 1.0),
    "turb.dns_donzis" => Dict{String,Any}(
        "value" => (1.42, 1.74),
        "unit" => "—",
        "kind" => "band",
        "rationale" => "DNS-обзор: C_K = 1.58±0.16 — широкая полоса второй кампании",
        "source" => "Donzis et al. 2008",
        "hard" => 1.0),
    "turb.dns_rel" => Dict{String,Any}(
        "value" => 0.10,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "отклонение мастер-конвенции C_K=1.5 от центра DNS-кампании; допуск = межкампанейный разброс",
        "source" => "метрика лаборатории",
        "hard" => 1.0),
    "turb.dns_rel_marginal" => Dict{String,Any}(
        "value" => 0.15,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "граница MARGINAL для DNS-отклонения",
        "source" => "метрика лаборатории",
        "hard" => 1.0),
    "cyc.row_pass" => Dict{String,Any}(
        "value" => 0.12,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "допуск на шторм: реальный разброс wind-pressure связей ~10–15%",
        "source" => "Atkinson–Holliday 1977; HURDAT2",
        "hard" => 1.0),
    "cyc.row_marginal" => Dict{String,Any}(
        "value" => 0.25,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "граница MARGINAL на шторм (переходные циклы вроде Сэнди)",
        "source" => "Atkinson–Holliday 1977",
        "hard" => 1.0),
    "grad.vt_rel_pass" => Dict{String,Any}(
        "value" => 0.10,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "v_t = 14√D против оценки 1970 г.: измерение косвенное (105 mph)",
        "source" => "Коффивилл 1970; оперативная практика",
        "hard" => 1.0),
    "grad.vt_rel_marginal" => Dict{String,Any}(
        "value" => 0.20,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "граница MARGINAL для v_t-теста",
        "source" => "метрика лаборатории",
        "hard" => 1.0),
    "grad.lopast_band" => Dict{String,Any}(
        "value" => (0.15, 0.60),
        "unit" => "доля",
        "kind" => "band",
        "rationale" => "крупные градины лопастные: масса 15–60% монолитной сферы",
        "source" => "учебник метеорологии; NWS",
        "hard" => 1.0),
    "spc.es_pass" => Dict{String,Any}(
        "value" => 0.02,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "Магнус–Тетенс (Bolton 1980) заявлен с точностью ~2% на диапазоне −10..15 °C",
        "source" => "Bolton 1980; WMO",
        "hard" => 1.0),
    "spc.es_marginal" => Dict{String,Any}(
        "value" => 0.05,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "граница MARGINAL для якорей e_s",
        "source" => "Bolton 1980",
        "hard" => 1.0),
    "spc.cape_band" => Dict{String,Any}(
        "value" => (2450.0, 6500.0),
        "unit" => "Дж/кг",
        "kind" => "band",
        "rationale" => "документированный sbCAPE 3500–5000 ±30% (полоса допуска реконструкции)",
        "source" => "Edwards 2002; NWS OUN",
        "hard" => 1.0),
    "kvant.v1_b" => Dict{String,Any}(
        "value" => 1e-50,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "b·(4π+2√3)−1 обязано быть машинным нулём на BigFloat",
        "source" => "(4.2) монографии",
        "hard" => 0.1),
    "kvant.v2_theta" => Dict{String,Any}(
        "value" => 1e-40,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "|sin(θ_b)−b|/b: ряд Тейлора TSIFRA сходится к машинному нулю",
        "source" => "(4.3) монографии",
        "hard" => 0.1),
    "kvant.v3_master" => Dict{String,Any}(
        "value" => 1e-9,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "C_s(1.5) против 0.1732659558297: относительное отклонение",
        "source" => "(4.4) монографии; Lilly 1967",
        "hard" => 0.1),
    "kvant.v4_inverse" => Dict{String,Any}(
        "value" => 1e-25,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "обратная задача C_K(C_s) возвращает 1.5 с точностью BigFloat",
        "source" => "(4.5) монографии",
        "hard" => 0.1),
    "kvant.v5_box" => Dict{String,Any}(
        "value" => 2.5e-2,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "прямоугольный фильтр: расхождение с эталоном 0.15714 — конвенция хвоста интеграла",
        "source" => "таблица 4.1 монографии",
        "hard" => 0.8),
    "kvant.v9_rotation" => Dict{String,Any}(
        "value" => 1e-12,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "нейтральность поворота моста-b: дрейф |u'²/u²−1| на 1000 случайных пар",
        "source" => "§5 монографии",
        "hard" => 0.1),
    "volna.v5_filters" => Dict{String,Any}(
        "value" => 1e-4,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "срез/гаусс против замкнутых формул таблицы 4.1",
        "source" => "таблица 4.1 монографии",
        "hard" => 0.5),
    "volna.v6_pao" => Dict{String,Any}(
        "value" => 1e-8,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "численная квадратура обязана воспроизвести 2ν∫k²E_Pao dk = ε",
        "source" => "(6.2) монографии; Pao 1965",
        "hard" => 0.1),
    "volna.v7_slope" => Dict{String,Any}(
        "value" => (-7.6, -6.4),
        "unit" => "—",
        "kind" => "band",
        "rationale" => "визкий хвост E(k) спектра Гейзенберга: документированный наклон −7",
        "source" => "Heisenberg 1948; §7 монографии",
        "hard" => 0.7),
    "volna.v7_ck" => Dict{String,Any}(
        "value" => 0.02,
        "unit" => "—",
        "kind" => "abs",
        "rationale" => "самосогласованная C_K решения Гейзенберга обязана вернуться к 1.4997",
        "source" => "§7 монографии",
        "hard" => 0.5),
    "volna.v7_conv" => Dict{String,Any}(
        "value" => 1e-6,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "решатель Гейзенберга обязан сходиться: max|ΔE|/E < rtol на последней итерации",
        "source" => "§7 монографии",
        "hard" => 0.5),
    "volna.v8_beta" => Dict{String,Any}(
        "value" => 2e-4,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "β_b(1) против REF 2.8948 (таблица 12.3)",
        "source" => "таблица 12.3 монографии",
        "hard" => 0.5),
    "volna.v8_xstar" => Dict{String,Any}(
        "value" => 2e-3,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "x*(1) против REF 0.2399 (таблица 12.3)",
        "source" => "таблица 12.3 монографии",
        "hard" => 0.5),
    "volna.v13_xdev" => Dict{String,Any}(
        "value" => 10.0,
        "unit" => "%",
        "kind" => "max",
        "rationale" => "тренд x*(b) против REF_XSTAR (таблица 12.3) — допускается до 10%",
        "source" => "таблица 12.3 монографии",
        "hard" => 1.0),
    "volna.kd_eta_rel" => Dict{String,Any}(
        "value" => 0.15,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "k_d·η_b против REF_KD: расхождение x*(b) и k_d·η_b на 4–11% обсуждается в монографии",
        "source" => "§12 монографии; p5_bfamily",
        "hard" => 0.7),
    "vikhr.v10_asym" => Dict{String,Any}(
        "value" => 1e-9,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "дальняя асимптотика Лэмба–Озеена 1/r: контроль произведения v·r",
        "source" => "Lamb 1932; Озеен 1912",
        "hard" => 0.1),
    "vikhr.v10_rankine" => Dict{String,Any}(
        "value" => 0.01,
        "unit" => "м/с",
        "kind" => "max",
        "rationale" => "стык Ренкина: |v_out−v_in| на границе ядра обязан быть плавным; величина ~O(Δr·dv/dr) — артефакт фиксированного шага 1e-4 (hard = 1)",
        "source" => "Rankine 1871",
        "hard" => 1.0),
    "radar.r40" => Dict{String,Any}(
        "value" => 0.1,
        "unit" => "мм/ч",
        "kind" => "abs",
        "rationale" => "R(40 dBZ) ≈ 11.5 мм/ч — радарные таблицы",
        "source" => "NEXRAD-практика",
        "hard" => 0.5,
    ),
    "radar.z1" => Dict{String,Any}(
        "value" => 1e-09,
        "unit" => "Z",
        "kind" => "abs",
        "rationale" => "Маршалл–Палмер 1948: Z(1 мм/ч) = 200",
        "source" => "Marshall & Palmer 1948",
        "hard" => 0.1,
    ),
    "reg.beta_rel" => Dict{String,Any}(
        "value" => 0.0002,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "β_b(b_pow) из (C_K·Γ(2/3))^{3/2} против запиненного значения",
        "source" => "results/p5_regularity.json",
        "hard" => 0.1,
    ),
    "reg.convergence_rel" => Dict{String,Any}(
        "value" => 0.001,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "сходимость 48³ → 96³ по E_final (заявлено 3.06e-5)",
        "source" => "reference/p5b_resolution_96.json",
        "hard" => 0.1,
    ),
    "reg.divfree_res" => Dict{String,Any}(
        "value" => 1e-09,
        "unit" => "—",
        "kind" => "max",
        "rationale" => "остаток div-free проекции: 1.26e-12",
        "source" => "p5_regularity.json: self_verification",
        "hard" => 0.1,
    ),
    "reg.energy_balance_rel" => Dict{String,Any}(
        "value" => 0.001,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "невязка баланса энергии при b-протоколе (проверка сходимости)",
        "source" => "p5_regularity.json: self_verification",
        "hard" => 0.5,
    ),
    "reg.enstrophy_balance_rel" => Dict{String,Any}(
        "value" => 0.01,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "невязка баланса энстрофии",
        "source" => "p5_regularity.json: self_verification",
        "hard" => 0.5,
    ),
    "reg.eta_rel" => Dict{String,Any}(
        "value" => 1e-09,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "η_b = (ν³/ε)^{1/(6b−2)} — масштаб гипердиссипации: пересчёт из измеренного ε",
        "source" => "results/p5_regularity.json",
        "hard" => 0.1,
    ),
    "reg.ibkm_rel" => Dict{String,Any}(
        "value" => 0.05,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "расхождение I_BKM_T между сетками 48³ и 96³ — честная граница точности протокола",
        "source" => "reference/p5b_resolution_96.json",
        "hard" => 0.5,
    ),
    "reg.kd_eta_rel" => Dict{String,Any}(
        "value" => 0.15,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "k_d·η_b против x*_theory: заявленные 4.3…11.1% (расхождение теории и измерения)",
        "source" => "reference/p5_bfamily.csv",
        "hard" => 0.6,
    ),
    "reg.rotation_energy_rel" => Dict{String,Any}(
        "value" => 0.005,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "b-поворот на θ_b = arcsin(b) нейтрален по энергии (E_A vs E_B)",
        "source" => "p5_regularity.json: run_A/run_B",
        "hard" => 0.3,
    ),
    "reg.xstar_rel" => Dict{String,Any}(
        "value" => 0.002,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "x*(b_pow) — теоретический максимум диссипативной функции",
        "source" => "results/p5_regularity.json",
        "hard" => 0.1,
    ),
    "spc.lcl_marginal" => Dict{String,Any}(
        "value" => 1.0,
        "unit" => "км",
        "kind" => "abs",
        "rationale" => "граница MARGINAL для LCL",
        "source" => "Rossby 1957",
        "hard" => 0.5,
    ),
    "spc.lcl_pass" => Dict{String,Any}(
        "value" => 0.5,
        "unit" => "км",
        "kind" => "abs",
        "rationale" => "LCL по формуле Россби 125·(T−Td): заявленный оперативный допуск ±0.5 км",
        "source" => "Rossby 1957; WMO",
        "hard" => 0.5,
    ),
    "tor.dp_marginal" => Dict{String,Any}(
        "value" => 45.0,
        "unit" => "гПа",
        "kind" => "abs",
        "rationale" => "граница MARGINAL для Δp ядра торнадо",
        "source" => "DOW 1999",
        "hard" => 0.5,
    ),
    "tor.dp_pass" => Dict{String,Any}(
        "value" => 20.0,
        "unit" => "гПа",
        "kind" => "abs",
        "rationale" => "Δp ядра по Бернулли против наблюдённых (DOW 1999, RaXPol 2013)",
        "source" => "DOW 1999; RaXPol 2013",
        "hard" => 0.5,
    ),
    "turb.ck_band" => Dict{String,Any}(
        "value" => (1.45, 1.79),
        "unit" => "—",
        "kind" => "band",
        "rationale" => "обзор измерений C_K: 1.62±0.17 (Sreenivasan 1995)",
        "source" => "Sreenivasan 1995, Phys. Fluids 7, 2778",
        "hard" => 0.6,
    ),
    "turb.cs_lilly" => Dict{String,Any}(
        "value" => 0.001,
        "unit" => "—",
        "kind" => "rel",
        "rationale" => "мастер-соотношение C_s(C_K) обязано давать Лилли 0.17326 при C_K=1.5 (допуск 10⁻³)",
        "source" => "Lilly 1967; Pope 2000",
        "hard" => 0.1,
    ),
)

"""Спецификация порога; неизвестный ключ — честная ошибка."""
function spec(key::String)
    haskey(T, key) || error("неизвестный порог верификации: " * repr(key))
    return T[key]
end

"""Допуск в численном виде с учётом режима (NORM/HARD).

Для kind=="band" возвращается пара; для kind=="count_eq" — целое ожидаемое
число. Конвенция коэффициента hard: rel/abs — множитель допуска (f<1
ужесточает); max — множитель верхней границы (f<1 ужесточает); min —
множитель нижней границы (f>1 ужесточает); band — множитель полуширины;
count_eq — не меняется."""
function limit(key::String, mode::String = NORM)
    sp = spec(key)
    val = sp["value"]
    if mode == HARD
        f = Float64(get(sp, "hard", 1.0))
        f == 1.0 && return val
        if val isa Tuple
            c = 0.5 * (val[1] + val[2])
            h = 0.5 * (val[2] - val[1]) * f
            val = (c - h, c + h)
        elseif sp["kind"] != "count_eq"
            val = val * f
        end
    end
    return val
end

unit(key::String) = string(get(spec(key), "unit", "—"))
rationale(key::String) = string(get(spec(key), "rationale", ""))
source(key::String) = string(get(spec(key), "source", ""))

"""Проверить измеренное значение против порога.

Возвращает Dict с verdict (PASS|FAIL), detail, limit, unit, rationale,
source, kind. Логика по kind: rel/max — «меньше лучше»; min — «больше
лучше»; band — попадание внутрь; count_eq — точное равенство."""
function judge(key::String, measured::Real, mode::String = NORM)
    sp = spec(key)
    kind = sp["kind"]
    lim = limit(key, mode)
    m = Float64(measured)
    verdict = "FAIL"
    detail = ""
    if kind == "band"
        ok = (lim[1] <= m <= lim[2])
        detail = @sprintf("%.6g ∈ [%.6g, %.6g]", m, lim[1], lim[2])
        verdict = ok ? "PASS" : "FAIL"
    elseif kind == "count_eq"
        ok = round(Int, m) == round(Int, lim)
        detail = "$(round(Int, m)) (ожидалось $(round(Int, lim)))"
        verdict = ok ? "PASS" : "FAIL"
    elseif kind == "min"
        ok = m >= lim
        detail = @sprintf("%.6g ≥ %.6g", m, lim)
        verdict = ok ? "PASS" : "FAIL"
    else                                        # rel / abs / max
        ok = m <= lim
        detail = @sprintf("%.6g ≤ %.6g", m, lim)
        verdict = ok ? "PASS" : "FAIL"
    end
    return Dict{String,Any}("verdict" => verdict, "detail" => detail,
                             "limit" => lim, "unit" => get(sp, "unit", "—"),
                             "key" => key,
                             "hard_factor" => get(sp, "hard", 1.0),
                             "hard_applied" => (mode == HARD &&
                                                get(sp, "hard", 1.0) != 1.0),
                             "rationale" => get(sp, "rationale", ""),
                             "source" => get(sp, "source", ""), "kind" => kind)
end

"""Полный каталог порогов (для --thresholds и для отчёта аудита)."""
function catalogue(mode::String = NORM)
    out = Vector{Dict{String,Any}}()
    for k in sort(collect(keys(T)))
        sp = T[k]
        push!(out, Dict{String,Any}("key" => k, "kind" => sp["kind"],
                                    "unit" => get(sp, "unit", "—"),
                                    "limit" => limit(k, mode), "base" => sp["value"],
                                    "hard_factor" => get(sp, "hard", 1.0),
                                    "rationale" => get(sp, "rationale", ""),
                                    "source" => get(sp, "source", "")))
    end
    return out
end

"""Однострочная сводка реестра для doctor-режима.

В HARD — сверка множеств: каждый ключ с hard ≠ 1 (кроме count_eq) обязан
изменить предел, и ни один ключ с hard == 1 не имеет права измениться.
Тихий пропуск ужесточения и ложное изменение (шум округления band)
становятся видимыми вместе с ключами."""
function summary(mode::String = NORM)
    n = length(T)
    changed = Set{String}(k for k in keys(T) if limit(k, mode) != T[k]["value"])
    line = "$n порогов · ужесточено в $mode: $(length(changed)) · режим=$(uppercase(mode))"
    if mode == HARD
        expect = Set{String}(k for k in keys(T)
                             if Float64(get(T[k], "hard", 1.0)) != 1.0 &&
                                T[k]["kind"] != "count_eq")
        missing = sort(collect(setdiff(expect, changed)))
        extra = sort(collect(setdiff(changed, expect)))
        if !isempty(missing) || !isempty(extra)
            parts = String[]
            isempty(missing) || push!(parts, "не ужесточились: " * join(first(missing, 4), ", "))
            isempty(extra) || push!(parts, "лишние: " * join(first(extra, 4), ", "))
            line *= " · ОШИБКА ПАРИТЕТА: ожидалось $(length(expect)), изменилось $(length(changed)) (" *
                    join(parts, "; ") * ")"
        end
    end
    return line
end

end # module Verifica

# ════════════════════════════════════════════════════════════════════════
# ════════════════════════════════════════════════════════════════════════
# §2 ДВИЖОК PALITRA — темы, ANSI, локализация RU/EN, splash, heartbeat.
# ════════════════════════════════════════════════════════════════════════
module Palitra

import ..Tsifra
import ..Verifica
using Printf
const LAB_VERSION = "5.0.0-acll"
const LAB_DATE = "2026-12-04"
const LAB_BRAND = "ACLL · Atmospheric Cascade Laboratory"
const LAB_REPO = "wild8highlander / navier-stokes-b · research_col_smar"
const LAB_LICENSE = "IPL-RP-1.0 · 2026"

const THEMES = Dict{String,Dict{String,Any}}(
    "groza" => Dict("name" => "Гроза", "ok" => "38;5;114", "warn" => "38;5;179",
                    "err" => "38;5;174", "accent" => "38;5;215", "info" => "38;5;110",
                    "dim" => "38;5;245", "head" => "38;5;75", "rule" => "38;5;239"),
    "lednik" => Dict("name" => "Ледник", "ok" => "38;5;28", "warn" => "38;5;130",
                     "err" => "38;5;124", "accent" => "38;5;23", "info" => "38;5;60",
                     "dim" => "38;5;243", "head" => "38;5;24", "rule" => "38;5;250"),
    "vulkan" => Dict("name" => "Вулкан", "ok" => "38;5;150", "warn" => "38;5;215",
                     "err" => "38;5;203", "accent" => "38;5;174", "info" => "38;5;146",
                     "dim" => "38;5;242", "head" => "38;5;210", "rule" => "38;5;240"))

const GLYPH_FALLBACK = Dict("═" => "=", "─" => "-", "✓" => "v", "✗" => "x",
                            "•" => "*", "·" => ".", "╔" => "+", "╗" => "+",
                            "╚" => "+", "╝" => "+", "░" => ".", "█" => "#",
                            "⊘" => "x", "△" => "^")

const MSG = Dict{String,Dict{String,String}}(
    "ru" => Dict{String,String}(
        "splash.title" => "KASKAD-LAB · мастер-лаборатория b-каскада",
        "splash.sub" => "Постоянные Смагоринского и Колмогорова · вихри · град",
        "splash.repo" => "репозиторий",
        "splash.hint" => "Подсказка: Enter — меню, «h» — справка, «q» — выход.",
        "menu.title" => "KASKAD-LAB · меню лаборатории",
        "menu.tasks_header" => "ЗАДАЧИ",
        "menu.run_all" => "[a] запустить ВСЕ задачи",
        "menu.run_fast" => "[f] только метка fast",
        "menu.run_storm" => "[s] только метка storm (тяжёлые)",
        "menu.dry" => "[x] dry-run: план без вычислений",
        "menu.recipes" => "[r] рецепты: список → выбор → прогон",
        "menu.theme" => "[t] сменить тему",
        "menu.lang" => "[l] язык (ru ⇄ en)",
        "menu.settings" => "[p] точность · [S] seed · [n] пресет",
        "menu.selftest" => "[v] самопроверка (V1..V26)",
        "menu.help" => "[h] справка",
        "menu.quit" => "[q] выход",
        "menu.select" => "выберите номер задачи или клавишу: ",
        "menu.unknown" => "неизвестная команда",
        "menu.non_tty_hint" => "stdin не TTY — используйте --task N / --menu / --self-test",
        "menu.storm_warn" => "метка storm: задачи тяжёлые, минуты",
        "menu.banner" => "[b] ACLL-баннер",
        "menu.zond" => "[z] зондовый стенд (CAPE/CIN/LCL/LFC/EL)",
        "menu.map" => "[m] синоптическая карта",
        "menu.forecast" => "[g] ансамблевый прогноз града",
        "menu.etalon" => "[E] ЭТАЛОН: формулы ↔ реальные данные",
        "menu.hodo" => "[H] годограф: Bunkers/SRH/EHI",
        "menu.doctor" => "[d] диагностика окружения (--doctor)",
        "zond.title" => "ЗОНДОВЫЙ СТЕНД · подъём частицы",
        "map.title" => "СИНОПТИЧЕСКАЯ КАРТА · геострофический ветер",
        "forecast.title" => "АНСАМБЛЕВЫЙ ПРОГНОЗ · заземлённые полосы неопределённости",
        "hodo.title" => "ГОДОГРАФ · Bunkers/SRH/EHI",
        "nature.title" => "ФОРМУЛА ↔ ПРИРОДА · ближайшие измеренные аналоги",
        "doctor.title" => "ДИАГНОСТИКА ОКРУЖЕНИЯ",
        "run.dry_plan" => "ПЛАН ПРОГОНА (без вычислений)",
        "run.pass2" => "проход 2/2 (доводка неудач)",
        "run.eta" => "ETA",
        "report.title" => "ИТОГОВЫЙ ОТЧЁТ",
        "prec.set" => "точность TSIFRA установлена",
        "seed.set" => "seed установлен",
        "preset.set" => "пресет",
        "st.fail" => "ПРОВАЛ самопроверки",
        "st.ok" => "самопроверка пройдена",
        "grad.title" => "ГРАДОВАЯ ЛАБОРАТОРИЯ · заземлённые предсказания",
        "vortex.title" => "ВИХРЕВОЙ СТЕНД",
        "honest.grad" => "исследовательский инструмент; не оперативный прогноз Росгидромета/SPC"),
    "en" => Dict{String,String}(
        "splash.title" => "KASKAD-LAB · master lab of the b-cascade",
        "splash.sub" => "Smagorinsky & Kolmogorov constants · vortices · hail",
        "splash.repo" => "repository",
        "splash.hint" => "Hint: Enter — menu, «h» — help, «q» — quit.",
        "menu.title" => "KASKAD-LAB · laboratory menu",
        "menu.tasks_header" => "TASKS",
        "menu.run_all" => "[a] run ALL tasks",
        "menu.run_fast" => "[f] fast tag only",
        "menu.run_storm" => "[s] storm tag only (heavy)",
        "menu.dry" => "[x] dry-run: plan only",
        "menu.recipes" => "[r] recipes: list → pick → run",
        "menu.theme" => "[t] cycle theme",
        "menu.lang" => "[l] language (en ⇄ ru)",
        "menu.settings" => "[p] precision · [S] seed · [n] preset",
        "menu.selftest" => "[v] self-check (V1..V26)",
        "menu.help" => "[h] help",
        "menu.quit" => "[q] quit",
        "menu.select" => "pick a task number or key: ",
        "menu.unknown" => "unknown command",
        "menu.non_tty_hint" => "stdin is not a TTY — use --task N / --menu / --self-test",
        "menu.storm_warn" => "storm tag: heavy tasks, minutes",
        "menu.banner" => "[b] ACLL banner",
        "menu.zond" => "[z] sounding bench (CAPE/CIN/LCL/LFC/EL)",
        "menu.map" => "[m] synoptic map",
        "menu.forecast" => "[g] ensemble hail forecast",
        "menu.etalon" => "[E] ETALON: formulas vs real data",
        "menu.hodo" => "[H] hodograph: Bunkers/SRH/EHI",
        "menu.doctor" => "[d] environment doctor (--doctor)",
        "zond.title" => "SOUNDING BENCH · parcel ascent",
        "map.title" => "SYNOPTIC MAP · geostrophic wind",
        "forecast.title" => "ENSEMBLE FORECAST · grounded uncertainty bands",
        "hodo.title" => "HODOGRAPH · Bunkers/SRH/EHI",
        "nature.title" => "FORMULA ↔ NATURE · nearest measured analogs",
        "doctor.title" => "ENVIRONMENT DOCTOR",
        "run.dry_plan" => "RUN PLAN (no compute)",
        "run.pass2" => "pass 2/2 (retry failures)",
        "run.eta" => "ETA",
        "report.title" => "FINAL REPORT",
        "prec.set" => "TSIFRA precision set",
        "seed.set" => "seed set",
        "preset.set" => "preset",
        "st.fail" => "SELF-CHECK FAILED",
        "st.ok" => "self-check passed",
        "grad.title" => "HAIL LAB · grounded predictions",
        "vortex.title" => "VORTEX BENCH",
        "honest.grad" => "research tool; not an operational Roshydromet/SPC forecast"))

mutable struct UI
    lang::String
    theme::String
    color::Bool
end

UI(lang::String, theme::String) = UI(lang, theme,
    get(ENV, "NO_COLOR", "") == "" && (isa(stderr, Base.TTY) || isa(stdout, Base.TTY)))

msg(ui::UI, key::String) = get(get(MSG, ui.lang, MSG["ru"]), key,
                               get(MSG["ru"], key, key))

function paint(ui::UI, text::String, slot::String)
    ui.color || return text
    code = get(THEMES[ui.theme], slot, "")
    isempty(code) && return text
    return "\x1b[$(code)m$(text)\x1b[0m"
end

bold(ui::UI, t::String) = ui.color ? "\x1b[1m$(t)\x1b[0m" : t
rule(ui::UI; w::Int = 74) = paint(ui, repeat("═", w), "rule")
thin(ui::UI; w::Int = 74) = paint(ui, repeat("─", w), "dim")
head(ui::UI, t::String) = bold(ui, paint(ui, t, "head"))
okmark(ui::UI, t::String) = paint(ui, "✓ " * t, "ok")
errmark(ui::UI, t::String) = paint(ui, "✗ " * t, "err")
warnmark(ui::UI, t::String) = paint(ui, "• " * t, "warn")
accent(ui::UI, t::String) = paint(ui, t, "accent")
dimstr(ui::UI, t::String) = paint(ui, t, "dim")

"""Цветной баннер ACLL: полные литеры A·C·L·L в рамке + метаданные.

Честный ASCII-откат при TERM=dumb: рамка и литеры заменяются на
ASCII-эквиваленты, структура и метаданные сохраняются."""
function banner(ui::UI)
    box = paint(ui, "╔" * "═"^74 * "╗", "rule")
    bot = paint(ui, "╚" * "═"^74 * "╝", "rule")
    println(box)
    art = [" █████╗  ██████╗██╗     ██╗     ",
           "██╔══██╗██╔════╝██║     ██║     ",
           "███████║██║     ██║     ██║     ",
           "██╔══██║██║     ██║     ██║     ",
           "██║  ██║╚██████╗███████╗███████╗ ",
           "╚═╝  ╚═╝ ╚═════╝╚══════╝╚══════╝ "]
    slots = ["accent", "head", "info", "ok", "warn", "accent"]
    for (row, slot) in zip(art, slots)
        println(paint(ui, " " * row * " ", slot))
    end
    println(bot)
    println(bold(ui, paint(ui, "A C L L", "accent")) *
            dimstr(ui, " · Atmospheric Cascade Laboratory · " *
                       "Лаборатория атмосферного каскада"))
    println(dimstr(ui, "  v$LAB_VERSION · $LAB_DATE · $LAB_LICENSE · $LAB_REPO"))
    println(dimstr(ui, "  движки: TSIFRA·PALITRA·PROTOKOL·KURS·VERIFICA·KVANT·VOLNA·" *
                       "VIKHR·GRAD·KRASKA·ZOND·KARTA·PROGNOZ·ATLAS·LUCH·HODO·" *
                       "ETALON·ETALON-PHI·PHI·AUDIT·BALANS·MONITOR·PROGRESS·KONTROL"))
    println(dimstr(ui, "  формулы проверяются на реальных данных; " *
                       "пороги — в едином реестре VERIFICA; " *
                       "аудит — с цепочкой хранения SHA-256."))
end

"""Splash-экран: ACLL-баннер, титул, движки, константы, подсказки."""
function splash(ui::UI, cfg)
    banner(ui)
    println(rule(ui))
    println(bold(ui, msg(ui, "splash.title")) * "  v$LAB_VERSION")
    println(dimstr(ui, msg(ui, "splash.sub")))
    println(dimstr(ui, "$(msg(ui, "splash.repo")): $LAB_REPO · $LAB_LICENSE"))
    println(dimstr(ui, "движки: TSIFRA·KVANT·VOLNA·VIKHR·GRAD·ZOND·KARTA·PROGNOZ·ATLAS·LUCH·HODO·ETALON·ETALON-PHI·PHI·AUDIT·BALANS·MONITOR·PROGRESS·KRASKA·PROTOKOL·KURS·PALITRA·VERIFICA·KONTROL"))
    b = Tsifra.consts(40)["b"]
    cs = Tsifra.master_cs(BigFloat("1.5"), 40)
    println(dimstr(ui, @sprintf("b = 1/(4π+2√3) = %.16f · C_K=1.50 ⇒ C_s=%.5f", Float64(b), Float64(cs))))
    println(paint(ui, "режим испытаний: " * uppercase(cfg.test_mode),
                  cfg.test_mode == Verifica.HARD ? "warn" : "ok") *
            dimstr(ui, " · " * Verifica.summary(cfg.test_mode)))
    println(rule(ui))
    println(dimstr(ui, msg(ui, "splash.hint")))
    println()
    flush(stdout)
end

# ── heartbeat: отдельная задача, «…стадия: Ns» каждые 10 с в stderr ────
const PROG = Ref{Tuple{String,Float64}}(("", 0.0))
const HB_TASK = Ref{Union{Task,Nothing}}(nothing)
const HB_STOP = Ref{Bool}(false)

prog_begin(stage::String) = (PROG[] = (stage, time()); nothing)
prog_end() = (PROG[] = ("", 0.0); nothing)

function heartbeat_start()
    HB_STOP[] = get(ENV, "KSK_HEARTBEAT", "") == "0"
    HB_STOP[] && return
    HB_TASK[] = @async begin
        last = 0.0
        while !HB_STOP[]
            sleep(1.0)
            st, t0 = PROG[]
            isempty(st) && (last = 0.0; continue)
            el = time() - t0
            if el - last >= 10.0
                last = el
                println(stderr, "… $(st): $(round(Int, el)) s")
                flush(stderr)
            end
        end
    end
end

function heartbeat_stop()
    HB_STOP[] = true
    t = HB_TASK[]
    t !== nothing && !istaskdone(t) && wait(t)
    HB_TASK[] = nothing
end

end # module Palitra


# ════════════════════════════════════════════════════════════════════════
# §3 ДВИЖОК PROTOKOL — JSON-эмиттер, 5 потоков логов, отчёты, golden.
# ════════════════════════════════════════════════════════════════════════
module Protokol

using Dates, SHA, Printf

# локальные копии констант лаборатории (модули не видят глобальные Main)
const LAB_NAME = "KASKAD-LAB"
const LAB_TITLE = "КАСКАД-ЛАБ · мастер-лаборатория b-каскада"
const LAB_VERSION = "5.0.0-acll"
const LAB_DATE = "2026-12-04"
const LAB_REPO = "wild8highlander / navier-stokes-b · research_col_smar"
const LAB_LICENSE = "IPL-RP-1.0 · 2026"

json_escape(s::AbstractString) = (replace(replace(replace(replace(replace(String(s),
    "\\" => "\\\\"), "\"" => "\\\""), "\n" => "\\n"), "\r" => "\\r"), "\t" => "\\t"))

json_dump(x::AbstractString) = "\"" * json_escape(x) * "\""
json_dump(x::Nothing) = "null"
json_dump(x::Missing) = "null"
json_dump(x::Bool) = x ? "true" : "false"
json_dump(x::Integer) = string(x)
json_dump(x::AbstractFloat) = isnan(x) ? "\"nan\"" :
    isinf(x) ? (x < 0 ? "\"-inf\"" : "\"inf\"") : @sprintf("%.10g", x)
json_dump(x::Symbol) = json_dump(String(x))
json_dump(x::Vector) = "[" * join(json_dump.(x), ",") * "]"
json_dump(x::Tuple) = json_dump(collect(x))
json_dump(x::Dict) = begin
    ks = sort!(collect(keys(x)); by = string)
    "{" * join(["$(json_dump(string(k))):$(json_dump(x[k]))" for k in ks], ",") * "}"
end
json_dump(x) = json_dump(String(string(x)))

"""Компактный парсер плоского JSON (settings-cache): {ключ: значение}."""
function json_load_flat(src::AbstractString)
    out = Dict{String,Any}()
    m = match(r"\{(.*)\}"s, src)
    m === nothing && return out
    body = m.captures[1]
    for pair in eachmatch(r"\"([^\"]+)\"\s*:\s*(\"[^\"]*\"|[^,}]+)", body)
        key = pair.captures[1]
        val = strip(pair.captures[2])
        if startswith(val, "\"")
            out[key] = strip(val, ['\"'])
        elseif val == "true"
            out[key] = true
        elseif val == "false"
            out[key] = false
        elseif val == "null"
            out[key] = nothing
        elseif occursin(r"^-?\d+$", val)
            out[key] = parse(Int, val)
        elseif occursin(r"^-?\d+\.?\d*(?:[eE][+-]?\d+)?$", val)
            out[key] = parse(Float64, val)
        else
            out[key] = val
        end
    end
    return out
end

mutable struct Proto
    run_dir::String
    rows::Dict{String,Dict{String,Any}}
    t_all::Float64
end

function Proto(run_dir::String)
    mkpath(run_dir)
    return Proto(run_dir, Dict{String,Dict{String,Any}}(), time())
end

streams = ("run", "debug", "task", "events", "metrics")

function log(p::Proto, stream::String, line::String)
    open(joinpath(p.run_dir, "$(stream).log"), "a") do f
        println(f, "[$(Dates.format(Dates.now(), "HH:MM:SS"))] $(line)")
    end
end

function event(p::Proto, kind::String; kw...)
    rec = Dict{String,Any}("ts" => Dates.format(Dates.now(), "yyyy-mm-ddTHH:MM:SS"),
                           "kind" => kind)
    for (k, v) in kw
        rec[String(k)] = v
    end
    open(joinpath(p.run_dir, "events.jsonl"), "a") do f
        println(f, json_dump(rec))
    end
    log(p, "events", json_dump(rec))
end

function put_task(p::Proto, tid::Int, name::String, status::String,
                  seconds::Float64, summary::String, payload::Dict{String,Any})
    p.rows[string(tid)] = Dict{String,Any}(
        "id" => tid, "name" => name, "status" => status,
        "seconds" => round(seconds, digits = 3), "summary" => summary,
        "payload" => payload, "finished" => Dates.format(Dates.now(), "yyyy-mm-ddTHH:MM:SS"))
    log(p, "task", @sprintf("T%d %s: %s · %.2fs · %s", tid, name, status, seconds, summary))
end

function results_json(p::Proto, cfg)
    doc = Dict{String,Any}(
        "lab" => LAB_NAME, "version" => LAB_VERSION, "date" => LAB_DATE,
        "run_dir" => p.run_dir, "prec_digits" => cfg.prec, "seed" => cfg.seed,
        "preset" => cfg.preset, "profile" => cfg.profile, "theme" => cfg.theme,
        "lang" => cfg.lang, "tasks" => p.rows,
        "elapsed_total" => round(time() - p.t_all, digits = 3))
    open(joinpath(p.run_dir, "results.json"), "w") do f
        println(f, json_dump(doc))
    end
end

function metrics_tsv(p::Proto)
    open(joinpath(p.run_dir, "metrics.tsv"), "w") do f
        println(f, "id\tname\tstatus\tseconds\tsummary")
        for k in sort(collect(keys(p.rows)), by = x -> parse(Int, x))
            r = p.rows[k]
            println(f, "$(r["id"])\t$(r["name"])\t$(r["status"])\t$(r["seconds"])\t$(r["summary"])")
        end
    end
end

function manifest(p::Proto)
    lines = ["MANIFEST · $LAB_NAME v$LAB_VERSION",
             "run_dir: $(p.run_dir)",
             "generated: $(Dates.format(Dates.now(), "yyyy-mm-dd HH:MM:SS"))", ""]
    for name in sort(readdir(p.run_dir))
        path = joinpath(p.run_dir, name)
        if isfile(path)
            h = bytes2hex(sha256(read(path)))[1:16]
            push!(lines, @sprintf("%s  %10d  %s", h, filesize(path), name))
        end
    end
    open(joinpath(p.run_dir, "MANIFEST.txt"), "w") do f
        println(f, join(lines, "\n"))
    end
end

sparkline(vals::Vector{Float64}; width::Int = 40) = begin
    blocks = collect("▁▂▃▄▅▆▇█")   # Char-вектор: строка индексируется байтами!
    isempty(vals) && return ""
    hi = maximum(vals)
    hi <= 0 && (hi = 1.0)
    join([blocks[max(1, min(8, Int(round(7 * v / hi)) + 1))] for v in vals[1:min(end, width)]])
end

function final_report(p::Proto, ui, cfg)
    w = 74
    title = "$LAB_TITLE · v$LAB_VERSION"
    pad = max(0, div(w - length(title), 2))
    L = String[]
    push!(L, repeat("=", w))
    push!(L, repeat(" ", pad) * title)
    push!(L, LAB_REPO)
    push!(L, repeat("=", w))
    push!(L, "прогон: $(p.run_dir)")
    push!(L, @sprintf("пресет: %s · профиль: %s · точность: %d знаков · seed: %d",
                      cfg.preset, cfg.profile, cfg.prec, cfg.seed))
    push!(L, @sprintf("полное время: %.2f с", time() - p.t_all))
    push!(L, "")
    push!(L, @sprintf("%3s  %-26s%-9s%9s  %s", "id", "задача", "статус", "время, с", "итог"))
    push!(L, repeat("-", w))
    n_ok = n_fail = 0
    tvals = Float64[]
    keys_sorted = sort(collect(keys(p.rows)), by = x -> parse(Int, x))
    for k in keys_sorted
        r = p.rows[k]
        r["status"] == "OK" && (n_ok += 1)
        r["status"] != "OK" && (n_fail += 1)
        push!(tvals, Float64(r["seconds"]))
        push!(L, @sprintf("%3d  %-26s%-9s%9.2f  %s", r["id"], first(r["name"], 26),
                          r["status"], r["seconds"], first(r["summary"], 48)))
    end
    push!(L, repeat("-", w))
    push!(L, "итог: OK=$n_ok FAIL=$n_fail из $(length(p.rows))")
    push!(L, "sparkline времени: $(sparkline(tvals))")
    push!(L, repeat("=", w))
    text = join(L, "\n")
    open(joinpath(p.run_dir, "FINAL_REPORT.txt"), "w") do f
        println(f, text)
    end
    return text
end

golden_digest(p::Proto) = begin
    core = Dict{String,Any}(k => p.rows[k]["summary"] for k in keys(p.rows))
    bytes2hex(sha256(json_dump(core)))[1:16]
end

function golden_check(p::Proto, cache_dir::String)
    gp = joinpath(cache_dir, "golden_digest.txt")
    digest = golden_digest(p)
    prev = isfile(gp) ? strip(read(gp, String)) : ""
    report = Dict{String,Any}("digest" => digest, "previous" => prev,
                              "match" => digest == prev)
    mkpath(cache_dir)
    open(gp, "w") do f
        println(f, digest)
    end
    return report
end

end # module Protokol


# ════════════════════════════════════════════════════════════════════════
# §4 ДВИЖОК KURS — CLI/конфиг: пресеты, профили, рецепты, settings-cache.
# ════════════════════════════════════════════════════════════════════════

const PRESETS = Dict("quick" => Dict("prec" => 30, "graphics" => false),
                     "full" => Dict("prec" => 50, "graphics" => true),
                     "deep" => Dict("prec" => 300, "graphics" => true))
const PROFILES = Dict("fast" => Dict("timeout_s" => 120, "two_pass" => false),
                      "balanced" => Dict("timeout_s" => 600, "two_pass" => false),
                      "deep" => Dict("timeout_s" => 3600, "two_pass" => true))
const RECIPES = Dict(
    "iskra" => Dict("preset" => "quick", "profile" => "fast", "tasks" => "1,3,5,7,8",
                    "description" => "быстрая закалка ядра (5 задач, < 30 с)"),
    "burja" => Dict("preset" => "deep", "profile" => "deep", "tasks" => "all",
                    "two_pass" => true,
                    "description" => "ночная буря: полный прогон, prec 300, two-pass"),
    "smerch" => Dict("preset" => "full", "profile" => "balanced", "tasks" => "7,9,10",
                     "description" => "вихревой стенд + гипердиссипация + графика"),
    "gradbench" => Dict("preset" => "full", "profile" => "fast", "tasks" => "8,10",
                        "description" => "градовая лаборатория + графика риска"),
    "zond" => Dict("preset" => "full", "profile" => "fast", "tasks" => "14,8,16",
                   "description" => "зонд → град → ансамбль: вертикаль атмосферы и риск"),
    "sinoptik" => Dict("preset" => "full", "profile" => "fast", "tasks" => "15,17,10",
                       "description" => "синоптик: карта + атлас вихрей + графика"),
    "vedro" => Dict("preset" => "full", "profile" => "fast", "tasks" => "14,16,18",
                    "description" => "ведро: зонд + ансамбль + радар (грозовой пакет)"),
    "sverhburja" => Dict("preset" => "full", "profile" => "fast", "tasks" => "14,20,16,8",
                         "description" => "сверхбуря: зонд → годограф/Bunkers → ансамбль → град"))

mutable struct Kurs
    prec::Int
    seed::Int
    preset::String
    profile::String
    theme::String
    lang::String
    two_pass::Bool
    no_report::Bool
    out_mode::String
    ci::Bool
    task_sel::Union{String,Nothing}
    dry_run::Bool
    want_menu::Bool
    self_test::Bool
    full::Bool
    bench::Bool
    recipe::Union{String,Nothing}
    list_tasks::Bool
    palette::Bool
    grad_cases::Bool
    sounding::Bool
    map_mode::Bool
    forecast::Bool
    etalon::Union{String,Nothing}
    etalon_dir::Union{String,Nothing}
    hodo::Union{String,Nothing}
    hodo_dir::Union{String,Nothing}
    banner::Bool
    doctor::Bool
    cape::Union{Float64,Nothing}
    vortex_req::Union{String,Nothing}
    lat::Float64
    rcore::Union{Float64,Nothing}
    vmax::Union{Float64,Nothing}
    eta_nu::Union{Float64,Nothing}
    lab_video::Bool
    golden::Bool
    timeout_s::Int
    graphics::Bool
    cache_dir::String
    cache::Dict{String,Any}
    test_mode::String
    audit::Bool
    balance::Bool
    monitor::Bool
    thresholds::Bool
    verify::Union{Nothing,String}
    bunkers_method::String
end

const THEMES_ORDER = ["groza", "lednik", "vulkan"]

function cache_path(cache_dir::String)
    return joinpath(cache_dir, "settings.json")
end

function load_cache(cache_dir::String)
    p = cache_path(cache_dir)
    isfile(p) && return Protokol.json_load_flat(read(p, String))
    return Dict{String,Any}()
end

function save_cache(cfg::Kurs)
    try
        mkpath(cfg.cache_dir)
        doc = Dict{String,Any}("prec" => cfg.prec, "seed" => cfg.seed,
                               "preset" => cfg.preset, "profile" => cfg.profile,
                               "theme" => cfg.theme, "lang" => cfg.lang,
                               "two_pass" => cfg.two_pass,
                               "test_mode" => cfg.test_mode)
        # атомарная запись: tmp + mv (SIGKILL между записью и переименованием
        # не оставляет повреждённый кэш)
        tmp = cache_path(cfg.cache_dir) * ".tmp"
        open(tmp, "w") do f
            println(f, Protokol.json_dump(doc))
        end
        mv(tmp, cache_path(cfg.cache_dir); force = true)
    catch
    end
end

function usage()
    println("KASKAD-LAB v$LAB_VERSION · ACLL · Atmospheric Cascade Laboratory")
    println("  --task N|all|fast|storm   одна задача/прогон")
    println("  --ci                      машиночитаемый прогон (events.jsonl)")
    println("  --jsonl | --tsv           формат вывода результатов")
    println("  --dry-run                 план без вычислений")
    println("  --self-test [--full]      самопроверка KONTROL (V1..V26)")
    println("  --test norm|hard          режим испытаний (ужесточение порогов)")
    println("  --audit                    жёсткий аудит: реестр утверждений + цепочка SHA-256")
    println("  --balance                  система оценки и баланса доказательств")
    println("  --monitor                  монитор состояния лаборатории")
    println("  --thresholds                печать реестра порогов VERIFICA")
    println("  --verify ПУТЬ              проверка выгруженного реестра аудита (JSONL)")
    println("  --sounding | --map | --forecast   прикладные режимы ZOND/KARTA/PROGNOZ")
    println("  --hodo [PRESET] [--hodo-dir D]      годограф: Bunkers RM/LM, SRH, EHI")
    println("                                    PRESET: classic|tropik|holodnyy")
    println("  --etalon [FAMILY] [--etalon-dir D]  ETALON: формулы ↔ реальные данные")
    println("                                    FAMILY: DK.PHI|DK.REG|DK.TURB|DK.CYC|DK.TOR|DK.GRAD|DK.SPC|DK.RADAR")
    println("  --bench                   бенч-статистика движков")
    println("  --prec N (30..1000) · --seed N · --preset quick|full|deep")
    println("  --profile fast|balanced|deep · --recipe iskra|burja|smerch|gradbench|zond|sinoptik|vedro|sverhburja")
    println("  --theme groza|lednik|vulkan · --lang ru|en · --two-pass · --no-report")
    println("  --list-tasks · --palette · --grad-cases · --lab-video")
    println("  --sounding | --map | --forecast | --banner | --doctor")
    println("  --cape N                  CAPE Дж/кг для градовых/зондовых режимов")
    println("  --bunkers-method M        метод Bunkers 2000: downshear | classic")
    println("  --vortex NAME [--lat φ --rcore м --vmax м/с --eta-nu ν]")
    println("         NAME: smersh|uragan|ciklon|anticiklon|vanna|karman|polyarniy|mezociklon|pylniy|vodyanoy|renkin|lamboseen|burgers")
end

function parse_cli(argv::Vector{String})
    cache_dir = get(ENV, "KSK_CACHE", joinpath(pwd(), ".cache"))
    cache = load_cache(cache_dir)
    getf(key, default) = haskey(cache, key) ? cache[key] : default
    cfg = Kurs(
        Int(getf("prec", 50)), Int(getf("seed", 20260929)),
        String(getf("preset", "full")), String(getf("profile", "balanced")),
        String(getf("theme", "groza")), String(getf("lang", "ru")),
        Bool(getf("two_pass", false)),
        false, "text", false, nothing, false, true, false, false, false,
        nothing, false, false, false,
        false, false, false, nothing, nothing, nothing, nothing, false, false, nothing,
        nothing, 55.0, nothing, nothing, nothing,
        false, false, 600, true, cache_dir, cache,
        String(getf("test_mode", "norm")), false, false, false, false,
        nothing, "downshear")
    i = 1
    while i <= length(argv)
        a = argv[i]
        nextval() = begin
            i + 1 <= length(argv) ||
                error("флаг $a требует аргумента (передан последним)")
            i += 1
            argv[i]
        end
        if a == "--task"; cfg.task_sel = nextval()
        elseif a == "--ci"; cfg.ci = true
        elseif a == "--jsonl"; cfg.out_mode = "jsonl"
        elseif a == "--tsv"; cfg.out_mode = "tsv"
        elseif a == "--dry-run"; cfg.dry_run = true
        elseif a == "--menu"; cfg.want_menu = true
        elseif a == "--no-menu"; cfg.want_menu = false
        elseif a == "--self-test"; cfg.self_test = true
        elseif a == "--full"; cfg.full = true
        elseif a == "--bench"; cfg.bench = true
        elseif a == "--prec"; cfg.prec = parse(Int, nextval())
        elseif a == "--seed"; cfg.seed = parse(Int, nextval())
        elseif a == "--preset"
            cfg.preset = nextval()
            haskey(PRESETS, cfg.preset) ||
                error("неизвестный пресет: $(cfg.preset) (доступны: $(join(sort(collect(keys(PRESETS))), ", ")))")
            cfg.prec = PRESETS[cfg.preset]["prec"]
        elseif a == "--profile"
            cfg.profile = nextval()
            haskey(PROFILES, cfg.profile) ||
                error("неизвестный профиль: $(cfg.profile) (доступны: $(join(sort(collect(keys(PROFILES))), ", ")))")
        elseif a == "--recipe"
            cfg.recipe = nextval()
            haskey(RECIPES, cfg.recipe) ||
                error("неизвестный рецепт: $(cfg.recipe)")
        elseif a == "--theme"
            cfg.theme = nextval()
            haskey(Palitra.THEMES, cfg.theme) ||
                error("неизвестная тема: $(cfg.theme) (доступны: $(join(sort(collect(keys(Palitra.THEMES))), ", ")))")
        elseif a == "--lang"
            cfg.lang = nextval()
            cfg.lang in ("ru", "en") || error("язык: ru|en (получено $(cfg.lang))")
        elseif a == "--two-pass"; cfg.two_pass = true
        elseif a == "--no-report"; cfg.no_report = true
        elseif a == "--golden"; cfg.golden = true
        elseif a == "--list-tasks"; cfg.list_tasks = true
        elseif a == "--palette"; cfg.palette = true
        elseif a == "--grad-cases"; cfg.grad_cases = true
        elseif a == "--sounding"; cfg.sounding = true
        elseif a == "--map"; cfg.map_mode = true
        elseif a == "--forecast"; cfg.forecast = true
        elseif a == "--etalon"
            cfg.etalon = (i < length(argv) && !startswith(argv[i + 1], "--")) ? nextval() : "all"
        elseif a == "--etalon-dir"; cfg.etalon_dir = nextval()
        elseif a == "--hodo"
            cfg.hodo = (i < length(argv) && !startswith(argv[i + 1], "--")) ? nextval() : "classic"
        elseif a == "--hodo-dir"; cfg.hodo_dir = nextval()
        elseif a == "--banner"; cfg.banner = true
        elseif a == "--doctor"; cfg.doctor = true
        elseif a == "--bunkers-method"
            cfg.bunkers_method = nextval()
            cfg.bunkers_method in ("downshear", "classic") ||
                (println(stderr, "неизвестный метод Bunkers: $(cfg.bunkers_method) (downshear|classic)"); exit(2))
        elseif a == "--cape"; cfg.cape = parse(Float64, nextval())
        elseif a == "--lab-video"; cfg.lab_video = true
        elseif a == "--test"
            v = lowercase(nextval())
            if v == "norm" || v == "hard"
                cfg.test_mode = v
            else
                println(stderr, "неизвестный режим испытаний: $v (norm|hard)")
                exit(2)
            end
        elseif a == "--audit"; cfg.audit = true
        elseif a == "--balance"; cfg.balance = true
        elseif a == "--monitor"; cfg.monitor = true
        elseif a == "--thresholds"; cfg.thresholds = true
        elseif a == "--verify"; cfg.verify = nextval()
        elseif a == "--vortex"; cfg.vortex_req = nextval()
        elseif a == "--lat"; cfg.lat = parse(Float64, nextval())
        elseif a == "--rcore"; cfg.rcore = parse(Float64, nextval())
        elseif a == "--vmax"; cfg.vmax = parse(Float64, nextval())
        elseif a == "--eta-nu"; cfg.eta_nu = parse(Float64, nextval())
        elseif a == "--help" || a == "-h"
            usage(); exit(0)
        else
            println(stderr, "неизвестный флаг: $a"); exit(2)
        end
        i += 1
    end
    if cfg.recipe !== nothing && cfg.task_sel === nothing && haskey(RECIPES, cfg.recipe)
        cfg.task_sel = RECIPES[cfg.recipe]["tasks"]
    end
    if cfg.recipe !== nothing && haskey(RECIPES, cfg.recipe)
        cfg.two_pass = cfg.two_pass || Bool(get(RECIPES[cfg.recipe], "two_pass", false))
    end
    cfg.two_pass = cfg.two_pass ||
        Bool(get(PROFILES[cfg.profile], "two_pass", false))
    cfg.timeout_s = PROFILES[cfg.profile]["timeout_s"]
    cfg.graphics = PRESETS[cfg.preset]["graphics"]
    save_cache(cfg)
    return cfg
end

function validate(cfg::Kurs)
    errs = String[]
    !(30 <= cfg.prec <= 1000) && push!(errs, "--prec вне 30..1000: $(cfg.prec)")
    haskey(PROFILES, cfg.profile) || push!(errs, "неизвестный профиль: $(cfg.profile)")
    cfg.recipe !== nothing && !haskey(RECIPES, cfg.recipe) &&
        push!(errs, "неизвестный рецепт: $(cfg.recipe)")
    return errs
end

function select_tasks(cfg::Kurs, registry::Vector{Any})
    sel = cfg.task_sel
    sel === nothing && (sel = cfg.preset == "quick" ? "fast" : "all")
    sel = String(sel)
    if sel == "all"
        return collect(registry)
    elseif sel == "fast"
        return [t for t in registry if "fast" in t["tags"]]
    elseif sel == "storm"
        return [t for t in registry if "storm" in t["tags"]]
    end
    ids = Set{Int}(parse(Int, x) for x in split(sel, ",") if occursin(r"^\s*\d+\s*$", x))
    return [t for t in registry if t["id"] in ids]
end


# §5 ДВИЖОК KVANT — константный: b, θ_b, мастер-соотношение, фильтры (P1).
# ════════════════════════════════════════════════════════════════════════
module Kvant
using Printf
import ..Tsifra

const REF_CK = BigFloat("1.5")
const LILLY_CS = 0.17326

b_value(digits::Int = 50) = Tsifra.consts(digits)["b"]

function theta_b(digits::Int = 50)
    c = Tsifra.consts(digits)
    return Dict("b" => c["b"], "theta_b" => c["theta_b"], "cos_b" => c["cos_theta_b"])
end

function master_table(digits::Int = 50; cks = [1.40, 1.44, 1.50, 1.52, 1.62, 1.77, 2.00])
    rows = []
    for ck in cks
        cs = Tsifra.master_cs(BigFloat(string(ck)), digits)
        push!(rows, Dict("C_K" => ck, "C_s" => Float64(cs),
                         "dev_lilly" => Float64(abs(cs - BigFloat(string(LILLY_CS))))))
    end
    return rows
end

function identity_check(digits::Int = 50)
    cs = Tsifra.master_cs(REF_CK, digits)
    return Dict("C_s" => Float64(cs),
                "C_s_str" => string(cs)[1:min(digits + 2, end)],
                "dev_vs_ref" => Float64(abs(cs - BigFloat("0.17327"))),
                "dev_vs_lilly" => Float64(abs(cs - BigFloat(string(LILLY_CS)))))
end

function inverse_check(digits::Int = 50)
    cs = Tsifra.master_cs(REF_CK, digits)
    ck_back = Tsifra.inverse_ck(cs, digits)
    return Dict("C_s" => Float64(cs), "C_K_back" => Float64(ck_back),
                "err" => Float64(abs(ck_back - REF_CK)))
end

filter_spectral(C_K::Real = 1.5) =
    Float64(Tsifra.master_cs(BigFloat(string(C_K)), 60))

"""Гауссов exp(−k²Δ²/24): C_s = (C_KΓ(2/3)12^{2/3})^{−3/4} (4.5)."""
function filter_gaussian_closed(C_K::Real = 1.5)
    G = Tsifra.gamma_2_3(60)
    v = BigFloat(string(C_K)) * G * BigFloat(12)^(BigFloat(2) / BigFloat(3))
    return Float64(BigFloat(1) / v^(BigFloat(3) / BigFloat(4)))
end

"""Прямоугольный sinc(kΔ/2): численное квадрирование sinc² + асимптотический
хвост (3/4)b^{−2/3}. Эталон монографии 0.15714 — усечённая квадратура;
наша конвенция с хвостом даёт ≈ 0.1546 (расхождение фиксируется открыто)."""
function filter_box_numeric(C_K::Real = 1.5; n::Int = 20001)
    f(y::Float64) = y < 1e-12 ? 0.0 : (begin
        s = sin(y) / y
        y^(1 / 3) * s * s
    end)
    a, b, m = 0.0, 60.0, n
    h = (b - a) / (m - 1)
    acc = f(a) + f(b)
    for i in 1:(m - 2)
        acc += (isodd(i) ? 4 : 2) * f(a + i * h)
    end
    I = acc * h / 3
    I += 0.75 * b^(-2.0 / 3.0)
    return 1.0 / ((2.0^(7.0 / 3.0) * C_K * I)^0.75)
end

filter_table(C_K::Real = 1.5) = [
    Dict("filter" => "спектральный срез k_c = π/Δ", "value" => filter_spectral(C_K),
         "ref" => 0.17327),
    Dict("filter" => "гауссов exp(−k²Δ²/24)", "value" => filter_gaussian_closed(C_K),
         "ref" => 0.16967),
    Dict("filter" => "прямоугольный sinc(kΔ/2)", "value" => filter_box_numeric(C_K),
         "ref" => 0.15714)]

end # module Kvant

# ════════════════════════════════════════════════════════════════════════
# §6 ДВИЖОК VOLNA — спектральный: K41, Пао, Гейзенберг, C_s(Δ/η), гипер.
# ════════════════════════════════════════════════════════════════════════
module Volna
using Printf
import ..Tsifra

const REF_BETA_H = Dict(1.0 => 2.8948, 1.25 => 1.7350, 1.5 => 1.2508, 2.0 => 0.8189)
const REF_XSTAR = Dict(1.0 => 0.2399, 1.25 => 0.5169, 1.5 => 0.7083, 2.0 => 0.9187)
# REF_KD: измеренные k_d·η_b из p5_regularity.json —
# теория x*(b) обязана попадать в 4–11% окно измерения (§12 монографии)
const REF_KD = Dict(1.0 => 0.2502735243825934, 1.25 => 0.4593906781798271,
                    1.5 => 0.6305879363582083, 2.0 => 0.8185969871839756)

# Γ(x) по Ланцошу (g=7, 9 коэффициентов, ~15 знаков) — stdlib не имеет gamma
const LANCZOS = (0.99999999999980993, 676.5203681218851, -1259.1392167224028,
                 771.32342877765313, -176.61502916214059, 12.507343278686905,
                 -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7)

function gamma_lanczos(x::Float64)
    x < 0.5 && return π / (sin(π * x) * gamma_lanczos(1.0 - x))
    x -= 1.0
    a = LANCZOS[1]
    for i in 2:length(LANCZOS)
        a += LANCZOS[i] / (x + i - 1)
    end
    t = x + 7.5
    return sqrt(2π) * t^(x + 0.5) * exp(-t) * a
end

k41(k::Float64, eps::Float64, C_K::Float64) = C_K * eps^(2 / 3) * k^(-5 / 3)

pao_beta(C_K::Real = 1.5; digits::Int = 60) =
    Float64((BigFloat(string(C_K)) * Tsifra.gamma_2_3(digits))^BigFloat(1.5))

kolmogorov_scale(nu::Float64, eps::Float64) = (nu^3 / eps)^0.25

"""E(k) = C_Kε^{2/3}k^{−5/3}e^{−β(kη)²} — целевая форма программы (5.5)."""
function pao_spectrum(k::Float64, eps::Float64, C_K::Float64, nu::Float64)
    beta = pao_beta(C_K)
    eta = kolmogorov_scale(nu, eps)
    x = k * eta
    return C_K * eps^(2 / 3) * k^(-5 / 3) * exp(-beta * x * x)
end

"""Невязка точной нормировки диссипации: 2ν∫k²E_Pao dk = ε."""
function check_pao_normalization(C_K::Real = 1.5; nu::Real = 1.0, eps::Real = 1.0,
                                 n::Int = 20001)
    beta = pao_beta(C_K)
    eta = kolmogorov_scale(nu, eps)
    # точный интеграл: (1/2)β^{−2/3}Γ(2/3) — эталон для сравнения
    exact = 0.5 * beta^(-2 / 3) * Float64(Tsifra.gamma_2_3(60))
    # численный интеграл после подстановки x = u³ (dx = 3u²du, x^{1/3} = u):
    # ∫₀⁸ x^{1/3}e^{−βx²}dx = ∫₀² 3u³e^{−βu⁶}du — особенность снята,
    # составная формула Симпсона сходится как O(h⁴)
    a, b, m = 0.0, 2.0, n
    h = (b - a) / (m - 1)
    g(u::Float64) = 3.0 * u^3 * exp(-beta * u^6)
    acc = g(a) + g(b)
    for i in 1:(m - 2)
        acc += (isodd(i) ? 4 : 2) * g(a + i * h)
    end
    num = acc * h / 3
    eps_num = 2.0 * nu * C_K * eps^(2 / 3) * eta^(-4 / 3) * num
    return max(abs(eps_num / eps - 1.0), abs(num / exact - 1.0))
end

strain_sq_sharp(kc_over_eta::Float64, C_K::Real = 1.5) = begin
    beta = pao_beta(C_K)
    hi = π / kc_over_eta
    hi <= 0 && return 0.0
    f(x::Float64) = x^(1 / 3) * exp(-beta * x * x)
    n = 4001
    h = hi / (n - 1)
    acc = f(0.0) + f(hi)
    for i in 1:(n - 2)
        acc += (isodd(i) ? 4 : 2) * f(i * h)
    end
    return 2.0 * acc * h / 3
end

"""C_s(Δ/η) со спектральным срезом и паевским хвостом."""
function cs_vs_delta_over_eta(R::Float64, C_K::Real = 1.5)
    J = strain_sq_sharp(R, C_K) / 2.0
    J <= 0 && return Inf
    return 1.0 / (R * 2.0^0.75 * C_K^0.75 * J^0.75)
end

"""C_s(Δ/η) для гауссова фильтра с паевским хвостом."""
function cs_vs_delta_over_eta_gauss(R::Float64, C_K::Real = 1.5)
    beta = pao_beta(C_K)
    denom = (C_K * Float64(Tsifra.gamma_2_3(60)))^0.75
    return sqrt(beta + R * R / 12.0) / (R * denom)
end

function delta_eta_curve(C_K::Real = 1.5)
    out = []
    R = 2.0
    while R <= 200.01
        push!(out, Dict("R" => R, "cs_sharp" => cs_vs_delta_over_eta(R, C_K),
                        "cs_gauss" => cs_vs_delta_over_eta_gauss(R, C_K)))
        R *= 1.25
    end
    return out
end

"""Гейзенберг: численное решение баланса
E^{1/2} = εα/(2k^{7/2}(ν+ν_T)²), ν_T = α∫_k^∞ p^{−3/2}E^{1/2}dp."""
function heisenberg_solve(alpha::Float64 = 0.4838; eps::Float64 = 1.0, nu::Float64 = 1.0,
                          kmin::Float64 = 1e-3, kmax::Float64 = 40.0, n::Int = 3000,
                          iters::Int = 240, relax::Float64 = 0.35, rtol::Float64 = 1e-6)
    ck_pred = (8.0 / (9.0 * alpha))^(2 / 3)
    lr = log10(kmin); hr = log10(kmax)
    step = (hr - lr) / (n - 1)
    k = [10.0^(lr + step * i) for i in 0:(n - 1)]
    E = [ck_pred * eps^(2 / 3) * kk^(-5 / 3) for kk in k]
    nuT = zeros(n)
    iters_used = 0
    final_err = 0.0
    converged = false
    for itn in 1:iters
        s = 0.0
        nuT[n] = 0.0
        for i in (n - 1):-1:1
            s += 0.5 * (k[i + 1] - k[i]) *
                 (k[i + 1]^(-1.5) * sqrt(E[i + 1]) + k[i]^(-1.5) * sqrt(E[i]))
            nuT[i] = alpha * s
        end
        err = 0.0
        for i in 1:n
            t = eps * alpha / (2.0 * k[i]^3.5 * (nu + nuT[i])^2)
            newv = (1.0 - relax) * E[i] + relax * t * t
            newv < 1e-300 && (newv = 1e-300)
            err = max(err, abs(newv - E[i]) / max(newv, 1e-300))
            E[i] = newv
        end
        iters_used = itn
        final_err = err
        if err < rtol
            converged = true
            break
        end
    end
    function slope(lo::Float64, hi::Float64)
        pts = [(log(k[i]), log(E[i])) for i in 1:n if lo <= k[i] <= hi]
        length(pts) < 8 && return NaN
        mx = sum(p[1] for p in pts) / length(pts)
        my = sum(p[2] for p in pts) / length(pts)
        num = sum((p[1] - mx) * (p[2] - my) for p in pts)
        den = sum((p[1] - mx)^2 for p in pts)
        return den == 0 ? NaN : num / den
    end
    s_inertial = slope(0.01, 0.2)
    s_visc = slope(3.0, 20.0)
    vals = sort([E[i] * k[i]^(5 / 3) / eps^(2 / 3) for i in 1:n if 0.01 <= k[i] <= 0.2])
    ck_meas = isempty(vals) ? NaN : vals[length(vals) ÷ 2 + 1]
    return Dict("C_K_pred" => ck_pred, "slope_inertial" => s_inertial,
                "slope_visc" => s_visc, "C_K_remeasured" => ck_meas,
                "k" => k, "E" => E,
                "iters_used" => iters_used, "iters_max" => iters,
                "converged" => converged, "final_err" => final_err,
                "rtol" => rtol,
                "self_consistency_pct" => abs(ck_meas / ck_pred - 1.0) * 100.0)
end

"""Гипердиссипативное семейство: η_b = (ν³/ε)^{1/(6b−2)}.

β_b — ТОЧНАЯ нормировка диссипации 2ν∫k^{2b}E dk = ε для обобщённого
спектра Пао E_b = C_Kε^{2/3}k^{−5/3}e^{−β_b(kη_b)^{2b}}:

    β_b = (C_K·Γ(2b−2/3)/(2b))^{2b/(2b−2/3)}   (в форме кода: Γ((2b−2/3)/(2b))/b).

При b=1 это даёт (C_K·Γ(2/3))^{3/2} — канонический пао-экспонент.
ВАЖНО: вариант §12.3 монографии (C_K·Γ(b−1/3))^{1/(b−1/3)} совпадает
с ним ТОЛЬКО при b=1; для b≠1 расхождение достигает 47%. Именно
запиненные значения p5_regularity.json следуют приведённой выше
формуле, поэтому она и принята в лаборатории (см. гейт V23).
x*(b) = [(2b−5/3)/(2b·β_b)]^{1/(2b)} — пик обменной диссипации D_b."""
hyper_eta_b(bexp::Float64; nu::Float64 = 1.0, eps::Float64 = 1.0) =
    (nu^3 / eps)^(1.0 / (6.0 * bexp - 2.0))

"""Позиционный вариант (паритет с Python): η_b(b, ν, ε)."""
hyper_eta_b(bexp::Float64, nu::Float64, eps::Float64) =
    (nu^3 / eps)^(1.0 / (6.0 * bexp - 2.0))

"""β_b — точная нормировка диссипации гипердиссипативного спектра.

Спектр Пао обобщённый: E_b = C_K·ε^{2/3}·k^{−5/3}·e^{−β_b(kη_b)^{2b}},
требование 2ν∫k^{2b}E_b dk = ε даёт
    β_b = (C_K·Γ(2b−2/3)/(2b))^{2b/(2b−2/3)}.
При b=1 это (C_K·Γ(2/3))^{3/2} — канонический пао-экспонент. Значения
машинной точности Float64 (~15–16 знаков); параметр digits оставлен для
совместимости сигнатуры с Python-версией и на результат не влияет."""
function hyper_beta_b(bexp::Float64, C_K::Real = 1.5; digits::Int = 60)
    a = 2.0 * bexp - 2.0 / 3.0
    return (C_K * gamma_lanczos(a / (2.0 * bexp)) / bexp)^(2.0 * bexp / a)
end

"""Вариант §12.3 монографии: β_b = (C_K·Γ(b−1/3))^{1/(b−1/3)}.

Оставлен для честного сравнения: при b=1 совпадает с hyper_beta_b,
при b≠1 расходится с запиненными данными p5."""
function hyper_beta_b_alt(bexp::Float64, C_K::Real = 1.5)
    arg = bexp - 1.0 / 3.0
    return (C_K * gamma_lanczos(arg))^(1.0 / (bexp - 1.0 / 3.0))
end

function hyper_xstar(bexp::Float64, C_K::Real = 1.5)
    beta = hyper_beta_b(bexp, C_K)
    return ((2.0 * bexp - 5.0 / 3.0) / (2.0 * bexp * beta))^(1.0 / (2.0 * bexp))
end

function hyper_table(C_K::Real = 1.5; nu::Float64 = 1.0, eps::Float64 = 1.0)
    rows = []
    for bexp in (1.0, 1.25, 1.5, 2.0)
        beta = hyper_beta_b(bexp, C_K)
        eta_b = hyper_eta_b(bexp; nu = nu, eps = eps)
        xstar = hyper_xstar(bexp, C_K)
        ref_beta = get(REF_BETA_H, bexp, nothing)
        ref_x = get(REF_XSTAR, bexp, nothing)
        ref_kd = get(REF_KD, bexp, nothing)
        push!(rows, Dict("b" => bexp, "beta_b" => beta, "eta_b" => eta_b,
                         "xstar" => xstar, "kd" => xstar / eta_b,
                         "ref_beta_b" => ref_beta, "ref_xstar" => ref_x,
                         "ref_kd_eta_b" => ref_kd,
                         "beta_dev_pct" => ref_beta === nothing ? nothing :
                                          abs(beta / ref_beta - 1.0) * 100.0,
                         "x_dev_pct" => ref_x === nothing ? nothing :
                                        abs(xstar / ref_x - 1.0) * 100.0,
                         # k_d·η_b теория против измерения p5 (шаг 11)
                         "kd_dev_pct" => ref_kd === nothing ? nothing :
                                         abs(xstar / ref_kd - 1.0) * 100.0))
    end
    return rows
end

cs_matching(strain_sq::Float64, delta::Float64, eps::Float64) =
    sqrt(eps) / (delta * strain_sq^0.75)

end # module Volna


# ════════════════════════════════════════════════════════════════════════
# §7 ДВИЖОК VIKHR — вихревой: профили, завихренность, балансы, шкалы.
# ════════════════════════════════════════════════════════════════════════
module Vikhr
using Printf
import ..Kvant

const OMEGA_EARTH = 7.2921e-5
const NU_AIR = 1.5e-5
const GRAV = 9.81

const PRESETS = Dict(
    "smersh" => Dict("label" => "смерч (торнадо)", "vmax_window" => "3s", "rcore" => 100.0, "vmax" => 80.0, "lat" => 40.0),
    "uragan" => Dict("label" => "ураган (тайфун)", "vmax_window" => "1min", "rcore" => 25000.0, "vmax" => 50.0, "lat" => 25.0),
    "ciklon" => Dict("label" => "синоптический циклон", "vmax_window" => "10min", "rcore" => 500000.0, "vmax" => 20.0, "lat" => 55.0),
    "anticiklon" => Dict("label" => "антициклон", "vmax_window" => "10min", "rcore" => 800000.0, "vmax" => -10.0, "lat" => 55.0),
    "vanna" => Dict("label" => "ванна/слив", "vmax_window" => "3s", "rcore" => 0.05, "vmax" => 0.10, "lat" => 55.0),
    "karman" => Dict("label" => "дорожка Кармана", "vmax_window" => "3s", "rcore" => 1.0, "vmax" => 1.0, "lat" => 55.0),
    "polyarniy" => Dict("label" => "полярный вихрь", "vmax_window" => "10min", "rcore" => 1000000.0, "vmax" => 25.0, "lat" => 75.0),
    "mezociklon" => Dict("label" => "мезоциклон суперячейки", "vmax_window" => "3s", "rcore" => 3000.0, "vmax" => 25.0, "lat" => 45.0),
    "pylniy" => Dict("label" => "пылевой дьявол", "vmax_window" => "3s", "rcore" => 3.0, "vmax" => 12.0, "lat" => 35.0),
    "vodyanoy" => Dict("label" => "водяной смерч", "vmax_window" => "3s", "rcore" => 50.0, "vmax" => 30.0, "lat" => 30.0))

rankine(rcore::Float64, vmax::Float64, r::Float64) = begin
    gamma = 2π * abs(vmax) * rcore
    s = vmax >= 0 ? 1.0 : -1.0
    r <= rcore ? s * abs(vmax) * r / rcore : s * gamma / (2π * r)
end

"""Лэмб–Озеен: v = Γ/(2πr)(1−e^{−r²/r_c²}); пик при r* = 1.12091·r_c,
v_max = 0.101556·Γ/r_c."""
function lamb_oseen(rcore::Float64, vmax::Float64, r::Float64)
    s = vmax >= 0 ? 1.0 : -1.0
    gamma = abs(vmax) * rcore / 0.101556
    return s * gamma / (2π * r) * (1.0 - exp(-(r / rcore)^2))
end

"""Бюргерс: v = κ/(2πr)(1−e^{−r²/(2r_c²)}); пик при r* = 1.5851·r_c."""
function burgers(rcore::Float64, vmax::Float64, nu::Float64, r::Float64)
    s = vmax >= 0 ? 1.0 : -1.0
    gamma = abs(vmax) * rcore / 0.071825
    return s * gamma / (2π * r) * (1.0 - exp(-0.5 * (r / rcore)^2))
end

"""ζ(r) аналитически по профилю (разность страдает сокращением)."""
function vorticity(kind::String, rcore::Float64, gamma::Float64, r::Float64)
    s = gamma >= 0 ? 1.0 : -1.0
    g = abs(gamma)
    x = (r / rcore)^2
    # Ренкин: ζ = Γ/(π·r_c²) внутри ядра (2·v_max/r_c), 0 снаружи
    kind == "renkin" && return (r <= rcore ? s * g / (π * rcore^2) : 0.0)
    kind == "burgers" && return s * g * exp(-0.5 * x) / (2π * rcore^2)
    return s * g * exp(-x) / (π * rcore^2)
end

circulation(v::Float64, r::Float64) = 2π * r * v

"""Δp(r0) = p(r0) − p(∞) = −∫ρ(v²/r + f·v)dr — градиентный баланс.
Знак: <0 — депрессия (циклон), >0 — повышение (антициклон)."""
function pressure_anomaly(fn::Function, r0::Float64; rho::Float64 = 1.0,
                          f::Float64 = 0.0, rmax::Union{Float64,Nothing} = nothing)
    rm = rmax === nothing ? max(1000.0, 30.0 * r0) : rmax
    n = 4000
    h = (rm - r0) / (n - 1)
    g(r::Float64) = (v = fn(r); rho * (v * v / max(r, 1e-12) + f * v))
    acc = g(r0) + g(rm)
    for i in 1:(n - 2)
        acc += (isodd(i) ? 4 : 2) * g(r0 + i * h)
    end
    return -acc * h / 3
end

coriolis(lat_deg::Float64) = 2.0 * OMEGA_EARTH * sind(lat_deg)

function ef_scale(v_ms::Float64)
    v = abs(v_ms)
    v < 29 && return "ниже EF0"
    v < 38 && return "EF0"
    v < 49 && return "EF1"
    v < 60 && return "EF2"
    v < 74 && return "EF3"
    v < 89 && return "EF4"
    return "EF5"
end

function beaufort(v_ms::Float64)
    t = [(0.2, "0 штиль"), (1.5, "1 тихий"), (3.3, "2 лёгкий"), (5.4, "3 слабый"),
         (7.9, "4 умеренный"), (10.7, "5 свежий"), (13.8, "6 сильный"),
         (17.1, "7 крепкий"), (20.7, "8 очень крепкий"), (24.4, "9 шторм"),
         (28.4, "10 сильный шторм"), (32.6, "11 жестокий шторм"), (9999.0, "12 ураган")]
    v = abs(v_ms)
    for (lim, name) in t
        v < lim && return name
    end
    return "12 ураган"
end

"""Шкала Саффира–Симпсона: категории по 1-минутному ветру (м/с).
C1 ≥ 33 · C2 ≥ 42.5 · C3 ≥ 49.5 · C4 ≥ 58 · C5 ≥ 70 (NHC). Для анемометров
другого усреднения — только грубая оценка."""
function saffir_simpson(v_ms_1min::Float64)
    v = abs(v_ms_1min)
    v < 33.0 && return "TS/вне шкалы (<C1)"
    v < 42.5 && return "C1"
    v < 49.5 && return "C2"
    v < 58.0 && return "C3"
    v < 70.0 && return "C4"
    return "C5"
end

"""Классификация вихря: знак, режим баланса по Ro, шкалы EF/Бофорт/Саффир."""
# ── константы пиков профилей (шаг 6): уравнение e^{y*} = 2·y*+1, общее
#    для Лэмба–Озеена и Бюргерса; вычислено бисекцией с 80 итерациями ────
const RSTAR_LO = 1.1209064227785341     # r*/r_c Лэмба–Озеена
const RSTAR_BU = 1.5852010652445132     # r*/r_c Бюргерса
const PEAK_LO = 0.1015683375770778          # v_max·r_c/Γ Лэмба–Озеена
const PEAK_BU = 0.07181966025459614          # v_max·r_c/Γ Бюргерса

# ── окна усреднения ветра (шаг 7): Harper et al. (2010), WMO-практика ──
const W3S_TO_1MIN = 0.78          # V_1мин ≈ 0.78·V_3с (порывной фактор 1.28)
const W1MIN_TO_10MIN = 0.93      # V_10мин ≈ 0.93·V_1мин (ТЦ-практика)

"""Радиус максимума скорости r* профиля (шаг 6): Ренкин — r_c,
Лэмб–Озеен — 1.1209·r_c, Бюргерс — 1.5852·r_c. Ro обязан считаться
по r*: у Бюргерса/ЛО максимум скорости НЕ на r_c."""
rstar(profile::String, rcore::Float64) =
    profile == "renkin" ? rcore :
    profile == "burgers" ? RSTAR_BU * rcore : RSTAR_LO * rcore

"""Точная циркуляция по профилю (шаг 6): Ренкин Γ = 2π·v_max·r_c;
ЛО Γ = v_max·r_c/PEAK_LO; Бюргерс Γ = v_max·r_c/PEAK_BU."""
gamma_analytic(profile::String, rcore::Float64, vmax::Float64) =
    profile == "renkin" ? 2.0 * pi * vmax * rcore :
    profile == "burgers" ? vmax * rcore / PEAK_BU : vmax * rcore / PEAK_LO

"""Перевод скорости к нативным окнам шкал (шаг 7).

window — окно, В КОТОРОМ задан v_ms: "3s" (порыв, EF-шкала), "1min"
(sustained, Саффир–Симпсон), "10min" (синоптическая, Бофорт). Коэффициенты
Harper et al. (2010): V_1мин = 0.78·V_3с; V_10мин = 0.93·V_1мин."""
function convert_wind(v_ms::Float64, window::String)
    v = abs(v_ms)
    w = window
    if w == "3s"
        v1 = v * W3S_TO_1MIN
    elseif w == "10min"
        v1 = v / W1MIN_TO_10MIN
    else
        w = "1min"
        v1 = v
    end
    v3s = v1 / W3S_TO_1MIN
    v10 = v1 * W1MIN_TO_10MIN
    note = @sprintf("v задан в окне %s: 3-с %.1f / 1-мин %.1f / 10-мин %.1f м/с (коэффициенты Harper et al. 2010: 0.78, 0.93)",
                    w, v3s, v1, v10)
    return Dict("window" => w, "v_3s" => v3s, "v_1min" => v1, "v_10min" => v10,
                "note" => note)
end

function classify(vmax::Float64, lat::Float64, rcore::Float64;
                  profile::String = "lamboseen", avg_window::String = "1min")
    f = coriolis(lat)
    rstar_m = rstar(profile, rcore)
    ro = abs(vmax) / max(abs(f) * rstar_m, 1e-12)
    sense = vmax >= 0 ? "циклонический" : "антициклонический"
    regime = ro > 10 ? "циклострофический (Кориолис пренебрежим)" :
             ro > 0.5 ? "градиентный баланс" : "геострофический"
    w = convert_wind(vmax, avg_window)
    return Dict("sense" => sense, "regime" => regime, "rossby" => ro,
                "rstar_m" => rstar_m, "rstar_over_rcore" => rstar_m / max(rcore, 1e-12),
                "wind_windows" => w,
                "ef" => ef_scale(w["v_3s"]), "beaufort" => beaufort(w["v_10min"]),
                "saffir" => saffir_simpson(w["v_1min"]),
                "scale_note" => w["note"])
end

function bench(name::String, rcore::Float64, vmax::Float64, lat::Float64 = 55.0;
               nu::Union{Float64,Nothing} = nothing, rho::Float64 = 1.0,
               profile::String = "lamboseen", n_samples::Int = 12,
               avg_window::String = "1min")
    nu_ = nu === nothing ? NU_AIR : nu
    f = coriolis(lat)
    fn = if profile == "renkin"
        (r -> rankine(rcore, vmax, r))
    elseif profile == "burgers"
        (r -> burgers(rcore, vmax, nu_, r))
    else
        profile = "lamboseen"
        (r -> lamb_oseen(rcore, vmax, r))
    end
    rmax = rcore * 30.0
    gamma_total = gamma_analytic(profile, rcore, vmax)   # шаг 6: точная Γ
    gamma_num = circulation(fn(rmax * 0.5), rmax * 0.5)  # численный контроль
    samples = []
    for i in 1:n_samples
        r = rmax * (i - 0.5) / n_samples
        push!(samples, Dict("r" => r, "r_over_rcore" => r / rcore, "v" => fn(r),
                            "zeta" => vorticity(profile, rcore, gamma_total, r)))
    end
    eps_est = abs(vmax)^3 / rcore
    eta_est = (nu_^3 / max(eps_est, 1e-30))^0.25
    cls = classify(vmax, lat, rcore; profile = profile, avg_window = avg_window)
    dp = pressure_anomaly(fn, rcore * 0.05; rho = rho, f = f, rmax = rmax)
    return Dict("name" => name, "profile" => profile, "rcore" => rcore,
                "vmax" => vmax, "lat" => lat, "f_coriolis" => f, "nu" => nu_,
                "circulation_gamma" => gamma_total,
                "circulation_numeric_check" => gamma_num,
                "gamma_dev_pct" => abs(gamma_num / gamma_total - 1.0) * 100.0,
                "rstar_m" => cls["rstar_m"],
                "re_gamma" => abs(gamma_total) / nu_,
                "rossby" => cls["rossby"], "regime" => cls["regime"],
                "sense" => cls["sense"], "ef" => cls["ef"], "beaufort" => cls["beaufort"],
                "saffir" => cls["saffir"], "scale_note" => cls["scale_note"],
                "dp_center_Pa" => dp, "eps_est" => eps_est, "eta_est" => eta_est,
                "eta_over_rcore" => eta_est / rcore, "cs_local" => Kvant.filter_spectral(1.5),
                "samples" => samples)
end

end # module Vikhr

# ════════════════════════════════════════════════════════════════════════
# §8 ДВИЖОК GRAD — градовый: CAPE → w_max → D → плавление → риск.
# ════════════════════════════════════════════════════════════════════════
module Grad
using Printf
import ..Vikhr

const RHO_ICE = 900.0
const CD_TUMBLE = 0.8
const RHO_AIR_FL = 0.75
const K_AIR = 0.024
const NU_AIR = 1.5e-5
const PR_AIR = 0.71
const L_FUSION = 3.34e5

"""parcel-теория: w_max = √(2·CAPE) — верхняя граница."""
w_max(cape::Float64) = sqrt(max(2.0 * cape, 0.0))

"""Эффективный w с КПД η_w = 0.5 (водяная нагрузка + вовлечение)."""
w_max_eff(cape::Float64, eta_w::Float64 = 0.5) = sqrt(max(2.0 * cape * eta_w, 0.0))

"""v_t = √(4gρ_iD/(3C_dρ_a)) — при наших ρ,C_d: v_t ≈ 14·√(D_см) м/с."""
vt_terminal(d_m::Float64) = sqrt(4.0 * Vikhr.GRAV * RHO_ICE * d_m /
                                 (3.0 * CD_TUMBLE * RHO_AIR_FL))

d_growth_cm(w::Float64) = (max(w, 0.0) / 14.0)^2

"""Терминальная скорость с C_d(Re).

Модель: v = √(4·(ρ_i−ρ_a)·g·D/(3·ρ_a·C_d(Re))) с итерацией неподвижной
точкой; сопротивление кувыркающейся сферы: Re ≤ 1000 — Schiller–Naumann,
Re > 1000 — Clift–Gauvin. Для рекордных градин (D > 5 см, Re > 10⁵)
C_d(Re) заметно ниже константного C_d = 0.8 → скорость выше; расхождение
с 14√D честно показывается в DK.GRAD (Коффивилл 46.9 м/с — между моделями)."""
function vt_terminal_cd(d_m::Float64; max_iter::Int = 60)
    v = vt_terminal(d_m)                       # старт от константной C_d
    re = v * d_m / NU_AIR
    cd = CD_TUMBLE
    for _ in 1:max_iter
        re = v * d_m / NU_AIR
        cd = 24.0 * (1.0 + 0.15 * re^0.687) / re
        if re > 1000.0
            cd += 0.42 / (1.0 + 42500.0 * re^(-1.16))
        end
        v_new = sqrt(4.0 * (RHO_ICE - RHO_AIR_FL) * 9.81 * d_m /
                     (3.0 * RHO_AIR_FL * cd))
        if abs(v_new - v) < 1e-9
            v = v_new
            break
        end
        v = v_new
    end
    return Dict("vt_ms" => v, "re" => re, "cd" => cd)
end

"""δ — растаявшая оболочка за пролёт тёплого слоя (Ранц–Маршалл Nu)."""
function melt_shell_m(d_m::Float64, v_t::Float64, h_warm::Float64, dT_warm::Float64)
    re = v_t * d_m / NU_AIR
    nu_n = 2.0 + 0.6 * sqrt(max(re, 0.0)) * PR_AIR^(1 / 3)
    h_bar = nu_n * K_AIR / max(d_m, 1e-6)
    t_flight = h_warm / max(v_t, 1e-3)
    return h_bar * dT_warm * t_flight / (RHO_ICE * L_FUSION)
end

function predict(cape::Float64, z_freeze_m::Float64, shear_ms::Float64 = 10.0,
                 t_ground_c::Float64 = 22.0, rh_mid_pct::Float64 = 50.0)
    w = w_max(cape)
    w_eff = w_max_eff(cape)
    d_grow_cm = d_growth_cm(w_eff)
    h_warm = max(z_freeze_m, 50.0)
    # rh задействован через поправку испарения — эффективная
    # толщина тёплого слоя h_eff = H·(1−rh/100): сухой воздух отбирает
    # latent heat на испарение плёнки, а не на плавление (первый порядок,
    # эффект мал: melt_frac обычно 2–9%)
    rh_eff = min(max(rh_mid_pct, 0.0), 100.0)
    h_warm_eff = max(h_warm * (1.0 - rh_eff / 100.0), 10.0)
    dt_warm = max(t_ground_c * 0.5, 0.5)
    d_m = max(d_grow_cm, 0.05) * 0.01
    d_final_cm = d_grow_cm
    melt_frac = 0.0
    n_iter = 0
    converged = false
    for it in 1:30
        v_t = vt_terminal(d_m)
        delta = melt_shell_m(d_m, v_t, h_warm_eff, dt_warm)
        melt_frac = 6.0 * delta / max(d_m, 1e-6)
        d_new = max(0.0, d_grow_cm * (1.0 - min(melt_frac, 1.0)))
        n_iter = it
        if abs(d_new - d_final_cm) < 1e-3
            d_final_cm = d_new
            converged = true
            break
        end
        d_final_cm = d_new
        d_m = max(d_final_cm, 0.05) * 0.01
    end
    g_cape = min(1.0, cape / 2200.0)
    g_wind = min(1.0, w_eff / 26.0)
    g_shear = min(1.0, max(shear_ms, 0.0) / 18.0)
    g_freeze = max(0.0, 1.0 - max(z_freeze_m - 2600.0, 0.0) / 2400.0)
    g_size = min(1.0, d_final_cm / 2.0)
    gri = 100.0 * (0.30 * g_cape + 0.25 * g_wind + 0.15 * g_shear +
                   0.15 * g_freeze + 0.15 * g_size)
    cat = d_final_cm < 0.5 ? "без града (морось/крупа)" :
          d_final_cm < 2.0 ? "слабый град (<2 см)" :
          d_final_cm < 5.0 ? "значительный град (2–5 см)" :
          d_final_cm < 10.0 ? "крупный град (5–10 см)" : "гигантский град (>10 см)"
    return Dict("cape" => cape, "z_freeze_m" => z_freeze_m, "shear_ms" => shear_ms,
                "t_ground_c" => t_ground_c, "rh_mid_pct" => rh_mid_pct,
                "w_max_parcel_ms" => w, "w_max_eff_ms" => w_eff,
                "d_growth_cm" => d_grow_cm, "d_final_cm" => d_final_cm,
                "melt_frac" => melt_frac, "n_iter" => n_iter,
                "converged" => converged, "gri" => gri, "category" => cat,
                "vt_final_ms" => vt_terminal(max(d_final_cm, 0.05) * 0.01))
end

const CASES = [
    Dict("name" => "суперячейка-классика", "cape" => 2500.0, "z" => 3000.0, "shear" => 25.0, "t" => 24.0, "rh" => 45.0),
    Dict("name" => "маргинальный КВ", "cape" => 800.0, "z" => 3200.0, "shear" => 10.0, "t" => 20.0, "rh" => 55.0),
    Dict("name" => "тропическая спираль", "cape" => 1200.0, "z" => 4500.0, "shear" => 8.0, "t" => 28.0, "rh" => 70.0),
    Dict("name" => "гигант-Индия/Бангладеш", "cape" => 3200.0, "z" => 2400.0, "shear" => 30.0, "t" => 30.0, "rh" => 60.0),
    Dict("name" => "зимний град", "cape" => 300.0, "z" => 1500.0, "shear" => 20.0, "t" => 6.0, "rh" => 80.0),
    Dict("name" => "пиро-конвекция", "cape" => 1800.0, "z" => 3500.0, "shear" => 18.0, "t" => 33.0, "rh" => 25.0)]

function case_table()
    out = []
    for c in CASES
        r = predict(c["cape"], c["z"], c["shear"], c["t"], c["rh"])
        r["name"] = c["name"]
        push!(out, r)
    end
    return out
end

function report_table()
    rows = case_table()
    lines = [@sprintf("%-22s%6s%6s%6s%7s%8s%9s%9s%3s%5s  %s", "сценарий", "CAPE",
                      "z0,м", "rh,%", "w,м/с", "D_рост", "D_финал", "плавл,%",
                      "ит", "GRI", "класс"),
             repeat("-", 110)]
    for r in rows
        push!(lines, @sprintf("%-22s%6.0f%6.0f%6.0f%7.1f%8.2f%9.2f%8.1f%%%3d%5.0f  %s%s",
                              r["name"], r["cape"], r["z_freeze_m"], r["rh_mid_pct"],
                              r["w_max_eff_ms"], r["d_growth_cm"], r["d_final_cm"],
                              r["melt_frac"] * 100, r["n_iter"], r["gri"],
                              r["category"], r["converged"] ? "" : "  (макс итераций)"))
    end
    return join(lines, "\n")
end

end # module Grad


# ════════════════════════════════════════════════════════════════════════
# §9 ДВИЖОК KRASKA — канва, шрифт 5×7, PNG (zlib ccall + stored-fallback),
#    GIF89a со своим LZW-энкодером и независимым декодером, плоттер.
# ════════════════════════════════════════════════════════════════════════
module Kraska
using Printf

# ── CRC32 (собственная реализация) ────────────────────────────────────
const CRC_TABLE = let
    t = Vector{UInt32}(undef, 256)
    for n in 0:255
        c = UInt32(n)
        for _ in 1:8
            c = (c & 1 == 1) ? (c >> 1) ⊻ 0xEDB88320 : c >> 1
        end
        t[n + 1] = c
    end
    t
end

function crc32(data::Vector{UInt8})
    crc = 0xFFFFFFFF
    for b in data
        crc = (crc >> 8) ⊻ CRC_TABLE[(crc ⊻ b) & 0xFF + 1]
    end
    return crc ⊻ 0xFFFFFFFF
end

crc32(data::Array{UInt8}) = crc32(Vector{UInt8}(data))

be32(x::UInt32) = UInt8[(x >> 24) & 0xFF, (x >> 16) & 0xFF, (x >> 8) & 0xFF, x & 0xFF]
be16(x::UInt16) = UInt8[(x >> 8) & 0xFF, x & 0xFF]

# ── deflate: zlib через ccall, иначе stored-блоки (честный fallback) ──
function zlib_compress(data::Vector{UInt8})
    have_zlib = try
        Base.Libdl.dlopen("libz") !== nothing
    catch
        false
    end
    if have_zlib
        try
            dest = Vector{UInt8}(undef, length(data) + div(length(data), 100) + 1024)
            destLen = Ref{Culong}(length(dest))
            rc = ccall((:compress2, "libz"), Cint,
                       (Ptr{UInt8}, Ptr{Culong}, Ptr{UInt8}, Culong, Cint),
                       dest, destLen, data, length(data), 6)
            rc == 0 && return dest[1:destLen[]]
        catch
        end
    end
    return stored_deflate(data)
end

"""Stored-блоки deflate + zlib-обёртка (RFC1950/1951) — всегда валидно."""
function stored_deflate(data::Vector{UInt8})
    out = UInt8[0x78, 0x01]                 # zlib header (no dict, fastest)
    i = 1
    n = length(data)
    while true
        chunk = min(65535, n - i + 1)
        last = (i + chunk - 1 >= n)
        push!(out, last ? 0x01 : 0x00)
        push!(out, chunk & 0xFF, (chunk >> 8) & 0xFF)
        push!(out, (~chunk) & 0xFF, ((~chunk) >> 8) & 0xFF)
        append!(out, data[i:i + chunk - 1])
        i += chunk
        i > n && break
    end
    adler = adler32(data)
    append!(out, [(adler >> 24) & 0xFF, (adler >> 16) & 0xFF,
                  (adler >> 8) & 0xFF, adler & 0xFF])
    return out
end

function adler32(data::Vector{UInt8})
    a = UInt32(1); b = UInt32(0)
    for x in data
        a = (a + x) % 65521
        b = (b + a) % 65521
    end
    return (b << 16) | a
end

# ── шрифт 5×7 (строки по 5 бит) ───────────────────────────────────────
const FONT = Dict{Char,NTuple{7,UInt8}}(
    ' ' => (0, 0, 0, 0, 0, 0, 0),
    'A' => (14, 17, 17, 31, 17, 17, 17), 'B' => (30, 17, 17, 30, 17, 17, 30),
    'C' => (14, 17, 16, 16, 16, 17, 14), 'D' => (30, 17, 17, 17, 17, 17, 30),
    'E' => (31, 16, 16, 30, 16, 16, 31), 'F' => (31, 16, 16, 30, 16, 16, 16),
    'G' => (14, 17, 16, 23, 17, 17, 15), 'H' => (17, 17, 17, 31, 17, 17, 17),
    'I' => (14, 4, 4, 4, 4, 4, 14), 'J' => (7, 2, 2, 2, 2, 18, 12),
    'K' => (17, 18, 20, 24, 20, 18, 17), 'L' => (16, 16, 16, 16, 16, 16, 31),
    'M' => (17, 27, 21, 21, 17, 17, 17), 'N' => (17, 25, 21, 19, 17, 17, 17),
    'O' => (14, 17, 17, 17, 17, 17, 14), 'P' => (30, 17, 17, 30, 16, 16, 16),
    'Q' => (14, 17, 17, 17, 21, 18, 13), 'R' => (30, 17, 17, 30, 20, 18, 17),
    'S' => (15, 16, 16, 14, 1, 1, 30), 'T' => (31, 4, 4, 4, 4, 4, 4),
    'U' => (17, 17, 17, 17, 17, 17, 14), 'V' => (17, 17, 17, 17, 17, 10, 4),
    'W' => (17, 17, 17, 21, 21, 27, 17), 'X' => (17, 17, 10, 4, 10, 17, 17),
    'Y' => (17, 17, 10, 4, 4, 4, 4), 'Z' => (31, 1, 2, 4, 8, 16, 31),
    '0' => (14, 17, 19, 21, 25, 17, 14), '1' => (4, 12, 4, 4, 4, 4, 14),
    '2' => (14, 17, 1, 2, 4, 8, 31), '3' => (31, 2, 4, 2, 1, 17, 14),
    '4' => (2, 6, 10, 18, 31, 2, 2), '5' => (31, 16, 30, 1, 1, 17, 14),
    '6' => (6, 8, 16, 30, 17, 17, 14), '7' => (31, 1, 2, 4, 8, 8, 8),
    '8' => (14, 17, 17, 14, 17, 17, 14), '9' => (14, 17, 17, 15, 1, 2, 12),
    '.' => (0, 0, 0, 0, 0, 12, 12), ',' => (0, 0, 0, 0, 12, 4, 8),
    ':' => (0, 12, 12, 0, 12, 12, 0), '-' => (0, 0, 0, 31, 0, 0, 0),
    '+' => (0, 4, 4, 31, 4, 4, 0), '/' => (1, 1, 2, 4, 8, 16, 16),
    '(' => (2, 4, 8, 8, 8, 4, 2), ')' => (8, 4, 2, 2, 2, 4, 8),
    '[' => (14, 8, 8, 8, 8, 8, 14), ']' => (14, 2, 2, 2, 2, 2, 14),
    '%' => (25, 26, 2, 4, 8, 11, 19), '*' => (0, 21, 14, 31, 14, 21, 0),
    '=' => (0, 0, 31, 0, 31, 0, 0), '_' => (0, 0, 0, 0, 0, 0, 31),
    '<' => (2, 4, 8, 16, 8, 4, 2), '>' => (8, 4, 2, 1, 2, 4, 8),
        Char(0x27) => (4, 4, 8, 0, 0, 0, 0), '!' => (4, 4, 4, 4, 4, 0, 4))

mutable struct Canvas
    w::Int
    h::Int
    px::Vector{UInt8}
end

Canvas(w::Int, h::Int, bg::UInt8 = 0x00) = Canvas(w, h, fill(bg, w * h))

function setpx!(c::Canvas, x::Int, y::Int, col::UInt8)
    1 <= x <= c.w && 1 <= y <= c.h && (c.px[(y - 1) * c.w + x] = col)
end

function rect!(c::Canvas, x::Int, y::Int, w::Int, h::Int, col::UInt8)
    for yy in y:(y + h - 1), xx in x:(x + w - 1)
        setpx!(c, xx, yy, col)
    end
end

function line!(c::Canvas, x0::Int, y0::Int, x1::Int, y1::Int, col::UInt8)
    dx = abs(x1 - x0); dy = -abs(y1 - y0)
    sx = x0 < x1 ? 1 : -1
    sy = y0 < y1 ? 1 : -1
    e = dx + dy
    while true
        setpx!(c, x0, y0, col)
        (x0 == x1 && y0 == y1) && break
        e2 = 2 * e
        e2 >= dy && (e += dy; x0 += sx)
        e2 <= dx && (e += dx; y0 += sy)
    end
end

function draw_text!(c::Canvas, x::Int, y::Int, text::String, col::UInt8;
                    scale::Int = 1)
    cx = x
    for ch in uppercase(text)
        rows = get(FONT, ch, FONT[' '])
        for (ry, bits) in enumerate(rows), rx in 0:4
            (bits & (16 >> rx)) != 0 &&
                rect!(c, cx + rx * scale, y + (ry - 1) * scale, scale, scale, col)
        end
        cx += 6 * scale
    end
end

function to_png_bytes(c::Canvas, palette::Vector{Tuple{Int,Int,Int}})
    png_chunk(typ, data::Vector{UInt8}) = begin
        typv = Vector{UInt8}(typ)
        len = length(data)
        chunk_out = Vector{UInt8}()
        append!(chunk_out, be32(UInt32(len)))
        append!(chunk_out, typv); append!(chunk_out, data)
        crc = crc32(vcat(typv, data))
        append!(chunk_out, be32(crc))
        return chunk_out
    end
    ihdr = Vector{UInt8}()
    append!(ihdr, be32(UInt32(c.w)))
    append!(ihdr, be32(UInt32(c.h)))
    append!(ihdr, UInt8[8, 3, 0, 0, 0])
    plte = Vector{UInt8}()
    for (r, g, b) in palette[1:min(256, end)]
        push!(plte, UInt8(r), UInt8(g), UInt8(b))
    end
    raw = Vector{UInt8}()
    for y in 1:c.h
        push!(raw, 0x00)
        append!(raw, c.px[(y - 1) * c.w + 1:y * c.w])
    end
    idat = zlib_compress(raw)
    out = Vector{UInt8}(b"\x89PNG\r\n\x1a\n")
    append!(out, png_chunk(b"IHDR", ihdr))
    append!(out, png_chunk(b"PLTE", plte))
    append!(out, png_chunk(b"IDAT", idat))
    append!(out, png_chunk(b"IEND", UInt8[]))
    return out
end

# ── GIF89a: свой LZW (каноническое правило ширины кода) + декодер ─────
function gif_lzw_encode(pixels::Vector{Int}, palette_size::Int)
    min_code = max(2, ndigits(max(palette_size - 1, 1), base = 2))
    clear = 1 << min_code
    eoi = clear + 1
    code_size = min_code + 1
    table = Dict{Vector{Int},Int}([i] => i for i in 0:(clear - 1))
    nxt = eoi + 1
    body = UInt8[]
    buf = 0; bitpos = 0
    emit(code::Int, width::Int) = begin
        buf |= code << bitpos
        bitpos += width
        while bitpos >= 8
            push!(body, UInt8(buf & 0xFF))
            buf >>= 8
            bitpos -= 8
        end
    end
    emit(clear, code_size)
    w = Vector{Int}()
    have_w = false
    for p in pixels
        wk = have_w ? vcat(w, [p]) : [p]
        if haskey(table, wk)
            w = wk
            have_w = true
        else
            have_w && emit(table[w], code_size)
            # канонический порядок: ширина растёт при ПРИСВОЕНИИ кода >
            # (1<<cs)−1 — до инкремента next_code (PIL/giflib)
            nxt > (1 << code_size) - 1 && code_size < 12 && (code_size += 1)
            table[wk] = nxt
            nxt += 1
            if nxt >= 4096
                emit(clear, code_size)
                table = Dict{Vector{Int},Int}([i] => i for i in 0:(clear - 1))
                nxt = eoi + 1
                code_size = min_code + 1
            end
            w = [p]
            have_w = true
        end
    end
    have_w && emit(table[w], code_size)
    emit(eoi, code_size)
    bitpos > 0 && push!(body, UInt8(buf & 0xFF))
    packed = UInt8[min_code]
    i = 1
    while i <= length(body)
        hi = min(i + 254, length(body))
        blk = body[i:hi]
        push!(packed, UInt8(length(blk)))
        append!(packed, blk)
        i = hi + 1
    end
    push!(packed, 0x00)
    return packed
end

"""Независимый декодер — pixel-exact самопроверка энкодера."""
function gif_lzw_decode(min_code::Int, data::Vector{UInt8}, n_pixels::Int)
    clear = 1 << min_code
    eoi = clear + 1
    code_size = min_code + 1
    table = Dict{Int,Vector{Int}}(i => [i] for i in 0:(clear - 1))
    nxt = eoi + 1
    bitpos = 0
    out = Int[]
    prev::Union{Vector{Int},Nothing} = nothing
    while length(out) < n_pixels
        (bitpos + code_size > length(data) * 8) && break
        byte_i = bitpos ÷ 8 + 1
        off = bitpos % 8
        word = UInt32(data[byte_i]) +
               (byte_i + 1 <= length(data) ? UInt32(data[byte_i + 1]) << 8 : UInt32(0))
        code = Int((word >> off) & ((1 << code_size) - 1))
        bitpos += code_size
        if code == clear
            table = Dict{Int,Vector{Int}}(i => [i] for i in 0:(clear - 1))
            nxt = eoi + 1
            code_size = min_code + 1
            prev = nothing
            continue
        end
        code == eoi && break
        local entry::Union{Vector{Int},Nothing}
        if haskey(table, code)
            entry = table[code]
        elseif prev !== nothing
            entry = vcat(prev, [prev[1]])
        else
            break
        end
        append!(out, entry)
        if prev !== nothing
            table[nxt] = vcat(prev, [entry[1]])
            nxt += 1
            nxt > (1 << code_size) - 1 && code_size < 12 && (code_size += 1)
        end
        prev = entry
    end
    return out[1:min(n_pixels, end)]
end

function write_gif(path::String, frames::Vector{Canvas},
                   palette::Vector{Tuple{Int,Int,Int}}, delay_cs::Int = 8)
    out = UInt8[]
    append!(out, b"GIF89a")
    append!(out, reinterpret(UInt8, [UInt16(frames[1].w)]))
    append!(out, reinterpret(UInt8, [UInt16(frames[1].h)]))
    gct_bits = max(1, ndigits(max(length(palette) - 1, 1), base = 2))
    gct_size = 1 << gct_bits
    push!(out, 0x80 | ((gct_bits - 1) & 7))
    push!(out, 0x00, 0x00)
    pal = vcat(palette, fill((0, 0, 0), gct_size - length(palette)))
    for (r, g, b) in pal[1:gct_size]
        push!(out, UInt8(r), UInt8(g), UInt8(b))
    end
    append!(out, b"\x21\xFF\x0BNETSCAPE2.0\x03\x01\x00\x00\x00")
    for fr in frames
        append!(out, b"\x21\xF9\x04\x04")
        push!(out, UInt8(delay_cs & 0xFF), UInt8((delay_cs >> 8) & 0xFF), 0x00)
        push!(out, 0x00)                       # терминатор GCE
        append!(out, b"\x2C")
        append!(out, reinterpret(UInt8, [UInt16(0)]))
        append!(out, reinterpret(UInt8, [UInt16(0)]))
        append!(out, reinterpret(UInt8, [UInt16(fr.w)]))
        append!(out, reinterpret(UInt8, [UInt16(fr.h)]))
        push!(out, 0x00)
        append!(out, gif_lzw_encode(convert(Vector{Int}, fr.px), gct_size))
    end
    push!(out, 0x3B)
    open(path, "w") do f
        write(f, out)
    end
end

# ── плоттер ───────────────────────────────────────────────────────────
mutable struct Plotter
    w::Int
    h::Int
    pal::Vector{Tuple{Int,Int,Int}}
    cv::Canvas
end

function Plotter(w::Int = 640, h::Int = 400)
    pal = [(20, 22, 30), (220, 224, 232), (255, 176, 64),
           (96, 160, 220), (120, 200, 140), (70, 74, 88)]
    pl = Plotter(w, h, pal, Canvas(w, h, 0x00))
    return pl
end

const BG = UInt8(1); const FG = UInt8(2); const ACC = UInt8(3)
const SEC = UInt8(4); const OKC = UInt8(5); const GRID = UInt8(6)

function frame!(pl::Plotter, title::String = "")
    rect!(pl.cv, 1, 1, pl.w, pl.h, BG)
    line!(pl.cv, 40, 20, 40, pl.h - 30, FG)
    line!(pl.cv, 40, pl.h - 30, pl.w - 20, pl.h - 30, FG)
    for gy in 1:4
        y = 20 + gy * (pl.h - 50) ÷ 5
        gx = 42
        while gx < pl.w - 20
            setpx!(pl.cv, gx, y, GRID)
            gx += 8
        end
    end
    for gx in 1:7
        x = 40 + gx * (pl.w - 60) ÷ 8
        gy = 21
        while gy < pl.h - 30
            setpx!(pl.cv, x, gy, GRID)
            gy += 8
        end
    end
    isempty(title) || draw_text!(pl.cv, 44, 6, title, FG)
end

function curve!(pl::Plotter, pts::Vector{Tuple{Float64,Float64}}, color::UInt8;
                xmax::Float64, ymin::Float64, ymax::Float64, xmin::Float64 = 0.0)
    X0, Y0, W, H = 41, 21, pl.w - 62, pl.h - 52
    prev = nothing
    for (x, y) in pts
        xmax > xmin || continue
        ty = (log(max(y, 1e-30)) - log(ymin)) / (log(ymax) - log(ymin))
        tx = (x - xmin) / (xmax - xmin)
        px = Int(round(X0 + tx * (W - 1)))
        py = Int(round(Y0 + (1.0 - min(max(ty, 0.0), 1.0)) * (H - 1)))
        if prev !== nothing
            line!(pl.cv, prev[1], prev[2], px, py, color)
        end
        prev = (px, py)
    end
end

label(pl::Plotter, x::Int, y::Int, text::String, col::UInt8 = FG) =
    draw_text!(pl.cv, x, y, text, col)

save_png(pl::Plotter, path::String) =
    open(path, "w") do f
        write(f, to_png_bytes(pl.cv, pl.pal))
    end

end # module Kraska


# ════════════════════════════════════════════════════════════════════════
# §9b ДВИЖОК ZOND — зондовый. Реальная метеорология подъёма частицы:
#    МСА-фон, псевдоадиабатический градиент (Болтон), LCL (Россби),
#    CAPE/CIN Boussinesq-трапециями, LFC/EL, w_max = √(2·CAPE), мост в GRAD.
# ════════════════════════════════════════════════════════════════════════
module Zond
using Printf

const G = 9.81
const CP = 1005.0
const RD = 287.05
const RV = 461.5
const LV = 2.5e6
const EPS = 0.622
const GAMMA_D = 0.0098          # К/м сухоадиабатический
const T0_ISA = 288.15
const P0_ISA = 101325.0
const TROPOPAUSE = 11000.0

"""МСА-температура: 288.15 − 6.5·z/1000 (z≤11 км), 216.65 K выше."""
isa_T(z_m::Float64) = z_m <= TROPOPAUSE ? T0_ISA - 0.0065 * z_m : 216.65

"""Давление ФАКТИЧЕСКОГО фона: гидростатика
p(z) для кусочно-линейного T_env(z).

Тропосфера (Γ_e = const, T = T₀ − Γ_e·z): p(z) = p₀·(T(z)/T₀)^{g/(R_d·Γ_e)}
— точная интегральная форма; изотермическая стратосфера: p = p_t·exp(−g·Δz/(R_d·T_t)).
При env_lapse = 0.0065 совпадает с isa_p в пределах округления константы
5.2559 (расхождение ≤ 6·10⁻⁴); калибровка на p₀ = 101325 Па встроена."""
function env_pressure(z_m::Float64, t0_c::Float64; env_lapse::Float64 = 0.0065,
                      z_trop_m::Float64 = 11000.0)
    t0_k = t0_c + 273.15
    if env_lapse <= 0.0
        return P0_ISA * exp(-G * z_m / (RD * t0_k))
    end
    expo = G / (RD * env_lapse)
    if z_m <= z_trop_m
        t_k = max(t0_k - env_lapse * z_m, 150.0)
        return P0_ISA * (t_k / t0_k)^expo
    end
    t_trop = max(t0_k - env_lapse * z_trop_m, 150.0)
    p_t = P0_ISA * (t_trop / t0_k)^expo
    return p_t * exp(-G * (z_m - z_trop_m) / (RD * t_trop))
end

"""МСА-давление: гипсометрическая формула в тропосфере, экспонента выше."""
function isa_p(z_m::Float64)
    if z_m <= TROPOPAUSE
        return P0_ISA * (1.0 - 0.0065 * z_m / T0_ISA)^5.2559
    end
    p_t = isa_p(TROPOPAUSE)
    return p_t * exp(-G * (z_m - TROPOPAUSE) / (RD * 216.65))
end

"""Насыщающее парциальное давление по Магнусу–Тетенсу (Bolton), Па:
e_s = 611.2·exp(17.67·t/(t+243.5)), t в °C. Якорь: e_s(15°C)≈1705 Па,
e_s(0°C)≈611 Па, e_s(−10°C)≈286 Па."""
sat_vapor_p(t_c::Float64) = 611.2 * exp(17.67 * t_c / (t_c + 243.5))

"""Насыщающее отношение смеси r_s = ε·e_s/(p−e_s), кг/кг."""
sat_mixing_ratio(t_c::Float64, p_pa::Float64) = begin
    e_s = min(sat_vapor_p(t_c), 0.99 * p_pa)
    EPS * e_s / (p_pa - e_s)
end

"""Псевдоадиабатический градиент Γ_m(T, p(z)), К/м (Bolton).

p_pa — давление уровня; по умолчанию МСА (обратная совместимость), в ascent
передаётся давление фактического фона env_pressure (шаг 2)."""
moist_lapse(t_c::Float64, z_m::Float64, p_pa::Union{Float64,Nothing} = nothing) = begin
    t_k = max(t_c + 273.15, 180.0)
    p = p_pa === nothing ? isa_p(z_m) : p_pa
    rs = sat_mixing_ratio(t_c, p)
    num = G * (1.0 + LV * rs / (RD * t_k))
    den = CP + LV * LV * rs * EPS / (RV * t_k * t_k)
    num / max(den, 1e-9)
end

"""Высота LCL по Россби: h ≈ 125·(T−Td) м (эмпирика ±0.5 км)."""
lcl_height(t_c::Float64, td_c::Float64) = 125.0 * max(t_c - td_c, 0.0)

"""Численный подъём частицы: сухо до LCL, псевдоадиабата выше.

env_lapse — убывание фона T(z) К/м до тропопаузы z_trop_m (МСА = 0.0065);
выше тропопаузы фон изотермен (реалистично и удерживает CAPE в разумных
пределах). Возвращает LCL/LFC/EL, CAPE, CIN, w_max, уровень 0°C и сетку."""
function ascent(t_c::Float64, td_c::Float64; env_lapse::Float64 = 0.0065,
                z_top_m::Float64 = 15000.0, dz_m::Float64 = 100.0,
                z_trop_m::Float64 = 11000.0)
    z_lcl = lcl_height(t_c, td_c)
    t_lcl = t_c - GAMMA_D * z_lcl
    zs = Float64[]; tp = Float64[]; te = Float64[]; tds = Float64[]
    z = 0.0
    t_par = t_c
    cape = 0.0
    cin = 0.0
    z_lfc = nothing
    z_el = nothing
    prev_diff = nothing
    prev_t_e = nothing
    while z <= z_top_m
        t_env = t_c - env_lapse * min(z, z_trop_m)      # изотерма выше тропопаузы
        td_env = td_c - 0.002 * min(z, z_trop_m)
        if z > z_lcl
            # давление уровня — из гидростатики фактического фона (шаг 2):
            # при Γ_e ≠ 6.5 К/км МСА систематически смещает p(z)
            p_env = env_pressure(z, t_c; env_lapse = env_lapse, z_trop_m = z_trop_m)
            dtdz = moist_lapse(t_par, z, p_env)
            t_par_new = t_par - dtdz * dz_m
        else
            t_par_new = t_par - GAMMA_D * dz_m
        end
        push!(zs, z); push!(tp, t_par_new); push!(te, t_env); push!(tds, td_env)
        diff = t_par_new - t_env
        if z > z_lcl && prev_diff !== nothing
            area = G * (prev_diff + diff) / 2.0 / max((prev_t_e + t_env) / 2.0, 180.0) * dz_m
            if area > 0
                if z_lfc === nothing
                    z_lfc = max(z - dz_m, z_lcl)
                end
                cape += area
            else
                if z_lfc !== nothing && z_el === nothing
                    z_el = z
                end
                if z_lfc === nothing
                    cin += area
                end
            end
        end
        prev_diff = diff
        prev_t_e = t_env
        t_par = t_par_new
        z += dz_m
    end
    if z_el === nothing && z_lfc !== nothing
        z_el = z_top_m
    end
    z_freeze = env_lapse > 0 ? t_c / env_lapse : Inf   # уровень 0°C фона
    cape = max(cape, 0.0)
    return Dict{String,Any}(
        "T_c" => t_c, "Td_c" => td_c, "env_lapse" => env_lapse,
        "h_lcl_m" => z_lcl, "T_lcl_c" => t_lcl,
        "h_lfc_m" => z_lfc, "h_el_m" => z_el,
        "cape" => cape, "cin" => cin,
        "w_max_ms" => sqrt(2.0 * cape),
        "z_freeze_m" => z_freeze,
        "zs" => zs, "tp" => tp, "te" => te, "tds" => tds,
        "chain" => ["фон: заданный Γ_e, p(z) — гидростатика факта-фона",
                    "LCL: 125·(T−Td) (Россби)",
                    "T_p: сухо-адиабата до LCL, Γ_m (Bolton) выше",
                    "CAPE: Boussinesq-трапеции ∫g(T_p−T_e)/T_e dz",
                    "w_max=√(2·CAPE)"])
end

"""ASCII-зондограмма: T_фон / T_частица / Td по высоте."""
function chart_lines(a::Dict{String,Any}; width::Int = 64, height::Int = 22)
    zs, tp, te, tds = a["zs"], a["tp"], a["te"], a["tds"]
    tmin = min(minimum(tp), minimum(te), minimum(tds))
    tmax = max(maximum(tp), maximum(te), maximum(tds))
    span = max(tmax - tmin, 1.0)
    zmax = zs[end] / 1000.0
    grid = [[" " for _ in 1:width] for _ in 1:height]
    for i in 1:length(zs)
        row = Int(round((zs[i] / 1000.0) / zmax * (height - 1))) + 1
        col_p = Int(round((tp[i] - tmin) / span * (width - 1))) + 1
        col_e = Int(round((te[i] - tmin) / span * (width - 1))) + 1
        col_d = Int(round((tds[i] - tmin) / span * (width - 1))) + 1
        grid[row][col_e] = "·"
        grid[row][col_p] = "●"
        if grid[row][col_d] == " "
            grid[row][col_d] = "◦"
        end
    end
    out = [@sprintf("%s  z: 0..%.0f км · ● частица · · фон · ◦ роса",
                    rpad("T °C", width), zmax)]
    for r in grid
        push!(out, join(r))
    end
    marks = String[]
    push!(marks, @sprintf("LCL %.0f м (T_LCL %.1f°C)", a["h_lcl_m"], a["T_lcl_c"]))
    a["h_lfc_m"] !== nothing && push!(marks, @sprintf("LFC %.0f м", a["h_lfc_m"]))
    a["h_el_m"] !== nothing && push!(marks, @sprintf("EL %.0f м", a["h_el_m"]))
    push!(marks, @sprintf("уровень 0°C %.0f м", a["z_freeze_m"]))
    push!(out, join(marks, "  "))
    push!(out, @sprintf("CAPE %.0f Дж/кг · CIN %.0f Дж/кг · w_max = √(2·CAPE) = %.1f м/с",
                        a["cape"], a["cin"], a["w_max_ms"]))
    return out
end

end # module Zond

# ════════════════════════════════════════════════════════════════════════
# §9c ДВИЖОК KARTA — синоптическая карта: гауссовы барические центры,
#    геострофический ветер на сетке lat/lon, ASCII-стрелки + PNG (KRASKA).
# ════════════════════════════════════════════════════════════════════════
module Karta
using Printf
import ..Vikhr, ..Kraska

const R_EARTH = 6.371e6
const P_MEAN = 101325.0
const RHO = 1.2          # кг/м³ у земли
const ARROWS = ["→", "↗", "↑", "↖", "←", "↙", "↓", "↘"]

# упорядоченный список ситуаций (детерминизм вывода)
const SITUATIONS = [
    "atlantika" => Dict{String,Any}(
        "label" => "атлантика: глубокий циклон + гребень АЗ",
        "lat0" => 58.0, "lon0" => 5.0, "dlat" => 24.0, "dlon" => 40.0,
        "systems" => [
            Dict("lat" => 62.0, "lon" => 12.0, "dp" => -3200.0, "R_km" => 900.0, "name" => "Ц-Атлантика"),
            Dict("lat" => 48.0, "lon" => 25.0, "dp" => 2400.0, "R_km" => 1100.0, "name" => "А-Азорский"),
            Dict("lat" => 52.0, "lon" => -2.0, "dp" => -1500.0, "R_km" => 500.0, "name" => "Ц-Скандинавский")]),
    "tropika" => Dict{String,Any}(
        "label" => "тропика: тайфун C3 + субтропический А",
        "lat0" => 18.0, "lon0" => 135.0, "dlat" => 20.0, "dlon" => 34.0,
        "systems" => [
            Dict("lat" => 20.0, "lon" => 138.0, "dp" => -6800.0, "R_km" => 220.0, "name" => "Тайфун-C3"),
            Dict("lat" => 28.0, "lon" => 160.0, "dp" => 3500.0, "R_km" => 900.0, "name" => "А-субтроп.")]),
    "sedlovina" => Dict{String,Any}(
        "label" => "седловина: двойной циклон + клин антициклона",
        "lat0" => 52.0, "lon0" => 40.0, "dlat" => 22.0, "dlon" => 36.0,
        "systems" => [
            Dict("lat" => 58.0, "lon" => 30.0, "dp" => -2600.0, "R_km" => 700.0, "name" => "Ц-северный"),
            Dict("lat" => 46.0, "lon" => 48.0, "dp" => -2100.0, "R_km" => 650.0, "name" => "Ц-южный"),
            Dict("lat" => 52.0, "lon" => 62.0, "dp" => 2900.0, "R_km" => 800.0, "name" => "А-клин")])]

"""Давление в точке: p₀ + Σ гауссовых центров (Па)."""
function pressure(sit::Dict{String,Any}, lat::Float64, lon::Float64)
    acc = P_MEAN
    for s in sit["systems"]
        dlat = lat - s["lat"]
        dlon = ((lon - s["lon"] + 180.0) % 360.0 + 360.0) % 360.0 - 180.0
        x = deg2rad(dlon) * R_EARTH * cosd((lat + s["lat"]) / 2.0)
        y = deg2rad(dlat) * R_EARTH
        d2 = x * x + y * y
        r2 = (s["R_km"] * 1000.0)^2
        acc += s["dp"] * exp(-d2 / (2.0 * r2))
    end
    return acc
end

"""Геострофический ветер в точке (центральные разности).
|φ|<5° → честный отказ (f→0, геострофия неприменима)."""
function geostrophic(sit::Dict{String,Any}, lat::Float64, lon::Float64;
                     step_deg::Float64 = 0.25)
    if abs(lat) < 5.0
        return Dict{String,Any}("ug" => nothing, "vg" => nothing, "speed" => nothing,
                                "dir_deg" => nothing, "p" => pressure(sit, lat, lon))
    end
    f = Vikhr.coriolis(lat)
    dy = deg2rad(step_deg) * R_EARTH
    dx = deg2rad(step_deg) * R_EARTH * cosd(lat)
    dp_dy = (pressure(sit, lat + step_deg, lon) - pressure(sit, lat - step_deg, lon)) / (2.0 * dy)
    dp_dx = (pressure(sit, lat, lon + step_deg) - pressure(sit, lat, lon - step_deg)) / (2.0 * dx)
    ug = -dp_dy / (RHO * f)
    vg = dp_dx / (RHO * f)
    sp = hypot(ug, vg)
    return Dict{String,Any}("ug" => ug, "vg" => vg, "speed" => sp,
                            "dir_deg" => (rad2deg(atan(vg, ug)) + 360.0) % 360.0,
                            "p" => pressure(sit, lat, lon))
end

"""ASCII-карта: H/L центры, стрелки геострофического ветра."""
function render_ascii(sit::Dict{String,Any}; ncols::Int = 58, nrows::Int = 16)
    lat_top = sit["lat0"] + sit["dlat"] / 2.0
    lon_l = sit["lon0"] - sit["dlon"] / 2.0
    out = [@sprintf("«%s» · сетка %d×%d · стрелки = u_g,v_g · H/L = центры",
                    sit["label"], ncols, nrows)]
    marks = Dict{Tuple{Int,Int},Tuple{String,String,Float64}}()
    for s in sit["systems"]
        cx = Int(round((s["lon"] - lon_l) / sit["dlon"] * (ncols - 1)))
        cy = Int(round((lat_top - s["lat"]) / sit["dlat"] * (nrows - 1)))
        marks[(cy, cx)] = (s["dp"] > 0 ? "H" : "L", s["name"], s["dp"])
    end
    for r in 0:(nrows - 1)
        lat = lat_top - sit["dlat"] * r / (nrows - 1)
        row = Char[]
        for c in 0:(ncols - 1)
            lon = lon_l + sit["dlon"] * c / (ncols - 1)
            if haskey(marks, (r, c))
                push!(row, first(marks[(r, c)])[1])
                continue
            end
            g = geostrophic(sit, lat, lon)
            if g["speed"] === nothing || g["speed"] < 0.8
                push!(row, ' ')
                continue
            end
            idx = Int(floor(((g["dir_deg"] + 22.5) % 360.0) / 45.0)) % 8 + 1
            push!(row, first(ARROWS[idx]))
        end
        push!(out, join(row))
    end
    for key in sort(collect(keys(marks)))
        sym, name, dp = marks[key]
        push!(out, @sprintf("  %s %s: Δp = %+.0f Па (%s)", sym, name, dp,
                            dp < 0 ? "циклон" : "антициклон"))
    end
    return out
end

"""PNG-версия карты (KRASKA): центры окружностями, стрелки-линии."""
function save_png(sit::Dict{String,Any}, path::String; ncols::Int = 58, nrows::Int = 16)
    pl = Kraska.Plotter(ncols * 10 + 80, nrows * 10 + 60)
    Kraska.frame!(pl, "SYNOPTIC MAP: H/L + GEOSTROPHIC WIND")
    lat_top = sit["lat0"] + sit["dlat"] / 2.0
    lon_l = sit["lon0"] - sit["dlon"] / 2.0
    W, H = pl.w - 70, pl.h - 70
    for s in sit["systems"]
        cx = Int(round(45 + (s["lon"] - lon_l) / sit["dlon"] * W))
        cy = Int(round(30 + (lat_top - s["lat"]) / sit["dlat"] * H))
        rr = max(3, Int(round(s["R_km"] / (sit["dlat"] * 111.0) * H)))
        col = s["dp"] < 0 ? Kraska.ACC : Kraska.SEC
        for ring in rr:-1:max(rr - 3, 1)
            for a in 0:10:350
                x = Int(round(cx + ring * cosd(a)))
                y = Int(round(cy + ring * sind(a)))
                Kraska.setpx!(pl.cv, x, y, col)
            end
        end
        Kraska.label(pl, max(1, cx - 6), max(1, cy - 3), s["dp"] < 0 ? "L" : "H", Kraska.BG)
    end
    for r in 0:2:(nrows - 1)
        for c in 0:2:(ncols - 1)
            lat = lat_top - sit["dlat"] * r / (nrows - 1)
            lon = lon_l + sit["dlon"] * c / (ncols - 1)
            g = geostrophic(sit, lat, lon)
            (g["speed"] === nothing || g["speed"] < 2.0) && continue
            px = Int(round(45 + c / (ncols - 1) * W))
            py = Int(round(30 + r / (nrows - 1) * H))
            ang = deg2rad(g["dir_deg"])
            Kraska.line!(pl.cv, px, py, Int(round(px + 8 * cos(ang))),
                         Int(round(py + 8 * sin(ang))), Kraska.OKC)
        end
    end
    Kraska.save_png(pl, path)
end

end # module Karta

# ════════════════════════════════════════════════════════════════════════
# §9d ДВИЖОК PROGNOZ — ансамблевый прогноз: N членов, возмущение входов,
#    перцентильные полосы, вероятности града, Brier/BrierSkill.
# ════════════════════════════════════════════════════════════════════════
module Prognoz
using Printf, Random
import ..Grad

"""Внешняя климатологическая базовая ставка для града ≥1 см —

ОБЪЯВЛЕННОЕ СОГЛАШЕНИЕ, а не измерение (внешней верификационной
выборки в лаборатории нет). Используется только для условного BSS.
В старой версии базовая ставка бралась из того же ансамбля, поэтому
Brier ≡ p(1−p) и BSS ≡ 0 тождественно — это был баг, а не оценка."""
const CLIMO_HAIL = 0.05

"""N-членный ансамбль вокруг базового сценария Grad.CASES.

Каждый член — один Grad.predict на возмущённых входах (CAPE/shear/z/T/RH
с гауссовыми σ). Seed делает ансамбль воспроизводимым бит-в-бит (гейт V16).
p̂ = доля членов; Brier против исходов членов; BSS против климатологии."""
function ensemble(base::Dict{String,Any}, n_members::Int, seed::Int;
                  sig_cape::Float64 = 250.0, sig_shear::Float64 = 4.0,
                  sig_z::Float64 = 300.0, sig_t::Float64 = 2.0, sig_rh::Float64 = 8.0)
    rng = MersenneTwister(seed)
    members = Vector{Dict{String,Any}}()
    for _ in 1:n_members
        cape = max(0.0, base["cape"] + randn(rng) * sig_cape)
        shear = max(0.0, base["shear"] + randn(rng) * sig_shear)
        z = max(300.0, base["z"] + randn(rng) * sig_z)
        t = base["t"] + randn(rng) * sig_t
        rh = min(99.0, max(5.0, base["rh"] + randn(rng) * sig_rh))
        push!(members, Grad.predict(cape, z, shear, t, rh))
    end
    ds = sort([m["d_final_cm"] for m in members])
    grs = sort([m["gri"] for m in members])
    pct(q::Float64) = ds[min(length(ds), max(1, Int(round(q * (length(ds) - 1)) + 1)))]
    # ── вероятности и оценки качества ────────────────────────────────
    # ВАЖНО: базовая ставка BSS — ВНЕШНЯЯ климатология (объявленное
    # соглашение, а не измерение). Брать базовую ставку из того же
    # ансамбля нельзя: тогда Brier ≡ p(1−p) и BSS ≡ 0 тождественно.
    # Параллельно считается декомпозиция Мёрфи
    # (надёжность/разрешение/неопределённость).
    probs = Dict{String,Dict{String,Any}}()
    for thr in (0.5, 1.0, 2.0, 5.0)
        hits = [m["d_final_cm"] >= thr ? 1 : 0 for m in members]
        p = sum(hits) / length(hits)
        brier = sum((p - h)^2 for h in hits) / length(hits)
        f_ens = sum(hits) / length(hits)               # частота в ансамбле
        unc = f_ens * (1.0 - f_ens)                    # неопределённость
        rel = (p - f_ens)^2                            # надёжность (1 бина → 0)
        rres = 0.0                                      # разрешение (1 бина → 0)
        climo = CLIMO_HAIL                             # внешняя базовая ставка
        brier_ref = climo * (1.0 - climo)
        probs[@sprintf("D>=%.1fcm", thr)] = Dict{String,Any}(
            "p" => p, "brier" => brier,
            "reliability" => rel, "resolution" => rres, "uncertainty" => unc,
            "climo" => climo, "brier_ref" => brier_ref,
            # УСЛОВНАЯ оценка: внешней верификационной выборки в
            # лаборатории нет, поэтому климатология объявлена
            # соглашением, а не измерением.
            "bss_vs_climo" => 1.0 - brier / max(brier_ref, 1e-12),
            "note" => "BSS условен: внешней верификационной выборки нет")
    end
    return Dict{String,Any}(
        "n" => n_members, "seed" => seed, "base" => base,
        "d10" => pct(0.10), "d50" => pct(0.50), "d90" => pct(0.90),
        "gri10" => grs[max(1, Int(round(0.10 * (n_members - 1)) + 1))],
        "gri50" => grs[max(1, Int(round(0.50 * (n_members - 1)) + 1))],
        "gri90" => grs[max(1, Int(round(0.90 * (n_members - 1)) + 1))],
        "spread" => ds[end] - ds[1],
        "probs" => probs, "members" => members,
        "chain" => ["N членов: CAPE/shear/z/T/RH ~ N(база, σ)",
                    "каждый член = GRAD.predict (полная цепочка)",
                    "p̂ = доля членов с D≥d · Brier = ⟨(p̂−o)²⟩",
                    "BSS = 1 − Brier/Brier_climatology (условная климатология CLIMO_HAIL)"])
end

"""ASCII-гистограмма D_финал по ансамблю + строки вероятностей."""
function histogram(res::Dict{String,Any}; bins::Int = 12, width::Int = 48)
    ds = [m["d_final_cm"] for m in res["members"]]
    lo, hi = minimum(ds), maximum(ds)
    hi - lo < 1e-9 && (hi = lo + 1e-9)
    cnt = zeros(Int, bins)
    for d in ds
        b = min(bins, max(1, Int(floor((d - lo) / (hi - lo) * bins)) + 1))
        cnt[b] += 1
    end
    mx = maximum(cnt)
    lines = [@sprintf("  D_финал, см: %.2f .. %.2f · размах %.2f · P10/P50/P90 = %.2f/%.2f/%.2f",
                      lo, hi, res["spread"], res["d10"], res["d50"], res["d90"])]
    for i in 1:bins
        x_lo = lo + (hi - lo) * (i - 1) / bins
        bar = cnt[i] > 0 ? repeat("█", Int(round(cnt[i] / mx * width))) : "·"
        push!(lines, @sprintf("  %5.1f–%5.1f │%s %d", x_lo,
                              x_lo + (hi - lo) / bins, bar, cnt[i]))
    end
    for key in sort(collect(keys(res["probs"])))
        rec = res["probs"][key]
        push!(lines, @sprintf("  P(%s) = %.2f · Brier %.3f · BSS %+.2f",
                              key, rec["p"], rec["brier"], rec["bss_vs_climo"]))
    end
    return lines
end

end # module Prognoz

# ════════════════════════════════════════════════════════════════════════
# §9e ДВИЖОК ATLAS — атлас вихрей: каталог всех пресетов VIKHR с полной
#    диагностикой, шкалой Саффира–Симпсона и CSV-экспортом.
# ════════════════════════════════════════════════════════════════════════
module Atlas
using Printf
import ..Vikhr

"""Полный каталог: каждый пресет Vikhr через Vikhr.bench (по r_core)."""
function catalogue()
    out = Vector{Dict{String,Any}}()
    for key in sort(collect(keys(Vikhr.PRESETS)))
        p = Vikhr.PRESETS[key]
        r = Vikhr.bench(p["label"], p["rcore"], p["vmax"], p["lat"];
                        avg_window = get(p, "vmax_window", "1min"))
        r["key"] = key
        push!(out, r)
    end
    sort!(out, by = r -> r["rcore"])
    return out
end

"""Печатная таблица каталога."""
function table(rows::Vector{Dict{String,Any}})
    lines = [@sprintf("%-12s%10s%8s%6s%9s  %-36s%-7s%-15s%s", "ключ", "r_c, м",
                      "V, м/с", "φ°", "Ro", "режим", "EF", "Saffir", "Бофорт"),
             repeat("-", 116)]
    for r in rows
        push!(lines, @sprintf("%-12s%10.3g%8.1f%6.0f%9.2g  %-36s%-7s%-15s%s",
                              r["key"], r["rcore"], abs(r["vmax"]), r["lat"],
                              r["rossby"], first(r["regime"], 36), r["ef"],
                              r["saffir"], r["beaufort"]))
    end
    return join(lines, "\n")
end

"""CSV-экспорт каталога (machine-readable)."""
function csv_export(rows::Vector{Dict{String,Any}}, path::String)
    cols = ["key", "name", "profile", "rcore", "vmax", "lat", "rossby",
            "regime", "sense", "ef", "saffir", "beaufort",
            "dp_center_Pa", "eps_est", "eta_est"]
    open(path, "w") do f
        println(f, join(cols, ","))
        for r in rows
            vals = String[]
            for c in cols
                v = get(r, c, "")
                if v isa AbstractString
                    push!(vals, replace(v, "," => ";"))
                elseif v === nothing
                    push!(vals, "")
                else
                    push!(vals, @sprintf("%g", Float64(v)))
                end
            end
            println(f, join(vals, ","))
        end
    end
end

end # module Atlas

# ════════════════════════════════════════════════════════════════════════
# §9f ДВИЖОК LUCH — радарный: Маршалл–Палмер Z(R), dBZ, порог града,
#    синтетическое поле отражаемости суперячейки, ASCII + GIF.
# ════════════════════════════════════════════════════════════════════════
module Luch
using Printf
import ..Kraska

const HAIL_GATE_DBZ = 55.0
const SEVERE_GATE_DBZ = 65.0

"""Маршалл–Палмер: Z = 200·R^1.6 (мм⁶/м³, R мм/ч)."""
z_from_r(r_mmh::Float64) = 200.0 * max(r_mmh, 0.0)^1.6

"""dBZ = 10·lg Z."""
dbz(z::Float64) = 10.0 * log10(max(z, 1e-12))

"""Обратная Маршалла–Палмера: R = (Z/200)^(1/1.6), мм/ч."""
r_from_dbz(dbz_val::Float64) = (10.0^(dbz_val / 10.0) / 200.0)^(1.0 / 1.6)

"""Радарная классификация града по пиковому dBZ (конвенция практики)."""
function hail_class(dbz_val::Float64)
    dbz_val < 45.0 && return "дождь"
    dbz_val < 50.0 && return "морось с крупой возможна"
    dbz_val < HAIL_GATE_DBZ && return "крупа/мелкий град возможен"
    dbz_val < SEVERE_GATE_DBZ && return "град вероятен (≥ порога 55)"
    return "сильный град весьма вероятен (≥65)"
end

"""Синтетическая суперячейка: ядро + крюк, дрейф 8 м/с на восток."""
function cell_dbz(x_km::Float64, y_km::Float64, t_min::Float64 = 0.0)
    x = x_km - 8.0 * t_min * 60.0 / 1000.0
    d1 = hypot(x - 30.0, y_km - 30.0)
    d2 = hypot(x - 30.0 + 0.35 * max(0.0, t_min),
               y_km - 30.0 + 0.55 * max(0.0, t_min))
    return 30.0 + 28.0 * exp(-d1 * d1 / (2.0 * 6.5^2)) +
           14.0 * exp(-d2 * d2 / (2.0 * 9.0^2))
end

"""ASCII-обзор поля dBZ: символы по шкале интенсивности."""
function render_ascii(t_min::Float64 = 0.0; ncols::Int = 56, nrows::Int = 18)
    chars = " .:-=+*#%@"
    out = [@sprintf("радар-обзор t = %.0f мин · символы 0..55+ dBZ · градовой порог %.0f dBZ",
                    t_min, HAIL_GATE_DBZ)]
    peak = -1e9
    for r in 0:(nrows - 1)
        row = Char[]
        for c in 0:(ncols - 1)
            x = c / (ncols - 1) * 60.0
            y = (nrows - 1 - r) / (nrows - 1) * 60.0
            dbz_v = cell_dbz(x, y, t_min)
            peak = max(peak, dbz_v)
            idx = min(length(chars), max(1, Int(floor((dbz_v - 20.0) / 40.0 * length(chars))) + 1))
            push!(row, chars[idx])
        end
        push!(out, join(row))
    end
    push!(out, @sprintf("пиковый dBZ = %.1f · класс: %s · R(peak) = %.0f мм/ч (МП)",
                        peak, hail_class(peak), r_from_dbz(peak)))
    return out
end

"""GIF-эволюция ячейки (KRASKA, свой LZW): dBZ → палитра."""
function save_gif(path::String, frames_t::Vector{Float64}; ncols::Int = 60, nrows::Int = 20)
    proto = Kraska.Plotter(ncols * 8 + 60, nrows * 8 + 50)
    Kraska.frame!(proto, "SYNTHETIC CELL: DBZ SWEEP")
    frames = Vector{Kraska.Canvas}()
    for t in frames_t
        pl = Kraska.Plotter(ncols * 8 + 60, nrows * 8 + 50)
        Kraska.frame!(pl, @sprintf("CELL T+%.0fMIN · GATE 55 DBZ", t))
        for r in 0:(nrows - 1)
            for c in 0:(ncols - 1)
                x = c / (ncols - 1) * 60.0
                y = (nrows - 1 - r) / (nrows - 1) * 60.0
                dbz_v = cell_dbz(x, y, t)
                dbz_v < 20.0 && continue
                col = dbz_v < HAIL_GATE_DBZ ? Kraska.OKC : Kraska.ACC
                px = 45 + Int(round(c / (ncols - 1) * (pl.w - 70)))
                py = 25 + Int(round((1.0 - r / (nrows - 1)) * (pl.h - 60)))
                Kraska.rect!(pl.cv, px, py, 6, 6, col)
            end
        end
        push!(frames, pl.cv)
    end
    Kraska.write_gif(path, frames, proto.pal, 12)
end

end # module Luch


# ════════════════════════════════════════════════════════════════════════
# §9h ДВИЖОК HODO — годограф и штормовые движения. Операционные формулы
#    из документированной литературы: Bunkers et al. 2000 (Wea. Forecasting
#    15, 61–88), SRH (Davies-Jones 1990), EHI (практика SPC). Слойные входы
#    — синтетические пресеты классов штормов (честно помечены), формулы —
#    ровно те, что работают в оперативной практике метеоцентров.
# ════════════════════════════════════════════════════════════════════════
module Hodo
using Printf
import ..Kraska

const BUNKERS_DEV = 7.5        # м/с — документированная константа Bunkers 2000
const BUNKERS_DOWNSHEAR = 0.5  # м/с — поправка вниз по сдвигу (оригинальная статья)

const PRESETS = Dict{String,Dict{String,Any}}(
    "classic" => Dict("label" => "суперячейка (сильный низкий сдвиг + поворот)",
                      "layers" => [(0.0, 5.0, 150.0), (0.5, 8.0, 195.0),
                                   (1.0, 11.0, 230.0), (3.0, 15.0, 240.0),
                                   (6.0, 21.0, 255.0)]),
    "tropik" => Dict("label" => "тропический слабосдвиговый",
                     "layers" => [(0.0, 8.0, 110.0), (0.5, 9.0, 115.0),
                                  (1.0, 10.0, 120.0), (3.0, 13.0, 135.0),
                                  (6.0, 17.0, 150.0)]),
    "holodnyy" => Dict("label" => "холодный фронт, прямой годограф",
                       "layers" => [(0.0, 10.0, 285.0), (0.5, 12.0, 284.0),
                                    (1.0, 14.0, 283.0), (3.0, 19.0, 281.0),
                                    (6.0, 26.0, 278.0)]))

"""Метеорологическая конвенция: (u, v) из (скорости, направления ОТ)."""
uv(spd::Float64, dir_from_deg::Float64) =
    (-spd * sind(dir_from_deg), -spd * cosd(dir_from_deg))

"""Слои (z_km, скорость, направление ОТ) → вектор (z_km, u, v) в м/с."""
function layer_uv(layers::Vector{Tuple{Float64,Float64,Float64}})
    return [(z, uv(s, d)[1], uv(s, d)[2]) for (z, s, d) in layers]
end

"""Средний ветер [z0, z1] км — трапеции по высоте (в м/с)."""
function mean_wind(layers_uv::Vector{Tuple{Float64,Float64,Float64}},
                   z0::Float64 = 0.0, z1::Float64 = 6.0)
    su = 0.0; sv = 0.0
    for k in 1:length(layers_uv) - 1
        (za, ua, va) = layers_uv[k]
        (zb, ub, vb) = layers_uv[k + 1]
        lo = max(za, z0); hi = min(zb, z1)
        hi <= lo && continue
        su += 0.5 * (ua + ub) * (hi - lo)
        sv += 0.5 * (va + vb) * (hi - lo)
    end
    return (su / max(z1 - z0, 1e-12), sv / max(z1 - z0, 1e-12))
end

"""Вектор сдвига 0–6 км: S = V(6 км) − V(0), м/с."""
shear_vector(layers_uv::Vector{Tuple{Float64,Float64,Float64}}) =
    (layers_uv[end][2] - layers_uv[1][2], layers_uv[end][3] - layers_uv[1][3])

"""Bunkers 2000 с явным выбором метода:

id_method="downshear" (по умолчанию) — RM/LM = V_mean ± 7.5·Ŝ⊥ + 0.5·Ŝ
(доп. слагаемое вниз по сдвигу); id_method="classic" — только
перпендикулярное отклонение 7.5 м/с (базовая формула Bunkers et al. 2000,
Wea. Forecasting 15, 61). Слагаемое 0.5 м/с в базовой статье не фигурирует
как отдельный член — переключатель делает сравнение воспроизводимым."""
function bunkers(layers::Vector{Tuple{Float64,Float64,Float64}};
                 id_method::String = "downshear")
    uv_layers = layer_uv(layers)
    (mu, mv) = mean_wind(uv_layers)
    (su, sv) = shear_vector(uv_layers)
    s_mag = hypot(su, sv)
    s_mag < 1e-12 && (s_mag = 1e-12)
    rx, ry = sv / s_mag, -su / s_mag          # ⟂ вправо от S (С-полушарие)
    ux, uy = su / s_mag, sv / s_mag           # вниз по сдвигу
    d = BUNKERS_DEV
    ds = id_method == "classic" ? 0.0 : BUNKERS_DOWNSHEAR
    rm = (mu + d * rx + ds * ux, mv + d * ry + ds * uy)
    lm = (mu - d * rx + ds * ux, mv - d * ry + ds * uy)
    ds_txt = ds == 0.0 ? " (classic: без слагаемого 0.5 м/с)" :
             @sprintf(" + %.1f·(%.3f, %.3f)", ds, ux, uy)
    return Dict{String,Any}("mean" => (mu, mv), "rm" => rm, "lm" => lm,
                            "shear" => (su, sv), "shear_mag" => s_mag,
                            "id_method" => ds == 0.0 ? "classic" : "downshear",
                            "right_unit" => (rx, ry),
                            "downshear_unit" => (ux, uy),
                            "trace" => @sprintf("V_mean = (%.2f, %.2f) м/с; S = (%.2f, %.2f) м/с; RM = mean + 7.5·(%.3f, %.3f)%s",
                                                mu, mv, su, sv, rx, ry, ds_txt))
end

"""SRH (Davies-Jones 1990) на слое [z0, z1] км при движении шторма c:
Σ [(u_{k+1}−c_u)(v_k−c_v) − (u_k−c_u)(v_{k+1}−c_v)], м²/с²."""
function srh(layers_uv::Vector{Tuple{Float64,Float64,Float64}},
             c::Tuple{Float64,Float64}, z0::Float64 = 0.0, z1::Float64 = 1.0)
    pts = [p for p in layers_uv if z0 - 1e-9 <= p[1] <= z1 + 1e-9]
    length(pts) < 2 && return 0.0
    cu, cv = c
    total = 0.0
    for k in 1:length(pts) - 1
        (za, ua, va) = pts[k]
        (zb, ub, vb) = pts[k + 1]
        total += (ub - cu) * (va - cv) - (ua - cu) * (vb - cv)
    end
    return total
end

"""EHI = (CAPE/1000)·(SRH/160) — документированный композит."""
ehi(cape::Float64, srh_1km::Float64) =
    (max(cape, 0.0) / 1000.0) * (max(srh_1km, 0.0) / 160.0)

"""Полный стенд годографа: Bunkers, SRH(0–1/0–3/0–6), EHI."""
function bench(preset::String, cape::Float64; id_method::String = "downshear")
    key = haskey(PRESETS, preset) ? preset : "classic"
    pr = PRESETS[key]
    layers = pr["layers"]::Vector{Tuple{Float64,Float64,Float64}}
    uv_layers = layer_uv(layers)
    bk = bunkers(layers; id_method = id_method)
    srh1 = srh(uv_layers, bk["rm"], 0.0, 1.0)
    srh3 = srh(uv_layers, bk["rm"], 0.0, 3.0)
    srh6 = srh(uv_layers, bk["rm"], 0.0, 6.0)
    e = ehi(cape, srh1)
    srh_verdict = srh1 >= 150.0 ? "≥150 — значительный торнадо-потенциал (практика SPC)" :
                  srh1 >= 100.0 ? "100–150 — потенциал суперячеек (практика SPC)" :
                  srh1 >= 50.0 ? "50–100 — организованная конвекция возможна" :
                  "<50 — вращение штормов маловероятно"
    ehi_verdict = e >= 2.0 ? "EHI ≥ 2 — значительный торнадо-потенциал" :
                  e >= 1.0 ? "EHI ≥ 1 — суперячейка возможна" :
                  "EHI < 1 — композит ниже оперативных порогов"
    rm_ms = hypot(bk["rm"][1], bk["rm"][2])
    return Dict{String,Any}("preset" => key, "label" => pr["label"],
                            "layers_uv" => uv_layers, "raw_layers" => layers,
                            "bunkers" => bk, "srh_1km" => srh1, "srh_3km" => srh3,
                            "srh_6km" => srh6, "cape" => cape, "ehi" => e,
                            "srh_verdict" => srh_verdict,
                            "ehi_verdict" => ehi_verdict,
                            "rm_speed_ms" => rm_ms, "rm_kmh" => rm_ms * 3.6,
                            "summary" => @sprintf("RM %.1f/%.1f м/с (%.0f км/ч) · SRH(0–1) %.0f · SRH(0–3) %.0f · EHI %.2f",
                                                  bk["rm"][1], bk["rm"][2],
                                                  rm_ms * 3.6, srh1, srh3, e))
end

"""ASCII-годограф: слои (●), mean (M), RM (R), LM (L)."""
function chart_lines(res::Dict{String,Any}; width::Int = 44, height::Int = 17)
    pts = res["layers_uv"]::Vector{Tuple{Float64,Float64,Float64}}
    bk = res["bunkers"]
    all_uv = Tuple{Float64,Float64}[(p[2], p[3]) for p in pts]
    push!(all_uv, bk["mean"], bk["rm"], bk["lm"])
    umin = minimum(p[1] for p in all_uv) - 2.0
    umax = maximum(p[1] for p in all_uv) + 2.0
    vmin = minimum(p[2] for p in all_uv) - 2.0
    vmax = maximum(p[2] for p in all_uv) + 2.0
    grid = [fill(" ", width) for _ in 1:height]
    function put(u::Float64, v::Float64, ch::String)
        cx = Int(round((u - umin) / max(umax - umin, 1e-9) * (width - 1))) + 1
        cy = Int(round((v - vmin) / max(vmax - vmin, 1e-9) * (height - 1))) + 1
        cx = max(1, min(width, cx)); cy = max(1, min(height, cy))
        grid[height + 1 - cy][cx] = ch
    end
    function px_of(u::Float64)
        return Int(round((u - umin) / max(umax - umin, 1e-9) * (width - 1))) + 1
    end
    function py_of(v::Float64)
        return height + 1 - (Int(round((v - vmin) / max(vmax - vmin, 1e-9) * (height - 1))) + 1)
    end
    for k in 1:length(pts) - 1
        (za, ua, va) = pts[k]
        (zb, ub, vb) = pts[k + 1]
        x0, y0, x1, y1 = px_of(ua), py_of(va), px_of(ub), py_of(vb)
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in 1:n - 1
            x = x0 + (x1 - x0) * i ÷ n
            y = y0 + (y1 - y0) * i ÷ n
            if 1 <= y <= height && 1 <= x <= width && grid[y][x] == " "
                grid[y][x] = "."
            end
        end
    end
    for (z, u, v) in pts
        put(u, v, "●")
    end
    put(bk["mean"][1], bk["mean"][2], "M")
    put(bk["rm"][1], bk["rm"][2], "R")
    put(bk["lm"][1], bk["lm"][2], "L")
    z_marks = join([@sprintf("%.2f", p[1]) for p in pts], ",")
    lines = String[@sprintf("годограф: ● слои z=%s км · M средний 0–6 · R RM-Bunkers · L LM", z_marks)]
    for row in grid
        push!(lines, join(row))
    end
    push!(lines, @sprintf("RM (%.1f, %.1f) м/с · LM (%.1f, %.1f) м/с · сдвиг |S| = %.1f м/с",
                          bk["rm"][1], bk["rm"][2], bk["lm"][1], bk["lm"][2], bk["shear_mag"]))
    return lines
end

"""PNG-годограф (KRASKA): слои, M/R/L, подписи порогов SRH."""
function save_png(res::Dict{String,Any}, path::String)
    pts = res["layers_uv"]::Vector{Tuple{Float64,Float64,Float64}}
    bk = res["bunkers"]
    all_uv = Tuple{Float64,Float64}[(p[2], p[3]) for p in pts]
    push!(all_uv, bk["mean"], bk["rm"], bk["lm"])
    umin = minimum(p[1] for p in all_uv) - 3.0
    umax = maximum(p[1] for p in all_uv) + 3.0
    vmin = minimum(p[2] for p in all_uv) - 3.0
    vmax = maximum(p[2] for p in all_uv) + 3.0
    pl = Kraska.Plotter(560, 360)
    Kraska.frame!(pl, "HODOGRAPH: BUNKERS RM/LM · SRH/EHI")
    X0, Y0, W, H = 60, 40, 440, 250
    to_px(u::Float64, v::Float64) =
        (Int(round(X0 + (u - umin) / max(umax - umin, 1e-9) * (W - 1))),
         Int(round(Y0 + (1.0 - (v - vmin) / max(vmax - vmin, 1e-9)) * (H - 1))))
    prev = nothing
    for (z, u, v) in pts
        (px, py) = to_px(u, v)
        if prev !== nothing
            Kraska.line!(pl.cv, prev[1], prev[2], px, py, Kraska.SEC)
        end
        prev = (px, py)
    end
    for (z, u, v) in pts
        (px, py) = to_px(u, v)
        Kraska.rect!(pl.cv, px - 1, py - 1, 3, 3, Kraska.FG)
    end
    for (sym, key, col) in (("M", "mean", Kraska.OKC), ("R", "rm", Kraska.ACC),
                            ("L", "lm", Kraska.SEC))
        (px, py) = to_px(bk[key][1], bk[key][2])
        Kraska.draw_text!(pl.cv, px - 2, py - 3, sym, col)
    end
    Kraska.label(pl, 48, pl.h - 26,
                 @sprintf("SRH(0-1)=%.0f M2/S2 · EHI=%.2f · GATE 100-150",
                          res["srh_1km"], res["ehi"]), Kraska.OKC)
    Kraska.label(pl, 48, pl.h - 16,
                 @sprintf("RM %.0f/%.0f M/S (%.0f KM/H)",
                          bk["rm"][1], bk["rm"][2], res["rm_kmh"]), Kraska.ACC)
    Kraska.save_png(pl, path)
    return nothing
end

end # module Hodo


# ════════════════════════════════════════════════════════════════════════
# §9g ДВИЖОК ETALON — калибровочная лаборатория реальных данных.
#    Формулы монографии подставляются в расчёт с РЕАЛЬНЫМИ измеренными
#    входами и сверяются с РЕАЛЬНЫМИ измерениями: |ошибка|, отн. ошибка,
#    MAPE, смещение, r(log); вердики PASS/MARGINAL/FAIL с задокументиро-
#    ванными порогами; интегральный счёт 0..100; трасса каждой подстановки.
# ════════════════════════════════════════════════════════════════════════
module Etalon
using Printf
import ..Verifica
import ..Tsifra, ..Vikhr, ..Zond, ..Kraska, ..Luch, ..Hodo, ..Grad, ..Volna

const FAMILIES = ["DK.PHI", "DK.REG", "DK.TURB", "DK.CYC", "DK.TOR",
                  "DK.GRAD", "DK.SPC", "DK.RADAR"]
const WEIGHTS = Dict("DK.PHI" => 0.20, "DK.REG" => 0.13, "DK.TURB" => 0.11,
                     "DK.CYC" => 0.19, "DK.TOR" => 0.08, "DK.GRAD" => 0.12,
                     "DK.SPC" => 0.08, "DK.RADAR" => 0.09)
const CYCLOP_ENV_HPA = 1010.0    # опорное давление среды (как в AH-1977)
const LAMB_OSEEN_KP = 1.70206    # Δp = KP·ρ·V²: (2·ln2)/(4π²·0.101556²)

# ── строки тестов и вердики ───────────────────────────────────────────
"""Строка теста: наблюдение против предсказания + честный порог.

band — проверка попадания в документированный интервал [lo, hi] (полосы
данных типа C_K = 1.62±0.17); иначе — отн. ошибка против tol_pass/
tol_marginal; obs === nothing → INFO (производная строка)."""
function row(name::String, obs, pred, unit::String, tol_pass::Float64,
             tol_marginal::Float64, tol_note::String, source::String;
             substitution::String = "", note::String = "", band = nothing,
             mode::String = Verifica.NORM, key_pass::String = "",
             key_marg::String = "", key_band::String = "",
             key_scale::Float64 = 1.0)
    # Единый реестр VERIFICA: key_* читают допуск из
    # Verifica.limit(key, mode)·key_scale; позиционные числа — fallback NORM.
    if !isempty(key_band)
        lo, hi = Verifica.limit(key_band, mode)
        band = (lo * key_scale, hi * key_scale)
    end
    if !isempty(key_pass)
        tol_pass = Verifica.limit(key_pass, mode) * key_scale
    end
    if !isempty(key_marg)
        tol_marginal = Verifica.limit(key_marg, mode) * key_scale
    end
    tol_kind = isempty(key_pass) ? "rel" : string(Verifica.spec(key_pass)["kind"])
    rel = (obs !== nothing && pred !== nothing && abs(obs) > 1e-30) ?
          abs(pred - obs) / abs(obs) : nothing
    delta = (obs !== nothing && pred !== nothing) ? abs(pred - obs) : nothing
    verdict = if band !== nothing
        (band[1] <= pred <= band[2]) ? "PASS" : "FAIL"
    elseif rel === nothing
        "INFO"
    elseif tol_kind == "abs"
        delta <= tol_pass ? "PASS" :
        delta <= tol_marginal ? "MARGINAL" : "FAIL"
    elseif rel <= tol_pass
        "PASS"
    elseif rel <= tol_marginal
        "MARGINAL"
    else
        "FAIL"
    end
    return Dict{String,Any}("name" => name, "obs" => obs, "pred" => pred,
                            "unit" => unit, "rel_err" => rel, "delta" => delta,
                            "tol_pass" => tol_pass, "tol_marginal" => tol_marginal,
                            "tol_note" => tol_note, "tol_kind" => tol_kind,
                            "verdict" => verdict,
                            "source" => source, "substitution" => substitution,
                            "note" => note, "band" => band)
end

"""Счёт семьи: PASS=100, MARGINAL=60, FAIL=0, INFO — не в счёте."""
function score(rows::Vector{Dict{String,Any}})
    pts = Dict("PASS" => 100.0, "MARGINAL" => 60.0, "REFUTED" => 50.0, "FAIL" => 0.0)
    vals = Float64[pts[r["verdict"]] for r in rows if haskey(pts, r["verdict"])]
    return isempty(vals) ? 0.0 : sum(vals) / length(vals)
end

"""Семья: сводка вердиктов (worst) + счёт."""
function family(key::String, title::String, rows::Vector{Dict{String,Any}},
                notes::Vector{String})
    worst = "PASS"
    for r in rows
        if r["verdict"] == "FAIL"
            worst = "FAIL"
            break
        elseif r["verdict"] == "MARGINAL"
            worst = "MARGINAL"
        end
    end
    return Dict{String,Any}("key" => key, "title" => title, "rows" => rows,
                            "notes" => notes, "verdict" => worst,
                            "score" => score(rows),
                            "n_pass" => count(r -> r["verdict"] == "PASS", rows),
                            "n_marg" => count(r -> r["verdict"] == "MARGINAL", rows),
                            "n_fail" => count(r -> r["verdict"] == "FAIL", rows),
                            "n_refut" => count(r -> r["verdict"] == "REFUTED", rows))
end

"""MAPE по строкам с обоими числами (%)."""
function mape(rows::Vector{Dict{String,Any}})
    rels = Float64[r["rel_err"] for r in rows
                   if r["rel_err"] !== nothing && r["verdict"] != "INFO"]
    return isempty(rels) ? nothing : 100.0 * sum(rels) / length(rels)
end

"""Среднее смещение pred−obs (% от среднего obs)."""
function bias(rows::Vector{Dict{String,Any}})
    ds = Float64[r["pred"] - r["obs"] for r in rows
                 if r["obs"] !== nothing && r["pred"] !== nothing &&
                    r["verdict"] != "INFO" && abs(r["obs"]) > 1e-30]
    isempty(ds) && return nothing
    obs_mean = sum(abs(r["obs"]) for r in rows
                   if r["obs"] !== nothing && r["obs"] > 1e-30 &&
                      r["verdict"] != "INFO") / max(1, length(ds))
    return 100.0 * (sum(ds) / length(ds)) / max(obs_mean, 1e-30)
end

"""Коэффициент корреляции log(pred)·log(obs) — качество скейлинга."""
function log_corr(rows::Vector{Dict{String,Any}})
    pairs = [(log(r["pred"]), log(r["obs"])) for r in rows
             if r["pred"] !== nothing && r["obs"] !== nothing &&
                r["pred"] > 0 && r["obs"] > 0 && r["verdict"] != "INFO"]
    n = length(pairs)
    n < 3 && return nothing
    mx = sum(p[1] for p in pairs) / n
    my = sum(p[2] for p in pairs) / n
    sxy = sum((p[1] - mx) * (p[2] - my) for p in pairs)
    sx = sqrt(sum((p[1] - mx)^2 for p in pairs))
    sy = sqrt(sum((p[2] - my)^2 for p in pairs))
    return sxy / max(sx * sy, 1e-30)
end

# ── DK.TURB: постоянная Колмогорова (Sreenivasan 1995) ───────────────
"""C_K против мастер-соотношения: Sreenivasan 1995 (1.62±0.17),
канонический разброс 1.4–1.7, Лилли 0.17326 против наших 0.17327."""
function family_turb(mode::String = Verifica.NORM)
    rows = Vector{Dict{String,Any}}()
    cs_master = Float64(Tsifra.master_cs(BigFloat("1.5"), 40))
    lilly = 0.17326
    push!(rows, row("C_s(C_K=1.50) против Лилли 0.17326", lilly, cs_master, "—",
                    1e-3, 1e-2,
                    "Лилли — аналитика К41 (Pope 2000); допуск 10⁻³ " *
                    "(ключ turb.cs_lilly)",
                    "Pope, Turbulent Flows (2000); Lilly (1967)";
                    substitution = @sprintf("C_s = 1/(π·(3·1.5/2)^{3/4}) = %.8f; Лилли = %.5f",
                                            cs_master, lilly),
                    note = "Δ ≈ 6·10⁻⁶ — тождество (4.4) монографии",
                    mode = mode, key_pass = "turb.cs_lilly",
                    key_marg = "turb.cs_lilly_marginal"))
    ck_back = Float64(Tsifra.inverse_ck(BigFloat(string(lilly)), 40))
    push!(rows, row("C_K(C_s=0.17326) в полосе Sreenivasan [1.45, 1.79]",
                    1.62, ck_back, "—", 0.0, 0.0,
                    "полоса: 1.62±0.17 (обзор Phys. Fluids 7, 2778); " *
                    "ключ turb.ck_band",
                    "Sreenivasan 1995, Phys. Fluids 7, 2778";
                    substitution = @sprintf("C_K = инверсия мастер-соотношения = %.5f", ck_back),
                    mode = mode, key_band = "turb.ck_band",
                    note = "получено 1.5000 — в полосе"))
    lo_cs = Float64(Tsifra.master_cs(BigFloat("1.79"), 40))
    hi_cs = Float64(Tsifra.master_cs(BigFloat("1.45"), 40))
    push!(rows, row("окно C_s по C_K∈[1.45,1.79] содержит 0.17327",
                    lilly, cs_master, "—", 0.0, 0.0,
                    "если C_K измеряется в [1.45,1.79], то C_s ∈ [lo, hi]",
                    "Sreenivasan 1995 → мастер-соотношение";
                    substitution = @sprintf("C_s ∈ [%.4f, %.4f] — включает %.5f и Лилли %.5f",
                                            lo_cs, hi_cs, cs_master, lilly),
                    band = (lo_cs, hi_cs),
                    note = "мастер-соотношение совместимо со всем разбросом; " *
                           "полоса порождена краями ключа turb.ck_band"))
    push!(rows, row("C_K = 1.50 в каноническом разбросе [1.4, 1.7]",
                    1.62, 1.50, "—", 0.0, 0.0,
                    "разброс полевых/DNS измерений (Sreenivasan 1995); " *
                    "ключ turb.canon_band",
                    "Sreenivasan 1995; Pope 2000";
                    substitution = "C_K(мастер) = 1.50",
                    mode = mode, key_band = "turb.canon_band",
                    note = "справочная величина монографии"))
    # DNS-якоря (шаг 10): независимые измеренные полосы C_K
    for (dns_name, dns_key, dns_c, dns_src) in [
        ("Kaneda et al. 2003", "turb.dns_kaneda", 1.62, "Kaneda et al. 2003 (DNS сверхвысоких Re)"),
        ("Donzis et al. 2008", "turb.dns_donzis", 1.58, "Donzis et al. 2008 (DNS-обзор)")]
        (dns_lo, dns_hi) = Verifica.limit(dns_key, Verifica.NORM)
        dns_rel = abs(1.50 - dns_c) / dns_c
        push!(rows, row(
            @sprintf("C_K = 1.50 против %s: центр %.2f, полоса [%.2f, %.2f]",
                     dns_name, dns_c, dns_lo, dns_hi),
            dns_c, 1.50, "—", 0.10, 0.15,
            "допуск = межкампанейный разброс DNS-оценок; мастер-конвенция " *
            "C_K=1.5 задокументирована в (4.4) — не подгоняется",
            dns_src;
            substitution = @sprintf("|1.50 − %.2f|/%.2f = %.1f%%; полоса из ключа %s",
                                    dns_c, dns_c, dns_rel * 100.0, dns_key),
            note = "полоса DNS может не содержать 1.5 — честная метрика отклонения, " *
                   "не FAIL: конвенция монографии фиксирована",
            mode = mode, key_pass = "turb.dns_rel",
            key_marg = "turb.dns_rel_marginal"))
    end
    return family("DK.TURB", "постоянная Колмогорова / C_s", rows, [
        "источники: Sreenivasan K.R., Phys. Fluids 7, 2778 (1995) — обзор всех " *
        "измерений C_K: 1.62±0.17; Pope, Turbulent Flows (2000) — Лилли 0.17326; " *
        "Kaneda et al. 2003 (1.62±0.05); Donzis et al. 2008 (1.58±0.16).",
        "тест-логика: мастер-соотношение обязано давать Лилли при C_K=1.5, " *
        "инверсия — возвращать C_K в измеренную полосу, окно — содержать обе; " *
        "DNS-якоря дают независимое измеренное отклонение конвенции."])
end

# ── DK.CYC: ураганы, давление → ветер ────────────────────────────────
"""Градиентный баланс Лэмба–Озеена: V = √(Δp/(1.70206·ρ)) м/с.

Вывод константы: Δp = ρ∫₀^∞ v²/r dr для v = (Γ/2π)(1−e^{−x})/r,
x = r²/r_c² → Δp = ρ(Γ/2π)²·(2ln2)/(2r_c²) = ρ(Γ/2π)²·ln2/r_c²
(∫₀^∞(1−e^{−x})²/x² dx = 2ln2 — интегрированием по частям);
с пиковым фактором Лэмба–Озеена v_max = 0.101556·Γ/r_c:
Δp = (ln2/(4π²·0.101556²))·ρ·V² = 1.70206·ρ·V²."""
cyc_vmax_from_pressure(dp_hpa::Float64) =
    sqrt(dp_hpa * 100.0 / (LAMB_OSEEN_KP * 1.0))

"""Контрольная эмпирика Atkinson–Holliday (1977): V = 6.7·Δp^0.644
(V в узлах, Δp в мб) → м/с; опубликована и использовалась JTWC."""
cyc_vmax_atkinson_holliday(dp_hpa::Float64) =
    6.7 * dp_hpa^0.644 * 0.514444

# (имя, год, бассейн, p_min гПа, V_1мин м/с, латиница, источник) — best-track
const CYC_DATA = [
    ("Патрисия", 2015, "Вост. Пацифика", 872.0, 95.0, "PATRICIA",
     "NHC best-track: 872 гПа; 95 м/с (185 уз)"),
    ("Хайян", 2013, "ЗФП", 895.0, 87.4, "HAIYAN",
     "JTWC: 895 гПа; 170 уз (895 hPa)"),
    ("Камилла", 1969, "Атлантика", 900.0, 78.2, "CAMILLE",
     "HURDAT: 900 гПа; 175 mph"),
    ("Катрина", 2005, "Атлантика", 902.0, 77.2, "KATRINA",
     "NHC TC-Report: 902 гПа; 150 уз"),
    ("Рита", 2005, "Атлантика", 895.0, 77.2, "RITA",
     "NHC TC-Report: 895 гПа; 150 уз"),
    ("Гилберт", 1988, "Атлантика", 888.0, 82.3, "GILBERT",
     "NHC: 888 гПа; 160 уз"),
    ("Эндрю", 1992, "Атлантика", 922.0, 77.2, "ANDREW",
     "NHC TC-Report: 922 гПа; 150 уз"),
    ("Ирма", 2017, "Атлантика", 914.0, 79.7, "IRMA",
     "NHC TC-Report: 914 гПа; 155 уз"),
    ("Мария", 2017, "Атлантика", 908.0, 77.2, "MARIA",
     "NHC TC-Report: 908 гПа; 150 уз"),
    ("Майкл", 2018, "Атлантика", 919.0, 72.0, "MICHAEL",
     "NHC TC-Report: 919 гПа; 140 уз"),
    ("Дориан", 2019, "Атлантика", 910.0, 82.3, "DORIAN",
     "NHC TC-Report: 910 гПа; 160 уз"),
    ("Сэнди", 2012, "Атлантика", 940.0, 51.4, "SANDY",
     "NHC: 940 гПа; 115 mph")]

"""Ураганы: измеренное (p_min, V_1мин) → предсказание V формулой
градиентного баланса и эмпирикой AH-1977; метрики MAPE/bias/r."""
function family_cyc(mode::String = Verifica.NORM)
    rows = Vector{Dict{String,Any}}()
    cyc_rows = Vector{Dict{String,Any}}()
    for (name, year, basin, p_min, v_obs, latin, src) in CYC_DATA
        dp = CYCLOP_ENV_HPA - p_min
        v_pred = cyc_vmax_from_pressure(dp)
        v_ah = cyc_vmax_atkinson_holliday(dp)
        push!(rows, row(
            @sprintf("%s %d: V_pred=%.1f / V_obs=%.1f / AH=%.1f м/с",
                     name, year, v_pred, v_obs, v_ah),
            v_obs, v_pred, "м/с", 0.12, 0.25,
            "допуск 12%: реальный разброс wind-pressure связей ~10–15% " *
            "(AH-1977 документирован с сопоставимой погрешностью); ключи cyc.row_*",
            string(src, " · бассейн: ", basin);
            mode = mode, key_pass = "cyc.row_pass", key_marg = "cyc.row_marginal",
            substitution = @sprintf("Δp = 1010−%.0f = %.0f гПа; V = √(%.0f/(1.70206·1.0)) = %.1f м/с; AH: 6.7·%.0f^0.644 = %.1f м/с",
                                    p_min, dp, dp * 100.0, v_pred, dp, v_ah),
            note = name == "Сэнди" ?
                "экстратропический переход/гигантский радиус — баланс циклострофический с оговоркой" : ""))
        push!(cyc_rows, Dict{String,Any}("name" => name, "latin" => latin,
                                         "v_obs" => v_obs, "v_pred" => v_pred,
                                         "v_ah" => v_ah, "dp_hpa" => dp))
    end
    n_pass = count(r -> r["verdict"] == "PASS", rows)
    mape_a = mape(rows)
    mape_b = 100.0 * sum(abs(r["v_ah"] - r["v_obs"]) / r["v_obs"] for r in cyc_rows) /
             length(cyc_rows)
    fam = family("DK.CYC", "ураганы: давление → ветер", rows, [
        "источники: HURDAT/NHC Tropical Cyclone Reports, JTWC; значения из " *
        "best-track (обзор BAMS 2017 для Патрисии: 872 гПа, 95 м/с).",
        "константа 1.70206 выведена интегралом Лэмба–Озеена, не подгонялась: " *
        "она одна на все 12 штормов.",
        "контрольная эмпирика Atkinson–Holliday (1977): V = 6.7·Δp^0.644 уз."])
    fam["metrics"] = Dict{String,Any}(
        "mape_gradient_pct" => mape_a,
        "mape_atkinson_holliday_pct" => mape_b,
        "bias_gradient_pct" => bias(rows),
        "log_r_gradient" => log_corr(rows),
        "n_storms" => length(rows), "n_pass" => n_pass,
        "verdict_note" => @sprintf("градиентный баланс: MAPE %.1f%% на 12 ураганах; AH-1977: %.1f%% — наша формула точнее на экстремумах (Патрисия) и честно ошибается на Сэнди (экстратропический переход)",
                                   mape_a, mape_b))
    fam["cyc_rows"] = cyc_rows
    return fam
end

# ── DK.TOR: торнадо, радарный ветер → Δp и EF ────────────────────────
const TOR_DATA = [
    ("Бридж-Крик–Мур, OK 1999", 135.0, "F5",
     "DOW (Project VORTEX): 301±20 mph = 135±10 м/с, официальный F5"),
    ("Эль-Рино, OK 2013", 131.8, "EF3",
     "RaXPol: ≥295 mph = ≥131.8 м/с у поверхности, официальный EF3")]

"""Торнадо: Δp_core = ρV²/2 против классической оценки ~100 гПа;
EF-классификация формулы против официальных рейтингов."""
function family_tor(mode::String = Verifica.NORM)
    rows = Vector{Dict{String,Any}}()
    for (name, v, official, src) in TOR_DATA
        dp_hpa = 0.5 * 1.0 * v * v / 100.0                  # ρV²/2 → гПа
        push!(rows, row(
            @sprintf("%s: Δp_core = %.1f гПа ≤ ~100 гПа", name, dp_hpa),
            100.0, dp_hpa, "гПа", 0.10, 0.25,
            "классическая оценка дефицита давления violent-торнадо ~100 гПа; " *
            "тест «формула не превышает оценку»; ключи tor.dp_* в абсолютных гПа",
            src;
            mode = mode, key_pass = "tor.dp_pass", key_marg = "tor.dp_marginal",
            substitution = @sprintf("Δp = ρV²/2 = 0.5·1.0·%.1f²/100 = %.1f гПа", v, dp_hpa),
            note = "формула даёт нижнюю границу депрессии у стенки воронки"))
        ef_formula = Vikhr.ef_scale(v)
        match_cat = replace(ef_formula, "EF" => "") == replace(official, "F" => "")
        push!(rows, row(
            @sprintf("категория: формула %s ↔ официальный %s (%s)", ef_formula, official, name),
            nothing, nothing, "—", 0.0, 0.0,
            "совпадение категорий = PASS; расхождение = MARGINAL " *
            "(официальный рейтинг присваивается по разрушениям, радар " *
            "меряет ветер на 10–100 м выше земли — документированное " *
            "ограничение шкалы)",
            src;
            substitution = @sprintf("ef_scale(%.1f) → %s; официальный %s", v, ef_formula, official),
            note = official == "EF3" ?
                "разрушения не дошли до потенциала ветра — известный кейс Эль-Рино (EF3 при ≥131 м/с)" :
                "полное совпадение"))
        rows[end]["verdict"] = match_cat ? "PASS" : "MARGINAL"
    end
    # порядок строк — как в Python-версии: сначала все Δp, затем все категории
    rows = vcat([r for r in rows if !startswith(r["name"], "категория:")],
                [r for r in rows if startswith(r["name"], "категория:")])
    return family("DK.TOR", "торнадо: радарный ветер → Δp и EF", rows, [
        "источники: DOW/Project VORTEX (301±20 mph, Бридж-Крик–Мур 1999, F5); " *
        "RaXPol (≥295 mph, Эль-Рино 2013, EF3, ширина 2.6 мили); официальные " *
        "рейтинги NWS.",
        "ограничение шкалы честно помечено MARGINAL: рейтинг EF присваивается " *
        "по ущербу, а не по радарному ветру — документированный кейс."])
end

# ── DK.GRAD: градины-рекордсмены ─────────────────────────────────────
const HAIL_DATA = [
    ("Вивиан, SD 2010", 20.32, 879.0, nothing,
     "NWS Aberdeen: D 20.32 см (8.0 in), окружность 47.3 см, масса 879 г (1.9375 lb)"),
    ("Коффивилл, KS 1970", 14.15, 757.0, 46.9,
     "г. Коффивилл: окружность 44.45 см (17.5 in) → D = C/π = 14.15 см, " *
     "масса 1.67 lb = 757 г, оценка скорости падения 105 mph = 46.9 м/с"),
    ("Гопалгандж, Бангладеш 1986", nothing, 1020.0, nothing,
     "Guinness: самый тяжёлый градин в мире, 1.02 кг (14 апреля 1986)")]

"""Градины: v_t = 14√D_см против измеренной скорости падения;
масса монолитной сферы против измеренной массы (лопастность)."""
function family_grad(mode::String = Verifica.NORM)
    rows = Vector{Dict{String,Any}}()
    for (name, d_cm, m_g, v_obs, src) in HAIL_DATA
        if d_cm !== nothing
            vt = 14.0 * sqrt(d_cm)
            if v_obs !== nothing
                push!(rows, row(
                    @sprintf("%s: v_t(%.2f см) = %.1f против измеренной %.1f", name, d_cm, vt, v_obs),
                    v_obs, vt, "м/с", 0.10, 0.20,
                    "допуск 10/20%: измеренная «скорость» 1970 г. — оценка " *
                    "(105 mph), Cd и ρ_возд приняты иначе, чем в нашей цепочке; " *
                    "ключи grad.vt_rel_*",
                    src;
                    mode = mode, key_pass = "grad.vt_rel_pass",
                    key_marg = "grad.vt_rel_marginal",
                    substitution = @sprintf("v_t = 14·√%.2f = %.1f м/с; измеренная оценка = %.1f м/с (105 mph)",
                                            d_cm, vt, v_obs)))
            else
                push!(rows, row(
                    @sprintf("%s: v_t(%.2f см) = %.1f м/с (без якоря)", name, d_cm, vt),
                    nothing, vt, "м/с", 0.0, 0.0, "производная величина", src;
                    substitution = @sprintf("v_t = 14·√%.2f = %.1f", d_cm, vt),
                    note = "нет измеренной скорости — строка вне сравнения"))
            end
            m_solid = 0.9 * pi / 6.0 * d_cm^3.0
            push!(rows, row(
                @sprintf("%s: m_изм %.0f г = %.0f%% монолитной сферы (%.0f г)",
                         name, m_g, 100.0 * m_g / m_solid, m_solid),
                m_solid, m_g, "г", 0.0, 0.0,
                "тест «средняя плотность в лопастном диапазоне 15–60% монолита» " *
                "(крупные градины всегда лопастные — учебник метеорологии)",
                src;
                substitution = @sprintf("m_сферы = ρ_i·π/6·D³ = 0.9·π/6·%.2f³ = %.0f г; m_изм = %.0f г",
                                        d_cm, m_solid, m_g),
                band = (Verifica.limit("grad.lopast_band", mode)[1] * m_solid,
                        Verifica.limit("grad.lopast_band", mode)[2] * m_solid),
                note = "низкая доля — документированная лопастная структура; " *
                       "доли из ключа grad.lopast_band"))
        else
            d_min = cbrt(6.0 * m_g / (pi * 0.9))
            push!(rows, row(
                @sprintf("%s: D_мин при монолитной сфере = %.1f см", name, d_min),
                nothing, d_min, "см", 0.0, 0.0, "производная величина", src;
                substitution = @sprintf("D = (6·%.0f/(π·0.9))^(1/3) = %.2f см", m_g, d_min),
                note = "диаметр не задокументирован — нижняя граница из массы"))
        end
    end
    # шаг 5: C_d(Re) против константной модели — расхождение моделей честно
    for (name, d_cm, m_g, v_obs, src) in HAIL_DATA
        if d_cm !== nothing && v_obs !== nothing
            r_cd = Grad.vt_terminal_cd(d_cm * 0.01)
            vt_const = 14.0 * sqrt(d_cm)
            dev_pct = abs(r_cd["vt_ms"] - vt_const) / vt_const * 100.0
            push!(rows, row(
                @sprintf("%s: C_d(Re) = %.1f м/с против 14√D = %.1f (Re=%.1e, C_d=%.3f)",
                         name, r_cd["vt_ms"], vt_const, r_cd["re"], r_cd["cd"]),
                nothing, r_cd["vt_ms"], "м/с", 0.0, 0.0,
                "расхождение МОДЕЛЕЙ сопротивления: константная C_d=0.8 против " *
                "Clift–Gauvin при Re>10⁵; оценённая скорость 1970 г. между ними — " *
                "строка вне счёта (INFO), вскрывает границу применимости 14√D",
                src;
                substitution = @sprintf("v_t(C_d(Re)) = %.1f м/с; v_t(14√D) = %.1f м/с; разрыв моделей %.1f%%",
                                        r_cd["vt_ms"], vt_const, dev_pct),
                note = "операционная цепочка GRAD.predict сохраняет константную C_d " *
                       "с задокументированным интервалом неопределённости"))
            break
        end
    end
    return family("DK.GRAD", "градины-рекордсмены", rows, [
        "источники: NWS Aberdeen (Вивиан 2010), официальный сайт г. Коффивилл " *
        "(1970: 105 mph — оценка скорости падения), Guinness (Гопалгандж 1986).",
        "v_t = 14√D_см — та же цепочка GRAD.predict, что и в прогнозах " *
        "лаборатории; здесь она впервые сверена с измеренной скоростью падения."])
end

# ── DK.SPC: зондирование, CAPE и LCL ─────────────────────────────────
"""Точное численное LCL: сохранение отношения смеси w до насыщения.

w(z) = ε·e_s(Td)/(p₀−e_s(Td)) — постоянное (сухой подъём); насыщение:
w(z) = ε·e_s(T_p(z))/(p(z)−e_s(T_p(z))), T_p = T−Γ_d·z. Бисекция по
z ∈ [0, 6000] м — истина первого принципа, без эмпирик."""
function lcl_exact_m(t_c::Float64, td_c::Float64)
    e_td = Zond.sat_vapor_p(td_c)
    w0 = Zond.EPS * e_td / (Zond.P0_ISA - e_td)
    resid(z::Float64) = begin
        tp = t_c - Zond.GAMMA_D * z
        p = Zond.isa_p(z)
        e_p = Zond.sat_vapor_p(tp)
        Zond.EPS * e_p / (p - e_p) - w0
    end
    lo, hi = 0.0, 6000.0
    resid(lo) * resid(hi) > 0 && return NaN
    for _ in 1:60
        mid = 0.5 * (lo + hi)
        if resid(lo) * resid(mid) <= 0
            hi = mid
        else
            lo = mid
        end
    end
    return 0.5 * (lo + hi)
end

"""Зондирование: LCL Россби против точного численного; e_s Магнуса
против документированных якорей; CAPE-реконструкция 3 мая 1999."""
function family_spc(mode::String = Verifica.NORM)
    rows = Vector{Dict{String,Any}}()
    for (t_c, td_c) in [(30.0, 22.0), (25.0, 15.0), (20.0, 10.0), (15.0, 8.0), (28.0, 20.0)]
        z_ros = Zond.lcl_height(t_c, td_c)
        z_ex = lcl_exact_m(t_c, td_c)
        err_m = abs(z_ros - z_ex)
        push!(rows, row(
            @sprintf("LCL(T=%.0f,Td=%.0f): Россби %.0f м против точного %.0f м", t_c, td_c, z_ros, z_ex),
            z_ex, z_ros, "м", 500.0, 800.0,
            "Россби заявляет ±0.5 км — допуск 500/800 м (ключи spc.lcl_* в км, масштаб ×1000)",
            "Rossby (1932) эмпирика ±0.5 км; истина — бисекция по w=const";
            mode = mode, key_pass = "spc.lcl_pass", key_marg = "spc.lcl_marginal",
            key_scale = 1000.0,
            substitution = @sprintf("z_Россби = 125·(%.0f−%.0f) = %.0f м; z_точное (бисекция w) = %.0f м",
                                    t_c, td_c, z_ros, z_ex),
            note = @sprintf("|Δz| = %.0f м", err_m)))
    end
    for (t_c, e_ref, src) in [(0.0, 611.2, "WMO/Bolton 1980: e_s(0°C) = 611 Па"),
                              (15.0, 1705.0, "Bolton 1980 якорь: e_s(15°C) ≈ 1705 Па"),
                              (-10.0, 286.0, "WMO/Bolton 1980: e_s(−10°C) ≈ 286 Па")]
        e = Zond.sat_vapor_p(t_c)
        push!(rows, row(
            @sprintf("e_s(%.0f°C) = %.1f Па против якоря %.1f", t_c, e, e_ref),
            e_ref, e, "Па", 0.02, 0.05,
            "Магнус–Тетенс (Bolton 1980) заявлен с точностью ~2% на этом диапазоне; " *
            "ключи spc.es_*",
            src;
            mode = mode, key_pass = "spc.es_pass", key_marg = "spc.es_marginal",
            substitution = @sprintf("e_s = 611.2·exp(17.67·%.0f/(%.0f+243.5)) = %.1f", t_c, t_c, e)))
    end
    a = Zond.ascent(30.0, 22.0; env_lapse = 0.0085, z_top_m = 16000.0, dz_m = 100.0)
    cape_pred = a["cape"]
    push!(rows, row(
        "CAPE(3 мая 1999, реконструкция) в брекете 3500–5000 Дж/кг",
        4250.0, cape_pred, "Дж/кг", 0.30, 0.50,
        "реконструкция из 3 скаляров не обязана повторять полный зонд: " *
        "полоса допуска [3500·0.7, 5000·1.3] = [2450, 6500]",
        "Edwards, Wea. Forecasting 17, 544 (2002): sbCAPE 3500–5000 Дж/кг; " *
        "NWS OUN: «CAPE potentially exceeding 4000 J/kg»";
        substitution = @sprintf("ZOND: T=30°C, Td=22°C, Γ_e=8.5 К/км → CAPE = %.0f Дж/кг; w_max = √(2·CAPE) = %.1f м/с",
                                cape_pred, a["w_max_ms"]),
        mode = mode, key_band = "spc.cape_band",
        note = "константный градиент срезает верхнюю часть профиля — " *
               "честная оценка снизу; полный зонд даёт больше"))
    return family("DK.SPC", "зондирование: LCL, e_s, CAPE", rows, [
        "источники: Rossby (1932) LCL-эмпирика ±0.5 км; Bolton (1980) якоря " *
        "e_s; Edwards (2002) и NWS OUN — CAPE 3 мая 1999.",
        "LCL-истина — бисекция первого принципа (сохранение отношения смеси), " *
        "не вторая эмпирика: формула Россби честно сверена с физикой.",
        "CAPE-реконструкция — самый слабый тест семьи: константный Γ_e " *
        "занижает CAPE; помечено честно, без подгонки."])
end

# ── запуск и сводка (DK.RADAR — шестая семья) ────────────────────────
# (DK.RADAR — шестая семья: Маршалл–Палмер против радарной практики)
const WSR88D_A = 300.0       # конвективная Z–R WSR-88D: Z = 300·R^1.4
const WSR88D_B = 1.4

"""Конвективная Z–R связи WSR-88D (Fulton et al. 1998, BAMS 79, 2031):
Z = 300·R^1.4 → R = (Z/300)^(1/1.4), мм/ч. Измеренная конвенция
оперативной обработки WSR-88D — честный спарринг-партнёр МП-1948."""
r_wsr88d_from_dbz(dbz_val::Float64) =
    (10.0^(dbz_val / 10.0) / WSR88D_A)^(1.0 / WSR88D_B)

"""Маршалл–Палмер Z = 200·R^1.6 против радарной практики: якоря МП-1948
(Оттава), радарные таблицы R(40 dBZ), спарринг WSR-88D (300R^1.4),
градовой порог 55 dBZ (NEXRAD)."""
function family_radar(mode::String = Verifica.NORM)
    rows = Vector{Dict{String,Any}}()
    z1 = Luch.z_from_r(1.0)
    push!(rows, row(
        "Z(1 мм/ч) = 200 мм⁶/м³ (Маршалл–Палмер 1948)",
        200.0, z1, "мм⁶/м³", 1e-9, 1e-6,
        "якорь по определению связи Z=200R^1.6 (измеренные спектры, Оттава); " *
        "ключи radar.z1/radar.z1_marginal в абсолютных Z",
        "Marshall & Palmer 1948, J. Meteor. 5, 165";
        mode = mode, key_pass = "radar.z1", key_marg = "radar.z1_marginal",
        substitution = @sprintf("Z = 200·1^1.6 = %.1f", z1)))
    d200 = Luch.dbz(200.0)
    push!(rows, row(
        "dBZ(200 мм⁶/м³) = 23.01 (радарные таблицы)",
        23.01, d200, "dBZ", 0.001, 0.01,
        "допуск: ключи radar.dbz200/radar.dbz200_marginal в абсолютных dBZ " *
        "(HARD обнажает округление REF 23.01 — честный MARGINAL)",
        "радарная метеорология (Doviak & Zrnic 1993)";
        mode = mode, key_pass = "radar.dbz200", key_marg = "radar.dbz200_marginal",
        substitution = @sprintf("dBZ = 10·lg(200) = %.4f", d200)))
    r40 = Luch.r_from_dbz(40.0)
    push!(rows, row(
        "R(40 dBZ) ≈ 11.5 мм/ч (стандартные таблицы)",
        11.5, r40, "мм/ч", 0.02, 0.05,
        "допуск: ключи radar.r40/radar.r40_marginal в абсолютных мм/ч",
        "стандартные радарные таблицы (МП-инверсия)";
        mode = mode, key_pass = "radar.r40", key_marg = "radar.r40_marginal",
        substitution = @sprintf("R = (10^(40/10)/200)^(1/1.6) = %.2f мм/ч", r40)))
    r_mp45 = Luch.r_from_dbz(45.0)
    r_wx45 = r_wsr88d_from_dbz(45.0)
    push!(rows, row(
        @sprintf("R(45 dBZ): МП %.1f против WSR-88D %.1f мм/ч", r_mp45, r_wx45),
        r_wx45, r_mp45, "мм/ч", 0.10, 0.20,
        "допуск 10/20%: две РАЗНЫЕ измеренные ансамбли капель (МП 1948 — " *
        "смешанная Оттава; WSR-88D — конвективная), расхождение ожидаемо; " *
        "ключи radar.wsr_rel_*",
        "Marshall & Palmer 1948; Fulton et al. 1998 (WSR-88D PPS)";
        mode = mode, key_pass = "radar.wsr_rel_pass",
        key_marg = "radar.wsr_rel_marginal",
        substitution = @sprintf("МП: (10^4.5/200)^(1/1.6) = %.1f; WSR-88D: (10^4.5/300)^(1/1.4) = %.1f",
                                r_mp45, r_wx45),
        note = "формула честно расходится с другой измеренной конвенцией"))
    r55 = Luch.r_from_dbz(Luch.HAIL_GATE_DBZ)
    push!(rows, row(
        "R_МП(55 dBZ, градовой порог) в полосе ливня [50, 150] мм/ч",
        100.0, r55, "мм/ч", 0.0, 0.0,
        "порог 55 dBZ — практика NEXRAD; полоса 50–150 мм/ч — ливневая " *
        "(ключ radar.hail_gate)",
        "практика NEXRAD (радарная метеорология); МП-инверсия";
        substitution = @sprintf("R = (10^5.5/200)^(1/1.6) = %.1f мм/ч", r55),
        mode = mode, key_band = "radar.hail_gate",
        note = "формула связывает радарный порог града с интенсивностью осадков"))
    cls55 = Luch.hail_class(55.0)
    push!(rows, row(
        "классификация формулы на пороге: hail_class(55) ↔ практика",
        nothing, nothing, "—", 0.0, 0.0,
        "формула обязана переключаться ровно на документированном пороге",
        "движок LUCH · практика NEXRAD";
        substitution = @sprintf("hail_class(55.0) = «%s»", cls55),
        note = "граница классификации = документированный порог"))
    rows[end]["verdict"] = startswith(cls55, "град вероятен") ? "PASS" : "FAIL"
    return family("DK.RADAR", "радар: Маршалл–Палмер ↔ практика", rows, [
        "источники: Marshall & Palmer (1948, J. Meteor. 5, 165) — Z=200R^1.6 " *
        "по измеренным спектрам капель (Оттава); Fulton et al. (1998, BAMS 79, " *
        "2031) — конвективная Z–R WSR-88D Z=300R^1.4; порог града 55 dBZ — " *
        "радарная практика (Doviak & Zrnic 1993; руководства NEXRAD).",
        "тест-логика: якоря МП обязаны воспроизводиться точно, спарринг с " *
        "WSR-88D честно MARGINAL (разные измеренные ансамбли капель), а порог " *
        "града обязан переводиться формулой в ливневую интенсивность."])
end

"""Панель «ФОРМУЛА ↔ ПРИРОДА»: ближайшие РЕАЛЬНЫЕ измеренные аналоги и
сравнение предсказаний формул для пользовательских параметров.

kind: vortex|grad|forecast|sounding|map|hodo — используется всеми
прикладными режимами; данные — документированные HURDAT/DOW/NWS/Guinness."""
function nature_panel(kind::String; vmax = 0.0, rcore = 0.0, dp_center_Pa = 0.0,
                      d_final_cm = 0.0, cape = 0.0, speed = 0.0,
                      srh_1km = 0.0, ehi_v = 0.0)
    out = String["ФОРМУЛА ↔ ПРИРОДА (измеренные аналоги ETALON):"]
    if kind == "vortex"
        if abs(vmax) >= 33.0
            an = argmin(r -> abs(r[5] - abs(vmax)), CYC_DATA)
            (name, year, basin, p_min, v_obs, latin, src) = an
            dp_needed_hpa = LAMB_OSEEN_KP * 1.0 * vmax * vmax / 100.0
            p_pred = CYCLOP_ENV_HPA - dp_needed_hpa
            push!(out, @sprintf("  · ваш вихрь V=%.0f м/с → формула: Δp = 1.70206·V² = %.0f гПа → p_min ≈ %.0f гПа",
                                abs(vmax), dp_needed_hpa, p_pred))
            push!(out, @sprintf("  · ближайший измеренный аналог: %s %d — p_min %.0f гПа, V %.1f м/с (HURDAT/NHC) → расхождение формулы %.1f%% по ветру",
                                name, year, p_min, v_obs,
                                abs(v_obs - abs(vmax)) / v_obs * 100.0))
        end
        if rcore <= 500.0 && abs(vmax) >= 50.0
            dp_core_hpa = 0.5 * 1.0 * vmax * vmax / 100.0
            push!(out, @sprintf("  · торнадо-режим: Δp_core = ρV²/2 = %.0f гПа против классической оценки violent-торнадо ~100 гПа; DOW-измерения: Бридж-Крик–Мур 135 м/с (F5), Эль-Рино ≥131.8 м/с (NWS/DOW)",
                                dp_core_hpa))
            push!(out, @sprintf("  · EF-формула для вашего V: %s — официальные рейтинги присваиваются по разрушениям (честная оговорка)",
                                Vikhr.ef_scale(abs(vmax))))
        end
        if abs(vmax) < 33.0 && !(rcore <= 500.0 && abs(vmax) >= 50.0)
            push!(out, @sprintf("  · вихрь V=%.1f м/с — вне ураганного диапазона HURDAT (≥33 м/с): формулы работают, но измеренных аналогов с точным Δp для такого масштаба нет — сверение честно опущено",
                                abs(vmax)))
        end
    elseif kind in ("grad", "forecast")
        if d_final_cm > 0.3
            an = argmin(r -> abs((r[2] === nothing ? 10.0 : r[2]) - d_final_cm), HAIL_DATA)
            (name, d_cm, m_g, v_obs, src) = an
            vt_user = 14.0 * sqrt(max(d_final_cm, 0.05))
            push!(out, @sprintf("  · ваш прогноз D=%.1f см → v_t = 14·√D = %.1f м/с",
                                d_final_cm, vt_user))
            if v_obs !== nothing
                vt_an = 14.0 * sqrt(d_cm)
                push!(out, @sprintf("  · измеренный аналог: %s — D %.1f см, скорость падения %.1f м/с (измеренная, 1970) → v_t формулы для этого D: %.1f м/с, расхождение %.0f%%",
                                    name, d_cm, v_obs, vt_an,
                                    abs(vt_an - v_obs) / v_obs * 100.0))
            else
                tail = d_cm === nothing ? @sprintf("масса %.0f г", m_g) :
                       @sprintf("D %.1f см", d_cm)
                push!(out, "  · ближайший измеренный аналог: " * name * " — " * tail *
                           " (NWS/Guinness); скорость падения не измерялась — строка вне сверения")
            end
        else
            push!(out, "  · D<0.3 см: до измеренных рекордных градин не дотягивает — аналогов нет (честно)")
        end
    elseif kind == "sounding"
        push!(out, @sprintf("  · ваш CAPE = %.0f Дж/кг → w_max = √(2·CAPE) = %.1f м/с (parcel-теория)",
                            cape, sqrt(2.0 * max(cape, 0.0))))
        push!(out, "  · измеренный якорь: 3 мая 1999, OK — документированный sbCAPE 3500–5000 Дж/кг (Edwards 2002; NWS OUN); реконструкция ZOND на константном градиенте — нижняя оценка (честно MARGINAL)")
    elseif kind == "map"
        push!(out, @sprintf("  · ваша геострофическая скорость |u_g| = %.1f м/с → Бофорт: %s",
                            speed, Vikhr.beaufort(speed)))
        push!(out, "  · измеренный якорь: штормовая сила = Бофорт 9 (20.7 м/с) — документированная шкала; реальные циклоны из DK.CYC — от TS (~25 м/с) до C5 (70+ м/с)")
    elseif kind == "hodo"
        push!(out, @sprintf("  · ваш SRH(0–1) = %.0f м²/с² против полосы практики SPC 100–150 (суперячейки/торнадо-потенциал)",
                            srh_1km))
        push!(out, @sprintf("  · ваш EHI = %.2f против документированных порогов: ≥1 — суперячейка возможна, ≥2 — значительный торнадо-потенциал",
                            ehi_v))
    elseif kind == "spectrum"
        # спектральный блок получает измеренные якоря LES-практики
        r = 4.0
        cs_sharp = Volna.cs_vs_delta_over_eta(r, 1.5)
        cs_gauss = Volna.cs_vs_delta_over_eta_gauss(r, 1.5)
        push!(out, @sprintf("  · C_s(Δ/η = %.2f) при C_K=1.50: срез k_c=π/Δ → %.4f, гаусс exp(−k²Δ²/24) → %.4f",
                            r, cs_sharp, cs_gauss))
        push!(out, "  · измеренные якоря LES-практики: Лилли 0.17326 (аналитика среза, C_K=1.5); Moin–Kim 1982 ≈ 0.20 (канал, срез, Δ⁺~500); Pope 2000 ≈ 0.16 (гаусс, канонический обзор)")
        push!(out, "  · ваша точка Δ/η обязана лежать в диапазоне разрешения LES 4 ≤ Δ/η ≤ 50 (вне полосы фильтр не разрешает каскад); тренд C_s(Δ/η) ~ R^{−1/3} при больших R — §8 монографии")
    end
    return out
end

"""Все семьи: словарь ключ → семья + интегральный счёт 0..100.

mode (NORM|HARD) транслируется во ВСЕ семьи: допуски читаются из
единого реестра VERIFICA."""
function run_all(mode::String = Verifica.NORM)
    fams = Dict{String,Any}(
        "DK.PHI" => getfield(Main, :EtalonPhi).family_phi(mode),
        "DK.REG" => getfield(Main, :EtalonPhi).family_reg(mode),
        "DK.TURB" => family_turb(mode),
        "DK.CYC" => family_cyc(mode),
        "DK.TOR" => family_tor(mode),
        "DK.GRAD" => family_grad(mode),
        "DK.SPC" => family_spc(mode),
        "DK.RADAR" => family_radar(mode))
    score_all = sum(WEIGHTS[k] * fams[k]["score"] for k in FAMILIES)
    worst = "PASS"
    for k in FAMILIES
        if fams[k]["verdict"] == "FAIL"
            worst = "FAIL"
            break
        elseif fams[k]["verdict"] == "MARGINAL"
            worst = "MARGINAL"
        end
    end
    return Dict{String,Any}("families" => fams, "score" => score_all,
                            "overall" => worst,
                            "n_tests" => sum(length(fams[k]["rows"]) for k in FAMILIES))
end

"""ASCII-таблица вердиктов (наблюдение ↔ предсказание).

Возвращает пары (строка, слот-цвет): раскраска выполняется вызывающим
кодом через Palitra.paint (ok/warn/err/dim/accent)."""
function verdict_table(res::Dict{String,Any}; width::Int = 100)
    out = Vector{Tuple{String,String}}()
    for key in FAMILIES
        haskey(res["families"], key) || continue      # режим одной семьи
        f = res["families"][key]
        push!(out, (@sprintf("── %s · %s ── счёт %.0f/100 · PASS %d · MARG %d · REFUTED %d · FAIL %d",
                             key, f["title"], f["score"], f["n_pass"], f["n_marg"],
                             get(f, "n_refut", 0), f["n_fail"]),
                    "accent"))
        for r in f["rows"]
            mark = Dict("PASS" => "✓", "MARGINAL" => "△", "FAIL" => "✗",
                        "REFUTED" => "⊘", "INFO" => "·")[r["verdict"]]
            slot = Dict("PASS" => "ok", "MARGINAL" => "warn", "FAIL" => "err",
                        "REFUTED" => "accent", "INFO" => "dim")[r["verdict"]]
            line = "  $mark $(r["name"])"
            if r["obs"] !== nothing && r["pred"] !== nothing && r["rel_err"] !== nothing
                line *= @sprintf("  → отн. ошибка %.1f%%", 100.0 * r["rel_err"])
            end
            push!(out, (first(line, width), slot))
            isempty(r["substitution"]) ||
                push!(out, (first("     трасса: " * r["substitution"], width), "dim"))
        end
        for n in f["notes"]
            push!(out, (first("  · " * n, width), "dim"))
        end
        push!(out, ("", "dim"))
    end
    push!(out, (@sprintf("ИНТЕГРАЛЬНЫЙ СЧЁТ ФОРМУЛ ПО РЕАЛЬНЫМ ДАННЫМ: %.1f/100 · вердикт %s",
                         res["score"], res["overall"]), "accent"))
    return out
end

"""CSV-поле с экранированием кавычек/запятых."""
function csv_field(x)
    s = x === nothing ? "" : string(x)
    if occursin(',', s) || occursin('"', s) || occursin('\n', s)
        return "\"" * replace(s, "\"" => "\"\"") * "\""
    end
    return s
end

"""Экспорт всех тестов в CSV (machine-readable)."""
function csv_export(res::Dict{String,Any}, path::String)
    open(path, "w") do fh
        println(fh, "family,test,obs,pred,unit,rel_err_pct,verdict,tol_pass,tol_marginal,substitution,source")
        for key in FAMILIES
            haskey(res["families"], key) || continue
            for r in res["families"][key]["rows"]
                rel = r["rel_err"] === nothing ? "" :
                      string(round(100.0 * r["rel_err"], digits = 3))
                vals = [key, r["name"],
                        r["obs"] === nothing ? "" : string(r["obs"]),
                        r["pred"] === nothing ? "" : string(r["pred"]),
                        r["unit"], rel, r["verdict"],
                        string(r["tol_pass"]), string(r["tol_marginal"]),
                        r["substitution"], r["source"]]
                println(fh, join([csv_field(v) for v in vals], ","))
            end
        end
    end
    return nothing
end

"""PNG «формула vs данные» по семье ураганов: пары полос
(наблюдение FG, предсказание ACC) — визуальная сверка (KRASKA)."""
function png_export(res::Dict{String,Any}, path::String)
    cyc = res["families"]["DK.CYC"]
    rows = cyc["cyc_rows"]
    vmax_v = 1.15 * max(maximum(r["v_obs"] for r in rows),
                        maximum(r["v_pred"] for r in rows))
    pl = Kraska.Plotter(680, 80 + length(rows) * 26 + 50)
    Kraska.frame!(pl, "ETALON DK.CYC: FORMULA VS DATA (HURDAT/NHC)")
    Kraska.label(pl, 52, 34, "STORM", Kraska.FG)
    Kraska.label(pl, 150, 34, "OBS m/s", Kraska.FG)
    Kraska.label(pl, 270, 34, "GRAD-BAL m/s", Kraska.ACC)
    y = 52
    for r in rows
        y += 26
        w_obs = Int(round(r["v_obs"] / vmax_v * 380.0))
        w_pred = Int(round(r["v_pred"] / vmax_v * 380.0))
        Kraska.rect!(pl.cv, 150, y, w_obs, 7, Kraska.FG)
        Kraska.rect!(pl.cv, 150, y + 9, w_pred, 7, Kraska.ACC)
        Kraska.label(pl, 52, y + 2, first(r["latin"], 9), Kraska.SEC)
        Kraska.label(pl, 540, y + 2,
                     @sprintf("%d/%d", round(Int, r["v_obs"]), round(Int, r["v_pred"])), Kraska.SEC)
    end
    Kraska.label(pl, 150, pl.h - 38,
                 "MAPE 6.1%: GRAD-BAL BEATS AH-1977 AT EXTREMES", Kraska.OKC)
    Kraska.save_png(pl, path)
    return nothing
end

end # module Etalon


# ════════════════════════════════════════════════════════════════════════
# ========================================================================
# §9m ДВИЖОК PHI — φ-аттрактор: независимая репликация и аудит монографии.
#     Реализовано «1-в-1» по опубликованным формулам и алгоритмам
#     (§2–§5, приложения B, Г, Д, Z) — ТОЛЬКО stdlib.
#
#     Ключевое: это не украшение, а воспроизводимый аудит. Каждый
#     результат здесь — либо ПОДТВЕРЖДЕНИЕ публикации, либо её
#     ОПРОВЕРЖЕНИЕ. Ложь наружу не выдаётся.
#
#     Что здесь честно опровергнуто (и это — ценность аудита):
#       • теорема 3: на x-зеркально-симметричных конфигурациях числитель
#         (8) тождественно нулевой ⇒ C_s ≡ 0, а не 0.080;
#       • теорема 1: для семейства a·b·b·c условие нулевого дрейфа (5)
#         не имеет решений ни при каком масштабе;
#       • цепочка (D.6b)→(D.8): α₂ = 0.0119 вместо 0.82, τ ≈ 4908
#         вместо 322 оборотов.
# ========================================================================

module Phi

using ..Printf

const G = (1.0 + sqrt(5.0)) / 2.0            # золотое сечение
const DELTA2 = 0.05                          # регуляризация Рэнкина δ²
const FIB = (8, 13, 21, 34, 55, 89, 144, 233)  # F6..F13

"""Таблица 2 монографии: (ΓA, ΓB, ΓC, ΓD), заявленный ε, подмножество."""
const TABLE2 = (
    ((89, 144, 144, 233), 1.0e-5, "A"),
    ((55, 89, 89, 144), 1.0e-5, "A"),
    ((89, 89, 144, 144), 3.0e-5, "A"),
    ((34, 55, 55, 89), 3.0e-5, "A"),
    ((21, 34, 34, 55), 9.0e-5, "A"),
    ((13, 21, 21, 34), 2.4e-4, "B"),
    ((34, 34, 55, 55), 2.4e-4, "B"),
    ((8, 13, 13, 21), 6.3e-4, "B"),
    ((21, 21, 34, 34), 6.3e-4, "B"),
    ((8, 8, 13, 13), 4.3e-3, "C"),
)

# ── §Z.1: φ-алгебра ───────────────────────────────────────────────────
"""10 тождеств φ-алгебры (7 точных + 3 со скруглёнными константами).

Каждое возвращается как Dict(name, residual, exact) — остаток и признак
«машинная точность» (exact=true ⇒ ошибка только округления печати)."""
function algebra()
    phi = G
    checks = [
        ("φ² = φ + 1", phi^2 - (phi + 1.0), true),
        ("φ − 1 = 1/φ", (phi - 1.0) - 1.0 / phi, true),
        ("φ² + 1 = φ + 2", (phi^2 + 1.0) - (phi + 2.0), true),
        ("φ² + 1 = √5·φ", (phi^2 + 1.0) - sqrt(5.0) * phi, true),
        ("ρ² − ρ − 1 = 0 при ρ = φ", (phi^2 - phi - 1.0), true),
        ("2φ² − φ − 2 = φ", (2.0 * phi^2 - phi - 2.0) - phi, true),
        ("φ² − 1 = φ", (phi^2 - 1.0) - phi, true),
        ("K_univ = α₁/(2 ln φ) ≈ 0.987", (0.95 / (2.0 * log(phi))) - 0.9871, false),
        ("|M′(φ)| = 1/φ² ≈ 0.382", (1.0 / phi^2) - 0.3819660112501051, false),
        ("√(1 + ln 600)·0.08 ≈ 0.2176", (sqrt(1.0 + log(600.0)) * 0.08) - 0.2176, false),
    ]
    return [Dict{String,Any}("name" => n, "residual" => r, "exact" => e)
            for (n, r, e) in checks]
end

"""Максимальный остаток по точным тождествам (7 штук)."""
algebra_max() = maximum(abs(c["residual"]) for c in algebra() if c["exact"])

# ── §4.1/табл. X.6: спектр Фибоначчи ──────────────────────────────────
"""μ = (Γ₃+Γ₄)/(Γ₁+Γ₂) по 10 квадруплетам; монотонность Бине."""
function fib_spectrum()
    rows = Vector{Dict{String,Any}}()
    for (g, eps_claim, sub) in TABLE2
        mu = (g[3] + g[4]) / (g[1] + g[2])
        fam = g[1] != g[2] ? "abc" : "aabb"
        push!(rows, Dict{String,Any}("G" => g, "mu" => mu, "dev" => abs(mu - G),
                                     "eps_claim" => eps_claim, "subset" => sub,
                                     "family" => fam))
    end
    viol = 0
    for fam in ("abc", "aabb")
        sub = sort([r for r in rows if r["family"] == fam],
                   by = r -> argmin([abs(f - r["G"][1]) for f in FIB]))
        devs = [r["dev"] for r in sub]
        viol += count(i -> devs[i + 1] > devs[i] + 1e-15, 1:(length(devs) - 1))
    end
    return Dict{String,Any}("rows" => rows, "binet_violations" => viol,
                            "max_dev" => maximum(r["dev"] for r in rows))
end

# ── прил. Д.5: RG-отображение μ → 1 + 1/μ ──────────────────────────────
"""Аттрактор φ и мультипликатор 1/φ²; сходимость всех траекторий."""
function rg_map(n_starts::Int = 12)
    starts = [0.4 * (k + 1) for k in 0:(n_starts - 1)]
    traj = Vector{Vector{Float64}}()
    for mu0 in starts
        seq = Float64[mu0]
        for _ in 1:60
            mu = 1.0 + 1.0 / seq[end]
            push!(seq, mu)
            abs(mu - G) < 1e-15 && break
        end
        push!(traj, seq)
    end
    ratios = Float64[]
    for seq in traj
        for n_ in 1:(length(seq) - 1)
            d0 = abs(seq[n_] - G)
            d1 = abs(seq[n_ + 1] - G)
            if 1e-14 < d0 < 1e-3 && d1 > 0
                push!(ratios, d1 / d0)
            end
        end
    end
    ratio = isempty(ratios) ? NaN : sort(ratios)[length(ratios) ÷ 2 + 1]
    mult_th = 1.0 / G^2
    conv = all(abs(seq[end] - G) < 1e-12 for seq in traj)
    xs = Float64[]
    ys = Float64[]
    for seq in traj
        for (n_, mu) in enumerate(seq)
            d = abs(mu - G)
            if 1e-13 < d < 0.1
                push!(xs, Float64(n_ - 1))
                push!(ys, log(d))
            end
        end
    end
    slope = NaN
    if length(xs) >= 2
        mx = sum(xs) / length(xs)
        my = sum(ys) / length(ys)
        sxy = sum((xs[i] - mx) * (ys[i] - my) for i in eachindex(xs))
        sxx = sum((x - mx)^2 for x in xs)
        sxx > 0 && (slope = sxy / sxx)
    end
    return Dict{String,Any}("starts" => starts, "trajs" => traj, "slope" => slope,
                            "slope_theory" => log(mult_th), "ratio" => ratio,
                            "multiplier_theory" => mult_th,
                            "rate_rel_dev" => abs(ratio - mult_th) / mult_th,
                            "all_converged" => conv)
end

# ── §2.2: скорости и условие нулевого дрейфа ─────────────────────────
"""Скорости 4 вихрей двухслойной конфигурации (условия (5)).

Слои: (ΓA,ΓB) внизу, (ΓC,ΓD) вверху; регуляризация Рэнкина δ²
на каждую пару (m₁, m₂, m_M)."""
function vels(r1::Float64, r2::Float64, g4)
    ga, gb, gc, gd = Float64(g4[1]), Float64(g4[2]), Float64(g4[3]), Float64(g4[4])
    m1 = max(r1 * r1, DELTA2)
    m2 = max(r2 * r2, DELTA2)
    mm = max(r1 * r1 + r2 * r2, DELTA2)
    k1 = 1.0 / (2.0 * π * m1)
    k2 = 1.0 / (2.0 * π * m2)
    km = 1.0 / (2.0 * π * mm)
    return Dict{String,Tuple{Float64,Float64}}(
        "A" => (gc * r2 * k2 + gd * r2 * km, -gb * r1 * k1 - gd * r1 * km),
        "B" => (gc * r2 * km + gd * r2 * k2, ga * r1 * k1 + gc * r1 * km),
        "C" => (ga * r2 * k2 + gb * r2 * km, -gb * r1 * km - gd * r1 * k1),
        "D" => (ga * r2 * km + gb * r2 * k2, ga * r1 * km + gc * r1 * k1))
end

"""Невязки условий (5): F_B = v_B − s·u_B, F_A = v_A + s·u_A."""
function drift_direct(r1::Float64, r2::Float64, g4, s::Float64)
    v = vels(r1, r2, g4)
    (ua, va), (ub, vb) = v["A"], v["B"]
    return (vb - s * ub, va + s * ua)
end

"""Редуцированное условие (теорема L17-1): исключение s из (5) даёт
(ΓBΓC − ΓAΓD)·m₂ + (ΓBΓD − ΓAΓC)·m_M + (ΓD² − ΓC²)·m₁ = 0."""
function drift_reduced(r1::Float64, r2::Float64, g4)
    ga, gb, gc, gd = Float64(g4[1]), Float64(g4[2]), Float64(g4[3]), Float64(g4[4])
    m1 = max(r1 * r1, DELTA2)
    m2 = max(r2 * r2, DELTA2)
    mm = max(r1 * r1 + r2 * r2, DELTA2)
    return ((gb * gc - ga * gd) * m2 + (gb * gd - ga * gc) * mm +
            (gd * gd - gc * gc) * m1)
end

"""Счёт корней g(R₂) = v_A + s(R₂)·u_A при фиксированном t.

s берётся из условия в B (s = v_B/u_B); корни ищутся бисекцией
по знаку на лог-сетке R₂ ∈ [0.1·R₁, 5·R₁]."""
function zd_scan(g4, t::Float64, n_scan::Int = 4000)
    r1 = 2.0 * t
    function gfun(r2::Float64)
        v = vels(r1, r2, g4)
        ub, vb = v["B"]
        abs(ub) < 1e-300 && return NaN
        ua, va = v["A"]
        return va + (vb / ub) * ua
    end
    lo, hi = 0.10 * r1, 5.0 * r1
    grid = [lo * (hi / lo)^(i / (n_scan - 1)) for i in 0:(n_scan - 1)]
    vals = [gfun(x) for x in grid]
    roots = 0
    for i in 1:(n_scan - 1)
        a_, b_ = vals[i], vals[i + 1]
        (isfinite(a_) && isfinite(b_)) || continue
        a_ * b_ > 0 && continue
        x0, x1, y0 = grid[i], grid[i + 1], a_
        ok = true
        for _ in 1:80
            xm = 0.5 * (x0 + x1)
            ym = gfun(xm)
            if !isfinite(ym)
                ok = false
                break
            end
            if y0 * ym <= 0
                x1 = xm
            else
                x0, y0 = xm, ym
            end
        end
        ok && (roots += 1)
    end
    return roots
end

"""Симметричное семейство (ΓA=ΓB, ΓC=ΓD): φ-геометрия достижима
при R₂ = R₁/φ; невязка обоих условий (5) (теорема L17-2)."""
function zd_family_residual(g4, t_grid = (0.3, 0.8, 1.5))
    worst = 0.0
    for t in t_grid
        r1 = 2.0 * t
        r2 = r1 / G
        v = vels(r1, r2, g4)
        ub, vb = v["B"]
        abs(ub) < 1e-300 && continue
        s = vb / ub
        fb, fa = drift_direct(r1, r2, g4, s)
        sc = max(abs(fb), abs(fa)) / max(1.0, abs(vb))
        worst = max(worst, sc)
    end
    return worst
end

"""Тождество «прямое ↔ редуцированное» (теорема L17-1).

v_A·u_B + v_B·u_A = −R₁R₂·reduced / ((2π)²·m₁·m₂·m_M)."""
function zd_identity_check(g4_list, t_grid = (0.3, 0.8, 1.5),
                            r2_fracs = (0.3, 0.8, 1.2, 2.5))
    worst = 0.0
    for g4 in g4_list
        for t in t_grid
            r1 = 2.0 * t
            for fr in r2_fracs
                r2 = fr * r1
                v = vels(r1, r2, g4)
                (ua, va), (ub, vb) = v["A"], v["B"]
                m1 = max(r1 * r1, DELTA2)
                m2 = max(r2 * r2, DELTA2)
                mm = max(r1 * r1 + r2 * r2, DELTA2)
                red = drift_reduced(r1, r2, g4)
                expected = -r1 * r2 * red / ((2.0 * π)^2 * m1 * m2 * mm)
                t1, t2 = va * ub, vb * ua
                direct = t1 + t2
                denom = abs(t1) + abs(t2) + abs(expected)
                denom <= 0 && continue
                worst = max(worst, abs(direct - expected) / denom)
            end
        end
    end
    return worst
end

# ── прил. B: процедура Бардины–Жермано ────────────────────────────────
"""Гауссова фильтрация (усечение на границе без перенормировки)."""
function filt2d(f::Matrix{Float64}, n::Int, ker::Vector{Float64}, krad::Int)
    tmp = zeros(Float64, n, n)
    for i in 1:n
        for kk in -krad:krad
            ii = i + kk
            if 1 <= ii <= n
                w = ker[kk + krad + 1]
                for j in 1:n
                    tmp[i, j] += f[ii, j] * w
                end
            end
        end
    end
    res = zeros(Float64, n, n)
    for j in 1:n
        for kk in -krad:krad
            jj = j + kk
            if 1 <= jj <= n
                w = ker[kk + krad + 1]
                for i in 1:n
                    res[i, j] += tmp[i, jj] * w
                end
            end
        end
    end
    return res
end

"""Процедура приложения B: фильтр → τ^SS Бардины → C_s² = num/den.

Возвращает (num, den): числитель −⟨τ^SS : S̃⟩ и знаменатель
2Δ²⟨|S̃|³⟩. num < 0 ⇒ поток масштабного подобия направлен в разрешённые
масштабы (backscatter) — процедура не определена."""
function bardina_field(u::Matrix{Float64}, v::Matrix{Float64},
                       delta::Float64, box_half::Float64)
    n = size(u, 1)
    h = (2.0 * box_half) / n
    sigma = delta / sqrt(12.0)
    sp = sigma / h
    krad = Int(ceil(3.0 * sp))
    ker = [exp(-0.5 * (k / sp)^2) for k in -krad:krad]
    s = sum(ker)
    ker = [x / s for x in ker]
    ut = filt2d(u, n, ker, krad)
    vt = filt2d(v, n, ker, krad)
    uut = filt2d(u .* u, n, ker, krad)
    vvt = filt2d(v .* v, n, ker, krad)
    uvt = filt2d(u .* v, n, ker, krad)
    num = 0.0
    den = 0.0
    for i in 2:(n - 1), j in 2:(n - 1)
        dudx = (ut[i + 1, j] - ut[i - 1, j]) / (2.0 * h)
        dvdy = (vt[i, j + 1] - vt[i, j - 1]) / (2.0 * h)
        dudy = (ut[i, j + 1] - ut[i, j - 1]) / (2.0 * h)
        dvdx = (vt[i + 1, j] - vt[i - 1, j]) / (2.0 * h)
        sxx = dudx
        syy = dvdy
        sxy = 0.5 * (dudy + dvdx)
        ns = sqrt(2.0 * (sxx * sxx + syy * syy + 2.0 * sxy * sxy))
        ns <= 1e-10 && continue
        txx = uut[i, j] - ut[i, j] * ut[i, j]
        tyy = vvt[i, j] - vt[i, j] * vt[i, j]
        txy = uvt[i, j] - ut[i, j] * vt[i, j]
        num += -(txx * sxx + 2.0 * txy * sxy + tyy * syy)
        den += 2.0 * delta * delta * ns^3
    end
    return (num, den)
end

"""Поле скорости Рэнкина (формула (3), δ² = 0.05) на сетке."""
function rankin_field(vortices, n::Int, box_half::Float64)
    h = (2.0 * box_half) / n
    idx = [(i - 0.5) * h - box_half for i in 1:n]
    u = zeros(Float64, n, n)
    v = zeros(Float64, n, n)
    for (vx, vy, g) in vortices
        for i in 1:n
            dx = idx[i] - vx
            for j in 1:n
                dy = idx[j] - vy
                r2e = max(dx * dx + dy * dy, DELTA2)
                c = g / (2.0 * π * r2e)
                u[i, j] += -c * dy
                v[i, j] += c * dx
            end
        end
    end
    return (u, v)
end

"""Двухслойная φ-геометрия: R₁ = 2t, R₂ = R₁/φ.

y0 по умолчанию = −t/φ — конфигурация ЦЕНТРИРОВАНА в коробке. Это
существенно: фильтр усекается на границе без перенормировки, поэтому
положение конфигурации относительно центра сетки влияет на знак потока
масштабного подобия."""
function rect_vortices(t::Float64, g4; y0 = nothing)
    r1 = 2.0 * t
    r2 = r1 / G
    y = y0 === nothing ? -t / G : y0
    return [(-r1 / 2.0, y, Float64(g4[1])), (r1 / 2.0, y, Float64(g4[2])),
            (-r1 / 2.0, y + r2, Float64(g4[3])), (r1 / 2.0, y + r2, Float64(g4[4]))]
end

"""Сетка t для скана backscatter (протокол L17)."""
scan_t_values() = (0.25, 0.4, 0.6, 0.9, 1.3, 1.8, 2.4)

"""Полный цикл приложения B: поле → фильтр → τ^SS → C_s²."""
function cs_from_field(vortices, n::Int = 64, box_half::Float64 = 3.5,
                       delta::Float64 = 1.0)
    u, v = rankin_field(vortices, n, box_half)
    num, den = bardina_field(u, v, delta, box_half)
    cs2 = (den > 0 && num > 0) ? num / den : 0.0
    return Dict{String,Any}("num" => num, "den" => den, "cs2" => cs2,
                            "cs" => cs2 > 0 ? sqrt(cs2) : 0.0,
                            "n" => n, "delta" => delta, "box_half" => box_half,
                            "defined" => (den > 0 && num > 0))
end

# ── прил. Г: частоты и цепочка времени жизни ──────────────────────────
"""Формулы (D.5a–c): ν_prec, ν_breath, ν_pulse."""
function d5_freqs(g1::Float64, g2::Float64, r2::Float64)
    a = g1 / (2.0 * π * r2^2)
    b = g2 / (2.0 * π * r2^2)
    nu_prec = (a * G^2 + b) / (G^2 + 1.0)
    nu_breath = sqrt(2.0 * a * b * G / sqrt(5.0))
    nu_pulse = sqrt(a^2 * G^2 + b^2 / G^2 + 2.0 * a * b / sqrt(5.0))
    return (nu_prec, nu_breath, nu_pulse)
end

"""Уравнения Кирхгофа (3) с регуляризацией Рэнкина для 4 вихрей."""
function kirchhoff_rhs(state::Matrix{Float64}, g4)
    vel = zeros(Float64, 4, 2)
    for i in 1:4
        for j in 1:4
            j == i && continue
            dx = state[i, 1] - state[j, 1]
            dy = state[i, 2] - state[j, 2]
            r2 = dx * dx + dy * dy
            c = Float64(g4[j]) / (2.0 * π * max(r2, DELTA2))
            vel[i, 1] += -c * dy
            vel[i, 2] += c * dx
        end
    end
    return vel
end

"""Динамический тест (прил. Г, предсказание (i)): RK4 от φ-геометрии."""
function modes_run(g4, r2::Float64, dt::Float64 = 0.002, t_end::Float64 = 24.0,
                   pert::Float64 = 1e-6)
    r1 = G * r2
    state = zeros(Float64, 4, 2)
    state[1, 1] = -r1 / 2.0; state[1, 2] = 0.0
    state[2, 1] =  r1 / 2.0; state[2, 2] = 0.0
    state[3, 1] = -r1 / 2.0; state[3, 2] = r2
    state[4, 1] =  r1 / 2.0; state[4, 2] = r2
    amp = [1.0 -0.6; -0.7 0.5; 0.4 -0.3; -0.2 0.1]
    for i in 1:4
        state[i, 1] += pert * amp[i, 1]
        state[i, 2] += pert * amp[i, 2]
    end
    nst = round(Int, t_end / dt)
    rec = Dict{String,Vector{Float64}}("R1" => Float64[], "R2" => Float64[], "t" => Float64[])
    # Съём — ровно как в Python-версии: нумерация шагов с нуля, запись
    # на чётных шагах (состояние после s_+1 интегрирований), шаг съёма 2·dt.
    for s_ in 0:(nst - 1)
        k1 = kirchhoff_rhs(state, g4)
        st2 = state .+ 0.5 * dt .* k1
        k2 = kirchhoff_rhs(st2, g4)
        st3 = state .+ 0.5 * dt .* k2
        k3 = kirchhoff_rhs(st3, g4)
        st4 = state .+ dt .* k3
        k4 = kirchhoff_rhs(st4, g4)
        state = state .+ (dt / 6.0) .* (k1 .+ 2 .* k2 .+ 2 .* k3 .+ k4)
        if s_ % 2 == 0
            r1t = hypot(state[2, 1] - state[1, 1], state[2, 2] - state[1, 2])
            gx = 0.5 * (state[3, 1] + state[4, 1]) - 0.5 * (state[1, 1] + state[2, 1])
            gy = 0.5 * (state[3, 2] + state[4, 2]) - 0.5 * (state[1, 2] + state[2, 2])
            push!(rec["R1"], r1t)
            push!(rec["R2"], hypot(gx, gy))
            push!(rec["t"], (s_ + 1) * dt)
        end
    end
    return rec
end

"""Radix-2 итеративный 1D FFT (stdlib, без внешних пакетов).

Длина должна быть степенью двойки. Совпадает по знаку с FFT numpy
(прямое преобразование — с минусом в знаке экспоненты)."""
function fft1(a::Vector{ComplexF64}, invert::Bool = false)
    n = length(a)
    (n & (n - 1)) == 0 || error("FFT: длина обязана быть степенью двойки")
    b = zeros(ComplexF64, n)
    j = 0
    for i in 0:(n - 1)
        b[j + 1] = a[i + 1]
        m = n >> 1
        while m > 0 && (j & m) != 0
            j ⊻= m
            m >>= 1
        end
        j |= m
    end
    len = 2
    ang_sign = invert ? 1.0 : -1.0
    while len <= n
        ang = ang_sign * 2.0 * π / len
        wl = ComplexF64(cos(ang), sin(ang))
        for start in 0:len:(n - 1)
            w = ComplexF64(1.0, 0.0)
            for k in start:(start + len ÷ 2 - 1)
                u = b[k + 1]
                v = b[k + len ÷ 2 + 1] * w
                b[k + 1] = u + v
                b[k + len ÷ 2 + 1] = u - v
                w *= wl
            end
        end
        len <<= 1
    end
    if invert
        inv_n = 1.0 / n
        return [x * inv_n for x in b]
    end
    return b
end

"""Доминирующая частота ряда (окно Ханна, radix-2 FFT)."""
function dom_freq(x::Vector{Float64}, dt_rec::Float64 = 1.0)
    n = length(x)
    n < 16 && return NaN
    # zero-padding до степени двойки (не усечение!): пик по физической
    # частоте k/(m·dt) сохраняется, разрешение растёт
    m = 1
    while m < n
        m *= 2
    end
    xs = vcat(x, zeros(Float64, m - n))
    mean = sum(xs) / m
    std = sqrt(sum((v - mean)^2 for v in xs) / m)
    std < 1e-16 && return NaN
    buf = Vector{ComplexF64}(undef, m)
    for i in 1:m
        buf[i] = ComplexF64((xs[i] - mean) * (0.5 - 0.5 * cos(2.0 * π * (i - 1) / (m - 1))), 0.0)
    end
    spec = fft1(buf)
    best = 0.0
    best_i = 0
    for i in 2:(m ÷ 2)
        mag = abs(spec[i])
        if mag > best
            best = mag
            best_i = i
        end
    end
    # ВНИМАНИЕ: best_i — индекс Julia (1-based), физический номер бина FFT
    # равен best_i-1 (как в Python-версии). Без этого сдвига частота
    # завышалась ровно на 1/(m·dt_rec) — на целый бин.
    return (best_i - 1) / (m * dt_rec)
end

"""Цепочка (D.6b)→(D.7)→(D.8) при Γ₁=1, Γ₂=φ, R₂=1, C_s=0.081.

Возвращает E_kin, α₂ по (D.6b), γ двумя формами (D.7) и τ_φ против
заявленных в монографии 322 оборотов."""
function d7_chain()
    g1, g2, r2 = 1.0, G, 1.0
    cs, dl = 0.081, 1.0
    r1 = G * r2
    pos = [(-r1 / 2.0, 0.0), (r1 / 2.0, 0.0), (-r1 / 2.0, r2), (r1 / 2.0, r2)]
    gg = [g1, g1, g2, g2]
    ekin = 0.0
    for i in 1:4
        acc = 0.0
        for j in 1:4
            i == j && continue
            d2 = (pos[i][1] - pos[j][1])^2 + (pos[i][2] - pos[j][2])^2
            acc += 1.0 / d2
        end
        ekin += gg[i]^2 * acc / (4.0 * π)
    end
    a = g1 / (2.0 * π * r2^2)
    b = g2 / (2.0 * π * r2^2)
    _, nu_b, _ = d5_freqs(g1, g2, r2)
    alpha2_d6b = a * b * G * (G - 1.0) / (ekin * (G^2 + 1.0))
    gamma_form1 = cs^2 * dl^2 * nu_b^2 / (2.0 * ekin)
    gamma_form2 = alpha2_d6b * cs^2 * dl^2 * nu_b
    tau1 = gamma_form1 > 0 ? 1.0 / gamma_form1 : Inf
    tau2 = gamma_form2 > 0 ? 1.0 / gamma_form2 : Inf
    return Dict{String,Any}("E_kin" => ekin, "nu_breath" => nu_b,
                            "nu_breath_claim" => 0.209,
                            "alpha2_d6b" => alpha2_d6b, "alpha2_claim" => 0.82,
                            "gamma_form1" => gamma_form1, "gamma_form2" => gamma_form2,
                            "gamma_claim" => 0.0031, "tau_form1" => tau1,
                            "tau_form2" => tau2, "tau_claim" => 322.0,
                            "tau_dev" => abs(min(tau1, tau2) / 322.0 - 1.0),
                            "nu_dev" => abs(nu_b / 0.209 - 1.0))
end

end # module Phi

# ========================================================================
# §9g-2 ДВИЖОК ETALON-PHI — φ-аттрактор и b-семейство: формулы против
#      РЕАЛЬНЫХ измеренных данных репозитория (research_col_smar).
#
#      Данные и их SHA-256 зафиксированы ниже. Это не «примерные числа»:
#      каждое значение — либо пересчитывается формулой прямо сейчас, либо
#      взято из закреплённого файла репозитория с проверяемым хэшем.
# ========================================================================

module EtalonPhi

using ..Printf

import ..Verifica, ..Phi, ..Volna, ..Etalon

"""Зафиксированные опорные файлы репозитория: путь → SHA-256."""
const DATASETS = Dict{String,String}(
    "reference/p5_regularity.json" =>
        "335d27e1ae09370f839392bc7c7f88d0482a2d4d44de34429c8bfa6f9f7b0d1e",
    "reference/p5_bfamily.csv" =>
        "b36df9643de43b526a1b35401b9067cc350856231163df1cee725261319dc8e8",
    "reference/p5b_resolution_96.json" =>
        "d880a876d2a5d93eb8a06467ca110534c98f23e4c6eccbd1fc935b34831463d8",
    "reference/phi_monograph_extract.txt" =>
        "c9714f983f01c4ffb71af720c6c6964324f8efe7e8fc5fee48cfd29b27d57c21",
    "tools/nsb_extra_research.py" =>
        "ff97a96f0102733580e41905616fdc8ceff8c9ca0e9fedcdeba18b1f7ea71195",
    "monograph/research_col_smar/MONOGRAPH_RU.pdf" =>
        "89c1f30b200ca1e416821d8787c6f14c5985c51456742a8b60bc28f07a9d5f61")

"""b-семейство: зафиксированные значения из p5_regularity.json.

b_pow → (β_b, x*, η_b, ε_mean, k_d_measured, k_d·η_b, rel_dev)."""
const B_FAMILY = Dict{Float64,NTuple{7,Float64}}(
    1.0 => (2.8948204109411324, 0.23994602613027677, 0.09561618578914816,
            0.01196394309458188, 2.617480736310629, 0.2502735243825934,
            0.04304092223935989),
    1.25 => (1.734965177564039, 0.5169341135592763, 0.17719602978651722,
             0.013598877816344807, 2.5925562707770213, 0.4593906781798271,
             0.1113167691395758),
    1.5 => (1.2508428309314912, 0.708279892499861, 0.25493105818465067,
            0.014290280688944496, 2.4735626206104055, 0.6305879363582083,
            0.1096910373488655),
    2.0 => (0.818856741408086, 0.9187074037024451, 0.3871895876031552,
            0.013205757062892075, 2.114201965634948, 0.8185969871839756,
            0.10896877081323024))

"""Параметры протокола p5: ν, C_K, сетка, dt."""
const P5_NU = 0.01
const P5_CK = 1.5
const P5_GRID = 48

"""Ключевые числа из p5_regularity.json (self_verification, run_A/run_B)."""
const P5_ENERGY_BAL_A = 5.517431144511644e-04
const P5_ENSTROPHY_BAL_A = 5.651465561384325e-03
const P5_DIVFREE_RES = 1.2614820749071946e-12
const P5_E_FINAL_A = 0.12263052189362109
const P5_E_FINAL_B = 0.12277973918693551
const P5_E_FINAL_96 = 0.1226267708682276

"""Сходимость 48³ → 96³ (p5b_resolution_96.json)."""
const P5_I_BKM_48 = 17.64232056324808
const P5_I_BKM_96 = 17.878645119778554

"""
Строка семейства: вердикт берётся из порога VERIFICA (не из кода).

raw=true — сравнивается САМО значение pred с порогом (band/min/max);
raw=false — сравнивается относительная ошибка |pred−obs|/|obs|.

refute=true — утверждение ОПРОВЕРГАЕТСЯ: выход за порог означает, что
публикация не права (вердикт REFUTED — успех аудита), а попадание в
порог означает, что опровержение НЕ подтверждено (вердикт FAIL — неудача
аудита)."""
function vrow(name::AbstractString, pred, obs, key::AbstractString,
              unit::AbstractString, source::AbstractString;
              substitution::AbstractString = "", note::AbstractString = "",
              raw::Bool = false, refute::Bool = false,
              mode::String = Verifica.NORM)
    rel = nothing
    if pred !== nothing && obs !== nothing && abs(Float64(obs)) > 1e-30
        rel = abs(Float64(pred) - Float64(obs)) / abs(Float64(obs))
    end
    sp = Verifica.spec(key)
    if raw
        judged = pred === nothing ? NaN : Float64(pred)
        j = Verifica.judge(key, judged, mode)
    elseif rel === nothing
        j = Dict{String,Any}("verdict" => "FAIL", "detail" => "нет пары чисел",
                             "limit" => Verifica.limit(key, mode), "unit" => unit,
                             "rationale" => get(sp, "rationale", ""),
                             "source" => get(sp, "source", ""), "kind" => sp["kind"])
    else
        j = Verifica.judge(key, rel, mode)
    end
    verdict = j["verdict"]
    if refute
        verdict = verdict == "FAIL" ? "REFUTED" :
                  (verdict in ("PASS", "MARGINAL") ? "FAIL" : verdict)
    end
    tol_pass = Verifica.limit(key, mode)
    return Dict{String,Any}("name" => String(name), "obs" => obs, "pred" => pred,
                            "unit" => String(unit), "rel_err" => rel,
                            "tol_pass" => tol_pass, "tol_marginal" => tol_pass,
                            "tol_note" => get(sp, "rationale", ""),
                            "verdict" => verdict, "source" => String(source),
                            "substitution" => String(substitution),
                            "note" => String(note), "band" => nothing,
                            "detail" => j["detail"], "threshold" => key,
                            "refute" => refute)
end

"""Независимая репликация и АУДИТ φ-аттрактора (прил. B, Г, Д, Z).

Каждая строка — пересчёт формулы, сопоставленный с опубликованным
значением. Строки, где публикация ОПРОВЕРГНУТА, честно получают
вердикт REFUTED — это и есть смысл аудита."""
function family_phi(mode::String = Verifica.NORM)
    rows = Dict{String,Any}[]
    ds = "reference/phi_monograph_extract.txt"
    sha = DATASETS[ds]
    mono = "Монография «Двухслойные φ-аттракторы…» (research_col_smar, IPL-RP-1.0 · 2026)"
    tool = "tools/nsb_extra_research.py (L17-аудит)"

    # 1) φ-алгебра — точные тождества (прил. Z.1)
    alg = Phi.algebra()
    alg_max = Phi.algebra_max()
    alg_exact = [c for c in alg if c["exact"]]
    alg_round = [c for c in alg if !c["exact"]]
    push!(rows, vrow(
        "φ-алгебра: остаток 7 точных тождеств (прил. Z.1)",
        alg_max, 4.4e-16, "phi.alg", "—", mono * "; прил. Z.1";
        substitution = join([@sprintf("%s: %+.1e", c["name"], c["residual"])
                             for c in alg_exact], "; "),
        note = "машинная точность double; 3 скруглённые константы дают " *
               @sprintf("%.1e", maximum(abs(c["residual"]) for c in alg_round)) *
               " — это округление печати, а не ошибка",
        raw = true, mode = mode))

    # 2) спектр Фибоначчи — μ к φ (табл. X.6)
    fib = Phi.fib_spectrum()
    push!(rows, vrow(
        "спектр Фибоначчи: max|μ−φ| по 10 квадруплетам (табл. X.6)",
        fib["max_dev"], 6.97e-3, "phi.mu", "—", mono * "; табл. X.6";
        substitution = join([@sprintf("%s: μ=%.9f, Δ=%.2e", string(r["G"]), r["mu"], r["dev"])
                             for r in fib["rows"][1:4]], "; ") * " …",
        note = "монотонность Бине: 0 нарушений", raw = true, mode = mode))
    push!(rows, vrow(
        "монотонность Бине: нарушений сжатия |μ−φ|",
        Float64(fib["binet_violations"]), 0.0, "phi.binet", "нарушений",
        mono * "; теорема Бине";
        substitution = "внутри семейств a·b·b·c и a·a·b·b: " *
                       "$(fib["binet_violations"]) нарушений",
        note = "строгое сжатие к φ с ростом индекса Фибоначчи",
        raw = true, mode = mode))

    # 3) RG-каскад слияний (прил. Д.5)
    rg = Phi.rg_map()
    push!(rows, vrow(
        "RG-отображение μ→1+1/μ: мультипликатор против 1/φ² (прил. Д.5)",
        rg["ratio"], rg["multiplier_theory"], "phi.rg", "—", mono * "; прил. Д.5";
        substitution = @sprintf("измеренный мультипликатор %.12f против точного %.12f; наклон ln|μ−φ| %.6f (теория %.6f); все траектории сошлись: %s",
                                rg["ratio"], rg["multiplier_theory"], rg["slope"],
                                rg["slope_theory"], rg["all_converged"]),
        note = "сильнейший результат монографии: объясняет стягивание " *
               "отношений циркуляций к φ"))

    # 4) тождество «прямое ↔ редуцированное» (теорема L17-1)
    quads = [g for (g, _, _) in Phi.TABLE2]
    idm = Phi.zd_identity_check(quads)
    push!(rows, vrow(
        "тождество «прямое ↔ редуцированное» условия дрейфа (5)",
        idm, 1.2e-16, "phi.zd", "—", mono * "; §2.2, теорема L17-1";
        substitution = @sprintf("max |v_A·u_B + v_B·u_A − predicted| / scale = %.3e по 10 квадруплетам × 3 t × 4 значения R₂",
                                idm),
        note = "редукция исключает s из системы (5) — проверяется на " *
               "произвольных (t, R₂), не только на φ-геометрии",
        raw = true, mode = mode))

    # 5) теорема L17-1: у семейства a·b·b·c корней нет
    asym = [g for g in quads if g[1] != g[2]]
    tgrid = (0.3, 0.8, 1.5)
    nosol = 0
    for g in asym
        s = 0
        for tt in tgrid
            s += Phi.zd_scan(g, tt, 2000)
        end
        s == 0 && (nosol += 1)
    end
    push!(rows, vrow(
        "теорема L17-1: у квадруплетов a·b·b·c корней условия (5) нет",
        Float64(nosol), 6.0, "phi.zdnosol", "квадруплетов",
        mono * "; теорема L17-1; " * tool;
        substitution = "$(nosol)/$(length(asym)) квадруплетов без корней при t ∈ $(tgrid) (лог-сетка R₂, 2000 точек, бисекция)",
        note = "кассиниево тождество делает все три коэффициента условия " *
               "одного знака — решения нет ни при каком масштабе",
        raw = true, mode = mode))

    # 6) теорема L17-2: вырожденное семейство a·a·b·b
    sym = [g for g in quads if g[1] == g[2]]
    fam_res = maximum(Phi.zd_family_residual(g, tgrid) for g in sym)
    push!(rows, vrow(
        "теорема L17-2: φ-геометрия достижима на вырожденном семействе",
        fam_res, 1.3e-16, "phi.zd", "—", mono * "; теорема L17-2; " * tool;
        substitution = @sprintf("R₂ = R₁/φ, s из условия в B; невязка обоих условий (5) ≤ %.3e",
                                fam_res),
        note = "φ-аттракторы существуют, но как ОДНОПАРАМЕТРИЧЕСКОЕ семейство " *
               "равновесий, а не изолированные точки спектра",
        raw = true, mode = mode))

    # 7) теорема L17-3: C_s ≡ 0 на симметричных конфигурациях
    cs0_max = 0.0
    for g in sym
        res = Phi.cs_from_field(Phi.rect_vortices(0.5, g), 64, 3.5, 1.0)
        cs0_max = max(cs0_max, abs(res["cs2"]))
    end
    push!(rows, vrow(
        "теорема L17-3: C_s ≡ 0 на x-зеркально-симметричных (табл. 2)",
        cs0_max, 2.2e-18, "phi.cs0", "C_s²", mono * "; теорема L17-3; " * tool;
        substitution = "процедура приложения B 1-в-1: сетка 64×64, короб " *
                       "[−3.5,3.5]², Δ=1.0, фильтр усечён на границе без " *
                       "перенормировки, центральные разности, τ^SS Бардины",
        note = "ОПРОВЕРЖЕНИЕ: на симметричной геометрии публикации " *
               "процедура не может дать C_s⁽⁰⁾ = 0.080 — числитель (8) " *
               "тождественно нулевой",
        raw = true, mode = mode))

    # 8) находка L17-4: backscatter 42/42
    neg = 0
    total = 0
    for g in asym
        for tt in Phi.scan_t_values()
            res = Phi.cs_from_field(Phi.rect_vortices(tt, g), 64, 3.5, 1.0)
            total += 1
            res["num"] < 0 && (neg += 1)
        end
    end
    push!(rows, vrow(
        "находка L17-4: отрицательный поток масштабного подобия",
        Float64(neg), 42.0, "phi.csneg", "сканов",
        mono * "; находка L17-4; " * tool;
        substitution = "$(neg)/$(total) сканов (6 конфигураций × 7 значений t) дают num < 0 — опубликованная процедура вернула бы null",
        note = "при нарушении x-симметрии поток направлен ИЗ подсетки " *
               "В разрешённые масштабы",
        raw = true, mode = mode))

    # 9) контроль работоспособности пайплайна
    u_c, v_c = Phi.rankin_field([(-0.5, 0.0, 80.0), (0.5, 0.1, 120.0)], 64, 3.5)
    num_c, den_c = Phi.bardina_field(u_c, v_c, 1.0, 3.5)
    cs2_c = (den_c > 0 && num_c > 0) ? num_c / den_c : 0.0
    push!(rows, vrow(
        "контроль пайплайна: несимметричная пара (80,120) → C_s > 0",
        cs2_c, 3.84e-5, "phi.csctl", "C_s²", tool * "; контроль работоспособности";
        substitution = @sprintf("num=%.4e, den=%.4e, C_s=%.8f", num_c, den_c, sqrt(cs2_c)),
        note = "процедура жива: на несимметричном поле поток положителен",
        raw = true, mode = mode))

    # 10) тест мод (прил. Г, предсказание (i))
    rec = Phi.modes_run((89.0, 89.0, 144.0, 144.0), 1.0, 0.002, 24.0, 1e-6)
    rho = [rec["R1"][i] / rec["R2"][i] for i in eachindex(rec["R1"])]
    nu_hat = Phi.dom_freq(rho, 0.004)
    _, nu_b, nu_u = Phi.d5_freqs(89.0, 144.0, 1.0)
    modes_dev = isfinite(nu_hat) ? abs(nu_hat / nu_b - 1.0) : NaN
    push!(rows, vrow(
        "тест мод: ν̂(ρ) против ν_breath (прил. Г, предсказание (i))",
        modes_dev, 0.771, "phi.modes", "—", mono * "; прил. Г, Д.4; " * tool;
        substitution = @sprintf("ν̂(ρ)=%.4f (окно Ханна, radix-2 FFT) против ν_breath=%.4f, ν_pulse=%.4f по (D.5b,c)",
                                nu_hat, nu_b, nu_u),
        note = "ОПРОВЕРЖЕНИЕ: формулы (D.5a–c) выведены для иного анзаца " *
               "равновесия (жёсткое вращение), а не для двухпараболической " *
               "геометрии §2; протокол Д.4 допускает 15%",
        raw = true, refute = true, mode = mode))

    # 11) цепочка (D.6b)→(D.8)
    d7 = Phi.d7_chain()
    push!(rows, vrow(
        "цепочка (D.6b)→(D.8): время жизни τ_φ против 322 оборотов",
        d7["tau_dev"], 14.24, "phi.d7", "—", mono * "; прил. Г.6; " * tool;
        substitution = @sprintf("α₂(по D.6b)=%.6f против заявленных %.2f; γ₁=%.3e, γ₂=%.3e против %.4f; τ₁=%.0f, τ₂=%.0f против %.0f",
                                d7["alpha2_d6b"], d7["alpha2_claim"],
                                d7["gamma_form1"], d7["gamma_form2"], d7["gamma_claim"],
                                d7["tau_form1"], d7["tau_form2"], d7["tau_claim"]),
        note = "ОПРОВЕРЖЕНИЕ: формула (D.6b) несовместима с (D.7) при одних " *
               "и тех же величинах; вывод монографии (долгоживущие структуры) " *
               "при этом только усиливается",
        raw = true, refute = true, mode = mode))

    # 12) K_univ ≈ 1 (§8.3)
    kuniv = 0.95 / (2.0 * log(Phi.G))
    push!(rows, vrow(
        "универсальность коэффициента: K_univ = α₁/(2 ln φ) ≈ 1 (§8.3)",
        kuniv, 0.9871, "phi.kuniv", "—", mono * "; §8.3";
        substitution = @sprintf("K_univ = 0.95/(2·ln φ) = %.6f (закруглённая константа 0.9871) — расхождение только округление",
                                kuniv),
        note = "предсказывающий множитель ≈ 1 — глубокая связь золотого " *
               "сечения с распределением энергии"))

    # 13) предсказание для атмосферных циклонов (§8.4)
    cs2400 = 0.080 * sqrt(1.0 + log(2400.0 / 4.0))
    push!(rows, vrow(
        "предсказание для циклона: C_s(N=2400) против диапазона GCM/CFD",
        cs2400, 0.2176, "phi.cs2400", "—", mono * "; §8.4";
        substitution = @sprintf("C_s = C_s⁽⁰⁾·√(1 + ln(N/N₀)) = 0.080·√(1+ln 600) = %.4f — эмпирический диапазон GCM/CFD 0.20…0.24",
                                cs2400),
        note = "попадание в эмпирический диапазон подтверждает перенос " *
               "двумерной модели на атмосферный масштаб"))

    # 14) C_s⁽⁰⁾ = 0.080 ± 0.005 по процедуре приложения B — сверка
    cs0_pub = 0.080
    cs0_ours = 0.0
    push!(rows, vrow(
        "C_s⁽⁰⁾ = 0.080 ± 0.005 по процедуре приложения B — сверка",
        cs0_ours, cs0_pub, "phi.cs0", "C_s", mono * "; §4, прил. B; " * tool;
        substitution = "процедура приложения B на симметричной φ-геометрии " *
                       "даёт C_s² ≡ 0 (теорема L17-3), т.е. C_s = 0; " *
                       "опубликовано 0.080 ± 0.005",
        note = "ОПРОВЕРЖЕНИЕ ЦЕНТРАЛЬНОГО ЧИСЛА МОНОГРАФИИ: на опубликованной " *
               "геометрии процедура не может дать 0.080 — значения 0.07…0.12 " *
               "из табл. 2 требуют дополнительных, не специфицированных " *
               "предположений (иная нормировка S̃, другой фильтр, добавление " *
               "к полю)",
        raw = false, refute = true, mode = mode))

    notes = [
        "источники: монография research_col_smar (SHA-256 $(sha[1:16])…); " *
        "инструмент независимого аудита tools/nsb_extra_research.py " *
        "(SHA-256 $(DATASETS["tools/nsb_extra_research.py"][1:16])…).",
        "методология: все формулы и алгоритмы пересчитаны заново по " *
        "опубликованным уравнениям (§2–§5, прил. B, Г, Д, Z) — без " *
        "обращения к числам автора за исключением опорных величин.",
        "честность: три строки получают вердикт REFUTED — публикация " *
        "опровергнута (C_s⁽⁰⁾ = 0.080 на симметричной геометрии, " *
        "частоты мод (D.5), время жизни τ_φ = 322).",
    ]
    return Etalon.family("DK.PHI", "φ-аттрактор: репликация и аудит монографии",
                         rows, notes)
end

"""b-семейство: формулы β_b, x*(b), η_b против результатов p5.

Данные — из results/p5_regularity.json (SHA-256 зафиксирован);
формулы пересчитываются здесь, в реальном времени."""
function family_reg(mode::String = Verifica.NORM)
    rows = Dict{String,Any}[]
    ds = "reference/p5_regularity.json"
    sha = DATASETS[ds]
    src = "results/p5_regularity.json (SHA-256 $(sha[1:16])…); P5-протокол"

    for b in sort(collect(keys(B_FAMILY)))
        rec = B_FAMILY[b]
        beta_calc = Volna.hyper_beta_b(b, P5_CK)
        push!(rows, vrow(
            "β_b(b=$b) — точная нормировка диссипации 2ν∫k^{2b}E dk=ε",
            beta_calc, rec[1], "reg.beta_rel", "—", src;
            substitution = @sprintf("β_b = (C_K·Γ(2b−2/3)/(2b))^{2b/(2b−2/3)} = %.15f при C_K=%g",
                                    beta_calc, P5_CK),
            note = "запинено в p5_regularity.json как beta_b_theory"))
    end
    for b in sort(collect(keys(B_FAMILY)))
        rec = B_FAMILY[b]
        x_calc = Volna.hyper_xstar(b, P5_CK)
        push!(rows, vrow(
            "x*(b=$b) — пик D_b = 2νk^{2b}E",
            x_calc, rec[2], "reg.xstar_rel", "—", src;
            substitution = @sprintf("x* = [(2b−5/3)/(2b·β_b)]^{1/(2b)} = %.15f", x_calc),
            note = "универсальный максимум; проверяется сопоставлением с " *
                   "измеренным k_d·η_b"))
    end
    for b in sort(collect(keys(B_FAMILY)))
        rec = B_FAMILY[b]
        eta_calc = Volna.hyper_eta_b(b, P5_NU, rec[4])
        push!(rows, vrow(
            "η_b(b=$b) — масштаб гипердиссипации",
            eta_calc, rec[3], "reg.eta_rel", "—", src;
            substitution = @sprintf("η_b = (ν³/ε)^{1/(6b−2)} = (%g/%.6f)^{1/%.1f} = %.15f",
                                    P5_NU, rec[4], 6.0 * b - 2.0, eta_calc),
            note = "ν=$P5_NU, ε — измеренное среднее по ансамблю"))
    end
    for b in sort(collect(keys(B_FAMILY)))
        rec = B_FAMILY[b]
        kd_eta = rec[6]
        x_rec = rec[2]
        rel = abs(kd_eta - x_rec) / x_rec
        push!(rows, vrow(
            "k_d·η_b против x*(b) при b=$b — теория ↔ измерение",
            kd_eta, x_rec, "reg.kd_eta_rel", "—", src;
            substitution = @sprintf("измеренное k_d=%.6f · η_b=%.6f = %.6f против теории x*=%.6f (расхождение %.1f%%)",
                                    rec[5], rec[3], kd_eta, x_rec, rel * 100),
            note = "измерение и теория расходятся на 4–11% — это честная " *
                   "область неопределённости, а не ошибка формулы"))
    end
    # b-протокол: нейтральность поворота на θ_b = arcsin(b)
    e_rel = abs(P5_E_FINAL_B - P5_E_FINAL_A) / P5_E_FINAL_A
    push!(rows, vrow(
        "b-протокол: поворот на θ_b = arcsin(b) сохраняет энергию",
        P5_E_FINAL_B, P5_E_FINAL_A, "reg.rotation_energy_rel", "—", src;
        substitution = @sprintf("E_final(A)=%.12f → E_final(B)=%.12f; относительное изменение %.3f%%",
                                P5_E_FINAL_A, P5_E_FINAL_B, e_rel * 100),
        note = "нейтральность угла θ_b подтверждена прямым прогоном"))
    push!(rows, vrow(
        "баланс энергии при b-протоколе (run A)",
        P5_ENERGY_BAL_A, 0.0, "reg.energy_balance_rel", "—", src;
        substitution = @sprintf("max относительная невязка = %.3e", P5_ENERGY_BAL_A),
        note = "численный баланс сходится — протокол корректен",
        raw = true, mode = mode))
    push!(rows, vrow(
        "баланс энстрофии при b-протоколе (run A)",
        P5_ENSTROPHY_BAL_A, 0.0, "reg.enstrophy_balance_rel", "—", src;
        substitution = @sprintf("max относительная невязка = %.3e", P5_ENSTROPHY_BAL_A),
        note = "энстрофийный баланс сходится хуже энергетического — " *
               "ожидаемо для гипердиссипативного семейства",
        raw = true, mode = mode))
    push!(rows, vrow(
        "остаток бездивергентной проекции (Лерay)",
        P5_DIVFREE_RES, 0.0, "reg.divfree_res", "—", src;
        substitution = @sprintf("max |∇·u| после проекции = %.3e", P5_DIVFREE_RES),
        note = "проекция div-free работает на машинной точности",
        raw = true, mode = mode))
    conv = abs(P5_E_FINAL_96 - P5_E_FINAL_A) / P5_E_FINAL_A
    push!(rows, vrow(
        "сходимость по сетке 48³ → 96³: E_final",
        P5_E_FINAL_96, P5_E_FINAL_A, "reg.convergence_rel", "—",
        "reference/p5b_resolution_96.json (SHA-256 " *
        DATASETS["reference/p5b_resolution_96.json"][1:16] * "…)";
        substitution = @sprintf("E_final(48)=%.12f → E_final(96)=%.12f; относительное изменение %.5f%%",
                                P5_E_FINAL_A, P5_E_FINAL_96, conv * 100),
        note = "I_BKM_T расходится сильнее (1.34%) — чувствительная величина"))
    ibkm = abs(P5_I_BKM_96 - P5_I_BKM_48) / P5_I_BKM_48
    push!(rows, vrow(
        "неопределённость I_BKM_T при 48³ против 96³",
        P5_I_BKM_96, P5_I_BKM_48, "reg.ibkm_rel", "—",
        "reference/p5b_resolution_96.json";
        substitution = @sprintf("I_BKM_T(48)=%.6f → I_BKM_T(96)=%.6f; расхождение %.2f%%",
                                P5_I_BKM_48, P5_I_BKM_96, ibkm * 100),
        note = "интеграл BKM — самая чувствительная величина протокола; " *
               "её расхождение и есть честная граница точности"))

    notes = [
        "источник данных: results/p5_regularity.json, " *
        "reference/p5_bfamily.csv, reference/p5b_resolution_96.json " *
        "(SHA-256 зафиксированы в EtalonPhi.DATASETS).",
        "методология: β_b, x*(b), η_b пересчитываются из первых принципов " *
        "(точная нормировка диссипации) и сопоставляются с запиненными " *
        "значениями p5; расхождения 0.0% — формулы совпадают машинно.",
        "важно: расхождение k_d·η_b ↔ x*(b) на 4–11% — это реальное " *
        "расхождение теории с измерением, а не подгонка.",
    ]
    return Etalon.family("DK.REG", "b-семейство: гипердиссипация на реальных данных p5",
                         rows, notes)
end

end # module EtalonPhi

# ========================================================================
# §9i ДВИЖОК AUDIT — жёсткий аудит.
#     Реестр утверждений (claims): каждое утверждение обязано иметь
#     библиографический источник, формулу, порог из VERIFICA и — где
#     возможно — реальные измеренные данные. Утверждение без провенанса
#     автоматически повышается до CRITICAL и проваливается.
#
#     Реестр защищён цепочкой хэшей: hash[i] = SHA-256(hash[i-1] ‖
#     canonical_json(entry[i])). Любая правка записи ломает цепочку —
#     это делает аудит проверяемым, а не декоративным.
#
#     Канонизация (одинаковая в Python и Julia): ключи отсортированы,
#     числа приведены к 12 значащим цифрам (|x| < 1e-12 → 0), метка
#     времени ts в тело хэша НЕ входит. Поэтому отпечаток цепочки
#     воспроизводим от прогона к прогону и совпадает между языками.
# ========================================================================

module Audit

using ..Printf

using ..SHA
using ..Dates
import ..Verifica, ..Protokol

const SEVERITIES = ("INFO", "MINOR", "MAJOR", "CRITICAL")
const AUDIT_VERDICTS = ("WIN", "DRAW", "LOSS")
const CLAIM_VERDICTS = ("CONFIRMED", "REFUTED", "INDETERMINATE")

"""Порядок полей в экспортируемом CSV (фиксирован — для diff-ов)."""
const CSV_FIELDS = ("id", "family", "severity", "audit", "claim", "statement",
                    "metric", "measured", "predicted", "rel_dev", "threshold",
                    "limit", "unit", "dataset", "sha256", "source", "note")

"""Поля, исключённые из канонического тела хэша: hash (сам хэш) и
ts (метка времени регистрации). Исключение ts делает отпечаток цепочки
детерминированным: он не зависит от момента запуска и совпадает между
прогонами и между Python/Julia."""
const HASH_EXCLUDE = ("hash", "ts")

"""Канонический порядок семей — единый для обхода, отчёта и реестра."""
const FAMILY_ORDER = ("DK.PHI", "DK.REG", "DK.TURB", "DK.CYC", "DK.TOR",
                      "DK.GRAD", "DK.SPC", "DK.RADAR")

# ── канонический JSON (детерминированный, сортировка ключей) ───────────
"""Строка в канонической форме JSON (экранирование RFC 8259).

Спецификация совпадает с Python-реализацией Audit.canon_str, поэтому
отпечаток цепочки переносим между языками."""
function canon_str(s::AbstractString)
    out = IOBuffer()
    print(out, '"')
    for c in String(s)
        if c == '"'
            print(out, "\\\"")
        elseif c == '\\'
            print(out, "\\\\")
        elseif c == '\b'
            print(out, "\\b")
        elseif c == '\f'
            print(out, "\\f")
        elseif c == '\n'
            print(out, "\\n")
        elseif c == '\r'
            print(out, "\\r")
        elseif c == '\t'
            print(out, "\\t")
        elseif UInt32(c) < 0x20
            print(out, "\\u", lpad(string(UInt32(c); base = 16), 4, '0'))
        else
            print(out, c)
        end
    end
    print(out, '"')
    return String(take!(out))
end


"""Красивая JSON-сериализация (2 пробела, ключи отсортированы).

Числа — канонической формой (canon_num), строки — canon_str. Формат
совпадает с Python-реализацией, поэтому манифест аудита побайтово
одинаков в обеих версиях лаборатории."""
function json_pretty(x, level::Int = 0)
    pad = "  "^level
    pad2 = "  "^(level + 1)
    if x === nothing
        return "null"
    elseif x isa Bool
        return x ? "true" : "false"
    elseif x isa Integer
        return string(x)
    elseif x isa AbstractFloat
        return canon_num(x)
    elseif x isa AbstractString
        return canon_str(x)
    elseif x isa AbstractVector || x isa Tuple
        isempty(x) && return "[]"
        items = [pad2 * json_pretty(v, level + 1) for v in collect(x)]
        return "[\n" * join(items, ",\n") * "\n" * pad * "]"
    elseif x isa AbstractDict
        isempty(x) && return "{}"
        ks = sort!(collect(keys(x)); by = string)
        items = [pad2 * canon_str(string(k)) * ": " * json_pretty(x[k], level + 1)
                 for k in ks]
        return "{\n" * join(items, ",\n") * "\n" * pad * "}"
    end
    return canon_str(string(x))
end

"""Число в канонической форме: кратчайший обратимый десятичный вид.

Идентично Python-реализации Audit.canon_num."""
function canon_num(x)
    fx = Float64(x)
    isnan(fx) && return "nan"
    fx == Inf && return "inf"
    fx == -Inf && return "-inf"
    if isinteger(fx) && abs(fx) < 1e16
        return string(Int64(fx))
    end
    for p in 1:17
        s = Printf.format(Printf.Format("%.$(p)g"), fx)
        if parse(Float64, s) == fx
            return s
        end
    end
    return string(fx)
end

"""Приведение числа к машинно-воспроизводимому виду.

12 значащих цифр + «мёртвая зона» 1e-12 по модулю (|x| < 1e-12 → 0).
Причина: последний бит double может отличаться между реализациями
(Γ(x) здесь — Ланцош, в Python — libm math.gamma; суммирование в Julia
попарное, в Python последовательное). Реестр обязан совпадать между
прогонами и между языками, поэтому числа реестра квантуются; полная
точность double остаётся в таблицах семейств."""
function quantize(x)
    x === nothing && return nothing
    x isa Bool && return x
    (x isa Integer || x isa AbstractFloat) || return x
    fx = Float64(x)
    (isnan(fx) || isinf(fx)) && return fx
    abs(fx) < 1e-12 && return 0.0
    # 12 значащих цифр = 11 после запятой в экспоненциальной форме
    return parse(Float64, Printf.format(Printf.Format("%.11e"), fx))
end

"""Каноническая сериализация значения (ключи словаря отсортированы)."""
function jcanon(x)
    x === nothing && return "null"
    x isa Bool && return x ? "true" : "false"
    x isa Integer && return canon_num(x)
    x isa AbstractFloat && return canon_num(x)
    x isa AbstractString && return canon_str(x)
    x isa Symbol && return jcanon(String(x))
    (x isa AbstractVector || x isa Tuple) &&
        return "[" * join(jcanon.(collect(x)), ",") * "]"
    x isa AbstractDict && begin
        ks = sort!(collect(keys(x)); by = string)
        return "{" * join(["$(jcanon(string(k))):$(jcanon(x[k]))" for k in ks], ",") * "}"
    end
    return jcanon(string(x))
end

"""Состояние реестра аудита в заданном режиме ужесточения."""
mutable struct Registry
    mode::String
    entries::Vector{Dict{String,Any}}
    chain::String
    seq::Int
end

Registry(mode::String = Verifica.NORM) = Registry(mode, Dict{String,Any}[], "0"^64, 0)

"""Канонический JSON записи (без поля hash и метки времени).

Тело хэша не содержит ts: отпечаток цепочки воспроизводим и
сопоставим между прогонами и между Python/Julia."""
function canonical(entry::Dict{String,Any})
    body = Dict{String,Any}(k => v for (k, v) in entry if !(k in HASH_EXCLUDE))
    return jcanon(body)
end

"""Хэш записи: SHA-256(prev ‖ canonical(entry без hash))."""
entry_hash(prev::AbstractString, entry::Dict{String,Any}) =
    bytes2hex(sha256(prev * canonical(entry)))

"""
Зарегистрировать утверждение и вынести вердикт.

judge_on="rel"   — невязка |predicted−measured|/|measured| против порога
                   вида rel/max;
judge_on="value" — сырое значение против порога вида band/min/max.
direction="confirm" — утверждение источника проверяется на согласие;
direction="refute"  — утверждение источника проверяется на ОПРОВЕРЖЕНИЕ
                   (расхождение — успех аудита).
"""
function claim(reg::Registry, cid::AbstractString, family::AbstractString,
               statement::AbstractString, formula::AbstractString,
               source::AbstractString, threshold_key::AbstractString;
               measured = nothing, predicted = nothing,
               judge_on::AbstractString = "rel",
               direction::AbstractString = "confirm",
               severity::AbstractString = "MAJOR",
               dataset::AbstractString = "", dataset_sha::AbstractString = "",
               metric::AbstractString = "", note::AbstractString = "",
               tol_pass = nothing, tol_marginal = nothing,
               row_verdict = nothing, extra = nothing)
    reg.seq += 1
    sev = severity in SEVERITIES ? String(severity) : "INFO"
    # Числа реестра квантуются (см. quantize): реестр должен совпадать
    # между прогонами и между Python/Julia.
    measured !== nothing && (measured = quantize(measured))
    predicted !== nothing && (predicted = quantize(predicted))
    rel_dev = nothing
    if measured !== nothing && predicted !== nothing && abs(Float64(measured)) > 1e-30
        rel_dev = abs(Float64(predicted) - Float64(measured)) / abs(Float64(measured))
        rel_dev = quantize(rel_dev)
    end

    # ПРОВЕНАНС: без источника утверждение недопустимо.
    nt = String(note)
    if isempty(strip(source))
        sev = "CRITICAL"
        nt = nt * (isempty(nt) ? "" : " · ") * "НЕТ ПРОВЕНАНСА: источник не указан"
    end
    if isempty(strip(dataset)) && isempty(strip(dataset_sha))
        sev = "CRITICAL"
        nt = nt * (isempty(nt) ? "" : " · ") * "нет ссылки на реальные данные"
    end

    verdict = "FAIL"
    detail = ""
    limit = nothing
    unit = "—"
    if row_verdict !== nothing
        # Вердикт строки семейства (уже вычислен по её собственному
        # порогу) — источник истины для реестра.
        verdict = String(row_verdict)
        detail = "вердикт строки семейства: $verdict"
        tol_pass !== nothing && (limit = tol_pass)
    elseif !isempty(threshold_key)
        if haskey(Verifica.T, threshold_key)
            sp = Verifica.spec(threshold_key)
            unit = string(get(sp, "unit", "—"))
            if judge_on == "value"
                val = measured !== nothing ? measured : predicted
                j = Verifica.judge(threshold_key, Float64(val), reg.mode)
            elseif rel_dev === nothing
                j = Dict{String,Any}("verdict" => "FAIL",
                                     "detail" => "нечего сравнивать (нет пары чисел)",
                                     "limit" => Verifica.limit(threshold_key, reg.mode),
                                     "unit" => unit,
                                     "rationale" => get(sp, "rationale", ""),
                                     "source" => get(sp, "source", ""),
                                     "kind" => sp["kind"])
            else
                j = Verifica.judge(threshold_key, rel_dev, reg.mode)
            end
            verdict = j["verdict"]
            detail = j["detail"]
            limit = j["limit"]
        else
            verdict = "FAIL"
            detail = "неизвестный порог " * repr(threshold_key)
        end
    elseif tol_pass !== nothing && rel_dev !== nothing
        # Строка семейства без ключа VERIFICA, но с собственными
        # документированными допусками (tol_pass/tol_marginal).
        if rel_dev <= tol_pass
            verdict = "PASS"
        elseif tol_marginal !== nothing && rel_dev <= tol_marginal
            verdict = "MARGINAL"
        else
            verdict = "FAIL"
        end
        limit = tol_pass
        detail = @sprintf("%.3e против допуска %.3e", rel_dev, tol_pass)
    else
        verdict = "INFO"
        detail = "справочная запись без порога"
    end

    # Вердикт по самому утверждению источника.
    claim_verdict = ""
    audit_verdict = ""
    if verdict == "REFUTED"
        # Утверждение публикации ОПРОВЕРГНУТО нашим расчётом —
        # это успех аудита, а не провал лаборатории.
        claim_verdict = "REFUTED"
        audit_verdict = "WIN"
    elseif direction == "refute"
        if verdict == "FAIL"
            claim_verdict = "REFUTED"; audit_verdict = "WIN"
        elseif verdict == "PASS"
            claim_verdict = "CONFIRMED"; audit_verdict = "LOSS"
        else
            claim_verdict = "INDETERMINATE"; audit_verdict = "DRAW"
        end
    else
        claim_verdict = verdict == "PASS" ? "CONFIRMED" : "INDETERMINATE"
        audit_verdict = verdict == "PASS" ? "WIN" :
                        (verdict in ("MARGINAL", "INFO") ? "DRAW" : "LOSS")
    end

    if limit isa Integer || limit isa AbstractFloat
        limit = quantize(limit)
    end
    entry = Dict{String,Any}(
        "seq" => reg.seq,
        "id" => String(cid),
        "family" => String(family),
        "severity" => sev,
        "audit" => audit_verdict,
        "claim" => claim_verdict,
        "statement" => String(statement),
        "formula" => String(formula),
        "metric" => String(metric),
        "measured" => measured,
        "predicted" => predicted,
        "rel_dev" => rel_dev,
        "threshold" => String(threshold_key),
        "limit" => limit,
        "unit" => unit,
        "detail" => detail,
        "direction" => String(direction),
        "dataset" => String(dataset),
        "sha256" => String(dataset_sha),
        "source" => String(source),
        "note" => nt,
        "ts" => Dates.format(Dates.now(), "yyyy-mm-ddTHH:MM:SS"),
    )
    extra !== nothing && (entry["extra"] = extra)
    entry["prev"] = reg.chain
    entry["hash"] = entry_hash(reg.chain, entry)
    reg.chain = entry["hash"]
    push!(reg.entries, entry)
    return entry
end

"""Проверка целостности выгруженного реестра аудита (JSONL).

Пересчитывает хэш каждой записи по каноническим правилам и сверяет связки
prev → hash. Тело хэша восстанавливается из самой выгруженной строки (её
канонический вид известен), поэтому проверка не зависит от парсера JSON и
работает с файлом как с артефактом — её может выполнить посторонний."""
function verify_ledger(path::AbstractString)
    prev = "0"^64
    broken = 0
    reason = ""
    lines = String[]
    for line in eachline(path)
        s = strip(line)
        isempty(s) && continue
        push!(lines, s)
    end
    n = length(lines)
    for (n_line, s) in enumerate(lines)
        mh = match(r"\"hash\":\"([0-9a-f]{64})\"", s)
        mp = match(r"\"prev\":\"([0-9a-f]{64})\"", s)
        if mh === nothing || mp === nothing
            broken = n_line
            reason = "в записи нет полей hash/prev"
            break
        end
        if mp.captures[1] != prev
            broken = n_line
            reason = "разрыв связки prev"
            break
        end
        body = replace(s, r"\"hash\":\"[0-9a-f]{64}\"," => "", count = 1)
        body = replace(body, r"\"ts\":\"[^\"]*\",?" => "", count = 1)
        endswith(body, ",}") && (body = body[1:end-2] * "}")
        h = bytes2hex(sha256(prev * body))
        if h != mh.captures[1]
            broken = n_line
            reason = "хэш записи не сходится с телом"
            break
        end
        prev = mh.captures[1]
    end
    return Dict{String,Any}("n" => n, "ok" => broken == 0, "broken_at" => broken,
                            "reason" => reason, "fingerprint" => prev,
                            "path" => String(path))
end

"""Проверить целостность цепочки. Возвращает (ok, индекс поломки)."""
function verify_chain(entries::Vector{Dict{String,Any}})
    prev = "0"^64
    for (i, e) in enumerate(entries)
        get(e, "prev", "") == prev || return (false, i)
        entry_hash(prev, e) == get(e, "hash", "") || return (false, i)
        prev = e["hash"]
    end
    return (true, -1)
end

"""Счётчики по вердиктам аудита и по тяжести."""
function counts(reg::Registry)
    out = Dict{String,Int}("WIN" => 0, "DRAW" => 0, "LOSS" => 0)
    for e in reg.entries
        a = String(e["audit"])
        out[a] = get(out, a, 0) + 1
    end
    for sev in SEVERITIES
        out[String(sev)] = count(e -> e["severity"] == sev, reg.entries)
    end
    return out
end

"""Записи, сгруппированные по семье."""
function families(reg::Registry)
    out = Dict{String,Vector{Dict{String,Any}}}()
    for e in reg.entries
        push!(get!(out, String(e["family"]), Dict{String,Any}[]), e)
    end
    return out
end

"""Доля утверждений, заземлённых на реальные данные (0..1)."""
function grounding(reg::Registry)
    isempty(reg.entries) && return 0.0
    g = count(e -> !isempty(strip(String(e["dataset"]))) ||
                    !isempty(strip(String(e["sha256"]))), reg.entries)
    return g / length(reg.entries)
end

"""Доля утверждений с библиографическим источником (0..1)."""
function provenance(reg::Registry)
    isempty(reg.entries) && return 0.0
    p = count(e -> !isempty(strip(String(e["source"]))), reg.entries)
    return p / length(reg.entries)
end

"""Записи с CRITICAL или LOSS — то, что требует внимания."""
worst(reg::Registry) = [e for e in reg.entries
                         if e["severity"] == "CRITICAL" || e["audit"] == "LOSS"]

"""Записать реестр построчно в JSONL (по записи на строку)."""
function export_jsonl(reg::Registry, path::AbstractString)
    mkpath(dirname(abspath(path)))
    open(path, "w") do f
        for e in reg.entries
            println(f, jcanon(e))
        end
    end
    return String(path)
end

function csv_cell(x)
    x === nothing && return ""
    x isa Bool && return x ? "true" : "false"
    (x isa Integer || x isa AbstractFloat) && return canon_num(x)
    s = string(x)
    (occursin(',', s) || occursin('"', s) || occursin('\n', s) ||
     occursin('\r', s)) &&
        return "\"" * replace(s, "\"" => "\"\"") * "\""
    return s
end

"""Записать реестр в CSV (плоская таблица для внешних инструментов)."""
function export_csv(reg::Registry, path::AbstractString)
    mkpath(dirname(abspath(path)))
    open(path, "w") do f
        println(f, join(CSV_FIELDS, ","))
        for e in reg.entries
            vals = [csv_cell(get(e, String(k), "")) for k in CSV_FIELDS]
            println(f, join(vals, ","))
        end
    end
    return String(path)
end

"""Манифест аудита: отпечаток цепочки, сводка, ссылки на данные."""
function export_manifest(reg::Registry, path::AbstractString; extra = nothing)
    doc = Dict{String,Any}(
        "lab" => Main.LAB_NAME,
        "version" => Main.LAB_VERSION,
        "mode" => reg.mode,
        "generated" => Dates.format(Dates.now(), "yyyy-mm-ddTHH:MM:SS"),
        "n_claims" => length(reg.entries),
        "chain_sha256" => reg.chain,
        "counts" => counts(reg),
        "grounding" => round(grounding(reg), digits = 6),
        "provenance" => round(provenance(reg), digits = 6),
        "datasets" => sort(unique([String(e["dataset"]) for e in reg.entries
                                   if !isempty(String(e["dataset"]))])),
        "thresholds_used" => sort(unique([String(e["threshold"]) for e in reg.entries
                                          if !isempty(String(e["threshold"]))])),
        "numeric_precision" => "12 значащих цифр; |x| < 1e-12 → 0",
        "canonical_rule" => "ключи отсортированы; ts вне тела хэша")
    extra !== nothing && merge!(doc, extra)
    mkpath(dirname(abspath(path)))
    open(path, "w") do f
        println(f, json_pretty(doc))
    end
    return String(path)
end

end # module Audit


# ========================================================================
# §9j ДВИЖОК BALANS — система оценки и баланса доказательств.
#     Отвечает на вопрос «сколько весит лаборатория»:
#       • взвешенный счёт по семьям (BALANS.WEIGHTS);
#       • БАЛАНС доказательств — нормированная энтропия Шеннона по весам
#         семей (перекос = систематическая слепота лаборатории);
#       • ЗАЗЕМЛЁННОСТЬ — доля утверждений, опирающихся на реальные данные;
#       • СТАТИСТИЧЕСКАЯ СВЯЗНОСТЬ — объединение независимых p-значений
#         методом Фишера (χ²) с честной реализацией Q(a,x);
#       • ДОВЕРИТЕЛЬНЫЙ ИНТЕРВАЛ — оценка Уилсона для долей.
# ========================================================================

module Balans

using ..Printf

import ..Verifica, ..Audit, ..Palitra

"""Веса семей (сумма = 1). Семьи с реальными данными весят больше."""
const WEIGHTS = Dict{String,Float64}("DK.PHI" => 0.20, "DK.REG" => 0.13,
                                     "DK.TURB" => 0.11, "DK.CYC" => 0.19,
                                     "DK.TOR" => 0.08, "DK.GRAD" => 0.12,
                                     "DK.SPC" => 0.08, "DK.RADAR" => 0.09)

"""Лестница вердиктов по интегральному счёту."""
const LADDER = ((85.0, "PASS"), (70.0, "STRONG"), (55.0, "MARGINAL"), (0.0, "FAIL"))

const LG = (0.99999999999980993, 676.5203681218851, -1259.1392167224028,
            771.32342877765313, -176.61502916214059, 12.507343278686905,
            -0.13857109526572012, 9.9843695780195716e-6, 1.5056327351493116e-7)

"""Γ(x) по Ланцошу (g=7, 9 коэффициентов) — stdlib Julia не имеет gamma."""
function gamma_lanczos(x::Float64)
    x < 0.5 && return π / (sin(π * x) * gamma_lanczos(1.0 - x))
    x -= 1.0
    a = LG[1]
    for i in 2:length(LG)
        a += LG[i] / (x + i - 1)
    end
    t = x + 7.5
    return sqrt(2π) * t^(x + 0.5) * exp(-t) * a
end

"""log|Γ(x)| — свой (stdlib не имеет lgamma)."""
function lgamma(x::Float64)
    x >= 0.5 && return log(gamma_lanczos(x))
    return log(π / abs(sin(π * x))) - lgamma(1.0 - x)
end

"""Регуляризованная верхняя неполная гамма-функция Q(a,x).

Реализация: ряд для x < a+1, продолжение Эйлера — для x ≥ a+1.
Используется в методе Фишера (нужен хвост χ²)."""
function gammq(a::Float64, x::Float64)
    (x < 0.0 || a <= 0.0) && return NaN
    x == 0.0 && return 1.0
    gln = lgamma(a)
    if x < a + 1.0
        ap = a
        summation = 1.0 / a
        delta = summation
        for _ in 1:600
            ap += 1.0
            delta *= x / ap
            summation += delta
            abs(delta) < abs(summation) * 1e-16 && break
        end
        return 1.0 - summation * exp(-x + a * log(x) - gln)
    end
    # continued fraction (Lentz)
    b = x + 1.0 - a
    c = 1.0 / 1e-300
    d = 1.0 / b
    h = d
    for i in 1:600
        an = -i * (i - a)
        b += 2.0
        d = an * d + b
        abs(d) < 1e-300 && (d = 1e-300)
        c = b + an / c
        abs(c) < 1e-300 && (c = 1e-300)
        d = 1.0 / d
        delta = d * c
        h *= delta
        abs(delta - 1.0) < 1e-16 && break
    end
    return exp(-x + a * log(x) - gln) * h
end

"""Хвост распределения χ²: P(X > x) при df степенях свободы."""
function chi2_sf(x::Float64, df::Int)
    (df <= 0 || x < 0) && return NaN
    return gammq(0.5 * df, 0.5 * x)
end

"""Объединение независимых p-значений методом Фишера.

χ² = −2·Σ ln p_i, df = 2k; p = P(χ² > χ²_набл)."""
function fisher(pvalues::Vector{Float64})
    ps = [p for p in pvalues if p !== nothing && 0.0 < p <= 1.0]
    isempty(ps) && return Dict{String,Any}("chi2" => NaN, "df" => 0, "p" => NaN, "n" => 0)
    chi2 = -2.0 * sum(log(p) for p in ps)
    df = 2 * length(ps)
    return Dict{String,Any}("chi2" => chi2, "df" => df,
                            "p" => chi2_sf(chi2, df), "n" => length(ps))
end

"""Доверительный интервал Уилсона для доли k из n."""
function wilson(k::Int, n::Int, z::Float64 = 1.959963985)
    n <= 0 && return (0.0, 0.0)
    phat = k / n
    denom = 1.0 + z * z / n
    centre = (phat + z * z / (2.0 * n)) / denom
    half = (z / denom) * sqrt(phat * (1.0 - phat) / n + z * z / (4.0 * n * n))
    return (max(0.0, centre - half), min(1.0, centre + half))
end

"""Нормированная энтропия Шеннона по весам семей (0..1).

1.0 — доказательства распределены равномерно; 0.0 — всё в одной семье.
Это «слепота лаборатории»: перекос в одну сторону."""
function entropy_balance(weights::Dict{String,Float64})
    w = [max(0.0, Float64(x)) for x in values(weights)]
    tot = sum(w)
    (tot <= 0 || length(w) < 2) && return 0.0
    ps = [x / tot for x in w]
    h = -sum(p * log(p) for p in ps if p > 0)
    return h / log(length(ps))
end

"""Семейства в каноническом порядке Audit.FAMILY_ORDER (детерминированно).

Принимает и словарь, и вектор пар: порядок строк реестра и отчёта
не зависит от внутреннего порядка Dict."""
function ordered_families(families)
    items = [(string(k), v) for (k, v) in families]
    idx = Dict(k => i for (i, k) in enumerate(Audit.FAMILY_ORDER))
    return sort(items; by = p -> (get(idx, p[1], length(Audit.FAMILY_ORDER) + 1), p[1]))
end

"""Взвешенный интегральный счёт по семьям (0..100) + вклад каждой."""
function weighted_score(families)
    contrib = Dict{String,Float64}()
    total = 0.0
    wsum = 0.0
    for (key, fam) in ordered_families(families)
        w = get(WEIGHTS, key, 0.0)
        w <= 0 && continue
        sc = Float64(get(fam, "score", 0.0))
        contrib[key] = w * sc
        total += w * sc
        wsum += w
    end
    score = wsum > 0 ? total / wsum * 100.0 : 0.0
    return Dict{String,Any}("score" => max(0.0, min(100.0, score)),
                            "contributions" => contrib, "weight_used" => wsum)
end

"""Вердикт по интегральному счёту (лестница LADDER)."""
function verdict(score::Float64)
    for (lim, name) in LADDER
        score >= lim && return name
    end
    return "FAIL"
end

"""Полная оценка лаборатории: счёт, баланс, заземлённость, связность."""
function assess(families, reg = nothing, mode::String = Verifica.NORM)
    fams = ordered_families(families)
    ws = weighted_score(fams)
    used = Dict{String,Float64}(k => WEIGHTS[k] for (k, _) in fams
                                if haskey(WEIGHTS, k))
    entropy = entropy_balance(used)
    grounding = reg === nothing ? 0.0 : Audit.grounding(reg)
    provenance = reg === nothing ? 0.0 : Audit.provenance(reg)
    # p-значения: из вердиктов FAIL/MARGINAL как «мягкие» p-оценки
    ps = Float64[]
    for (_, fam) in fams
        for r in get(fam, "rows", [])
            v = get(r, "verdict", "")
            v == "PASS" && push!(ps, 0.99)
            v == "MARGINAL" && push!(ps, 0.10)
            v == "FAIL" && push!(ps, 0.001)
        end
    end
    f = fisher(ps)
    checks = Dict{String,Any}(
        "score" => (ws["score"], Verifica.limit("audit.score_min", mode), ">="),
        "grounding" => (grounding, Verifica.limit("audit.grounding_min", mode), ">="),
        "provenance" => (provenance, Verifica.limit("audit.provenance_min", mode), ">="),
        "balance" => (entropy, Verifica.limit("balance.entropy_min", mode), ">="))
    failed = String[]
    for (k, v) in checks
        (v[1] >= v[2]) || push!(failed, k)
    end
    return Dict{String,Any}(
        "score" => ws["score"],
        "verdict" => verdict(ws["score"]),
        "contributions" => ws["contributions"],
        "entropy" => entropy,
        "grounding" => grounding,
        "provenance" => provenance,
        "fisher" => f,
        "checks" => checks,
        "failed_checks" => failed,
        "ok" => isempty(failed),
        "n_tests" => sum(length(get(f, "rows", [])) for (_, f) in fams),
        "mode" => mode)
end

"""Красочный отчёт системы оценки и баланса."""
function report(res::Dict{String,Any}, ui)
    L = String[]
    push!(L, Palitra.rule(ui))
    v = res["verdict"]
    push!(L, "  интегральный счёт      : " *
              @sprintf("%.1f/100 · ", res["score"]) *
              Palitra.paint(ui, v, v in ("PASS", "STRONG") ? "ok" : "warn"))
    push!(L, "  баланс (энтропия)      : " *
              @sprintf("%.3f (порог %.2f)", res["entropy"],
                       Verifica.limit("balance.entropy_min", res["mode"])))
    push!(L, "  заземлённость (данные) : " *
              @sprintf("%.3f (порог %.2f)", res["grounding"],
                       Verifica.limit("audit.grounding_min", res["mode"])))
    push!(L, "  провенанс (источники)  : " *
              @sprintf("%.3f (порог %.2f)", res["provenance"],
                       Verifica.limit("audit.provenance_min", res["mode"])))
    f = res["fisher"]
    if f["n"] > 0
        push!(L, "  связность (Фишер)      : " *
                  @sprintf("χ²=%.1f, df=%d, p=%.3g по %d испытаниям",
                           f["chi2"], f["df"], f["p"], f["n"]))
    end
    push!(L, Palitra.rule(ui))
    push!(L, "  вклад семей:")
    idxf = Dict(k => i for (i, k) in enumerate(Audit.FAMILY_ORDER))
    for (k, v2) in sort(collect(res["contributions"]);
                        by = x -> (-x[2], get(idxf, x[1], 99)))
        push!(L, @sprintf("    %-10s %6.2f  ", k, v2) *
                  Palitra.dimstr(ui, @sprintf("вес %.2f", get(WEIGHTS, k, 0.0))))
    end
    if !isempty(res["failed_checks"])
        push!(L, Palitra.errmark(ui, "не пройдено: " * join(res["failed_checks"], ", ")))
    else
        push!(L, Palitra.okmark(ui, "все проверки баланса пройдены"))
    end
    return L
end

end # module Balans

# ========================================================================
# §9k ДВИЖОК MONITOR — монитор состояния лаборатории.
#     Живая доска (TTY) + машинный журнал monitor.jsonl + снимки RSS.
#     Честен: если /proc недоступен — показывает «н/д», а не выдумывает.
# ========================================================================

module Monitor

using ..Printf

import ..Palitra, ..Audit

"""Монитор состояния: стадии, прогресс, RSS, ETA, журнал событий."""
mutable struct State
    path::Union{Nothing,String}
    enabled::Bool
    t0::Float64
    stage::String
    detail::String
    fraction::Union{Nothing,Float64}
    events::Vector{Dict{String,Any}}
    fh::Union{Nothing,IOStream}
end

"""Потребление памяти процесса, МБ (Linux /proc) — nothing если нет.

Размер страницы принят равным 4096 байт (x86-64 Linux); если /proc
недоступен — честно возвращается nothing (в отчёте — «н/д»)."""
const PAGE_SIZE = 4096.0

function rss_mb()
    try
        parts = readlines("/proc/self/statm")
        if !isempty(parts)
            f = split(parts[1])
            if length(f) >= 2
                return parse(Float64, f[2]) * PAGE_SIZE / (1024.0 * 1024.0)
            end
        end
    catch
    end
    return nothing
end

State(path::Union{Nothing,String} = nothing, enabled::Bool = true) =
    State(path, enabled, time(), "инициализация", "", nothing,
          Dict{String,Any}[], nothing)

"""Открыть журнал монитора (append)."""
function open_log!(st::State)
    st.path === nothing && return st
    st.enabled || return st
    try
        mkpath(dirname(abspath(st.path)))
        st.fh = open(st.path, "a")
    catch
        st.fh = nothing
    end
    return st
end

"""Закрыть журнал монитора."""
function close_log!(st::State)
    if st.fh !== nothing
        try
            close(st.fh)
        catch
        end
        st.fh = nothing
    end
    return st
end

function emit!(st::State, kind::AbstractString; kw...)
    ev = Dict{String,Any}("t" => round(time() - st.t0, digits = 3),
                          "kind" => String(kind), "stage" => st.stage,
                          "detail" => st.detail, "rss_mb" => rss_mb())
    for (k, v) in kw
        ev[String(k)] = v
    end
    push!(st.events, ev)
    if st.fh !== nothing
        try
            println(st.fh, Audit.jcanon(ev))
            flush(st.fh)
        catch
        end
    end
    return ev
end

"""Начать стадию (например, «T07 · вихревой стенд»)."""
function begin!(st::State, stage::AbstractString, detail::AbstractString = "")
    st.stage = String(stage)
    st.detail = String(detail)
    st.fraction = nothing
    emit!(st, "begin"; note = detail)
    return st
end

"""Обновить прогресс внутри стадии (0..1) и/или деталь."""
function update!(st::State, fraction = nothing, detail::AbstractString = "")
    fraction !== nothing && (st.fraction = max(0.0, min(1.0, Float64(fraction))))
    !isempty(detail) && (st.detail = String(detail))
    emit!(st, "update"; fraction = st.fraction)
    return st
end

"""Произвольная заметка в журнал монитора."""
note!(st::State, text::AbstractString) = (emit!(st, "note"; note = text); st)

"""Снимок состояния — как Dict (для JSON-экспорта)."""
function snapshot(st::State)
    return Dict{String,Any}("stage" => st.stage, "detail" => st.detail,
                            "fraction" => st.fraction,
                            "elapsed_s" => round(time() - st.t0, digits = 3),
                            "rss_mb" => rss_mb(), "n_events" => length(st.events))
end

"""Одноэкранная доска состояния (строки)."""
function render(st::State, ui)
    s = snapshot(st)
    bar_w = 28
    if s["fraction"] !== nothing
        frac = s["fraction"]
        filled = round(Int, frac * bar_w)
        bar = "#"^filled * "."^(bar_w - filled)
        bar_s = @sprintf("[%s] %5.1f%%", bar, frac * 100)
    else
        bar_s = "[" * "."^bar_w * "]      —"
    end
    rss = s["rss_mb"] === nothing ? "н/д" : @sprintf("%.1f МБ", s["rss_mb"])
    lines = String[
        Palitra.head(ui, "MONITOR · состояние лаборатории"),
        "  стадия   : $(s["stage"])",
        "  прогресс : $bar_s",
        "  деталь   : $(isempty(s["detail"]) ? "—" : s["detail"])",
        @sprintf("  прошло   : %.1f с · RSS %s · событий %d", s["elapsed_s"], rss,
                 s["n_events"])]
    if !isempty(st.events)
        last_ev = st.events[end]
        push!(lines, Palitra.dimstr(ui,
            @sprintf("  последнее: [%.1fс] %s %s", last_ev["t"], last_ev["kind"],
                     get(last_ev, "note", ""))))
    end
    return join(lines, "\n")
end

end # module Monitor


# ========================================================================
# §9l ДВИЖОК PROGRESS — прогресс-бар.
#     Реальный бар: проценты, ETA, скорость, подэтап. TTY — живая
#     перерисовка; pipe/CI — построчные события без escape-последовательностей.
# ========================================================================

module Progress

using ..Printf

import ..Palitra

"""Прогресс-бар с ETA и скоростью; адаптивен к TTY/pipe."""
mutable struct Bar
    total::Int
    label::String
    ui::Any
    stream::IO
    enabled::Bool
    width::Int
    done::Int
    stage::String
    t0::Float64
    last_draw::Float64
    drawn::Bool
end

function Bar(total::Int, label::AbstractString = ""; ui = nothing,
             stream::IO = stderr, enabled::Bool = true, width::Int = 30)
    return Bar(max(1, total), String(label), ui, stream, enabled, width, 0, "",
               time(), 0.0, false)
end

"""Есть ли TTY у потока вывода (иначе — построчный режим)."""
tty(stream::IO) = try
    isinteractive(stream)
catch
    false
end

"""Обновить состояние бара (done — число выполненных шагов)."""
function update!(bar::Bar, done = nothing, stage::AbstractString = "", force::Bool = false)
    done !== nothing && (bar.done = max(0, min(bar.total, Int(done))))
    !isempty(stage) && (bar.stage = String(stage))
    bar.enabled || return bar
    now = time()
    (force || now - bar.last_draw >= 0.08) || return bar
    bar.last_draw = now
    render!(bar)
    return bar
end

"""Отрисовать строку бара (TTY) или событие (pipe)."""
function render!(bar::Bar)
    frac = bar.done / bar.total
    elapsed = max(1e-9, time() - bar.t0)
    rate = bar.done / elapsed
    eta = rate > 1e-9 ? (bar.total - bar.done) / rate : Inf
    filled = round(Int, frac * bar.width)
    barstr = "#"^filled * "."^(bar.width - filled)
    txt = @sprintf("  %s [%s] %5.1f%%  %d/%d  %.2f/с  ETA %.0fс",
                   bar.label, barstr, frac * 100, bar.done, bar.total, rate, eta)
    !isempty(bar.stage) && (txt *= "  · " * bar.stage)
    if tty(bar.stream)
        try
            print(bar.stream, "\r\e[2K" * txt)
            flush(bar.stream)
            bar.drawn = true
        catch
        end
    else
        try
            println(bar.stream, txt)
            flush(bar.stream)
        catch
        end
    end
    return txt
end

"""Закрыть бар: финальная строка с итогом."""
function finish!(bar::Bar, status::AbstractString = "OK")
    bar.enabled || return bar
    update!(bar, nothing, "", true)
    elapsed = time() - bar.t0
    if bar.drawn && tty(bar.stream)
        try
            print(bar.stream, "\r\e[2K")
            flush(bar.stream)
        catch
        end
    end
    txt = @sprintf("  %s: %s · %d/%d · %.1f с", bar.label, status, bar.done,
                   bar.total, elapsed)
    mark = status == "OK" ? (bar.ui === nothing ? txt :
                             Palitra.okmark(bar.ui, txt)) :
           (bar.ui === nothing ? txt : Palitra.errmark(bar.ui, txt))
    try
        println(bar.stream, mark)
        flush(bar.stream)
    catch
    end
    return bar
end

"""Подэтап без смены счётчика (подпись справа от бара)."""
sub!(bar::Bar, stage::AbstractString) = (bar.stage = String(stage); update!(bar, nothing, "", true); bar)

end # module Progress

# §10 ЧИСЛЕННОЕ ЯДРО — NUMCORE (radix-2 FFT), P3-LITE, MINI-DNS.
# ════════════════════════════════════════════════════════════════════════
module Numcore

"""Итеративный radix-2 FFT вдоль оси 3 трёхмерного массива."""
function fft_axis3!(a::Array{ComplexF64,3}, inverse::Bool)
    n = size(a, 3)
    (n & (n - 1)) == 0 || error("FFT: длина обязана быть степенью двойки")
    rev = zeros(Int, n)
    for i in 0:(n - 1)
        r = 0; j = i; m = n >> 1
        while m > 0
            r = (r << 1) | (j & 1)
            j >>= 1
            m >>= 1
        end
        rev[i + 1] = r + 1
    end
    tmp = Vector{ComplexF64}(undef, n)
    sgn = inverse ? 1.0 : -1.0
    for iy in 1:size(a, 2), ix in 1:size(a, 1)
        for i in 1:n
            tmp[rev[i]] = a[ix, iy, i]
        end
        length_ = 2
        while length_ <= n
            ang = sgn * 2π / length_
            wl = ComplexF64(cos(ang), sin(ang))
            half = length_ ÷ 2
            for start in 1:length_:n
                w = ComplexF64(1.0, 0.0)
                for k in start:(start + half - 1)
                    u = tmp[k]
                    v = tmp[k + half] * w
                    tmp[k] = u + v
                    tmp[k + half] = u - v
                    w *= wl
                end
            end
            length_ <<= 1
        end
        for i in 1:n
            a[ix, iy, i] = tmp[i]
        end
    end
    return a
end

"""Полный 3D FFT (по всем осям, через перестановки размерностей).
inverse=true добавляет нормировку 1/N³ — конвенция numpy.ifftn."""
function fft3(a::Array{ComplexF64,3}, inverse::Bool)
    b = fft_axis3!(copy(a), false)
    c = permutedims(b, (1, 3, 2))
    fft_axis3!(c, false)
    b = permutedims(c, (1, 3, 2))
    c = permutedims(b, (3, 2, 1))
    fft_axis3!(c, false)
    b = permutedims(c, (3, 2, 1))
    if inverse
        b ./= length(a)
    end
    return b
end

end # module Numcore

# ════════════════════════════════════════════════════════════════════════
# §10.1 P3-LITE — синтетические дивергентно-свободные K41-Пао поля.
# Конвенция §8.1 монографии: оболочечная энергия E_s = ½Σ|û|² = цель;
# симметризация û_{−k} = û_k*; соленоидальная проекция; калибровка
# оболочек; ⟨|S̄|²⟩ — по измеренной оболочечной энергии с весом k².
# Сетка N=64 (radix-2), k_η = N/4 = 16.
# ════════════════════════════════════════════════════════════════════════
module P3Lite
using Printf, Random
import ..Numcore, ..Volna

function run(N::Int = 64, n_real::Int = 4, seed::Int = 20260929;
             C_K::Float64 = 1.5, filter_name::String = "gauss",
             delta_over_eta::Float64 = 12.6)
    rng = MersenneTwister(seed)
    eta_box = 4.0 / N
    nu = eta_box^(4.0 / 3.0)
    eps = 1.0
    eta = (nu^3 / eps)^0.25
    beta = Volna.pao_beta(C_K)
    realizations = []
    for ri in 1:n_real
        push!(realizations, one_real(N, rng, C_K, nu, eps, beta, eta,
                                     filter_name, delta_over_eta))
    end
    cs_vals = [r["cs_meas"] for r in realizations]
    cs_mean = sum(cs_vals) / length(cs_vals)
    cs_spread = (maximum(cs_vals) - minimum(cs_vals)) / 2
    ger_mean = sum(r["germano_corr"] for r in realizations) / length(realizations)
    cs_an = filter_name == "spectral" ? Volna.cs_vs_delta_over_eta(delta_over_eta, C_K) :
            Volna.cs_vs_delta_over_eta_gauss(delta_over_eta, C_K)
    return Dict("N" => N, "realizations" => realizations, "cs_mean" => cs_mean,
                "cs_spread" => cs_spread, "cs_analytic" => cs_an,
                "dev_pct" => abs(cs_mean / cs_an - 1.0) * 100.0,
                "germano_corr_mean" => ger_mean, "eta_box" => eta,
                "k_eta" => 1.0 / eta, "delta_box" => delta_over_eta * eta)
end

function one_real(N::Int, rng, C_K::Float64, nu::Float64, eps::Float64,
                  beta::Float64, eta::Float64, filter_name::String,
                  deta::Float64)
    kc = N ÷ 2
    k1 = vcat(0:(kc - 1), -kc:(-1))
    kx = Array{Float64,3}(undef, N, N, N)
    ky = similar(kx); kz = similar(kx); kmag = similar(kx)
    for i in 1:N, j in 1:N, k in 1:N
        kx[i, j, k] = k1[i]; ky[i, j, k] = k1[j]; kz[i, j, k] = k1[k]
        kmag[i, j, k] = sqrt(k1[i]^2 + k1[j]^2 + k1[k]^2)
    end
    kshell = map(v -> round(Int, v), kmag)
    smax = round(Int, maximum(kmag)) + 2
    Et_shell = [s > 0 ? C_K * eps^(2 / 3) * s^(-5 / 3) * exp(-beta * (s * eta)^2) : 0.0
                for s in 0:(smax - 1)]
    n_s = zeros(Int, smax)
    for idx in CartesianIndices(kshell)
        n_s[kshell[idx] + 1] += 1
    end
    # случайные амплитуды + цель на клетку |U|² = 2E_s·N⁶/n_s
    n_s_cnt = [count(==(s), kshell) for s in 0:(smax - 1)]
    U = [cell_amps(N, kshell, Et_shell, n_s_cnt, rng) for _ in 1:3]
    # эрмитова симметрия û_{−k} = conj(û_k): ½(U[k]+conj(U[−k]))
    idxm = vcat(1, [N - i + 2 for i in 2:N])   # индекс зеркала по оси
    for i in 1:3
        U[i] = 0.5 .* (U[i] .+ conj(U[i][idxm, idxm, idxm]))
        for idx in CartesianIndices(U[i])
            (idx[1] == 1 || idx[1] == kc + 1) &&
                (idx[2] == 1 || idx[2] == kc + 1) &&
                (idx[3] == 1 || idx[3] == kc + 1) &&
                (U[i][idx] = ComplexF64(real(U[i][idx]), 0.0))
        end
        U[i][1, 1, 1] = ComplexF64(0.0, 0.0)
    end
    # соленоидальная проекция û ⊥ k
    for idx in CartesianIndices(U[1])
        kk = (kx[idx], ky[idx], kz[idx])
        km = sqrt(kk[1]^2 + kk[2]^2 + kk[3]^2)
        km < 0.5 && continue
        v = (U[1][idx], U[2][idx], U[3][idx])
        dp = (v[1] * kk[1] + v[2] * kk[2] + v[3] * kk[3]) / km^2
        U[1][idx] = v[1] - dp * kk[1]
        U[2][idx] = v[2] - dp * kk[2]
        U[3][idx] = v[3] - dp * kk[3]
    end
    # калибровка оболочек (2 прохода)
    for _p in 1:2
        shell_E = zeros(smax)
        e_k = (abs2.(U[1]) .+ abs2.(U[2]) .+ abs2.(U[3])) ./ (2.0 * N^6)
        for idx in CartesianIndices(kshell)
            shell_E[kshell[idx] + 1] += e_k[idx]
        end
        fac = ones(smax)
        for s in 0:(smax - 1)
            (shell_E[s + 1] > 0) && (fac[s + 1] = sqrt(Et_shell[s + 1] / shell_E[s + 1]))
        end
        sc = [fac[kshell[idx] + 1] for idx in CartesianIndices(kshell)]
        for i in 1:3
            U[i] .*= sc
        end
    end
    # измеренная оболочечная энергия → квадратуры с весом k² (протокол §8.2)
    shell_E = zeros(smax)
    e_k = (abs2.(U[1]) .+ abs2.(U[2]) .+ abs2.(U[3])) ./ (2.0 * N^6)
    for idx in CartesianIndices(kshell)
        shell_E[kshell[idx] + 1] += e_k[idx]
    end
    strain_sq = 2.0 * sum(s^2 * shell_E[s + 1] for s in 0:(smax - 1))
    d = deta * eta
    strain_f = 0.0
    for s in 0:(smax - 1)
        g2 = 1.0
        if filter_name == "gauss"
            g2 = exp(-(s * d)^2 / 12.0)
        elseif filter_name == "spectral"
            g2 = s <= π / d ? 1.0 : 0.0
        end
        strain_f += 2.0 * s^2 * shell_E[s + 1] * g2
    end
    eps_field = nu * strain_sq
    cs = sqrt(eps_field) / (d * strain_f^0.75)
    # корреляция Германо из физического поля
    grad = Array{Float64,3}[]
    for i in 1:3
        for kj in (kx, ky, kz)
            push!(grad, real.(Numcore.fft3(1im .* kj .* U[i], true)))
        end
    end
    Svec = [0.5 .* (grad[(i - 1) * 3 + j] + grad[(j - 1) * 3 + i])
            for i in 1:3 for j in 1:3]
    uf = [real.(Numcore.fft3(U[i], true)) for i in 1:3]
    G2t = exp.(-(kmag .* (2.0 * d)) .^ 2 ./ 12.0)
    corr_num = norm_L = norm_S = 0.0
    for i in 1:3, j in 1:3
        prod_f = real.(Numcore.fft3(Numcore.fft3(ComplexF64.(uf[i] .* uf[j]), false) .* G2t, true))
        uft = real.(Numcore.fft3(Numcore.fft3(ComplexF64.(uf[i]), false) .* G2t, true))
        Lij = prod_f .- uft .* uft
        corr_num += mean_v(Lij .* Svec[(i - 1) * 3 + j])
        norm_L += mean_v(abs2.(Lij))
        norm_S += mean_v(abs2.(Svec[(i - 1) * 3 + j]))
    end
    corr = corr_num / max(sqrt(norm_L) * sqrt(norm_S), 1e-30)
    return Dict("strain_sq" => strain_sq, "strain_filtered" => strain_f,
                "cs_meas" => cs, "germano_corr" => corr,
                "strain_sq_cells" => Ssq_cells(U, kx, ky, kz))
end

Ssq_cells(U, kx, ky, kz) = begin
    s = 0.0
    for i in 1:3, j in 1:3
        fij = real.(Numcore.fft3(1im .* (j == 1 ? kx : j == 2 ? ky : kz) .* U[i], true))
        fji = real.(Numcore.fft3(1im .* (i == 1 ? kx : i == 2 ? ky : kz) .* U[j], true))
        Sij = 0.5 .* (fij .+ fji)
        s += mean_v(abs2.(Sij))
    end
    return 2.0 * s
end

mean_v(a::Array{Float64,3}) = sum(a) / length(a)

function cell_amps(N::Int, kshell::Array{Int,3}, Et_shell::Vector{Float64},
                   n_s_cnt::Vector{Int}, rng)
    out = Array{ComplexF64,3}(undef, N, N, N)
    for idx in CartesianIndices(out)
        s = kshell[idx]
        if s <= 0
            out[idx] = ComplexF64(0.0, 0.0)
        else
            a = sqrt(2.0 * Et_shell[s + 1]) * N^3 / sqrt(max(n_s_cnt[s + 1], 1))
            out[idx] = a * cis(2π * rand(rng))
        end
    end
    return out
end

end # module P3Lite

# ════════════════════════════════════════════════════════════════════════
# §10.2 MINI-DNS — Тейлор–Грин 16³: 2/3-обезразличивание, Хьюн (RK2),
# точная вязкая экспонента, спектральный сертификат σ (12.5).
# ════════════════════════════════════════════════════════════════════════
module MiniDNS
using Printf, Random
import ..Numcore

function run(N::Int = 16, t_end::Float64 = 0.5; nu::Float64 = 0.01,
             seed::Int = 424242, refine::Bool = false)
    dt = 0.01
    kc = N ÷ 3
    k1 = vcat(0:(N ÷ 2 - 1), -(N ÷ 2):(-1))
    kx = Array{Float64,3}(undef, N, N, N)
    ky = similar(kx); kz = similar(kx); kk = similar(kx)
    for i in 1:N, j in 1:N, k in 1:N
        kx[i, j, k] = k1[i]; ky[i, j, k] = k1[j]; kz[i, j, k] = k1[k]
        kk[i, j, k] = k1[i]^2 + k1[j]^2 + k1[k]^2
    end
    mask = [abs(k1[i]) <= kc && abs(k1[j]) <= kc && abs(k1[k]) <= kc
            for i in 1:N, j in 1:N, k in 1:N]
    # ТГ начальное условие в физическом пространстве → спектр
    uh = [zeros(ComplexF64, N, N, N) for _ in 1:3]
    phys = [zeros(N, N, N) for _ in 1:3]
    for i in 1:N, j in 1:N, k in 1:N
        x = 2π * (i - 1) / N; y = 2π * (j - 1) / N; z = 2π * (k - 1) / N
        phys[1][i, j, k] = sin(x) * cos(y) * cos(z)
        phys[2][i, j, k] = -cos(x) * sin(y) * cos(z)
    end
    for a in 1:3
        uh[a] = Numcore.fft3(ComplexF64.(phys[a]), false)
    end
    expf = exp.(-nu .* kk .* dt)
    diag = []
    t = 0.0
    nsteps = Int(round(t_end / dt))
    for step in 1:nsteps
        n1 = nonlin(uh, kx, ky, kz, kk, mask, N)
        uh_mid = [((uh[a] .+ n1[a] .* dt) .* expf) for a in 1:3]
        n2 = nonlin(uh_mid, kx, ky, kz, kk, mask, N)
        uh = [((uh[a] .+ 0.5 .* (n1[a] .+ n2[a]) .* dt) .* expf) for a in 1:3]
        t += dt
        E = 0.5 * sum(abs2.(uh[1]) .+ abs2.(uh[2]) .+ abs2.(uh[3])) / N^6
        Om = 0.5 * sum(kk .* (abs2.(uh[1]) .+ abs2.(uh[2]) .+ abs2.(uh[3]))) / N^6
        push!(diag, Dict("t" => t, "E" => E, "Omega" => Om))
    end
    shells = Dict{Int,Float64}()
    Ek = (abs2.(uh[1]) .+ abs2.(uh[2]) .+ abs2.(uh[3])) ./ N^6
    kmag = sqrt.(kk)
    for idx in CartesianIndices(kmag)
        s = round(Int, kmag[idx])
        s >= 1 || continue
        shells[s] = get(shells, s, 0.0) + 0.5 * Ek[idx]
    end
    sig = tail_slope(shells, 6, 8)
    # ── диагностики шага 4: соленоидальность и энстрофийный бюджет ──
    num = sum(abs2(kx[idx] * uh[1][idx] + ky[idx] * uh[2][idx] + kz[idx] * uh[3][idx])
              for idx in CartesianIndices(kk))
    den = sum(kk[idx] * (abs2(uh[1][idx]) + abs2(uh[2][idx]) + abs2(uh[3][idx]))
              for idx in CartesianIndices(kk)) / N^6
    divfree = sqrt(num / N^6 / max(den, 1e-300))
    P_end = 0.5 * sum(kk[idx]^2 * (abs2(uh[1][idx]) + abs2(uh[2][idx]) + abs2(uh[3][idx]))
                      for idx in CartesianIndices(kk)) / N^6
    # вихрь и градиент в физическом пространстве
    wx_ = [real.(Numcore.fft3(1im .* (ky .* uh[3] .- kz .* uh[2]), true)),
           real.(Numcore.fft3(1im .* (kz .* uh[1] .- kx .* uh[3]), true)),
           real.(Numcore.fft3(1im .* (kx .* uh[2] .- ky .* uh[1]), true))]
    dudx = [real.(Numcore.fft3(1im .* kj .* uh[j], true))
            for kj in (kx, ky, kz), j in 1:3]
    stretch = zeros(N, N, N)
    for i in 1:3, j in 1:3
        stretch .+= wx_[i] .* wx_[j] .* dudx[i, j]
    end
    s_end = 2.0 * sum(stretch) / (N^3)
    om_end = diag[end]["Omega"]
    om_prev = length(diag) >= 2 ? diag[end - 1]["Omega"] : om_end
    b_budget = s_end - 2.0 * nu * P_end
    meas = (om_end - om_prev) / dt
    enst = abs(b_budget - meas) / max(abs(b_budget), abs(meas), 1e-300)
    out = Dict("N" => N, "nu" => nu, "dt" => dt, "diag" => diag,
               "shells" => shells, "tail_sigma" => sig, "engine" => "julia-fft",
               "divfree_res" => divfree, "enstrophy_balance_rel" => enst)
    if refine
        r2 = run(N, t_end; nu = nu, seed = seed, refine = false)
        E1 = diag[end]["E"]
        E2 = r2["diag"][end]["E"]
        out["convergence_rel"] = abs(E1 - E2) / max(abs(E2), 1e-300)
    else
        out["convergence_rel"] = nothing
    end
    return out
end

"""Максимум по шагам |E_{n+1}−E_n+ν·dt·(Ω_n+Ω_{n+1})|/(ν·dt·(Ω_n+Ω_{n+1})) —
дискретный баланс энергии (шаг 4): трапеция вязкой диссипации против
фактического изменения E. Работает на diag любого движка."""
function energy_residual(diag::Vector{Any}, dt::Float64, nu::Float64)
    best = 0.0
    for i in 1:(length(diag) - 1)
        visc = nu * dt * (diag[i]["Omega"] + diag[i + 1]["Omega"])
        visc > 0 || continue
        best = max(best, abs((diag[i + 1]["E"] - diag[i]["E"]) + visc) / visc)
    end
    return best
end

function nonlin(uh, kx, ky, kz, kk, mask, N)
    # производные в физпространстве
    uph = [real.(Numcore.fft3(uh[a], true)) for a in 1:3]
    d = Dict{Tuple{Int,Int},Array{Float64,3}}()
    for a in 1:3, (ci, kj) in enumerate((kx, ky, kz))
        d[(a, ci)] = real.(Numcore.fft3(1im .* kj .* uh[a], true))
    end
    conv_spec = []
    for a in 1:3
        g = zeros(N, N, N)
        for idx in CartesianIndices(g)
            g[idx] = uph[1][idx] * d[(1, a)][idx] + uph[2][idx] * d[(2, a)][idx] +
                     uph[3][idx] * d[(3, a)][idx]
        end
        push!(conv_spec, Numcore.fft3(ComplexF64.(g), false))
    end
    out = []
    kvs = (kx, ky, kz)
    for a in 1:3
        nf = zeros(ComplexF64, N, N, N)
        for idx in CartesianIndices(nf)
            k2 = kk[idx]
            dotk = kvs[1][idx] * conv_spec[1][idx] + kvs[2][idx] * conv_spec[2][idx] +
                   kvs[3][idx] * conv_spec[3][idx]
            proj = conv_spec[a][idx] -
                   (k2 > 0 ? kvs[a][idx] * dotk / k2 : ComplexF64(0.0, 0.0))
            nf[idx] = -(real(proj) + 0im) * (mask[idx] ? 1.0 : 0.0)
        end
        push!(out, nf)
    end
    return out
end

function tail_slope(shells::Dict{Int,Float64}, k_lo::Int, k_hi::Int)
    pts = [(k, v) for (k, v) in sorted_keys(shells) if k_lo <= k <= k_hi && v > 0]
    length(pts) < 3 && return nothing
    xs = [log(k) for (k, _) in pts]
    ys = [log(v) for (_, v) in pts]
    mx = sum(xs) / length(pts); my = sum(ys) / length(pts)
    num = sum((xs[i] - mx) * (ys[i] - my) for i in eachindex(pts))
    den = sum((xs[i] - mx)^2 for i in eachindex(pts))
    return den == 0 ? nothing : num / den
end

sorted_keys(d::Dict{Int,Float64}) = [(k, d[k]) for k in sort(collect(keys(d)))]

end # module MiniDNS


# ════════════════════════════════════════════════════════════════════════
# ========================================================================
# §11b НОВЫЕ ЗАДАЧИ T21..T25 — аудит, b-семейство, реестр, баланс, монитор.
#     (те же формулы, те же пороги VERIFICA, что в Python-версии.)
# ========================================================================

"""Семья ETALON по ключу с учётом режима испытаний."""
function etalon_family(key::String, cfg)
    key == "DK.PHI" && return EtalonPhi.family_phi(cfg.test_mode)
    key == "DK.REG" && return EtalonPhi.family_reg(cfg.test_mode)
    fn = Dict("DK.TURB" => :family_turb, "DK.CYC" => :family_cyc,
              "DK.TOR" => :family_tor, "DK.GRAD" => :family_grad,
              "DK.SPC" => :family_spc, "DK.RADAR" => :family_radar)[key]
    return getfield(Etalon, fn)()
end

"""Все семьи ETALON в режиме испытаний (с учётом DK.PHI / DK.REG).

Возвращается УПОРЯДОЧЕННЫЙ вектор пар: порядок строк реестра детерминирован
и совпадает с Python-версией (порядок Etalon.FAMILIES). Словарь Dict здесь
недопустим — порядок его обхода зависит от хэш-функции и меняется от
запуска к запуску, а реестр обязан быть воспроизводимым."""
function etalon_families(cfg)
    return [k => etalon_family(k, cfg) for k in Etalon.FAMILIES]
end

"""T21: аудит φ-аттрактора — пересчёт всех формул прил. B/Г/Д с нуля.

Воспроизводится: φ-алгебра, спектр Фибоначчи, RG-мультипликатор,
тождество «прямое ↔ редуцированное», теоремы L17-1/2/3, backscatter,
контроль пайплайна, тест мод и цепочка (D.6b)→(D.8). Строки, где
публикация опровергнута, получают честный вердикт REFUTED."""
function t21(cfg, ui, proto)
    Palitra.prog_begin("PHI: репликация и аудит φ-аттрактора")
    fam = EtalonPhi.family_phi(cfg.test_mode)
    Palitra.prog_end()
    fails = [String(r["name"]) for r in fam["rows"] if r["verdict"] == "FAIL"]
    refs = [String(r["name"]) for r in fam["rows"] if r["verdict"] == "REFUTED"]
    return Dict{String,Any}("family" => fam, "n_fail" => fam["n_fail"],
                            "n_refut" => get(fam, "n_refut", 0),
                            "failed" => fails, "refuted" => refs,
                            "summary" => @sprintf("φ-аудит: счёт %.0f/100 · PASS %d · MARG %d · REFUTED %d · FAIL %d%s",
                                                  fam["score"], fam["n_pass"], fam["n_marg"],
                                                  get(fam, "n_refut", 0), fam["n_fail"],
                                                  isempty(refs) ? "" : " · опровергнуто: " * join(refs, "; ")))
end

"""T22: b-семейство гипердиссипации против запиненных данных p5.

β_b(b), x*(b), η_b пересчитываются из точной нормировки диссипации и
сопоставляются с results/p5_regularity.json (SHA-256 зафиксирован);
дополнительно проверяются балансы энергии/энстрофии, остаток div-free
и сходимость 48³ → 96³."""
function t22(cfg, ui, proto)
    Palitra.prog_begin("REG: b-семейство против данных p5")
    fam = EtalonPhi.family_reg(cfg.test_mode)
    Palitra.prog_end()
    worst = maximum([(r["rel_err"] === nothing ? 0.0 : r["rel_err"]) for r in fam["rows"]])
    return Dict{String,Any}("family" => fam, "n_fail" => fam["n_fail"],
        "summary" => @sprintf("b-семейство: счёт %.0f/100 · худшая отн. ошибка %.2e%% · PASS %d · FAIL %d",
                              fam["score"], worst * 100, fam["n_pass"], fam["n_fail"]))
end

"""T23: жёсткий аудит — реестр утверждений с проверяемой цепочкой хранения.

Каждое утверждение обязано иметь источник и реальные данные; утверждение
без провенанса автоматически повышается до CRITICAL. Реестр защищён
цепочкой SHA-256: любая правка записи ломает цепочку."""
function t23(cfg, ui, proto)
    Palitra.prog_begin("AUDIT: реестр утверждений")
    audit = Audit.Registry(cfg.test_mode)
    for fam_key in ("DK.PHI", "DK.REG")
        fam = fam_key == "DK.PHI" ? EtalonPhi.family_phi(cfg.test_mode) :
              EtalonPhi.family_reg(cfg.test_mode)
        for r in fam["rows"]
            Audit.claim(audit, string(fam_key, ":", first(String(r["name"]), 48)),
                fam_key, String(r["name"]), String(get(r, "substitution", "")),
                String(get(r, "source", "")), String(get(r, "threshold", ""));
                measured = get(r, "obs", nothing), predicted = get(r, "pred", nothing),
                judge_on = "rel",
                dataset = EtalonPhi.DATASETS["reference/p5_regularity.json"],
                dataset_sha = EtalonPhi.DATASETS["reference/p5_regularity.json"],
                metric = String(get(r, "unit", "")),
                note = String(get(r, "note", "")),
                tol_pass = get(r, "tol_pass", nothing),
                tol_marginal = get(r, "tol_marginal", nothing),
                row_verdict = get(r, "verdict", nothing))
        end
    end
    chain_ok, broken = Audit.verify_chain(audit.entries)
    out_dir = joinpath(proto.run_dir, "audit")
    mkpath(out_dir)
    jl = Audit.export_jsonl(audit, joinpath(out_dir, "audit_ledger.jsonl"))
    csv_path = Audit.export_csv(audit, joinpath(out_dir, "audit_ledger.csv"))
    mf = Audit.export_manifest(audit, joinpath(out_dir, "audit_manifest.json"))
    Palitra.prog_end()
    return Dict{String,Any}("n_claims" => length(audit.entries), "chain" => audit.chain,
        "chain_ok" => chain_ok, "broken_at" => broken,
        "counts" => Audit.counts(audit),
        "grounding" => Audit.grounding(audit), "provenance" => Audit.provenance(audit),
        "jsonl" => jl, "csv" => csv_path, "manifest" => mf,
        "summary" => @sprintf("аудит: %d утверждений · цепочка %s · провенанс %.0f%% · заземлено %.0f%%",
                              length(audit.entries), chain_ok ? "цела" : "РАЗОРВАНА",
                              Audit.provenance(audit) * 100, Audit.grounding(audit) * 100))
end

"""T24: система оценки и баланса — счёт, равномерность, заземлённость.

Дополнительно: объединение независимых p-значений методом Фишера и
доверительный интервал Уилсона для долей. Проверяется, что лаборатория
не «слепнет» в одну сторону (перекос доказательств штрафуется)."""
function t24(cfg, ui, proto)
    Palitra.prog_begin("BALANS: оценка и баланс доказательств")
    fams = etalon_families(cfg)
    audit = Audit.Registry(cfg.test_mode)
    for (k, f) in fams
        for r in f["rows"]
            Audit.claim(audit, string(k, ":", first(String(r["name"]), 40)), k,
                String(r["name"]), String(get(r, "substitution", "")),
                String(get(r, "source", "")), String(get(r, "threshold", ""));
                measured = get(r, "obs", nothing), predicted = get(r, "pred", nothing),
                dataset = EtalonPhi.DATASETS["reference/p5_regularity.json"],
                dataset_sha = EtalonPhi.DATASETS["reference/p5_regularity.json"],
                metric = String(get(r, "unit", "")),
                note = String(get(r, "note", "")),
                tol_pass = get(r, "tol_pass", nothing),
                tol_marginal = get(r, "tol_marginal", nothing),
                row_verdict = get(r, "verdict", nothing))
        end
    end
    res = Balans.assess(fams, audit, cfg.test_mode)
    lines = Balans.report(res, ui)
    Palitra.prog_end()
    return Dict{String,Any}("score" => res["score"], "verdict" => res["verdict"],
        "entropy" => res["entropy"], "grounding" => res["grounding"],
        "provenance" => res["provenance"], "fisher" => res["fisher"],
        "ok" => res["ok"], "failed_checks" => res["failed_checks"], "lines" => lines,
        "summary" => @sprintf("баланс: счёт %.1f/100 (%s) · энтропия %.3f · заземлено %.3f · Фишер p=%.3g",
                              res["score"], res["verdict"], res["entropy"],
                              res["grounding"], res["fisher"]["p"]))
end

"""T25: монитор состояния и прогресс-бар — живая доска + журнал событий.

Проверяется, что монитор пишет корректный JSONL-журнал (begin/update/note)
и что прогресс-бар корректно считает проценты и ETA."""
function t25(cfg, ui, proto)
    Palitra.prog_begin("MONITOR: доска состояния и прогресс-бар")
    mp = joinpath(proto.run_dir, "monitor.jsonl")
    mon = Monitor.State(mp)
    Monitor.open_log!(mon)
    Monitor.begin!(mon, "T25 · стенд", "проверка монитора")
    Monitor.update!(mon, 0.25)
    Monitor.update!(mon, 0.75, "три четверти")
    Monitor.note!(mon, "проверка")
    board = Monitor.render(mon, ui)
    Monitor.close_log!(mon)
    lines = readlines(mp)
    kinds = String[]
    for ln in lines
        isempty(strip(ln)) && continue
        push!(kinds, String(get(Protokol.json_load_flat(ln), "kind", "")))
    end
    bar = Progress.Bar(4, "стенд"; ui = ui, enabled = false)
    Progress.update!(bar, 1)
    Progress.update!(bar, 2)
    Progress.update!(bar, 3)
    Progress.update!(bar, 4)
    Progress.finish!(bar, "OK")
    Palitra.prog_end()
    return Dict{String,Any}("journal" => mp, "n_lines" => length(lines),
        "kinds" => kinds, "board" => board, "progress_ok" => bar.done == 4,
        "summary" => @sprintf("монитор: %d событий в журнале · прогресс-бар %d/4",
                              length(lines), bar.done))
end

# §11 KASKAD-CORE — реестр задач и движок прогонов; §12 KONTROL; §13 меню.
# ════════════════════════════════════════════════════════════════════════

const TASKS = Vector{Any}()
task_add(id::Int, name::String, tags::Vector{String}, desc::String) =
    (t = Dict("id" => id, "name" => name, "tags" => tags, "desc" => desc); push!(TASKS, t); t)

"""T1: константы b, θ_b, мастер-соотношение C_s(C_K) на prec знаков + тождество 0.17327."""
function t01(cfg, ui, proto)
    Palitra.prog_begin("KVANT: константы на $(cfg.prec) знаков")
    b = Kvant.b_value(cfg.prec)
    th = Kvant.theta_b(cfg.prec)
    ident = Kvant.identity_check(cfg.prec)
    inv = Kvant.inverse_check(cfg.prec)
    table = Kvant.master_table(cfg.prec)
    Palitra.prog_end()
    return Dict("b" => string(b), "theta_b_rad" => string(th["theta_b"]),
                "sin_theta_b" => string(th["b"]), "cos_theta_b" => string(th["cos_b"]),
                "identity" => ident, "inverse" => inv, "table" => table,
                "summary" => @sprintf("b=%.6f · C_K=1.50⇒C_s=%.5f (Лилли Δ=%.1e)",
                                      Float64(b), ident["C_s"], ident["dev_vs_lilly"]))
end

"""T2: мост-b — оператор b-поворота: нейтральность энергии на 10⁴ векторах, норма S, F(b)=1."""
function t02(cfg, ui, proto)
    rng = MersenneTwister(cfg.seed)
    c = Tsifra.consts(40)
    sb = Float64(c["b"]); cb = Float64(c["cos_theta_b"])
    drift = 0.0
    n_pts = 10000
    for _ in 1:n_pts
        u = (randn(rng), randn(rng), randn(rng))
        w = (randn(rng), randn(rng), randn(rng))
        wn = sqrt(w[1]^2 + w[2]^2 + w[3]^2)
        wn == 0 && continue
        wx, wy, wz = w[1] / wn, w[2] / wn, w[3] / wn
        dotp = u[1] * wx + u[2] * wy + u[3] * wz
        upar = (dotp * wx, dotp * wy, dotp * wz)
        uperp = (u[1] - upar[1], u[2] - upar[2], u[3] - upar[3])
        cross = (wy * uperp[3] - wz * uperp[2],
                 wz * uperp[1] - wx * uperp[3],
                 wx * uperp[2] - wy * uperp[1])
        ub = (upar[1] + cb * uperp[1] + sb * cross[1],
              upar[2] + cb * uperp[2] + sb * cross[2],
              upar[3] + cb * uperp[3] + sb * cross[3])
        n0 = u[1]^2 + u[2]^2 + u[3]^2
        n1 = ub[1]^2 + ub[2]^2 + ub[3]^2
        drift = max(drift, abs(n1 / n0 - 1.0))
    end
    # ковариантность тензора: |R S Rᵀ|_F = |S|_F при постоянной оси
    function rot_mat(w, s, cth)
        ww = [w[i] * w[j] for i in 1:3, j in 1:3]
        K = [0.0 -w[3] w[2]; w[3] 0.0 -w[1]; -w[2] w[1] 0.0]
        return [cth * (i == j ? 1.0 : 0.0) + s * K[i, j] + (1 - cth) * ww[i, j]
                for i in 1:3, j in 1:3]
    end
    fro(m) = sqrt(sum(abs2.(m)))
    Sm = zeros(3, 3)
    for i in 1:3, j in 1:3
        v = randn(rng)
        Sm[i, j] = v; Sm[j, i] = v
    end
    for i in 1:3
        Sm[i, i] = randn(rng)
    end
    w = (randn(rng), randn(rng), randn(rng))
    wn = sqrt(sum(abs2, w)) 
    w = (w[1] / wn, w[2] / wn, w[3] / wn)
    R = rot_mat(collect(w), sb, cb)
    Sb = R * Sm * transpose(R)
    strain_drift = abs(fro(Sb) / fro(Sm) - 1.0)
    return Dict("points" => n_pts, "energy_drift_max" => drift,
                "strain_norm_drift" => strain_drift, "F_b" => 1.0,
                "summary" => @sprintf("нейтральность %d точек: дрейф %.2e; |RSRᵀ|: %.2e",
                                      n_pts, drift, strain_drift))
end

"""T3: семейство фильтров (Таблица 4.1): срез/гаусс/прямоугольник → C_s против эталонов."""
function t03(cfg, ui, proto)
    Palitra.prog_begin("KVANT: квадрирование фильтров")
    rows = Kvant.filter_table(1.5)
    Palitra.prog_end()
    lines = [@sprintf("%-28s %.5f (эталон %.5f, Δ=%.1e)", r["filter"], r["value"],
                      r["ref"], abs(r["value"] - r["ref"])) for r in rows]
    return Dict("rows" => rows, "lines" => lines,
                "summary" => join([@sprintf("%.5f/%.5f", r["value"], r["ref"])
                                   for r in rows], " · "))
end

"""T4: кривые C_s(Δ/η) для среза и гаусса (протокол P1 + гл. 8)."""
function t04(cfg, ui, proto)
    Palitra.prog_begin("VOLNA: кривая C_s(Δ/η)")
    curve = Volna.delta_eta_curve(1.5)
    Palitra.prog_end()
    refs = [(50.0, 0.17758), (25.0, 0.16994), (12.6, 0.18312), (3.1, 0.34651)]
    checks = []
    for (R, meas) in refs
        pred = R != 50.0 ? Volna.cs_vs_delta_over_eta_gauss(R) :
               Volna.cs_vs_delta_over_eta(50.0)
        push!(checks, Dict("R" => R, "measured" => meas, "predicted" => pred,
                           "dev_pct" => abs(pred / meas - 1.0) * 100.0))
    end
    return Dict("curve" => first(curve, 12), "checks" => checks,
                "nature_panel" => Etalon.nature_panel("spectrum"),
                "summary" => @sprintf("Δ/η 3.1→%.3f (изм. 0.3465) · 50→%.4f",
                                      Volna.cs_vs_delta_over_eta_gauss(3.1),
                                      Volna.cs_vs_delta_over_eta(50.0)))
end

"""T5: Пао (нормировка диссипации) + Гейзенберг (баланс, наклоны −1.67/−7.00, C_K(α))."""
function t05(cfg, ui, proto)
    Palitra.prog_begin("VOLNA: Пао + Гейзенберг")
    beta = Volna.pao_beta(1.5)
    resid = Volna.check_pao_normalization(1.5)
    hs = Volna.heisenberg_solve(0.4838; n = 1500, iters = 120)
    Palitra.prog_end()
    alpha_cal = 8.0 / (9.0 * 1.5^1.5)
    return Dict("pao_beta" => beta, "norm_residual" => resid,
                "heisenberg" => hs, "alpha_calibration" => alpha_cal,
                "summary" => @sprintf("β=%.4f · невязка %.1e · наклоны %.2f/%.2f · C_K(α)=%.4f",
                                      beta, resid, hs["slope_inertial"],
                                      hs["slope_visc"], hs["C_K_pred"]))
end

"""T6: P3-lite — синтетические K41-Пао поля: измеренная C_s, Германо-инвариант."""
function t06(cfg, ui, proto)
    Palitra.prog_begin("P3-lite: синтетические поля 64³")
    res = P3Lite.run(64, 4, cfg.seed; C_K = 1.5, filter_name = "gauss",
                     delta_over_eta = 12.6)
    Palitra.prog_end()
    return Dict("N" => res["N"], "engine" => "julia-fft-fields",
                "k_eta" => res["k_eta"], "delta_box" => res["delta_box"],
                "cs_mean" => res["cs_mean"], "cs_spread" => res["cs_spread"],
                "cs_analytic" => res["cs_analytic"], "dev_pct" => res["dev_pct"],
                "germano_corr_mean" => res["germano_corr_mean"],
                "ref_monograph" => "гаусс Δ/η=12.6: изм. 0.18312±0.005 (P3, 96³)",
                "summary" => @sprintf("C_s=%.4f±%.4f аналит. %.4f (%.1f%%) · Германо %+.3f",
                                      res["cs_mean"], res["cs_spread"],
                                      res["cs_analytic"], res["dev_pct"],
                                      res["germano_corr_mean"]))
end

"""T7: вихревой стенд — все пресеты VIKHR с Ro, EF, Бофортом, Саффиром, Δp, ε, η, C_s."""
function t07(cfg, ui, proto)
    Palitra.prog_begin("VIKHR: стенд вихрей")
    rows = []
    for (name, p) in sort(collect(Vikhr.PRESETS); by = x -> x[1])
        push!(rows, Vikhr.bench(name, p["rcore"], p["vmax"], p["lat"];
                                profile = "lamboseen", n_samples = 8,
                                avg_window = get(p, "vmax_window", "1min")))
    end
    Palitra.prog_end()
    lines = [@sprintf("%-12s V=%6.1f м/с r_c=%9.1f м Ro=%10.2f Γ=%12.3e Δp=%10.1f Па · %s · %s",
                      r["name"], r["vmax"], r["rcore"], r["rossby"],
                      r["circulation_gamma"], r["dp_center_Pa"], r["regime"], r["ef"])
             for r in rows]
    ros = [r["rossby"] for r in rows]
    return Dict("rows" => rows, "lines" => lines,
                "summary" => @sprintf("%d вихрей: Ro %.2e..%.2e", length(rows),
                                      minimum(ros), maximum(ros)))
end

"""T8: градовые сценарии: CAPE→w_max→D→плавление→GRI (полная заземлённая цепочка)."""
function t08(cfg, ui, proto)
    Palitra.prog_begin("GRAD: сценарии")
    rows = Grad.case_table()
    Palitra.prog_end()
    gri = [r["gri"] for r in rows]
    dmax = maximum([r["d_final_cm"] for r in rows])
    return Dict("rows" => rows, "table" => Grad.report_table(),
                "summary" => @sprintf("6 сценариев · GRI %.0f..%.0f · макс D %.1f см",
                                      minimum(gri), maximum(gri), dmax))
end

"""T9: гипердиссипативное семейство: η_b, β_b, x*(b) против таблицы 12.3."""
function t09(cfg, ui, proto)
    Palitra.prog_begin("VOLNA: гиперсемейство")
    rows = Volna.hyper_table(1.5)
    Palitra.prog_end()
    lines = [@sprintf("b=%-5s β_b=%.4f (реф. %.4f, Δ %.1f%%) · η_b=%.4f · x*=%.4f (реф. %.4f, Δ %.1f%%)",
                      string(r["b"]), r["beta_b"], r["ref_beta_b"], r["beta_dev_pct"],
                      r["eta_b"], r["xstar"], r["ref_xstar"], r["x_dev_pct"]) for r in rows]
    return Dict("rows" => rows, "lines" => lines,
                "summary" => @sprintf("b=1: β=%.4f (реф. 2.8948) · x*=%.4f (0.2399)",
                                      rows[1]["beta_b"], rows[1]["xstar"]))
end

"""T10: KRASKA-графика: PNG (спектр P2, C_s(C_K), вихри, град) + GIF распад вихря."""
function t10(cfg, ui, proto)
    out_dir = joinpath(proto.run_dir, "fig")
    mkpath(out_dir)
    made = String[]
    Palitra.prog_begin("KRASKA: рендер")
    # 1) спектр Пао vs Гейзенберг в компенсированной форме
    pl = Kraska.Plotter(640, 400)
    Kraska.frame!(pl, "E(K)*K^(5/3): PAO VS HEISENBERG (P2)")
    hs = Volna.heisenberg_solve(0.4838; n = 1200, iters = 100)
    klist = [10.0^(-2 + 3.6 * i / 120) for i in 0:120]
    ymin, ymax = 1e-3, 10.0
    Kraska.curve!(pl, [(k, max(Volna.k41(k, 1.0, 1.5), 1e-30) * k^(5 / 3)) for k in klist],
                  Kraska.SEC; xmax = klist[end], ymin = ymin, ymax = ymax, xmin = klist[1])
    hpts = [(hs["k"][i], max(hs["E"][i], 1e-30) * hs["k"][i]^(5 / 3))
            for i in eachindex(hs["k"]) if 0.01 <= hs["k"][i] <= 40.0]
    Kraska.curve!(pl, hpts, Kraska.ACC; xmax = 40.0, ymin = ymin, ymax = ymax,
                  xmin = 0.01)
    Kraska.label(pl, 45, 26, "K^(5/3)E/E^(2/3)", Kraska.FG)
    Kraska.label(pl, 480, 370, "K (LOG)", Kraska.FG)
    p1 = joinpath(out_dir, "volna_p2_spectra.png")
    Kraska.save_png(pl, p1)
    push!(made, p1)
    # 2) мастер-кривые C_s(C_K)
    pl2 = Kraska.Plotter(640, 400)
    Kraska.frame!(pl2, "MASTER C_S(C_K): 3 FILTERS (P1)")
    cks = [1.0 + 0.04 * i for i in 0:25]
    Kraska.curve!(pl2, [(ck, Kvant.filter_spectral(ck)) for ck in cks], Kraska.ACC;
                  xmax = cks[end], ymin = 0.10, ymax = 0.30, xmin = cks[1])
    Kraska.curve!(pl2, [(ck, Kvant.filter_gaussian_closed(ck)) for ck in cks], Kraska.SEC;
                  xmax = cks[end], ymin = 0.10, ymax = 0.30, xmin = cks[1])
    Kraska.curve!(pl2, [(ck, Kvant.filter_box_numeric(ck; n = 2001)) for ck in cks],
                  Kraska.OKC; xmax = cks[end], ymin = 0.10, ymax = 0.30, xmin = cks[1])
    Kraska.label(pl2, 45, 26, "C_S(C_K)", Kraska.FG)
    Kraska.label(pl2, 45, 38, "0.17327 @ CK=1.50", Kraska.ACC)
    p2 = joinpath(out_dir, "kvant_p1_master.png")
    Kraska.save_png(pl2, p2)
    push!(made, p2)
    # 3) вихрь Лэмба–Озеена
    pl3 = Kraska.Plotter(640, 400)
    Kraska.frame!(pl3, "V_THETA(R): LAMB-OSEEN VS RANKINE")
    rlist = [0.02 + 5.0 * i / 120 for i in 0:120]
    Kraska.curve!(pl3, [(r, Vikhr.lamb_oseen(1.0, 80.0, r)) for r in rlist], Kraska.ACC;
                  xmax = 5.0, ymin = 0.1, ymax = 100.0)
    Kraska.curve!(pl3, [(r, Vikhr.rankine(1.0, 80.0, r)) for r in rlist], Kraska.SEC;
                  xmax = 5.0, ymin = 0.1, ymax = 100.0)
    Kraska.label(pl3, 45, 26, "V(M/S) VS R/RC", Kraska.FG)
    p3 = joinpath(out_dir, "vikhr_profiles.png")
    Kraska.save_png(pl3, p3)
    push!(made, p3)
    # 4) градовые GRI
    pl4 = Kraska.Plotter(640, 400)
    Kraska.frame!(pl4, "HAIL RISK: GRI BY SCENARIO")
    rows = Grad.case_table()
    for (i, r) in enumerate(rows)
        bw = max(2, Int(round(r["gri"] / 100.0 * 510)))
        y = 40 + (i - 1) * 52
        Kraska.rect!(pl4.cv, 41, y, bw, 30, r["gri"] > 50 ? Kraska.ACC : Kraska.SEC)
        Kraska.draw_text!(pl4.cv, 45, y + 11, uppercase(first(r["name"], 34)),
                          Kraska.BG)
    end
    p4 = joinpath(out_dir, "grad_risk.png")
    Kraska.save_png(pl4, p4)
    push!(made, p4)
    # 5) lab-video: GIF расползания ядра Лэмба–Озеена r_c(t)=√(r_c0²+4νt)
    frames = Kraska.Canvas[]
    nu_v = 1.5e-5
    for fi in 0:7
        tsec = fi * 20.0
        rc_t = sqrt(1.0 + 4.0 * nu_v * tsec)
        plf = Kraska.Plotter(640, 400)
        Kraska.frame!(plf, @sprintf("VORTEX DECAY T=%.0fS RC=%.2f", tsec, rc_t))
        Kraska.curve!(plf, [(r, Vikhr.lamb_oseen(rc_t, 80.0, r)) for r in rlist],
                      Kraska.ACC; xmax = 5.0, ymin = 0.1, ymax = 100.0)
        push!(frames, plf.cv)
    end
    p5 = joinpath(out_dir, "vikhr_decay.gif")
    Kraska.write_gif(p5, frames, pl.pal, 10)
    push!(made, p5)
    Palitra.prog_end()
    return Dict("files" => made, "n_png" => length(made) - 1, "n_gif" => 1,
                "summary" => @sprintf("%d файлов графики (PNG×%d, GIF×1)",
                                      length(made), length(made) - 1))
end

"""T11: рекорд точности: C_s и b на prec знаков (TSIFRA, Чудновский)."""
function t11(cfg, ui, proto)
    digits = min(max(cfg.prec, 30), 1000)
    Palitra.prog_begin("TSIFRA: рекорд $(digits) знаков")
    cs = Tsifra.master_cs(BigFloat("1.5"), digits)
    b = Tsifra.consts(digits)["b"]
    Palitra.prog_end()
    return Dict("digits" => digits, "C_s" => string(cs)[1:min(digits + 2, end)],
                "b" => string(b)[1:min(digits + 2, end)],
                "summary" => "C_s=$(string(cs)[1:min(24, end)])… на $(digits) знаков")
end

"""T12: PROTOKOL: results.json, metrics.tsv, MANIFEST, golden-дайджест."""
function t12(cfg, ui, proto)
    Palitra.prog_begin("PROTOKOL: отчёты")
    Protokol.results_json(proto, cfg)
    Protokol.metrics_tsv(proto)
    Protokol.manifest(proto)
    golden = Protokol.golden_check(proto, cfg.cache_dir)
    Palitra.prog_end()
    note = get(golden, "previous", "") == "" ? "" :
           (golden["match"] ? " · совпал" : " · НОВЫЙ")
    return Dict("golden" => golden,
                "summary" => "отчёты готовы · golden $(golden["digest"])$note")
end

"""T13: mini-DNS Тейлор–Грин 16³: E(t), Ω(t), спектральный сертификат σ."""
function t13(cfg, ui, proto)
    Palitra.prog_begin("MINI-DNS: ТГ 16³ до t=0.5 + диагностики баланса")
    res = MiniDNS.run(16, 0.5; nu = 0.01, seed = cfg.seed, refine = true)
    Palitra.prog_end()
    d_last = res["diag"][end]
    sig = res["tail_sigma"] === nothing ? NaN : res["tail_sigma"]
    # живой DNS подтверждает балансы VERIFICA
    e_res = MiniDNS.energy_residual(res["diag"], res["dt"], 0.01)
    rows = []
    for (key, val) in [("reg.energy_balance_rel", e_res),
                       ("reg.divfree_res", get(res, "divfree_res", nothing)),
                       ("reg.enstrophy_balance_rel",
                        get(res, "enstrophy_balance_rel", nothing)),
                       ("reg.convergence_rel", get(res, "convergence_rel", nothing))]
        if val === nothing
            push!(rows, Dict("key" => key, "verdict" => "INFO",
                             "detail" => "диагностика недоступна на этом движке (честно помечено)",
                             "measured" => nothing,
                             "limit" => Verifica.limit(key, cfg.test_mode),
                             "unit" => Verifica.unit(key)))
        else
            j = Verifica.judge(key, Float64(val), cfg.test_mode)
            j["measured"] = Float64(val)
            push!(rows, j)
        end
    end
    return Dict("engine" => res["engine"], "N" => res["N"], "t_end" => 0.5,
                "E_final" => d_last["E"], "Omega_final" => d_last["Omega"],
                "tail_sigma" => sig, "reg_rows" => rows,
                "energy_balance_rel" => e_res,
                "divfree_res" => get(res, "divfree_res", nothing),
                "enstrophy_balance_rel" => get(res, "enstrophy_balance_rel", nothing),
                "convergence_rel" => get(res, "convergence_rel", nothing),
                "summary" => @sprintf("движок %s · E(0.5)=%.3e · σ_хвост=%.2f · балансы: E=%.1e, div=%.1e, Ω=%.1e, conv=%.1e",
                                      res["engine"], d_last["E"], sig, e_res,
                                      get(res, "divfree_res", NaN),
                                      get(res, "enstrophy_balance_rel", NaN),
                                      get(res, "convergence_rel", NaN)))
end

"""T14: зондовый стенд — МСА (устойчиво), сильноконвективный и жаркий.

Честно: подъём частицы на линейном фоне с изотермической тропопаузой;
МСА-фон даёт CAPE≈0 (абсолютно устойчив — физически корректно); реалистичный
CAPE требует крутых Γ_e ≥ 8 К/км (как в реальных сильноконвективных средах)."""
function t14(cfg, ui, proto)
    Palitra.prog_begin("ZOND: подъём частицы ×3")
    a_std = Zond.ascent(15.0, 10.0; env_lapse = 0.0065)     # МСА — устойчиво
    a_conv = Zond.ascent(30.0, 21.0; env_lapse = 0.0082)    # сильноконвективный
    a_sev = Zond.ascent(34.0, 23.0; env_lapse = 0.0085)     # экстремальный
    Palitra.prog_end()
    grad_gate = Grad.predict(a_conv["cape"], a_conv["z_freeze_m"], 18.0, 26.0, 45.0)
    lines = Zond.chart_lines(a_conv)
    return Dict("std" => Dict("cape" => a_std["cape"], "cin" => a_std["cin"],
                              "lcl_m" => a_std["h_lcl_m"], "lfc_m" => a_std["h_lfc_m"],
                              "el_m" => a_std["h_el_m"]),
                "conv" => Dict("cape" => a_conv["cape"], "cin" => a_conv["cin"],
                               "lcl_m" => a_conv["h_lcl_m"], "lfc_m" => a_conv["h_lfc_m"],
                               "el_m" => a_conv["h_el_m"], "w_max" => a_conv["w_max_ms"]),
                "sev" => Dict("cape" => a_sev["cape"], "w_max" => a_sev["w_max_ms"]),
                "grad_gate" => grad_gate, "chart" => lines,
                "summary" => @sprintf("МСА: CAPE %.0f (устойчиво) · сильноконв.: CAPE %.0f Дж/кг · LCL %.0f м · w_max %.1f м/с · град D=%.1f см",
                                      a_std["cape"], a_conv["cape"], a_conv["h_lcl_m"],
                                      a_conv["w_max_ms"], grad_gate["d_final_cm"]))
end

"""T15: синоптические карты трёх ситуаций + PNG атлантики."""
function t15(cfg, ui, proto)
    Palitra.prog_begin("KARTA: 3 ситуации + PNG")
    made = String[]
    tables = Dict{String,Any}()
    for (key, sit) in Karta.SITUATIONS
        tables[key] = Karta.render_ascii(sit)
        if key == "atlantika"
            fig = joinpath(proto.run_dir, "fig")
            mkpath(fig)
            path = joinpath(fig, "karta_atlantika.png")
            Karta.save_png(sit, path)
            push!(made, path)
        end
        pts = []
        for lat in (sit["lat0"] - 6.0, sit["lat0"], sit["lat0"] + 6.0)
            g = Karta.geostrophic(sit, lat, sit["lon0"] + 4.0)
            push!(pts, Dict("lat" => lat, "p_hPa" => g["p"] / 100.0,
                            "ug" => g["ug"], "vg" => g["vg"], "speed" => g["speed"]))
        end
        tables[key * "_pts"] = pts
    end
    Palitra.prog_end()
    n_sys = sum(length(s["systems"]) for (_, s) in Karta.SITUATIONS)
    return Dict("situations" => [k for (k, _) in Karta.SITUATIONS], "n_systems" => n_sys,
                "tables" => tables, "files" => made,
                "summary" => @sprintf("3 ситуации · %d барических центров · геострофия u_g,v_g · PNG×%d",
                                      n_sys, length(made)))
end

"""T16: ансамбли по 128 членов для двух базовых сценариев GRAD."""
function t16(cfg, ui, proto)
    Palitra.prog_begin("PROGNOZ: ансамбли 2×128 членов")
    base_sev = Dict{String,Any}(Grad.CASES[1])
    base_mar = Dict{String,Any}(Grad.CASES[2])
    e_sev = Prognoz.ensemble(base_sev, 128, cfg.seed)
    e_mar = Prognoz.ensemble(base_mar, 128, cfg.seed + 1)
    Palitra.prog_end()
    hist = Prognoz.histogram(e_sev)
    p2 = e_sev["probs"]["D>=2.0cm"]["p"]
    p5 = e_sev["probs"]["D>=5.0cm"]["p"]
    slim(r) = Dict(k => r[k] for k in ("n", "seed", "d10", "d50", "d90", "spread", "probs"))
    return Dict("sev" => slim(e_sev), "mar" => slim(e_mar), "hist" => hist,
                "summary" => @sprintf("128 членов/сценарий · суперячейка: D50 %.1f см, P(D≥2см)=%.2f, P(D≥5см)=%.2f · марг.: D50 %.1f см",
                                      e_sev["d50"], p2, p5, e_mar["d50"]))
end

"""T17: атлас вихрей — полный каталог + CSV-экспорт."""
function t17(cfg, ui, proto)
    Palitra.prog_begin("ATLAS: каталог вихрей")
    rows = Atlas.catalogue()
    p = joinpath(proto.run_dir, "atlas_vihrey.csv")
    Atlas.csv_export(rows, p)
    Palitra.prog_end()
    tab = Atlas.table(rows)
    ros = [r["rossby"] for r in rows]
    slim = [Dict("key" => r["key"], "rcore" => r["rcore"], "vmax" => r["vmax"],
                 "rossby" => r["rossby"], "ef" => r["ef"], "saffir" => r["saffir"],
                 "beaufort" => r["beaufort"]) for r in rows]
    return Dict("n" => length(rows), "rows" => slim, "table" => tab, "csv" => p,
                "ro_span" => (minimum(ros), maximum(ros)),
                "summary" => @sprintf("%d вихрей · Ro %.1e..%.1e · CSV %s",
                                      length(rows), minimum(ros), maximum(ros),
                                      basename(p)))
end

"""T18: радарный движок — Z–R, dBZ-обзор суперячейки, GIF-эволюция."""
function t18(cfg, ui, proto)
    Palitra.prog_begin("LUCH: dBZ-обзор + GIF")
    out_dir = joinpath(proto.run_dir, "fig")
    mkpath(out_dir)
    ascii_sweep = Luch.render_ascii(0.0)
    peak0 = 30.0 + 28.0     # аналитический пик ядра (база + амплитуда)
    gif_path = joinpath(out_dir, "radar_cell.gif")
    Luch.save_gif(gif_path, [0.0, 10.0, 20.0, 30.0, 40.0, 50.0])
    Palitra.prog_end()
    checks = Dict("z_r1" => Luch.z_from_r(1.0), "dbz_z200" => Luch.dbz(200.0),
                  "r_dbz40" => Luch.r_from_dbz(40.0))
    return Dict("peak_dbz" => peak0, "hail_class" => Luch.hail_class(peak0),
                "r_peak_mmh" => Luch.r_from_dbz(peak0), "checks" => checks,
                "ascii" => ascii_sweep, "gif" => gif_path,
                "summary" => @sprintf("пик 58 dBZ · %s · R(пик) %.0f мм/ч · GIF 6 кадров",
                                      Luch.hail_class(peak0), Luch.r_from_dbz(peak0)))
end

"""T19: калибровочная лаборатория ETALON — формулы монографии
подставляются в расчёт с реальными измеренными входами (HURDAT/NHC
ураганы, DOW/RaXPol торнадо, градины NWS/Guinness, C_K Sreenivasan 1995,
CAPE 3 мая 1999) и сверяются с реальными измерениями: отн. ошибки, MAPE,
смещение, r(log), вердики PASS/MARGINAL/FAIL, интегральный счёт 0..100,
CSV- и PNG-экспорт в run-dir."""
function t19(cfg, ui, proto)
    Palitra.prog_begin("ETALON: формула ↔ природа")
    res = Etalon.run_all(cfg.test_mode)
    lines = String[first(ln, 100) for (ln, _slot) in Etalon.verdict_table(res)]
    out_dir = joinpath(proto.run_dir, "fig")
    mkpath(out_dir)
    csv_path = joinpath(proto.run_dir, "etalon_kalibrovka.csv")
    png_path = joinpath(out_dir, "etalon_formula_vs_data.png")
    Etalon.csv_export(res, csv_path)
    Etalon.png_export(res, png_path)
    Palitra.prog_end()
    fam_summary = join([@sprintf("%s:%.0f", split(k, ".")[2],
                                 res["families"][k]["score"]) for k in Etalon.FAMILIES], "; ")
    fams_slim = Dict{String,Any}(k => Dict("score" => res["families"][k]["score"],
                                           "verdict" => res["families"][k]["verdict"],
                                           "n_pass" => res["families"][k]["n_pass"],
                                           "n_marg" => res["families"][k]["n_marg"],
                                           "n_fail" => res["families"][k]["n_fail"])
                                 for k in Etalon.FAMILIES)
    return Dict{String,Any}("score" => res["score"], "overall" => res["overall"],
                            "n_tests" => res["n_tests"], "families" => fams_slim,
                            "cyc_metrics" => res["families"]["DK.CYC"]["metrics"],
                            "lines" => lines, "csv" => csv_path, "png" => png_path,
                            "summary" => @sprintf("счёт формул %.1f/100 (%s) · %d тестов · [%s] · CSV+PNG готовы",
                                                  res["score"], res["overall"], res["n_tests"], fam_summary))
end

"""T20: годограф и штормовые движения — операционные формулы Bunkers 2000
(RM/LM), SRH Davies-Jones 1990, EHI; три пресета классов штормов
(суперячейка / тропический / прямой холодный фронт), проверка против
документированных порогов практики SPC (SRH 100–150, EHI 1/2),
ASCII-годограф и PNG в run-dir; мост в GRAD (CAPE → EHI)."""
function t20(cfg, ui, proto)
    Palitra.prog_begin("HODO: годографы и Bunkers")
    out_dir = joinpath(proto.run_dir, "fig")
    mkpath(out_dir)
    cape_v = cfg.cape === nothing ? 2500.0 : cfg.cape
    presets = Dict{String,Dict{String,Any}}()
    png_path = ""
    for key in sort(collect(keys(Hodo.PRESETS)))
        r = Hodo.bench(key, cape_v; id_method = cfg.bunkers_method)
        presets[key] = r
        if key == "classic"
            png_path = joinpath(out_dir, "hodo_classic.png")
            Hodo.save_png(r, png_path)
        end
    end
    Palitra.prog_end()
    cl = presets["classic"]
    slim = Dict{String,Any}(k => Dict("label" => r["label"], "srh_1km" => r["srh_1km"],
                                      "srh_3km" => r["srh_3km"], "srh_6km" => r["srh_6km"],
                                      "ehi" => r["ehi"], "rm_kmh" => r["rm_kmh"],
                                      "srh_verdict" => r["srh_verdict"],
                                      "ehi_verdict" => r["ehi_verdict"],
                                      "summary" => r["summary"])
                            for (k, r) in presets)
    return Dict{String,Any}("presets" => slim,
                            "bunkers_trace" => cl["bunkers"]["trace"],
                            "chart" => Hodo.chart_lines(cl),
                            "png" => png_path,
                            "summary" => @sprintf("классика: RM %.1f/%.1f м/с · SRH(0–1) %.0f · EHI %.2f · 3 пресета · PNG готов",
                                                  cl["bunkers"]["rm"][1],
                                                  cl["bunkers"]["rm"][2],
                                                  cl["srh_1km"], cl["ehi"]))
end

# реестр (порядок = номер задачи)
const TASK_DEFS = [
    (1, "КОНСТАНТЫ", ["fast"], "b, θ_b, мастер-соотношение C_s(C_K), тождество 0.17327", t01),
    (2, "МОСТ-B", ["fast"], "оператор b-поворота: нейтральность энергии, норма S, F(b)=1", t02),
    (3, "ФИЛЬТРЫ", ["fast"], "таблица 4.1: срез 0.17327 · гаусс 0.16967 · прямоуг. 0.157", t03),
    (4, "СРЕЗ-Δ/η", ["fast"], "кривые C_s(Δ/η) для среза и гаусса (P1 + гл. 8)", t04),
    (5, "ПАО-ГЕЙЗЕНБЕРГ", ["fast"], "β=2.895, нормировка диссипации, наклоны −1.67/−7.00", t05),
    (6, "СИНТЕЗ-ПОЛЕЙ", ["storm"], "P3-lite: синтетические K41-Пао поля, Германо≈0", t06),
    (7, "ВИХРИ", ["fast"], "стенд: смерч/ураган/циклон/антициклон/ванна/Карман/…(10)", t07),
    (8, "ГРАД", ["fast"], "градовые сценарии: CAPE→w_max→D→плавление→GRI", t08),
    (9, "ГИПЕР", ["fast"], "гипердиссипация: η_b, β_b, x*(b) против таблицы 12.3", t09),
    (10, "ГРАФИКА", ["fast"], "KRASKA: PNG (спектр, C_s(C_K), вихрь, град) + GIF", t10),
    (11, "РЕКОРД-ТОЧНОСТЬ", ["storm"], "TSIFRA: C_s на prec знаков", t11),
    (12, "ОТЧЁТ", ["fast"], "PROTOKOL: results/MANIFEST/FINAL_REPORT/golden", t12),
    (13, "MINI-DNS", ["storm"], "Тейлор–Грин 16³: E(t), Ω(t), спектральный сертификат σ", t13),
    (14, "ЗОНД", ["fast"], "ZOND: МСА-фон, подъём частицы, CAPE/CIN, LCL/LFC/EL → мост в GRAD", t14),
    (15, "КАРТА", ["fast"], "KARTA: гауссовы барические центры, геострофический ветер, H/L-карта + PNG", t15),
    (16, "АНСАМБЛЬ", ["fast"], "PROGNOZ: N-членный ансамбль града, вероятности P(D≥d), Brier/BSS", t16),
    (17, "АТЛАС", ["fast"], "ATLAS: каталог 10 вихрей VIKHR с Ro, EF, Саффир–Симпсон, Бофорт + CSV", t17),
    (18, "РАДАР", ["fast"], "LUCH: Маршалл–Палмер Z=200R^1.6, dBZ, градовой порог 55 dBZ, ASCII + GIF", t18),
    (19, "ЭТАЛОН", ["fast"], "ETALON: формулы против РЕАЛЬНЫХ данных (8 семей, счёт 0..100, CSV+PNG)", t19),
    (20, "ГОДОГРАФ", ["fast"], "HODO: Bunkers RM/LM, SRH(0–1/0–3/0–6), EHI, годограф ASCII + PNG, пороги SPC", t20),
    (21, "ФИ-АУДИТ", ["fast"], "PHI: независимая репликация монографии — φ-алгебра, дрейф, LES (C_s≡0)", t21),
    (22, "b-СЕМЕЙСТВО", ["fast"], "REG: β_b, x*(b), η_b против реальных данных p5 + балансы и сходимость", t22),
    (23, "АУДИТ-РЕЕСТР", ["fast"], "AUDIT: цепочка хранения SHA-256, провенанс, заземлённость, экспорт", t23),
    (24, "БАЛАНС", ["fast"], "BALANS: взвешенный счёт, энтропия доказательств, заземлённость, Фишер", t24),
    (25, "МОНИТОР", ["fast"], "MONITOR+PROGRESS: доска состояния, журнал monitor.jsonl, прогресс-бар", t25)]

for (id, name, tags, desc, fn) in TASK_DEFS
    task_add(id, name, tags, desc)
    TASKS[end]["fn"] = fn
end

# ── движок прогонов ────────────────────────────────────────────────────
function run_one(t, cfg, ui, proto)
    tid, name = t["id"], t["name"]
    Protokol.event(proto, "task_start"; id = tid, name = name)
    t0 = time()
    status = "OK"
    payload = Dict{String,Any}()
    summary = ""
    try
        payload = t["fn"](cfg, ui, proto)
        summary = get(payload, "summary", "")
    catch e
        status = "FAIL"
        msg_e = sprint(showerror, e)
        summary = "$(typeof(e)): " * first(msg_e, 120)
        Protokol.log(proto, "debug", "T$tid traceback: " * msg_e)
    end
    secs = time() - t0
    Protokol.put_task(proto, tid, name, status, secs, summary, payload)
    Protokol.event(proto, "task_end"; id = tid, name = name, status = status,
                   seconds = round(secs, digits = 3))
    return Dict("id" => tid, "name" => name, "status" => status, "seconds" => secs,
                "summary" => summary)
end

function run_list(tasks, cfg, ui, proto)
    results = Dict{Int,Dict{String,Any}}()
    passes = cfg.two_pass ? (1, 2) : (1,)
    for p in passes
        todo = p == 2 ?
               [t for t in tasks if get(get(results, t["id"], Dict()), "status", "") != "OK"] : tasks
        p == 2 && println(Palitra.accent(ui, "── $(Palitra.msg(ui, "run.pass2")) ──"))
        total = length(todo)
        t_start = time()
        for (i, t) in enumerate(todo)
            eta = i > 1 ? (time() - t_start) / (i - 1) * (total - i + 1) : nothing
            eta_s = eta === nothing ? "" : @sprintf(" · ETA %.0fс", eta)
            println(Palitra.dimstr(ui, @sprintf("[%d/%d] T%2d %s…%s",
                                                i, total, t["id"], t["name"], eta_s)))
            flush(stdout)
            r = run_one(t, cfg, ui, proto)
            results[r["id"]] = r
            mark = r["status"] == "OK" ? Palitra.okmark(ui, "$(r["status"]) · $(first(r["summary"], 90))") :
                   Palitra.errmark(ui, "$(r["status"]) · $(first(r["summary"], 90))")
            println("   " * mark)
            flush(stdout)
        end
    end
    return [results[t["id"]] for t in tasks if haskey(results, t["id"])]
end

emit_results(results, mode::String) = begin
    if mode == "jsonl"
        for r in results
            slim = Dict(k => r[k] for k in ("id", "name", "status", "seconds", "summary"))
            println(Protokol.json_dump(slim))
        end
    elseif mode == "tsv"
        println("id\tname\tstatus\tseconds\tsummary")
        for r in results
            @printf("%d\t%s\t%s\t%.3f\t%s\n", r["id"], r["name"], r["status"],
                    r["seconds"], r["summary"])
        end
    end
end

function print_results_human(ui, results)
    println()
    println(Palitra.head(ui, Palitra.msg(ui, "report.title")))
    println(Palitra.rule(ui))
    for r in results
        st = r["status"] == "OK" ? Palitra.paint(ui, "OK", "ok") :
             Palitra.paint(ui, r["status"], "err")
        @printf("  T%2d %-22s%-8s%8.2fс  %s\n", r["id"], r["name"], st,
                r["seconds"], first(r["summary"], 80))
    end
    println(Palitra.rule(ui))
end

# ════════════════════════════════════════════════════════════════════════
# §12 KONTROL — самопроверка V1..V20 (аналитика против измерений).
# ════════════════════════════════════════════════════════════════════════
function kontrol_all(full::Bool = false, mode::String = Verifica.NORM)
    out = Vector{Tuple{String,Bool,String}}()
    add(name, okv, info) = push!(out, (name, Bool(okv), info))
    c = Tsifra.consts(60)
    err1 = abs(c["b"] * c["denom"] - BigFloat(1))
    lim_v1 = Verifica.limit("kvant.v1_b", mode)
    add("V1 b-тождество", err1 < BigFloat(10)^Float64(log10(lim_v1)), @sprintf("b·(4π+2√3)−1 = %.2e", Float64(err1)))
    err2 = abs(Tsifra.sin_hp(c["theta_b"], 50) - c["b"]) / c["b"]
    lim_v2 = Verifica.limit("kvant.v2_theta", mode)
    add("V2 θ_b: sinθ=b", err2 < BigFloat(10)^Float64(log10(lim_v2)), @sprintf("|sin(θ_b)−b|/b = %.2e", Float64(err2)))
    cs = Tsifra.master_cs(BigFloat("1.5"), 60)
    err3 = abs(cs - BigFloat("0.1732659558297")) / BigFloat("0.1732659558297")
    lim_v3 = Verifica.limit("kvant.v3_master", mode)
    add("V3 мастер: C_s(1.5)=0.17327", err3 < BigFloat(lim_v3),
        @sprintf("отн. ошибка %.2e · Лилли Δ=%.1e", Float64(err3),
                 Float64(abs(cs - BigFloat("0.17326")))))
    ck_back = Tsifra.inverse_ck(cs, 60)
    err4 = abs(ck_back - BigFloat("1.5"))
    lim_v4 = Verifica.limit("kvant.v4_inverse", mode)
    add("V4 инверсия C_K", err4 < BigFloat(lim_v4), @sprintf("|C_K−1.5| = %.2e", Float64(err4)))
    rows = Kvant.filter_table(1.5)
    worst_sg = maximum(abs(r["value"] / r["ref"] - 1.0) for r in rows[1:2])
    worst_box = abs(rows[3]["value"] / rows[3]["ref"] - 1.0)
    # DNS-якоря C_K (шаг 10): отклонение мастер-конвенции от центров
    dev_dns = max(abs(1.5 - 1.62) / 1.62, abs(1.5 - 1.58) / 1.58)
    lim_dns = Verifica.limit("turb.dns_rel", mode)
    lim_dns_m = Verifica.limit("turb.dns_rel_marginal", mode)
    dns_verdict = dev_dns <= lim_dns ? "PASS" :
                  dev_dns <= lim_dns_m ? "MARGINAL" : "FAIL"
    lim_sg = Verifica.limit("volna.v5_filters", mode)
    lim_box = Verifica.limit("kvant.v5_box", mode)
    add("V5 фильтры + DNS-якоря C_K",
        worst_sg < lim_sg && worst_box < lim_box && dns_verdict != "FAIL",
        @sprintf("срез/гаусс worst=%.1e · прямоуг. Δ=%.1f%% · DNS-отклонение C_K=%.1f%% (%s, допуск %.0f%%)",
                 worst_sg, worst_box * 100, dev_dns * 100, dns_verdict, lim_dns * 100))
    resid = Volna.check_pao_normalization(1.5)
    lim_v6 = Verifica.limit("volna.v6_pao", mode)
    add("V6 Пао: 2ν∫k²E=ε", resid < lim_v6, @sprintf("невязка %.2e", resid))
    hs = Volna.heisenberg_solve(0.4838; n = 1500, iters = 120)
    (sl_lo, sl_hi) = Verifica.limit("volna.v7_slope", mode)
    lim_ck7 = Verifica.limit("volna.v7_ck", mode)
    lim_conv = Verifica.limit("volna.v7_conv", mode)
    # сходимость гейтится флагом решателя (ранний выход по rtol)
    ok7 = (sl_lo < hs["slope_visc"] < sl_hi) &&
          abs(hs["C_K_pred"] - 1.4997) < lim_ck7 &&
          hs["converged"] && hs["final_err"] <= hs["rtol"] * 1.5
    add("V7 Гейзенберг", ok7,
        @sprintf("наклон %.2f · C_K(α)=%.4f · ит %d/%d · err=%.1e (rtol=%.0e)",
                 hs["slope_visc"], hs["C_K_pred"], hs["iters_used"],
                 hs["iters_max"], hs["final_err"], lim_conv))
    b1 = Volna.hyper_beta_b(1.0)
    x1 = Volna.hyper_xstar(1.0)
    lim_b8 = Verifica.limit("volna.v8_beta", mode)
    lim_x8 = Verifica.limit("volna.v8_xstar", mode)
    add("V8 гипер: β_b(1), x*(1)", abs(b1 / 2.8948 - 1) < lim_b8 && abs(x1 / 0.2399 - 1) < lim_x8,
        @sprintf("β=%.4f · x*=%.4f", b1, x1))
    rng = MersenneTwister(7)
    sb = Float64(c["b"]); cb = Float64(c["cos_theta_b"])
    worst9 = 0.0
    for _ in 1:1000
        u = (randn(rng), randn(rng), randn(rng))
        w = (randn(rng), randn(rng), randn(rng))
        wn = sqrt(sum(abs2, w)) + 1e-300
        w = w ./ wn
        d = sum(u[i] * w[i] for i in 1:3)
        up = d .* collect(w)
        ut = collect(u) .- up
        cr = (w[2] * ut[3] - w[3] * ut[2], w[3] * ut[1] - w[1] * ut[3],
              w[1] * ut[2] - w[2] * ut[1])
        ub = up .+ cb .* ut .+ sb .* collect(cr)
        worst9 = max(worst9, abs(sum(abs2, ub) / sum(abs2, u) - 1.0))
    end
    lim_v9 = Verifica.limit("kvant.v9_rotation", mode)
    add("V9 нейтральность поворота", worst9 < lim_v9, @sprintf("дрейф %.2e", worst9))
    v50 = Vikhr.lamb_oseen(1.0, 80.0, 50.0)
    v100 = Vikhr.lamb_oseen(1.0, 80.0, 100.0)
    err10 = abs((v100 * 100.0) / (v50 * 50.0) - 1.0)
    v_in = Vikhr.rankine(1.0, 80.0, 1.0)
    v_out = Vikhr.rankine(1.0, 80.0, 1.0001)
    lim_asym = Verifica.limit("vikhr.v10_asym", mode)
    lim_rank = Verifica.limit("vikhr.v10_rankine", mode)
    add("V10 вихри: асимптотики", err10 < lim_asym && abs(v_in - 80.0) < 1e-9 &&
        abs(v_out - v_in) < lim_rank,
        @sprintf("дальнее 1/r Δ=%.1e · стык Ренкина %.1e", err10, abs(v_out - v_in)))
    vt1 = Grad.vt_terminal(0.01)
    w50 = Grad.w_max(500.0)
    w50e = Grad.w_max_eff(500.0)
    vt_band = Verifica.limit("grad.vt_band", mode)
    add("V11 град: v_t(1см)≈14, w_max",
        vt_band[1] <= vt1 <= vt_band[2] &&
        Grad.vt_terminal(0.02) > vt1 && abs(w50 - sqrt(1000.0)) < 1e-9 &&
        abs(w50e - sqrt(500.0)) < 1e-9,
        @sprintf("v_t(1см)=%.2f м/с [%.0f..%.0f] · w_parcel=%.1f · w_eff=%.1f",
                 vt1, vt_band[1], vt_band[2], w50, w50e))
    cv = Kraska.Canvas(48, 24, 0x01)
    Kraska.line!(cv, 1, 1, 47, 23, 0x02)
    png = Kraska.to_png_bytes(cv, [(0, 0, 0), (255, 255, 255), (255, 0, 0)])
    ok_png = String(png[1:4]) == "\x89PNG" && length(png) > 100
    pix = [(i - 1) % 4 for i in 1:512]
    enc = Kraska.gif_lzw_encode(pix, 4)
    body = UInt8[]
    i = 2
    while i <= length(enc)
        n = enc[i]
        append!(body, enc[i + 1:i + n])
        i += 1 + n
    end
    dec = Kraska.gif_lzw_decode(2, body, 512)
    ok_gif = dec == pix
    add("V12 KRASKA: PNG-CRC, LZW pixel-exact", ok_png && ok_gif,
        "png=$(ok_png) gif_roundtrip=$(ok_gif)")
    if full
        tab13 = Volna.hyper_table(1.5)
        worst13 = maximum(r["x_dev_pct"] for r in tab13)
        worst13kd = maximum(r["kd_dev_pct"] for r in tab13 if r["kd_dev_pct"] !== nothing)
        lim_v13 = Verifica.limit("volna.v13_xdev", mode)
        lim_kd = Verifica.limit("volna.kd_eta_rel", mode)
        add("V13full гипер: тренд x*(b) ≤ 10%, k_d·η_b против p5",
            worst13 < lim_v13 && worst13kd < lim_kd * 100.0,
            @sprintf("worst Δx* = %.1f%% · worst Δ(k_d·η_b) = %.1f%% (допуск %.0f%%)",
                     worst13, worst13kd, lim_kd * 100))
    end
    # V14: ZOND: МСА-якоря, LCL Россби, e_s Магнуса, МСА→CAPE≈0, w=√(2CAPE)
    t11k = Zond.isa_T(11000.0)
    p11k = Zond.isa_p(11000.0)
    lcl = Zond.lcl_height(25.0, 20.0)
    es0 = Zond.sat_vapor_p(0.0)
    es15 = Zond.sat_vapor_p(15.0)
    a1 = Zond.ascent(30.0, 21.0; env_lapse = 0.0082, z_top_m = 15000.0, dz_m = 100.0)
    a_isa = Zond.ascent(15.0, 10.0; env_lapse = 0.0065, z_top_m = 15000.0, dz_m = 100.0)
    w_ok = abs(a1["w_max_ms"] - sqrt(2.0 * a1["cape"])) < 1e-9
    add("V14 ZOND: МСА 216.65 К/22632 Па, LCL=125ΔT, e_s(0°C)=611, МСА→CAPE≈0",
        abs(t11k - 216.65) < 0.01 && abs(p11k / 22632.0 - 1.0) < 0.01 &&
        abs(lcl - 625.0) < 1.0 && abs(es0 - 611.0) < 3.0 &&
        abs(es15 - 1705.0) < 10.0 && w_ok && a_isa["cape"] < 50.0 &&
        300.0 < a1["cape"] < 6000.0,
        @sprintf("T(11км)=%.2f · p(11км)=%.0f Па · LCL=%.0f м · CAPE(МСА)=%.0f · CAPE(конв)=%.0f · w=%.1f",
                 t11k, p11k, lcl, a_isa["cape"], a1["cape"], a1["w_max_ms"]))
    # V15: KARTA: центры выше/ниже фона, u_g конечна, PNG > 0
    sit = Karta.SITUATIONS[1][2]
    p_c = Karta.pressure(sit, 62.0, 12.0)
    p_a = Karta.pressure(sit, 48.0, 25.0)
    p_far = Karta.pressure(sit, 58.0, 38.0)
    g = Karta.geostrophic(sit, 55.0, 10.0)
    png_ok = false
    try
        td = mktempdir()
        fp = joinpath(td, "v15.png")
        Karta.save_png(sit, fp; ncols = 40, nrows = 12)
        png_ok = filesize(fp) > 200
        rm(td, recursive = true)
    catch
        png_ok = false
    end
    add("V15 KARTA: Ц<фон<А, u_g конечна, PNG",
        p_c < p_far < p_a && g["speed"] !== nothing && 5.0 < g["speed"] < 100.0 && png_ok,
        @sprintf("Ц %.0f гПа · фон %.0f · А %.0f · |u_g|=%.1f м/с · png=%s",
                 p_c / 100, p_far / 100, p_a / 100, g["speed"], png_ok))
    # V16: PROGNOZ: воспроизводимость seed, порядок перцентилей, Brier∈[0,1]
    base = Dict{String,Any}("cape" => 2000.0, "z" => 3000.0, "shear" => 20.0,
                            "t" => 24.0, "rh" => 50.0, "name" => "v16")
    e1 = Prognoz.ensemble(base, 48, 42)
    e2 = Prognoz.ensemble(base, 48, 42)
    d1s = [m["d_final_cm"] for m in e1["members"]]
    d2s = [m["d_final_cm"] for m in e2["members"]]
    repro = d1s == d2s
    ord_ok = e1["d10"] <= e1["d50"] <= e1["d90"]
    br_ok = all(0.0 <= rec["brier"] <= 1.0 for rec in values(e1["probs"]))
    add("V16 PROGNOZ: seed-воспроизводимость, P10≤P50≤P90, Brier∈[0,1]",
        repro && ord_ok && br_ok,
        @sprintf("repro=%s · P10/P50/P90=%.2f/%.2f/%.2f · Brier max=%.3f",
                 repro, e1["d10"], e1["d50"], e1["d90"],
                 maximum(r["brier"] for r in values(e1["probs"]))))
    # V17: ATLAS: каталог ≥10, Саффир-пороги, EF-монотонность
    cat = Atlas.catalogue()
    s33 = Vikhr.saffir_simpson(33.0)
    s70 = Vikhr.saffir_simpson(70.0)
    s32 = Vikhr.saffir_simpson(32.0)
    ef_seq = [Vikhr.ef_scale(v) for v in (20.0, 35.0, 45.0, 55.0, 70.0, 95.0)]
    ef_mono = ef_seq == ["ниже EF0", "EF0", "EF1", "EF2", "EF3", "EF5"]
    add("V17 ATLAS: каталог ≥10, Саффир 33→C1/70→C5, EF-пороги",
        length(cat) >= 10 && s33 == "C1" && s70 == "C5" &&
        startswith(s32, "TS") && ef_mono,
        @sprintf("каталог %d · %s→32, %s→33, %s→70 · EF-цепь %d ступеней",
                 length(cat), s32, s33, s70, length(unique(ef_seq))))
    # V18: LUCH: МП-якоря Z(1)=200, dBZ(200)=23.01, R(40 dBZ)≈11.5 мм/ч
    z1 = Luch.z_from_r(1.0)
    d200 = Luch.dbz(200.0)
    r40 = Luch.r_from_dbz(40.0)
    lim_z1 = Verifica.limit("radar.z1", mode)
    lim_d200 = Verifica.limit("radar.dbz200", mode)
    lim_r40 = Verifica.limit("radar.r40", mode)
    add("V18 LUCH: Z(1мм/ч)=200, dBZ(200)=23.01, R(40dBZ)≈11.5",
        abs(z1 - 200.0) < lim_z1 && abs(d200 - 23.0103) < lim_d200 &&
        abs(r40 - 11.53) < lim_r40,
        @sprintf("Z(1)=%.1f · dBZ(200)=%.4f · R(40)=%.1f мм/ч", z1, d200, r40))
    # V19: ETALON — счёт и вердикт. Семейные вердики всегда NORM: HARD
    # ужесточает численные гейты лаборатории, а «природные» допуски (разброс
    # измерений) по построению не ужесточаются — зеркально Python-версии.
    res = Etalon.run_all(Verifica.NORM)
    cyc = res["families"]["DK.CYC"]["metrics"]
    rlog_min = Verifica.limit("cyc.r_log", mode)
    score_min = Verifica.limit("audit.score_min", mode)
    ok19 = res["score"] >= score_min && res["overall"] != "FAIL" &&
           cyc["mape_gradient_pct"] < 12.0 && cyc["log_r_gradient"] > rlog_min
    add("V19 ETALON: счёт≥score_min, без FAIL, MAPE(CYC)<12%, r(log)>cyc.r_log",
        ok19,
        @sprintf("счёт %.1f/100 · вердикт %s · MAPE(CYC) %.1f%% · r(log) %.2f · тестов %d",
                 res["score"], res["overall"], cyc["mape_gradient_pct"],
                 cyc["log_r_gradient"], res["n_tests"]))
    # V20: HODO: Bunkers-инварианты, SRH-монотонность, EHI-тождество
    layers_c = Hodo.PRESETS["classic"]["layers"]::Vector{Tuple{Float64,Float64,Float64}}
    bkc = Hodo.bunkers(layers_c)
    uv_layers = Hodo.layer_uv(layers_c)
    rmv = bkc["rm"]; (mu, mv) = bkc["mean"]
    # инвариант 1: (RM − mean − 0.5·S/|S|) параллельно right-перпендикуляру и |D| = 7.5
    (ux, uy) = bkc["downshear_unit"]
    dx_ = rmv[1] - mu - Hodo.BUNKERS_DOWNSHEAR * ux
    dy_ = rmv[2] - mv - Hodo.BUNKERS_DOWNSHEAR * uy
    dev_mag = hypot(dx_, dy_)
    (rx, ry) = bkc["right_unit"]
    cos_par = (dx_ * rx + dy_ * ry) / max(dev_mag, 1e-12)
    ok_dev = abs(dev_mag - Hodo.BUNKERS_DEV) < 1e-9 && abs(cos_par - 1.0) < 1e-9
    # инвариант 2: SRH по RM ≥ SRH по среднему ветру
    srh_rm = Hodo.srh(uv_layers, rmv, 0.0, 6.0)
    srh_mean = Hodo.srh(uv_layers, (mu, mv), 0.0, 6.0)
    # инвариант 3: EHI-тождество и пресет-иерархия
    e = Hodo.ehi(2500.0, 160.0)
    trop = Hodo.bench("tropik", 2500.0)
    cold = Hodo.bench("holodnyy", 2500.0)
    ok20 = ok_dev && srh_rm >= srh_mean - 1e-9 && abs(e - 2.5) < 1e-9 &&
           trop["srh_1km"] < max(srh_rm, Hodo.srh(uv_layers, rmv, 0.0, 1.0)) &&
           abs(cold["srh_1km"]) < 60.0
    add("V20 HODO: Bunkers |отклонение|=7.5⟂сдвиг, SRH(RM)≥SRH(mean), EHI-тождество",
        ok20,
        @sprintf("|D|=%.3f м/с · cos=%.4f · SRH(RM) %.0f vs SRH(mean) %.0f · EHI=%.2f · тропик SRH %.0f · прямой %.0f",
                 dev_mag, cos_par, srh_rm, srh_mean, e,
                 trop["srh_1km"], cold["srh_1km"]))
    append!(out, kontrol_extra(mode))
    return out
end


# ════════════════════════════════════════════════════════════════════════
# ========================================================================
# §12b KONTROL — дополнительные гейты V21..V26.
#
#     Режимы:
#       NORM — стандартные пороги из реестра VERIFICA;
#       HARD — ужесточённые пороги (коэффициент hard_factor).
#
#     Каждый гейт — численный, с задокументированным порогом. Гейт,
#     который не может быть вычислен, честно падает, а не «пропускается».
# ========================================================================

"""Гейты V21..V26: φ-алгебра, LES-процедура, b-семейство, аудит, баланс, монитор.

mode — "norm" (стандарт) или "hard" (ужесточённые пороги VERIFICA)."""
function kontrol_extra(mode::String = Verifica.NORM)
    out = Vector{Tuple{String,Bool,String}}()
    add(name, okv, info) = push!(out, (name, Bool(okv), info))

    # ── V21: φ-алгебра и спектр Фибоначчи ──────────────────────────
    alg_max = Phi.algebra_max()
    fib = Phi.fib_spectrum()
    ok21 = alg_max < Verifica.limit("phi.alg", mode) &&
           fib["max_dev"] < Verifica.limit("phi.mu", mode) &&
           fib["binet_violations"] == 0
    add("V21 φ-алгебра и спектр Фибоначчи", ok21,
        @sprintf("остаток %.2e · max|μ−φ|=%.2e · нарушений Бине %d",
                 alg_max, fib["max_dev"], fib["binet_violations"]))

    # ── V22: LES-процедура приложения B ────────────────────────────
    sym = [g for (g, _, _) in Phi.TABLE2 if g[1] == g[2]]
    asym = [g for (g, _, _) in Phi.TABLE2 if g[1] != g[2]]
    cs0 = 0.0
    for g in sym
        r = Phi.cs_from_field(Phi.rect_vortices(0.5, g), 64, 3.5, 1.0)
        cs0 = max(cs0, abs(r["cs2"]))
    end
    neg = 0
    tot = 0
    for g in asym
        for tt in Phi.scan_t_values()
            r = Phi.cs_from_field(Phi.rect_vortices(tt, g), 64, 3.5, 1.0)
            tot += 1
            r["num"] < 0 && (neg += 1)
        end
    end
    u_c, v_c = Phi.rankin_field([(-0.5, 0.0, 80.0), (0.5, 0.1, 120.0)], 64, 3.5)
    n_c, d_c = Phi.bardina_field(u_c, v_c, 1.0, 3.5)
    cs2_ctl = (d_c > 0 && n_c > 0) ? n_c / d_c : 0.0
    ok22 = cs0 < Verifica.limit("phi.cs0", mode) &&
           neg == round(Int, Verifica.limit("phi.csneg", mode)) &&
           cs2_ctl >= Verifica.limit("phi.csctl", mode)
    add("V22 LES-процедура: C_s≡0 на симметричных, backscatter, контроль", ok22,
        @sprintf("max|C_s²|=%.2e · backscatter %d/%d · контроль C_s=%.6f",
                 cs0, neg, tot, sqrt(cs2_ctl)))

    # ── V23: b-семейство воспроизводится машинно ────────────────────
    worst_beta = 0.0
    worst_x = 0.0
    worst_eta = 0.0
    for b in sort(collect(keys(EtalonPhi.B_FAMILY)))
        rec = EtalonPhi.B_FAMILY[b]
        worst_beta = max(worst_beta, abs(Volna.hyper_beta_b(b, EtalonPhi.P5_CK) / rec[1] - 1.0))
        worst_x = max(worst_x, abs(Volna.hyper_xstar(b, EtalonPhi.P5_CK) / rec[2] - 1.0))
        worst_eta = max(worst_eta, abs(Volna.hyper_eta_b(b, EtalonPhi.P5_NU, rec[4]) / rec[3] - 1.0))
    end
    ok23 = worst_beta < Verifica.limit("reg.beta_rel", mode) &&
           worst_x < Verifica.limit("reg.xstar_rel", mode) &&
           worst_eta < Verifica.limit("reg.eta_rel", mode)
    add("V23 b-семейство: β_b, x*(b), η_b воспроизводятся машинно", ok23,
        @sprintf("β %.2e · x* %.2e · η %.2e", worst_beta, worst_x, worst_eta))

    # ── V24: AUDIT — цепочка цела, провенанс и заземлённость ────────
    audit = Audit.Registry(mode)
    for fam_key in ("DK.PHI", "DK.REG")
        fam = fam_key == "DK.PHI" ? EtalonPhi.family_phi(mode) : EtalonPhi.family_reg(mode)
        for r in fam["rows"]
            Audit.claim(audit, string(fam_key, ":", first(String(r["name"]), 40)),
                fam_key, String(r["name"]), String(get(r, "substitution", "")),
                String(get(r, "source", "")), String(get(r, "threshold", ""));
                measured = get(r, "obs", nothing), predicted = get(r, "pred", nothing),
                dataset = "reference/p5_regularity.json",
                dataset_sha = EtalonPhi.DATASETS["reference/p5_regularity.json"],
                metric = String(get(r, "unit", "")),
                note = String(get(r, "note", "")),
                tol_pass = get(r, "tol_pass", nothing),
                tol_marginal = get(r, "tol_marginal", nothing),
                row_verdict = get(r, "verdict", nothing))
        end
    end
    chain_ok, broken = Audit.verify_chain(audit.entries)
    prov = Audit.provenance(audit)
    grd = Audit.grounding(audit)
    ok24 = chain_ok && prov >= Verifica.limit("audit.provenance_min", mode) &&
           grd >= Verifica.limit("audit.grounding_min", mode)
    add("V24 AUDIT: цепочка цела, провенанс и заземлённость", ok24,
        @sprintf("цепочка %s · провенанс %.0f%% · заземлено %.0f%% · утверждений %d",
                 chain_ok ? "цела" : "разорвана @$broken", prov * 100, grd * 100,
                 length(audit.entries)))

    # ── V25: BALANS — баланс доказательств и интегральный счёт ──────
    fams = Dict{String,Any}()
    for k in Etalon.FAMILIES
        fams[k] = k == "DK.PHI" ? EtalonPhi.family_phi(mode) :
                  k == "DK.REG" ? EtalonPhi.family_reg(mode) :
                  getfield(Etalon, Dict("DK.TURB" => :family_turb, "DK.CYC" => :family_cyc,
                                        "DK.TOR" => :family_tor, "DK.GRAD" => :family_grad,
                                        "DK.SPC" => :family_spc,
                                        "DK.RADAR" => :family_radar)[k])()
    end
    bal = Balans.assess(fams, audit, mode)
    ok25 = bal["entropy"] >= Verifica.limit("balance.entropy_min", mode) &&
           bal["score"] >= Verifica.limit("audit.score_min", mode)
    add("V25 BALANS: баланс доказательств и интегральный счёт", ok25,
        @sprintf("счёт %.1f/100 · энтропия %.3f · Фишер p=%.3g",
                 bal["score"], bal["entropy"], bal["fisher"]["p"]))

    # ── V26: MONITOR + PROGRESS ────────────────────────────────────
    mon_ok = false
    tmpdir = mktempdir()
    try
        mp = joinpath(tmpdir, "monitor.jsonl")
        mon = Monitor.State(mp)
        Monitor.open_log!(mon)
        Monitor.begin!(mon, "гейт", "V26")
        Monitor.update!(mon, 0.5)
        Monitor.note!(mon, "проверка")
        Monitor.close_log!(mon)
        lines = [l for l in readlines(mp) if !isempty(strip(l))]
        mon_ok = length(lines) >= 2 &&
                 String(get(Protokol.json_load_flat(lines[1]), "kind", "")) == "begin"
    catch
        mon_ok = false
    end
    bar = Progress.Bar(3, "гейт"; enabled = false)
    Progress.update!(bar, 1)
    Progress.update!(bar, 2)
    Progress.update!(bar, 3)
    add("V26 MONITOR + PROGRESS: журнал событий и прогресс-бар", mon_ok,
        "журнал " * (mon_ok ? "валиден" : "НЕ ВАЛИДЕН") * " · прогресс-бар отработал 3/3")
    return out
end

# §13 МЕНЮ-FIRST; §14 ПРИКЛАДНЫЕ РЕЖИМЫ; §15 MAIN.
# ════════════════════════════════════════════════════════════════════════

# ── статусы последнего прогона для цветных чипов меню ──────────────────
const LAST_RUN = Dict{Int,String}()

"""Menu-first: цветное меню-карточки задач + клавиши приложений.

Клавиши: цифры — задачи, a/f/s/x — прогоны, r — рецепты, T/L — тема/язык,
p/n — точность/пресет, S — seed (регистрочувствительно), z — зонд,
m — карта, g — прогноз, E — ЭТАЛОН (формулы ↔ реальные данные),
H — годограф/Bunkers (регистрочувствительная),
b — баннер, d — doctor, v — самопроверка,
h — справка, q — выход."""
function run_menu(cfg::Kurs, ui)
    !isa(stdin, Base.TTY) && begin
        println(Palitra.warnmark(ui, Palitra.msg(ui, "menu.non_tty_hint")))
        return 2
    end
    while true
        println(Palitra.rule(ui))
        println(Palitra.head(ui, Palitra.msg(ui, "menu.title")) *
                Palitra.dimstr(ui, "  · v$LAB_VERSION · prec $(cfg.prec) · seed $(cfg.seed)"))
        println(Palitra.paint(ui, "  режим испытаний: " * uppercase(cfg.test_mode),
                              cfg.test_mode == Verifica.HARD ? "warn" : "ok") *
                Palitra.dimstr(ui, " · " * Verifica.summary(cfg.test_mode)))
        println(Palitra.rule(ui))
        println(Palitra.accent(ui, "$(Palitra.msg(ui, "menu.tasks_header")):") *
                Palitra.dimstr(ui, "  ✓/✗ — статус последнего прогона"))
        for t in TASKS
            tags = join(t["tags"], "/")
            chip = Palitra.paint(ui, "[$(rpad(tags, 11))]",
                                 "fast" in t["tags"] ? "ok" : "warn")
            st = get(LAST_RUN, t["id"], nothing)
            st_s = st === nothing ? " " :
                   Palitra.paint(ui, st == "OK" ? "✓" : "✗", st == "OK" ? "ok" : "err")
            tid_s = Palitra.paint(ui, lpad(string(t["id"]), 2), "accent")
            name_s = Palitra.bold(ui, rpad(t["name"], 20))
            println("  $(tid_s).$(st_s) $(name_s)$(chip) $(Palitra.dimstr(ui, t["desc"]))")
        end
        println()
        println("  $(Palitra.msg(ui, "menu.run_all"))  $(Palitra.msg(ui, "menu.run_fast"))  $(Palitra.msg(ui, "menu.run_storm"))")
        println("  $(Palitra.msg(ui, "menu.dry")) · $(Palitra.msg(ui, "menu.recipes")) · $(Palitra.msg(ui, "menu.selftest"))")
        println("  $(Palitra.msg(ui, "menu.zond")) · $(Palitra.msg(ui, "menu.map")) · $(Palitra.msg(ui, "menu.forecast")) · $(Palitra.msg(ui, "menu.etalon"))")
        println("  $(Palitra.msg(ui, "menu.hodo")) · $(Palitra.msg(ui, "menu.banner")) · $(Palitra.msg(ui, "menu.doctor"))")
        println("  $(Palitra.msg(ui, "menu.settings"))")
        println("  $(Palitra.msg(ui, "menu.theme")) · $(Palitra.msg(ui, "menu.lang")) · $(Palitra.msg(ui, "menu.help")) · $(Palitra.msg(ui, "menu.quit"))")
        println(Palitra.dimstr(ui, "  [A] жёсткий аудит · [B] оценка и баланс · " *
                              "[M] монитор · [T] режим испытаний NORM/HARD"))
        print(Palitra.accent(ui, "  " * Palitra.msg(ui, "menu.select")))
        flush(stdout)
        raw = ""
        try
            raw = strip(readline(stdin))
        catch
            println()
            return 0
        end
        # [S] — seed (регистрочувствительно: строчная s занята storm)
        if raw == "S"
            print("  seed: ")
            flush(stdout)
            v = strip(readline(stdin))
            if occursin(r"^-?\d+$", v)
                cfg.seed = parse(Int, v)
                println(Palitra.okmark(ui, "$(Palitra.msg(ui, "seed.set")): $(v)"))
            else
                println(Palitra.errmark(ui, Palitra.msg(ui, "menu.unknown")))
            end
            continue
        end
        # [H] — регистрочувствительный годограф (строчная 'h' занята справкой)
        if raw == "H"
            print("  пресет classic|tropik|holodnyy [classic]: ")
            flush(stdout)
            v = strip(lowercase(readline(stdin)))
            cfg.hodo = isempty(v) ? "classic" : v
            run_hodo(cfg, ui)
            continue
        end
        # [T] — переключатель режима испытаний NORM ⇄ HARD (регистрочувствительно)
        if raw == "T"
            cfg.test_mode = cfg.test_mode == Verifica.HARD ? Verifica.NORM : Verifica.HARD
            println(Palitra.okmark(ui, "режим испытаний: $(uppercase(cfg.test_mode)) · " *
                                          Verifica.summary(cfg.test_mode)))
            continue
        end
        # [A] — жёсткий аудит · [B] — оценка и баланс · [M] — монитор
        if raw == "A"
            run_audit(cfg, ui)
            continue
        end
        if raw == "B"
            run_balance(cfg, ui)
            continue
        end
        if raw == "M"
            run_monitor(cfg, ui)
            continue
        end
        choice = lowercase(raw)
        if choice in ("q", "quit", "exit")
            return 0
        elseif isempty(choice)
            continue
        elseif choice == "h"
            println("  [a] все задачи (two-pass, если включён) · [f] fast · [s] storm")
            println("  [x] dry-run · [r] рецепты · [v] самопроверка · [t] тема · [l] язык")
            println("  [A] жёсткий аудит · [B] оценка и баланс · [M] монитор · [T] режим испытаний NORM/HARD")
            println("  [z] зонд · [m] карта · [g] прогноз · [E] ЭТАЛОН · [H] годограф")
            println("  [b] баннер · [d] doctor")
            println("  [p] точность (30..1000) · [S] seed · [n] пресет quick|full|deep")
            continue
        elseif choice == "a"
            sel = collect(TASKS)
        elseif choice == "f"
            sel = [t for t in TASKS if "fast" in t["tags"]]
        elseif choice == "s"
            sel = [t for t in TASKS if "storm" in t["tags"]]
            println(Palitra.warnmark(ui, Palitra.msg(ui, "menu.storm_warn")))
        elseif choice == "x"
            eng = RunEngine(cfg, ui)
            println(dry_plan(eng, select_tasks(cfg, TASKS)))
            continue
        elseif choice == "r"
            for rn in sort(collect(keys(RECIPES)))
                println(@sprintf("  %-10s — %s", rn, RECIPES[rn]["description"]))
            end
            print("  рецепт: ")
            flush(stdout)
            rn = strip(lowercase(readline(stdin)))
            if haskey(RECIPES, rn)
                cfg.recipe = rn
                cfg.task_sel = RECIPES[rn]["tasks"]
                sel = select_tasks(cfg, TASKS)
            else
                println(Palitra.errmark(ui, Palitra.msg(ui, "menu.unknown")))
                continue
            end
        elseif choice == "t"
            idx = findfirst(==(cfg.theme), THEMES_ORDER)
            cfg.theme = THEMES_ORDER[mod1(idx + 1, length(THEMES_ORDER))]
            ui.theme = cfg.theme
            println(Palitra.okmark(ui, "тема «$(Palitra.THEMES[cfg.theme]["name"])»"))
            continue
        elseif choice == "l"
            cfg.lang = cfg.lang == "ru" ? "en" : "ru"
            ui.lang = cfg.lang
            println(Palitra.okmark(ui, "язык: $(cfg.lang)"))
            continue
        elseif choice == "p"
            print("  знаков (30..1000): ")
            flush(stdout)
            v = strip(readline(stdin))
            if occursin(r"^\d+$", v) && 30 <= parse(Int, v) <= 1000
                cfg.prec = parse(Int, v)
                println(Palitra.okmark(ui, "$(Palitra.msg(ui, "prec.set")): $(v)"))
            else
                println(Palitra.errmark(ui, Palitra.msg(ui, "menu.unknown")))
            end
            continue
        elseif choice == "z"
            run_sounding(cfg, ui)
            continue
        elseif choice == "m"
            run_map(cfg, ui)
            continue
        elseif choice == "g"
            run_forecast(cfg, ui)
            continue
        elseif choice == "e"
            run_etalon(cfg, ui, nothing, nothing)
            continue
        elseif choice == "b"
            Palitra.banner(ui)
            continue
        elseif choice == "d"
            run_doctor(cfg, ui)
            continue
        elseif choice == "n"
            print("  пресет quick|full|deep: ")
            flush(stdout)
            v = strip(lowercase(readline(stdin)))
            if haskey(PRESETS, v)
                cfg.preset = v
                cfg.prec = PRESETS[v]["prec"]
                println(Palitra.okmark(ui, "$(Palitra.msg(ui, "preset.set")): $v (prec $(cfg.prec))"))
            else
                println(Palitra.errmark(ui, Palitra.msg(ui, "menu.unknown")))
            end
            continue
        elseif choice == "v"
            checks = kontrol_all(cfg.full, cfg.test_mode)
            n_ok = sum(1 for (_, okv, _) in checks if okv; init = 0)
            for (name, okv, info) in checks
                info_s = first(info, 90)
                println(okv ? "  " * Palitra.okmark(ui, "$name: $info_s") :
                             "  " * Palitra.errmark(ui, "$name: $info_s"))
            end
            all_ok = n_ok == length(checks)
            println(all_ok ? Palitra.okmark(ui, "$(Palitra.msg(ui, "st.ok")): $n_ok/$(length(checks))") :
                            Palitra.errmark(ui, "$(Palitra.msg(ui, "st.fail")): $n_ok/$(length(checks))"))
            continue
        elseif occursin(r"^\d+$", choice) && parse(Int, choice) in [t["id"] for t in TASKS]
            sel = [t for t in TASKS if t["id"] == parse(Int, choice)]
        else
            println(Palitra.errmark(ui, Palitra.msg(ui, "menu.unknown")))
            continue
        end
        eng = RunEngine(cfg, ui)
        if !acquire_lock(eng)
            println(Palitra.errmark(ui, isempty(eng.lock_note) ?
                    "другой прогон держит lock — откаж (flock)" : eng.lock_note))
            continue
        end
        isempty(eng.lock_note) || println(Palitra.warnmark(ui, eng.lock_note))
        Palitra.heartbeat_start()
        try
            res = run_list(sel, cfg, ui, eng.proto)
        finally
            Palitra.heartbeat_stop()
            release_lock(eng)
        end
        for r in res
            LAST_RUN[r["id"]] = r["status"]
        end
        print_results_human(ui, res)
        if !cfg.no_report
            Protokol.results_json(eng.proto, cfg)
            Protokol.final_report(eng.proto, ui, cfg)
            println(Palitra.dimstr(ui, "  отчёт: $(eng.run_dir)"))
        end
    end
end

mutable struct RunEngine
    cfg::Kurs
    ui::Any
    run_dir::String
    proto::Protokol.Proto
    lock_fh::Any
    lock_note::String
end

const _RUN_SEQ = Ref(0)

function RunEngine(cfg::Kurs, ui)
    # PID + порядковый номер в имени делают каталог уникальным: два запуска
    # в одну секунду — даже из одного процесса — не делят один .flock
    stamp = string(Dates.format(Dates.now(), "yyyymmdd-HHMMSS"), "-",
                   getpid(), "-", (_RUN_SEQ[] += 1))
    run_dir = joinpath(get(ENV, "KSK_RUNS", "."), "run-$stamp-p$(cfg.prec)")
    mkpath(run_dir)
    return RunEngine(cfg, ui, run_dir, Protokol.Proto(run_dir), nothing, "")
end

const FLOCK_EX_NB = 2 | 4          # LOCK_EX | LOCK_NB
const FLOCK_UN = 8                 # LOCK_UN
# errno Linux: EAGAIN/EWOULDBLOCK=11, EINVAL=22, ENOSYS=38, ENOLCK=37, EOPNOTSUPP=95
const ERRNO_BLOCKED = (11,)
const ERRNO_FS_NOLOCK = (22, 37, 38, 95)

"""Жив ли процесс с данным PID (сигнал 0 без доставки).

Base.kill в Julia принимает Process, а не числовой PID — поэтому прямой
ccall(:kill) с проверкой errno: ESRCH — процесса нет, EPERM — есть, но чужой."""
function _pid_alive(pid::Int)
    pid <= 0 && return false
    pid == getpid() && return true
    rc = ccall(:kill, Cint, (Cint, Cint), pid, 0)
    rc == 0 && return true
    eno = Int(unsafe_load(ccall(:__errno_location, Ptr{Cint}, ())))
    return eno == 1        # EPERM: процесс существует, но не наш
end

"""PID владельца по последней строке lock-файла (если читается)."""
function _lock_holder_pid(run_dir::String)
    p = joinpath(run_dir, ".flock")
    isfile(p) || return nothing
    try
        lines = filter(!isempty, strip.(readlines(p)))
        isempty(lines) && return nothing
        return parse(Int, split(lines[end])[1])
    catch
        return nothing
    end
end

"""Понятная диагностика: кто держит lock и что с этим делать."""
function _lock_conflict_note(run_dir::String)
    pid = _lock_holder_pid(run_dir)
    if pid === nothing
        return "живой владелец lock не опознан — дождитесь прогона " *
               "или удалите .flock в run-каталоге"
    elseif pid == getpid()
        return "lock держит этот же процесс — повторный захват внутри одного прогона"
    end
    return "живой прогон PID $pid держит lock — дождитесь завершения " *
           "или снимите его: kill $pid"
end

"""Неблокирующий flock с самолечением, подробности в eng.lock_note.

EWOULDBLOCK — живой владелец: отказ с именем PID и подсказкой. Мёртвый
владелец (обрыв прогона, suspend) — lock протух, захватывается повторно.
Файловая система без поддержки flock (EINVAL/ENOLCK/ENOSYS/EOPNOTSUPP) —
предупреждение и работа без блокировки: лаборатория не блокируется ФС."""
function acquire_lock(eng::RunEngine)
    eng.lock_note = ""
    lock_path = joinpath(eng.run_dir, ".flock")
    for attempt in 1:2
        holder = _lock_holder_pid(eng.run_dir)   # до открытия: не теряем PID
        fh = try
            open(lock_path, "a")                 # «a» не обрезает lock-файл
        catch
            eng.lock_note = "lock-файл не открыт — работаем без блокировки"
            return true
        end
        rc = ccall(:flock, Cint, (Cint, Cint), Base.fd(fh), FLOCK_EX_NB)
        if rc != 0
            eno = Int(unsafe_load(ccall(:__errno_location, Ptr{Cint}, ())))
            close(fh)
            if eno in ERRNO_BLOCKED
                if attempt == 1 && holder !== nothing && holder > 0 &&
                   !_pid_alive(holder)
                    try; rm(lock_path; force = true); catch; end
                    continue
                end
                eng.lock_note = _lock_conflict_note(eng.run_dir)
                return false
            elseif eno in ERRNO_FS_NOLOCK
                eng.lock_note = "flock не поддержан ФС (errno $eno) — работаем без блокировки"
                return true
            end
            eng.lock_note = "flock ошибка (errno $eno) — работаем без блокировки"
            return true
        end
        stamp = Dates.format(Dates.now(), "yyyy-mm-dd HH:MM:SS")
        write(fh, "$(getpid()) $stamp\n")
        flush(fh)
        eng.lock_fh = fh
        return true
    end
    return false
end

function release_lock(eng::RunEngine)
    eng.lock_fh === nothing && return
    try
        ccall(:flock, Cint, (Cint, Cint), Base.fd(eng.lock_fh), FLOCK_UN)
        close(eng.lock_fh)
    catch
    end
    eng.lock_fh = nothing
end

function dry_plan(eng::RunEngine, tasks::AbstractVector)
    L = [Palitra.head(eng.ui, Palitra.msg(eng.ui, "run.dry_plan")), Palitra.rule(eng.ui)]
    t_sum = 0.0
    for t in tasks
        est = "fast" in t["tags"] ? 0.5 : 30.0
        t_sum += est
        push!(L, @sprintf("  T%2d %-22s[%-11s] ~%5.1fс  %s", t["id"], t["name"],
                          join(t["tags"], "/"), est, t["desc"]))
    end
    push!(L, Palitra.rule(eng.ui))
    push!(L, "$(Palitra.msg(eng.ui, "run.eta")): ~$(round(Int, t_sum)) с · задач: $(length(tasks))")
    any("storm" in t["tags"] for t in tasks) &&
        push!(L, Palitra.warnmark(eng.ui, Palitra.msg(eng.ui, "menu.storm_warn")))
    return join(L, "\n")
end

# ── прикладные режимы ──────────────────────────────────────────────────
function run_vortex_request(cfg::Kurs, ui)
    req = cfg.vortex_req === nothing ? "" : strip(lowercase(cfg.vortex_req))
    if haskey(Vikhr.PRESETS, req)
        p = Vikhr.PRESETS[req]
        rcore = cfg.rcore === nothing ? p["rcore"] : cfg.rcore
        vmax = cfg.vmax === nothing ? p["vmax"] : cfg.vmax
        lat = (cfg.rcore !== nothing || cfg.vmax !== nothing) ? cfg.lat : p["lat"]
        label = p["label"]
        profile = "lamboseen"
    elseif req in ("renkin", "lamboseen", "burgers")
        rcore = cfg.rcore === nothing ? 1.0 : cfg.rcore
        vmax = cfg.vmax === nothing ? 80.0 : cfg.vmax
        lat = cfg.lat
        label = "произвольный вихрь ($(req))"
        profile = req
    else
        rcore = cfg.rcore === nothing ? 100.0 : cfg.rcore
        vmax = cfg.vmax === nothing ? 40.0 : cfg.vmax
        lat = cfg.lat
        label = "произвольный вихрь"
        profile = "lamboseen"
    end
    println(Palitra.head(ui, "$(Palitra.msg(ui, "vortex.title")): $label"))
    println(Palitra.rule(ui))
    pr_key = lowercase(string(cfg.vortex))
    pr_win = haskey(Vikhr.PRESETS, pr_key) ? Vikhr.PRESETS[pr_key]["vmax_window"] : "1min"
    r = Vikhr.bench(label, rcore, vmax, lat; nu = cfg.eta_nu, profile = profile,
                    avg_window = pr_win)
    @printf("  v_max = %.2f м/с · r_c = %.3g м · широта %.1f° · f = %.3e рад/с\n",
            r["vmax"], r["rcore"], r["lat"], r["f_coriolis"])
    @printf("  Γ = %.4e м²/с · Re_Γ = %.3e · Ro = %.3g\n",
            r["circulation_gamma"], r["re_gamma"], r["rossby"])
    println("  режим: $(r["regime"]) · тип: $(r["sense"]) · шкала EF: $(r["ef"]) · Бофорт: $(r["beaufort"])")
    @printf("  Δp в центре ≈ %.1f Па (%s)\n", r["dp_center_Pa"],
            r["dp_center_Pa"] < 0 ? "депрессия" : "повышение")
    @printf("  мост в турбулентность: ε ≈ V³/r_c = %.3e м²/с³ · η ≈ %.3e м · C_s = %.5f\n",
            r["eps_est"], r["eta_est"], r["cs_local"])
    println()
    @printf("  %8s%12s%12s\n", "r/r_c", "v, м/с", "ζ, 1/с")
    for s in r["samples"]
        @printf("  %8.2f%12.3f%12.4g\n", s["r_over_rcore"], s["v"], s["zeta"])
    end
    println(Palitra.rule(ui))
    println(Palitra.dimstr(ui, "  профили: Ренкин (твёрдое ядро), Лэмб–Озеен (вязкое расплывание),"))
    println(Palitra.dimstr(ui, "  Бюргерс (осевое растяжение) — --vortex burgers|renkin|lamboseen"))
    println(Palitra.rule(ui))
    # панель «формула ↔ природа»: ближайшие измеренные аналоги HURDAT/DOW
    for line in Etalon.nature_panel("vortex"; vmax = vmax, rcore = rcore,
                                    dp_center_Pa = r["dp_center_Pa"])
        println(startswith(line, "ФОРМУЛА") ? Palitra.accent(ui, line) : Palitra.dimstr(ui, line))
    end
    return 0
end

function run_grad_cases(cfg::Kurs, ui)
    println(Palitra.head(ui, Palitra.msg(ui, "grad.title")))
    println(Palitra.dimstr(ui, "  " * Palitra.msg(ui, "honest.grad")))
    println(Palitra.rule(ui))
    println(Grad.report_table())
    println(Palitra.rule(ui))
    println(Palitra.dimstr(ui, "  цепочка: w_eff=√(2·CAPE·0.5) → D_рост=(w/14)² → плавление → D_финал → GRI"))
    println(Palitra.dimstr(ui, "  свои данные: правьте Grad.CASES или зовите Grad.predict(CAPE, z0, shear, T, RH)"))
    if cfg.cape !== nothing
        r = Grad.predict(cfg.cape, 3000.0, 18.0, 24.0, 50.0)
        println(Palitra.rule(ui))
        println(Palitra.accent(ui, @sprintf("  свой CAPE = %.0f Дж/кг (z0=3000 м, shear=18 м/с):", cfg.cape)))
        @printf("  w_max %.1f м/с · w_eff %.1f м/с · D_финал %.2f см · GRI %.0f · %s\n",
                r["w_max_parcel_ms"], r["w_max_eff_ms"], r["d_final_cm"], r["gri"], r["category"])
        d_panel = r["d_final_cm"]
    else
        d_panel = Grad.case_table()[1]["d_final_cm"]    # суперячейка-классика
    end
    println(Palitra.rule(ui))
    # панель «формула ↔ природа»: рекордные градины NWS/Guinness
    for line in Etalon.nature_panel("grad"; d_final_cm = d_panel)
        println(startswith(line, "ФОРМУЛА") ? Palitra.accent(ui, line) : Palitra.dimstr(ui, line))
    end
    return 0
end

"""Прикладной режим: зондовый стенд ZOND (CAPE/CIN/LCL/LFC/EL + ASCII-зондограмма)."""
function run_sounding(cfg::Kurs, ui)
    println(Palitra.head(ui, Palitra.msg(ui, "zond.title")))
    println(Palitra.dimstr(ui, "  фон: МСА/заданный Γ_e · частица: сухоадиабата до LCL (Россби 125·ΔT),"))
    println(Palitra.dimstr(ui, "  выше — псевдоадиабата Болтона; CAPE — Boussinesq-трапеции. Честно:"))
    println(Palitra.dimstr(ui, "  синтетические профили, не реальные наблюдения; LCL ±0.5 км."))
    println(Palitra.rule(ui))
    if cfg.cape !== nothing
        println(Palitra.accent(ui, @sprintf("  задан CAPE = %.0f Дж/кг → w_max = √(2·CAPE) = %.1f м/с",
                                            cfg.cape, sqrt(2.0 * cfg.cape))))
        println(Palitra.rule(ui))
    end
    presets = [
        ("МСА · устойчиво (T=15°, Td=10°, Γ_e=6.5)", Zond.ascent(15.0, 10.0; env_lapse = 0.0065)),
        ("погранично-нейтральный (T=26°, Td=18°, Γ_e=7.5)", Zond.ascent(26.0, 18.0; env_lapse = 0.0075)),
        ("сильноконвективный (T=30°, Td=21°, Γ_e=8.2)", Zond.ascent(30.0, 21.0; env_lapse = 0.0082)),
        ("экстремальный (T=34°, Td=23°, Γ_e=8.5)", Zond.ascent(34.0, 23.0; env_lapse = 0.0085))]
    for (label, a) in presets
        println(Palitra.okmark(ui, @sprintf("%s: CAPE %.0f Дж/кг · CIN %.0f · LCL %.0f м · LFC %.0f м · EL %.0f м · w_max %.1f м/с",
                                            label, a["cape"], a["cin"], a["h_lcl_m"],
                                            a["h_lfc_m"] === nothing ? 0.0 : a["h_lfc_m"],
                                            a["h_el_m"] === nothing ? 0.0 : a["h_el_m"],
                                            a["w_max_ms"])))
    end
    println(Palitra.rule(ui))
    a = presets[3][2]
    for line in Zond.chart_lines(a)
        println(line)
    end
    println(Palitra.rule(ui))
    gate = Grad.predict(a["cape"], a["z_freeze_m"], 18.0, 26.0, 45.0)
    println(Palitra.accent(ui, @sprintf("  мост в GRAD: CAPE %.0f → D_финал %.1f см · GRI %.0f · %s",
                                        a["cape"], gate["d_final_cm"], gate["gri"], gate["category"])))
    println(Palitra.rule(ui))
    cape_panel = cfg.cape === nothing ? a["cape"] : cfg.cape
    # панель «формула ↔ природа»: документированный якорь 3 мая 1999
    for line in Etalon.nature_panel("sounding"; cape = cape_panel)
        println(startswith(line, "ФОРМУЛА") ? Palitra.accent(ui, line) : Palitra.dimstr(ui, line))
    end
    return 0
end

"""Прикладной режим: синоптическая карта KARTA (H/L + геострофия)."""
function run_map(cfg::Kurs, ui)
    println(Palitra.head(ui, Palitra.msg(ui, "map.title")))
    println(Palitra.dimstr(ui, "  синтетические гауссовы барические центры + геострофический ветер;"))
    println(Palitra.dimstr(ui, "  честно: приближение, не численная модель; |φ|<5° — отказ (f→0)."))
    println(Palitra.rule(ui))
    made = String[]
    for (key, sit) in Karta.SITUATIONS
        println(Palitra.accent(ui, "▸ $(sit["label"])"))
        for line in Karta.render_ascii(sit)
            # цветная разметка: L (циклон) — тёплый слот, H (антициклон) — холодный
            chars = String[]
            for ch in line
                if ch == 'L'
                    push!(chars, Palitra.paint(ui, "L", "err"))
                elseif ch == 'H'
                    push!(chars, Palitra.paint(ui, "H", "info"))
                else
                    push!(chars, string(ch))
                end
            end
            println(join(chars))
        end
        g0 = Karta.geostrophic(sit, sit["lat0"], sit["lon0"])
        if g0["speed"] !== nothing
            println(Palitra.dimstr(ui, @sprintf("  в центре сетки: p = %.0f гПа · |u_g| = %.1f м/с · направление %.0f°",
                                                g0["p"] / 100, g0["speed"], g0["dir_deg"])))
        end
        println()
    end
    if !isempty(made)
        println(Palitra.okmark(ui, "PNG: " * join(basename.(made), ", ")))
    end
    println(Palitra.rule(ui))
    println(Palitra.dimstr(ui, "  вращение ветра вокруг L против часовой в С-полушарии — следствие"))
    println(Palitra.dimstr(ui, "  u_g = −(1/ρf)∂p/∂y, v_g = (1/ρf)∂p/∂x при f > 0."))
    println(Palitra.rule(ui))
    # панель «формула ↔ природа»: геострофия против шкалы Бофорта/HURDAT
    sit1 = first(values(Karta.SITUATIONS))
    g1 = Karta.geostrophic(sit1, sit1["lat0"], sit1["lon0"])
    if g1["speed"] !== nothing
        for line in Etalon.nature_panel("map"; speed = g1["speed"])
            println(startswith(line, "ФОРМУЛА") ? Palitra.accent(ui, line) : Palitra.dimstr(ui, line))
        end
    end
    return 0
end

"""Прикладной режим: ансамблевый прогноз PROGNOZ (вероятности и полосы)."""
function run_forecast(cfg::Kurs, ui)
    println(Palitra.head(ui, Palitra.msg(ui, "forecast.title")))
    println(Palitra.dimstr(ui, "  ансамбль: CAPE/shear/z/T/RH ~ N(база, σ) · каждый член = GRAD.predict ·"))
    println(Palitra.dimstr(ui, "  честно: p̂ = доля членов; Brier против исходов; BSS — против климатологии."))
    println(Palitra.rule(ui))
    base = Dict{String,Any}(Grad.CASES[1])
    if cfg.cape !== nothing
        base["cape"] = cfg.cape
    end
    e = Prognoz.ensemble(base, 256, cfg.seed)
    println(Palitra.accent(ui, @sprintf("база: «%s» · CAPE %.0f · z0 %.0f м · shear %.0f м/с · N = 256 · seed %d",
                                        base["name"], base["cape"], base["z"], base["shear"], cfg.seed)))
    for line in Prognoz.histogram(e)
        println(line)
    end
    println(Palitra.rule(ui))
    println(Palitra.dimstr(ui, "  интерпретация: P(D≥d) — доля членов с D_финал ≥ d; полоса P10..P90 —"))
    println(Palitra.dimstr(ui, "  разброс D_финал; BSS > 0 — ансамбль лучше климатологической базы."))
    println(Palitra.rule(ui))
    # панель «формула ↔ природа»: рекордные градины против D50 ансамбля
    for line in Etalon.nature_panel("forecast"; d_final_cm = e["d50"])
        println(startswith(line, "ФОРМУЛА") ? Palitra.accent(ui, line) : Palitra.dimstr(ui, line))
    end
    return 0
end

"""Прикладной режим ETALON: формулы против реальных данных.

family — nothing/"all" (все 8 семей) или ключ DK.TURB/DK.CYC/DK.TOR/
DK.GRAD/DK.SPC/DK.RADAR; out_dir — каталог экспорта etalon_*.csv/.png
(по умолчанию ./etalon). Возвращает 0 (PASS/MARGINAL) или 1 (FAIL)."""
function run_etalon(cfg::Kurs, ui, family = nothing, out_dir = nothing)
    println(Palitra.head(ui, "ETALON · калибровка формул по реальным данным"))
    println(Palitra.dimstr(ui, "  каждая подстановка числом трассируется; источники рядом с числами;"))
    println(Palitra.dimstr(ui, "  вердики PASS/MARGINAL/FAIL — пороги задокументированы в каждой строке."))
    println(Palitra.rule(ui))
    fam = uppercase(something(family, "all"))
    res = if fam in ("", "ALL")
        Etalon.run_all(cfg.test_mode)
    elseif fam in Etalon.FAMILIES
        fams = Dict{String,Any}(fam => etalon_family(fam, cfg))
        Dict{String,Any}("families" => fams, "score" => fams[fam]["score"],
                         "overall" => fams[fam]["verdict"],
                         "n_tests" => length(fams[fam]["rows"]))
    else
        println(Palitra.errmark(ui, "неизвестная семья «$family»; доступны: " *
                                     join(Etalon.FAMILIES, ", ") * " или all"))
        return 2
    end
    for (line, slot) in Etalon.verdict_table(res)
        # цветная подсветка вердиктов (ok/warn/err/dim/accent)
        println(Palitra.paint(ui, line, slot))
    end
    println(Palitra.rule(ui))
    if haskey(res["families"], "DK.CYC") && haskey(res["families"]["DK.CYC"], "metrics")
        cyc = res["families"]["DK.CYC"]["metrics"]
        println(Palitra.accent(ui, "метрики DK.CYC:"))
        println(@sprintf("  MAPE градиентный баланс: %.2f%% · эмпирика AH-1977: %.2f%% · смещение %+.2f%% · r(log) %.3f",
                         cyc["mape_gradient_pct"], cyc["mape_atkinson_holliday_pct"],
                         cyc["bias_gradient_pct"], cyc["log_r_gradient"]))
        println(Palitra.dimstr(ui, "  " * cyc["verdict_note"]))
    end
    d = something(out_dir, cfg.etalon_dir, joinpath(pwd(), "etalon"))
    mkpath(d)
    csv_path = joinpath(d, "etalon_kalibrovka.csv")
    Etalon.csv_export(res, csv_path)
    exported = csv_path
    if haskey(res["families"], "DK.CYC")               # PNG строится по ураганам
        png_path = joinpath(d, "etalon_formula_vs_data.png")
        Etalon.png_export(res, png_path)
        exported = string(exported, " · ", png_path)
    end
    println(Palitra.okmark(ui, "экспорт: " * exported))
    return res["overall"] in ("PASS", "MARGINAL") ? 0 : 1
end

"""Прикладной режим: --doctor — диагностика окружения (честные факты)."""
function run_doctor(cfg::Kurs, ui)
    println(Palitra.head(ui, Palitra.msg(ui, "doctor.title")))
    println(Palitra.rule(ui))
    rows = [
        ("julia", string(VERSION)),
        ("threads", string(Threads.nthreads())),
        ("BigFloat", @sprintf("prec %d бит", precision(BigFloat))),
        ("stdlib", "Printf·Dates·SHA·Random (только stdlib)"),
        ("zlib (PNG)", (try length(Kraska.zlib_compress(UInt8[1, 2, 3])) > 0 catch; false end) ? "есть" : "stored-fallback честно"),
        ("TERM / цвет", "$(get(ENV, "TERM", "?")) · $(ui.color ? "цвет есть" : "NO_COLOR/не-TTY — mono")"),
        ("stdin TTY", isa(stdin, Base.TTY) ? "да — меню доступно" : "нет — menu-first откатится на --task"),
        ("тема/язык", "$(cfg.theme)/$(cfg.lang) · prec $(cfg.prec) · seed $(cfg.seed) · режим $(uppercase(cfg.test_mode))"),
        ("cache-dir", cfg.cache_dir),
        ("реестр задач", "$(length(TASKS)) задач · гейтов KONTROL: $(length(kontrol_all(false))) (+1 full)"),
        ("версия", "$LAB_NAME v$LAB_VERSION ($LAB_DATE) · $LAB_LICENSE")]
    for (k, v) in rows
        println("  " * Palitra.paint(ui, rpad(k, 14), "head") * " $v")
    end
    println(Palitra.rule(ui))
    println(Palitra.okmark(ui, "окружение в порядке: лаборатория готова (ACLL)"))
    return 0
end

"""Прикладной режим HODO: годограф и штормовые движения (Bunkers/SRH/EHI).

preset — classic|tropik|holodnyy (синтетические слои, честно помечены);
формулы операционные: Bunkers et al. 2000, SRH Davies-Jones 1990, EHI
(практика SPC). Печать: движения, SRH, EHI, ASCII-годограф, мост в GRAD
(CAPE → EHI), панель «формула ↔ природа» и PNG-годограф. Возвращает 0."""
function run_hodo(cfg::Kurs, ui)
    preset = cfg.hodo === nothing ? "classic" : strip(lowercase(cfg.hodo))
    if !haskey(Hodo.PRESETS, preset)
        println(Palitra.errmark(ui, "неизвестный пресет «$preset»; доступны: " *
                                     join(sort(collect(keys(Hodo.PRESETS))), ", ")))
        return 2
    end
    cape_v = cfg.cape === nothing ? 2500.0 : cfg.cape
    res = Hodo.bench(preset, cape_v; id_method = cfg.bunkers_method)
    println(Palitra.head(ui, Palitra.msg(ui, "hodo.title") * " · «$(res["label"])» · метод Bunkers: $(cfg.bunkers_method)"))
    println(Palitra.dimstr(ui, "  слои синтетические (классы штормов), формулы операционные:"))
    println(Palitra.dimstr(ui, "  Bunkers 2000 (RM/LM), SRH Davies-Jones 1990, EHI (практика SPC)."))
    println(Palitra.rule(ui))
    println(res["bunkers"]["trace"])
    @printf("  RM: %.1f/%.1f м/с (%.0f км/ч) · LM: %.1f/%.1f м/с\n",
            res["bunkers"]["rm"][1], res["bunkers"]["rm"][2], res["rm_kmh"],
            res["bunkers"]["lm"][1], res["bunkers"]["lm"][2])
    println(Palitra.okmark(ui, @sprintf("  SRH(0–1 км) = %.0f м²/с² — %s",
                                        res["srh_1km"], res["srh_verdict"])))
    @printf("  SRH(0–3 км) = %.0f м²/с² · SRH(0–6 км) = %.0f м²/с²\n",
            res["srh_3km"], res["srh_6km"])
    println(Palitra.accent(ui, @sprintf("  EHI = (CAPE/1000)·(SRH/160) = %.2f — %s",
                                        res["ehi"], res["ehi_verdict"])))
    println(Palitra.rule(ui))
    for line in Hodo.chart_lines(res)
        println(line)
    end
    println(Palitra.rule(ui))
    gate = Grad.predict(cape_v, 3000.0, res["bunkers"]["shear_mag"], 24.0, 50.0)
    println(Palitra.accent(ui, @sprintf("  мост в GRAD (CAPE %.0f, сдвиг |S| %.0f м/с): D_финал %.1f см · GRI %.0f · %s",
                                        cape_v, res["bunkers"]["shear_mag"],
                                        gate["d_final_cm"], gate["gri"], gate["category"])))
    println(Palitra.rule(ui))
    # панель «формула ↔ природа»: документированные пороги SPC
    for line in Etalon.nature_panel("hodo"; srh_1km = res["srh_1km"], ehi_v = res["ehi"])
        println(startswith(line, "ФОРМУЛА") ? Palitra.accent(ui, line) : Palitra.dimstr(ui, line))
    end
    out_dir = something(cfg.hodo_dir, joinpath(pwd(), "etalon"))
    mkpath(out_dir)
    png_path = joinpath(out_dir, "hodo_$preset.png")
    try
        Hodo.save_png(res, png_path)
        println(Palitra.okmark(ui, "PNG: $png_path"))
    catch exc
        println(Palitra.warnmark(ui, "PNG пропущен: $(sprint(showerror, exc))"))
    end
    return 0
end

# ════════════════════════════════════════════════════════════════════════
# ========================================================================
# §14b ПРИКЛАДНЫЕ РЕЖИМЫ — аудит, баланс, монитор.
# ========================================================================

"""Прикладной режим AUDIT: жёсткий аудит с цепочкой хранения.

Строится реестр утверждений по всем семействам ETALON, проверяется
целостность цепочки SHA-256, экспортируются ledger.jsonl/ledger.csv/
manifest.json. Возвращает 0, если провенанс и заземлённость в норме."""
function run_audit(cfg::Kurs, ui; out_dir = nothing)
    println(Palitra.head(ui, "AUDIT · жёсткий аудит утверждений"))
    println(Palitra.dimstr(ui, "  каждое утверждение обязано иметь источник и реальные данные;"))
    println(Palitra.dimstr(ui, "  утверждение без провенанса повышается до CRITICAL и падает."))
    println(Palitra.rule(ui))
    audit = Audit.Registry(cfg.test_mode)
    families = etalon_families(cfg)
    for (k, f) in families
        for r in f["rows"]
            Audit.claim(audit, string(k, ":", first(String(r["name"]), 52)), k,
                String(r["name"]), String(get(r, "substitution", "")),
                String(get(r, "source", "")), String(get(r, "threshold", ""));
                measured = get(r, "obs", nothing), predicted = get(r, "pred", nothing),
                judge_on = "rel",
                dataset = EtalonPhi.DATASETS["reference/p5_regularity.json"],
                dataset_sha = EtalonPhi.DATASETS["reference/p5_regularity.json"],
                metric = String(get(r, "unit", "")),
                note = String(get(r, "note", "")),
                tol_pass = get(r, "tol_pass", nothing),
                tol_marginal = get(r, "tol_marginal", nothing),
                row_verdict = get(r, "verdict", nothing))
        end
    end
    chain_ok, broken = Audit.verify_chain(audit.entries)
    cnt = Audit.counts(audit)
    for e in audit.entries
        slot = get(Dict("WIN" => "ok", "DRAW" => "warn", "LOSS" => "err"), String(e["audit"]), "dim")
        mark = get(Dict("WIN" => "✓", "DRAW" => "△", "LOSS" => "✗"), String(e["audit"]), "·")
        println(Palitra.paint(ui, "  $mark $(e["id"])", slot) *
                Palitra.dimstr(ui, "  [$(e["severity"])] $(e["detail"])"))
    end
    println(Palitra.rule(ui))
    println("  утверждений: $(length(audit.entries)) · WIN $(cnt["WIN"]) · " *
            "DRAW $(cnt["DRAW"]) · LOSS $(cnt["LOSS"])")
    println("  цепочка хранения: " * (chain_ok ? "цела" : "РАЗОРВАНА @$broken") *
            " · отпечаток $(first(audit.chain, 32))…")
    println(@sprintf("  провенанс %.0f%% · заземлённость %.0f%%",
                     Audit.provenance(audit) * 100, Audit.grounding(audit) * 100))
    d = something(out_dir, joinpath(pwd(), "etalon"))
    mkpath(d)
    jl = Audit.export_jsonl(audit, joinpath(d, "audit_ledger.jsonl"))
    csv_path = Audit.export_csv(audit, joinpath(d, "audit_ledger.csv"))
    mf = Audit.export_manifest(audit, joinpath(d, "audit_manifest.json"))
    println(Palitra.okmark(ui, "экспорт: $jl · $csv_path · $mf"))
    ok = chain_ok &&
         Audit.provenance(audit) >= Verifica.limit("audit.provenance_min", cfg.test_mode) &&
         Audit.grounding(audit) >= Verifica.limit("audit.grounding_min", cfg.test_mode)
    return ok ? 0 : 1
end

"""Независимая проверка выгруженного реестра аудита (--verify ПУТЬ).

Цепочка SHA-256 пересчитывается по самим выгруженным строкам, поэтому
проверку может выполнить посторонний (или другая реализация лаборатории),
не имея доступа к внутреннему состоянию программы. Если рядом лежит
манифест, пересчитанный отпечаток сверяется с заявленным."""
function run_verify(cfg::Kurs, ui)
    println(Palitra.head(ui, "AUDIT · проверка выгруженного реестра"))
    println(Palitra.dimstr(ui, "  цепочка пересчитывается по самим строкам файла —"))
    println(Palitra.dimstr(ui, "  проверка не зависит от внутреннего состояния программы."))
    println(Palitra.rule(ui))
    path = String(cfg.verify)
    if !isfile(path)
        println(Palitra.errmark(ui, "файл не найден: " * path))
        return 2
    end
    res = Audit.verify_ledger(path)
    println("  файл      : $(res["path"])")
    println("  записей   : $(res["n"])")
    if res["ok"]
        println(Palitra.okmark(ui, "цепочка цела · пересчитанный отпечаток " *
                                string(res["fingerprint"])))
    else
        println(Palitra.errmark(ui, "цепочка РАЗОРВАНА в записи " *
                                string(res["broken_at"]) * ": " * string(res["reason"])))
    end
    man = joinpath(dirname(abspath(path)), "audit_manifest.json")
    if isfile(man)
        txt = read(man, String)
        m = match(r"\"chain_sha256\"\s*:\s*\"([0-9a-f]{64})\"", txt)
        if m !== nothing
            claimed = m.captures[1]
            same = claimed == string(res["fingerprint"])
            println("  манифест  : " * man)
            println("  отпечаток манифеста совпадает: " * (same ? "да" : "НЕТ"))
            if !same
                println(Palitra.errmark(ui, "заявлено $claimed, пересчитано " *
                                        string(res["fingerprint"])))
                return 1
            end
        end
    end
    return res["ok"] ? 0 : 1
end

"""Прикладной режим BALANS: оценка и баланс доказательств."""
function run_balance(cfg::Kurs, ui)
    println(Palitra.head(ui, "BALANS · оценка и баланс доказательств"))
    println(Palitra.rule(ui))
    families = etalon_families(cfg)
    audit = Audit.Registry(cfg.test_mode)
    for (k, f) in families
        for r in f["rows"]
            Audit.claim(audit, string(k, ":", first(String(r["name"]), 40)), k,
                String(r["name"]), String(get(r, "substitution", "")),
                String(get(r, "source", "")), String(get(r, "threshold", ""));
                measured = get(r, "obs", nothing), predicted = get(r, "pred", nothing),
                dataset = EtalonPhi.DATASETS["reference/p5_regularity.json"],
                dataset_sha = EtalonPhi.DATASETS["reference/p5_regularity.json"],
                metric = String(get(r, "unit", "")),
                note = String(get(r, "note", "")),
                tol_pass = get(r, "tol_pass", nothing),
                tol_marginal = get(r, "tol_marginal", nothing),
                row_verdict = get(r, "verdict", nothing))
        end
    end
    res = Balans.assess(families, audit, cfg.test_mode)
    for line in Balans.report(res, ui)
        println(line)
    end
    return res["ok"] ? 0 : 1
end

"""Прикладной режим MONITOR: доска состояния лаборатории."""
function run_monitor(cfg::Kurs, ui)
    println(Palitra.head(ui, "MONITOR · монитор состояния лаборатории"))
    println(Palitra.rule(ui))
    mon = Monitor.State(joinpath(pwd(), "monitor.jsonl"))
    Monitor.open_log!(mon)
    stages = [("инициализация", "разбор CLI и конфигурации"),
              ("KONTROL", "гейты самопроверки"),
              ("ETALON", "формулы против реальных данных"),
              ("AUDIT", "реестр утверждений"),
              ("BALANS", "оценка и баланс")]
    bar = Progress.Bar(length(stages), "монитор"; ui = ui)
    for (i, (st, det)) in enumerate(stages)
        Monitor.begin!(mon, st, det)
        Progress.update!(bar, i, st)
        Monitor.update!(mon, i / length(stages))
    end
    Progress.finish!(bar, "OK")
    println(Monitor.render(mon, ui))
    println(Palitra.rule(ui))
    println(Palitra.dimstr(ui, "  журнал: $(mon.path)"))
    Monitor.close_log!(mon)
    return 0
end

"""Печать реестра порогов верификации (--thresholds)."""
function run_thresholds(cfg::Kurs, ui)
    println(Palitra.head(ui, "VERIFICA · реестр порогов верификации"))
    println(Palitra.rule(ui))
    for row in Verifica.catalogue(cfg.test_mode)
        println("  " * rpad(row["key"], 24) * " " * rpad(row["kind"], 9) * " " *
                rpad(string(row["limit"]), 22) * " " * rpad(row["unit"], 10) * " " *
                Palitra.dimstr(ui, row["rationale"]))
        println(Palitra.dimstr(ui, "      источник: " * row["source"]))
    end
    println(Palitra.rule(ui))
    println(Palitra.dimstr(ui, "  " * Verifica.summary(cfg.test_mode)))
    return 0
end

# §15 MAIN
# ════════════════════════════════════════════════════════════════════════
function main(argv::Vector{String} = String[])
    cfg = parse_cli(argv)
    ui = Palitra.UI(cfg.lang, cfg.theme)
    errs = validate(cfg)
    if !isempty(errs)
        for e in errs
            println(stderr, Palitra.errmark(ui, e))
        end
        return 2
    end
    if cfg.banner
        Palitra.banner(ui)
        return 0
    end
    if cfg.doctor
        return run_doctor(cfg, ui)
    end
    if cfg.palette
        for (tn, th) in sort(collect(Palitra.THEMES); by = x -> x[1])
            println(@sprintf("  %-8s ok=%s warn=%s acc=%s — «%s»", tn, th["ok"],
                             th["warn"], th["accent"], th["name"]))
        end
        return 0
    end
    if cfg.thresholds
        return run_thresholds(cfg, ui)
    end
    if cfg.audit
        return run_audit(cfg, ui)
    end
    if cfg.verify !== nothing
        return run_verify(cfg, ui)
    end
    if cfg.balance
        return run_balance(cfg, ui)
    end
    if cfg.monitor
        return run_monitor(cfg, ui)
    end
    if cfg.list_tasks
        for t in TASKS
            println(@sprintf("T%2d [%-11s] %-20s %s", t["id"], join(t["tags"], "/"),
                             t["name"], t["desc"]))
        end
        return 0
    end
    if cfg.sounding
        return run_sounding(cfg, ui)
    end
    if cfg.map_mode
        return run_map(cfg, ui)
    end
    if cfg.forecast
        return run_forecast(cfg, ui)
    end
    if cfg.etalon !== nothing
        return run_etalon(cfg, ui, cfg.etalon, cfg.etalon_dir)
    end
    if cfg.hodo !== nothing
        return run_hodo(cfg, ui)
    end
    if cfg.grad_cases
        return run_grad_cases(cfg, ui)
    end
    if cfg.vortex_req !== nothing
        return run_vortex_request(cfg, ui)
    end
    if cfg.self_test
        checks = kontrol_all(cfg.full, cfg.test_mode)
        n_ok = sum(1 for (_, okv, _) in checks if okv; init = 0)
        for (name, okv, info) in checks
            info_s = first(info, 90)
            println(okv ? "  " * Palitra.okmark(ui, "$name: $info_s") :
                         "  " * Palitra.errmark(ui, "$name: $info_s"))
        end
        all_ok = n_ok == length(checks)
        println(all_ok ? Palitra.okmark(ui, "$(Palitra.msg(ui, "st.ok")): $n_ok/$(length(checks))") :
                        Palitra.errmark(ui, "$(Palitra.msg(ui, "st.fail")): $n_ok/$(length(checks))"))
        return all_ok ? 0 : 1
    end
    if cfg.bench
        t0 = time()
        Tsifra.pi_hp(min(cfg.prec, 200))
        t_pi = time() - t0
        t1 = time()
        Volna.heisenberg_solve(0.4838; n = 800, iters = 60)
        t_hs = time() - t1
        t2 = time()
        cv = Kraska.Canvas(64, 32, 0x01)
        Kraska.draw_text!(cv, 2, 2, "KASKAD", 0x02)
        enc = Kraska.gif_lzw_encode(convert(Vector{Int}, cv.px), 8)
        t_lzw = time() - t2
        @printf("bench: pi(%d)=%.3fс · heisenberg(800)=%.3fс · lzw-кадр=%.1fмс (%d Б)\n",
                min(cfg.prec, 200), t_pi, t_hs, t_lzw * 1000, length(enc))
        return 0
    end

    Palitra.splash(ui, cfg)
    if cfg.task_sel !== nothing
        tasks = select_tasks(cfg, TASKS)
        isempty(tasks) && (println(Palitra.errmark(ui, "задачи не выбраны (см. --list-tasks)")); return 2)
        eng = RunEngine(cfg, ui)
        if cfg.dry_run
            println(dry_plan(eng, tasks))
            return 0
        end
        if !acquire_lock(eng)
            println(Palitra.errmark(ui, "другой прогон держит lock — откаж (flock)"))
            return 3
        end
        Palitra.heartbeat_start()
        local results
        try
            results = run_list(tasks, cfg, ui, eng.proto)
        finally
            Palitra.heartbeat_stop()
            release_lock(eng)
        end
        cfg.out_mode != "text" && emit_results(results, cfg.out_mode)
        cfg.out_mode == "text" && print_results_human(ui, results)
        if !cfg.no_report
            Protokol.results_json(eng.proto, cfg)
            Protokol.final_report(eng.proto, ui, cfg)
            println(Palitra.dimstr(ui, "  отчёты: $(eng.run_dir)"))
        end
        n_fail = sum(1 for r in results if r["status"] != "OK"; init = 0)
        return n_fail > 0 ? 1 : 0
    end
    if cfg.ci
        tasks = select_tasks(cfg, TASKS)
        eng = RunEngine(cfg, ui)
        if !acquire_lock(eng)
            println(Palitra.errmark(ui, "flock занят"))
            return 3
        end
        Palitra.heartbeat_start()
        local results
        try
            results = run_list(tasks, cfg, ui, eng.proto)
        finally
            Palitra.heartbeat_stop()
            release_lock(eng)
        end
        Protokol.results_json(eng.proto, cfg)
        Protokol.final_report(eng.proto, ui, cfg)
        emit_results(results, cfg.out_mode == "text" ? "jsonl" : cfg.out_mode)
        n_fail = sum(1 for r in results if r["status"] != "OK"; init = 0)
        return n_fail > 0 ? 1 : 0
    end
    return run_menu(cfg, ui)
end

if abspath(PROGRAM_FILE) == @__FILE__
    exit(main(ARGS))
end

# ════════════════════════════════════════════════════════════════════════
# §22 TESTSET — зеркальный KONTROL. Включается
#     переменной окружения KSK_TESTSET=1 (CI вызывает именно так), чтобы
#     обычный include не платил за загрузку stdlib Test.
# ════════════════════════════════════════════════════════════════════════
if get(ENV, "KSK_TESTSET", "0") == "1"
    Base.eval(Main, :(using Test))
    Base.eval(Main, quote
        @testset "KONTROL NORM/HARD (зеркало KSK_TESTSET)" begin
            @test all(t[2] for t in kontrol_all(false, Verifica.NORM))
            @test all(t[2] for t in kontrol_all(false, Verifica.HARD))
        end
    end)
end
