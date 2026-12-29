import { BellRing, type LucideIcon, OctagonAlert, ScrollText, TriangleAlert } from "lucide-react";
import type { Overview, Severity } from "@/lib/overview";

function countIncidents(overview: Overview, severity: Severity): number {
  return overview.incidents.filter((incident) => incident.severity === severity).length;
}

export function KeyFigures({ overview }: { overview: Overview }) {
  const figures: { label: string; value: number; note: string; icon: LucideIcon; color: string }[] = [
    { label: "Log lines", value: overview.lines_read, note: "Read and checked", icon: ScrollText, color: "text-cyan" },
    {
      label: "Critical incidents",
      value: countIncidents(overview, "critical"),
      note: "Review first",
      icon: OctagonAlert,
      color: "text-critical",
    },
    {
      label: "High incidents",
      value: countIncidents(overview, "high"),
      note: "Review next",
      icon: TriangleAlert,
      color: "text-high",
    },
    { label: "Alerts", value: overview.alert_count, note: "Grouped into incidents", icon: BellRing, color: "text-cyan" },
  ];

  return (
    <dl className="grid grid-cols-2 gap-3 lg:grid-cols-4">
      {figures.map(({ label, value, note, icon: Icon, color }) => (
        <div key={label} className="rounded-xl border border-line bg-panel p-4">
          <dt className="flex items-center gap-2 text-muted">
            <Icon className={`size-4 shrink-0 ${color}`} aria-hidden />
            {label}
          </dt>
          <dd className="mt-4 text-3xl font-semibold">{value.toLocaleString("en")}</dd>
          <dd className="mt-1 text-xs text-muted">{note}</dd>
        </div>
      ))}
    </dl>
  );
}
