import ReactECharts from 'echarts-for-react';
import type { AnnualResult, OperationalMonth, ParetoPoint, TechMap } from '../../types-m4';

const PALETTE = ['#006a58', '#20ad85', '#83d8bc', '#f2c34c', '#3d8ac8', '#8f5fe1', '#e06174', '#9c794a'];
const TECH_COLOR: Record<string, string> = { gas: '#8a8f98', solar: '#f2c34c', wind: '#3d8ac8', hydro: '#20ad85', imports: '#8f5fe1', unserved: '#e06174' };
const label = { color: '#74868f', fontSize: 11 };
const split = { lineStyle: { color: '#edf1f3' } };

function Chart({ option, height = 280 }: { option: Record<string, unknown>; height?: number }) {
  return <ReactECharts notMerge lazyUpdate style={{ height, width: '100%' }} option={{
    color: PALETTE, animationDuration: 450, textStyle: { fontFamily: 'DM Sans,Arial,sans-serif' },
    grid: { left: 58, right: 20, top: 34, bottom: 38 },
    tooltip: { trigger: 'axis' }, legend: { top: 0, textStyle: label, itemHeight: 8 },
    toolbox: { right: 6, top: 0, itemSize: 14, feature: { saveAsImage: { title: 'Save image', pixelRatio: 2 } } },
    ...option }} />;
}

const techs = (rows: Record<string, number>[]) => Array.from(new Set(rows.flatMap((r) => Object.keys(r))));
const colorOf = (t: string, i: number) => TECH_COLOR[t] ?? PALETTE[i % PALETTE.length];

const annualChartLayout = {
  grid: { left: 12, right: 12, top: 52, bottom: 43, containLabel: true },
  legend: {
    type: 'scroll', bottom: 0, left: 6, right: 6,
    itemWidth: 14, itemHeight: 8, itemGap: 10, textStyle: label,
    pageIconSize: 10, pageTextStyle: label,
  },
};

export function GenerationChart({ annual }: { annual: AnnualResult[] }) {
  const ts = techs(annual.map((a) => a.generation_gwh));
  return <Chart option={{
    ...annualChartLayout,
    xAxis: { type: 'category', data: annual.map((a) => a.year), axisLabel: { ...label, hideOverlap: true } },
    yAxis: { type: 'value', name: 'GWh', nameTextStyle: label, axisLabel: label, splitLine: split },
    series: [
      ...ts.map((t, i) => ({ name: t, type: 'bar', stack: 'gen', itemStyle: { color: colorOf(t, i) }, data: annual.map((a) => Math.round(a.generation_gwh[t] ?? 0)) })),
      { name: 'imports', type: 'bar', stack: 'gen', itemStyle: { color: TECH_COLOR.imports }, data: annual.map((a) => Math.round(a.imports_gwh)) },
      { name: 'unserved', type: 'bar', stack: 'gen', itemStyle: { color: TECH_COLOR.unserved }, data: annual.map((a) => Math.round(a.unserved_gwh)) },
      { name: 'demand', type: 'line', symbol: 'none', lineStyle: { color: '#142b37', type: 'dashed', width: 2 }, data: annual.map((a) => Math.round(a.demand_gwh)) },
    ] }} />;
}

export function CapacityChart({ annual }: { annual: AnnualResult[] }) {
  const ts = techs(annual.map((a) => a.capacity_mw as TechMap));
  return <Chart option={{
    ...annualChartLayout,
    xAxis: { type: 'category', data: annual.map((a) => a.year), axisLabel: { ...label, hideOverlap: true } },
    yAxis: { type: 'value', name: 'MW', nameTextStyle: label, axisLabel: label, splitLine: split },
    series: [
      ...ts.map((t, i) => ({ name: t, type: 'bar', stack: 'cap', itemStyle: { color: colorOf(t, i) }, data: annual.map((a) => Math.round(a.capacity_mw[t] ?? 0)) })),
      { name: 'peak demand', type: 'line', symbol: 'none', lineStyle: { color: '#142b37', type: 'dashed', width: 2 },
        data: annual.map((a) => Math.round(a.peak_demand_mw)) },
    ] }} />;
}

export function SharesChart({ annual }: { annual: AnnualResult[] }) {
  const line = (name: string, key: 'renewable_share' | 'gas_share' | 'import_share' | 'dependence_share', color: string) =>
    ({ name, type: 'line', symbol: 'circle', symbolSize: 5, itemStyle: { color }, data: annual.map((a) => +(a[key] * 100).toFixed(2)) });
  return <Chart option={{
    ...annualChartLayout,
    tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => `${v}%` },
    xAxis: { type: 'category', data: annual.map((a) => a.year), axisLabel: { ...label, hideOverlap: true } },
    yAxis: { type: 'value', name: '% of supply', nameTextStyle: label, axisLabel: { ...label, formatter: '{value}%' }, splitLine: split, max: 100, min: 0 },
    series: [line('Renewables', 'renewable_share', '#20ad85'), line('Gas', 'gas_share', '#8a8f98'), line('Imports', 'import_share', '#8f5fe1'),
      line('Energy dependence', 'dependence_share', '#e06174')] }} />;
}

