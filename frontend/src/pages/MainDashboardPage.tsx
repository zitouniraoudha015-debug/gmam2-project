import { useEffect, useMemo, useState } from 'react';
import ReactECharts from 'echarts-for-react';
import { Activity, ArrowDownToLine, ArrowUpRight, Database, RefreshCw, ShieldCheck, SlidersHorizontal } from 'lucide-react';
import '../main-dashboard.css';

type Peer = { name: string; year: number; value: number };
type KPI = {
  id: string; name: string; unit: string; decimals: number; better: 'up'|'down'; chart: string;
  formula: string; question: string; reading: string; why: string; first_year: number; last_year: number;
  first: number; latest: number; five_years_ago: number;
  change_total: number|null; change_5y: number|null; change_unit: string; values: number[];
};
type Extras = {
  intensity_path: {gdp_bn_usd:number[]; demand_twh:number[]};
  renewable_sources: Record<string,number[]>; peers: Peer[];
};
type Provenance = {ready:boolean; run_id?:string; dataset_version?:string; inputs_changed?:boolean;updated_utc?:string;missing_inputs?:string[];status:string};
type Response = {demo:false;years:number[];kpis:KPI[];extras:Extras;provenance:Provenance};
const API='/api/v1/main-dashboard';
const GREEN='#008b77', DARK='#143b39', AMBER='#e79c51', BLUE='#448ecc', GRID='#edf1f0';
const fmt=(v:number|null|undefined, d=1)=>v==null||!Number.isFinite(v)?'—':v.toLocaleString('en-US',{minimumFractionDigits:d,maximumFractionDigits:d});

async function request<T>(path:string, method='GET'):Promise<T> {
  const r=await fetch(API+path,{method});
  if(!r.ok){const body=await r.json().catch(()=>({}));throw new Error(body.detail||`${r.status} ${r.statusText}`)}
  return r.json() as Promise<T>;
}

function chartOption(k:KPI, years:number[], ex:Extras, from:number, to:number): Record<string,unknown> {
  const values=k.values.slice(from,to+1), yr=years.slice(from,to+1).map(String);
  const common={backgroundColor:'transparent',animationDuration:450,
    textStyle:{fontFamily:'DM Sans, sans-serif',color:DARK},
    tooltip:{trigger:'axis',axisPointer:{type:'cross'},valueFormatter:(v:number)=>fmt(v,k.decimals)+' '+k.unit},
    grid:{top:25,right:20,bottom:48,left:58,containLabel:false},
    toolbox:{right:0,feature:{saveAsImage:{title:'Download image'},restore:{title:'Reset zoom'}}},
    dataZoom:[{type:'inside',start:0,end:100},{type:'slider',height:13,bottom:2,show:to-from>10}],
    xAxis:{type:'category',data:yr,axisLabel:{color:'#71828b',hideOverlap:true},axisLine:{lineStyle:{color:'#dae5e2'}}},
    yAxis:{type:'value',name:k.unit,splitLine:{lineStyle:{color:GRID}},axisLabel:{color:'#71828b'}},
  };
  if(k.chart==='bars')return {...common,series:[{type:'bar',data:values.map(v=>({value:v,itemStyle:{color:v>=0?AMBER:GREEN}})),barMaxWidth:18,markLine:{silent:true,data:[{yAxis:0}]}}]};
  if(k.chart==='stackarea')return {...common,legend:{show:false},series:[
    {name:'Utilized capacity',type:'line',stack:'capacity',symbol:'none',areaStyle:{opacity:.8},lineStyle:{width:0},color:BLUE,data:values},
    {name:'Unutilized capacity',type:'line',stack:'capacity',symbol:'none',areaStyle:{opacity:.8},lineStyle:{width:0},color:'#dae4e0',data:values.map(v=>Math.max(0,100-v))}],yAxis:{...common.yAxis,max:100}};
  if(k.chart==='heatmap'){
    const original=years.slice(from,to+1), decadeStarts=[...new Set(original.map(y=>Math.floor(y/10)*10))];
    return {backgroundColor:'transparent',tooltip:{position:'top',formatter:(p:{data:number[]})=>`${p.data[3]}: ${fmt(p.data[2],1)}%`},
      grid:{top:25,right:15,bottom:30,left:85},xAxis:{type:'category',data:Array.from({length:10},(_,i)=>`+${i}`),splitArea:{show:true}},
      yAxis:{type:'category',data:decadeStarts.map(String),splitArea:{show:true}},
      visualMap:{min:Math.min(...values),max:Math.max(...values),orient:'horizontal',left:'center',bottom:0,inRange:{color:['#e7f4f0','#9ad8c7',GREEN]},show:false},
      series:[{type:'heatmap',label:{show:true,formatter:(p:{data:number[]})=>fmt(p.data[2],0)},data:original.map((y,i)=>[y%10,decadeStarts.indexOf(Math.floor(y/10)*10),values[i],y]),emphasis:{itemStyle:{shadowBlur:10,shadowColor:'#555'}}}]};
  }
  if(k.chart==='connected'){
    const dots=years.slice(from,to+1).map((y,i)=>[ex.intensity_path.gdp_bn_usd[from+i],ex.intensity_path.demand_twh[from+i],y]);
    return {backgroundColor:'transparent',tooltip:{trigger:'item',formatter:(p:{data:number[]})=>`${p.data[2]}<br/>GDP: ${fmt(p.data[0],2)} bn USD<br/>Demand: ${fmt(p.data[1],2)} TWh`},
      grid:{top:30,left:66,right:25,bottom:55},xAxis:{type:'value',name:'GDP (bn USD)',splitLine:{lineStyle:{color:GRID}}},
      yAxis:{type:'value',name:'Demand (TWh)',splitLine:{lineStyle:{color:GRID}}},
      series:[{type:'line',data:dots.map(p=>p.slice(0,2)),smooth:false,symbol:'circle',symbolSize:8,lineStyle:{color:BLUE,width:2},itemStyle:{color:GREEN},markPoint:{data:[]}}]};
  }
  if(k.chart==='rank'){
    const peers=[...ex.peers].sort((a,b)=>a.value-b.value);
    return {backgroundColor:'transparent',grid:{top:10,right:70,bottom:30,left:100},tooltip:{trigger:'axis',axisPointer:{type:'shadow'}},
      xAxis:{type:'value',name:'g CO₂/kWh',splitLine:{lineStyle:{color:GRID}}},
      yAxis:{type:'category',inverse:true,data:peers.map(p=>p.name),axisLabel:{color:DARK,fontWeight:600}},
      series:[{type:'bar',barMaxWidth:15,data:peers.map(p=>({value:p.value,itemStyle:{color:p.name.toLowerCase()==='tunisia'?AMBER:'#b8d5cd'}})),label:{show:true,position:'right',formatter:(p:{value:number})=>fmt(p.value,0)}}]};
  }
  if(k.chart==='stackcols'){
    const sources=Object.keys(ex.renewable_sources);
    return {...common,legend:{show:false},series:sources.map((source,i)=>({name:source,type:'bar',stack:'renewables',barMaxWidth:18,
      itemStyle:{color:[GREEN,BLUE,AMBER,'#aac2b1'][i%4]},data:ex.renewable_sources[source].slice(from,to+1)}))};
  }
  return {...common,series:[{type:'line',color:GREEN,data:values}]};
}

