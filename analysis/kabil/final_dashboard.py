"""Dashboard of the final charts: ONE self-contained, offline page  analysis/outputs/kabil/final/dashboard.html.

    python -m analysis.kabil.final_dashboard       (also run by `python -m analysis.kabil.final_charts`)

Reads final/index.json and the final/*.json chart files.  Everything (CSS, JS, the JSON data) is inlined: no external link, font or library.
The charts are drawn in the browser as SVG straight from the JSON (hover tooltips with exact values); the KPI row is computed in the
browser from the same JSON.  Colours are the ones of the PNGs (final_style.py): the same colour for the same entity, validated for light
and dark mode.
"""
from __future__ import annotations
import json
from . import final_style as F
from .render import KABIL_OUT

FINAL = KABIL_OUT / "final"

SECTIONS = [  # (heading, anchor, chart ids in story order)
    ("Consumption", "consumption", ["sales_total_trend"]),
    ("Who consumes", "who", ["sales_voltage_donut_2025", "sector_group_donut_2020", "sector_ranked_bar"]),
    ("Growth", "growth", ["sales_growth_by_period"]),
    ("Supply", "supply", ["peak_vs_capacity", "capacity_by_type_stacked", "generation_mix_donut_2025"]),
]
GEN = ["Combined cycle", "Steam plants", "Gas turbines", "Hydro", "Wind", "Solar"]
BREAK = [2017, "Capacity definition changes (gross → net)"]
CFG = {   # colour keys = CSS variables --blue, --orange ... (same entity, same colour as the PNGs)
    "sales_total_trend": dict(colors=["orange", "blue"], order=[0, 1], legend=[1, 0], lw=[2.6, 3.8], r=[5, 3.6]),
    "sales_voltage_donut_2025": dict(colors=["blue", "orange", "green"], labels=["Low voltage (BT)", "Medium voltage (MT)", "High voltage (HT)"]),
    "sector_group_donut_2020": dict(colors=["blue", "cyan", "magenta"]),
    "sector_ranked_bar": dict(colors=["blue"]),
    "sales_growth_by_period": dict(colors=["blue", "orange", "green", "slate"]),
    "peak_vs_capacity": dict(colors=["blue", "orange"], order=[1, 0], legend=[0, 1], lw=[3.8, 3.2], r=[3.6, 4.6], vline=BREAK),
    "capacity_by_type_stacked": dict(colors=["blue", "magenta", "orange", "violet", "green", "amber"], labels=GEN[:5] + ["Solar PV"], vline=BREAK),
    "generation_mix_donut_2025": dict(colors=["blue", "magenta", "orange", "violet", "green", "amber"], labels=GEN),
}
WIDE = ["sales_total_trend", "sector_ranked_bar", "sales_growth_by_period", "peak_vs_capacity"]
WARN = ["peak_vs_capacity", "capacity_by_type_stacked"]


def colors_css() -> str:
    light = dict(blue=F.BLUE, orange=F.ORANGE, green=F.GREEN, cyan=F.CYAN, violet=F.VIOLET, magenta=F.MAGENTA, amber=F.AMBER, slate=F.SLATE)
    dark = dict(light, amber=F.AMBER_DARK, slate=F.SLATE_DARK)
    f = lambda d: "".join(f"--{k}:{v};" for k, v in d.items())
    return f":root{{{f(light)}}}@media (prefers-color-scheme:dark){{:root:not([data-theme=light]){{{f(dark)}}}}}:root[data-theme=dark]{{{f(dark)}}}"


def build() -> str:
    index = json.loads((FINAL / "index.json").read_text(encoding="utf-8"))
    charts = {c["id"]: json.loads((FINAL / c["file"]).read_text(encoding="utf-8")) for c in index["charts"]}
    ids = [c["id"] for c in index["charts"]]
    assert sorted(ids) == sorted(i for _, _, g in SECTIONS for i in g), "dashboard sections must cover the final charts exactly once"
    data = dict(index=index["charts"], charts=charts)
    cfg = dict(charts=CFG, sections=[dict(name=n, id=a, ids=g) for n, a, g in SECTIONS], wide=WIDE, warn=WARN)
    esc = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    page = TEMPLATE.replace("__COLORS__", colors_css()).replace("__DATA__", esc(data)).replace("__CFG__", esc(cfg))
    (FINAL / "dashboard.html").write_text(page, encoding="utf-8")
    return page


TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>STEG electricity dashboard</title>
<style>
__COLORS__
:root{--bg:#f4f6f9;--card:#fff;--ink:#0f1420;--ink2:#374151;--muted:#5f6b7a;--line:#e2e6ec;--grid:#e8ebf0;--accent:#1d5fd6;--warn:#b86b00;--shadow:0 1px 2px rgba(15,20,32,.05),0 4px 16px rgba(15,20,32,.04);color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#0f1012;--card:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--muted:#9aa1ad;--line:#2f2f2d;--grid:#2a2a28;--accent:#7aa8f7;--warn:#f2b24c;--shadow:none;color-scheme:dark}}
:root[data-theme=dark]{--bg:#0f1012;--card:#1a1a19;--ink:#f0efec;--ink2:#c3c2b7;--muted:#9aa1ad;--line:#2f2f2d;--grid:#2a2a28;--accent:#7aa8f7;--warn:#f2b24c;--shadow:none;color-scheme:dark}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:74px}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 "Segoe UI",Inter,system-ui,-apple-system,Roboto,Arial,sans-serif;-webkit-text-size-adjust:100%}
.wrap{max-width:1240px;margin:0 auto;padding:0 20px}
.top{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.bar{display:flex;align-items:center;justify-content:space-between;gap:16px;min-height:58px}
.brand{font-weight:750;font-size:17px;letter-spacing:-.01em;white-space:nowrap}.brand small{font-weight:500;color:var(--muted);margin-left:8px}
nav{display:flex;gap:4px;overflow-x:auto}nav a{color:var(--ink2);text-decoration:none;padding:7px 12px;border-radius:99px;font-size:14px;white-space:nowrap}nav a:hover{background:var(--line)}
#theme{border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:99px;width:38px;height:38px;cursor:pointer;font-size:17px;line-height:1;flex:none}
#theme:hover{border-color:var(--accent)}
.hero{padding:30px 0 6px}.hero h1{margin:0 0 6px;font-size:clamp(26px,4vw,40px);line-height:1.12;letter-spacing:-.02em}.hero p{margin:0;color:var(--muted);max-width:760px;font-size:16px}
.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:14px;margin:22px 0 8px}
.kpi{display:block;background:var(--card);border:1px solid var(--line);border-left:4px solid var(--kc,var(--accent));border-radius:14px;padding:14px 16px 13px;box-shadow:var(--shadow);color:inherit;text-decoration:none;transition:transform .15s,border-color .15s}
.kpi:hover{transform:translateY(-2px)}.kpi .l{font-size:12.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;font-weight:600}
.kpi .v{font-size:clamp(28px,3.2vw,36px);font-weight:760;letter-spacing:-.02em;margin:3px 0 1px;font-variant-numeric:tabular-nums;line-height:1.1}.kpi .v small{font-size:15px;font-weight:600;color:var(--muted);margin-left:5px;letter-spacing:0}
.kpi .s{font-size:13px;color:var(--ink2);line-height:1.35}
section.sec{margin-top:34px}.sec h2{font-size:21px;margin:0 0 14px;letter-spacing:-.01em;display:flex;align-items:center;gap:10px}.sec h2:after{content:"";height:1px;background:var(--line);flex:1}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}.wide{grid-column:1/-1}
@media (max-width:860px){.grid{grid-template-columns:minmax(0,1fr)}.wrap{padding:0 14px}.brand small{display:none}}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 20px 14px;box-shadow:var(--shadow);min-width:0}.card.warn{border-color:color-mix(in srgb,var(--warn) 55%,var(--line))}
.badge{display:inline-block;font-size:12px;font-weight:650;color:var(--accent);background:color-mix(in srgb,var(--accent) 11%,transparent);border-radius:99px;padding:2px 10px;margin-bottom:8px}
.card h3{margin:0 0 4px;font-size:19px;letter-spacing:-.01em;line-height:1.25}.take{margin:0 0 10px;color:var(--ink2);font-size:14.5px}
.legend{display:flex;flex-wrap:wrap;gap:6px 18px;margin:2px 0 6px;font-size:13.5px;color:var(--ink2)}.legend i{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:7px;vertical-align:-1px}
.chart{width:100%;min-height:120px}.chart svg{display:block;max-width:100%;overflow:visible}
svg .grid{stroke:var(--grid);stroke-width:1}svg .axis{stroke:var(--line);stroke-width:1.5}svg .tick{fill:var(--muted);font-size:12px}svg .unit{fill:var(--muted);font-size:12px}
svg .val{fill:var(--ink);font-size:12.5px;font-weight:700;font-variant-numeric:tabular-nums}svg .cat{fill:var(--ink);font-size:14px}svg .name{fill:var(--ink2);font-size:13px}
svg .halo{paint-order:stroke;stroke:var(--card);stroke-width:6px;stroke-linejoin:round}svg .cross{stroke:var(--muted);stroke-width:1;stroke-dasharray:3 3}
svg .brk{stroke:var(--muted);stroke-width:1.6;stroke-dasharray:5 4;opacity:.7}svg .brkt{fill:var(--muted);font-size:12px}
svg .hit{fill:transparent}svg .bar{transition:opacity .12s}svg .dim{opacity:.4}
.donut{display:flex;gap:26px;align-items:center;justify-content:center;flex-wrap:wrap;padding:6px 0 4px}.dsvg svg path{transition:opacity .12s,transform .12s;transform-origin:center;transform-box:fill-box}
.dlist{list-style:none;margin:0;padding:0;display:grid;gap:4px;min-width:215px;flex:1;max-width:380px}
.dlist li{display:grid;grid-template-columns:14px 1fr auto;column-gap:10px;align-items:center;padding:6px 8px;border-radius:10px;cursor:default;transition:opacity .12s,background .12s}.dlist li:hover{background:color-mix(in srgb,var(--ink) 5%,transparent)}
.dlist i{width:12px;height:12px;border-radius:50%}.dlist .n{font-size:15px;line-height:1.25}.dlist .n small{display:block;color:var(--muted);font-size:12.5px}.dlist b{font-size:17px;font-variant-numeric:tabular-nums}.dim{opacity:.4}
details{margin-top:10px;border-top:1px solid var(--line);padding-top:8px;color:var(--ink2);font-size:13.5px}summary{cursor:pointer;font-weight:600;color:var(--ink2);padding:2px 0}summary:hover{color:var(--accent)}
.card.warn details.care summary{color:var(--warn)}details ul{margin:6px 0 2px;padding-left:20px}details li{margin:3px 0}
.tbl{max-height:260px;overflow:auto;margin-top:6px;border:1px solid var(--line);border-radius:10px}table{border-collapse:collapse;width:100%;font-size:12.5px;font-variant-numeric:tabular-nums}
th,td{padding:5px 10px;text-align:right;border-bottom:1px solid var(--line);white-space:nowrap}th:first-child,td:first-child{text-align:left;position:sticky;left:0;background:var(--card)}thead th{position:sticky;top:0;background:var(--card);color:var(--muted)}
footer{margin:40px 0 50px;color:var(--muted);font-size:13px;border-top:1px solid var(--line);padding-top:16px}
.tip{position:fixed;z-index:50;pointer-events:none;display:none;background:var(--card);color:var(--ink);border:1px solid var(--line);border-radius:12px;padding:9px 11px;box-shadow:0 8px 30px rgba(0,0,0,.22);font-size:13px;min-width:150px;max-width:300px}
.tip h4{margin:0 0 5px;font-size:13px}.tr{display:flex;align-items:center;gap:8px;line-height:1.55}.tr i{width:10px;height:10px;border-radius:3px;flex:none}.tr span{flex:1;color:var(--ink2)}.tr b{font-variant-numeric:tabular-nums}.tr em{font-style:normal;color:var(--muted);font-weight:400}
.tip hr{border:0;border-top:1px solid var(--line);margin:5px 0}
@media (prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
@media print{.top,#theme{display:none}.card{break-inside:avoid;box-shadow:none}}
</style></head>
<body>
<header class="top"><div class="wrap bar"><div class="brand">STEG<small>electricity dashboard</small></div><nav id="nav" aria-label="Sections"></nav><button id="theme" type="button" aria-label="Switch between light and dark mode" title="Light / dark">&#9788;</button></div></header>
<main class="wrap">
<div class="hero"><h1>Electricity consumption and supply in Tunisia</h1><p>How much electricity STEG sells, who uses it, how fast demand grows and whether supply keeps up. Source: STEG annual reports 2005&ndash;2025. Hover any chart for exact values.</p></div>
<section class="kpis" id="kpis" aria-label="Key figures"></section>
<div id="sections"></div>
<footer>Source: STEG annual reports 2005&ndash;2025 (data/kabil). KPIs and charts are computed in your browser from the final chart files (<code>final/*.json</code>); this page needs no internet connection. Charts marked in orange have a definition change in the source data: read their notes.</footer>
</main>
<div class="tip" id="tip" role="status"></div>
<script id="data" type="application/json">__DATA__</script>
<script id="cfg" type="application/json">__CFG__</script>
<script>
(function(){
'use strict';
var D=JSON.parse(document.getElementById('data').textContent), C=JSON.parse(document.getElementById('cfg').textContent);
var NS='http://www.w3.org/2000/svg', tip=document.getElementById('tip');
function $(s,r){return (r||document).querySelector(s)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function nf(v,d){d=d||0;return Number(v).toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d})}
function vf(v){return Number.isInteger(v)||Math.abs(v)>=100?nf(v,0):nf(v,Math.abs(v)>=10?1:2)}
function last(a){for(var i=a.length-1;i>=0;i--)if(a[i]!=null)return {i:i,v:a[i]};return null}
function first(a){for(var i=0;i<a.length;i++)if(a[i]!=null)return {i:i,v:a[i]};return null}
function S(tag,at,parent,text){var e=document.createElementNS(NS,tag);for(var k in at)e.setAttribute(k,at[k]);if(text!==undefined)e.textContent=text;if(parent)parent.appendChild(e);return e}
function fill(e,key){e.style.fill='var(--'+key+')';return e}
function stroke(e,key){e.style.stroke='var(--'+key+')';return e}
function niceStep(range,n){var raw=range/n,p=Math.pow(10,Math.floor(Math.log10(raw))),f=raw/p;return (f<=1?1:f<=2?2:f<=2.5?2.5:f<=5?5:10)*p}
function legend(items){return '<div class="legend">'+items.map(function(it){return '<span><i style="background:var(--'+it.c+')"></i>'+esc(it.n)+'</span>'}).join('')+'</div>'}
var row=function(c,n,v){return '<div class="tr"><i style="background:var(--'+c+')"></i><span>'+esc(n)+'</span><b>'+v+'</b></div>'};
function showTip(html,ev){tip.innerHTML=html;tip.style.display='block';var pad=14,x=ev.clientX+pad,y=ev.clientY+pad,r=tip.getBoundingClientRect();if(x+r.width>innerWidth-8)x=ev.clientX-r.width-pad;if(y+r.height>innerHeight-8)y=ev.clientY-r.height-pad;tip.style.left=Math.max(8,x)+'px';tip.style.top=Math.max(8,y)+'px'}
function hideTip(){tip.style.display='none'}
function names(id,spec){var c=C.charts[id];return c.labels||spec.x.values}
function seriesNames(id,spec){var c=C.charts[id];return c.labels||spec.series.map(function(s){return s.name})}

/* ---------------------------------------------------------------- line (years on x, gaps break the line) */
function drawLine(host,id,spec){
  var cf=C.charts[id],W=Math.max(host.clientWidth,260),H=Math.round(Math.max(270,Math.min(390,W*.44))),m={l:56,r:W<520?46:64,t:24,b:30};
  host.innerHTML='';var svg=S('svg',{width:W,height:H,viewBox:'0 0 '+W+' '+H,role:'img','aria-label':spec.title},host);
  var xs=spec.x.values,x0=Math.min.apply(null,xs),x1=Math.max.apply(null,xs),ser=spec.series,nm=seriesNames(id,spec);
  var vals=ser.map(function(s){var o={};xs.forEach(function(x,i){if(s.values[i]!=null)o[x]=s.values[i]});return o});
  var maxv=Math.max.apply(null,[].concat.apply([],ser.map(function(s){return s.values.filter(function(v){return v!=null})})));
  var st=niceStep(maxv,5),ymax=Math.ceil(maxv*1.05/st)*st;
  var sx=function(x){return m.l+(x-x0)/(x1-x0)*(W-m.l-m.r)},sy=function(v){return H-m.b-v/ymax*(H-m.t-m.b)};
  S('text',{x:2,y:12,class:'unit'},svg,ser[0].unit);
  for(var v=0;v<=ymax+1e-9;v+=st){S('line',{x1:m.l,x2:W-m.r,y1:sy(v),y2:sy(v),class:v===0?'axis':'grid'},svg);S('text',{x:m.l-8,y:sy(v)+4,'text-anchor':'end',class:'tick'},svg,nf(v))}
  var step=W<520?10:5;for(var y=Math.ceil(x0/step)*step;y<=x1;y+=step)S('text',{x:sx(y),y:H-m.b+20,'text-anchor':'middle',class:'tick'},svg,String(y));
  if(cf.vline){var bx=sx(cf.vline[0]);S('line',{x1:bx,x2:bx,y1:m.t+36,y2:H-m.b,class:'brk'},svg);var lines=cf.vline[1].split(' (');var t=S('text',{x:bx,y:m.t+13,'text-anchor':'middle',class:'brkt halo'},svg,lines[0]);S('text',{x:bx,y:m.t+28,'text-anchor':'middle',class:'brkt halo'},svg,lines[1]?'('+lines[1]:'')}
  var dots=[];
  (cf.order||ser.map(function(_,i){return i})).forEach(function(i){
    var d='',prev=false;for(var x=x0;x<=x1;x++){var v=vals[i][x];if(v==null){prev=false;continue}d+=(prev?'L':'M')+sx(x).toFixed(1)+' '+sy(v).toFixed(1);prev=true}
    stroke(S('path',{d:d,fill:'none','stroke-width':(cf.lw||[])[i]||3.4,'stroke-linecap':'round','stroke-linejoin':'round'},svg),cf.colors[i]);
    xs.forEach(function(x){var v=vals[i][x];if(v!=null){var c=S('circle',{cx:sx(x),cy:sy(v),r:(cf.r||[])[i]||3.6},svg);fill(c,cf.colors[i]);c.style.stroke='var(--card)';c.setAttribute('stroke-width',1.6);dots.push({i:i,x:x,c:c})}})
  });
  var ends=ser.map(function(s,i){var l=last(s.values);return {i:i,x:xs[l.i],v:l.v}}).sort(function(a,b){return b.v-a.v});
  ends.forEach(function(e,k){var above=k===0||ends.length===1;var t=S('text',{x:sx(e.x)+10,y:sy(e.v)+(above?-8:16),class:'val'},svg,nf(e.v));fill(t,cf.colors[e.i])});
  var cross=S('line',{y1:m.t,y2:H-m.b,class:'cross',visibility:'hidden'},svg),ov=S('rect',{x:m.l,y:m.t,width:W-m.l-m.r,height:H-m.t-m.b,class:'hit'},svg);
  function move(ev){var r=svg.getBoundingClientRect(),px=ev.clientX-r.left,yr=Math.round(x0+(px-m.l)/(W-m.l-m.r)*(x1-x0));yr=Math.max(x0,Math.min(x1,yr));
    cross.setAttribute('x1',sx(yr));cross.setAttribute('x2',sx(yr));cross.setAttribute('visibility','visible');
    dots.forEach(function(d){d.c.setAttribute('r',d.x===yr?(((cf.r||[])[d.i]||3.6)+2.4):((cf.r||[])[d.i]||3.6))});
    var h='<h4>'+yr+'</h4>';(cf.legend||ser.map(function(_,i){return i})).forEach(function(i){var v=vals[i][yr];h+=row(cf.colors[i],nm[i],v==null?'<em>no data</em>':vf(v)+' <em>'+esc(ser[i].unit)+'</em>')});showTip(h,ev)}
  ov.addEventListener('pointermove',move);ov.addEventListener('pointerdown',move);ov.addEventListener('pointerleave',function(){hideTip();cross.setAttribute('visibility','hidden');dots.forEach(function(d){d.c.setAttribute('r',(cf.r||[])[d.i]||3.6)})});
}

/* ---------------------------------------------------------------- donut + list */
function arc(cx,cy,R,r,a0,a1){var p=function(rad,a){return [cx+rad*Math.cos(a),cy+rad*Math.sin(a)]},A=p(R,a0),B=p(R,a1),Cc=p(r,a1),Dd=p(r,a0),lg=(a1-a0)>Math.PI?1:0;
  return 'M'+A[0]+' '+A[1]+'A'+R+' '+R+' 0 '+lg+' 1 '+B[0]+' '+B[1]+'L'+Cc[0]+' '+Cc[1]+'A'+r+' '+r+' 0 '+lg+' 0 '+Dd[0]+' '+Dd[1]+'Z'}
function drawDonut(host,id,spec){
  var cf=C.charts[id],vals=spec.series[0].values,unit=spec.series[0].unit,nm=names(id,spec),tot=vals.reduce(function(a,b){return a+b},0);
  host.innerHTML='<div class="donut"><div class="dsvg"></div><ul class="dlist"></ul></div>';
  var size=Math.max(180,Math.min(host.clientWidth-8,250)),R=size/2-3,r=R*.66,cx=size/2,svg=S('svg',{width:size,height:size,viewBox:'0 0 '+size+' '+size,role:'img','aria-label':spec.title},$('.dsvg',host));
  var a=-Math.PI/2,paths=[],lis=[],ul=$('.dlist',host);
  vals.forEach(function(v,i){var sw=v/tot*Math.PI*2,p=S('path',{d:arc(cx,cx,R,r,a,a+Math.max(sw,.0004)),'stroke-width':2.6},svg);fill(p,cf.colors[i]);p.style.stroke='var(--card)';paths.push(p);a+=sw;
    var li=document.createElement('li');li.innerHTML='<i style="background:var(--'+cf.colors[i]+')"></i><span class="n">'+esc(nm[i])+'<small>'+nf(v)+' '+esc(unit)+'</small></span><b>'+nf(v/tot*100,1)+'%</b>';ul.appendChild(li);lis.push(li)});
  S('text',{x:cx,y:cx+4,'text-anchor':'middle','font-size':size*.14,'font-weight':760,style:'fill:var(--ink);font-variant-numeric:tabular-nums'},svg,nf(tot));
  S('text',{x:cx,y:cx+size*.1+6,'text-anchor':'middle',class:'tick'},svg,unit+(spec.year?' · '+spec.year:''));
  function hi(i,ev){paths.forEach(function(p,j){p.classList.toggle('dim',i!=null&&i!==j)});lis.forEach(function(l,j){l.classList.toggle('dim',i!=null&&i!==j)});
    if(i==null){hideTip();return}if(ev)showTip('<h4>'+esc(nm[i])+'</h4>'+row(cf.colors[i],'Value',nf(vals[i])+' <em>'+esc(unit)+'</em>')+row(cf.colors[i],'Share',nf(vals[i]/tot*100,1)+'%'),ev)}
  paths.forEach(function(p,i){p.addEventListener('pointermove',function(e){hi(i,e)});p.addEventListener('pointerdown',function(e){hi(i,e)});p.addEventListener('pointerleave',function(){hi(null)})});
  lis.forEach(function(l,i){l.addEventListener('pointerenter',function(e){hi(i,null);paths[i].dispatchEvent(new Event('x'))});l.addEventListener('pointermove',function(e){hi(i,e)});l.addEventListener('pointerleave',function(){hi(null)})});
}

/* ---------------------------------------------------------------- horizontal ranked bars */
function drawHBar(host,id,spec){
  var cf=C.charts[id],pairs=spec.x.values.map(function(n,i){return [n,spec.series[0].values[i]]}).sort(function(a,b){return b[1]-a[1]}),tot=pairs.reduce(function(a,p){return a+p[1]},0),unit=spec.series[0].unit;
  var W=Math.max(host.clientWidth,260),rowH=30,labW=Math.min(W*.42,Math.max.apply(null,pairs.map(function(p){return p[0].length}))*7.3+14),m={l:labW,r:54,t:20,b:26},H=pairs.length*rowH+m.t+m.b;
  host.innerHTML='';var svg=S('svg',{width:W,height:H,viewBox:'0 0 '+W+' '+H,role:'img','aria-label':spec.title},host);
  var mx=pairs[0][1],st=niceStep(mx,5),xmax=Math.ceil(mx*1.04/st)*st,sx=function(v){return m.l+v/xmax*(W-m.l-m.r)};
  S('text',{x:W-m.r,y:11,'text-anchor':'end',class:'unit'},svg,unit);
  for(var v=0;v<=xmax+1e-9;v+=st){S('line',{x1:sx(v),x2:sx(v),y1:m.t,y2:H-m.b,class:v===0?'axis':'grid'},svg);S('text',{x:sx(v),y:H-m.b+17,'text-anchor':'middle',class:'tick'},svg,nf(v))}
  var bars=[];pairs.forEach(function(p,i){var y=m.t+i*rowH,g=S('g',{},svg);S('text',{x:m.l-10,y:y+rowH/2+4.5,'text-anchor':'end',class:'name'},g,p[0]);
    var b=S('rect',{x:m.l,y:y+5,width:Math.max(2,sx(p[1])-m.l),height:rowH-10,rx:3,class:'bar'},g);fill(b,cf.colors[0]);S('text',{x:sx(p[1])+7,y:y+rowH/2+4.5,class:'val'},g,nf(p[1]));
    var hit=S('rect',{x:0,y:y,width:W,height:rowH,class:'hit'},g);bars.push(b);
    function over(e){bars.forEach(function(q,j){q.classList.toggle('dim',j!==i)});showTip('<h4>'+esc(p[0])+'</h4>'+row(cf.colors[0],unit,nf(p[1]))+row(cf.colors[0],'Share of total',nf(p[1]/tot*100,1)+'%')+'<hr><div class="tr"><span>Rank</span><b>'+(i+1)+' of '+pairs.length+'</b></div>',e)}
    hit.addEventListener('pointermove',over);hit.addEventListener('pointerdown',over);hit.addEventListener('pointerleave',function(){bars.forEach(function(q){q.classList.remove('dim')});hideTip()})})
}

/* ---------------------------------------------------------------- grouped bars (categories on x) */
function drawGroups(host,id,spec){
  var cf=C.charts[id],cats=spec.x.values,ser=spec.series,n=ser.length,nm=seriesNames(id,spec),W=Math.max(host.clientWidth,260),H=Math.round(Math.max(290,Math.min(380,W*.4))),m={l:48,r:10,t:22,b:36};
  host.innerHTML='';var svg=S('svg',{width:W,height:H,viewBox:'0 0 '+W+' '+H,role:'img','aria-label':spec.title},host);
  var all=[].concat.apply([],ser.map(function(s){return s.values})),lo=Math.min(0,Math.min.apply(null,all)),hi=Math.max.apply(null,all),st=niceStep(hi-lo,7),ymin=Math.floor(lo/st)*st,ymax=Math.ceil(hi*1.12/st)*st;
  var sy=function(v){return H-m.b-(v-ymin)/(ymax-ymin)*(H-m.t-m.b)};S('text',{x:2,y:12,class:'unit'},svg,ser[0].unit);
  for(var v=ymin;v<=ymax+1e-9;v+=st){S('line',{x1:m.l,x2:W-m.r,y1:sy(v),y2:sy(v),class:Math.abs(v)<1e-9?'axis':'grid'},svg);S('text',{x:m.l-8,y:sy(v)+4,'text-anchor':'end',class:'tick'},svg,nf(v)+'%')}
  var gw=(W-m.l-m.r)/cats.length,bw=Math.min(40,gw*.78/n),rects=[];
  cats.forEach(function(c,ci){var gx=m.l+gw*ci+gw/2;S('text',{x:gx,y:H-m.b+23,'text-anchor':'middle',class:'cat'},svg,c);
    ser.forEach(function(s,k){var v=s.values[ci];if(v==null)return;var x=gx+(k-(n-1)/2)*(bw+3)-bw/2,y0=sy(0),y1=sy(v),b=S('rect',{x:x,y:Math.min(y0,y1),width:bw,height:Math.max(1.5,Math.abs(y1-y0)),rx:2,class:'bar'},svg);fill(b,cf.colors[k]);rects.push(b);
      if(bw>=30)S('text',{x:x+bw/2,y:v>=0?y1-6:y1+15,'text-anchor':'middle',class:'val'},svg,(v<0?'−':'')+nf(Math.abs(v),1)+'%');
      function over(e){rects.forEach(function(q){q.classList.toggle('dim',q!==b)});showTip('<h4>'+esc(c)+'</h4>'+row(cf.colors[k],nm[k],(v<0?'−':'')+nf(Math.abs(v),2)+'% <em>per year</em>'),e)}
      b.addEventListener('pointermove',over);b.addEventListener('pointerdown',over);b.addEventListener('pointerleave',function(){rects.forEach(function(q){q.classList.remove('dim')});hideTip()})})})
}

/* ---------------------------------------------------------------- stacked bars on a true year axis */
function drawStack(host,id,spec){
  var cf=C.charts[id],xs=spec.x.values,ser=spec.series,nm=seriesNames(id,spec),W=Math.max(host.clientWidth,260),H=Math.round(Math.max(290,Math.min(400,W*.5))),m={l:56,r:14,t:24,b:30};
  host.innerHTML='';var svg=S('svg',{width:W,height:H,viewBox:'0 0 '+W+' '+H,role:'img','aria-label':spec.title},host);
  var tot=xs.map(function(_,i){return ser.reduce(function(a,s){return a+(s.values[i]||0)},0)}),mx=Math.max.apply(null,tot),st=niceStep(mx,5),ymax=Math.ceil(mx*1.18/st)*st;
  var x0=Math.min.apply(null,xs)-1.3,x1=Math.max.apply(null,xs)+1.5,sx=function(x){return m.l+(x-x0)/(x1-x0)*(W-m.l-m.r)},sy=function(v){return H-m.b-v/ymax*(H-m.t-m.b)},bw=(W-m.l-m.r)/(x1-x0)*.78;
  S('text',{x:2,y:12,class:'unit'},svg,ser[0].unit);
  for(var v=0;v<=ymax+1e-9;v+=st){S('line',{x1:m.l,x2:W-m.r,y1:sy(v),y2:sy(v),class:v===0?'axis':'grid'},svg);S('text',{x:m.l-8,y:sy(v)+4,'text-anchor':'end',class:'tick'},svg,nf(v))}
  var step=W<420?10:5;for(var y=Math.ceil((x0+1)/step)*step;y<=x1;y+=step)S('text',{x:sx(y),y:H-m.b+20,'text-anchor':'middle',class:'tick'},svg,String(y));
  if(cf.vline){var bx=sx(cf.vline[0]);S('line',{x1:bx,x2:bx,y1:m.t+36,y2:H-m.b,class:'brk'},svg);var ln=cf.vline[1].split(' (');S('text',{x:bx,y:m.t+13,'text-anchor':'middle',class:'brkt halo'},svg,ln[0]);S('text',{x:bx,y:m.t+28,'text-anchor':'middle',class:'brkt halo'},svg,ln[1]?'('+ln[1]:'')}
  var cols=[];xs.forEach(function(x,i){var acc=0,g=S('g',{},svg),parts=[];ser.forEach(function(s,k){var v=s.values[i]||0;if(!v)return;var r=S('rect',{x:sx(x)-bw/2,y:sy(acc+v),width:bw,height:Math.max(.8,sy(acc)-sy(acc+v)),class:'bar'},g);fill(r,cf.colors[k]);r.style.stroke='var(--card)';r.setAttribute('stroke-width',1);parts.push(r);acc+=v});cols.push(parts);
    if((i===0&&W>=480)||i===xs.length-1||xs[i+1]-x>1)S('text',{x:sx(x),y:sy(tot[i])-7,'text-anchor':'middle',class:'val'},g,nf(tot[i]));
    var hit=S('rect',{x:sx(x)-bw/2-1,y:m.t,width:bw+2,height:H-m.t-m.b,class:'hit'},g);
    function over(e){cols.forEach(function(p,j){p.forEach(function(q){q.classList.toggle('dim',j!==i)})});var h='<h4>'+x+'</h4>';for(var k=ser.length-1;k>=0;k--){var vv=ser[k].values[i];if(vv)h+=row(cf.colors[k],nm[k],vf(vv)+' <em>'+esc(ser[k].unit)+'</em>')}h+='<hr><div class="tr"><span><b>Total</b></span><b>'+nf(tot[i])+' <em>'+esc(ser[0].unit)+'</em></b></div>';showTip(h,e)}
    hit.addEventListener('pointermove',over);hit.addEventListener('pointerdown',over);hit.addEventListener('pointerleave',function(){cols.forEach(function(p){p.forEach(function(q){q.classList.remove('dim')})});hideTip()})})
}

/* ---------------------------------------------------------------- page assembly */
var DRAW={line:drawLine,donut:drawDonut,hbar:drawHBar,bar:drawGroups,stacked_bar:drawStack};
var meta={};D.index.forEach(function(c){meta[c.id]=c});
function legendFor(id,spec){var cf=C.charts[id];if(spec.type==='donut'||spec.type==='hbar')return '';var nm=seriesNames(id,spec),ord=cf.legend||spec.series.map(function(_,i){return i});return legend(ord.map(function(i){return {c:cf.colors[i],n:nm[i]}}))}
function dataTable(id,spec){var nm=seriesNames(id,spec),h;
  if(spec.type==='donut'||spec.type==='hbar'){h='<thead><tr><th>'+esc(spec.x.label)+'</th><th>'+esc(spec.series[0].unit)+'</th></tr></thead><tbody>'+spec.x.values.map(function(x,i){return '<tr><td>'+esc((C.charts[id].labels||[])[i]||x)+'</td><td>'+nf(spec.series[0].values[i],1)+'</td></tr>'}).join('')+'</tbody>'}
  else{h='<thead><tr><th>'+esc(spec.x.label)+'</th>'+spec.series.map(function(s,i){return '<th>'+esc(nm[i])+' ('+esc(s.unit)+')</th>'}).join('')+'</tr></thead><tbody>'+spec.x.values.map(function(x,i){return '<tr><td>'+esc(x)+'</td>'+spec.series.map(function(s){return '<td>'+(s.values[i]==null?'&mdash;':vf(s.values[i]))+'</td>'}).join('')+'</tr>'}).join('')+'</tbody>'}
  return '<div class="tbl"><table>'+h+'</table></div>'}
var sectionsEl=$('#sections'),navEl=$('#nav'),hosts={};
C.sections.forEach(function(sec){navEl.insertAdjacentHTML('beforeend','<a href="#'+sec.id+'">'+esc(sec.name)+'</a>');
  var s=document.createElement('section');s.className='sec';s.id=sec.id;s.innerHTML='<h2>'+esc(sec.name)+'</h2><div class="grid"></div>';var g=$('.grid',s);
  sec.ids.forEach(function(id){var spec=D.charts[id],mt=meta[id],warn=C.warn.indexOf(id)>=0,card=document.createElement('article');
    card.className='card'+(C.wide.indexOf(id)>=0?' wide':'')+(warn?' warn':'');card.id='chart-'+id;
    card.innerHTML='<span class="badge">'+esc(mt.story_step)+'</span><h3>'+esc(spec.title)+'</h3><p class="take">'+esc(spec.takeaway)+'</p><div class="lg">'+legendFor(id,spec)+'</div><div class="chart"></div>'
      +'<details class="care"><summary>Read with care</summary><ul>'+spec.caveats.map(function(c){return '<li>'+esc(c)+'</li>'}).join('')+'</ul></details>'
      +'<details><summary>Data table</summary>'+dataTable(id,spec)+'</details>';
    g.appendChild(card);hosts[id]=$('.chart',card)});
  sectionsEl.appendChild(s)});
function drawAll(){Object.keys(hosts).forEach(function(id){var spec=D.charts[id];DRAW[spec.type](hosts[id],id,spec)})}

/* KPIs: computed here from the final JSON files */
function kpis(){
  var T=D.charts.sales_total_trend,dom=T.series.filter(function(s){return /domestic/i.test(s.name)})[0],pub=T.series.filter(function(s){return /published/i.test(s.name)})[0];
  var G=D.charts.sales_growth_by_period,gt=G.series.filter(function(s){return /^total/i.test(s.name)})[0],P=D.charts.peak_vs_capacity,pk=P.series.filter(function(s){return /peak/i.test(s.name)})[0],cp=P.series.filter(function(s){return /capacity/i.test(s.name)})[0];
  var M=D.charts.generation_mix_donut_2025,mv=M.series[0].values,tot=mv.reduce(function(a,b){return a+b},0),ren=0;M.x.values.forEach(function(n,i){if(/hydro|wind|solar/i.test(n))ren+=mv[i]});
  var d=last(dom.values),pu=last(pub.values),gl=last(gt.values),g0=first(gt.values),p1=last(pk.values),p0=first(pk.values),c1=last(cp.values);
  var yr=function(spec,i){return spec.x.values[i]};
  return [
   {k:'blue',l:'Domestic sales, '+yr(T,d.i),v:nf(d.v),u:'GWh',s:'BT+MT+HT network sales. Published total incl. exports and adjustments: '+nf(pu.v)+' GWh ('+yr(T,pu.i)+').',a:'sales_total_trend'},
   {k:'slate',l:'Average growth, '+G.x.values[gl.i].replace(/–2(0)(\d\d)$/,'–$2'),v:(gl.v>=0?'+':'−')+nf(Math.abs(gl.v),1)+'%',u:'per year',s:'Slowing from '+nf(g0.v,1)+'% a year in '+G.x.values[g0.i]+'.',a:'sales_growth_by_period'},
   {k:'blue',l:'Peak demand, '+yr(P,p1.i),v:nf(p1.v),u:'MW',s:nf(p1.v/p0.v,1)+'× the '+nf(p0.v)+' MW of '+yr(P,p0.i)+'.',a:'peak_vs_capacity'},
   {k:'orange',l:'Installed capacity, '+yr(P,c1.i),v:nf(c1.v),u:'MW',s:nf((c1.v/p1.v-1)*100,0)+'% above the peak. Net basis since 2019 (gross before).',a:'peak_vs_capacity'},
   {k:'green',l:'Renewables share, 2025',v:nf(ren/tot*100,1)+'%',u:'of generation',s:'Wind + hydro + solar: '+nf(ren)+' of '+nf(tot)+' GWh.',a:'generation_mix_donut_2025'}]}
$('#kpis').innerHTML=kpis().map(function(k){return '<a class="kpi" style="--kc:var(--'+k.k+')" href="#chart-'+k.a+'"><div class="l">'+esc(k.l)+'</div><div class="v">'+esc(k.v)+'<small>'+esc(k.u)+'</small></div><div class="s">'+esc(k.s)+'</div></a>'}).join('');

/* theme toggle (remembered when storage is available) */
var root=document.documentElement,btn=$('#theme');
function isDark(){return root.dataset.theme?root.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches}
function setIcon(){btn.innerHTML=isDark()?'&#9790;':'&#9788;'}
try{var saved=localStorage.getItem('steg-theme');if(saved)root.dataset.theme=saved}catch(e){}
btn.addEventListener('click',function(){var n=isDark()?'light':'dark';root.dataset.theme=n;try{localStorage.setItem('steg-theme',n)}catch(e){}setIcon()});
matchMedia('(prefers-color-scheme:dark)').addEventListener&&matchMedia('(prefers-color-scheme:dark)').addEventListener('change',setIcon);setIcon();

drawAll();
var raf=0,ro=window.ResizeObserver&&new ResizeObserver(function(){cancelAnimationFrame(raf);raf=requestAnimationFrame(drawAll)});
if(ro)Object.keys(hosts).forEach(function(id){ro.observe(hosts[id])});else addEventListener('resize',function(){cancelAnimationFrame(raf);raf=requestAnimationFrame(drawAll)});
document.addEventListener('scroll',hideTip,{passive:true});
window.__dash={ready:true,charts:Object.keys(hosts).length};
})();
</script>
</body></html>
"""


if __name__ == "__main__":
    page = build()
    print(f"dashboard.html written: {len(page) / 1e3:.0f} KB -> {FINAL / 'dashboard.html'}")
