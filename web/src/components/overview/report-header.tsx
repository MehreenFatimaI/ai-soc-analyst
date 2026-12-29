import type { Overview } from "@/lib/overview";

function Summary({ overview }: { overview: Overview }) {
  const facts: [string, number][] = [
    ["Incidents", overview.incidents.length],
    ["Alerts", overview.alert_count],
    ["Lines read", overview.lines_read],
    ["Unreadable lines", overview.lines_unreadable],
  ];
  return (
    <dl className="flex flex-wrap gap-x-12 gap-y-5">
      {facts.map(([label, value]) => (
        <div key={label} className="flex flex-col-reverse">
          <dt className="text-slate">{label}</dt>
          <dd className="text-3xl font-semibold">{value.toLocaleString("en")}</dd>
        </div>
      ))}
    </dl>
  );
}

interface ReportHeaderProps {
  overview: Overview;
  title: string;
  description: string;
}

export function ReportHeader({ overview, title, description }: ReportHeaderProps) {
  return (
    <header className="flex flex-wrap items-end justify-between gap-x-12 gap-y-6">
      <div className="min-w-0">
        <h1 className="text-3xl font-bold wrap-anywhere">{title}</h1>
        <p className="mt-1 wrap-anywhere text-slate">{description}</p>
      </div>
      <Summary overview={overview} />
    </header>
  );
}
