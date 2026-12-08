import ReactECharts from 'echarts-for-react';
import type { Anomaly, Country, MixPart, MonthlyPoint, Scenario } from '../types';
import { numeric } from '../types';

const colors = ['#006a58', '#20ad85', '#83d8bc', '#f2c34c', '#3d8ac8', '#8f5fe1'];
const labels = { color: '#74868f', fontSize: 11 };
const grid = { left: 48, right: 18, top: 24, bottom: 42 };

export function DemandChart({ points, anomalies = [], height = 255 }: {
  points: MonthlyPoint[];
  anomalies?: Anomaly[];
  height?: number;
}) {
  const months = points.map((item) => item.month);
  const observed = points.map((item) => Number.isFinite(numeric(item.demand_gwh)) ? numeric(item.demand_gwh) / 1000 : null);
  const projected = points.map((item) => Number.isFinite(numeric(item.forecast_gwh)) ? numeric(item.forecast_gwh) / 1000 : null);
  const firstForecast = projected.findIndex((x) => x !== null);
  const continuation = projected.map((value, i) =>
    i === firstForecast - 1 ? observed[i] : value
  );
  const anomalyPoints = anomalies.map((row) => {
    const index = months.indexOf(row.month);
    return {
      value: [row.month, index >= 0 ? observed[index] : null],
      itemStyle: { color: row.severity === 'HIGH' ? '#ef574b' : '#f4aa38' },
    };
  });
  const lower = points.map((x) => Number.isFinite(numeric(x.lower_95)) ? numeric(x.lower_95) / 1000 : null);
  const upper = points.map((x) => Number.isFinite(numeric(x.upper_95)) ? numeric(x.upper_95) / 1000 : null);
  const band = upper.map((value, i) => value === null ? null : value - (lower[i] ?? 0));

  const option = {
    animationDuration: 600,
    color: colors,
    tooltip: { trigger: 'axis', valueFormatter: (v: unknown) => `${Number(v).toFixed(2)} TWh` },
    legend: { top: 0, right: 10, itemWidth: 17, itemHeight: 3, textStyle: labels },
    grid,
    xAxis: {
      type: 'category', data: months, boundaryGap: false,
      axisLabel: { ...labels, interval: 11, formatter: (x: string) => x.slice(0, 4) },
      axisLine: { lineStyle: { color: '#cfdadd' } }, axisTick: { show: false },
    },
    yAxis: {
      type: 'value', name: 'Demand (TWh)', scale: true,
      nameTextStyle: labels, axisLabel: labels,
      splitLine: { lineStyle: { color: '#edf1f3' } },
    },
    series: [
      { name: '95% interval', type: 'line', data: lower, stack: 'band',
        symbol: 'none', lineStyle: { opacity: 0 }, areaStyle: { opacity: 0 },
        tooltip: { show: false }, silent: true },
      { name: '95% interval', type: 'line', data: band, stack: 'band',
        symbol: 'none', lineStyle: { opacity: 0 }, areaStyle: { color: '#cbefdc', opacity: 0.6 },
        tooltip: { show: false }, silent: true },
      { name: 'Historical', type: 'line', data: observed, symbol: 'none', smooth: 0.22,
        lineStyle: { width: 2.6, color: '#005b51' }, z: 5 },
      { name: 'Ensemble v2 forecast', type: 'line', data: continuation,
        symbol: 'none', smooth: 0.25, lineStyle: { color: '#2fb44c', type: 'dashed', width: 2.5 }, z: 6 },
      { name: 'What-if target', type: 'scatter', symbolSize: 13, z: 9,
        data: points.filter((p) => Number.isFinite(numeric((p as MonthlyPoint & { scenario_gwh?: number | null }).scenario_gwh))).map((p) => ({
          value: [p.month, numeric((p as MonthlyPoint & { scenario_gwh?: number | null }).scenario_gwh) / 1000],
          itemStyle: { color: '#ed9e28' },
        })) },
      ...(anomalyPoints.length ? [{ name: 'Flagged months', type: 'scatter', data: anomalyPoints,
        symbolSize: 11, z: 8 }] : []),
    ],
  };

  return <ReactECharts option={option} style={{ height, width: '100%' }} notMerge />;
}