export function EmissionsCostChart({ annual }: { annual: AnnualResult[] }) {
  return <Chart option={{
    ...annualChartLayout,
    xAxis: { type: 'category', data: annual.map((a) => a.year), axisLabel: { ...label, hideOverlap: true } },
    yAxis: [{ type: 'value', name: 'MtCO₂', nameTextStyle: label, axisLabel: label, splitLine: split },
      { type: 'value', name: 'MUSD', nameTextStyle: label, axisLabel: label, splitLine: { show: false } }],
    series: [
      { name: 'Emissions', type: 'bar', itemStyle: { color: '#83d8bc', borderRadius: [3, 3, 0, 0] }, data: annual.map((a) => +a.emissions_mt.toFixed(3)) },
      { name: 'Investment', type: 'bar', yAxisIndex: 1, itemStyle: { color: '#f2c34c', borderRadius: [3, 3, 0, 0] }, data: annual.map((a) => Math.round(a.investment_musd)) },
      { name: 'Total annual cost', type: 'line', yAxisIndex: 1, symbol: 'circle', itemStyle: { color: '#006a58' }, data: annual.map((a) => Math.round(a.total_cost_musd)) },
    ] }} />;
}

export function ParetoChart({ points, primary, secondary }: { points: ParetoPoint[]; primary: string; secondary: string }) {
  const ok = points.filter((p) => p.objective_values);
  return <Chart height={300} option={{
    tooltip: { trigger: 'item' },
    xAxis: { type: 'value', name: primary.replaceAll('_', ' '), nameLocation: 'middle', nameGap: 28, axisLabel: label, splitLine: split, scale: true },
    yAxis: { type: 'value', name: secondary.replaceAll('_', ' '), nameTextStyle: label, axisLabel: label, splitLine: split, scale: true },
    series: [{ type: 'line', symbolSize: 11, itemStyle: { color: '#006a58' }, lineStyle: { color: '#83d8bc' },
      data: ok.map((p) => [p.objective_values![primary], p.objective_values![secondary]]) }] }} />;
}

export function OperationalChart({ months }: { months: OperationalMonth[] }) {
  const ts = techs(months.map((m) => m.generation_gwh));
  return <Chart option={{
    xAxis: { type: 'category', data: months.map((m) => m.period), axisLabel: label },
    yAxis: { type: 'value', name: 'GWh', nameTextStyle: label, axisLabel: label, splitLine: split },
    series: [
      ...ts.map((t, i) => ({ name: t, type: 'bar', stack: 'gen', itemStyle: { color: colorOf(t, i) }, data: months.map((m) => Math.round(m.generation_gwh[t] ?? 0)) })),
      { name: 'imports', type: 'bar', stack: 'gen', itemStyle: { color: TECH_COLOR.imports }, data: months.map((m) => Math.round(m.imports_gwh)) },
      { name: 'unserved', type: 'bar', stack: 'gen', itemStyle: { color: TECH_COLOR.unserved }, data: months.map((m) => +m.unserved_gwh.toFixed(2)) },
      { name: 'demand', type: 'line', symbol: 'circle', lineStyle: { color: '#142b37', type: 'dashed' }, data: months.map((m) => Math.round(m.demand_gwh)) },
    ] }} />;
}

export function DemandOutlookChart({ actual, forecast }: {
  actual: { year: number; actual_gwh: number }[];
  forecast: { year: number; forecast_gwh: number; lower_80: number; upper_80: number }[];
}) {
  const years = Array.from(new Set([...actual.map((a) => a.year), ...forecast.map((f) => f.year)])).sort();
  const by = <T extends { year: number }>(rows: T[], key: keyof T) => years.map((y) => { const r = rows.find((x) => x.year === y); return r ? Math.round(Number(r[key]) / 10) / 100 : null; });
  return <Chart option={{
    tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => `${v} TWh` },
    legend: { top: 0, left: 60, textStyle: label, itemHeight: 8, data: ['Observed', 'M1 / extrapolated demand', '80% interval'] },
    xAxis: { type: 'category', data: years, axisLabel: label },
    yAxis: { type: 'value', name: 'TWh', nameTextStyle: label, axisLabel: label, splitLine: split, scale: true },
    series: [
      { name: 'Observed', type: 'line', symbol: 'circle', itemStyle: { color: '#005b51' }, data: by(actual, 'actual_gwh') },
      { name: 'M1 / extrapolated demand', type: 'line', symbol: 'none', lineStyle: { color: '#2fb44c', type: 'dashed', width: 2.5 }, data: by(forecast, 'forecast_gwh') },
      { name: '80% low', type: 'line', symbol: 'none', lineStyle: { opacity: 0 }, stack: 'band', data: by(forecast, 'lower_80') },
      { name: '80% interval', type: 'line', symbol: 'none', lineStyle: { opacity: 0 }, stack: 'band', areaStyle: { color: '#cbefdc', opacity: 0.6 },
        data: years.map((y) => { const r = forecast.find((x) => x.year === y); return r ? Math.round((r.upper_80 - r.lower_80) / 10) / 100 : null; }) },
    ] }} />;
}

export function MixPie({ rows }: { rows: { technology: string; installed_capacity_mw: number }[] }) {
  return <ReactECharts style={{ height: 230 }} option={{
    color: PALETTE, tooltip: { trigger: 'item', formatter: '{b}: {c} MW ({d}%)' }, legend: { orient: 'vertical', right: 0, top: 'middle', textStyle: label },
    series: [{ type: 'pie', radius: ['47%', '72%'], center: ['38%', '50%'], label: { show: false }, itemStyle: { borderColor: '#fff', borderWidth: 2 },
      data: rows.map((r) => ({ name: r.technology, value: r.installed_capacity_mw, itemStyle: { color: TECH_COLOR[r.technology] } })) }] }} />;
}
