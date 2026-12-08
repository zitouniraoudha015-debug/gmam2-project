import { useState } from 'react';
import { NavLink, Navigate, Route, Routes } from 'react-router-dom';
import {
  Activity,
  ChartNoAxesCombined,
  ChevronDown,
  Database,
  FileText,
  Globe2,
  LayoutDashboard,
  PanelLeftClose,
  PanelLeftOpen,
  MessageSquare,
  SlidersHorizontal,
  Zap,
} from 'lucide-react';

import {
  AnomaliesPage,
  AssistantPage,
  BenchmarkPage,
  DataPage,
  ForecastPage,
  OptimizationPage,
  PredictionPage,
  ReportsPage,
} from './pages';
import './sidebar-layout.css';
import AssistantWidget from './components/assistant/AssistantWidget';
import { AssistantProvider } from './components/assistant/chat';
import MainDashboardPage from './pages/MainDashboardPage';

const navigation = [
  { path: '/', label: 'Dashboard', icon: LayoutDashboard },
  { path: '/prediction-engine', label: 'Prediction Engine', icon: ChartNoAxesCombined },
  { path: '/prediction-engine/forecast', label: 'M1 · Demand Forecast', icon: ChartNoAxesCombined, child: true },
  { path: '/prediction-engine/anomalies', label: 'M2 · Anomaly Detection', icon: Activity, child: true },
  { path: '/prediction-engine/benchmark', label: 'M3 · Country Benchmark', icon: Globe2, child: true },
  { path: '/prediction-engine/optimization', label: 'M4 · Optimization', icon: SlidersHorizontal, child: true },
  { path: '/reports', label: 'Report Generation', icon: FileText },
  { path: '/assistant', label: 'Energy Assistant', icon: MessageSquare },
  { path: '/data-results', label: 'Data & Results', icon: Database },
];

function Sidebar({ close, toggle }: { close: () => void; toggle: () => void }) {
  return (
    <>
      <div className="brand teip-brand-row">
        <div className="brand-symbol"><Zap size={31} fill="currentColor" /></div>
        <div className="teip-brand-copy">
          <div className="brand-name">TEIP</div>
          <div className="brand-description">Energy Intelligence<br />Platform</div>
        </div>
        <button
          type="button"
          className="teip-sidebar-toggle teip-sidebar-toggle-inside"
          onClick={toggle}
          aria-label="Close sidebar"
          title="Close sidebar"
          aria-expanded={true}
          aria-controls="teip-sidebar"
        >
          <PanelLeftClose size={20} strokeWidth={1.9} />
        </button>
      </div>

      <nav className="navigation" aria-label="Primary navigation">
        {navigation.map(({ path, label, icon: Icon, child }) => (
          <NavLink
            key={path}
            to={path}
            end={path === '/'}
            onClick={close}
            className={({ isActive }) =>
              `nav-link ${child ? 'nav-child' : ''} ${isActive ? 'selected' : ''}`
            }
          >
            {!child && <Icon size={18} strokeWidth={2} />}
            <span>{label}</span>
            {path === '/prediction-engine' && <ChevronDown className="nav-chevron" size={16} />}
          </NavLink>
        ))}
      </nav>

      <div className="sidebar-art" aria-hidden="true" />
    </>
  );
}

export default function App() {
  // On small screens, the navigation is hidden until explicitly opened.
  const [sidebarOpen, setSidebarOpen] = useState(() =>
    typeof window !== 'undefined' ? !window.matchMedia('(max-width: 800px)').matches : true
  );

  const toggleSidebar = () => setSidebarOpen((value) => !value);

  return (
    <AssistantProvider>
    <div className={`app-shell teip-app-shell ${sidebarOpen ? 'teip-sidebar-expanded' : 'teip-sidebar-collapsed'}`}>
      {sidebarOpen && (
        <button
          type="button"
          className="teip-sidebar-backdrop"
          onClick={() => setSidebarOpen(false)}
          aria-label="Close navigation panel"
        />
      )}
      <aside
        id="teip-sidebar"
        className={`sidebar ${sidebarOpen ? 'open' : ''}`}
        aria-label="Main navigation"
        aria-hidden={!sidebarOpen}
      >
        {sidebarOpen && <Sidebar close={() => {
          if (typeof window !== 'undefined' && window.matchMedia('(max-width: 800px)').matches) {
            setSidebarOpen(false);
          }
        }} toggle={toggleSidebar} />}
      </aside>

      <div className="workspace teip-workspace-no-topbar">
        {!sidebarOpen && (
          <button
            type="button"
            className="teip-sidebar-toggle teip-sidebar-toggle-floating"
            onClick={toggleSidebar}
            title="Open sidebar"
            aria-label="Open sidebar"
            aria-expanded={false}
            aria-controls="teip-sidebar"
          >
            <PanelLeftOpen size={21} strokeWidth={1.9} />
          </button>
        )}

        <main className="main-content">
          <Routes>
            <Route path="/" element={<MainDashboardPage />} />
            <Route path="/prediction-engine" element={<PredictionPage />} />
            <Route path="/prediction-engine/forecast" element={<ForecastPage />} />
            <Route path="/prediction-engine/anomalies" element={<AnomaliesPage />} />
            <Route path="/prediction-engine/benchmark" element={<BenchmarkPage />} />
            <Route path="/prediction-engine/optimization" element={<OptimizationPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/assistant" element={<AssistantPage />} />
            <Route path="/data-results" element={<DataPage />} />
            <Route path="*" element={<Navigate replace to="/" />} />
          </Routes>
        </main>
      </div>
      <AssistantWidget />
    </div>
    </AssistantProvider>
  );
}