export function CountryBarChart({ countries, height = 220 }: { countries: Country[]; height?: number }) {
  const rows = countries.slice(0, 8).sort((a, b) =>
    numeric(a.demand_per_capita_mwh) - numeric(b.demand_per_capita_mwh)
  );
  const option = {
    grid: { left: 78, right: 55, top: 10, bottom: 24 },
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'value', axisLabel: labels, splitLine: { lineStyle: { color: '#edf1f3' } } },
    yAxis: { type: 'category', data: rows.map((c) => c.country), axisLabel: labels,
      axisLine: { show: false }, axisTick: { show: false } },
    series: [{ type: 'bar', barWidth: 13, data: rows.map((r) => ({
      value: numeric(r.demand_per_capita_mwh),
      itemStyle: { color: r.iso3 === 'TUN' ? '#006859' : '#99d7c5', borderRadius: [0, 3, 3, 0] },
    })), label: { show: true, position: 'right', formatter: '{c} MWh', fontSize: 10 } }],
  };
  return <ReactECharts option={option} style={{ height }} />;
}

export function EnergyMixChart({ mix }: { mix: MixPart[] }) {
  const option = {
    color: colors,
    tooltip: { trigger: 'item', formatter: '{b}: {c}%' },
    legend: { orient: 'vertical', right: 0, top: 'middle', textStyle: labels },
    series: [{ type: 'pie', radius: ['47%', '72%'], center: ['38%', '50%'],
      label: { show: false }, data: mix.map((r) => ({ name: r.technology, value: numeric(r.share_pct) })),
      itemStyle: { borderColor: '#fff', borderWidth: 2 },
    }],
    graphic: [{ type: 'text', left: '32%', top: '45%', style: {
      text: 'Energy\nmix', fill: '#142b37', fontSize: 15, fontWeight: 700,
      textAlign: 'center', lineHeight: 21,
    } }],
  };
  return <ReactECharts option={option} style={{ height: 230 }} />;
}

export function SeverityChart({ anomalies }: { anomalies: Anomaly[] }) {
  const counts = ['HIGH', 'MEDIUM', 'LOW'].map((severity) => ({
    name: severity, value: anomalies.filter((a) => a.severity === severity).length,
  }));
  return <ReactECharts option={{
    color: ['#ef5b50', '#ffb54c', '#e7cf62'],
    legend: { bottom: 0, textStyle: labels },
    tooltip: { trigger: 'item' },
    series: [{ type: 'pie', radius: ['52%', '75%'], center: ['50%', '44%'],
      label: { show: true, formatter: '{d}%' }, data: counts }],
  }} style={{ height: 250 }} />;
}

export function CountryScatter({ countries }: { countries: Country[] }) {
  return <ReactECharts option={{
    grid: { left: 55, right: 24, top: 18, bottom: 40 },
    tooltip: { trigger: 'item', formatter: (p: { name: string }) => p.name },
    xAxis: { name: 'Demand per capita (MWh)', nameLocation: 'middle', nameGap: 27,
      axisLabel: labels, splitLine: { lineStyle: { color: '#eff2f3' } } },
    yAxis: { name: 'CO₂ (t/MWh)', nameLocation: 'middle', nameGap: 38,
      axisLabel: labels, splitLine: { lineStyle: { color: '#eff2f3' } } },
    series: [{ type: 'scatter', symbolSize: 13, label: { show: true,
      formatter: '{b}', position: 'right', fontSize: 10 },
      data: countries.slice(0, 9).map((country) => ({
        name: country.country,
        value: [numeric(country.demand_per_capita_mwh), numeric(country.co2_intensity_t_mwh)],
        itemStyle: { color: country.iso3 === 'TUN' ? '#006859' : '#55c0a0' },
      })) }],
  }} style={{ height: 260 }} />;
}

export function ScenarioChart({ scenarios }: { scenarios: Scenario[] }) {
  return <ReactECharts option={{
    color: ['#13a77b', '#81d3b2', '#b7c5d5', '#edbf51'],
    grid: { left: 50, right: 16, top: 22, bottom: 54 },
    tooltip: { trigger: 'axis' },
    legend: { top: 0, textStyle: labels },
    xAxis: { type: 'category', data: scenarios.map((r) => r.name),
      axisLabel: { ...labels, interval: 0, rotate: 10 } },
    yAxis: { type: 'value', axisLabel: { ...labels, formatter: '{value}%' },
      splitLine: { lineStyle: { color: '#eef2f3' } } },
    series: [{ name: 'Renewables', type: 'bar', barWidth: 30,
      data: scenarios.map((r) => numeric(r.renewable_share_pct)),
      itemStyle: { borderRadius: [4, 4, 0, 0] } },
    { name: 'CO₂ reduction', type: 'bar', barWidth: 30,
      data: scenarios.map((r) => numeric(r.co2_reduction_pct)),
      itemStyle: { borderRadius: [4, 4, 0, 0] } }],
  }} style={{ height: 265 }} />;
}