function KPIChart({k,years,extras,from,to}:{k:KPI;years:number[];extras:Extras;from:number;to:number}){
  const option=useMemo(()=>chartOption(k,years,extras,from,to),[k,years,extras,from,to]);
  // Keep color meanings above the plot instead of inside the x-axis/zoom area.
  // Source order and colors exactly match the stacked series in chartOption().
  const legend = k.chart === 'stackarea'
    ? [{label:'Utilized capacity',color:BLUE},{label:'Unutilized capacity',color:'#dae4e0'}]
    : k.chart === 'stackcols'
      ? Object.keys(extras.renewable_sources).map((label,i)=>({label,color:[GREEN,BLUE,AMBER,'#aac2b1'][i%4]}))
      : [];
  return <div className="md-chart-wrap">
    {legend.length>0&&<div className="md-chart-legend" aria-label={`${k.name} chart legend`}>
      {legend.map(item=><span className="md-chart-legend-item" key={item.label}>
        <span className="md-chart-legend-swatch" style={{backgroundColor:item.color}} aria-hidden="true"/>
        <span>{item.label}</span>
      </span>)}
    </div>}
    <ReactECharts option={option} notMerge style={{height:k.chart==='rank'?'345px':'275px',width:'100%'}} opts={{renderer:'svg'}} />
  </div>;
}

function downloadCSV(data:Response,from:number,to:number){
  const cols=['year',...data.kpis.map(k=>k.id)];
  const lines=[cols.join(','),...data.years.slice(from,to+1).map((y,i)=>[y,...data.kpis.map(k=>k.values[i+from]??'')].join(','))];
  const url=URL.createObjectURL(new Blob([lines.join('\n')],{type:'text/csv;charset=utf-8'}));
  const a=document.createElement('a');a.href=url;a.download='teip_main_dashboard_kpis.csv';a.click();URL.revokeObjectURL(url);
}

