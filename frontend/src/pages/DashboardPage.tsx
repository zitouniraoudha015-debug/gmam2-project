import {
  Activity,
  ArrowRight,
  ArrowUpRight,
  CheckCircle2,
  FileText,
  Globe2,
  Leaf,
  MessageSquare,
  Scale,
  SlidersHorizontal,
  TrendingUp,
  Zap,
} from 'lucide-react';
import { Link } from 'react-router-dom';

import { CountryBarChart, DemandChart, EnergyMixChart } from '../components/Charts';
import { ActionLink, DemoNotice, ErrorState, Loading, PageHeading, Panel, Stat, Status } from '../components/UI';
import { useAnomalies, useDashboard } from '../hooks/useEnergyData';
import { numeric } from '../types';

const modules = [
  { title: 'M1 · Demand Forecast', description: 'Forecast and what-if scenarios', path: '/prediction-engine/forecast', icon: TrendingUp, tone: 'green' },
  { title: 'M2 · Anomaly Detection', description: 'Identify abnormal demand periods', path: '/prediction-engine/anomalies', icon: Activity, tone: 'coral' },
  { title: 'M3 · Country Benchmark', description: 'Compare with reference countries', path: '/prediction-engine/benchmark', icon: Globe2, tone: 'blue' },
  { title: 'M4 · Optimization', description: 'Plan transitions under constraints', path: '/prediction-engine/optimization', icon: SlidersHorizontal, tone: 'purple' },
];

