import type { LucideIcon } from 'lucide-react';
import { ArrowRight, CircleHelp, Database, FlaskConical } from 'lucide-react';
import type { ReactNode } from 'react';
import { Link } from 'react-router-dom';

export function PageHeading({ title, description }: { title: string; description: string }) {
  return (
    <section className="page-heading">
      <div className="heading-copy">
        <h1>{title}</h1>
        <p>{description}</p>
      </div>
    </section>
  );
}

export function DemoNotice() {
  return (
    <div className="demo-notice" role="note">
      <FlaskConical size={15} />
      <span><strong>Synthetic preview.</strong> All values, alerts and scenarios are illustrative—not official Tunisia statistics or validated model results.</span>
    </div>
  );
}

export function Panel({
  title,
  children,
  action,
  className = '',
}: {
  title?: string;
  children: ReactNode;
  action?: ReactNode;
  className?: string;
}) {
  return (
    <section className={`panel ${className}`}>
      {(title || action) && (
        <div className="panel-heading">
          <div className="panel-title">{title} {title && <CircleHelp size={14} />}</div>
          {action}
        </div>
      )}
      {children}
    </section>
  );
}

export function Stat({
  label,
  value,
  subtitle,
  icon: Icon,
  tone = 'green',
  trend,
}: {
  label: string;
  value: string | number;
  subtitle: string;
  icon: LucideIcon;
  tone?: 'green' | 'red' | 'blue' | 'purple';
  trend?: 'up' | 'down' | 'neutral';
}) {
  return (
    <article className={`stat panel stat-${tone}`}>
      <div className={`stat-icon ${tone}`}>
        <Icon size={25} strokeWidth={2.2} />
      </div>

      <div className="stat-content">
        <span className="stat-label">{label}</span>
        <strong className="stat-value">{value}</strong>
        <span className={`stat-subtitle ${trend ? `trend-${trend}` : ''}`}>
          {subtitle}
        </span>
      </div>

      <svg className="stat-decoration" viewBox="0 0 110 42" aria-hidden="true">
        <path d="M0 32 L14 28 L28 31 L43 20 L56 24 L70 14 L85 19 L100 7 L110 10" />
      </svg>
    </article>
  );
}

export function ActionLink({ to, children }: { to: string; children: ReactNode }) {
  return <Link to={to} className="action-link">{children}<ArrowRight size={15} /></Link>;
}

export function Status({ children, tone = 'green' }: {
  children: ReactNode;
  tone?: 'green' | 'orange' | 'red' | 'blue';
}) {
  return <span className={`status status-${tone}`}>{children}</span>;
}

export function Loading() {
  return <div className="loading-state"><Database size={24} /> Loading local CSV data…</div>;
}

export function ErrorState({ error }: { error: unknown }) {
  return (
    <div className="error-state" role="alert">
      FastAPI is not responding. Start the backend on port 8000 and reload.
      <p>{error instanceof Error ? error.message : String(error)}</p>
    </div>
  );
}
