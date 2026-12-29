interface PanelProps {
  title: string;
  description?: string;
  aside?: React.ReactNode;
  className?: string;
  children: React.ReactNode;
}

export function Panel({ title, description, aside, className = "", children }: PanelProps) {
  return (
    <section className={`min-w-0 rounded-xl border border-line bg-panel p-4 ${className}`}>
      <header className="mb-4 flex items-start justify-between gap-3">
        <div>
          <h2 className="font-semibold">{title}</h2>
          {description && <p className="mt-0.5 text-xs text-muted">{description}</p>}
        </div>
        {aside}
      </header>
      {children}
    </section>
  );
}