export function DashboardPage() {
  const dashboard = useDashboard();
  const anomalyQuery = useAnomalies();

  if (dashboard.isPending) return <Loading />;
  if (dashboard.error) return <ErrorState error={dashboard.error} />;

  const data = dashboard.data;
  const balance = data.balance;
  const annualDemand = data.kpis.annual_demand_twh;
  const renewables = data.mix.filter((m) => ['Solar', 'Wind', 'Hydro'].includes(m.technology))
    .reduce((sum, row) => sum + numeric(row.share_pct), 0);
  const residualPct = 100 * numeric(balance.residual_twh) / numeric(balance.demand_twh);
  const yearlyForecast = data.demand
    .filter((point) => point.month.startsWith('2027'))
    .reduce((sum, point) => sum + (numeric(point.forecast_gwh) || 0), 0) / 1000;

  const showNumber = (value: number, suffix: string, digits = 1) =>
    Number.isFinite(value) ? `${value.toFixed(digits)} ${suffix}` : 'Awaiting data';

  return (
    <>
      <PageHeading
        title="Energy Intelligence Dashboard"
        description="Tunisia · Electricity demand, forecasting, diagnostics and energy transition"
      />
      <DemoNotice />

      <section className="stats-grid" aria-label="Energy indicators">
        <Stat
          label="Total electricity demand · 2025"
          value={annualDemand == null ? 'Awaiting data' : showNumber(annualDemand, 'TWh')}
          subtitle="Illustrative annual total"
          icon={Zap}
        />

        <Stat
          label="Forecast demand · 2027"
          value={showNumber(yearlyForecast, 'TWh')}
          subtitle="M1 · 12-month outlook"
          icon={TrendingUp}
          trend="up"
        />

        <Stat
          label="Detected anomalies"
          value={data.kpis.anomaly_count}
          subtitle="M2 · Flagged sample months"
          icon={Activity}
          tone="red"
        />

        <Stat
          label="Energy balance residual"
          value={showNumber(residualPct, '%', 2)}
          subtitle="Visible reconciliation gap"
          icon={Scale}
          tone="blue"
        />
      </section>

      <div className="dashboard-primary">
        <Panel title="Electricity demand: historical & forecast" className="demand-panel" action={<span className="mini-control">Tunisia · Monthly</span>}>
          <DemandChart points={data.demand} height={246} />
          <p className="chart-caption">Historical series through June 2026 · Synthetic forecast with 95% uncertainty band</p>
        </Panel>

        <Panel title="Model quick access">
          <div className="model-grid">
            {modules.map(({ title, description, path, icon: Icon, tone }) => (
              <Link to={path} className={`module-card ${tone}`} key={title}>
                <div className="module-symbol"><Icon size={23} /></div>
                <div className="module-copy">
                  <strong>{title}</strong>
                  <span>{description}</span>
                </div>
                <ArrowRight className="module-arrow" size={16} />
              </Link>
            ))}
          </div>
        </Panel>
      </div>

      <div className="dashboard-secondary">
        <Panel title="Electricity balance (2025)">
          <div className="energy-balance">
            <div className="flow-col">
              <div className="flow-node"><strong>Production</strong><b>{balance.production_twh} TWh</b></div>
              <div className="flow-node"><strong>Imports</strong><b>{balance.imports_twh} TWh</b></div>
            </div>
            <div className="flow-arrow">→</div>
            <div className="flow-center"><Zap size={21} /><strong>Demand</strong><b>{balance.demand_twh} TWh</b></div>
            <div className="flow-arrow">→</div>
            <div className="flow-col">
              <div className="flow-node"><strong>Exports</strong><b>{balance.exports_twh} TWh</b></div>
              <div className="flow-node"><strong>Losses</strong><b>{balance.losses_twh} TWh</b></div>
            </div>
          </div>
          <div className="center"><Status>Residual {balance.residual_twh} TWh — disclosed</Status></div>
        </Panel>

        <Panel title="Demand by country">
          <CountryBarChart countries={data.countries} height={232} />
        </Panel>

        <Panel title="Run overview" action={<ActionLink to="/data-results">View all runs</ActionLink>}>
          <div className="run-list">
            {modules.map(({ title }, index) => (
              <div className="run-item" key={title}>
                <CheckCircle2 size={18} />
                <div><strong>{title}</strong><span>Sample results available</span></div>
                <Status tone="blue">DEMO</Status>
                <span className="run-version">M{index + 1}</span>
              </div>
            ))}
          </div>
        </Panel>
      </div>

      <div className="dashboard-insights">
        <Panel title="Energy mix · illustrative 2025">
          <EnergyMixChart mix={data.mix} />
          <p className="chart-caption">
            Renewable share: {Number.isFinite(renewables) ? `${renewables.toFixed(1)}%` : 'awaiting data'}.
            Displayed percentages are synthetic demo values.
          </p>
        </Panel>

        <Panel
          title="Energy intelligence · model insights"
          action={<ActionLink to="/assistant">Ask Energy Assistant</ActionLink>}
        >
          <div className="insight-stack">
            <Link to="/prediction-engine/forecast" className="insight-row">
              <span className="insight-glyph"><TrendingUp size={19} /></span>
              <span>
                <strong>Demand outlook</strong>
                <small>Explore confidence intervals and what-if assumptions.</small>
              </span>
              <ArrowRight size={16} />
            </Link>
            <Link to="/prediction-engine/anomalies" className="insight-row">
              <span className="insight-glyph orange"><Activity size={19} /></span>
              <span>
                <strong>Diagnostic alerts</strong>
                <small>Inspect {data.kpis.anomaly_count} flagged synthetic observations and evidence.</small>
              </span>
              <ArrowRight size={16} />
            </Link>
            <Link to="/prediction-engine/benchmark" className="insight-row">
              <span className="insight-glyph blue"><Globe2 size={19} /></span>
              <span>
                <strong>Country intelligence</strong>
                <small>Compare Tunisia with structural and technology references.</small>
              </span>
              <ArrowRight size={16} />
            </Link>
          </div>
        </Panel>
      </div>

      <div className="dashboard-bottom">
        <div className="bottom-intro">
          <h2>Get started</h2>
          <p>Explore model outputs, generate a report or ask the Energy Assistant.</p>
        </div>
        <Link className="bottom-action green" to="/prediction-engine"><TrendingUp /><div><strong>Prediction Engine</strong><span>Explore M1–M4 models</span></div><ArrowRight /></Link>
        <Link className="bottom-action blue" to="/reports"><FileText /><div><strong>Report Generation</strong><span>Create demo PDF reports</span></div><ArrowRight /></Link>
        <Link className="bottom-action purple" to="/assistant"><MessageSquare /><div><strong>Energy Assistant</strong><span>Ask questions about results</span></div><ArrowRight /></Link>
      </div>

      {anomalyQuery.data && (
        <div className="bottom-note">
          <Leaf size={15} /> Energy mix illustration: {renewables}% renewables in the synthetic dataset.
          <Link to="/prediction-engine/anomalies">Explore {anomalyQuery.data.items.length} alerts <ArrowUpRight size={14} /></Link>
        </div>
      )}
    </>
  );
}
