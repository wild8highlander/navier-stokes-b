// Auto-generated from nsb-lab-multilang/julia/nsb_lab_standalone.jl (NSB_FLOWS).
// Do not edit by hand.
export const FLOWS = [
 {
  "id": "katrina",
  "ru": "Ураган Катрина (2005)",
  "en": "Hurricane Katrina (2005)",
  "cat": "hurricane",
  "medium": "air",
  "src": "NHC Tropical Cyclone Report AL122005 (Knabb et al.)",
  "doc": [
   {
    "k": "1-мин устойчивый ветер",
    "v": "77 м/с (150 уз)"
   },
   {
    "k": "минимальное давление",
    "v": "902 гПа"
   },
   {
    "k": "радиус макс. ветра",
    "v": "37 км"
   },
   {
    "k": "широта пика",
    "v": "25.7° с.ш."
   }
  ],
  "U": 77.0,
  "L": 37000.0,
  "width": 20000.0,
  "lat": 25.7,
  "nu": 100.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "vortex"
 },
 {
  "id": "haiyan",
  "ru": "Тайфун Хайян (2013)",
  "en": "Typhoon Haiyan (2013)",
  "cat": "hurricane",
  "medium": "air",
  "src": "JTWC Best Track 31W; NDRRMC Philippines",
  "doc": [
   {
    "k": "1-мин устойчивый ветер",
    "v": "87 м/с (170 уз)"
   },
   {
    "k": "мин. давление",
    "v": "895 гПа"
   },
   {
    "k": "радиус макс. ветра",
    "v": "15–20 км"
   },
   {
    "k": "широта",
    "v": "≈8° с.ш."
   }
  ],
  "U": 87.0,
  "L": 18000.0,
  "width": 10000.0,
  "lat": 8.0,
  "nu": 100.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "vortex"
 },
 {
  "id": "patricia",
  "ru": "Ураган Патрисия (2015)",
  "en": "Hurricane Patricia (2015)",
  "cat": "hurricane",
  "medium": "air",
  "src": "NHC Tropical Cyclone Report EP202015 (Kimberlain et al.)",
  "doc": [
   {
    "k": "1-мин устойчивый ветер",
    "v": "95 м/с (185 уз) — рекорд В. Тихого океана"
   },
   {
    "k": "мин. давление",
    "v": "872 гПа"
   },
   {
    "k": "радиус макс. ветра",
    "v": "≈8 км"
   },
   {
    "k": "широта",
    "v": "≈19° с.ш."
   }
  ],
  "U": 95.0,
  "L": 8000.0,
  "width": 5000.0,
  "lat": 19.0,
  "nu": 100.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "vortex"
 },
 {
  "id": "redspot",
  "ru": "Большое красное пятно (Юпитер)",
  "en": "Great Red Spot (Jupiter)",
  "cat": "space",
  "medium": "gas",
  "src": "Voyager 1/2 (1979); Cassini (2000); Juno (2019–2021)",
  "doc": [
   {
    "k": "поперечник",
    "v": "≈16 350 × 11 000 км"
   },
   {
    "k": "скорости ветра",
    "v": "100–120 м/с"
   },
   {
    "k": "период вращения",
    "v": "≈4–6 сут"
   },
   {
    "k": "широта",
    "v": "22° ю.ш."
   }
  ],
  "U": 110.0,
  "L": 8000000.0,
  "width": 3000000.0,
  "lat": 22.0,
  "nu": 10000.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "vortex"
 },
 {
  "id": "hexagon",
  "ru": "Сатурн: северный гексагон",
  "en": "Saturn north polar hexagon",
  "cat": "space",
  "medium": "gas",
  "src": "Voyager (1980–81); Cassini (2006–2017, SAY/LeBeau)",
  "doc": [
   {
    "k": "широтa",
    "v": "78° с.ш."
   },
   {
    "k": "скорость струи",
    "v": "≈100 м/с"
   },
   {
    "k": "период вращения",
    "v": "≈10.7 ч"
   },
   {
    "k": "число волн",
    "v": "m = 6"
   }
  ],
  "U": 100.0,
  "L": 14500000.0,
  "width": 2000000.0,
  "lat": 78.0,
  "nu": 10000.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "jet"
 },
 {
  "id": "jetstream",
  "ru": "Полярное струйное течение",
  "en": "Polar jet stream",
  "cat": "jet",
  "medium": "air",
  "src": "радиозондирования WMO; ICAO Annex 3 (климатология)",
  "doc": [
   {
    "k": "скорость ядра",
    "v": "50–80 м/с"
   },
   {
    "k": "высота",
    "v": "9–12 км"
   },
   {
    "k": "ширина",
    "v": "200–400 км"
   },
   {
    "k": "широтa",
    "v": "30–60°"
   }
  ],
  "U": 70.0,
  "L": 300000.0,
  "width": 150000.0,
  "lat": 45.0,
  "nu": 50.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "jet"
 },
 {
  "id": "karman",
  "ru": "Дорожка Кармана (облака за о-вами)",
  "en": "von Kármán vortex street",
  "cat": "jet",
  "medium": "air",
  "src": "Landsat 5 (14.09.1989, о. Чеджу); MODIS Aqua (о. Хуан-Фернандес)",
  "doc": [
   {
    "k": "диаметр острова",
    "v": "2–5 км"
   },
   {
    "k": "ветер",
    "v": "≈10 м/с"
   },
   {
    "k": "число Струхаля",
    "v": "≈0.2"
   },
   {
    "k": "период схода вихрей",
    "v": "2–6 ч"
   }
  ],
  "U": 10.0,
  "L": 3000.0,
  "width": 1500.0,
  "lat": 33.0,
  "nu": 50.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "jet"
 },
 {
  "id": "gulfstream",
  "ru": "Гольфстрим",
  "en": "Gulf Stream",
  "cat": "current",
  "medium": "water",
  "src": "Franklin–Folger map (1768); Pegasus sections (Halkin & Rossby, 1985)",
  "doc": [
   {
    "k": "макс. скорость",
    "v": "2.0–2.5 м/с"
   },
   {
    "k": "ширина",
    "v": "≈100 км"
   },
   {
    "k": "расход",
    "v": "≈30 Св"
   },
   {
    "k": "широтa",
    "v": "35–40° с.ш."
   }
  ],
  "U": 2.2,
  "L": 100000.0,
  "width": 50000.0,
  "lat": 37.0,
  "nu": 1.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "jet"
 },
 {
  "id": "kuroshio",
  "ru": "Куросио",
  "en": "Kuroshio Current",
  "cat": "current",
  "medium": "water",
  "src": "ASUKA/JCOPE Observations; Kawabe (1988)",
  "doc": [
   {
    "k": "макс. скорость",
    "v": "1.5–2.0 м/с"
   },
   {
    "k": "ширина",
    "v": "≈80 км"
   },
   {
    "k": "расход",
    "v": "20–30 Св"
   },
   {
    "k": "широтa",
    "v": "≈33° с.ш."
   }
  ],
  "U": 1.8,
  "L": 80000.0,
  "width": 40000.0,
  "lat": 33.0,
  "nu": 1.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "jet"
 },
 {
  "id": "agulhas",
  "ru": "Игольное течение",
  "en": "Agulhas Current",
  "cat": "current",
  "medium": "water",
  "src": "Lutjeharms (2006); ACT array (2010–2013)",
  "doc": [
   {
    "k": "макс. скорость",
    "v": "2.0–2.5 м/с"
   },
   {
    "k": "ширина",
    "v": "≈100–150 км"
   },
   {
    "k": "расход",
    "v": "≈70 Св"
   },
   {
    "k": "ретрофлексия",
    "v": "20° в.д."
   }
  ],
  "U": 2.2,
  "L": 120000.0,
  "width": 60000.0,
  "lat": -35.0,
  "nu": 1.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "jet"
 },
 {
  "id": "acc",
  "ru": "Антарктическое циркумполярное течение",
  "en": "Antarctic Circumpolar Current",
  "cat": "current",
  "medium": "water",
  "src": "WOCE/SR1b sections; Drake Passage transport (Meredith et al.)",
  "doc": [
   {
    "k": "расход",
    "v": "130–150 Св — крупнейший на Земле"
   },
   {
    "k": "скорости",
    "v": "0.3–0.7 м/с"
   },
   {
    "k": "широтa",
    "v": "50–60° ю.ш."
   },
   {
    "k": "ширина",
    "v": "≈800 км"
   }
  ],
  "U": 0.5,
  "L": 800000.0,
  "width": 400000.0,
  "lat": -55.0,
  "nu": 1.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "jet"
 },
 {
  "id": "draupner",
  "ru": "Волна-убийца «Драупнер» (1995)",
  "en": "Draupner rogue wave (1995)",
  "cat": "wave",
  "medium": "water",
  "src": "Haver (2004), Statoil laser record, North Sea, 01.01.1995 15:20 UTC",
  "doc": [
   {
    "k": "высота волны H_max",
    "v": "25.6 м"
   },
   {
    "k": "фоновая H_s",
    "v": "11.9 м"
   },
   {
    "k": "глубина",
    "v": "70 м"
   },
   {
    "k": "крутизна",
    "v": "критическая ≈ kA = 0.39"
   }
  ],
  "U": 15.0,
  "L": 200.0,
  "width": 100.0,
  "lat": 58.0,
  "nu": 1e-06,
  "depth": 70.0,
  "H": 25.6,
  "lam": 200.0,
  "model": "wave"
 },
 {
  "id": "tohoku",
  "ru": "Цунами Тохоку (2011)",
  "en": "Tōhoku tsunami (2011)",
  "cat": "wave",
  "medium": "water",
  "src": "NOAA DART buoys 21414/21418; JMA; GPS buoys NOWPHAS",
  "doc": [
   {
    "k": "высота в открытом океане",
    "v": "1.8 м (DART)"
   },
   {
    "k": "макс. накат",
    "v": "40.5 м (Мияко)"
   },
   {
    "k": "скорость",
    "v": "≈800 км/ч (глубина 4000 м)"
   },
   {
    "k": "магнитуда",
    "v": "M9.1"
   }
  ],
  "U": 200.0,
  "L": 200000.0,
  "width": 100000.0,
  "lat": 38.3,
  "nu": 1e-06,
  "depth": 4000.0,
  "H": 1.8,
  "lam": 200000.0,
  "model": "wave"
 },
 {
  "id": "qiantang",
  "ru": "Приливной бор Цяньтан",
  "en": "Qiantang tidal bore",
  "cat": "wave",
  "medium": "water",
  "src": "Hangzhou Bay surveys; Song-dynasty chronicles; CHINA tides",
  "doc": [
   {
    "k": "высота бора",
    "v": "до 9 м"
   },
   {
    "k": "скорость",
    "v": "6–9 м/с"
   },
   {
    "k": "приливная амплитуда",
    "v": "до 8.9 м"
   },
   {
    "k": "ширина залива",
    "v": "≈100 км"
   }
  ],
  "U": 8.0,
  "L": 50000.0,
  "width": 20000.0,
  "lat": 30.4,
  "nu": 1e-06,
  "depth": 10.0,
  "H": 9.0,
  "lam": 50000.0,
  "model": "wave"
 },
 {
  "id": "reynolds",
  "ru": "Течение Рейнольдса в трубе (1883)",
  "en": "Reynolds pipe flow (1883)",
  "cat": "lab",
  "medium": "water",
  "src": "Reynolds O., Phil. Trans. R. Soc. 174 (1883)",
  "doc": [
   {
    "k": "критическое Re",
    "v": "≈2300 (окрашенная струя)"
   },
   {
    "k": "диаметр трубы",
    "v": "2.6 см"
   },
   {
    "k": "скорость при переходе",
    "v": "≈0.09 м/с"
   },
   {
    "k": "ламинарный профиль",
    "v": "Пуазёйль"
   }
  ],
  "U": 0.09,
  "L": 0.026,
  "width": 0.013,
  "lat": 999.0,
  "nu": 1e-06,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "vortex"
 },
 {
  "id": "taylorcouette",
  "ru": "Тейлор–Куэтт вихри (1923)",
  "en": "Taylor–Couette vortices (1923)",
  "cat": "lab",
  "medium": "water",
  "src": "Taylor G.I., Phil. Trans. R. Soc. A 223 (1923)",
  "doc": [
   {
    "k": "внутр. радиус",
    "v": "3.55 см"
   },
   {
    "k": "зазор",
    "v": "0.42 см"
   },
   {
    "k": "критич. число Тейлора",
    "v": "Ta_c ≈ 1708 (аналог Ra)"
   },
   {
    "k": "вихри",
    "v": "тороидальные ячейки"
   }
  ],
  "U": 0.5,
  "L": 0.0042,
  "width": 0.0021,
  "lat": 999.0,
  "nu": 1e-06,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "vortex"
 },
 {
  "id": "benard",
  "ru": "Конвекция Бенара–Рэлея",
  "en": "Bénard–Rayleigh convection",
  "cat": "lab",
  "medium": "water",
  "src": "Bénard (1900); Rayleigh (1916); Chandrasekhar (1961)",
  "doc": [
   {
    "k": "критическое Ra",
    "v": "1708"
   },
   {
    "k": "размер ячейки",
    "v": "≈2 глубины"
   },
   {
    "k": "глубина слоя",
    "v": "≈1 см (классика)"
   },
   {
    "k": "ΔT крит.",
    "v": "по формуле Рэлея"
   }
  ],
  "U": 0.001,
  "L": 0.02,
  "width": 0.01,
  "lat": 999.0,
  "nu": 1e-06,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "vortex"
 },
 {
  "id": "moore",
  "ru": "Торнадо Бридж-Крик–Мур (1999)",
  "en": "Bridge Creek–Moore tornado (1999)",
  "cat": "storm",
  "medium": "air",
  "src": "Wurman & Alexander (2005), DOW-III радар: 301±20 миль/ч",
  "doc": [
   {
    "k": "макс. ветер",
    "v": "135 м/с (301 миль/ч) — рекорд DOW"
   },
   {
    "k": "радиус ядра",
    "v": "≈250 м"
   },
   {
    "k": "широта",
    "v": "35.3° с.ш."
   },
   {
    "k": "трасса",
    "v": "61 км"
   }
  ],
  "U": 135.0,
  "L": 500.0,
  "width": 250.0,
  "lat": 35.3,
  "nu": 100.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "vortex"
 },
 {
  "id": "mtwashington",
  "ru": "Порыв на горе Вашингтон (1934)",
  "en": "Mount Washington gust (1934)",
  "cat": "storm",
  "medium": "air",
  "src": "Mount Washington Observatory, 12.04.1934 (Salisbury crew)",
  "doc": [
   {
    "k": "порыв",
    "v": "103.3 м/с (231 миль/ч) — мировой рекорд поверхности"
   },
   {
    "k": "высота станции",
    "v": "1917 м"
   },
   {
    "k": "широта",
    "v": "44.3° с.ш."
   },
   {
    "k": "лёд",
    "v": "обледенение приборов"
   }
  ],
  "U": 103.0,
  "L": 10000.0,
  "width": 5000.0,
  "lat": 44.3,
  "nu": 100.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "jet"
 },
 {
  "id": "kelvinhelmholtz",
  "ru": "Вихри Кельвина–Гельмгольца",
  "en": "Kelvin–Helmholtz billows",
  "cat": "jet",
  "medium": "air",
  "src": "Thorpe (1968, JFM); фото Breckenridge CO (2016); aircraft observations",
  "doc": [
   {
    "k": "сдвиг скорости",
    "v": "10 м/с на 100 м"
   },
   {
    "k": "критерий",
    "v": "Ri = 0.25"
   },
   {
    "k": "масштаб биллоу",
    "v": "≈200–500 м"
   },
   {
    "k": "высота",
    "v": "3–4 км AGL"
   }
  ],
  "U": 10.0,
  "L": 300.0,
  "width": 150.0,
  "lat": 39.0,
  "nu": 50.0,
  "depth": 0.0,
  "H": 0.0,
  "lam": 0.0,
  "model": "jet"
 }
];