export default function MainDashboardPage(){
  const [data,setData]=useState<Response|null>(null);
  const [error,setError]=useState('');
  const [loading,setLoading]=useState(true);
  const [refreshing,setRefreshing]=useState(false);
  const [fromYear,setFromYear]=useState<number|null>(null);
  const [toYear,setToYear]=useState<number|null>(null);
  const [expanded,setExpanded]=useState<string|null>(null);

  async function load(){try{setError('');setLoading(true);const x=await request<Response>('/data');setData(x);setFromYear(v=>v??x.years[0]);setToYear(v=>v??x.years[x.years.length-1]);}catch(e){setError(String(e instanceof Error?e.message:e));}finally{setLoading(false)}}
  useEffect(()=>{void load()},[]);
  async function refresh(){try{setRefreshing(true);setError('');await request('/refresh','POST');await load()}catch(e){setError(String(e instanceof Error?e.message:e))}finally{setRefreshing(false)}}
  const from=Math.max(0,data?.years.findIndex(y=>y>=(fromYear??0))??0);
  const to=Math.max(from,data?.years.reduce((idx,y,i)=>y<=(toYear??9999)?i:idx,-1)??0);
  const visibleCount=data?.years.slice(from,to+1).length??0;

  return <section className="md-page">
    <div className="md-toolbar">
      <div><div className="md-eyebrow">TEIP · Tunisia Energy Intelligence</div><h1>Energy Dashboard</h1><p>Electricity system performance · 6 indicators · annual CSV statistics</p></div>
      <div className="md-actions">
        <button className="md-btn md-btn-light" onClick={()=>data&&downloadCSV(data,from,to)} disabled={!data}><ArrowDownToLine size={16}/> Export data</button>
        <button className="md-btn md-btn-primary" onClick={()=>void refresh()} disabled={refreshing}><RefreshCw size={16} className={refreshing?'md-spin':''}/>{refreshing?'Refreshing…':'Refresh data'}</button>
      </div>
    </div>
    {error&&<div className="md-error" role="alert">{error}<p>Check <code>data/main_dashboard/raw</code> and <code>data/main_dashboard/external</code>, then run <code>py -m models.main_dashboard.pipeline run</code>.</p></div>}
    {loading&&!data&&<div className="md-empty"><Activity size={22}/> Building and loading the real dashboard…</div>}
    {data&&<>
      <div className="md-provenance"><ShieldCheck size={16}/> Real CSV data · {data.years[0]}–{data.years[data.years.length-1]} · Run {data.provenance.run_id??'unknown'} · Version {data.provenance.dataset_version??'unknown'}
      {data.provenance.inputs_changed&&<span className="md-changed">Source CSVs changed — click Refresh data</span>}</div>
      <div className="md-filters"><SlidersHorizontal size={16}/><label htmlFor="md-from">From</label><select id="md-from" value={fromYear??data.years[0]} onChange={e=>setFromYear(+e.target.value)}>{data.years.filter(y=>y<=(toYear??Infinity)).map(y=><option value={y} key={y}>{y}</option>)}</select>
      <label htmlFor="md-to">To</label><select id="md-to" value={toYear??data.years[data.years.length-1]} onChange={e=>setToYear(+e.target.value)}>{data.years.filter(y=>y>=(fromYear??-Infinity)).map(y=><option value={y} key={y}>{y}</option>)}</select><span>{visibleCount} years shown</span></div>
      <div className="md-kpi-grid">{data.kpis.map((k,i)=>{
        const latest=k.values[to];const initial=k.values[from];const change=initial&&latest!=null?(k.unit==='%'?latest-initial:(latest/initial-1)*100):null;
        const helpful=change!=null&&Math.abs(change)>.001&&((change>0)===(k.better==='up'));
        return <article className="md-kpi-card" key={k.id}>
          <div className="md-kpi-top"><span className="md-index">{String(i+1).padStart(2,'0')}</span><span className="md-kpi-title">{k.name}</span><span className="md-kind">{k.chart==='connected'?'GDP pathway':k.chart==='rank'?'Peer ranking':k.chart==='stackcols'?'Energy mix':k.chart==='stackarea'?'Utilization':k.chart==='heatmap'?'Year heatmap':'Annual bars'}</span></div>
          <p className="md-question">{k.question}</p>
          <div className="md-value-row"><div><strong>{fmt(latest,k.decimals)}</strong><span>{k.unit} · {data.years[to]}</span></div><div className={'md-change '+(change==null?'':helpful?'md-positive':'md-negative')}><ArrowUpRight size={14}/> {change==null?'—':`${change>=0?'+':''}${fmt(change,1)}${k.unit==='%'?' pts':'%'}`} <small>vs {data.years[from]}</small></div></div>
          <KPIChart k={k} years={data.years} extras={data.extras} from={from} to={to}/>
          <p className="md-reading">{k.reading}</p>
          <button className="md-detail-button" onClick={()=>setExpanded(v=>v===k.id?null:k.id)}>{expanded===k.id?'Hide details':'Methodology & interpretation'} <Database size={14}/></button>
          {expanded===k.id&&<div className="md-details"><strong>Formula</strong><p>{k.formula}</p><strong>Why it matters</strong><p>{k.why}</p><strong>Source period</strong><p>{k.first_year}–{k.last_year}; displayed range {data.years[from]}–{data.years[to]}</p></div>}
        </article>;
      })}</div>
      <details className="md-data-table"><summary>Explore the full annual KPI table</summary><div className="md-table-scroll"><table><thead><tr><th>Year</th>{data.kpis.map(k=><th key={k.id}>{k.name}</th>)}</tr></thead><tbody>{data.years.slice(from,to+1).map((y,i)=><tr key={y}><th>{y}</th>{data.kpis.map(k=><td key={k.id}>{fmt(k.values[i+from],k.decimals)}</td>)}</tr>)}</tbody></table></div></details>
      <div className="md-footer">Source processing: your team's six-KPI dashboard model. Sources expected in TEIP: Ember, World Bank, STEG annual reports. This page reads only processed CSV results.</div>
    </>}
  </section>
}
