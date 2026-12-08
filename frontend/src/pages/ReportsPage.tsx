import { ChartNoAxesCombined, Download, ExternalLink, FileText, Globe2, LoaderCircle, Zap } from 'lucide-react';
import { useEffect, useState } from 'react';

import { PageHeading, Panel } from '../components/UI';
import logo from '../assets/wattan-logo.webp';
import './reports.css';

const ROOT = '/api/v1/report-generation';
const TEMPLATES = [
  { id: 'history', title: 'Tunisia energy analysis', description: 'Explore annual demand, generation and power-system indicators.', icon: Zap },
  { id: 'forecast', title: 'Demand forecast', description: 'Run M1 for a selected horizon and test weather factors.', icon: ChartNoAxesCombined },
  { id: 'comparison', title: 'Country comparison', description: 'Compare Tunisia with selected countries over a shared period.', icon: Globe2 },
] as const;
type Kind = typeof TEMPLATES[number]['id'];
type Available<T> = { available: true } & T | { available: false; message: string };
type Metric = { id: string; name: string; unit: string };
type WeatherFactor = {
  factor: string; label: string; display_unit: string; observed_min: number; observed_max: number; integer: boolean;
};
type Options = {
  history: Available<{ indicators: (Metric & { years: number[] })[] }>;
  forecast: Available<{ last_observed: string; max_months: number; factors: WeatherFactor[]; what_if_error: string | null }>;
  comparison: Available<{ indicators: (Metric & { coverage: Record<string, number[]> })[]; countries: { code: string; name: string }[] }>;
};
type Result = { title: string; period: string; report_id: string; preview_url: string; download_url: string };

async function request<T>(path: string, body?: object, signal?: AbortSignal): Promise<T> {
  const response = await fetch(ROOT + path, {
    signal,
    ...(body && { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }),
  });
  if (!response.ok) {
    const error = await response.json().catch(() => null);
    const details = error?.detail;
    throw new Error(typeof details === 'string' ? details : Array.isArray(details)
      ? details.map((item) => item.msg).join(' ') : `Report API returned HTTP ${response.status}.`);
  }
  return response.json();
}

function intersectYears(lists: number[][]): number[] {
  if (!lists.length) return [];
  const [first, ...rest] = lists;
  const sets = rest.map((years) => new Set(years));
  return first.filter((year) => sets.every((set) => set.has(year))).sort((a, b) => a - b);
}

function PeriodFields({ years, start, end, setStart, setEnd }: {
  years: number[]; start: number; end: number; setStart: (year: number) => void; setEnd: (year: number) => void;
}) {
  if (!years.length) return <p className="wreport-hint">No shared period is available for this selection.</p>;
  const first = years.includes(start) ? start : years[0];
  const ends = years.slice(years.indexOf(first)).filter((year, i) => year === first + i);
  const last = ends.includes(end) ? end : ends[ends.length - 1];
  return (
    <div className="wreport-fields">
      <label>Start year
        <select value={first} onChange={(event) => setStart(Number(event.target.value))}>
          {years.map((year) => <option key={year}>{year}</option>)}
        </select>
      </label>
      <label>End year
        <select value={last} onChange={(event) => setEnd(Number(event.target.value))}>
          {ends.map((year) => <option key={year}>{year}</option>)}
        </select>
      </label>
    </div>
  );
}

function resolvedPeriod(years: number[], start: number, end: number) {
  const first = years.includes(start) ? start : years[0];
  const ends = years.slice(years.indexOf(first)).filter((year, i) => year === first + i);
  return { start_year: first, end_year: ends.includes(end) ? end : ends[ends.length - 1] };
}

function monthAtOffset(month: string, offset: number) {
  const [year, index] = month.split('-').map(Number);
  const date = new Date(Date.UTC(year, index - 1 + offset, 1));
  return date.toISOString().slice(0, 7);
}

