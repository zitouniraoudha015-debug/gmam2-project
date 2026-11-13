import { useState } from 'react';
import {
  Activity,
  ArrowRight,
  BarChart3,
  CheckCircle2,
  Database,
  Globe2,
  Play,
  Scale,
  Target,
  TrendingUp,
  TriangleAlert,
  Zap,
} from 'lucide-react';
import { Link } from 'react-router-dom';

import {
  DemandChart,
  ScenarioChart,
  SeverityChart,
} from '../components/Charts';
import { DemoNotice, ErrorState, Loading, PageHeading, Panel, Stat, Status } from '../components/UI';
import {
  useAnomalies,
  useDashboard,
  useScenarios,
} from '../hooks/useEnergyData';
import { post } from '../lib/api';

const modelLinks = [
  ['/prediction-engine/forecast', 'M1 · Demand Forecast', TrendingUp, 'Forecast demand and run what-if illustrations'],
  ['/prediction-engine/anomalies', 'M2 · Anomaly Detection', Activity, 'Investigate unusual monthly demand'],
  ['/prediction-engine/benchmark', 'M3 · Country Benchmark', Globe2, 'Compare economic and energy indicators'],
  ['/prediction-engine/optimization', 'M4 · Optimization', Target, 'Explore transition scenario assumptions'],
] as const;

export function PredictionPage() {
  return (
    <>
      <PageHeading title="Prediction Engine" description="Explore the four analytical models behind the TEIP platform." />
      <p className="muted">M1 is connected to historical CSV and actual model execution. M2 and M4 use synthetic previews; M3 reads real model outputs.</p>
      <div className="stats-grid">
        <Stat label="Analytical modules" value="4" subtitle="Independent model pipelines" icon={Zap} />
        <Stat label="Available preview sets" value="3" subtitle="M2 and M4 synthetic previews" icon={BarChart3} />
        <Stat label="M1 run support" value="Enabled" subtitle="Real SARIMAX and v4 model" icon={CheckCircle2} tone="blue" />
        <Stat label="RAG integration" value="Scaffold" subtitle="Source index not connected" icon={Database} tone="purple" />
      </div>
      <div className="model-launch-grid">
        {modelLinks.map(([to, title, Icon, description], index) => (
          <Link className={`model-launch launch-${index}`} to={to} key={to}>
            <div className="launch-icon"><Icon size={27} /></div>
            <h3>{title}</h3>
            <p>{description}</p>
            <Status tone="blue">{index === 0 ? 'REAL M1 DATA' : index === 2 ? 'REAL M3 OUTPUTS' : 'SYNTHETIC PREVIEW'}</Status>
            <span className="launch-button">Open workspace <ArrowRight size={16} /></span>
          </Link>
        ))}
      </div>
      <Panel title="Model dependencies">
        <div className="pipeline-row">
          {['Validated CSVs', 'M1 forecast', 'M2 anomalies', 'M3 benchmark', 'M4 scenarios', 'PDF & RAG'].map((name, i) => (
            <div className="pipeline-part" key={name}>
              <div className="pipeline-node">{name}</div>
              {i !== 5 && <ArrowRight size={16} />}
            </div>
          ))}
        </div>
        <p className="muted">M1 and M3 can run independently. M2 consumes M1 residuals; M4 depends on M1 demand pathways and verified M3 references.</p>
      </Panel>
    </>
  );
}

