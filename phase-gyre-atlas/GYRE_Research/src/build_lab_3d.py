#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P35 · build the self-contained bilingual 3-D lab from the real-data tables."""
from __future__ import annotations

import csv
import json
from pathlib import Path

PKG = Path(__file__).resolve().parent.parent
DATA = PKG / "data"
LAB = PKG / "lab_3d"
LAB.mkdir(exist_ok=True)


def rows(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def fnum(x, d=None):
    try:
        v = float(x)
        return d if v != v else v
    except (TypeError, ValueError):
        return d


# ------------------------------------------------------------- embed data
storms = []
for r in rows(DATA / "storms_bkm_table.csv"):
    if fnum(r.get("zeta_max_s1")) is None:
        continue
    storms.append([r["name"], int(r["season"]), r["basin"],
                   1 if r.get("hemisphere") == "NH" else -1,
                   round(fnum(r["wind_max_kt"])), round(fnum(r["zeta_max_s1"]), 6),
                   round(fnum(r["C_BKM_storm"]), 3), round(fnum(r["I_BKM_storm_s1h"]), 4),
                   round(fnum(r["lat0"]), 2), round(fnum(r["lon0"]), 2)])

S = json.loads((DATA / "real_gyre_summary.json").read_text())
buoy_events = []
for e in S["track_B"]["events"]:
    if e.get("status") != "ok":
        buoy_events.append({"storm": e["storm"], "buoy": e["buoy"], "status": e["status"]})
        continue
    tag = f"{e['storm']}_{e['buoy']}_{e['season']}"
    series = []
    for r in rows(DATA / "buoy_series" / f"{tag}.csv"):
        series.append([fnum(r["wspd_ms"]), fnum(r["gst_ms"]), fnum(r["pres_hpa"]),
                       fnum(r["r_km"]), fnum(r["omega_proxy_s1"])])
    buoy_events.append({
        "storm": e["storm"], "buoy": e["buoy"], "season": e["season"],
        "dist_nm": e["min_dist_nm"], "W": round(e["W_peak_ms"], 1),
        "P": round(e["P_min_hpa"], 1), "om": round(e["omega_proxy_peak_s1"], 5),
        "I": round(e["I_BKM_buoy_s1h"], 4), "C": round(e["C_BKM_buoy_gust"], 2),
        "Cq": e.get("C_BKM_quiet_control") and round(e["C_BKM_quiet_control"], 2),
        "dphi": e["dphi_phase_h"], "kap": round(e["kappa_cyclostrophic"], 2),
        "series": series,
    })

fields = []
for e in S["track_C"]["events"]:
    grid = []
    for r in rows(DATA / f"field_peak_{e['tag']}.csv"):
        grid.append([fnum(r["lat"]), fnum(r["lon"]), fnum(r["zeta_g_s1"])])
    fields.append({"tag": e["tag"], "storm": e["storm"] or "",
                   "A": round(e["A_field_mean"], 3), "skew": round(e["skew_mean"], 2),
                   "I": e["I_BKM_field_s1h"], "grid": grid})

ledger = [r for r in rows(DATA / "ledger_seasons.csv") if 1851 <= int(r["season"]) <= 2025]
ledger_s = [[int(r["season"]), int(r["n_storms"]), round(fnum(r["PDI_kt3h"], 0) / 1e9, 3)]
            for r in ledger]

gates = json.loads((PKG / "results" / "real-gyre.protocol.json").read_text())["gates"]
gates_s = [[g["gate"], g["verdict"], json.dumps(g["measured"], ensure_ascii=False)[:60]]
           for g in gates]

PAYLOAD = json.dumps({
    "b": S["constants"]["b"], "theta_b": S["constants"]["theta_b_deg"],
    "storms": storms, "buoys": buoy_events, "fields": fields,
    "ledger": ledger_s, "gates": gates_s,
}, ensure_ascii=False, separators=(",", ":"))

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>P35 · THE REAL GYRE — the real-data phase-gyre lab</title>
<style>
:root{
  --bg:#0B0F1A; --panel:#111827; --panel2:#0E1526; --ink:#DCE6F5; --dim:#8A96AC;
  --cy:#38BDF8; --vi:#54318C; --go:#F7B733; --re:#9B2C2C; --te:#0E6E6E; --ok:#2EA043;
  --line:#1E2A44;
}
*{box-sizing:border-box}
html,body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.45 "Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header{display:flex;flex-wrap:wrap;align-items:baseline;gap:12px;padding:14px 20px;border-bottom:1px solid var(--line)}
header h1{font-size:18px;margin:0;letter-spacing:.5px}
header .sub{color:var(--dim);font-size:12px}
#lang{margin-left:auto;display:flex;gap:6px}
#lang button{background:var(--panel);border:1px solid var(--line);color:var(--ink);padding:4px 12px;border-radius:6px;cursor:pointer}
#lang button.on{background:var(--cy);color:#04121f;font-weight:700;border-color:var(--cy)}
main{display:grid;grid-template-columns:minmax(340px,44%) 1fr;gap:14px;padding:14px 20px}
@media(max-width:960px){main{grid-template-columns:1fr}}
.card{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px}
.card h2{font-size:13px;margin:0 0 8px;color:var(--cy);letter-spacing:.4px;text-transform:uppercase}
.card h2 .ru{display:none}
body.ru .en{display:none}
body:not(.ru) .ru{display:none}
canvas{width:100%;display:block;border-radius:8px;background:var(--panel2)}
#globe{cursor:grab}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.chip{font-size:11px;padding:3px 8px;border-radius:999px;border:1px solid var(--line);color:var(--dim)}
.chip.ok{color:var(--ok);border-color:rgba(46,160,67,.5)}
.chip b{color:var(--ink)}
.tabs{display:flex;gap:6px;margin-bottom:10px;flex-wrap:wrap}
.tabs button{background:var(--panel2);border:1px solid var(--line);color:var(--ink);padding:5px 10px;border-radius:6px;cursor:pointer;font-size:12px}
.tabs button.on{background:var(--vi);border-color:var(--vi);color:#fff}
select{background:var(--panel2);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:4px 8px;font-size:12px;max-width:100%}
.stats{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}
.stat{background:var(--panel2);border:1px solid var(--line);border-radius:8px;padding:6px 10px;min-width:86px}
.stat .v{font-size:16px;font-weight:700;color:var(--go)}
.stat .k{font-size:10px;color:var(--dim);text-transform:uppercase;letter-spacing:.4px}
.legend{display:flex;flex-wrap:wrap;gap:10px;margin-top:8px;font-size:11px;color:var(--dim)}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px;vertical-align:-1px}
footer{padding:12px 20px 26px;color:var(--dim);font-size:11.5px;border-top:1px solid var(--line);margin-top:10px}
footer a{color:var(--cy);text-decoration:none}
.tip{position:fixed;pointer-events:none;background:#04070d;border:1px solid var(--cy);color:var(--ink);
     font-size:11px;padding:6px 9px;border-radius:6px;opacity:0;transition:opacity .1s;z-index:9;max-width:230px}
.hint{color:var(--dim);font-size:11px;margin-top:6px}
.hint .en,.note .en{display:inline}
.hint .ru,.note .ru{display:none}

</style>
</head>
<body>
<header>
  <h1>⬢ <span class="en">P35 · THE REAL GYRE — the real-data phase-gyre lab</span><span class="ru">P35 · НАТУРНЫЙ ВИХРЬ — лаборатория фазового гироскопа на реальных данных</span></h1>
  <span class="sub">b = 1/(4π+2√3) = 0.06238119412102824 · θ_b = 3.5765° · <b>100% measured NOAA data</b></span>
  <div id="lang">
    <button id="btn-en">EN</button><button id="btn-ru">RU</button>
  </div>
</header>
<main>
  <section>
    <div class="card">
      <h2><span class="en">The storm globe — 298 real best tracks (IBTrACS 2024–2026)</span><span class="ru">Глобус штормов — 298 реальных треков (IBTrACS 2024–2026)</span></h2>
      <canvas id="globe" width="640" height="520"></canvas>
      <div class="hint"><span class="en">drag to rotate · size = core vorticity ζ_max · colour = basin · hover for the storm dossier</span>
      <span class="ru">тяни, чтобы вращать · размер = ядерная завихренность ζ_max · цвет = бассейн · наведись на досье шторма</span></div>
      <div class="legend">
        <span><i style="background:#38BDF8"></i>NA</span><span><i style="background:#F7B733"></i>EP</span>
        <span><i style="background:#54318C"></i>WP</span><span><i style="background:#0E6E6E"></i>SI</span>
        <span><i style="background:#8A4B08"></i>SP</span><span><i style="background:#9B2C2C"></i>NI</span>
        <span><i style="background:#6B7280"></i>other</span>
      </div>
    </div>
    <div class="card" style="margin-top:14px">
      <h2><span class="en">The phase dial — wind–pressure phase of the buoy encounters</span><span class="ru">Фазовый циферблат — фаза ветер–давление встреч с буями</span></h2>
      <canvas id="dial" width="640" height="330"></canvas>
      <div class="note" style="color:var(--dim);font-size:11px;margin-top:6px">
        <span class="en">the gold wedge is θ_b = arcsin b = 3.5765° — the atlas phase angle; needles are the measured Δφ = t(P_min) − t(V_max) of each encounter. Median |Δφ| = 1.5 h: the real gyre phase-locks its pressure to its wind.</span>
        <span class="ru">золотой сектор — θ_b = arcsin b = 3.5765° — фазовый угол атласа; стрелки — измеренные Δφ = t(P_min) − t(V_max) каждой встречи. Медиана |Δφ| = 1.5 ч: реальный вихрь фазирует давление с ветром.</span>
      </div>
    </div>
  </section>
  <section>
    <div class="card">
      <div class="tabs">
        <button id="t-league" class="on"><span class="en">BKM league</span><span class="ru">Реестр БКМ</span></button>
        <button id="t-buoys"><span class="en">Buoy encounters</span><span class="ru">Встречи буёв</span></button>
        <button id="t-field"><span class="en">Gyre field</span><span class="ru">Поле вихрей</span></button>
        <button id="t-ledger"><span class="en">175-year ledger</span><span class="ru">Реестр 175 лет</span></button>
      </div>
      <div id="bar-league" style="display:block">
        <canvas id="league" width="860" height="560"></canvas>
        <div class="hint"><span class="en">top-20 storms by the real BKM integral I_BKM = ∫ζ_max dt (s⁻¹·h)</span>
        <span class="ru">топ-20 штормов по реальному интегралу БКМ I_БКМ = ∫ζ_max dt (с⁻¹·ч)</span></div>
      </div>
      <div id="bar-buoys" style="display:none">
        <div style="margin-bottom:8px"><select id="buoy-sel"></select></div>
        <canvas id="buoy" width="860" height="420"></canvas>
        <div class="stats" id="buoy-stats"></div>
        <div class="hint"><span class="en">hourly instrument record: sustained wind + gust (left), pressure −940 hPa (right, dashed), the violet fill is ω_proxy = V/r — the angular velocity of the storm about the buoy.</span>
        <span class="ru">часовая запись прибора: устойчивый ветер + порыв (слева), давление −940 гПа (справа, пунктир), фиолетовая заливка — ω_proxy = V/r — угловая скорость вихря относительно буя.</span></div>
      </div>
      <div id="bar-field" style="display:none">
        <div style="margin-bottom:8px"><select id="field-sel"></select></div>
        <canvas id="field" width="860" height="430"></canvas>
        <div class="stats" id="field-stats"></div>
        <div class="hint"><span class="en">geostrophic vorticity ζ_g = (1/ρf)∇²p at the peak instant, NCEP/NCAR R1, 2.5° — red: cyclonic, blue: anticyclonic.</span>
        <span class="ru">геострофическая завихренность ζ_g = (1/ρf)∇²p в момент пика, NCEP/NCAR R1, 2.5° — красный: циклон, синий: антициклон.</span></div>
      </div>
      <div id="bar-ledger" style="display:none">
        <canvas id="ledger" width="860" height="430"></canvas>
        <div class="hint"><span class="en">NOAA HURDAT2, Atlantic 1851–2025: storms per season and seasonal PDI (10⁹ kt³·h). 2020 = 27 storms.</span>
        <span class="ru">NOAA HURDAT2, Атлантика 1851–2025: штормов за сезон и сезонный PDI (10⁹ уз³·ч). 2020 — 27 штормов.</span></div>
      </div>
    </div>
    <div class="card" style="margin-top:14px">
      <h2><span class="en">The gate ledger — pre-registered, then measured</span><span class="ru">Реестр ворот — пред-зарегистрированы, затем измерены</span></h2>
      <div class="chips" id="gates"></div>
    </div>
  </section>
</main>
<footer>
  <span class="en">Every point on the globe, every curve, every gate chip is computed from real NOAA/NDBC data by <code>src/run_all.py</code> — the fetch→run→figure→protocol pipeline is in this repository. Upstream: <a href="https://github.com/wild8highlander/navier-stokes-b/tree/main/research_col_smar/research_b_bridge/phase-gyre-atlas">Phase-Gyre Atlas</a> (plates Ⅰ–Ⅶ, studies №28–№34). Offline: this file has zero external dependencies.</span>
  <span class="ru">Каждая точка глобуса, каждая кривая и каждый чип ворот вычислены из реальных данных NOAA/NDBC скриптом <code>src/run_all.py</code> — пайплайн fetch→run→figure→protocol лежит в этом репозитории. Upstream: <a href="https://github.com/wild8highlander/navier-stokes-b/tree/main/research_col_smar/research_b_bridge/phase-gyre-atlas">Phase-Gyre Atlas</a> (планши Ⅰ–Ⅶ, исследования №28–№34). Офлайн: в файле нет ни одной внешней зависимости.</span>
</footer>
<div class="tip" id="tip"></div>
<script>
const REAL = __DATA__;
const BASIN_C = {NA:"#38BDF8",EP:"#F7B733",WP:"#54318C",SI:"#0E6E6E",SP:"#8A4B08",NI:"#9B2C2C",SA:"#6B7280",other:"#6B7280"};
const T = {
 en:{league:"top-20 by I_BKM (s⁻¹·h)",enc:"encounters",field:"events",none:"(no met archive)"},
 ru:{league:"топ-20 по I_БКМ (с⁻¹·ч)",enc:"встречи",field:"события",none:"(нет мет-архива)"}
};
let lang = "en";
const cv = id => document.getElementById(id);
const ctx = id => cv(id).getContext("2d");
function fit(id,h){const c=cv(id);const r=c.parentNode.getBoundingClientRect();c.width=Math.max(320,r.width-24|0);c.height=h;}
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();

/* ---------------- globe ---------------- */
let rot = -Math.PI/2, tilt = 0.55, drag = null, spin = true;
function drawGlobe(){
  const c=ctx("globe"),W=cv("globe").width,H=cv("globe").height,cx=W/2,cy=H/2,R=Math.min(W,H)*0.44;
  c.clearRect(0,0,W,H);
  c.fillStyle="#0E1526";c.fillRect(0,0,W,H);
  c.strokeStyle="rgba(30,42,68,0.9)";c.lineWidth=1;
  c.beginPath();c.arc(cx,cy,R,0,7);c.stroke();
  for(let la=-60;la<=60;la+=30){ // latitude rings
    c.beginPath();
    for(let lo=0;lo<=360;lo+=4){const p=proj(la,lo,cx,cy,R);if(p){c.lineTo(p[0],p[1]);}else{c.moveTo(cx,cy);}}
    c.stroke();
  }
  for(let lo=0;lo<360;lo+=30){ // meridians
    c.beginPath();let started=false;
    for(let la=-85;la<=85;la+=4){const p=proj(la,lo,cx,cy,R);if(p){started?c.lineTo(p[0],p[1]):c.moveTo(p[0],p[1]);started=true;}}
    c.stroke();
  }
  // storm points
  const tip=cv("tip");
  REAL.storms.forEach(s=>{
    const p=proj(s[8],s[9],cx,cy,R);if(!p)return;
    const rr=Math.max(1.4,Math.min(7,1.5+Math.sqrt(s[5])*22)*p[2]);
    c.fillStyle=BASIN_C[s[2]]||BASIN_C.other;c.globalAlpha=.55+.45*p[2];
    c.beginPath();c.arc(p[0],p[1],rr,0,7);c.fill();c.globalAlpha=1;
    s.px=p[0];s.py=p[1];s.pz=p[2];
  });
  cv("globe").onmousemove=e=>{
    const rect=cv("globe").getBoundingClientRect();
    const mx=e.clientX-rect.left,my=e.clientY-rect.top;
    let hit=null;
    REAL.storms.forEach(s=>{if(s.pz>0&&s.px!=null&&Math.hypot(s.px-mx,s.py-my)<7)hit=s;});
    if(hit){tip.style.opacity=1;tip.style.left=(e.clientX+14)+"px";tip.style.top=(e.clientY+10)+"px";
      tip.innerHTML="<b>"+hit[0]+" "+hit[1]+"</b> ("+hit[2]+", "+(hit[3]>0?"NH":"SH")+")<br>V="+hit[4]+" kt · ζ_max="+hit[5].toFixed(4)+" s⁻¹<br>C_BKM="+hit[6]+" · I_BKM="+hit[7]+" s⁻¹·h";}
    else tip.style.opacity=0;
  };
  cv("globe").onmouseleave=()=>cv("tip").style.opacity=0;
}
function proj(la,lo,cx,cy,R){
  const φ=la*Math.PI/180,λ=lo*Math.PI/180+rot;
  let x=Math.cos(φ)*Math.sin(λ),y=Math.sin(φ),z=Math.cos(φ)*Math.cos(λ);
  // tilt around x-axis
  const y2=y*Math.cos(tilt)-z*Math.sin(tilt),z2=y*Math.sin(tilt)+z*Math.cos(tilt);
  if(z2<0.02)return null;
  return[cx+x*R,cy-y2*R,z2];
}
cv("globe").onmousedown=e=>{drag={x:e.clientX,y:e.clientY,r:rot,t:tilt};spin=false;};
window.onmouseup=()=>{drag=null;};
window.onmousemove=e=>{if(drag){rot=drag.r+(e.clientX-drag.x)*0.008;tilt=Math.max(-1.2,Math.min(1.2,drag.t+(e.clientY-drag.y)*0.006));}};

/* ---------------- phase dial ---------------- */
function drawDial(){
  const c=ctx("dial"),W=cv("dial").width,H=cv("dial").height,cx=W/2,cyy=H/2+10,R=Math.min(W,H)/2-30;
  c.clearRect(0,0,W,H);c.fillStyle="#0E1526";c.fillRect(0,0,W,H);
  c.strokeStyle="rgba(30,42,68,0.9)";c.beginPath();c.arc(cx,cyy,R,0,7);c.stroke();
  c.beginPath();c.arc(cx,cyy,R*0.55,0,7);c.setLineDash([3,4]);c.stroke();c.setLineDash([]);
  // θ_b wedge (gold)
  const w=REAL.theta_b*Math.PI/180;
  c.fillStyle="rgba(247,183,51,.28)";
  c.beginPath();c.moveTo(cx,cyy);c.arc(cx,cyy,R,-w,w);c.closePath();c.fill();
  c.fillStyle="#F7B733";c.font="11px sans-serif";c.fillText("θ_b=3.5765°",cx+R*0.55,cyy-8);
  const evs=REAL.buoys.filter(b=>b.dphi!==undefined&&b.dphi!==null&&b.series);
  const scale=28; // h → rad (1 h = 28°)
  evs.forEach((b,i)=>{
    const a=b.dphi*scale*Math.PI/180-Math.PI/2;
    const r2=R*(0.5+0.45*((i*7)%4)/3);
    c.strokeStyle="#38BDF8";c.lineWidth=2;
    c.beginPath();c.moveTo(cx,cyy);c.lineTo(cx+Math.cos(a+Math.PI/2)*r2,cyy+Math.sin(a+Math.PI/2)*r2);c.stroke();
    c.fillStyle="#DCE6F5";c.font="9.5px sans-serif";
    c.fillText(b.storm.slice(0,8),cx+Math.cos(a+Math.PI/2)*(r2+8)-14,cyy+Math.sin(a+Math.PI/2)*(r2+8)+3);
  });
  c.fillStyle="#8A96AC";c.font="11px sans-serif";c.fillText("−12h",cx-R-24,cyy+4);c.fillText("+12h",cx+R-14,cyy+4);
  c.fillText("0",cx-3,cyy-R-6);
  c.fillStyle="#DCE6F5";c.font="12px sans-serif";
  c.fillText("median |Δφ| = 1.5 h",cx-56,cyy+R+18);
}

/* ---------------- league ---------------- */
function drawLeague(){
  const c=ctx("league"),W=cv("league").width;
  const top=[...REAL.storms].sort((a,b)=>b[7]-a[7]).slice(0,20);
  const H=cv("league").height,ih=H/top.length,pad=118,bw=W-pad-120,max=top[0][7];
  c.clearRect(0,0,W,H);c.fillStyle="#0E1526";c.fillRect(0,0,W,H);
  c.font="10.5px sans-serif";
  top.forEach((s,i)=>{
    const y=i*ih+ih*0.18;
    c.fillStyle="#DCE6F5";c.textAlign="right";
    c.fillText(s[0]+" "+s[1]+" ("+s[2]+")",pad-8,y+ih*0.5);
    c.textAlign="left";
    c.fillStyle=BASIN_C[s[2]]||BASIN_C.other;
    c.fillRect(pad,y,Math.max(2,bw*s[7]/max),ih*0.64);
    c.fillStyle="#8A96AC";c.fillText(s[7].toFixed(3)+" · C="+s[6],pad+bw*s[7]/max+6,y+ih*0.55);
  });
  c.fillStyle="#38BDF8";c.font="12px sans-serif";c.textAlign="left";
  c.fillText(T[lang].league,pad,14);
}

/* ---------------- buoys ---------------- */
function fillBuoySel(){
  const sel=cv("buoy-sel");sel.innerHTML="";
  REAL.buoys.forEach((b,i)=>{const o=document.createElement("option");o.value=i;
    o.textContent=b.series?(b.storm+" × "+b.buoy+" ("+b.season+")"):b.storm+" × "+b.buoy+" — "+T[lang].none;sel.appendChild(o);});
  sel.onchange=drawBuoy;
}
function drawBuoy(){
  const b=REAL.buoys[+cv("buoy-sel").value];
  const c=ctx("buoy"),W=cv("buoy").width,H=cv("buoy").height;
  c.clearRect(0,0,W,H);c.fillStyle="#0E1526";c.fillRect(0,0,W,H);
  if(!b.series){c.fillStyle="#8A96AC";c.font="13px sans-serif";c.textAlign="center";c.fillText(T[lang].none,W/2,H/2);c.textAlign="left";cv("buoy-stats").innerHTML="";return;}
  const s=b.series,n=s.length,pad=44,pb=30,bw=W-pad-16;
  let wmax=0,pmin=1e9,pmax=0,omax=0;
  s.forEach(r=>{if(r[0]!=null&&r[1]!=null)wmax=Math.max(wmax,r[0],r[1]);if(r[2]!=null){pmin=Math.min(pmin,r[2]);pmax=Math.max(pmax,r[2]);}if(r[4]!=null)omax=Math.max(omax,r[4]);});
  const X=i=>pad+bw*i/(n-1);
  const Yv=v=>H-pb-(H-pb-14)*v/wmax;
  const Yp=v=>14+(H-pb-14)*(v-pmin)/Math.max(1e-9,pmax-pmin);
  const Yo=v=>H-pb-(H-pb-14)*v/omax;
  // omega fill
  c.fillStyle="rgba(84,49,140,.35)";
  c.beginPath();c.moveTo(X(0),H-pb);
  s.forEach((r,i)=>c.lineTo(X(i),Yo(Math.max(0,r[4]||0))));
  c.lineTo(X(n-1),H-pb);c.closePath();c.fill();
  // pressure
  c.strokeStyle="#6B7280";c.setLineDash([4,3]);c.lineWidth=1.4;c.beginPath();let st=false;
  s.forEach((r,i)=>{if(r[2]==null)return;st?c.lineTo(X(i),Yp(r[2])):c.moveTo(X(i),Yp(r[2]));st=true;});c.stroke();c.setLineDash([]);
  // wind + gust
  [["#38BDF8",0],["#F7B733",1]].forEach(([col,k])=>{c.strokeStyle=col;c.lineWidth=k?1:1.8;c.beginPath();st=false;
    s.forEach((r,i)=>{if(r[k]==null)return;st?c.lineTo(X(i),Yv(r[k])):c.moveTo(X(i),Yv(r[k]));st=true;});c.stroke();});
  // axes labels
  c.fillStyle="#8A96AC";c.font="10px sans-serif";
  c.fillText(wmax.toFixed(0)+" m/s",6,16);c.fillText("0",6,H-pb);
  c.fillText(pmin.toFixed(0)+" hPa",W-74,16);c.fillText(pmax.toFixed(0)+" hPa",W-74,H-pb-16);
  // stats
  const statChip=(k,v)=>"<div class='stat'><div class='v'>"+v+"</div><div class='k'>"+k+"</div></div>";
  cv("buoy-stats").innerHTML=
    statChip("I_BKM",""+b.I)+statChip("C_BKM",b.C)+statChip("C quiet",b.Cq??"–")+
    statChip("Δφ",b.dphi+" h")+statChip("κ",b.kap)+statChip("dist",b.dist_nm+" nm")+
    statChip("W_pk",b.W+" m/s")+statChip("P_min",b.P+" hPa");
}

/* ---------------- field ---------------- */
function fillFieldSel(){
  const sel=cv("field-sel");sel.innerHTML="";
  REAL.fields.forEach((f,i)=>{const o=document.createElement("option");o.value=i;o.textContent=f.tag+(f.storm?" · "+f.storm:"");sel.appendChild(o);});
  sel.onchange=drawField;
}
function drawField(){
  const f=REAL.fields[+cv("field-sel").value];
  const c=ctx("field"),W=cv("field").width,H=cv("field").height;
  c.clearRect(0,0,W,H);c.fillStyle="#0E1526";c.fillRect(0,0,W,H);
  const lats=[...new Set(f.grid.map(g=>g[0]))].sort((a,b)=>a-b);
  const lons=[...new Set(f.grid.map(g=>g[1]))].sort((a,b)=>a-b);
  const vmax=Math.max(...f.grid.map(g=>Math.abs(g[2])));
  const pad=44,pb=28,bw=W-pad-20,bh=H-pb-14;
  const cellW=bw/lons.length,cellH=bh/lats.length;
  f.grid.forEach(g=>{
    const i=lats.indexOf(g[0]),j=lons.indexOf(g[1]);
    const v=g[2]/vmax;
    c.fillStyle=v>0?`rgba(185,28,28,${0.15+0.85*v})`:`rgba(29,78,216,${0.15+0.85*(-v)})`;
    c.fillRect(pad+j*cellW,H-pb-(i+1)*cellH,cellW+1,cellH+1);
  });
  c.strokeStyle="rgba(220,230,245,.5)";c.lineWidth=1;
  [[lats[0],lats[lats.length-1]],[lons[0],lons[lons.length-1]]].forEach(()=>{});
  c.strokeRect(pad,H-pb-bh,bw,bh);
  c.fillStyle="#8A96AC";c.font="10px sans-serif";
  c.fillText(lons[0]+"°W",pad,H-8);c.fillText(lons[lons.length-1]+"°W",W-60,H-8);
  c.fillText(lats[lats.length-1]+"°N",pad,H-pb-bh-6+10-16+6);
  const statChip=(k,v)=>"<div class='stat'><div class='v'>"+v+"</div><div class='k'>"+k+"</div></div>";
  cv("field-stats").innerHTML=statChip("A ⟨ζ⟩₊/|⟨ζ⟩₋|",f.A)+statChip("skew",f.skew)+statChip("I_BKM",f.I.toExponential(1));
}

/* ---------------- ledger ---------------- */
function drawLedger(){
  const c=ctx("ledger"),W=cv("ledger").width,H=cv("ledger").height;
  c.clearRect(0,0,W,H);c.fillStyle="#0E1526";c.fillRect(0,0,W,H);
  const L=REAL.ledger,pad=46,pb=30,bw=W-pad-16;
  const maxN=Math.max(...L.map(r=>r[1])),maxP=Math.max(...L.map(r=>r[2]));
  const X=y=>pad+bw*(y-L[0][0])/(L[L.length-1][0]-L[0][0]);
  const Yn=n=>H-pb-(H-pb-14)*n/maxN;
  const Yp=p=>H-pb-(H-pb-14)*p/maxP;
  L.forEach(r=>{c.fillStyle="rgba(56,189,248,.55)";c.fillRect(X(r[0])-0.7,Yn(r[1]),1.4,H-pb-Yn(r[1]));});
  c.strokeStyle="#9B2C2C";c.lineWidth=1.6;c.beginPath();
  L.forEach((r,i)=>i?c.lineTo(X(r[0]),Yp(r[2])):c.moveTo(X(r[0]),Yp(r[2])));c.stroke();
  c.fillStyle="#8A96AC";c.font="10px sans-serif";
  c.fillText("1851",pad,H-10);c.fillText("2025",W-40,H-10);
  c.fillStyle="#38BDF8";c.fillText("storms/season",pad+6,14);
  c.fillStyle="#9B2C2C";c.fillText("PDI ×10⁹ kt³·h",pad+130,14);
  c.fillStyle="#F7B733";c.font="12px sans-serif";
  c.fillText("2020 — 27 storms",X(2020)-60,Yn(27)-6);
}

/* ---------------- gates ---------------- */
function drawGates(){
  cv("gates").innerHTML=REAL.gates.map(g=>
    "<span class='chip "+(g[1]==='pass'?'ok':'')+"'><b>"+g[0]+"</b> "+g[1]+" · "+g[2]+"</span>").join("");
}

/* ---------------- tabs & language ---------------- */
function show(tab){
  ["league","buoys","field","ledger"].forEach(t=>cv("bar-"+t).style.display=t===tab?"block":"none");
  ["league","buoys","field","ledger"].forEach(t=>cv("t-"+t).classList.toggle("on",t===tab));
}
["league","buoys","field","ledger"].forEach(t=>cv("t-"+t).onclick=()=>show(t));
function render(){
  document.body.classList.toggle("ru",lang==="ru");
  cv("btn-en").classList.toggle("on",lang==="en");
  cv("btn-ru").classList.toggle("on",lang==="ru");
  fit("globe",520);fit("dial",330);fit("league",560);fit("buoy",420);fit("field",430);fit("ledger",430);
  drawGlobe();drawDial();drawLeague();drawBuoy();drawField();drawLedger();drawGates();
}
cv("btn-en").onclick=()=>{lang="en";render();fillBuoySel();drawBuoy();fillFieldSel();drawField();};
cv("btn-ru").onclick=()=>{lang="ru";render();fillBuoySel();drawBuoy();fillFieldSel();drawField();};
window.onresize=()=>render();
setInterval(()=>{if(spin&&!drag){rot+=0.0016;drawGlobe();}},30);
render();fillBuoySel();fillFieldSel();
</script>
</body>
</html>
"""

out = LAB / "index.html"
out.write_text(HTML.replace("__DATA__", PAYLOAD), encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size/1e3:.0f} KB; storms={len(storms)}, "
      f"buoys={len(buoy_events)}, fields={len(fields)}, ledger={len(ledger_s)} seasons)")