export function ReportsPage() {
  const [kind, setKind] = useState<Kind>('history');
  const [options, setOptions] = useState<Options | null>(null);
  const [title, setTitle] = useState('');
  const [historyIds, setHistoryIds] = useState(['demand', 'renewables_share', 'carbon_intensity']);
  const [compId, setCompId] = useState('electricity_demand_twh');
  const [countries, setCountries] = useState(['DZA', 'MAR']);
  const [start, setStart] = useState(2015);
  const [end, setEnd] = useState(2017);
  const [months, setMonths] = useState(10);
  const [weather, setWeather] = useState(false);
  const [edits, setEdits] = useState<Record<string, string>>({});
  const [loadError, setLoadError] = useState('');
  const [generateError, setGenerateError] = useState('');
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<Result | null>(null);

  useEffect(() => {
    const controller = new AbortController();
    request<Options>('/options', undefined, controller.signal)
      .then(setOptions)
      .catch((error: Error) => { if (!controller.signal.aborted) setLoadError(error.message); });
    return () => controller.abort();
  }, []);

  const selected = TEMPLATES.find((item) => item.id === kind)!;
  const availability = options?.[kind];
  const history = options?.history.available ? options.history : null;
  const forecast = options?.forecast.available ? options.forecast : null;
  const comparison = options?.comparison.available ? options.comparison : null;
  const historicalIndicators = history?.indicators.filter((metric) => historyIds.includes(metric.id)) ?? [];
  const indicator = comparison?.indicators.find((item) => item.id === compId) ?? comparison?.indicators[0];
  const eligible = comparison?.countries.filter((country) => indicator?.coverage[country.code]
    ?.some((year) => indicator.coverage.TUN.includes(year))) ?? [];
  const peers = countries.filter((code) => eligible.some((country) => country.code === code));
  const years = kind === 'history'
    ? intersectYears(historicalIndicators.map((item) => item.years))
    : intersectYears(['TUN', ...peers].map((code) => indicator?.coverage[code] ?? []));
  const period = resolvedPeriod(years, start, end);
  const horizon = forecast && Number.isInteger(months) && months >= 1 && months <= forecast.max_months;
  const target = horizon ? monthAtOffset(forecast.last_observed, months) : '';
  const changes = Object.fromEntries(
    Object.entries(edits).filter(([, value]) => value.trim()).map(([factor, value]) => [factor, Number(value)]),
  );
  const blocked = !availability?.available || (kind === 'forecast'
    ? !horizon || (weather && !Object.keys(changes).length)
    : !years.length || (kind === 'comparison' && !peers.length));
  const configSummary = kind === 'forecast'
    ? target ? `${months} months · through ${target}` : 'Select the forecast horizon'
    : years.length ? `${period.start_year}–${period.end_year}` : 'Select a period';

  async function generate(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (blocked || busy) return;
    const common = { kind, ...(title.trim() && { title: title.trim() }) };
    const parameters = kind === 'history' ? { ...period, indicators: historicalIndicators.map((item) => item.id) }
      : kind === 'comparison' ? { ...period, indicator: indicator!.id, countries: peers }
      : { months, changes: weather ? changes : {} };
    setGenerateError('');
    setResult(null);
    setBusy(true);
    try { setResult(await request<Result>('/generate', { ...common, ...parameters })); }
    catch (error) { setGenerateError(error instanceof Error ? error.message : 'Report generation failed.'); }
    finally { setBusy(false); }
  }

  function invalidateResult() {
    setGenerateError('');
    setResult(null);
  }

  return (
    <>
      <PageHeading title="Report Generation" description="Build a PDF from Tunisia’s energy data and local model results." />
      <div className="wreport-templates" aria-label="Report type">
        {TEMPLATES.map(({ id, title: name, description, icon: Icon }) => (
          <button key={id} type="button" className="wreport-template" aria-pressed={id === kind} disabled={busy}
            onClick={() => { setKind(id); invalidateResult(); }}>
            <Icon size={20} aria-hidden="true" />
            <span><strong>{name}</strong><small>{description}</small></span>
          </button>
        ))}
      </div>
      <div className="wreport-workspace">
        <Panel title="Report settings">
          <form className="wreport-form" onSubmit={generate} onChange={invalidateResult}>
            {loadError && <p className="form-error" role="alert">{loadError}</p>}
            {!options && !loadError && <p className="wreport-hint" role="status">Reading available data…</p>}
            {availability && !availability.available && <p className="form-error" role="alert">{availability.message}</p>}
            <fieldset disabled={busy || !availability?.available}>
              <label>Report title
                <input value={title} maxLength={100} placeholder={selected.title} onChange={(event) => setTitle(event.target.value)} />
              </label>

              {kind === 'history' && history && (
                <>
                  <div className="wreport-checks" role="group" aria-label="Historical indicators">
                    {history.indicators.map((item) => (
                      <label className="wreport-check" key={item.id}>
                        <input type="checkbox" checked={historyIds.includes(item.id)} onChange={(event) =>
                          setHistoryIds((old) => event.target.checked ? [...old, item.id] : old.filter((id) => id !== item.id))} />
                        {item.name}
                      </label>
                    ))}
                  </div>
                  {historicalIndicators.length > 0
                    ? <PeriodFields years={years} {...{ start, end, setStart, setEnd }} />
                    : <p className="wreport-hint">Select at least one indicator.</p>}
                </>
              )}

              {kind === 'forecast' && forecast && (
                <>
                  <label>Forecast horizon (months)
                    <input type="number" value={Number.isNaN(months) ? '' : months} min={1} max={forecast.max_months} required
                      onChange={(event) => setMonths(event.target.valueAsNumber)} />
                  </label>
                  <p className="wreport-hint">Last observation {forecast.last_observed}{target && ` · Forecast through ${target}`}</p>
                  {forecast.factors.length > 0 ? (
                    <>
                      <label className="wreport-check">
                        <input type="checkbox" checked={weather} onChange={(event) => setWeather(event.target.checked)} />
                        Run a target-month weather What-If
                      </label>
                      {weather && (
                        <div className="wreport-fields">
                          {forecast.factors.map((factor) => {
                            const maximum = factor.integer && target ? Math.min(factor.observed_max,
                              new Date(Date.UTC(Number(target.slice(0, 4)), Number(target.slice(5)), 0)).getUTCDate()) : factor.observed_max;
                            return (
                              <label key={factor.factor}>{factor.label}
                                <input type="number" value={edits[factor.factor] ?? ''} step={factor.integer ? 1 : 'any'}
                                  min={factor.observed_min} max={maximum} placeholder="Keep baseline"
                                  onChange={(event) => setEdits((old) => ({ ...old, [factor.factor]: event.target.value }))} />
                                <small>{factor.observed_min} to {maximum} {factor.display_unit}</small>
                              </label>
                            );
                          })}
                        </div>
                      )}
                    </>
                  ) : forecast.what_if_error && <p className="wreport-hint">Weather What-If is currently unavailable.</p>}
                </>
              )}

              {kind === 'comparison' && comparison && (
                <>
                  <label>Indicator
                    <select value={indicator?.id ?? ''} onChange={(event) => setCompId(event.target.value)}>
                      {comparison.indicators.map((item) => <option value={item.id} key={item.id}>{item.name} ({item.unit})</option>)}
                    </select>
                  </label>
                  <div className="wreport-checks" role="group" aria-label="Countries to compare">
                    <label className="wreport-check"><input type="checkbox" checked disabled />Tunisia</label>
                    {eligible.map((country) => (
                      <label className="wreport-check" key={country.code}>
                        <input type="checkbox" checked={peers.includes(country.code)} disabled={peers.length >= 5 && !peers.includes(country.code)}
                          onChange={(event) => setCountries(event.target.checked ? [...peers, country.code] : peers.filter((code) => code !== country.code))} />
                        {country.name}
                      </label>
                    ))}
                  </div>
                  {peers.length > 0 ? <PeriodFields years={years} {...{ start, end, setStart, setEnd }} />
                    : <p className="wreport-hint">Choose up to five countries to compare with Tunisia.</p>}
                </>
              )}
            </fieldset>
            {generateError && <p className="form-error" role="alert">{generateError}</p>}
            <button type="submit" className="primary-button" disabled={blocked || busy}>
              {busy ? <LoaderCircle size={16} className="wreport-spin" /> : <FileText size={16} />}
              {busy ? 'Generating report…' : 'Generate PDF'}
            </button>
          </form>
        </Panel>
        <Panel title="PDF preview" action={result && (
          <div className="wreport-export">
            <a href={result.preview_url} target="_blank" rel="noreferrer" aria-label="Open PDF in a new tab"><ExternalLink size={16} /></a>
            <a href={result.download_url}><Download size={16} /> Download PDF</a>
          </div>
        )}>
          {result ? <iframe className="wreport-pdf" title={result.title} src={result.preview_url} /> : (
            <div className="wreport-preview" aria-busy={busy}>
              <div className="wreport-masthead"><span><img src={logo} alt="WATTan" /></span></div>
              <div className="wreport-preview-body">
                <strong>{title.trim() || selected.title}</strong>
                <small>{configSummary}</small>
                {busy && <p role="status">Running the selected analysis and preparing your PDF…</p>}
              </div>
            </div>
          )}
        </Panel>
      </div>
    </>
  );
}