export function AnomaliesPage() {
  const history = useDashboard();
  const anomalies = useAnomalies();
  const [severity, setSeverity] = useState('ALL');
  if (history.isPending || anomalies.isPending) return <Loading />;
  if (history.error || anomalies.error) return <ErrorState error={history.error || anomalies.error} />;

  const filtered = anomalies.data.items.filter((x) => severity === 'ALL' || x.severity === severity);
  const high = anomalies.data.items.filter((x) => x.severity === 'HIGH').length;
  return (
    <>
      <PageHeading title="M2 — Anomaly Detection" description="Investigate deviations between expected and observed energy demand." />
      <DemoNotice />
      <div className="stats-grid">
        <Stat label="Detected anomalies" value={anomalies.data.items.length} subtitle="Synthetic flagged periods" icon={Activity} />
        <Stat label="High severity" value={high} subtitle="Require investigation" icon={TriangleAlert} tone="red" />
        <Stat label="Detector rule" value="2 of 3" subtitle="Model agreement threshold" icon={CheckCircle2} tone="blue" />
        <Stat label="Verified explanations" value="0" subtitle="No supporting reports indexed" icon={Scale} tone="purple" />
      </div>
      <div className="anomaly-layout">
        <Panel title="Electricity demand anomalies"><DemandChart points={history.data.demand} anomalies={anomalies.data.items} height={285} /></Panel>
        <Panel title="Severity distribution"><SeverityChart anomalies={anomalies.data.items} /></Panel>
      </div>
      <Panel title="Detailed anomaly investigation" action={<select className="compact-select" value={severity} onChange={(e) => setSeverity(e.target.value)}>{['ALL', 'HIGH', 'MEDIUM', 'LOW'].map((x) => <option key={x} value={x}>{x}</option>)}</select>}>
        <div className="table-scroll"><table><thead><tr><th>Month</th><th>Residual (GWh)</th><th>Robust Z</th><th>Detectors</th><th>Severity</th><th>Type</th><th>Review status</th></tr></thead><tbody>
          {filtered.map((r) => <tr key={r.month}><td>{r.month}</td><td>{r.residual_gwh}</td><td>{r.z_robust}</td><td>{r.n_detectors}/3</td><td><Status tone={r.severity === 'HIGH' ? 'red' : 'orange'}>{r.severity}</Status></td><td>{r.anomaly_type}</td><td>{r.review_status.replaceAll('_', ' ')}</td></tr>)}
        </tbody></table></div>
      </Panel>
      <Panel title="Reconciled energy balance"><p className="muted">Production + imports = demand + exports + losses + disclosed residual. Balance discrepancies are not silently corrected.</p></Panel>
    </>
  );
}

export { M3BenchmarkPage as BenchmarkPage } from './M3BenchmarkPage';

export function OptimizationPage() {
  const scenarios = useScenarios();
  const [params, setParams] = useState({ target_year: 2035, budget: 30, co2_reduction_pct: 35, min_renewables_pct: 45, import_cap_pct: 20 });
  const [response, setResponse] = useState<{ run: { status: string }; message: string } | null>(null);
  const [waiting, setWaiting] = useState(false);
  const [error, setError] = useState('');

  async function run() {
    setWaiting(true);
    setResponse(null);
    setError('');
    try {
      setResponse(await post('/scenarios', params));
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : String(cause));
    } finally {
      setWaiting(false);
    }
  }

  const items = scenarios.data?.items ?? [];
  return (
    <>
      <PageHeading title="M4 — Optimization" description="Build an energy transition plan under explicit constraints." />
      <DemoNotice />
      <div className="stats-grid">
        <Stat label="Example CO₂ reduction" value="36.8%" subtitle="Illustration, not solver output" icon={TrendingUp} />
        <Stat label="Example total cost" value="$28.4 B" subtitle="Fictional investment assumptions" icon={Database} />
        <Stat label="Import dependency" value="18.2%" subtitle="Illustrative scenario only" icon={Scale} tone="blue" />
        <Stat label="Optimizer status" value="Pending" subtitle="Real assumptions required" icon={Target} tone="purple" />
      </div>
      <div className="optimization-layout">
        <Panel title="Scenario builder">
          {([
            ['target_year', 'Target year'],
            ['budget', 'Budget (illustrative $B)'],
            ['co2_reduction_pct', 'CO₂ target (%)'],
            ['min_renewables_pct', 'Minimum renewables (%)'],
            ['import_cap_pct', 'Import cap (%)'],
          ] as const).map(([field, label]) => (
            <label key={field}>{label}
              <input type="number" value={params[field]} onChange={(e) => {
                setParams({ ...params, [field]: Number(e.target.value) });
                setResponse(null);
              }} />
            </label>
          ))}
          <button className="primary-button full" disabled={waiting} onClick={run}><Play size={17} />{waiting ? 'Checking…' : 'Check scenario inputs'}</button>
          {error && <p className="form-error">{error}</p>}
          {response && <div className="illustration-result"><strong>{response.run.status}</strong><span>{response.message}</span></div>}
        </Panel>
        <div className="optimization-results">
          <Panel title="Scenario comparison (illustrative)"><ScenarioChart scenarios={items} /></Panel>
          <Panel title="Constraints and feasibility">
            <div className="table-scroll"><table><thead><tr><th>Scenario</th><th>Cost</th><th>CO₂ reduction</th><th>Renewables</th><th>Status</th></tr></thead><tbody>
              {items.map((x) => <tr key={x.name}><td>{x.name}</td><td>${x.cost_billion} B</td><td>{x.co2_reduction_pct}%</td><td>{x.renewable_share_pct}%</td><td><Status tone={x.feasibility === 'INFEASIBLE_DEMO' ? 'red' : 'blue'}>{x.feasibility.replaceAll('_', ' ')}</Status></td></tr>)}
            </tbody></table></div>
          </Panel>
        </div>
      </div>
    </>
  );
}
