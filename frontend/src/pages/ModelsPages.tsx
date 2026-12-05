import {
  Activity,
  ArrowRight,
  BarChart3,
  CheckCircle2,
  Database,
  Globe2,
  Target,
  TrendingUp,
  Zap,
} from 'lucide-react';
import { Link } from 'react-router-dom';

import { PageHeading, Panel, Stat, Status } from '../components/UI';

const modelLinks = [
  ['/prediction-engine/forecast', 'M1 Â· Demand Forecast', TrendingUp, 'Forecast demand and run what-if illustrations'],
  ['/prediction-engine/anomalies', 'M2 Â· Anomaly Detection', Activity, 'Investigate unusual monthly demand'],
  ['/prediction-engine/benchmark', 'M3 Â· Country Benchmark', Globe2, 'Compare economic and energy indicators'],
  ['/prediction-engine/optimization', 'M4 Â· Optimization', Target, 'Explore transition scenario assumptions'],
] as const;

export function PredictionPage() {
  return (
    <>
      <PageHeading title="Prediction Engine" description="Explore the four analytical models behind the TEIP platform." />
      <p className="muted">M1 runs real forecasts from historical CSV. M2 reads saved detector and fusion outputs, M3 reads real model outputs, and M4 runs the optimization engine.</p>
      <div className="stats-grid">
        <Stat label="Analytical modules" value="4" subtitle="Independent model pipelines" icon={Zap} />
        <Stat label="Synthetic previews" value="0" subtitle="None: M1â€“M4 read real outputs" icon={BarChart3} />
        <Stat label="M1 run support" value="Enabled" subtitle="SARIMAX forecasting and Ridge-based What-If simulation" icon={CheckCircle2} tone="blue" />
        <Stat label="RAG integration" value="Scaffold" subtitle="Source index not connected" icon={Database} tone="purple" />
      </div>
      <div className="model-launch-grid">
        {modelLinks.map(([to, title, Icon, description], index) => (
          <Link className={`model-launch launch-${index}`} to={to} key={to}>
            <div className="launch-icon"><Icon size={27} /></div>
            <h3>{title}</h3>
            <p>{description}</p>
            <Status tone="blue">{index === 0 ? 'REAL M1 DATA' : index === 1 ? 'REAL M2 OUTPUTS' : index === 2 ? 'REAL M3 OUTPUTS' : 'M4 OPTIMIZATION ENGINE'}</Status>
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

export { M2AnomaliesPage as AnomaliesPage } from './M2AnomaliesPage';

export { M3BenchmarkPage as BenchmarkPage } from './M3BenchmarkPage';

export { M4OptimizationPage as OptimizationPage } from './M4OptimizationPage';

