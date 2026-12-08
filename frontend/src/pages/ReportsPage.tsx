import { useState } from 'react';
import { Activity, ChartNoAxesCombined, Check, Download, FileText, Globe2, Printer, SlidersHorizontal, Zap } from 'lucide-react';

import { DemoNotice, PageHeading, Panel } from '../components/UI';
import { useRuns } from '../hooks/useEnergyData';
import { post } from '../lib/api';
import './reports.css';

const SECTIONS = {
  'Executive summary': 'Illustrative report layout. Verified figures and source citations will appear after the real models and document index are connected.',
  'Model results': 'Placeholder for the results of the selected model run. The chart below is decorative.',
  Methodology: 'Placeholder for the data sources, model version and method used.',
  Limitations: 'Synthetic demonstration. Not official Tunisia statistics or validated model results.',
};
type Section = keyof typeof SECTIONS;
const ALL = Object.keys(SECTIONS) as Section[];

const TEMPLATES: { name: string; icon: typeof Activity; contents: string[]; title: string; sections: Section[] }[] = [
  { name: 'Forecast report', icon: ChartNoAxesCombined, title: 'Tunisia Demand Forecast — Demo Report',
    contents: ['Demand outlook', 'What-if factors', 'Forecast limits'], sections: ['Executive summary', 'Model results', 'Limitations'] },
  { name: 'Anomaly report', icon: Activity, title: 'Tunisia Anomaly Review — Demo Report',
    contents: ['Flagged months', 'Detector agreement', 'Review priorities'], sections: ['Executive summary', 'Model results', 'Methodology', 'Limitations'] },
  { name: 'Country benchmark', icon: Globe2, title: 'Tunisia Country Benchmark — Demo Report',
    contents: ['Comparable countries', 'Indicator profile', 'Reference values'], sections: ['Executive summary', 'Model results', 'Methodology'] },
  { name: 'Scenario report', icon: SlidersHorizontal, title: 'Tunisia Energy Scenarios — Demo Report',
    contents: ['Scenario assumptions', 'Cost and emissions', 'Constraints'], sections: ['Executive summary', 'Model results', 'Limitations'] },
];

function Step({ number, children }: { number: number; children: string }) {
  return <h2 className="report-step"><span>{number}</span> {children}</h2>;
}

export function ReportsPage() {
  const runs = useRuns();
  const [template, setTemplate] = useState(TEMPLATES[0]);
  // null until the user types, so picking a template can still suggest a title.
  const [typedTitle, setTypedTitle] = useState<string | null>(null);
  const [sections, setSections] = useState<Section[]>(TEMPLATES[0].sections);
  const [runId, setRunId] = useState('');
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState<{ download_url: string } | null>(null);

  const title = typedTitle ?? template.title;
  const included = ALL.filter((name) => sections.includes(name));
  const blocked = !runId ? 'Select a model run to generate the PDF.' : !title.trim() ? 'Enter a report title.' : '';

  /** Any change makes an earlier download link out of date. */
  function changed() {
    setError('');
    setResult(null);
  }

  async function generate() {
    changed();
    setBusy(true);
    try {
      setResult(await post<{ download_url: string }>('/report', { title, run_id: runId, sections: included }));
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : String(cause));
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <PageHeading title="Report Generation" description="Create traceable, source-aware PDF reports from published model runs." />
      <DemoNotice />

      <Step number={1}>Choose a template</Step>
      <div className="report-templates">
        {TEMPLATES.map((item) => (
          <button
            type="button"
            key={item.name}
            className="report-template"
            aria-pressed={item === template}
            onClick={() => { changed(); setTemplate(item); setSections(item.sections); }}
          >
            <strong><item.icon size={18} /> {item.name}{item === template && <Check size={16} className="report-check" />}</strong>
            <ul>{item.contents.map((line) => <li key={line}>{line}</li>)}</ul>
          </button>
        ))}
      </div>

      <div className="report-workspace">
        <div className="report-form">
          <Panel>
            <Step number={2}>Title and sections</Step>
            <label>Report title
              <input value={title} onChange={(e) => { changed(); setTypedTitle(e.target.value); }} />
            </label>
            <label>Model run
              <select value={runId} onChange={(e) => { changed(); setRunId(e.target.value); }}>
                <option value="">{runs.isPending ? 'Loading runs…' : runs.error ? 'Runs unavailable' : 'Select an existing run'}</option>
                {runs.data?.items.map((run) => <option value={run.run_id} key={run.run_id}>{run.model} · {run.run_id}</option>)}
              </select>
            </label>
            <fieldset>
              <legend>Included sections</legend>
              {ALL.map((name) => (
                <label className="report-checkbox" key={name}>
                  <input type="checkbox" checked={sections.includes(name)} onChange={(e) => {
                    changed();
                    setSections(e.target.checked ? [...sections, name] : sections.filter((item) => item !== name));
                  }} />
                  {name}
                </label>
              ))}
            </fieldset>
          </Panel>

          <Panel>
            <Step number={4}>Export</Step>
            <button type="button" className="primary-button full" disabled={!!blocked || busy} onClick={generate}>
              <FileText size={17} /> {busy ? 'Generating…' : 'Generate PDF'}
            </button>
            {blocked && <p className="report-hint">{blocked}</p>}
            {error && <p className="form-error" role="alert">{error}</p>}
            {result && <a className="report-download" href={result.download_url} target="_blank" rel="noreferrer"><Download size={16} /> Open demo PDF</a>}
            <button type="button" className="report-secondary" onClick={() => window.print()}>
              <Printer size={16} /> Save preview as PDF
            </button>
          </Panel>
        </div>

        <Panel className="report-preview">
          <Step number={3}>Preview</Step>
          <article className="a4" aria-label="Report preview">
            <header><span className="a4-brand"><Zap size="1.2em" /> WATTan</span><span className="a4-tag">SYNTHETIC DEMONSTRATION</span></header>
            <h1 dir="auto">{title || 'Untitled report'}</h1>
            <p className="a4-meta">{template.name}{runId && ` · Run ${runId}`}</p>
            {included.map((name, index) => (
              <section key={name}>
                <h3>{index + 1}. {name}</h3>
                <p>{SECTIONS[name]}</p>
                {name === 'Model results' && <div className="a4-chart" aria-hidden="true"><i /><i /><i /><i /><i /><i /><i /></div>}
              </section>
            ))}
            {included.length === 0 && <p className="a4-meta">No sections selected.</p>}
            <footer><span>Tunisian Energy Intelligence Platform</span><span>1 / 1</span></footer>
          </article>
          <p className="report-note">Layout preview. Use ‘Save preview as PDF’ to export this layout; the backend PDF currently contains only the title and run details.</p>
        </Panel>
      </div>
    </>
  );
}
