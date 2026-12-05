import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import type { ReactNode } from 'react';
import ReactECharts from 'echarts-for-react';
import { ArrowLeftRight, ArrowRight, ChevronDown, CircleCheck, CircleDashed, Database, Download, FileText, Flame, Gauge, Layers,
  Minus, RefreshCw, Search, ShieldCheck, Sun, TrendingDown, TrendingUp } from 'lucide-react';
import { api, post } from '../lib/api';
import { PageHeading, Panel } from '../components/UI';
import { changeParts, fileName, otherVerifiedLevers, rankLabel } from '../lib/m3References';
import { clusterSentence, forecastSentence, isRetained, profileSentence, referencesSentence, robustnessSentence, shockAcrossCounts,
  shockSentence, similarityGroups, similaritySentence, stabilityByYear, translateGroupDescription } from '../lib/m3Insights';
import { THEMES, formatNumber, formatValue, indicatorLabel, indicatorTheme, indicatorsByTheme, provenanceDetails, provenanceLine,
  ROLE_LABELS, translateHighlight, unitDecimals, unitName } from '../lib/m3Display';
import '../m3-benchmark.css';

type Row = Record<string, string | null>;
type DS = { name: string; available: boolean; items: Row[]; total: number; columns: string[]; source: string;
  truncated: boolean; metadata: Record<string, string>; demo: false; modified_utc?: string | null };
type Run = { run_id: string; status: string; reason?: string; created_utc?: string; finished_utc?: string;
  current_step?: string; input_fingerprint?: string; error?: string; warning?: string };
type Overview = { input_available: boolean; input_changed_since_run: boolean; bootstrap_ready: boolean;
  latest_run: Run | null; reference_data_available: boolean; summary: {
    countries: number; indicators: number; window: string | null; groups: string[] } };
type Section = 'clusters' | 'profiles' | 'similarity' | 'shocks' | 'forecast' | 'references';
type DynamicView = 'shocks' | 'seasonality' | 'elasticity';
type PairMode = 'structural' | 'trajectory';

const keys = ['clusters','ranking','pca_loadings','indicators','profiles','data_quality','group_profiles',
  'shocks','shocks_stability','seasonality','seasonality_summary','elasticity','elasticity_summary',
  'forecast_errors','references','reference_evidence'] as const;
const ISO_NAMES: Record<string,string> = {
  TUN:'Tunisia',DZA:'Algeria',EGY:'Egypt',LBY:'Libya',MAR:'Morocco',JOR:'Jordan',
  TUR:'Turkiye',AZE:'Azerbaijan',MDA:'Moldova',ITA:'Italy',ESP:'Spain',
  THA:'Thailand',MEX:'Mexico',FRA:'France',
};
const COLORS = ['#00886d','#3678bb','#f6a546','#8d62d1','#e06174','#58a4a5','#9c794a'];
const tabList: { key: Section; title: string; subtitle: string }[] = [
  { key:'clusters',title:'Country Clusters & PCA',subtitle:'14-country clustering' },
  { key:'profiles',title:'Country Profiles',subtitle:'38 indicators' },
  { key:'similarity',title:'Country Similarity',subtitle:'Structure and trajectory' },
  { key:'shocks',title:'Dynamic Benchmark',subtitle:'Shocks and seasonality' },
  { key:'forecast',title:'Forecast Error Analysis',subtitle:'Historical model accuracy' },
  { key:'references',title:'Reference Countries',subtitle:'Documented peer examples' },
];
const rget = (r: Row, ...names: string[]): string => {
  for (const name of names) { const x = r[name]; if (x !== undefined && x !== null && x.trim() !== '') return x; }
  return '';
};
const number = (x: string | null | undefined) => {
  if (x === undefined || x === null || x === '') return NaN;
  const result = Number(String(x).replace(',','.'));
  return Number.isFinite(result) ? result : NaN;
};
const pretty = (x: number, digits=2) => Number.isFinite(x) ? x.toLocaleString('en-US',{maximumFractionDigits:digits}) : '—';
const countryOf = (r:Row) => rget(r,'country','pays');
const countryName = (iso: string, _row?: Row) => ISO_NAMES[iso] || iso;

const englishChoice = (v:string) => ({annuel:'Annual',mensuel:'Monthly',annual:'Annual',monthly:'Monthly',
  all_years:'All years',toutes_annees:'All years',toutes_periodes:'All periods',all_periods:'All periods',
  excl_2020_2022:'Excluding 2020 and 2022',hors_2020_2022:'Excluding 2020 and 2022'} as Record<string,string>)[v] || v.replaceAll('_',' ');
const METHOD_LABELS: Record<string,string> = {
  naif:'Naive',naif_derive:'Naive with drift',lissage_exponentiel:'Exponential smoothing',
  arima_110_derive:'ARIMA(1,1,0) with drift',regression_pib_population:'GDP/population regression (ex post)',
  naif_saisonnier:'Seasonal naive',regression_tendance_mois:'Trend + month regression',
  naive:'Naive',naive_drift:'Naive with drift',exponential_smoothing:'Exponential smoothing',
  arima_110_drift:'ARIMA(1,1,0) with drift',seasonal_naive:'Seasonal naive',trend_month_regression:'Trend + month regression'};
const methodLabel = (v:string) => METHOD_LABELS[v] || v.replaceAll('_',' ');
const CLASS_LABELS: Record<string,string> = {global:'Global',national:'National (Tunisia alone)',
  partiel:'Partial',partial:'Partial',tunisia_stable:'Within trend'};
const classLabel = (v:string) => CLASS_LABELS[v] || v;
const SHOCK_METHODS: Record<string,string> = {pre_choc_8ans:'8 years before the shock',toutes_annees_hors_chocs:'All earlier years, excluding shock years'};
// Neutral pair for 'below / above trend' (no red or green: a fall or a rise is not good or bad in itself).
const DIR_COLORS: Record<string,string> = {baisse:'#5f86b0',hausse:'#d9a441',stable:'#c5d0d5'};
const DIR_WORDS: Record<string,string> = {baisse:'below trend',hausse:'above trend',stable:'within trend'};
const CLASS_COLORS: Record<string,string> = {global:'#3678bb',national:'#e5a146',partiel:'#8d62d1',partial:'#8d62d1',tunisia_stable:'#62b99f'};
type Fmt = ((v:string,row?:Row)=>string) & { raw?: boolean };
type Col = { key:string; title:string; format?:Fmt; exportFormat?:(v:string)=>string };  // exportFormat: label used in the CSV instead of the cell text
// Number with a fixed number of decimals (consistent columns); exported raw, not rounded.
const fx = (digits:number):Fmt => Object.assign((v:string)=>{const n=number(v);return Number.isFinite(n)?n.toLocaleString('en-US',{minimumFractionDigits:digits,maximumFractionDigits:digits}):v},{raw:true});
// Number rounded for the unit of its row (shares 1 decimal, kWh per person 0, ratios 2…); exported raw.
const byUnit = (getUnit:(row?:Row)=>string|null|undefined, minDecimals=0):Fmt => Object.assign((v:string,row?:Row)=>{const n=number(v);
  return Number.isFinite(n)?formatNumber(n,Math.max(unitDecimals(getUnit(row)),minDecimals)):v},{raw:true});
const pct0:Fmt = Object.assign((v:string)=>`${pretty(number(v)*100,0)} %`,{raw:true});
const yesNo = (v:string) => ['True','true'].includes(v)?'Yes':['False','false'].includes(v)?'No':v;
const qualityLabel = (v:string) => ({observed:'Observed',provisional:'Provisional'} as Record<string,string>)[v] || v;
const countryCell = (v:string) => countryName(v);
const sourceLabel = (v:string) => ({fournie:'Published indicator',published_indicator:'Published indicator'} as Record<string,string>)[v] || v;
const MONTHS = ['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'];
const monthLabel = (v:string) => MONTHS[number(v)-1] || v;
const distinct = (items: string[]) => Array.from(new Set(items.filter(Boolean)));
const vals = (d: Record<string,DS|undefined>, key: string):Row[] => d[key]?.items ?? [];
const chartCommon = {
  backgroundColor: 'transparent',
  animationDuration: 450,
  grid: { left: 54, right: 26, top: 44, bottom: 61, containLabel: false },
  toolbox: { right: 8, top: 5, itemSize: 15,
    feature: { dataZoom: { yAxisIndex:'none' }, restore: {}, saveAsImage: { title: 'Save chart image',pixelRatio: 2 } } },
  textStyle: { fontFamily:'DM Sans,Arial,sans-serif', color:'#294858' },
};
const axisStyle = { axisLabel:{color:'#6c828d',fontSize:11}, axisLine:{lineStyle:{color:'#d3e2e4'}},
  splitLine:{lineStyle:{color:'#edf3f5'}} };

