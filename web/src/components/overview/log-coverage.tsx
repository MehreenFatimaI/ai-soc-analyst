import { Panel } from "@/components/ui/panel";
import type { Overview } from "@/lib/overview";

const ARC = "M 20 100 A 80 80 0 0 1 180 100";

export function LogCoverage({ overview }: { overview: Overview }) {
  const total = overview.lines_read + overview.lines_unreadable;
  const percent = total ? Math.floor((overview.lines_read / total) * 100) : 0;
  const facts = [
    ["Lines read", overview.lines_read.toLocaleString("en")],
    ["Unreadable lines", overview.lines_unreadable.toLocaleString("en")],
    ["Log types", Object.keys(overview.log_sources).join(", ") || "None"],
    ["Rules triggered", `${overview.rules_triggered} of ${overview.rules_total}`],
  ];

  return (
    <Panel title="Log coverage" description="How much of the file could be read">
      <div className="relative mx-auto max-w-56">
        <svg viewBox="0 0 200 108" fill="none" strokeWidth="12" strokeLinecap="round" aria-hidden>
          <path d={ARC} className="stroke-chart-normal/25" />
          {percent > 0 && (
            <path d={ARC} pathLength={100} strokeDasharray={`${percent} 200`} className="stroke-chart-normal" />
          )}
        </svg>
        <p className="absolute inset-x-0 bottom-0 text-center text-4xl font-semibold">{percent}%</p>
      </div>
      <dl className="mt-4 divide-y divide-line">
        {facts.map(([label, value]) => (
          <div key={label} className="flex justify-between gap-3 py-2">
            <dt className="text-muted">{label}</dt>
            <dd className="font-medium">{value}</dd>
          </div>
        ))}
      </dl>
      <p className="mt-2 text-xs text-muted">A clean result does not prove that the server is safe.</p>
    </Panel>
  );
}
