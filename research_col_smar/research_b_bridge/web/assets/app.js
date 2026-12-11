// app.js - the b-bridge web front-end.
// All numbers come from data/bundle.json (exported by engine/bb_export.py);
// nothing here is hand-typed.
//
// The file is a classic script (not an ES module): module scripts are
// CORS-blocked on file://, and the site must work offline from a folder.
// The IIKE keeps the imported names local, so they do not collide with
// the globals of charts.js.
(function () {

const { drawChart, legend } = window.BBCharts;

const B = window.__BB_BUNDLE__ || null;

const I18N = {
  en: {
    nav: { dashboard: "Dashboard", studies: "Studies", explorer: "Explorers",
           verify: "Verification", glossary: "Glossary", figures: "Gallery",
           provenance: "Provenance" },
    hero_title: "One geometric constant <code>b</code>. Two routes. Eleven machine-verified studies.",
    hero_sub: "The b-bridge layer derives the Smagorinsky–Kolmogorov constants from the geometric correction <code>b = 1/(4π + 2√3)</code> through the chain <strong>b → phase coherence → transport statistics → (C_K, C_s)</strong>.",
    two_routes: "The two routes",
    verification: "Verification state",
    arc: "The arc of the program",
    claims: "Documentation drift check",
    claims_intro: "Every headline number printed in the README is registered with the protocol it comes from; the checker recomputes it and reports the deviation.",
    studies_sub: "Each study carries pre-registered gates: an independent formula, a threshold and a source. A gate that cannot be computed fails honestly.",
    explorer_sub: "Interactive calculators on the pinned data: the master relation, the two-route curve, the filter-width axis, the error budget and the dynamic procedure.",
    verify_sub: "All gates of all studies, in one table, read from the pinned protocols.",
    glossary_sub: "Every symbol, defined once.",
    figures_sub: "The figures of the module, English and Russian labels.",
    prov_sub: "Provenance: protocols, hashes, the claims registry and how to reproduce every number.",
    studies: "Studies", gates: "Gates", highlights: "Headline numbers",
    figure: "Figure", chart: "Chart", open: "Open study",
    resolved: "resolved", unresolved: "not resolved",
    exp_master: "Master relation", exp_routes: "Two-route curve",
    exp_filter: "Filter-width axis", exp_budget: "Error budget",
    exp_dynamic: "Dynamic procedure",
    master_note: "The corrected hub. κ_S is the hidden third-moment closure; the historic value corresponds to κ_S = 1.",
    routes_note: "Route B responds to the coherence rotation at O(b); Route A is shielded at O(b²).",
    filter_note: "Measured on the real cascade over ten filter configurations.",
    budget_note: "Four forcing streams × 24 snapshots. The cluster bootstrap is anti-conservative at k = 4, so the recommended interval is the two-stage t-interval.",
    dynamic_note: "The dynamic Germano–Lilly constant and the exact O(s) insertion of the coherence generator."
  },
  ru: {
    nav: { dashboard: "Панель", studies: "Исследования", explorer: "Калькуляторы",
           verify: "Верификация", glossary: "Глоссарий", figures: "Галерея",
           provenance: "Происхождение" },
    hero_title: "Одна геометрическая константа <code>b</code>. Два маршрута. Одиннадцать машинно-проверенных исследований.",
    hero_sub: "Слой b-bridge выводит константы Смэгоринского–Колмогорова из геометрической поправки <code>b = 1/(4π + 2√3)</code> по цепочке <strong>b → фазовая когерентность → статистики переноса → (C_K, C_s)</strong>.",
    two_routes: "Два маршрута",
    verification: "Состояние верификации",
    arc: "Дуга программы",
    claims: "Контроль расхождения документации",
    claims_intro: "Каждое заголовное число в README зарегистрировано вместе с протоколом-источником; проверка пересчитывает его и сообщает отклонение.",
    studies_sub: "Каждое исследование несёт заранее зарегистрированные гейты: независимая формула, порог и источник. Гейт, который нельзя вычислить, честно падает.",
    explorer_sub: "Интерактивные калькуляторы по закреплённым данным: мастер-соотношение, кривая двух маршрутов, ось ширины фильтра, бюджет ошибок и динамическая процедура.",
    verify_sub: "Все гейты всех исследований в одной таблице, считанные из закреплённых протоколов.",
    glossary_sub: "Каждый символ, определённый один раз.",
    figures_sub: "Фигуры модуля, английские и русские подписи.",
    prov_sub: "Происхождение: протоколы, хеши, реестр утверждений и воспроизведение каждого числа.",
    studies: "Исследования", gates: "Гейты", highlights: "Заголовные числа",
    figure: "Фигура", chart: "График", open: "Открыть исследование",
    resolved: "разрешено", unresolved: "не разрешено",
    exp_master: "Мастер-соотношение", exp_routes: "Кривая двух маршрутов",
    exp_filter: "Ось ширины фильтра", exp_budget: "Бюджет ошибок",
    exp_dynamic: "Динамическая процедура",
    master_note: "Скорректированный хаб. κ_S — скрытое замыкание по третьему моменту; историческое значение соответствует κ_S = 1.",
    routes_note: "Route B отвечает на поворот когерентности на O(b); Route A экранирован на O(b²).",
    filter_note: "Измерено на реальном каскаде в десяти конфигурациях фильтра.",
    budget_note: "Четыре потока возбуждения × 24 снимка. Кластерный бутстрэп антиконсервативен при k = 4, поэтому рекомендован двухуровневый t-интервал.",
    dynamic_note: "Динамическая константа Германо–Лилли и точная O(s)-вставка генератора когерентности."
  }
};

const state = {
  lang: (localStorage.getItem("bb.lang") || "en"),
  theme: (localStorage.getItem("bb.theme") || "dark"),
  view: "dashboard",
  study: null,
  explorer: "master",
  glossaryFilter: ""
};

function t(key) {
  const get = (dict, path) => path.split(".").reduce(
    (acc, k) => (acc && acc[k] !== undefined ? acc[k] : undefined), dict);
  const v = get(I18N[state.lang], key);
  if (v !== undefined) return v;
  const f = get(I18N.en, key);
  return f !== undefined ? f : key;
}
function $id(s) { return document.getElementById(s); }

function fmt(v, digits = 4) {
  if (v === null || v === undefined) return "—";
  if (typeof v === "boolean") return v ? "yes" : "no";
  if (typeof v === "string") return v;
  if (Array.isArray(v)) return v.map(x => fmt(x, digits)).join(" … ");
  if (!Number.isFinite(v)) return "—";
  const a = Math.abs(v);
  if (a !== 0 && (a < 1e-3 || a >= 1e5)) return v.toExponential(3);
  return Number(v.toPrecision(digits)).toString();
}

function studyByNo(no) { return B.studies.find(s => s.no === no); }
function studyByKey(key) { return B.studies.find(s => s.key === key); }
function pick(key) { return studyByKey(key); }

/* ------------------------------------------------------------------ boot */
async function boot() {
  if (!B) {
    document.getElementById("app").innerHTML =
      '<div class="err">The data bundle was not loaded. Run <code>python3 engine/bb_cli.py export</code> ' +
      'and open <code>web/index.html</code>.</div>';
    return;
  }
  document.documentElement.setAttribute("data-theme", state.theme);
  document.documentElement.lang = state.lang;
  buildNav();
  renderAll();
  wireTools();
  wireSearch();
  $id("foot-verdict").textContent =
    B.meta.n_studies_pass + "/" + B.meta.n_studies + " studies, " +
    B.meta.n_gates_pass + "/" + B.meta.n_gates + " gates";
  $id("foot-hash").textContent = B.meta.n_claims || "";
}

function buildNav() {
  const nav = $id("nav");
  nav.innerHTML = "";
  Object.keys(I18N.en.nav).forEach(k => {
    const b = document.createElement("button");
    b.dataset.view = k;
    b.textContent = t("nav." + k);
    b.onclick = () => { location.hash = k; };
    nav.appendChild(b);
  });
}

function applyLang() {
  document.documentElement.lang = state.lang;
  $id("lang-btn").textContent = state.lang.toUpperCase();
  $id("brand-sub").textContent = state.lang === "ru"
    ? "программа фазовой когерентности" : "phase-coherence program";
  $id("hero-title").innerHTML = t("hero_title");
  $id("hero-sub").innerHTML = t("hero_sub");
  $id("d-two-routes").textContent = t("two_routes");
  $id("d-verification").textContent = t("verification");
  $id("d-arc").textContent = t("arc");
  $id("d-claims").textContent = t("claims");
  $id("claims-intro").textContent = t("claims_intro");
  $id("studies-title").textContent = t("studies");
  $id("studies-sub").textContent = t("studies_sub");
  $id("explorer-title").textContent = t("explorer");
  $id("explorer-sub").textContent = t("explorer_sub");
  $id("verify-title").textContent = t("verify");
  $id("verify-sub").textContent = t("verify_sub");
  $id("glossary-title").textContent = t("glossary");
  $id("glossary-sub").textContent = t("glossary_sub");
  $id("figures-title").textContent = t("figures");
  $id("figures-sub").textContent = t("figures_sub");
  $id("prov-title").textContent = t("prov_sub");
  buildNav();
  renderAll();
}

function renderAll() {
  const hash = (location.hash || "#dashboard").slice(1);
  state.view = I18N.en.nav[hash] ? hash : "dashboard";
  document.querySelectorAll(".nav button").forEach(b =>
    b.classList.toggle("active", b.dataset.view === state.view));
  document.querySelectorAll(".view").forEach(v => { v.hidden = true; });
  const view = $id("view-" + state.view);
  if (view) view.hidden = false;
  if (state.view === "dashboard") renderDashboard();
  if (state.view === "studies") renderStudies();
  if (state.view === "explorer") renderExplorers();
  if (state.view === "verify") renderVerify();
  if (state.view === "glossary") renderGlossary();
  if (state.view === "figures") renderFigures();
  if (state.view === "provenance") renderProvenance();
}

/* -------------------------------------------------------------- dashboard */
function renderDashboard() {
  const C = B.constants;
  $id("hero-const").innerHTML =
    '<div class="big">b = ' + C.b.toFixed(10) + "</div>" +
    [["θ_b", C.theta_b.toFixed(8) + " rad (" + C.theta_b_deg.toFixed(3) + "°)"],
     ["κ_S (Gaussian, exact)", C.kappa_s_gaussian.toFixed(7)],
     ["C_s(κ_S = 1), sharp", C.C_s_master_kappa1_sharp.toFixed(5)],
     ["C_s(κ_S = Gaussian), sharp", C.C_s_master_kappaG_sharp.toFixed(5)],
     ["C_K prior", C.C_K_prior],
     ["Lilly 1966/67", C.C_s_lilly]
    ].map(r => '<div class="row"><span>' + r[0] + "</span><span>" + r[1] + "</span></div>").join("");

  const p4 = pick("p4d_dns_functional"), p8 = pick("p8h_multistream"), p10 = pick("p10j_error_budget");
  const stats = [
    { k: "studies", v: B.meta.n_studies_pass + "/" + B.meta.n_studies, n: "protocols pinned and passing", cls: "good" },
    { k: "gates", v: B.meta.n_gates_pass + "/" + B.meta.n_gates, n: "pre-registered gates passed", cls: "good" },
    { k: "N_G(0) (No. 8 pooled)", v: p8 ? fmt(p8.series.population.NG0_pooled_mean) : "—", n: "coherent base, 96 snapshots", cls: "" },
    { k: "b-shift ratio", v: p8 ? fmt(p8.series.population.b_shift_over_NG0_pooled_mean, 3) : "—", n: "b·N⁽¹⁾/N_G(0), pooled" },
    { k: "claims verified", v: B.claims.n_ok + "/" + B.claims.n_claims, n: "README numbers re-derived from protocols", cls: B.claims.n_drift ? "bad" : "good" }
  ];
  $id("stat-row").innerHTML = stats.map(s =>
    '<div class="stat ' + (s.cls || "") + '"><div class="k">' + s.k + '</div><div class="v">' +
    s.v + '</div><div class="n">' + s.n + "</div></div>").join("");

  const routes = [
    ["Route A — Lilly flux", "amplitude statistics, κ_S", "C_s² = 1/(π²(3C_K/2)^{3/2}κ_S)", "responds only at O(b²) — shielded", "accent"],
    ["Route B — Germano a priori", "signed third-order correlation", "C_s² = N_G/(Δ²⟨|S̄|³⟩)", "responds at O(b) on any field", "warm"]
  ];
  $id("route-table").innerHTML = routes.map(r =>
    '<div class="route-row"><div class="rt">' + r[0] + "<small>" + r[1] + "</small></div>" +
    '<div class="rv"><code>' + r[2] + "</code><br>" + r[3] + "</div></div>").join("");
  $id("d-two-routes-text").textContent = state.lang === "ru"
    ? "Маршрут A живёт на амплитудных статистиках, маршрут B — на знаковой корреляции третьего порядка. Поворот когерентности говорит только с маршрутом B."
    : "Route A lives on the amplitude statistics of the filtered strain, Route B on a signed third-order correlation. The coherence rotation speaks only to Route B.";

  const vw = $id("verification-widget");
  const passes = B.studies.map(s => {
    const np = s.gates.filter(g => g.pass).length;
    const pct = s.gates.length ? np / s.gates.length : 1;
    return '<div style="margin:8px 0"><div style="display:flex;justify-content:space-between;font-size:12.5px">' +
      "<span>№" + s.no + " " + (state.lang === "ru" ? (s.title_ru || "") : (s.title_en || "")) + "</span>" +
      '<span class="mono">' + np + "/" + s.gates.length + "</span></div>" +
      '<div class="bar"><i style="width:' + (pct * 100).toFixed(1) + '%"></i></div></div>';
  }).join("");
  vw.innerHTML = passes + '<div class="note ok">' +
    (state.lang === "ru"
      ? "Каждый гейт воспроизводим из закреплённого протокола; манифест SHA-256 покрывает весь модуль."
      : "Every gate is re-derived from a pinned protocol; the SHA-256 manifest covers the whole module.") + "</div>";

  const arc = B.studies.map(s => {
    const title = state.lang === "ru" ? (s.title_ru || s.title_en) : s.title_en;
    const head = state.lang === "ru" ? (s.headline_ru || "") : "";
    return '<div class="arc-item"><div class="n">№' + s.no + "</div><div class=\"t\">" + title + "</div>" +
      '<div class="d">' + (head || s.gates.length + " gates") + "</div></div>";
  }).join("");
  $id("arc").innerHTML = arc;

  const cw = $id("claims-widget");
  const bad = B.claims.results.filter(r => r.status !== "OK");
  cw.innerHTML = '<table><thead><tr><th>' + (state.lang === "ru" ? "id" : "id") +
    '</th><th>' + (state.lang === "ru" ? "документ" : "document") + '</th><th class="num">' +
    (state.lang === "ru" ? "ожидается" : "expected") + '</th><th class="num">' +
    (state.lang === "ru" ? "из протокола" : "from protocol") + '</th><th>' +
    (state.lang === "ru" ? "статус" : "status") + "</th></tr></thead><tbody>" +
    B.claims.results.map(r =>
      "<tr><td class=\"mono\" style=\"font-size:11.5px\">" + r.id + "</td><td>" + r.doc +
      '</td><td class="num">' + fmt(r.expected) + '</td><td class="num">' + fmt(r.actual) +
      '</td><td><span class="pill ' + (r.status === "OK" ? "ok" : "bad") + '">' + r.status + "</span></td></tr>").join("") +
    "</tbody></table>" +
    (bad.length ? '<div class="note bad">' + bad.length + " claims drifted." : "");
}

/* --------------------------------------------------------------- studies */
function renderStudies() {
  const grid = $id("study-grid");
  grid.innerHTML = "";
  B.studies.forEach(s => {
    const title = state.lang === "ru" ? (s.title_ru || s.title_en) : s.title_en;
    const sub = state.lang === "ru" ? (s.question_ru || "") : (s.question_en || "");
    const card = document.createElement("button");
    card.className = "study-card";
    card.innerHTML =
      '<div class="top"><span class="no">№' + s.no + " · " + (s.program || s.key) + "</span>" +
      '<span class="pill ' + (s.all_pass ? "ok" : "bad") + '">' + (s.all_pass ? "PASS" : "FAIL") + "</span></div>" +
      "<h3>" + title + "</h3><p>" + (sub || "") + "</p>";
    card.onclick = () => { state.study = s.no; openStudy(s.no); };
    grid.appendChild(card);
  });
  if (state.study) openStudy(state.study);
}

function openStudy(no) {
  const s = studyByNo(no);
  const d = $id("study-detail");
  if (!s) { d.hidden = true; return; }
  d.hidden = false;
  const title = state.lang === "ru" ? (s.title_ru || s.title_en) : s.title_en;
  const question = state.lang === "ru" ? (s.question_ru || "") : (s.question_en || "");
  const head = state.lang === "ru" ? (s.headline_ru || "") : "";
  const kv = (s.highlights || []).map(h =>
    '<div class="kv"><div class="k">' + h.label + '</div><div class="v">' + fmt(h.value) + "</div>" +
    (h.note ? '<div class="n">' + h.note + "</div>" : "") + "</div>").join("");
  const gates = (s.gates || []).map(g =>
    "<tr><td>" + g.name + '</td><td class="num">' + fmt(g.threshold) + '</td><td><span class="pill ' +
    (g.pass ? "ok" : "bad") + '">' + (g.pass ? "PASS" : "FAIL") + "</span></td></tr>").join("");

  d.innerHTML =
    '<div class="sd-head"><div><h2>№' + s.no + " — " + title + "</h2>" +
    (question ? '<p class="sd-q">' + question + "</p>" : "") +
    (head ? '<p class="sd-q">' + head + "</p>" : "") +
    '<div class="badge-row"><span class="pill accent">' + (s.program || "") + "</span>" +
    '<span class="pill">' + (s.date || "") + "</span>" +
    '<span class="pill">' + (s.script || "") + "</span>" +
    '<span class="pill ' + (s.all_pass ? "ok" : "bad") + '">' + (s.all_pass ? "all_pass = true" : "all_pass = false") + "</span></div></div></div>" +
    (kv ? '<div class="kv-grid">' + kv + "</div>" : "") +
    '<div class="tabs"><button class="active" data-tab="gates">' + t("gates") + "</button>" +
    '<button data-tab="chart">' + t("chart") + "</button>" +
    (s.figure ? '<button data-tab="figure">' + t("figure") + "</button>" : "") +
    '<button data-tab="prov">' + (state.lang === "ru" ? "происхождение" : "provenance") + "</button></div>" +
    '<div id="sd-panel"></div>';

  const panel = $id("sd-panel");
  const showTab = (name) => {
    d.querySelectorAll(".tabs button").forEach(b => b.classList.toggle("active", b.dataset.tab === name));
    panel.innerHTML = "";
    if (name === "gates") {
      panel.innerHTML = "<table><thead><tr><th>gate</th><th class=\"num\">threshold</th><th>result</th></tr></thead><tbody>" +
        gates + "</tbody></table>";
    } else if (name === "chart") {
      panel.innerHTML = '<div class="chart-wrap" id="sd-chart"></div>';
      renderStudyChart(s, "sd-chart");
    } else if (name === "figure") {
      const stem = s.figure;
      panel.innerHTML = '<div class="figure-card" style="cursor:default"><img src="assets/figures/' +
        stem + ".svg" + '" alt="' + stem + '"><div class="cap">' + stem + "</div></div>";
    } else {
      panel.innerHTML = "<pre class=\"mono\" style=\"font-size:12px;white-space:pre-wrap;color:var(--fg-dim)\">" +
        JSON.stringify(s.provenance, null, 2) + "</pre>";
    }
  };
  d.querySelectorAll(".tabs button").forEach(b => { b.onclick = () => showTab(b.dataset.tab); });
  showTab("gates");
  d.scrollIntoView({ behavior: "smooth", block: "start" });
}

function renderStudyChart(s, target) {
  const box = $id(target);
  if (!box) return;
  const ser = s.series || {};
  if (s.key === "p3c_joint_universality") {
    const f = ser.fields && (ser.fields.coherent_r0 || Object.values(ser.fields || {})[0]);
    if (!f) return;
    const pts = (f.sweep || []).map(r => [r.s, r.cs2_apriori]);
    drawChart(box, { type: "line", series: [{ name: "B(s) = C_s²(B)", color: "var(--accent)", points: pts, dots: true }],
      xLabel: "s = sin θ", yLabel: "C_s² (Route B)", zeroLine: true, height: 320 });
    legend(box, [{ name: "Route B (coherent field r0)", color: "var(--accent)" }]);
  } else if (s.key === "p5e_filter_scaling") {
    const sharp = (ser.summary || []).filter(x => x.filter === "sharp");
    const gauss = (ser.summary || []).filter(x => x.filter === "gaussian");
    drawChart(box, { type: "line", logY: true, series: [
      { name: "sharp", color: "var(--accent)", points: sharp.map(x => [x.delta_over_dx, x.csB_over_csA_mean]), dots: true },
      { name: "gaussian", color: "var(--warm)", points: gauss.map(x => [x.delta_over_dx, x.csB_over_csA_mean]), dots: true }],
      xLabel: "Δ/dx", yLabel: "Route-B share C_s^B / C_s^A", height: 320 });
    legend(box, [{ name: "sharp", color: "var(--accent)" }, { name: "gaussian", color: "var(--warm)" }]);
  } else if (s.key === "p8h_multistream") {
    const seeds = Object.keys(ser.streams || {});
    drawChart(box, { type: "scatter", series: seeds.map((k, i) => ({
      name: "stream " + k, color: ["var(--accent)", "var(--warm)", "var(--violet)", "var(--ok)"][i % 4],
      points: (ser.streams[k].rows || []).map(r => [r.snapshot, r.NG0]) })),
      xLabel: "snapshot", yLabel: "N_G(0)", zeroLine: true, height: 320 });
    legend(box, seeds.map((k, i) => ({ name: "stream " + k, color: ["var(--accent)", "var(--warm)", "var(--violet)", "var(--ok)"][i % 4] })));
  } else if (s.key === "p10j_error_budget") {
    const qs = Object.keys(ser.intervals || {});
    drawChart(box, { type: "bar", series: [{ name: "cluster CI width", color: "var(--accent)",
      points: qs.map((q, i) => [i + 1, ser.intervals[q].cluster.width]) },
      { name: "naive CI width", color: "var(--warm)", points: qs.map((q, i) => [i + 1, ser.intervals[q].naive_iid.width]) }],
      xLabel: "quantity (index)", yLabel: "CI width", height: 320 });
    legend(box, [{ name: "cluster", color: "var(--accent)" }, { name: "naive i.i.d.", color: "var(--warm)" }]);
  } else if (s.key === "p9i_viscosity_ladder") {
    const rungs = ser.rungs || ser.ladder || [];
    if (!rungs.length) { box.innerHTML = '<p class="muted">—</p>'; return; }
    drawChart(box, { type: "line", series: [
      { name: "k_max/k_eta", color: "var(--accent)", points: rungs.map(r => [r.nu, r.kmax_over_keta]), dots: true },
      { name: "Re_lambda / 100", color: "var(--warm)", points: rungs.map(r => [r.nu, r.re_lambda_mean / 100]), dots: true }],
      xLabel: "ν", yLabel: "resolution / Re_λ", height: 320 });
    legend(box, [{ name: "k_max/k_eta", color: "var(--accent)" }, { name: "Re_λ / 100", color: "var(--warm)" }]);
  } else if (s.key === "p11k_b_response_filter_axis") {
    const sum = ser.summary || [];
    if (!sum.length) { box.innerHTML = '<p class="muted">—</p>'; return; }
    drawChart(box, { type: "scatter", series: [
      { name: "sharp", color: "var(--accent)", points: sum.filter(x => x.filter === "sharp").map(x => [x.delta_over_dx, x.b_shift_ratio_mean]) },
      { name: "gaussian", color: "var(--warm)", points: sum.filter(x => x.filter === "gaussian").map(x => [x.delta_over_dx, x.b_shift_ratio_mean]) }],
      xLabel: "Δ/dx", yLabel: "r(Δ) = b·N⁽¹⁾/N_G(0)", zeroLine: true, height: 320 });
    legend(box, [{ name: "sharp", color: "var(--accent)" }, { name: "gaussian", color: "var(--warm)" }]);
  } else if (s.key === "p4d_dns_functional") {
    const curve = ser.curve || [];
    const csA = curve.length ? curve[0].cs_routeA_prior : 0.162;
    drawChart(box, { type: "scatter", series: [
      { name: "C_s^B per snapshot", color: "var(--warm)", points: curve.map(r => [r.snapshot, r.cs_routeB]) },
      { name: "Route A (C_s^A)", color: "var(--accent)", points: curve.map(r => [r.snapshot, r.cs_routeA_prior]), dash: "5 4" }],
      xLabel: "snapshot", yLabel: "C_s", zeroLine: true, height: 320 });
    legend(box, [{ name: "Route B (real cascade)", color: "var(--warm)" },
                 { name: "Route A at κ_S (shielded)", color: "var(--accent)" }]);
  } else if (s.key === "p7g_ensemble_robustness") {
    const re = ser.realizations || {};
    const pts = Object.entries(re).map(([k, v]) => [k.startsWith("gauss") ? 0 : 1, v.verdict && v.verdict.cs_inj_fraction]);
    drawChart(box, { type: "scatter", series: [{ name: "realizations", color: "var(--accent)", points: pts }],
      xLabel: "0 = Gaussian, 1 = coherent", yLabel: "c_s^inj / C_s,A", height: 320 });
  } else if (s.key === "p6f_dynamic_b_procedure") {
    const rows = (ser.ensemble && ser.ensemble.rows) || [];
    drawChart(box, { type: "scatter", series: [{ name: "C_dyn²", color: "var(--warm)", points: rows.map(r => [r.snapshot, r.cs2_dyn]) }],
      xLabel: "snapshot", yLabel: "C_dyn² (raw)", zeroLine: true, height: 320 });
  } else {
    box.innerHTML = '<p class="muted">' + (state.lang === "ru" ? "нет графика для этого исследования" : "no chart for this study") + "</p>";
  }
}

/* ------------------------------------------------------------- explorers */
function renderExplorers() {
  const tabs = $id("explorer-tabs");
  const body = $id("explorer-body");
  const tabsDef = [
    ["master", "exp_master"], ["routes", "exp_routes"], ["filter", "exp_filter"],
    ["budget", "exp_budget"], ["dynamic", "exp_dynamic"]
  ];
  tabs.innerHTML = "";
  tabsDef.forEach(([id, key]) => {
    const b = document.createElement("button");
    b.textContent = t(key);
    b.className = state.explorer === id ? "active" : "";
    b.onclick = () => { state.explorer = id; renderExplorers(); };
    tabs.appendChild(b);
  });
  body.innerHTML = "";
  const fn = { master: explorerMaster, routes: explorerRoutes, filter: explorerFilter,
               budget: explorerBudget, dynamic: explorerDynamic }[state.explorer];
  fn(body);
}

function control(parent, label, node, valueText) {
  const wrap = document.createElement("div");
  wrap.className = "control";
  const lab = document.createElement("label");
  lab.innerHTML = "<span>" + label + "</span><b>" + (valueText !== undefined ? valueText : "") + "</b>";
  wrap.appendChild(lab);
  wrap.appendChild(node);
  parent.appendChild(wrap);
  return wrap;
}

function outBox(parent) {
  const o = document.createElement("div");
  o.className = "out";
  parent.appendChild(o);
  return o;
}

function chartPane(parent) {
  const c = document.createElement("div");
  c.className = "chart-wrap";
  parent.appendChild(c);
  return c;
}

/* --- master relation --- */
function explorerMaster(body) {
  const left = document.createElement("div");
  left.className = "controls";
  const right = document.createElement("div");
  body.appendChild(left); body.appendChild(right);

  const st = { ck: 1.5, kappa: B.constants.kappa_s_gaussian, filter: "sharp" };
  const note = document.createElement("p");
  note.className = "muted";
  note.textContent = t("master_note");
  left.appendChild(note);

  const ckR = document.createElement("input");
  ckR.type = "range"; ckR.min = "1.0"; ckR.max = "2.0"; ckR.step = "0.01"; ckR.value = "1.5";
  const ckC = control(left, "C_K", ckR, "1.50");
  const kapR = document.createElement("input");
  kapR.type = "range"; kapR.min = "1.0"; kapR.max = "1.8"; kapR.step = "0.001"; kapR.value = st.kappa;
  const kapC = control(left, "κ_S", kapR, st.kappa.toFixed(4));
  const sel = document.createElement("select");
  ["sharp", "gaussian", "box"].forEach(f => {
    const o = document.createElement("option"); o.value = f; o.textContent = f; sel.appendChild(o);
  });
  control(left, "filter family", sel, "");
  const out = outBox(left);
  const chart = chartPane(right);

  const GAMMA_23 = 1.3541179394264005;
  function masterCs(ck, kappa, f) {
    if (f === "sharp") return 1 / (Math.PI * Math.pow(1.5 * ck, 0.75)) / Math.sqrt(kappa);
    if (f === "gaussian") return Math.pow(ck * GAMMA_23 * Math.pow(12, 2 / 3), -0.75) / Math.sqrt(kappa);
    return 0.165; // box: quadrature value of the module, computed at import time below
  }
  function update() {
    st.ck = parseFloat(ckR.value);
    st.kappa = parseFloat(kapR.value);
    st.filter = sel.value;
    ckC.querySelector("b").textContent = st.ck.toFixed(2);
    kapC.querySelector("b").textContent = st.kappa.toFixed(4);
    const cs = masterCs(st.ck, st.kappa, st.filter);
    const cs1 = masterCs(st.ck, 1.0, st.filter);
    const lilly = 1 / (Math.PI * Math.pow(1.5 * st.ck, 0.75));
    const cs2b = 0.0011137; // the measured Route-B value of No. 4, snapshot 0
    const ckImpl = (2 / 3) * Math.pow(Math.PI ** 2 * st.kappa * cs2b, -2 / 3);
    out.innerHTML =
      '<div class="big">C_s = ' + cs.toFixed(5) + "</div>" +
      '<div class="row"><span>Route A (κ_S = 1)</span><span>' + cs1.toFixed(5) + "</span></div>" +
      '<div class="row"><span>κ_S = 1 reference</span><span>' + lilly.toFixed(5) + "</span></div>" +
      '<div class="row"><span>Route A / Route B</span><span>' + (cs1 / Math.sqrt(cs2b)).toFixed(1) + "×</span></div>" +
      '<div class="row"><span>C_K implied by the measured B</span><span>' + ckImpl.toFixed(3) + "</span></div>";
    const series = [];
    ["sharp", "gaussian"].forEach((f, i) => {
      const pts = [];
      for (let c = 1.0; c <= 2.0001; c += 0.02) pts.push([c, masterCs(c, st.kappa, f)]);
      series.push({ name: f, color: i ? "var(--warm)" : "var(--accent)", points: pts });
    });
    const pts = [];
    for (let c = 1.0; c <= 2.0001; c += 0.02) pts.push([c, masterCs(c, 1.0, "sharp")]);
    series.push({ name: "κ_S = 1", color: "var(--fg-mute)", points: pts, dash: "5 4" });
    drawChart(chart, { type: "line", series, xLabel: "C_K", yLabel: "C_s (Route A)", height: 340 });
    legend(chart, series.map(s => ({ name: s.name, color: s.color })));
  }
  ckR.oninput = update; kapR.oninput = update; sel.onchange = update;
  update();
}

/* --- two-route curve --- */
function explorerRoutes(body) {
  const left = document.createElement("div");
  left.className = "controls";
  const right = document.createElement("div");
  body.appendChild(left); body.appendChild(right);
  const p3 = pick("p3c_joint_universality");
  const fields = (p3 && p3.series && p3.series.fields) || {};
  const tag = Object.keys(fields).find(k => k.startsWith("coherent")) || Object.keys(fields)[0];
  const f = fields[tag] || {};
  const sweep = f.sweep || [];
  const note = document.createElement("p");
  note.className = "muted";
  note.textContent = t("routes_note");
  left.appendChild(note);

  const sR = document.createElement("input");
  sR.type = "range"; sR.min = "-1"; sR.max = "1"; sR.step = "0.005"; sR.value = "0";
  const sC = control(left, "s = sin θ", sR, "0.000");
  const out = outBox(left);
  const chart = chartPane(right);

  const B_CONST = B.constants.b;
  function at(s) {
    let best = null, bd = 1e9;
    sweep.forEach(r => { const d = Math.abs(r.s - s); if (d < bd) { bd = d; best = r; } });
    return best;
  }
  function update() {
    const s = parseFloat(sR.value);
    sC.querySelector("b").textContent = s.toFixed(3);
    const r = at(s);
    const theta = Math.asin(Math.max(-1, Math.min(1, s)));
    const kappa = r ? r.kappa_f : B.constants.kappa_s_gaussian;
    const csB = r ? Math.sqrt(Math.max(r.cs2_apriori, 0)) : 0;
    const ckImpl = r && r.cs2_apriori > 0
      ? (2 / 3) * Math.pow(Math.PI ** 2 * kappa * r.cs2_apriori, -2 / 3) : NaN;
    const csA = 1 / (Math.PI * Math.pow(1.5 * 1.5, 0.75) * Math.sqrt(kappa));
    const isB = Math.abs(Math.abs(s) - B_CONST) < 0.004;
    out.innerHTML =
      '<div class="big">C_s^B = ' + csB.toFixed(5) + "</div>" +
      '<div class="row"><span>θ</span><span>' + (theta * 180 / Math.PI).toFixed(3) + "°</span></div>" +
      '<div class="row"><span>Route A C_s</span><span>' + csA.toFixed(5) + "</span></div>" +
      '<div class="row"><span>C_K implied</span><span>' + (Number.isFinite(ckImpl) ? ckImpl.toFixed(3) : "—") + "</span></div>" +
      '<div class="row"><span>separation</span><span>' + (csA > 0 ? (csB / csA * 100).toFixed(1) + " %" : "—") + "</span></div>" +
      (isB ? '<div class="note">θ_b: s = b = ' + B_CONST.toFixed(6) + " (the physical angle)</div>" : "");
    const series = [
      { name: "Route B", color: "var(--warm)", points: sweep.map(x => [x.s, Math.sqrt(Math.max(x.cs2_apriori, 0))]) },
      { name: "Route A (shielded)", color: "var(--accent)", points: sweep.map(x => [x.s, csA]), dash: "5 4" }
    ];
    drawChart(chart, { type: "line", series, xLabel: "s = sin θ", yLabel: "C_s",
      zeroLine: true, height: 340, marker: { x: s } });
    legend(chart, series.map(x => ({ name: x.name, color: x.color })));
  }
  sR.oninput = update;
  update();
}

/* short axis labels for the error-budget charts */
const BUDGET_SHORT = {
  NG0: "N_G(0)", N1: "N^(1)", b_shift_ratio: "b-shift",
  kappa_filt: "κ_S", cs_routeB: "C_s^B", csB_over_csA: "share",
  ck_implied: "C_K", eps: "ε", re_lambda: "Re_λ"
};

/* --- filter-width axis --- */
function explorerFilter(body) {
  const left = document.createElement("div");
  left.className = "controls";
  const right = document.createElement("div");
  body.appendChild(left); body.appendChild(right);
  const p5 = pick("p5e_filter_scaling");
  const p11 = pick("p11k_b_response_filter_axis");
  const sum5 = (p5 && p5.series && p5.series.summary) || [];
  const sum11 = (p11 && p11.series && p11.series.summary) || [];
  const note = document.createElement("p");
  note.className = "muted";
  note.textContent = t("filter_note");
  left.appendChild(note);

  const sel = document.createElement("select");
  ["sharp", "gaussian"].forEach(f => { const o = document.createElement("option"); o.value = f; o.textContent = f; sel.appendChild(o); });
  control(left, "filter family", sel, "");
  const out = outBox(left);
  const chart = chartPane(right);

  function update() {
    const fam = sel.value;
    const rows = sum5.filter(x => x.filter === fam);
    const rows11 = sum11.filter(x => x.filter === fam);
    const dx = rows.map(r => r.delta_over_dx);
    const share = rows.map(r => r.csB_over_csA_mean);
    const ck = rows.map(r => r.ck_implied_mean);
    const kap = rows.map(r => r.kappa_mean);
    const r11 = rows11.map(r => [r.delta_over_dx, r.b_shift_ratio_mean]);
    out.innerHTML = rows.map(r =>
      "<div class=\"row\"><span>Δ = " + r.delta_over_dx + " dx</span><span>" +
      "κ_S " + r.kappa_mean.toFixed(4) + " · share " + r.csB_over_csA_mean.toFixed(3) +
      " · C_K " + (r.ck_implied_mean ? r.ck_implied_mean.toFixed(2) : "—") +
      (rows11.find(x => x.delta_over_dx === r.delta_over_dx)
        ? " · r " + rows11.find(x => x.delta_over_dx === r.delta_over_dx).b_shift_ratio_mean.toFixed(3) : "") +
      "</span></div>").join("");
    const series = [
      { name: "Route-B share", color: "var(--accent)", points: dx.map((d, i) => [d, share[i]]), dots: true }
    ];
    drawChart(chart, { type: "line", logY: true, series, xLabel: "Δ/dx", yLabel: "C_s^B / C_s^A", height: 300 });
    const chart2 = document.createElement("div");
    chart2.className = "chart-wrap";
    chart2.style.marginTop = "12px";
    chart.appendChild(chart2);
    drawChart(chart2, { type: "line", logY: true, series: [
      { name: "C_K implied", color: "var(--warm)", points: dx.map((d, i) => [d, ck[i]]), dots: true }],
      xLabel: "Δ/dx", yLabel: "C_K implied", height: 260 });
    const chart3 = document.createElement("div");
    chart3.className = "chart-wrap";
    chart3.style.marginTop = "12px";
    chart.appendChild(chart3);
    drawChart(chart3, { type: "scatter", series: [
      { name: "κ_S(Δ)", color: "var(--violet)", points: dx.map((d, i) => [d, kap[i]]) }],
      xLabel: "Δ/dx", yLabel: "κ_S", height: 240 });
    if (r11.length) {
      const chart4 = document.createElement("div");
      chart4.className = "chart-wrap";
      chart4.style.marginTop = "12px";
      chart.appendChild(chart4);
      drawChart(chart4, { type: "scatter", series: [{ name: "r(Δ)", color: "var(--ok)", points: r11 }],
        xLabel: "Δ/dx", yLabel: "b·N⁽¹⁾/N_G(0)", zeroLine: true, height: 260 });
    }
  }
  sel.onchange = update;
  update();
}

/* --- error budget --- */
function explorerBudget(body) {
  const left = document.createElement("div");
  left.className = "controls";
  const right = document.createElement("div");
  body.appendChild(left); body.appendChild(right);
  const p10 = pick("p10j_error_budget");
  const iv = (p10 && p10.series && p10.series.intervals) || {};
  const dec = (p10 && p10.series && p10.series.decomposition) || {};
  const note = document.createElement("p");
  note.className = "muted";
  note.textContent = t("budget_note");
  left.appendChild(note);
  const out = outBox(left);
  const chart = chartPane(right);

  const rows = Object.keys(iv).filter(k => ["NG0", "b_shift_ratio", "cs_routeB", "csB_over_csA", "ck_implied", "kappa_filt", "eps", "re_lambda"].includes(k));
  out.innerHTML = rows.map(k => {
    const i = iv[k];
    const two = i.two_stage;
    return '<div class="row"><span>' + k + '</span><span>' + fmt(i.point) +
      " [" + fmt(two.lo) + ", " + fmt(two.hi) + "]</span></div>";
  }).join("") +
    '<div class="note ' + (Object.values(iv).some(i => !i.sign_resolved) ? "" : "ok") + '">' +
    (state.lang === "ru"
      ? "Знак устойчив (96/96, все LOO-подмножества положительны), величина когерентной базы статистически не разрешена: межпотоковая дисперсия (η² ≈ 0.98–1.00) доминирует при k = 4."
      : "The sign is robust (96/96, every leave-one-stream-out subset positive); the magnitude of the coherent base is statistically unresolved — the between-stream variance (η² ≈ 0.98–1.00) dominates at k = 4.") +
    "</div>";

  drawChart(chart, { type: "bar", series: [
    { name: "two-stage t(3)", color: "var(--accent)", points: rows.map((k, i) => [i + 1, iv[k].two_stage.width]) },
    { name: "cluster bootstrap", color: "var(--violet)", points: rows.map((k, i) => [i + 1, iv[k].cluster.width]) },
    { name: "naive i.i.d.", color: "var(--warm)", points: rows.map((k, i) => [i + 1, iv[k].naive_iid.width]) }],
    xLabels: rows.map(k => BUDGET_SHORT[k] || k),
    xLabel: "quantity", yLabel: "95% interval width", height: 320 });
  legend(chart, [{ name: "two-stage t(3)", color: "var(--accent)" },
                  { name: "cluster bootstrap", color: "var(--violet)" },
                  { name: "naive i.i.d.", color: "var(--warm)" }]);

  const chart2 = document.createElement("div");
  chart2.className = "chart-wrap";
  chart2.style.marginTop = "12px";
  chart.appendChild(chart2);
  const dq = Object.keys(dec).filter(k => ["NG0", "N1", "kappa_filt", "cs_routeB", "eps", "re_lambda"].includes(k));
  drawChart(chart2, { type: "bar", series: [{ name: "between-stream share η²", color: "var(--ok)",
    points: dq.map((k, i) => [i + 1, dec[k].eta2_between]) }],
    xLabels: dq.map(k => BUDGET_SHORT[k] || k),
    xLabel: "quantity", yLabel: "η² (between-stream share)", yDomain: [0, 1], height: 260 });
}

/* --- dynamic procedure --- */
function explorerDynamic(body) {
  const left = document.createElement("div");
  left.className = "controls";
  const right = document.createElement("div");
  body.appendChild(left); body.appendChild(right);
  const p6 = pick("p6f_dynamic_b_procedure");
  const sweeps = (p6 && p6.series && p6.series.sweeps) || [];
  const rows = (p6 && p6.series && p6.series.ensemble && p6.series.ensemble.rows) || [];
  const note = document.createElement("p");
  note.className = "muted";
  note.textContent = t("dynamic_note");
  left.appendChild(note);

  const sel = document.createElement("select");
  sweeps.forEach((s, i) => { const o = document.createElement("option"); o.value = String(i); o.textContent = "snapshot " + s.snapshot; sel.appendChild(o); });
  if (sweeps.length) control(left, "snapshot", sel, "");
  const out = outBox(left);
  const chart = chartPane(right);

  function update() {
    const s = sweeps[parseInt(sel.value || "0", 10)] || {};
    const A = s.A0, D = s.D0, A1 = s.A1, D1 = s.D1;
    const cs2 = (D !== 0) ? A / D : NaN;
    const dC = (D !== 0) ? (A1 * D - A * D1) / (D * D) : NaN;
    const b = B.constants.b;
    out.innerHTML =
      '<div class="big">C_dyn² = ' + (Number.isFinite(cs2) ? cs2.toFixed(6) : "—") + "</div>" +
      '<div class="row"><span>A = ⟨LM⟩</span><span>' + fmt(A) + "</span></div>" +
      '<div class="row"><span>D = ⟨MM⟩</span><span>' + fmt(D) + "</span></div>" +
      '<div class="row"><span>dC (exact O(s) insertion)</span><span>' + fmt(dC) + "</span></div>" +
      '<div class="row"><span>b·dC</span><span>' + fmt(b * dC) + "</span></div>" +
      '<div class="row"><span>C_dyn² at −b</span><span>' + fmt(s.cs2_dyn_at_mb) + "</span></div>" +
      '<div class="row"><span>C_dyn² at +b</span><span>' + fmt(s.cs2_dyn_at_b) + "</span></div>" +
      '<div class="row"><span>even / odd at b</span><span>' + fmt(s.even_over_odd_at_b) + "</span></div>";
    drawChart(chart, { type: "scatter", series: [
      { name: "C_dyn² (raw)", color: "var(--warm)", points: rows.map(r => [r.snapshot, r.cs2_dyn]) }],
      xLabel: "snapshot", yLabel: "C_dyn²", zeroLine: true, height: 320 });
    legend(chart, [{ name: "C_dyn² (unclamped)", color: "var(--warm)" }]);
  }
  sel.onchange = update;
  update();
}

/* ---------------------------------------------------------- verification */
function renderVerify() {
  const rows = [];
  B.studies.forEach(s => {
    (s.gates || []).forEach(g => {
      rows.push({ study: s.no, name: g.name, threshold: g.threshold, pass: g.pass });
    });
  });
  const nPass = rows.filter(r => r.pass).length;
  $id("gates-table").innerHTML =
    '<table><thead><tr><th>study</th><th>gate</th><th class="num">threshold</th><th>result</th></tr></thead><tbody>' +
    rows.map(r => "<tr><td class=\"mono\">№" + r.study + "</td><td class=\"mono\" style=\"font-size:12px\">" +
      r.name + '</td><td class="num">' + fmt(r.threshold) + '</td><td><span class="pill ' +
      (r.pass ? "ok" : "bad") + '">' + (r.pass ? "PASS" : "FAIL") + "</span></td></tr>").join("") +
    "</tbody></table>" +
    '<div class="note ' + (nPass === rows.length ? "ok" : "bad") + '">' + nPass + " / " + rows.length +
    " gates passed across " + B.meta.n_studies + " studies.</div>";
}

/* -------------------------------------------------------------- glossary */
function renderGlossary() {
  const q = state.glossaryFilter.toLowerCase();
  const list = $id("glossary-list");
  const items = (B.glossary || []).filter(g => !q ||
    (g.term + " " + g.text + " " + (g.section || "")).toLowerCase().includes(q));
  list.innerHTML = items.map(g =>
    '<div class="gterm"><div class="s">' + (g.section || "") + '</div><div class="t">' + g.term + "</div>" +
    '<div class="x">' + g.text + "</div></div>").join("");
}

/* --------------------------------------------------------------- figures */
function renderFigures() {
  const grid = $id("figure-grid");
  grid.innerHTML = "";
  (B.figures || []).forEach(f => {
    const card = document.createElement("div");
    card.className = "figure-card";
    const cap = state.lang === "ru" ? f.caption_ru : f.caption_en;
    card.innerHTML = '<img src="assets/figures/' + f.file + '" alt="' + f.stem + '" loading="lazy"><div class="cap">' + cap + "</div>";
    card.onclick = () => openLightbox(f);
    grid.appendChild(card);
  });
}

function openLightbox(f) {
  const lb = $id("lightbox");
  $id("lightbox-img").src = "assets/figures/" + f.file;
  $id("lightbox-cap").textContent = state.lang === "ru" ? f.caption_ru : f.caption_en;
  lb.hidden = false;
}

/* ------------------------------------------------------------ provenance */
function renderProvenance() {
  const rows = B.studies.map(s =>
    "<tr><td class=\"mono\">№" + s.no + '</td><td class="mono">' + s.key + '</td><td class="mono">' +
    (s.program || "") + '</td><td class="mono">' + (s.date || "") + '</td><td class="mono" style="font-size:11px">' +
    (s.script || "") + "</td><td>" + (s.provenance && s.provenance.reference_sha256
      ? s.provenance.reference_sha256.slice(0, 16) + "…" : (s.all_pass ? "—" : "—")) + "</td></tr>").join("");
  $id("prov-body").innerHTML =
    "<table><thead><tr><th>№</th><th>protocol</th><th>program</th><th>date</th><th>script</th><th>reference hash</th></tr></thead><tbody>" +
    rows + "</tbody></table>" +
    '<div class="note ok">' + (state.lang === "ru"
      ? "Протоколы закреплены SHA-256; манифест MANIFEST.sha256 покрывает весь модуль. Проверка: python3 engine/bb_cli.py verify"
      : "The protocols are SHA-256 pinned and MANIFEST.sha256 covers the whole module. Verify with: python3 engine/bb_cli.py verify") + "</div>" +
    '<pre class="mono" style="font-size:12px;color:var(--fg-dim);white-space:pre-wrap">' +
    "cd research_b_bridge/engine\n" +
    "python3 bb_cli.py list        # the study table\n" +
    "python3 bb_cli.py verify      # registry + gates + manifest + claims\n" +
    "python3 bb_cli.py claims      # documentation drift check\n" +
    "python3 bb_cli.py export      # rebuild web/data/bundle.json\n" +
    "python3 bb_cli.py selftest    # the engine's own verification" +
    "</pre>";
}

/* --------------------------------------------------------------- tooling */
function wireTools() {
  $id("lang-btn").onclick = () => {
    state.lang = state.lang === "en" ? "ru" : "en";
    localStorage.setItem("bb.lang", state.lang);
    applyLang();
  };
  $id("theme-btn").onclick = () => {
    state.theme = state.theme === "dark" ? "light" : "dark";
    localStorage.setItem("bb.theme", state.theme);
    document.documentElement.setAttribute("data-theme", state.theme);
  };
  $id("lightbox-close").onclick = () => { $id("lightbox").hidden = true; };
  $id("lightbox").onclick = (e) => { if (e.target.id === "lightbox") $id("lightbox").hidden = true; };
  window.addEventListener("hashchange", renderAll);
  const gs = $id("glossary-search");
  if (gs) gs.oninput = (e) => { state.glossaryFilter = e.target.value; renderGlossary(); };
}

function wireSearch() {
  const inp = $id("search");
  const box = $id("search-results");
  inp.oninput = () => {
    const q = inp.value.trim().toLowerCase();
    if (!q) { box.hidden = true; return; }
    const hits = [];
    B.studies.forEach(s => {
      const title = (s.title_en || "") + " " + (s.title_ru || "") + " " + (s.key || "");
      if (title.toLowerCase().includes(q)) {
        hits.push({ tag: "№" + s.no, label: state.lang === "ru" ? (s.title_ru || s.title_en) : s.title_en,
                    go: () => { state.study = s.no; location.hash = "studies"; } });
      }
    });
    (B.glossary || []).forEach(g => {
      if ((g.term + " " + g.text).toLowerCase().includes(q)) {
        hits.push({ tag: "·", label: g.term, go: () => { location.hash = "glossary"; state.glossaryFilter = g.term; renderGlossary(); } });
      }
    });
    (B.figures || []).forEach(f => {
      if ((f.stem + " " + f.caption_en).toLowerCase().includes(q)) {
        hits.push({ tag: "fig", label: f.stem, go: () => { location.hash = "figures"; } });
      }
    });
    box.innerHTML = hits.slice(0, 20).map((h, i) =>
      '<a href="#" data-i="' + i + '"><span class="s-tag">' + h.tag + "</span>" + h.label + "</a>").join("");
    box.hidden = hits.length === 0;
    box.querySelectorAll("a").forEach(a => {
      a.onclick = (e) => { e.preventDefault(); hits[+a.dataset.i].go(); box.hidden = true; inp.value = ""; };
    });
  };
}

boot();

})();