function Chart({ option, height=390, onClick }: { option: Record<string, unknown>; height?: number;
  onClick?: (e: { name?: string; data?: { country?: string } }) => void }) {
  return <ReactECharts notMerge lazyUpdate option={{...chartCommon,...option}} style={{height,width:'100%'}}
    onEvents={onClick?{click:onClick}:undefined} />;
}
function Empty({ name }: { name:string }) {
  return <div className="m3-empty"><Database size={26}/><strong>{name} unavailable</strong>
    <span>The corresponding M3 results file is not available. Check the model run status.</span></div>;
}
function FilterButton({ selected, children, onClick }: {selected:boolean;children:ReactNode;onClick:()=>void}) {
  return <button type="button" className={`m3-chip ${selected?'m3-chip-on':''}`} onClick={onClick}>{children}</button>;
}
function DownloadButton({ filename, rows, columns: shown }: { filename:string;rows:Row[];columns?:Col[] }) {
  const exportCsv = () => {
    if (!rows.length) return;
    // With `shown`, the file has the English column titles of the table and readable labels (numbers stay raw).
    const columns = shown ? shown.map(c=>c.key) : distinct(rows.flatMap(row=>Object.keys(row)));
    const header = shown ? shown.map(c=>c.title) : columns;
    const cell = (row:Row,col:string) => { const raw=row[col]??''; const c=shown?.find(x=>x.key===col);
      if (c?.exportFormat && raw!=='') return c.exportFormat(String(raw));
      return c?.format && !c.format.raw && raw!=='' ? c.format(String(raw),row) : raw; };
    const quote = (x:unknown) => `"${String(x??'').replaceAll('"','""')}"`;
    const csv = [header.map(quote).join(','), ...rows.map(row=>columns.map(col=>quote(cell(row,col))).join(','))].join('\r\n');
    const url = URL.createObjectURL(new Blob(['\ufeff'+csv],{type:'text/csv;charset=utf-8'}));
    const a = document.createElement('a');a.href=url;a.download=filename;a.click();URL.revokeObjectURL(url);
  };
  return <button type="button" className="m3-action m3-action-quiet" onClick={exportCsv} disabled={!rows.length}>
    <Download size={15}/> Export CSV ({rows.length})</button>;
}
function DataGrid({ rows, columns, label }: {rows:Row[];columns:Col[];label:string}) {
  const [sortKey,setSortKey]=useState('');
  const [descending,setDescending]=useState(false);
  const [search,setSearch]=useState('');
  const data = useMemo(()=> {
    const match = rows.filter(r => !search || columns.some(c=>String(r[c.key]??'').toLowerCase().includes(search.toLowerCase())));
    if (!sortKey) return match;
    return match.slice().sort((a,b)=> {
      const na=number(a[sortKey]),nb=number(b[sortKey]);
      const cmp=Number.isFinite(na)&&Number.isFinite(nb)?na-nb:String(a[sortKey]??'').localeCompare(String(b[sortKey]??''));
      return descending?-cmp:cmp;
    });
  },[rows,columns,sortKey,descending,search]);
  return <div className="m3-grid-card">
    <div className="m3-grid-toolbar"><label className="m3-search"><Search size={15}/>
      <input aria-label={`Search ${label}`} value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search this table"/></label>
      <DownloadButton filename={`${label}.csv`} rows={data} columns={columns}/></div>
    <div className="m3-table-scroll"><table className="m3-table"><thead><tr>{columns.map(c=><th key={c.key}>
      <button onClick={()=>{setDescending(sortKey===c.key?!descending:false);setSortKey(c.key)}}>
        {c.title}{sortKey===c.key?' ↕':''}</button></th>)}</tr></thead><tbody>
      {data.slice(0,150).map((r,i)=><tr key={i}>{columns.map(c=><td key={c.key} title={r[c.key]??''}>{r[c.key]!=null&&r[c.key]!==''?(c.format?c.format(String(r[c.key]),r):r[c.key]):'—'}</td>)}</tr>)}
      </tbody></table></div>
    <p className="m3-footnote">{Math.min(data.length,150)} of {data.length} filtered rows · Click a column heading to sort.</p>
  </div>;
}
function Provenance({ data }: {data?:DS}) {
  if (!data?.available) return null;
  return <div className="m3-provenance">
    <span className="m3-provenance-main" title={provenanceDetails(data.metadata,fileName(data.source))}>{provenanceLine(data.metadata,data.modified_utc??undefined)}</span>
    {data.truncated&&<strong>Results truncated: narrow your filters</strong>}
  </div>;
}

// --- Reference Countries tab -------------------------------------------------
// English columns (*_en) are shown first; the French source column is the fallback when one is missing.
type RefPoint = { indicator: string|null; unit: string|null; start_year: number|null; end_year: number|null;
  start_value: number|null; end_value: number|null };
type RefValues = { available: boolean; items: (RefPoint & { reference_id: string; country: string })[]; tunisia: RefPoint[] };

const indicatorCols = (window:string): Col[] => [{key:'country',title:'Country',format:countryCell},
  {key:'indicator',title:'Indicator',format:indicatorLabel},{key:'mean_window',title:`${window} average`,format:byUnit(r=>r?.unit)},
  {key:'unit',title:'Unit',format:unitName},{key:'rank_high_to_low',title:'Rank (1 = highest)'},
  {key:'trend_per_year',title:'Trend / year',format:byUnit(r=>r?.unit,1)},{key:'diff_vs_tun',title:'Difference vs Tunisia',format:byUnit(r=>r?.unit)},
  {key:'coverage',title:'Coverage',format:fx(2)}];
const SIMILARITY_COLS: Col[] = [{key:'country',title:'Country',format:countryCell},{key:'measure',title:'Measure',format:v=>measureLabel(v)},
  {key:'rank',title:'Rank'},{key:'distance',title:'Distance',format:fx(3)},{key:'correlation',title:'Correlation',format:fx(3)},
  {key:'top5_share_tests',title:'Top-5 stability (tests)'},{key:'in_top5',title:'In top 5',format:yesNo}];
const FORECAST_COLS: Col[] = [{key:'methode',title:'Method',format:methodLabel},{key:'granularite',title:'Granularity',format:englishChoice},
  {key:'horizon',title:'Horizon'},{key:'perimetre',title:'Scope',format:englishChoice},
  {key:'MASE',title:'MASE',format:fx(2)},{key:'MAPE_pct',title:'MAPE (%)',format:fx(1)},
  {key:'mase_vs_reference',title:'Relative to naive',format:fx(2)},
  {key:'best_true_forecast',title:'Best true forecast',format:v=>v==='True'?'Best':'—',exportFormat:yesNo},{key:'n_plis',title:'Folds'}];
const statusLabel = (s: string) => s==='VERIFIED'?'Verified':s==='REJECTED'?'Rejected':s==='CANDIDATE'?'Not yet decided':s||'—';
const statusClass = (s: string) => s==='VERIFIED'?'m3-ref-ok':s==='REJECTED'?'m3-ref-bad':'m3-ref-wait';
const measureLabel = (m: string) => m==='trajectory'?'Trajectory similarity':m==='structural'?'Structural similarity':englishChoice(m);
// Number of countries ranked against Tunisia for a measure, computed from the similarity ranking data.
const countCompared = (ranking: Row[], measure: string) =>
  distinct(ranking.filter(x=>rget(x,'measure')===measure).map(countryOf)).length;
const splitIds = (x: string) => x.split(';').map(s=>s.trim()).filter(Boolean);

// direction: which way is "good" for the lever. null = no judgement (grey).
const REF_LEVERS: { key:string; label:string; question:string; direction:'up'|'down'|null; context?:boolean; Icon:typeof Sun }[] = [
  { key:'renewables_acceleration', label:'Renewables acceleration', direction:'up', Icon:Sun,
    question:'Which countries scaled up renewable electricity, and how fast?' },
  { key:'gas_dependence', label:'Gas dependence', direction:'down', Icon:Flame,
    question:'Which countries reduced their reliance on gas for electricity?' },
  { key:'efficiency', label:'Energy efficiency', direction:'down', Icon:Gauge,
    question:'Which countries cut the electricity used per unit of GDP?' },
  { key:'interconnection_imports', label:'Interconnection and imports', direction:null, Icon:ArrowLeftRight,
    question:'How do peer countries use interconnection and electricity imports?' },
  { key:'integration_flexibility', label:'Integration and flexibility', direction:null, context:true, Icon:Layers,
    question:'Which countries integrate large shares of variable renewables?' },
];
const UNIT_LABELS: Record<string,string> = { percent_of_generation:'% of generation', percent_of_demand:'% of demand',
  kWh_per_constant_usd:'kWh per constant USD', percent_of_primary_energy:'% of primary energy', percent_of_GDP:'% of GDP',
  percent_of_output:'% of output', percent_of_population:'% of population', percent_per_year:'% per year',
  percentage_points:'percentage points', kWh_per_person:'kWh per person', constant_USD:'constant USD',
  gCO2_per_kWh:'gCO₂ per kWh', tCO2e_per_person:'tCO₂e per person', MtCO2e:'MtCO₂e' };
// `context: true` = the headline indicator does not measure the lever itself (e.g. flexibility), so it is
// shown in grey as background context with no good/bad judgement.
const INDICATOR_LABELS: Record<string,string> = { renewables_share_electricity:'renewables share',
  gas_share_electricity:'gas share', electricity_intensity_of_gdp:'electricity intensity of GDP',
  net_electricity_imports_share_demand:'net imports share' };
const ISO_TINTS = ['#00765e','#2d6ca8','#a85f0e','#7b4fc0','#c24458','#3f8788','#85642f'];
const isoTint = (iso: string) => ISO_TINTS[Array.from(iso).reduce((a,c)=>a+c.charCodeAt(0),0) % ISO_TINTS.length];

const fixed = (x: number, digits: number) => x.toLocaleString('en-US',{minimumFractionDigits:digits,maximumFractionDigits:digits});
const unitLabel = (u: string|null) => u ? (UNIT_LABELS[u] || u.replaceAll('_',' ')) : '';
const valueDigits = (u: string|null) => (u||'').startsWith('kWh') ? 2 : 1;
const hasValues = (p?: RefPoint|null): p is RefPoint & {start_value:number;end_value:number} =>
  !!p && p.start_value!==null && p.end_value!==null && Number.isFinite(p.start_value) && Number.isFinite(p.end_value);
