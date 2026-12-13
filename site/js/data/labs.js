// Auto-generated from the repository protocols. Do not edit by hand.
export const LABS = {
 "labs": {
  "L1": [
   {
    "test": "R(theta_b) block-diag orthogonality (112x112)",
    "value": "3.4198339673950057e-18",
    "verdict": "WIN",
    "note": "det = +1.000000000000"
   },
   {
    "test": "Rodrigues 3D norm preservation (200k vectors)",
    "value": "4.440892098500626e-16",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "Leray projector block idempotence (112x112)",
    "value": "4.163336342344337e-17",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "KdV linear flow unitarity exp(i k^3 t) (112x112)",
    "value": "1.1102230246251565e-16",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "NSE dissipation semigroup contraction (112x112)",
    "value": "1.1102230246251565e-16",
    "verdict": "WIN",
    "note": "max sigma = 1.000000000000 <= 1"
   },
   {
    "test": "FFT 112^3 roundtrip",
    "value": "5.456099095114245e-16",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "Parseval identity 112^3",
    "value": "3.317903143049806e-16",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "TG IC divergence-free residual (112^3)",
    "value": "7.503705678294736e-12",
    "verdict": "WIN",
    "note": ""
   }
  ],
  "L2": [
   {
    "test": "E1 |u_num − u_exact|∞ (T=20)",
    "value": "9.812523149577146e-08",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "b-mech M1_hilbert: worst invariant drift",
    "value": "2.932258534925327e-09",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "b-mech M2_rodrigues: worst invariant drift",
    "value": "2.8857812772651815e-09",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "b-mech M3_nonlin: worst invariant drift",
    "value": "5.223261383959996e-06",
    "verdict": "DRAW",
    "note": ""
   },
   {
    "test": "E5 collision: worst invariant drift",
    "value": "1.7158551515654976e-09",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "E5 |u_num − u_Hirota|∞ (фазовые сдвиги)",
    "value": "4.895485505862496e-08",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "E6 theta scan: phase-space norm identity",
    "value": "1.1102230246251565e-16",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "E7 spectral convergence (err decreases with N)",
    "value": "0.0",
    "verdict": "WIN",
    "note": "2.9e+00 -> 9.0e+00 -> 1.6e-04 -> 1.2e-08"
   }
  ],
  "L3": [
   {
    "test": "energy balance (SMOKE48)",
    "value": "8.413877069304858e-07",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "enstrophy balance (SMOKE48)",
    "value": "6.392465767048516e-06",
    "verdict": "WIN",
    "note": ""
   }
  ],
  "L4": [
   {
    "test": "48→96 Omega_max",
    "value": "0.00011149564176932302",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "48→96 omega_inf_max",
    "value": "0.018750903645191195",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "48→96 u_inf_max",
    "value": "0.004826405224413313",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "48→96 I_BKM_T",
    "value": "0.01339532153285871",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "48→96 LPS_int_u4",
    "value": "5.6607555133192475e-06",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "48→96 LPS_int_u6half",
    "value": "5.0644554950084386e-06",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "48→96 E_final",
    "value": "3.0588024380611136e-05",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "48→96 eps_mean_stat",
    "value": "4.3902122961713525e-05",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "48→96 r2_exp_at_peak",
    "value": "0.020092622888935454",
    "verdict": "DRAW",
    "note": "качество хвоста; полоса 96³ [22,32] шире полосы 48³ [11,16]"
   }
  ],
  "L5": [
   {
    "test": "energy balance (112^3)",
    "value": "9.895714027392807e-05",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "enstrophy balance (112^3)",
    "value": "0.0006762151310060529",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "early-time energy vs 96^3 reference",
    "value": "1.973214369677123e-09",
    "verdict": "WIN",
    "note": "max|E112-E96|/max(E) = 1.973e-09 (t<=1)"
   }
  ],
  "L6": [
   {
    "test": "b=1.25: resolved margin k_max/eta_b",
    "value": "5.670272991546759",
    "verdict": "WIN",
    "note": "должен расти с N; при 96^3 удваивается против 48^3"
   },
   {
    "test": "b=1.25: |k_d*eta_b - x*(b)|/x*(b)",
    "value": "0.1113167648535815",
    "verdict": "WIN",
    "note": "коллапс универсального пика (сравнение в отчёте)"
   },
   {
    "test": "b=1.5: resolved margin k_max/eta_b",
    "value": "8.15779386191084",
    "verdict": "WIN",
    "note": "должен расти с N; при 96^3 удваивается против 48^3"
   },
   {
    "test": "b=1.5: |k_d*eta_b - x*(b)|/x*(b)",
    "value": "0.10969103734864166",
    "verdict": "WIN",
    "note": "коллапс универсального пика (сравнение в отчёте)"
   },
   {
    "test": "b=2: resolved margin k_max/eta_b",
    "value": "12.390066803300957",
    "verdict": "WIN",
    "note": "должен расти с N; при 96^3 удваивается против 48^3"
   },
   {
    "test": "b=2: |k_d*eta_b - x*(b)|/x*(b)",
    "value": "0.10896877081323096",
    "verdict": "WIN",
    "note": "коллапс универсального пика (сравнение в отчёте)"
   }
  ],
  "L7": [
   {
    "test": "I_BKM(B)/I_BKM(A) - 1",
    "value": "0.002404158127938927",
    "verdict": "WIN",
    "note": "factor = 0.9976"
   },
   {
    "test": "max|E_A(t) - E_B(t)|",
    "value": "0.0006485688966608727",
    "verdict": "WIN",
    "note": "изометрия: E совпадают при t=0; расхождение — хаос (чувствительность к округлению), статистики (BKM, Ω_max) согласованы"
   }
  ],
  "L8": [
   {
    "test": "MATCH1 A vs B: |dI_BKM|/I_A",
    "value": "0.017467612349912048",
    "verdict": "WIN",
    "note": "dE_final = 4.848e-04; ожидание — НИЧЬЯ (изометрия)"
   },
   {
    "test": "MATCH2 H2 vs A: resolved margin k_max*eta_b",
    "value": "3.447900304469869",
    "verdict": "WIN",
    "note": "k_max*eta_b: H2 5.88 vs A 1.70 (ожидание: H2 выигрывает)"
   },
   {
    "test": "MATCH3 U(32) vs A: energy balance",
    "value": "1.0000570386853869",
    "verdict": "WIN",
    "note": "balance U 9.90e-05 vs A 9.90e-05"
   }
  ],
  "L11": [
   {
    "test": "скос ⟨ζᵢ³⟩/⟨ζᵢ²⟩^3/2 (изотроп.)",
    "value": "0.006424990915782716",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "плоскостность ⟨ζᵢ⁴⟩/⟨ζᵢ²⟩² (изотроп.)",
    "value": "0.0034049488799089904",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "гиперплоскостность ⟨ζᵢ⁶⟩/⟨ζᵢ²⟩³ (изотроп.)",
    "value": "0.011565842829357641",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "⟨ω²⟩^1/2 (vorticity rms)",
    "value": "3.328567124138797e-05",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "‖ω‖_∞",
    "value": "0.01875090364519183",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "коллапс S₄(r): среднее |S₄⁹⁶/S₄⁴⁸ − 1| в полосе",
    "value": "0.005341251972030762",
    "verdict": "WIN",
    "note": ""
   }
  ],
  "L12": [
   {
    "test": "тождество Σ T(k) = 0 (консервативность нелинейного члена)",
    "value": "6.67164796175083e-07",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "тождество Π(0) = ε",
    "value": "6.671647961300834e-07",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "Π(0) против −dE/dt из траектории",
    "value": "0.005832464592206284",
    "verdict": "DRAW",
    "note": ""
   },
   {
    "test": "коллапс Π(k)/ε: среднее |Π⁹⁶/ε⁹⁶ − Π⁴⁸/ε⁴⁸| / Π⁴⁸/ε⁴⁸",
    "value": "0.015731085724838667",
    "verdict": "WIN",
    "note": ""
   }
  ],
  "L13": [
   {
    "test": "дрейф массы M (∀b > 0 — точное сохранение)",
    "value": "5.204170427930422e-16",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "тождество dP/dt = −ν⟨u(−∂²)^b u⟩ (спектр vs физ. поле)",
    "value": "0.0004458720811522506",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "самосходимость по N (512 → 1024, b = 5/4)",
    "value": "9.892907559692998e-08",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "самосходимость по dt (5e-4 → 1e-3, b = 5/4)",
    "value": "3.909264010051897e-09",
    "verdict": "WIN",
    "note": ""
   }
  ],
  "L16": [
   {
    "test": "наблюдаемый временной порядок IFK-RK2: min(p_E, p_Ω) ≥ 1.8",
    "value": "1.1367797315174024",
    "verdict": "DRAW",
    "note": ""
   },
   {
    "test": "монотонное убывание ошибки по N (из 4 величин)",
    "value": "3.0",
    "verdict": "DRAW",
    "note": ""
   },
   {
    "test": "r² экспоненциальной посадки err(N) ∝ e^(−cN), минимум",
    "value": "0.7182658469114507",
    "verdict": "DRAW",
    "note": ""
   },
   {
    "test": "насыщение сетки: err(72³) < err(48³) (из 4 величин)",
    "value": "3.0",
    "verdict": "DRAW",
    "note": ""
   },
   {
    "test": "максимум балансов энергии/энстрофии по прогонам L16",
    "value": "0.006616000624877914",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "невязка Ричардсона dt→0 при p = 2 (максимум)",
    "value": "2.004927495829388e-06",
    "verdict": "WIN",
    "note": ""
   }
  ],
  "L17": [
   {
    "test": "φ-алгебра (прил. Z.1): максимум остатка из 10 тождеств",
    "value": "4.440892098500626e-16",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "спектр Фибоначчи (табл. X.6): max |μ − φ| из 10 квадруплетов",
    "value": "0.0069660112501050975",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "монотонность Бине: |μ − φ| убывает с ростом индекса (нарушений)",
    "value": "0.0",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "RG-отображение μ→1+1/μ: откл. скорости от 1/φ² ≈ 0.382",
    "value": "1.3712290880406585e-08",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "нулев. дрейф: редуцированное условие (Кассини) vs прямое (невязка)",
    "value": "1.1802878748464264e-16",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "a·b·b·c: квадруплетов без решений нулевого дрейфа (из 6)",
    "value": "6.0",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "a·a·b·b: вырожденное семейство, φ-геометрия достижима (невязка)",
    "value": "1.282386484695645e-16",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "теорема C_s=0 (нечётность по x): max |C_s²| на симметричных",
    "value": "2.217780614073195e-18",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "a·b·b·c: сканов с num < 0 (backscatter → C_s=null), из 42",
    "value": "42.0",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "контрольные поля (пара 80/120, случайное): min C_s² > 0",
    "value": "3.7931886467994374e-05",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "тест мод (прил. Г): |ν̂(R₂)/ν_breath(D.5b) − 1|",
    "value": "0.7712437219515095",
    "verdict": "LOSS",
    "note": ""
   },
   {
    "test": "цепочка (D.6b)–(D.8): |τ_φ/322 − 1| при Γ₁=1, Γ₂=φ, R₂=1",
    "value": "14.241051513242317",
    "verdict": "LOSS",
    "note": ""
   },
   {
    "test": "DNS-мост, синтетика: |ρ̂/φ − 1| (восстановление известного ρ)",
    "value": "0.0009985706218573753",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "DNS-мост, TG 96³: срезов с квадруплетом 2+/2− (из 5)",
    "value": "5.0",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "кросс-язык Julia↔Python (ядро L17): max отн. откл.",
    "value": "1.893615124778226e-14",
    "verdict": "WIN",
    "note": ""
   }
  ]
 },
 "score": {
  "L1": {
   "win": 8,
   "draw": 0,
   "loss": 0,
   "total": 8
  },
  "L2": {
   "win": 7,
   "draw": 1,
   "loss": 0,
   "total": 8
  },
  "L3": {
   "win": 2,
   "draw": 0,
   "loss": 0,
   "total": 2
  },
  "L4": {
   "win": 8,
   "draw": 1,
   "loss": 0,
   "total": 9
  },
  "L5": {
   "win": 3,
   "draw": 0,
   "loss": 0,
   "total": 3
  },
  "L6": {
   "win": 6,
   "draw": 0,
   "loss": 0,
   "total": 6
  },
  "L7": {
   "win": 2,
   "draw": 0,
   "loss": 0,
   "total": 2
  },
  "L8": {
   "win": 3,
   "draw": 0,
   "loss": 0,
   "total": 3
  },
  "L11": {
   "win": 6,
   "draw": 0,
   "loss": 0,
   "total": 6
  },
  "L12": {
   "win": 3,
   "draw": 1,
   "loss": 0,
   "total": 4
  },
  "L13": {
   "win": 4,
   "draw": 0,
   "loss": 0,
   "total": 4
  },
  "L16": {
   "win": 2,
   "draw": 4,
   "loss": 0,
   "total": 6
  },
  "L17": {
   "win": 13,
   "draw": 0,
   "loss": 2,
   "total": 15
  }
 },
 "sec1629": {
  "rows": [
   {
    "test": "|u_num − u_exact|∞ (KdV, T=20)",
    "value": "9.812522794305778e-08",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "worst invariant drift (KdV)",
    "value": "2.898250216210041e-09",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "|u_num − u_Hirota|∞ (столкновение)",
    "value": "4.895485505862496e-08",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "worst invariant drift (столкновение)",
    "value": "1.7158551515654976e-09",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "b-mech M1_hilbert: worst drift",
    "value": "7.756558503380108e-10",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "b-mech M2_rodrigues: worst drift",
    "value": "7.243580004969167e-10",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "b-mech M3_nonlin: worst drift",
    "value": "1.6554357576588352e-06",
    "verdict": "DRAW",
    "note": ""
   },
   {
    "test": "theta scan: max norm identity dev",
    "value": "2.220446049250313e-16",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "mKdV soliton |u_num − u_exact|∞",
    "value": "4.168587697250814e-11",
    "verdict": "WIN",
    "note": ""
   },
   {
    "test": "BBM soliton |u_num − u_exact|∞",
    "value": "6.212859052658308e-12",
    "verdict": "WIN",
    "note": "u = 3c sech²(½√(c/(1+c))(x−(1+c)t))"
   },
   {
    "test": "Kawahara: max(|ΔM|, |ΔP|/P)",
    "value": "1.090273704651423e-13",
    "verdict": "WIN",
    "note": "M и P сохраняются точно (граничные члены)"
   },
   {
    "test": "spectral convergence (err ↓ with N)",
    "value": "0.0",
    "verdict": "WIN",
    "note": "2.9e+00 -> 9.0e+00 -> 1.6e-04"
   }
  ],
  "score": {
   "win": 11,
   "draw": 1,
   "loss": 0,
   "total": 12
  }
 }
};
