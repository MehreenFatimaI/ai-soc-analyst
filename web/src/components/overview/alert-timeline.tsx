import { SeverityBadge } from "@/components/ui/severity-badge";
import { clockTime, type Incident } from "@/lib/overview";

export function AlertTimeline({ incident }: { incident: Incident }) {
  return (
    <ol>
      {incident.alerts.map((alert) => (
        <li key={`${alert.rule_id}-${alert.lines}`} className="group relative flex gap-3 pb-5 last:pb-0">
          <span className="absolute top-3 left-1 h-full w-px bg-line group-last:hidden" aria-hidden />
          <span className="relative mt-1.5 size-2.25 shrink-0 rounded-full bg-cyan" aria-hidden />
          <div className="min-w-0 flex-1">
            <p className="font-medium">{alert.title}</p>
            <p className="mt-0.5 font-mono text-xs text-muted">
              {clockTime(alert.first_seen)} · lines {alert.lines}
            </p>
          </div>
          <div className="shrink-0">
            <SeverityBadge severity={alert.severity} />
          </div>
        </li>
      ))}
    </ol>
  );
}