type Tone = 'good'|'bad'|'neutral';
// Relative change in %, and whether it goes the right way for the lever (grey where direction is not a judgement).
function change(p: RefPoint & {start_value:number;end_value:number}, direction: 'up'|'down'|null) {
  const delta = p.end_value - p.start_value;
  const pct = p.start_value!==0 ? delta/Math.abs(p.start_value)*100 : NaN;
  const tone: Tone = direction===null || delta===0 ? 'neutral' : ((direction==='up')===(delta>0) ? 'good' : 'bad');
  const points = (p.unit||'').startsWith('percent') ? delta : NaN;
  return { delta, pct, tone, points };
}
function Trend({ delta }: { delta:number }) {
  const Icon = delta>0 ? TrendingUp : delta<0 ? TrendingDown : Minus;
  return <Icon size={15} aria-hidden="true"/>;
}
// Shares: percentage points first and large, relative % small (hidden when the start value is below 2).
// Other units (e.g. kWh per USD): the relative % is the main figure.
function ChangeLine({ p, direction }: { p:RefPoint & {start_value:number;end_value:number}; direction:'up'|'down'|null }) {
  const c = change(p, direction), parts = changeParts(p.start_value, p.end_value, p.unit);
  const sign = c.delta>0 ? '+' : c.delta<0 ? '−' : '';
  const pctText = Number.isFinite(parts.pct) ? `${sign}${Math.abs(parts.pct)>=100?fixed(Math.abs(parts.pct),0):fixed(Math.abs(parts.pct),1)}%` : '—';
  const pointsFirst = Number.isFinite(parts.points);
  return <span className={`m3-ref-change m3-ref-tone-${c.tone}`}><Trend delta={c.delta}/>
    {pointsFirst?`${sign}${fixed(Math.abs(parts.points),1)} pts`:pctText}
    {pointsFirst&&parts.showPct&&<small>({pctText})</small>}</span>;
}
function Figure({ p, direction, bad, context }: { p:RefPoint & {start_value:number;end_value:number}; direction:'up'|'down'|null; bad?:boolean; context?:boolean }) {
  const d = valueDigits(p.unit), tone = context ? 'neutral' : change(p,direction).tone;
  return <div className={`m3-ref-figure ${context?'m3-ref-context':''}`}>
    {context&&<small className="m3-ref-context-label">Context: {p.indicator?(INDICATOR_LABELS[p.indicator]||indicatorLabel(p.indicator).toLowerCase()):'indicator'}</small>}
    <div className="m3-ref-figure-row">
      <span className="m3-ref-num">{fixed(p.start_value,d)}</span><ArrowRight size={18} aria-hidden="true"/>
      <span className={`m3-ref-num ${bad&&!context?'m3-ref-tone-bad':`m3-ref-tone-${tone}`}`}>{fixed(p.end_value,d)}</span>
      <ChangeLine p={p} direction={direction}/></div>
    <small>{unitLabel(p.unit)} · {p.start_year} → {p.end_year}</small>
  </div>;
}

// Text limited to three visible lines, with a "Show more" button only when it is actually cut.
function ClampText({ children }: { children:string }) {
  const ref = useRef<HTMLParagraphElement>(null);
  const [open,setOpen] = useState(false);
  const [clamped,setClamped] = useState(false);
  useLayoutEffect(()=> {
    const el = ref.current; if (!el) return;
    const measure = () => { if (!open) setClamped(el.scrollHeight > el.clientHeight + 1); };
    measure();
    const observer = new ResizeObserver(measure); observer.observe(el);
    return ()=>observer.disconnect();
  },[children,open]);
  return <>
    <p ref={ref} className={open?'':'m3-ref-clamp'}>{children}</p>
    {(clamped||open)&&<button type="button" className="m3-ref-link" onClick={()=>setOpen(o=>!o)}>{open?'Show less':'Show more'}</button>}
  </>;
}
// "Verified: … Not verified: …" -> two lines. Text is split at the marker, never rewritten.
function splitVerified(text: string): [string,string] {
  for (const marker of ['Not verified:','Non vérifié :']) {
    const i = text.indexOf(marker);
    if (i>0) return [text.slice(0,i).trim(), text.slice(i).trim()];
  }
  return [text,''];
}

// run_status is a single value for the whole file (never the per-row `status` column).
function ExecutionBadge({ status }: { status: string }) {
  const partial = status==='PARTIAL';
  const label = partial ? 'Partial execution' : status==='SUCCEEDED' ? 'Execution succeeded' : `Execution: ${status}`;
  return <strong className={`m3-ref-badge ${status==='SUCCEEDED'?'m3-ref-ok':'m3-ref-wait'}`}
    title={partial?'Pagination of some documents is still to be confirmed.':undefined}>{label}</strong>;
}

function EvidenceSource({ ev }: { ev: Row }) {
  const pdf = rget(ev,'pdf_page'), printed = rget(ev,'printed_page_en','printed_page');
  const original = rget(ev,'passage'), english = rget(ev,'passage_en');
  const language = rget(ev,'passage_language');
  const isSummary = rget(ev,'passage_type')==='summary'; // a summary is not a verbatim quote: no quote styling
  // The original passage is always shown; the English translation only when the source is not already English.
  const showTranslation = !!english && (language ? language!=='en' : english!==original);
  const numeric = /^[\w.]{1,5}$/.test(printed);
  const pages = [pdf&&`PDF p.${pdf}`, printed&&(numeric?`printed p.${printed}`:printed)].filter(Boolean).join(' · ')||'location not stated';
  return <details className="m3-ref-source">
    <summary><FileText size={15} aria-hidden="true"/>
      <span className="m3-ref-doc-title" title={rget(ev,'document')}>{rget(ev,'document')}</span>
      <span className="m3-ref-doc-pages">{pages}</span></summary>
    <div className="m3-ref-source-body">
      <p className="m3-ref-doc-full"><b>Document:</b> {rget(ev,'document')} <em>({pages})</em></p>
      {original&&(isSummary
        ?<div className="m3-ref-summary"><small>Summary of the source (not a direct quote)</small><p lang={language||undefined}>{original}</p></div>
        :<blockquote lang={language||undefined}>{original}</blockquote>)}
      {showTranslation&&<><small className="m3-ref-translation-label">English translation</small>
        {isSummary?<div className="m3-ref-summary"><p>{english}</p></div>:<blockquote className="m3-ref-translation">{english}</blockquote>}</>}
      {rget(ev,'supports_en','supports')&&<p><b>Supports:</b> {rget(ev,'supports_en','supports')}</p>}
      {rget(ev,'limit_en','limit')&&<p><b>Source limit:</b> {rget(ev,'limit_en','limit')}</p>}
    </div>
  </details>;
}

function ReferencesTab({ refs, evidence, ranking }: { refs?: DS; evidence?: DS; ranking?: DS }) {
  const [lever,setLever] = useState(REF_LEVERS[0].key);
  const [values,setValues] = useState<RefValues|null>(null);
  useEffect(()=> {
    let mounted = true;
    api<RefValues>('/m3/reference-values').then(v=>{if(mounted)setValues(v)}).catch(()=>{if(mounted)setValues(null)});
    return ()=>{mounted=false};
  },[]);
  const rows = refs?.items ?? [];
  if (!refs?.available || !rows.length) return <Empty name="Reference countries"/>;
  const byEvidence = new Map((evidence?.items ?? []).map(e=>[rget(e,'evidence_id'),e]));
  const verified = rows.filter(r=>rget(r,'status')==='VERIFIED').length;
  const rejected = rows.filter(r=>rget(r,'status')==='REJECTED').length;
  const countries = distinct(rows.map(r=>rget(r,'country'))).length;
  const one = (c: string) => distinct(rows.map(r=>rget(r,c))).join(' / ') || '—';
  const runStatus = one('run_status');
  const comparedCount = (measure: string) => countCompared(ranking?.items ?? [], measure);
  const current = REF_LEVERS.find(l=>l.key===lever) ?? REF_LEVERS[0];
  const cards = rows.filter(r=>rget(r,'lever')===lever)
    .sort((a,b)=>number(rget(a,'rank_in_measure'))-number(rget(b,'rank_in_measure')));
  const pointOf = (id: string) => values?.items.find(i=>i.reference_id===id);
  // Tunisia's value is shown once, in the lever header (same indicator and period as the lever's references).
  const firstPoint = cards.map(r=>pointOf(rget(r,'reference_id'))).find(hasValues);
  const tunisia = firstPoint ? values?.tunisia.find(t=>t.indicator===firstPoint.indicator &&
    t.start_year===firstPoint.start_year && t.end_year===firstPoint.end_year) : undefined;
  const tunisiaShown = hasValues(tunisia);
  return <div className="m3-ref-tab">
    <div className="m3-ref-status">
      <span>References version <strong>{one('model_version')}</strong> · dataset <strong>{one('dataset_version')}</strong></span>
      <span>Similarity run <strong>{one('source_similarity_run')}</strong></span>
      <span><ExecutionBadge status={runStatus}/></span>
    </div>
    <div className="m3-ref-counters">
      {[['Countries studied',countries],['References',rows.length],['Verified',verified],['Rejected',rejected]].map(([label,value])=>
        <div className="m3-ref-counter" key={label}><span>{label}</span><strong>{value}</strong></div>)}
    </div>
    <div className="m3-ref-levers" role="group" aria-label="Levers">
      {REF_LEVERS.map(l=>{
        const inLever = rows.filter(r=>rget(r,'lever')===l.key);
        const count = (s: string) => inLever.filter(r=>rget(r,'status')===s).length;
        const undecided = inLever.filter(r=>!['VERIFIED','REJECTED'].includes(rget(r,'status'))).length;
        return <button type="button" key={l.key} className={`m3-ref-lever ${lever===l.key?'m3-ref-lever-on':''}`} onClick={()=>setLever(l.key)}>
          <strong>{l.label}</strong><small>{count('VERIFIED')} verified · {count('REJECTED')} rejected{undecided>0&&` · ${undecided} not yet decided`}</small></button>;
      })}
    </div>
    <section className="m3-ref-head" key={`head-${lever}`}>
      <span className="m3-ref-head-icon"><current.Icon size={24} aria-hidden="true"/></span>
      <div className="m3-ref-head-text"><h2>{current.label}</h2><p>{current.question}</p></div>
      {tunisiaShown&&<div className="m3-ref-tunisia"><span>Tunisia</span><Figure p={tunisia} direction={current.direction} context={current.context}/></div>}
    </section>
    <div className="m3-warning">A plan proves a target, not an outcome. Always read the verified / not verified field.</div>
    <p className="m3-ref-legend">green = favourable change for this lever, red = unfavourable, grey = context</p>
    <div className="m3-ref-grid" key={lever}>
      {cards.length?cards.map((r,index)=>{
        const status = rget(r,'status'), isRejected = status==='REJECTED';
        const ids = splitIds(rget(r,'evidence_id'));
        const iso = rget(r,'country'), compared = comparedCount(rget(r,'distance_measure'));
        const point = pointOf(rget(r,'reference_id'));
        const scope = rget(r,'verified_scope_en','verified_scope_fr');
        const [verifiedText, notVerifiedText] = splitVerified(scope);
        const details = [
          ['Similarity', `${measureLabel(rget(r,'distance_measure'))}: rank ${rget(r,'rank_in_measure')}${compared?` of ${compared}`:''} · distance ${pretty(number(rget(r,'distance')),3)} ${rget(r,'distance_unit_en','distance_unit')}`],
          ['Evidence as written in the source file', rget(r,'data_evidence_en','data_evidence_fr')],
          ['Transfer conditions', rget(r,'transfer_conditions_en','transfer_conditions_fr')],
          ['Transfer precautions', rget(r,'limits_en','limits_fr')],
          // verification_todo is an internal team note: deliberately not shown.
        ].filter(([,text])=>text);
        const stillVerified = isRejected ? otherVerifiedLevers(rows, r) : [];
        return <article key={rget(r,'reference_id')} style={{animationDelay:`${index*45}ms`}}
          className={`m3-ref-card ${isRejected?'m3-ref-card-rejected':''}`}>
          <header>
            <span className="m3-ref-iso" style={{background:isoTint(iso)}} aria-hidden="true">{iso}</span>
            <div className="m3-ref-title"><h3>{rget(r,'country_name')||countryName(iso)}</h3>
              <div className="m3-ref-pills">
                <span className="m3-ref-pill">{rget(r,'role_en','role')}</span>
                <span className="m3-ref-pill m3-ref-pill-rank" title={`${measureLabel(rget(r,'distance_measure'))}, rank ${rget(r,'rank_in_measure')}`}>
                  {rankLabel(rget(r,'rank_in_measure'),compared,rget(r,'distance_measure'))}</span></div></div>
            <span className={`m3-ref-badge ${statusClass(status)}`}>{statusLabel(status)}</span>
          </header>
          {isRejected&&<div className="m3-ref-rejected"><strong>Not a model for this lever</strong><p>{scope}</p>
            {stillVerified.length>0&&<p className="m3-ref-remains">{rget(r,'country_name')||countryName(iso)} remains verified for:{' '}
              {stillVerified.map((key,i)=><span key={key}>{i>0&&', '}<button type="button" className="m3-ref-link" onClick={()=>setLever(key)}>
                {REF_LEVERS.find(l=>l.key===key)?.label??key.replaceAll('_',' ')}</button></span>)}</p>}</div>}
          <div className="m3-ref-field"><h4>Numerical evidence</h4>
            {hasValues(point)?<Figure p={point} direction={current.direction} bad={isRejected} context={current.context}/>
              :<p>{rget(r,'data_evidence_en','data_evidence_fr')}</p>}</div>
          <div className="m3-ref-field"><h4>Document{ids.length>1?'s':''}</h4>
            {ids.map(id=>{const ev=byEvidence.get(id);
              return ev?<EvidenceSource key={id} ev={ev}/>:<p key={id} className="m3-ref-missing">Evidence {id} not found in the evidence file.</p>;})}</div>
          {!isRejected&&<div className="m3-ref-field"><h4>Verified / not verified</h4>
            <div className="m3-ref-check"><CircleCheck size={18} className="m3-ref-check-ok" aria-hidden="true"/><div><ClampText>{verifiedText}</ClampText></div></div>
            {notVerifiedText&&<div className="m3-ref-check"><CircleDashed size={18} className="m3-ref-check-no" aria-hidden="true"/><div><ClampText>{notVerifiedText}</ClampText></div></div>}</div>}
          {details.length>0&&<details className="m3-ref-more"><summary><span>Details</span><ChevronDown size={15} aria-hidden="true"/></summary>
            <div className="m3-ref-more-body">{details.map(([label,text])=><div className="m3-ref-field" key={label}><h4>{label}</h4><p>{text}</p></div>)}</div></details>}
        </article>;
      }):<Empty name="References for this lever"/>}
    </div>
    <div className="m3-provenance">
      <span>Source: {fileName(refs.source)}</span>
      {one('run_id')!=='—'&&<span>Run: {one('run_id')}</span>}
      <span>Dataset: {one('dataset_version')}</span><span>Model: {one('model_version')}</span>
      <ExecutionBadge status={runStatus}/>
    </div>
  </div>;
}

