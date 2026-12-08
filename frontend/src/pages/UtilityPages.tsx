import { Fragment, useState } from 'react';
import { Archive, Database, Eye, Files, RefreshCw, Search, Table2, X } from 'lucide-react';
import { useQuery } from '@tanstack/react-query';

import { PageHeading, Panel, Stat, Status } from '../components/UI';
import { api } from '../lib/api';
import './data-catalog.css';

const categories = [
  ['all', 'All files'],
  ['sources', 'Dashboard sources'],
  ['inputs', 'Model inputs'],
  ['corpus', 'RAG corpus'],
  ['results', 'Model results'],
  ['reports', 'Reports'],
  ['runs', 'Run history'],
  ['storage', 'Index & storage'],
  ['samples', 'Legacy demo'],
] as const;

const modules: Record<string, string> = {
  main_dashboard: 'Main dashboard',
  m1: 'M1 · Forecast',
  m2: 'M2 · Anomalies',
  m3: 'M3 · Benchmark',
  m4: 'M4 · Optimization',
  rag: 'RAG assistant',
  legacy: 'Legacy demo',
  shared: 'Shared',
};

type Category = typeof categories[number][0];
type CatalogFile = {
  path: string;
  name: string;
  category: Exclude<Category, 'all'>;
  module: string;
  format: string;
  bytes: number;
  modified_at: string;
  sample: boolean;
  preview: boolean;
};
type Preview = { columns: string[]; rows: string[][]; limited: boolean };
const pageSize = 20;
const labels = new Map<Category, string>(categories);
const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium' });

function fileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 ** 2) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / 1024 ** 2).toFixed(1)} MB`;
}

function CsvPreview({ file }: { file: CatalogFile }) {
  const preview = useQuery({
    queryKey: ['data-catalog-preview', file.path, file.modified_at],
    queryFn: () => api<Preview>(`/data-catalog/preview?path=${encodeURIComponent(file.path)}`),
  });
  if (preview.isPending) return <p role="status">Loading CSV preview…</p>;
  if (preview.isError) return <p role="alert">Couldn’t preview this CSV.</p>;
  const { columns, rows, limited } = preview.data;
  if (!columns.length) return <p>This CSV is empty.</p>;

  return (
    <>
      <p>{limited ? `Preview · ${rows.length} rows × ${columns.length} columns shown` : `${rows.length} rows · ${columns.length} columns`}</p>
      <div className="table-scroll" tabIndex={0} aria-label={`Preview of ${file.name}`}>
        <table>
          <thead><tr>{columns.map((column, index) => <th scope="col" key={index}>{column || `Column ${index + 1}`}</th>)}</tr></thead>
          <tbody>{rows.map((row, index) => (
            <tr key={index}>{columns.map((_, column) => <td key={column}>{row[column] ?? ''}</td>)}</tr>
          ))}</tbody>
        </table>
      </div>
      {!rows.length && <p>This CSV has column headers and no data rows.</p>}
    </>
  );
}

export function DataPage() {
  const catalog = useQuery({
    queryKey: ['project-data-catalog'],
    queryFn: () => api<{ items: CatalogFile[] }>('/data-catalog'),
  });
  const [category, setCategory] = useState<Category>('all');
  const [module, setModule] = useState('');
  const [format, setFormat] = useState('');
  const [search, setSearch] = useState('');
  const [page, setPage] = useState(0);
  const [selected, setSelected] = useState<string | null>(null);

  const files = catalog.data?.items ?? [];
  const counts = new Map<Category, number>();
  for (const file of files) counts.set(file.category, (counts.get(file.category) ?? 0) + 1);
  const availableModules = Object.keys(modules).filter((name) => files.some((file) => file.module === name));
  const formats = [...new Set(files.map((file) => file.format))].sort();
  const query = search.trim().toLowerCase();
  const filtered = files.filter((file) =>
    (category === 'all' || file.category === category) &&
    (!module || file.module === module) &&
    (!format || file.format === format) &&
    (!query || file.path.toLowerCase().includes(query))
  );
  const pageCount = Math.ceil(filtered.length / pageSize);
  const activePage = Math.min(page, Math.max(0, pageCount - 1));
  const first = activePage * pageSize;
  const shown = filtered.slice(first, first + pageSize);

  function resetPage() {
    setPage(0);
    setSelected(null);
  }

  return (
    <div className="data-catalog">
      <PageHeading title="Data & Results" description="Explore source datasets, model inputs, and outputs from the WATTan pipelines." />
      {catalog.isPending ? <p className="panel catalog-status" role="status">Reading the project data catalog…</p> : catalog.isError ? (
        <div className="panel catalog-status" role="alert">
          <p>Couldn’t load the project data catalog. Check that FastAPI is running with the data folder available.</p>
          <button className="secondary-button" onClick={() => void catalog.refetch()}>Try again</button>
        </div>
      ) : (
        <>
          <div className="stats-grid catalog-stats">
            <Stat label="Catalogued files" value={files.length} subtitle="Project data directory" icon={Files} />
            <Stat label="Tabular files" value={files.filter((file) => file.format === 'CSV' || file.format === 'XLSX').length} subtitle="CSV and Excel" icon={Table2} tone="blue" />
            <Stat label="Run artifacts" value={counts.get('runs') ?? 0} subtitle="Saved files from model runs" icon={Archive} tone="purple" />
          </div>

          <Panel title="Project inventory" className="catalog-panel" action={
            <button type="button" className="secondary-button catalog-refresh" disabled={catalog.isFetching} onClick={() => void catalog.refetch()}>
              <RefreshCw size={15} aria-hidden="true" /> {catalog.isFetching ? 'Refreshing…' : 'Refresh'}
            </button>
          }>
            <div className="catalog-categories" role="group" aria-label="File category">
              {categories.map(([key, label]) => (
                <button type="button" key={key} aria-pressed={category === key} onClick={() => { setCategory(key); resetPage(); }}>
                  {label}<span>{key === 'all' ? files.length : counts.get(key) ?? 0}</span>
                </button>
              ))}
            </div>

            <div className="catalog-filters">
              <label className="catalog-search"><span>Find a file</span><div><Search size={17} aria-hidden="true" />
                <input type="search" placeholder="Search file names or paths" value={search} onChange={(event) => { setSearch(event.target.value); resetPage(); }} />
              </div></label>
              <label>Module<select value={module} onChange={(event) => { setModule(event.target.value); resetPage(); }}>
                <option value="">All modules</option>
                {availableModules.map((name) => <option key={name} value={name}>{modules[name]}</option>)}
              </select></label>
              <label>Format<select value={format} onChange={(event) => { setFormat(event.target.value); resetPage(); }}>
                <option value="">All formats</option>
                {formats.map((name) => <option key={name} value={name}>{name}</option>)}
              </select></label>
            </div>

            <div className="table-scroll catalog-files">
              <table>
                <thead><tr><th scope="col">File</th><th scope="col">Category</th><th scope="col">Module</th><th scope="col">Format</th><th scope="col">Size</th><th scope="col">Modified</th><th scope="col"><span className="catalog-sr-only">Actions</span></th></tr></thead>
                <tbody>
                  {shown.length === 0 && <tr><td colSpan={7}>No files match these filters.</td></tr>}
                  {shown.map((file) => (
                    <Fragment key={file.path}>
                      <tr className={selected === file.path ? 'catalog-file-active' : undefined}>
                        <td><div className="catalog-file"><Database size={16} aria-hidden="true" /><div>
                          <strong>{file.name}</strong>
                          <small>{file.path}</small>
                        </div></div></td>
                        <td>{labels.get(file.category)}{file.sample && <div><Status tone="orange">Sample</Status></div>}</td>
                        <td>{modules[file.module] ?? file.module}</td>
                        <td><Status tone="blue">{file.format}</Status></td>
                        <td className="catalog-size">{fileSize(file.bytes)}</td>
                        <td className="catalog-size">{dateFormat.format(new Date(file.modified_at))}</td>
                        <td>{file.preview && (
                          <button type="button" className="catalog-preview-button"
                            aria-expanded={selected === file.path}
                            aria-label={`${selected === file.path ? 'Close preview of' : 'Preview'} ${file.name}`}
                            onClick={() => setSelected((previous) => previous === file.path ? null : file.path)}>
                            {selected === file.path ? <X size={16} aria-hidden="true" /> : <Eye size={16} aria-hidden="true" />}
                            {selected === file.path ? 'Close' : 'Preview'}
                          </button>
                        )}</td>
                      </tr>
                      {selected === file.path && <tr><td colSpan={7} className="catalog-preview"><CsvPreview file={file} /></td></tr>}
                    </Fragment>
                  ))}
                </tbody>
              </table>
            </div>

            <div className="catalog-pagination">
              <span aria-live="polite">{filtered.length ? `${first + 1}–${first + shown.length} of ${filtered.length} files` : '0 files'}</span>
              <div>
                <button type="button" className="secondary-button" disabled={activePage === 0} onClick={() => { setPage(activePage - 1); setSelected(null); }}>Previous</button>
                <button type="button" className="secondary-button" disabled={activePage + 1 >= pageCount} onClick={() => { setPage(activePage + 1); setSelected(null); }}>Next</button>
              </div>
            </div>
          </Panel>
        </>
      )}
    </div>
  );
}