export function M3BenchmarkPage() {
  const [overview,setOverview] = useState<Overview|null>(null);
  const [data,setData] = useState<Record<string,DS|undefined>>({});
  const [section,setSection] = useState<Section>('clusters');
  const [country,setCountry] = useState('TUN');
  const [group,setGroup] = useState('ALL');
  const [measure,setMeasure] = useState<PairMode>('structural');
  const [indicator,setIndicator] = useState('');
  const [compare,setCompare] = useState<string[]>(['TUN','MAR','EGY']);
  const [dynamicView,setDynamicView] = useState<DynamicView>('shocks');
  const [shockCountry,setShockCountry] = useState('TUN');
  const [acrossYear,setAcrossYear] = useState('2020');
  const [seasonPeriod,setSeasonPeriod] = useState('2021_2025');
  const [granularity,setGranularity] = useState('annual');
  const [horizon,setHorizon] = useState('1');
  const [scope,setScope] = useState('');
  const [forecastMetric,setForecastMetric] = useState<'MASE'|'MAPE_pct'>('MASE');
  const [loading,setLoading] = useState(true);
  const [refreshing,setRefreshing] = useState(false);
  const [error,setError] = useState('');

  const loadData = useCallback(async()=> {
    const response = await Promise.all(keys.map(async key=> {
      try {return [key,await api<DS>(`/m3/datasets/${key}?limit=15000`)] as const;}
      catch {return [key,undefined] as const;}
    }));
    setData(Object.fromEntries(response));
    setLoading(false);
  },[]);

  useEffect(()=> {
    let mounted=true;
    async function poll() {
      try {const info=await api<Overview>('/m3/overview');if(mounted)setOverview(info);}
      catch(e){if(mounted)setError(e instanceof Error?e.message:String(e));}
    }
    void poll();void loadData();
    const interval=window.setInterval(()=>{void poll()},3500);
    return ()=>{mounted=false;window.clearInterval(interval)};
  },[loadData]);
  const runState=overview?.latest_run?.status;
  const runId=overview?.latest_run?.run_id;
  useEffect(()=>{
    if (runId && runState && !['RUNNING','QUEUED'].includes(runState)) {
      void loadData();setRefreshing(false);
    }
  },[runId,runState,loadData]);

  async function refreshAll() {
    setError('');setRefreshing(true);
    try {await post('/m3/refresh',{});setOverview(await api<Overview>('/m3/overview'));}
    catch(e) {setError(e instanceof Error?e.message:String(e));setRefreshing(false)}
  }

  const clusters=vals(data,'clusters');
  const rankings=vals(data,'ranking');
  const indicators=vals(data,'indicators');
  const profiles=vals(data,'profiles');
  const countryCodes=distinct([...clusters.map(countryOf),...indicators.map(countryOf)]).sort();
  const countryOptions = countryCodes.map(c=>({code:c,label:countryName(c,clusters.find(r=>countryOf(r)===c))}));
  const selectedCluster=clusters.find(r=>countryOf(r)===country);
  const groups=distinct(clusters.map(r=>rget(r,'group'))).sort();
  const scatterRows=clusters.filter(r=>group==='ALL'||rget(r,'group')===group);
  const loadings=vals(data,'pca_loadings');
  const pcaVariance=loadings.find(r=>rget(r,'variable')==='explained_variance_ratio');
  const pc1=number(pcaVariance?.PC1);const pc2=number(pcaVariance?.PC2);
  const indicatorNames=distinct(indicators.map(r=>rget(r,'indicator'))).sort();
  const metric=indicator||indicatorNames[0]||'';
  const metricRows=indicators.filter(r=>rget(r,'indicator')===metric && Number.isFinite(number(r.mean_window)));
  const windowRow=metricRows[0]||indicators[0];
  const windowLabel=windowRow&&rget(windowRow,'window_start')&&rget(windowRow,'window_end')?`${rget(windowRow,'window_start')}–${rget(windowRow,'window_end')}`:'';
  const countryProfile=profiles.filter(r=>countryOf(r)===country);
  // Country profile card: identity from countries_reference.csv, values from country_profiles.csv (the window averages).
  const refRow=vals(data,'data_quality').find(r=>countryOf(r)===country);
  const identity:[string,string][]=refRow?([['Country',`${rget(refRow,'country_name')||countryName(country)} (${country})`],['Region',rget(refRow,'region')],
    ['Role in the comparison',ROLE_LABELS[rget(refRow,'role')]||rget(refRow,'role')],['Comparison window',windowLabel],
    ['Data check',[rget(refRow,'data_gate'),rget(refRow,'data_gate_reason')].filter(Boolean).join(' · ')]] as [string,string][]).filter(([,v])=>v):[];
  const keyRows=countryProfile.filter(r=>rget(r,'section')==='key_indicators');
  const keyThemes=([...THEMES,'Other'] as string[]).map(theme=>({theme,rows:keyRows.filter(r=>indicatorTheme(rget(r,'field'))===theme)})).filter(g=>g.rows.length);
  const frenchKey=Object.fromEntries(profiles.filter(r=>rget(r,'section')==='key_indicators').map(r=>[rget(r,'label'),rget(r,'field')]));
  const highlights=countryProfile.filter(r=>rget(r,'section')==='highlights').map(r=>translateHighlight(rget(r,'label'),rget(r,'text'),frenchKey)).filter((x):x is string=>!!x);
  const isRunning=refreshing||['RUNNING','QUEUED'].includes(runState||'');
  // Counts come from the loaded data (fall back to the run summary), never hard-coded.
  const nCountries=countryCodes.length||overview?.summary.countries||0;
  const nIndicators=indicatorNames.length||overview?.summary.indicators||0;
  const tabSubtitle=(t:{key:Section;subtitle:string})=> t.key==='clusters'&&nCountries?`${nCountries}-country clustering`
    :t.key==='profiles'&&nIndicators?`${nIndicators} indicators`:t.subtitle;
  const countryPicker = <label className="m3-labeled-select">Country <select value={country} onChange={e=>setCountry(e.target.value)}>
    {countryOptions.map(c=><option key={c.code} value={c.code}>{c.label} ({c.code})</option>)}</select></label>;

  const pcaOption:Record<string,unknown> = {
    color:COLORS,
    tooltip:{trigger:'item',formatter:(v:{data:{country:string;name:string;group:string;stability:string;value:number[]}})=>
      `<strong>${v.data.name} (${v.data.country})</strong><br/>Cluster: ${v.data.group}<br/>PC1: ${pretty(v.data.value[0])}<br/>PC2: ${pretty(v.data.value[1])}<br/>Stability: ${v.data.stability||'unavailable'}`},
    legend:{top:10,left:4,textStyle:{color:'#56717a'}},
    xAxis:{type:'value',name:Number.isFinite(pc1)?`PC1 · ${pretty(pc1*100,0)} % variance`:'PC1',nameLocation:'middle',nameGap:32,...axisStyle},
    yAxis:{type:'value',name:Number.isFinite(pc2)?`PC2 · ${pretty(pc2*100,0)} % variance`:'PC2',nameLocation:'middle',nameGap:42,...axisStyle},
    dataZoom:[{type:'inside',xAxisIndex:0,yAxisIndex:0}],
    series: groups.map((g,i)=>({type:'scatter',name:g,symbolSize:(_v:number[],p:{data:{country:string}})=>p.data.country==='TUN'?20:12,
      itemStyle:{color:COLORS[i%COLORS.length],borderWidth:1.5,borderColor:'#fff'},
      label:{show:true,position:'right',fontSize:11,fontWeight:600,formatter:(p:{data:{country:string}})=>p.data.country},
      data:scatterRows.filter(r=>rget(r,'group')===g).map(r=>({country:countryOf(r),name:countryName(countryOf(r),r),group:g,
        stability:rget(r,'stability'),value:[number(r.pc1),number(r.pc2)],
        itemStyle:countryOf(r)===country?{borderWidth:3,borderColor:'#1a3240'}:{}})).filter(p=>p.value.every(Number.isFinite))})),
  };

  const selectedRanking=rankings.filter(r=>rget(r,'measure')===measure && countryOf(r)!=='TUN')
    .sort((a,b)=>number(a.rank)-number(b.rank));
  const rankingOption:Record<string,unknown>={
    tooltip:{trigger:'item',formatter:(v:{data:{country:string;value:number;summary:string}})=>
      `<strong>${countryName(v.data.country)}</strong><br/>${measure==='structural'?'Standardized distance':'Correlation'} : ${pretty(v.data.value,3)}${v.data.summary?`<br/>Stays in the top 5 in ${v.data.summary} stability tests`:''}`},
    grid:{left:100,right:150,top:30,bottom:34},
    xAxis:{type:'value',name:measure==='structural'?'Standardized distance':'Correlation',...axisStyle},
    yAxis:{type:'category',inverse:true,data:selectedRanking.map(r=>countryName(countryOf(r))),...axisStyle},
    dataZoom:[{type:'inside',yAxisIndex:0}],
    series:[{name:'Ranking',type:'bar',barWidth:16,
      data:selectedRanking.map(r=>({country:countryOf(r),summary:rget(r,'top5_share_tests'),value:number(
        rget(r,measure==='structural'?'distance':'correlation')),
        itemStyle:{color:countryOf(r)===country?'#006f5d':rget(r,'in_top5')==='True'?'#57bba3':'#a0b6bf'}})),
      label:{show:true,position:'right',fontSize:10,
        formatter:(x:{value:number;data:{summary:string}})=>`${fixed(x.value,3)}${x.data.summary?` · top 5: ${x.data.summary}`:''}`}}],
  };
  const metricUnit=rget(metricRows[0]||{},'unit');
  const indicatorsOption:Record<string,unknown>={
    tooltip:{trigger:'axis',axisPointer:{type:'shadow'},valueFormatter:(v:unknown)=>formatValue(Number(v),metricUnit)},
    grid:{left:115,right:36,top:25,bottom:56},
    xAxis:{type:'value',name:unitName(metricUnit),nameLocation:'middle',nameGap:30,...axisStyle},
    yAxis:{type:'category',inverse:true,data:metricRows.map(r=>countryName(countryOf(r))),...axisStyle},
    dataZoom:[{type:'inside',yAxisIndex:0}],
    series:[{name:indicatorLabel(metric),type:'bar',barWidth:15,data:metricRows.map(r=>({country:countryOf(r),
      value:number(r.mean_window),itemStyle:{color:countryOf(r)==='TUN'?'#006f5d':
        countryOf(r)===country?'#eea44d':'#7cb9ad'}}))}],
  };

  const seasonality=vals(data,'seasonality').filter(r=>rget(r,'periode','period')===seasonPeriod);
  const noMonthly=countryCodes.filter(c=>!vals(data,'seasonality').some(r=>countryOf(r)===c));
  const selectedSeasonCountries=distinct(compare).filter(c=>seasonality.some(r=>countryOf(r)===c));
  const seasonOption:Record<string,unknown>={
    color:COLORS,tooltip:{trigger:'axis'},legend:{top:3,textStyle:{fontSize:11}},
    xAxis:{type:'category',data:['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],...axisStyle},
    yAxis:{type:'value',name:'Seasonal index',...axisStyle},
    dataZoom:[{type:'inside',xAxisIndex:0}],
    series:selectedSeasonCountries.map(c=>({type:'line',name:countryName(c),showSymbol:false,smooth:true,lineStyle:{width:c==='TUN'?3:2},
      data:Array.from({length:12},(_,j)=> {
        const r=seasonality.find(x=>countryOf(x)===c&&number(rget(x,'mois','month'))===j+1);
        return r?number(rget(r,'indice_saisonnier','seasonal_index')):null;
      })})),
  };
  const shockRows=vals(data,'shocks').filter(r=>countryOf(r)===shockCountry &&
    (rget(r,'configuration_retenue')==='True'||rget(r,'configuration_retenue')==='true'||
     (rget(r,'methode_tendance')==='pre_choc_8ans'&&number(rget(r,'seuil_pct'))===2)));
  const shockSorted=shockRows.slice().sort((a,b)=>number(rget(a,'annee_choc','shock_year'))-number(rget(b,'annee_choc','shock_year')));
  const shockOption:Record<string,unknown>={
    tooltip:{trigger:'item',formatter:(v:{data:{year:string;value:number;comment:string;classification:string}})=>
      `${v.data.year} · ${pretty(v.data.value)} %<br/>${classLabel(v.data.classification)}${v.data.comment?`<br/>${v.data.comment}`:''}`},
    xAxis:{type:'category',data:shockSorted.map(r=>rget(r,'annee_choc','shock_year')),...axisStyle},
    yAxis:{type:'value',name:'Deviation from trend (%)',nameLocation:'middle',nameGap:42,...axisStyle},
    grid:{left:72,right:26,top:44,bottom:61},
    series:[{type:'bar',barMaxWidth:60,data:shockSorted.map(r=>({year:rget(r,'annee_choc'),
      value:number(rget(r,'ecart_tendance_pct','trend_gap_pct')),
      comment:'',classification:rget(r,'classification'),
      itemStyle:{color:CLASS_COLORS[rget(r,'classification')]||'#96bac0'}})),
      label:{show:true,position:'top',formatter:(v:{value:number})=>`${pretty(v.value)} %`}}],
  };

  const elasticities=vals(data,'elasticity').filter(r=>countryOf(r)===shockCountry);
  const elasticityOption:Record<string,unknown>={
    tooltip:{trigger:'axis'},xAxis:{type:'category',data:elasticities.map(r=>rget(r,'annee','year')),...axisStyle},
    yAxis:{type:'value',name:'Five-year elasticity',...axisStyle},
    series:[{type:'line',name:'Elasticity',showSymbol:true,lineStyle:{color:'#007c6b',width:2},
      data:elasticities.map(r=>number(rget(r,'elasticite_5y','elasticity_5y')))}],
  };
  const forecasts=vals(data,'forecast_errors');
  const granularities=distinct(forecasts.map(r=>rget(r,'granularite','granularity')));
  // Data may use "annual/monthly" or "annuel/mensuel". Select an actually available value.
  const effectiveGranularity = granularities.includes(granularity) ? granularity : (granularities[0] || '');
  const horizonOptions=distinct(forecasts.filter(r=>countryOf(r)===country &&
    rget(r,'granularite','granularity')===effectiveGranularity).map(r=>rget(r,'horizon'))).sort();
  const effectiveHorizon = horizonOptions.includes(horizon) ? horizon : (horizonOptions[0] || '');
  // Important: declare availableScopes before effectiveScope. The opposite order crashes rendering.
  const availableScopes=distinct(forecasts.filter(r=>countryOf(r)===country &&
    rget(r,'granularite','granularity')===effectiveGranularity &&
    rget(r,'horizon')===effectiveHorizon).map(r=>rget(r,'perimetre','scope')));
  const effectiveScope = scope && availableScopes.includes(scope) ? scope : (availableScopes[0] || '');
  const forecastRows=forecasts.filter(r=>countryOf(r)===country &&
    rget(r,'granularite','granularity')===effectiveGranularity && rget(r,'horizon')===effectiveHorizon &&
    (!effectiveScope||rget(r,'perimetre','scope')===effectiveScope) && rget(r,'is_true_forecast')!=='False' &&
    rget(r,'is_true_forecast')!=='false').sort((a,b)=>number(rget(a,forecastMetric))-number(rget(b,forecastMetric)));
  // Why the chart is empty: the selected country simply has no results for the selected granularity.
  const countryGranularities=distinct(forecasts.filter(r=>countryOf(r)===country).map(r=>rget(r,'granularite','granularity')));
  const withGranularity=distinct(forecasts.filter(r=>rget(r,'granularite','granularity')===effectiveGranularity).map(countryOf));
  const noForecastReason = forecasts.length && !forecastRows.length && effectiveGranularity && !countryGranularities.includes(effectiveGranularity)
    ? {title:`No ${englishChoice(effectiveGranularity).toLowerCase()} results for ${countryName(country)}`,
       detail:`${countryName(country)} has no ${englishChoice(effectiveGranularity).toLowerCase()} series in the M3 results. ${englishChoice(effectiveGranularity)} results exist for ${withGranularity.length} of ${nCountries} countries${countryGranularities.length?`; for ${countryName(country)}, choose ${countryGranularities.map(g=>englishChoice(g).toLowerCase()).join(' or ')}`:''}.`}
    : null;
  const forecastOption:Record<string,unknown>={
    tooltip:{trigger:'axis',axisPointer:{type:'shadow'},valueFormatter:(v:unknown)=>pretty(Number(v),2)},
    grid:{left:170,right:36,top:40,bottom:62},
    xAxis:{type:'value',name:forecastMetric==='MASE'?'MASE (lower is better)':'MAPE (%)',nameLocation:'middle',nameGap:32,
      ...(forecastMetric==='MASE'?{min:0,max:(v:{max:number})=>Math.max(Math.ceil(v.max*5)/5,1.2)}:{}),...axisStyle},
    yAxis:{type:'category',inverse:true,data:forecastRows.map(r=>methodLabel(rget(r,'method','methode'))),...axisStyle},
    series:[{type:'bar',barMaxWidth:27,data:forecastRows.map(r=>({value:number(rget(r,forecastMetric)),
      itemStyle:{color:rget(r,'best_true_forecast')==='True'?'#00876c':'#96bac0'}})),
      label:{show:true,position:'right',formatter:(v:{value:number})=>fixed(v.value,2)},
      ...(forecastMetric==='MASE'?{markLine:{silent:true,symbol:'none',lineStyle:{type:'dashed',color:'#b4503c',width:1.5},
        label:{formatter:'MASE = 1 (naive)',position:'start',color:'#b4503c',fontSize:11},data:[{xAxis:1}]}}:{})}],
  };

  // ---- shock robustness (#7) and the same shock in every country (#6)
  const stabilityRows=vals(data,'shocks_stability');
  const stabilityYears=stabilityByYear(stabilityRows);
  const thresholds=Array.from(new Set(stabilityYears.flatMap(y=>y.methods.flatMap(m=>m.cells.map(c=>c.threshold))))).sort((a,b)=>a-b);
  const shockYears=distinct(vals(data,'shocks').map(r=>rget(r,'annee_choc'))).sort();
  const acrossYearEff=shockYears.includes(acrossYear)?acrossYear:(shockYears[0]||'');
  const acrossRows=vals(data,'shocks').filter(r=>isRetained(r)&&rget(r,'annee_choc')===acrossYearEff)
    .sort((a,b)=>number(rget(a,'ecart_tendance_pct'))-number(rget(b,'ecart_tendance_pct')));
  const acrossCounts=shockAcrossCounts(acrossRows);
  const acrossThreshold=rget(acrossRows[0]||{},'seuil_pct');
  const acrossOption:Record<string,unknown>={
    tooltip:{trigger:'item',formatter:(v:{data:{name:string;value:number;dir:string}})=>
      `<strong>${v.data.name}</strong><br/>${fixed(v.data.value,2)} % vs trend · ${DIR_WORDS[v.data.dir]||v.data.dir}`},
    grid:{left:110,right:76,top:16,bottom:54},
    xAxis:{type:'value',name:'Deviation from trend (%)',nameLocation:'middle',nameGap:32,...axisStyle},
    yAxis:{type:'category',inverse:true,data:acrossRows.map(r=>countryName(countryOf(r))),...axisStyle,
      axisLabel:{color:'#6c828d',fontSize:11,formatter:(v:string)=>v==='Tunisia'?`{tun|${v}}`:v,rich:{tun:{fontWeight:'bold',color:'#1a3240',fontSize:12}}}},
    series:[{type:'bar',barWidth:16,data:acrossRows.map(r=>{
      const iso=countryOf(r),value=number(rget(r,'ecart_tendance_pct')),dir=rget(r,'sens_ecart'),isTun=iso==='TUN';
      return {name:countryName(iso),value,dir,
        itemStyle:{color:DIR_COLORS[dir]||'#96bac0',borderColor:isTun?'#1a3240':'transparent',borderWidth:isTun?3:0},
        label:{position:value<0?'left':'right',fontWeight:isTun?'bold':'normal'}};}),
      label:{show:true,fontSize:11,formatter:(x:{value:number})=>`${x.value>0?'+':''}${fixed(x.value,2)} %`}}],
  };

  // ---- one sentence per tab (#8), computed from the loaded files only
  const similarity=similarityGroups(rankings);
  const forecastContext=`${countryName(country)} (${englishChoice(effectiveGranularity).toLowerCase()}, ${effectiveHorizon}-${['mensuel','monthly'].includes(effectiveGranularity)?'month':'year'} horizon, ${englishChoice(effectiveScope).toLowerCase()})`;
  const insight = section==='clusters' ? clusterSentence(clusters,country,countryName)
    : section==='profiles' ? profileSentence(indicatorLabel(metric),indicators.filter(r=>rget(r,'indicator')===metric),countryName,formatValue)
    : section==='similarity' ? similaritySentence(rankings,countryName)
    : section==='shocks' ? shockSentence(stabilityRows.filter(isRetained))
    : section==='forecast' ? forecastSentence(forecastContext,forecastRows,methodLabel)
    : referencesSentence(vals(data,'references'));
  const groupDescription=translateGroupDescription(rget(selectedCluster||{},'group_description_fr'));
  const groupK3Description=translateGroupDescription(rget(selectedCluster||{},'group_k3_description_fr'));
  const unitByIndicator:Record<string,string>=Object.fromEntries(indicators.map(r=>[rget(r,'indicator'),rget(r,'unit')]));
  const groupRows=selectedCluster?vals(data,'group_profiles').filter(r=>rget(r,'k')===rget(selectedCluster,'k')&&rget(r,'group')===rget(selectedCluster,'group')):[];

  return <div className="m3-workspace">
    <PageHeading title="M3 — International Energy Benchmark" description={`Compare Tunisia with ${nCountries>1?nCountries-1:'the other'} countries using profiles, PCA, similarity, shocks and historical forecast accuracy. All results come from M3 CSV files.`}/>
    <div className="m3-header-bar">
      <div className="m3-header-meta"><span className={`m3-dot ${runState==='FAILED'?'m3-dot-error':isRunning?'m3-dot-running':''}`}/>
        <strong>{loading?'Loading CSVs…':isRunning?'Running M3…':runState==='SUCCEEDED'?'M3 up to date':runState==='FAILED'?'Last run failed':overview?.bootstrap_ready?'Results available':'M3 unavailable'}</strong>
        <span>{overview?.summary.window||'2010–2024'} · {overview?.summary.countries||'—'} countries · {overview?.summary.indicators||'—'} indicators</span>
      </div>
      <button className="m3-action m3-action-primary" onClick={()=>void refreshAll()} disabled={isRunning||!overview?.input_available}>
        <RefreshCw size={16} className={isRunning?'m3-spinning':''}/>{isRunning?'Running…':'Refresh M3 data'}</button>
    </div>
    {overview?.input_changed_since_run&&<div className="m3-warning">Input CSV files have changed since the last run. Click Refresh M3 data to rerun all three modules.</div>}
    {!overview?.input_available&&<div className="m3-warning">Required inputs missing: countries_energy.csv and/or countries_reference.csv.</div>}
    {runState==='FAILED'&&<div className="m3-warning">Last run failed: {overview?.latest_run?.error||'Check the M3 run manifest'}. Existing files remain available but may belong to an earlier run.</div>}
    {isRunning&&<div className="m3-run-line"><div className="m3-progress-strip"/><span>Step: {overview?.latest_run?.current_step||'initialization'}. The model runs once in the background; the dashboard updates after completion.</span></div>}
    {error&&<p className="form-error">{error}</p>}
    <div className="m3-page-tabs" role="tablist" aria-label="M3 sections">
      {tabList.map(t=><button key={t.key} role="tab" aria-selected={section===t.key}
        className={`m3-page-tab ${section===t.key?'m3-page-tab-active':''}`} onClick={()=>setSection(t.key)}>
        <strong>{t.title}</strong><small>{tabSubtitle(t)}</small></button>)}
    </div>
    {insight&&<div className="m3-insight" role="note"><strong>Key finding</strong><p>{insight}</p></div>}

    {section==='clusters'&&<>
      <div className="m3-toolbar">{countryPicker}<label className="m3-labeled-select">Cluster
        <select value={group} onChange={e=>setGroup(e.target.value)}><option value="ALL">All clusters</option>
          {groups.map(g=><option key={g} value={g}>{englishChoice(g)}</option>)}</select></label>
        <span className="m3-toolbar-hint">Hover for details · click to select a country · zoom or save the chart</span></div>
      <div className="m3-main-grid">
        <Panel title="Country clusters — principal component analysis">
          {clusters.length?<Chart option={pcaOption} height={490} onClick={e=>{if(e.data?.country)setCountry(e.data.country)}}/>:<Empty name="Country PCA"/>}
          <Provenance data={data.clusters}/>
        </Panel>
        <Panel title={`Analysis: ${countryName(country)}`}>
          {selectedCluster?<div className="m3-country-summary">
            <div className="m3-key-figure"><span>Cluster</span><strong>{rget(selectedCluster,'group')}</strong></div>
            <div className="m3-key-figure"><span>Stability</span><strong>{pretty(number(rget(selectedCluster,'stability')),3)}</strong></div>
            <div className="m3-key-figure"><span>Individual silhouette</span><strong>{pretty(number(rget(selectedCluster,'silhouette_country')),3)}</strong></div>
            <p>Cluster {rget(selectedCluster,'group')}: a model-derived grouping based on standardized structural indicators.</p>
            {groupDescription&&<div className="m3-minilist"><strong>What sets it apart</strong><span>{groupDescription}</span></div>}
            <div className="m3-minilist"><strong>Hierarchical clustering</strong><span>{rget(selectedCluster,'group_hierarchical')}</span></div>
            <div className="m3-minilist"><strong>Cluster with k=3</strong><span>{rget(selectedCluster,'group_k3')}</span></div>
            {groupK3Description&&<div className="m3-minilist"><strong>k=3: what sets it apart</strong><span>{groupK3Description}</span></div>}
            <button className="m3-action m3-action-quiet" onClick={()=>setSection('profiles')}>Explore country profile <ChevronDown size={13}/></button>
          </div>:<Empty name="Cluster details"/>}
          <p className="m3-footnote">Clusters are indicative ({nCountries} countries), not a similarity percentage. PCA axes represent standardized components.</p>
        </Panel>
      </div>
      {groupRows.length>0&&<Panel title={`Cluster ${rget(selectedCluster||{},'group')} — average of each variable`}>
        <DataGrid label={`m3_cluster_${rget(selectedCluster||{},'group')}_averages`} rows={groupRows}
          columns={[{key:'variable',title:'Variable',format:indicatorLabel},
            {key:'mean',title:'Cluster average',format:(v,row)=>formatValue(number(v),unitByIndicator[rget(row||{},'variable')])},{key:'mean_z',title:'Standardized (z-score)',format:fx(2)}]}/>
        <p className="m3-footnote">Countries in this cluster: {rget(groupRows[0],'countries').split(';').filter(Boolean).map(c=>countryName(c)).join(', ')}. The z-score compares the cluster with the average of all countries: above 0 = above average, below 0 = below average.</p>
      </Panel>}
      <div className="m3-two-columns"><Panel title="Nearest countries — structural distance">
        <div className="m3-list-lines">{rankings.filter(r=>rget(r,'measure')==='structural').sort((a,b)=>number(a.rank)-number(b.rank)).slice(0,6).map(r=><button key={countryOf(r)}
          className="m3-rank-line" onClick={()=>{setCountry(countryOf(r));setSection('similarity')}}>
          <span>#{rget(r,'rank')} · {countryName(countryOf(r),r)}</span><strong>{pretty(number(rget(r,'distance')),3)}</strong></button>)}</div>
      </Panel><Panel title="How to interpret PCA">
        <p className="m3-note">Each point represents a country. Colors indicate k-means clusters. Tunisia is initially selected. Proximity on two PCA axes does not replace structural distance across all variables.</p>
        <p className="m3-footnote">The PC1/PC2 coordinates, clusters and stability scores come from <code>country_clusters.csv</code>.</p>
      </Panel></div>
    </>}

    {section==='profiles'&&<>
      <div className="m3-toolbar">{countryPicker}<label className="m3-labeled-select m3-select-wide">Indicator
        <select value={metric} onChange={e=>setIndicator(e.target.value)}>{indicatorsByTheme(indicatorNames).map(g=><optgroup key={g.theme} label={g.theme}>{g.keys.map(x=><option value={x} key={x}>{indicatorLabel(x)}</option>)}</optgroup>)}</select></label>
        <DownloadButton rows={metricRows} columns={indicatorCols(windowLabel)} filename={`m3_indicator_${metric}.csv`}/></div>
      <div className="m3-main-grid"><Panel title={`Compare countries · ${indicatorLabel(metric)}`}>
        {metricRows.length?<Chart option={indicatorsOption} height={510} onClick={e=>{if(e.data?.country)setCountry(e.data.country)}}/>:<Empty name="Indicator benchmark"/>}
        <Provenance data={data.indicators}/>
      </Panel><Panel title={`Country profile — ${countryName(country)}`}>
        {identity.length||keyRows.length?<>
          <div className="m3-profile-list">
            {identity.map(([k,v])=><div className="m3-profile-item" key={k}><span>{k}</span><strong>{v}</strong></div>)}
            {keyThemes.map(g=><div className="m3-profile-theme" key={g.theme}><h4>{g.theme}</h4>
              {g.rows.map(r=><div className="m3-profile-item" key={rget(r,'field')}><span>{indicatorLabel(rget(r,'field'))}</span>
                <strong>{formatValue(number(rget(r,'value')),rget(r,'unit'))}</strong>
                {rget(r,'rank')&&<small>Rank {rget(r,'rank')} of {rget(r,'n_countries')} (1 = highest)</small>}</div>)}</div>)}
          </div>
          {keyRows.length>0&&<p className="m3-footnote">Values are {windowLabel||'window'} averages. Rank 1 = the highest value among the {rget(keyRows[0],'n_countries')||'compared'} countries.</p>}
          {highlights.length>0&&<div className="m3-profile-highlights"><h4>Where {countryName(country)} stands out</h4>
            <ul>{highlights.map(h=><li key={h}>{h}</li>)}</ul></div>}
        </>:<Empty name="Country profile"/>}
        <Provenance data={data.profiles}/>
      </Panel></div>
      <Panel title="Comparison table — value, rank, trend and coverage"><DataGrid label="m3_indicator_comparison" rows={metricRows}
        columns={indicatorCols(windowLabel)}/>
        <p className="m3-footnote">Average values and coverage are read from country_benchmark.csv. Coverage below 0.8 is insufficient for a robust comparison.</p>
      </Panel>
    </>}

    {section==='similarity'&&<>
      <div className="m3-toolbar"><div className="m3-chip-row">
        <FilterButton selected={measure==='structural'} onClick={()=>setMeasure('structural')}>Structure</FilterButton>
        <FilterButton selected={measure==='trajectory'} onClick={()=>setMeasure('trajectory')}>Trajectory</FilterButton></div>
        {countryPicker}<DownloadButton rows={selectedRanking} columns={SIMILARITY_COLS} filename={`m3_similarity_${measure}.csv`}/></div>
      <div className="m3-main-grid"><Panel title={measure==='structural'?'Distance to Tunisia · structure':'Similarity to Tunisia · trajectory'}>
        {selectedRanking.length?<Chart option={rankingOption} height={505} onClick={e=>{if(e.data?.country)setCountry(e.data.country)}}/>:<Empty name="Similarity ranking"/>}
        <div className="m3-ref-legend"><span className="m3-legend-item"><i style={{background:'#006f5d'}}/>Selected country</span>
          <span className="m3-legend-item"><i style={{background:'#57bba3'}}/>In Tunisia's top 5</span>
          <span className="m3-legend-item"><i style={{background:'#a0b6bf'}}/>Other countries</span></div>
        <p className="m3-footnote">“top 5: 11/11” means the country stays among Tunisia's five nearest countries in 11 of the 11 stability tests (other variable sets and methods).</p>
        <Provenance data={data.ranking}/>
      </Panel><Panel title={`Details: ${countryName(country)}`}>
        {rankings.filter(r=>countryOf(r)===country).length?rankings.filter(r=>countryOf(r)===country).map((r,i)=><div className="m3-ranked-detail" key={i}>
          <small>{rget(r,'measure')==='structural'?'Structure':'Trajectory'}</small>
          <strong>Rank {rget(r,'rank')}{countCompared(rankings,rget(r,'measure'))?` / ${countCompared(rankings,rget(r,'measure'))}`:''}</strong><p>{rget(r,'measure')==='structural'?'Standardized structural distance':'Demand-growth trajectory correlation'}: {pretty(number(rget(r,rget(r,'measure')==='structural'?'distance':'correlation')),3)}</p>
          {rget(r,'top5_share_tests')&&<span>Top-five stability: {rget(r,'top5_share_tests')}</span>}
        </div>):<p className="m3-note">Select a country on the chart. Tunisia is the comparison target and is not ranked among its own neighbors.</p>}
        <p className="m3-footnote">Structural distances and trajectory correlations use different units. No similarity percentage is calculated.</p>
      </Panel></div>
      <Panel title="Closest countries on both measures">
        <div className="m3-group-list">{([['In both top 5',similarity.both],['Structure only',similarity.structureOnly],['Trajectory only',similarity.trajectoryOnly]] as [string,string[]][]).map(([title,list])=>
          <div key={title} className="m3-group-block"><strong>{title}</strong>
            {list.length?<div className="m3-chip-row">{list.map(c=><button key={c} type="button" className="m3-chip" onClick={()=>setCountry(c)}>{countryName(c)}
              <small className="m3-chip-detail">Structure #{similarity.rank('structural',c)} ({similarity.stability('structural',c)}) · Trajectory #{similarity.rank('trajectory',c)} ({similarity.stability('trajectory',c)})</small></button>)}</div>
              :<span className="m3-note">None</span>}
          </div>)}</div>
        <p className="m3-footnote">Top 5 on each measure; the figure in brackets is the share of stability tests in which the country stays in the top 5. Structure compares standardized indicators; trajectory compares demand-growth paths. No similarity score is computed. Click a country to select it.</p>
      </Panel>
      <Panel title="Detailed ranking and supporting metrics"><DataGrid label={`m3_similarity_ranking_${measure}`} rows={selectedRanking}
        columns={SIMILARITY_COLS}/></Panel>
    </>}

    {section==='shocks'&&<>
      <div className="m3-toolbar"><div className="m3-chip-row">
        <FilterButton selected={dynamicView==='shocks'} onClick={()=>setDynamicView('shocks')}>Historical shocks</FilterButton>
        <FilterButton selected={dynamicView==='seasonality'} onClick={()=>setDynamicView('seasonality')}>Seasonality</FilterButton>
        <FilterButton selected={dynamicView==='elasticity'} onClick={()=>setDynamicView('elasticity')}>Demand–GDP elasticity</FilterButton></div>
        <label className="m3-labeled-select">Country <select value={shockCountry} onChange={e=>setShockCountry(e.target.value)}>
          {countryOptions.map(c=><option key={c.code} value={c.code}>{c.label}</option>)}</select></label></div>
      {dynamicView==='shocks'&&<><Panel title={`Deviation from trend · ${countryName(shockCountry)}`}>
        {shockSorted.length?<Chart option={shockOption} height={380}/>:<Empty name="Shock classification"/>}
        <div className="m3-ref-legend">{Array.from(new Set(shockSorted.map(r=>rget(r,'classification')))).map(k=>
          <span key={k} className="m3-legend-item"><i style={{background:CLASS_COLORS[k]||'#96bac0'}}/>{classLabel(k)}</span>)}</div>
        <p className="m3-footnote">The selected configuration uses the eight years before the shock and a ±2% threshold. Classification is relative to Tunisia even when another country is selected. Status and robustness come from model outputs.</p>
        <Provenance data={data.shocks}/>
      </Panel><Panel title="Shock diagnostics"><DataGrid label={`m3_shocks_${shockCountry}`} rows={shockSorted}
        columns={[{key:'annee_choc',title:'Year'},{key:'ecart_tendance_pct',title:'Deviation (%)',format:fx(2)},
          {key:'classification',title:'Classification',format:classLabel},
          {key:'part_pays_meme_sens',title:'Countries with same direction',format:pct0},
          {key:'qualite_donnees',title:'Data quality',format:qualityLabel}]}/></Panel>
      <Panel title="The same shock in all countries">
        <div className="m3-toolbar m3-toolbar-secondary"><div className="m3-chip-row">{shockYears.map(y=>
          <FilterButton key={y} selected={y===acrossYearEff} onClick={()=>setAcrossYear(y)}>{y}</FilterButton>)}</div>
          <span className="m3-toolbar-hint">Retained configuration: eight years before the shock{acrossThreshold?`, ±${acrossThreshold} % threshold`:''}. This chart always shows all countries: the country selector at the top does not apply to it.</span></div>
        {acrossRows.length?<Chart option={acrossOption} height={Math.max(300,acrossRows.length*27+92)}/>:<Empty name="Cross-country shock comparison"/>}
        <div className="m3-ref-legend">
          <span className="m3-legend-item"><i style={{background:DIR_COLORS.baisse}}/>Below trend</span>
          <span className="m3-legend-item"><i style={{background:DIR_COLORS.hausse}}/>Above trend</span>
          <span className="m3-legend-item"><i style={{background:DIR_COLORS.stable}}/>Within trend</span>
          <span className="m3-legend-item"><i style={{background:'#fff',border:'3px solid #1a3240'}}/>Tunisia</span></div>
        {acrossRows.length>0&&<p className="m3-note">{acrossYearEff}: {acrossCounts.fell} of {acrossCounts.total} countries fell below their trend, {acrossCounts.rose} rose above it and {acrossCounts.within} stayed within trend.</p>}
        <p className="m3-footnote">Each bar is the gap between a country's actual demand and the trend fitted on its own pre-shock years. The colours show direction only: a fall or a rise is not good or bad in itself. The label (global, national…) in the chart above describes Tunisia and is not a property of each bar.</p>
        <Provenance data={data.shocks}/>
      </Panel>
      <Panel title="Is the classification robust?">
        {stabilityYears.length?<><div className="m3-table-scroll"><table className="m3-table"><thead><tr><th>Shock</th><th>Trend window</th>{thresholds.map(t=><th key={t}>±{t} % threshold</th>)}</tr></thead><tbody>
          {stabilityYears.flatMap(y=>y.methods.map((m,i)=><tr key={y.year+m.method}>
            {i===0&&<td rowSpan={y.methods.length}><strong>{y.year}</strong></td>}
            <td>{SHOCK_METHODS[m.method]||m.method.replaceAll('_',' ')}</td>
            {thresholds.map(t=>{const cell=m.cells.find(c=>c.threshold===t);
              return <td key={t}>{cell?<span className={`m3-legend-item ${cell.retained?'m3-cell-selected':''}`} title={cell.retained?'Configuration used in the chart above':undefined}><i style={{background:CLASS_COLORS[cell.cls]||'#96bac0'}}/>{classLabel(cell.cls)}</span>:'—'}</td>;})}</tr>))}
        </tbody></table></div>
        <ul className="m3-verdicts">{stabilityYears.map(y=><li key={y.year}><strong>{robustnessSentence(y)}</strong>{' '}
          <span className={`m3-verdict ${y.counts.length===1?'m3-verdict-ok':'m3-verdict-mixed'}`}>{y.counts.length===1?'Robust':'Depends on window and threshold'}</span></li>)}</ul>
        <p className="m3-footnote">Each shock is classified in {stabilityYears[0].total} configurations ({stabilityYears[0].methods.length} trend windows × {thresholds.length} thresholds). The outlined cell is the configuration used in the first chart.</p>
        <Provenance data={data.shocks_stability}/></>:<Empty name="Shock robustness"/>}
      </Panel></>}
      {dynamicView==='seasonality'&&<><div className="m3-toolbar m3-toolbar-secondary">
        <label className="m3-labeled-select">Period <select value={seasonPeriod} onChange={e=>setSeasonPeriod(e.target.value)}>
          <option value="2021_2025">2021–2025</option><option value="2020_2025">2020–2025</option></select></label>
        <span className="m3-toolbar-hint">Select up to five countries to compare their seasonal curves.</span></div>
        {noMonthly.length>0&&<p className="m3-note">No monthly data in M3 for {noMonthly.map(c=>countryName(c)).join(', ')}: they cannot be shown here.</p>}
        <div className="m3-chip-row m3-chip-overflow">{countryOptions.filter(c=>seasonality.some(r=>countryOf(r)===c.code)).map(c=><FilterButton key={c.code}
          selected={compare.includes(c.code)} onClick={()=>setCompare(prev=>prev.includes(c.code)?prev.filter(x=>x!==c.code):prev.length<5?[...prev,c.code]:prev)}>{c.code}</FilterButton>)}</div>
        <Panel title="Normalized seasonal profile · relative daily demand">
          {seasonality.length?<Chart option={seasonOption} height={425}/>:<Empty name="Seasonal profiles"/>}
          <Provenance data={data.seasonality}/><p className="m3-footnote">Index = daily demand in the month / average daily demand in the year. The dashboard does not recompute these indices.</p>
        </Panel><Panel title="Seasonality: country comparison"><DataGrid label={`m3_seasonality_${seasonPeriod}`} rows={vals(data,'seasonality_summary').filter(r=>rget(r,'periode')===seasonPeriod)}
          columns={[{key:'pays',title:'Country',format:countryCell},{key:'mois_pic',title:'Peak month',format:monthLabel},{key:'mois_creux',title:'Lowest month',format:monthLabel},
            {key:'amplitude_pic_creux',title:'Amplitude',format:fx(2)},{key:'correlation_avec_TUN',title:'Correlation with Tunisia',format:fx(2)},
            {key:'annees_completes',title:'Complete years'}]}/></Panel></>}
      {dynamicView==='elasticity'&&<><Panel title={`Demand–GDP relationship · ${countryName(shockCountry)}`}>
        {elasticities.length?<Chart option={elasticityOption} height={415}/>:<Empty name="Historical elasticities"/>}
        <p className="m3-footnote">The five-year elasticity is estimated by the M3 model. It is neither a causal effect nor the M1 What-If elasticity.</p>
        <p className="m3-note"><strong>How to read it.</strong> Elasticity = demand growth ÷ GDP growth over five years (both in % per year). Around 1, demand grows as fast as the economy; above 1, faster; below 0, demand and GDP moved in opposite directions. When GDP growth is close to zero the ratio explodes, so single years can be extreme: compare the period medians below instead.</p>
        <Provenance data={data.elasticity}/></Panel>
        <Panel title="Median elasticity by period"><DataGrid label="m3_elasticity_medians" rows={vals(data,'elasticity_summary')}
          columns={[{key:'pays',title:'Country',format:countryCell},
            {key:'mediane_2010_2019',title:'Median 2010–2019',format:fx(2)},{key:'n_2010_2019',title:'Years (2010–2019)'},
            {key:'mediane_2021_2025',title:'Median 2021–2025',format:fx(2)},{key:'n_2021_2025',title:'Years (2021–2025)'},
            {key:'rang_2010_2019',title:'Rank (2010–2019)'}]}/>
          <p className="m3-footnote">Medians are less sensitive to years with near-zero GDP growth. The 2021–2025 median rests on only 1 to 5 years: read it with care. Rank 1 = highest 2010–2019 median.</p></Panel><Panel title="Data and estimation quality"><DataGrid label={`m3_elasticity_${shockCountry}`} rows={elasticities}
          columns={[{key:'annee',title:'Year'},{key:'elasticite_5y',title:'Five-year elasticity',format:fx(2)},
            {key:'cagr_demande_pct',title:'Demand (%/year)',format:fx(2)},{key:'cagr_pib_pct',title:'GDP (%/year)',format:fx(2)},
            {key:'origine',title:'Source',format:sourceLabel},{key:'qualite_donnees',title:'Data quality',format:qualityLabel}]}/></Panel></>}
    </>}

    {section==='forecast'&&<>
      <div className="m3-toolbar">{countryPicker}<label className="m3-labeled-select">Granularity<select value={effectiveGranularity} onChange={e=>{setGranularity(e.target.value);setScope('');setHorizon('1')}}>
        {granularities.map(g=><option key={g} value={g}>{englishChoice(g)}</option>)}</select></label>
        <label className="m3-labeled-select">Horizon<select value={effectiveHorizon} onChange={e=>{setHorizon(e.target.value);setScope('')}}>
          {horizonOptions.map(x=><option key={x} value={x}>{x}</option>)}</select></label>
        <label className="m3-labeled-select">Scope<select value={effectiveScope} onChange={e=>setScope(e.target.value)}>
          {availableScopes.map(s=><option key={s} value={s}>{englishChoice(s)}</option>)}</select></label>
      </div>
      <div className="m3-toolbar m3-toolbar-secondary"><div className="m3-chip-row">
        <FilterButton selected={forecastMetric==='MASE'} onClick={()=>setForecastMetric('MASE')}>MASE</FilterButton>
        <FilterButton selected={forecastMetric==='MAPE_pct'} onClick={()=>setForecastMetric('MAPE_pct')}>MAPE (%)</FilterButton></div>
        <DownloadButton rows={forecastRows} columns={FORECAST_COLS} filename={`m3_forecast_errors_${country}.csv`}/></div>
      <Panel title={`Method comparison · ${countryName(country)} · ${englishChoice(effectiveGranularity)}`}>
        {forecastRows.length?<Chart option={forecastOption} height={370}/>:noForecastReason?<div className="m3-empty"><Database size={26}/><strong>{noForecastReason.title}</strong><span>{noForecastReason.detail}</span></div>:<Empty name="Forecast-error benchmark"/>}
        <Provenance data={data.forecast_errors}/>
        {forecastMetric==='MASE'&&<p className="m3-note"><strong>Below 1 = better than the naive method.</strong> MASE compares each method's error with that of the naive forecast (value = 1, dashed line).</p>}
        <p className="m3-footnote">These results measure errors in historical predictions; M3 does not produce future forecasts. Methods using observed GDP/population ex post are excluded from the true-forecast ranking.</p>
      </Panel>
      <Panel title="Detailed methods and errors"><DataGrid label={`m3_forecast_details_${country}`} rows={forecastRows} columns={FORECAST_COLS}/></Panel>
    </>}

    {section==='references'&&<ReferencesTab refs={data.references} evidence={data.reference_evidence} ranking={data.ranking}/>}

    <div className="m3-bottom-status"><ShieldCheck size={15}/>
      <span>{nCountries} countries · Indicative comparisons · No synthetic M3 data · Computations are performed by the models, not the browser</span>
      <span>{overview?.latest_run?.run_id||'Existing results / no application run'}</span></div>
  </div>;
}
