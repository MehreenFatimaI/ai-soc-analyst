import { SeverityBadge } from "@/components/ui/severity-badge";
import { clockTime, type Incident, incidentSource } from "@/lib/overview";

interface IncidentListProps {
  incidents: Incident[];
  selected?: Incident;
  onSelect: (id: string) => void;
}

export function IncidentList({ incidents, selected, onSelect }: IncidentListProps) {
  if (!incidents.length) {
    return <p className="py-4 text-slate">No incident matches these filters.</p>;
  }
  return (
    <ul className="divide-y divide-rule border-y border-rule">
      {incidents.map((incident) => (
        <li key={incident.id}>
          <button
            type="button"
            aria-pressed={incident === selected}
            onClick={() => onSelect(incident.id)}
            className="w-full cursor-pointer px-4 py-4 text-left transition-colors hover:bg-mist aria-pressed:bg-sky"
          >
            <span className="flex items-center justify-between gap-3">
              <span className="font-semibold">{incidentSource(incident)}</span>
              <SeverityBadge severity={incident.severity} />
            </span>
            <span className="mt-1 block text-slate">
              {incident.id}, {incident.alerts.length} {incident.alerts.length === 1 ? "alert" : "alerts"}, last at{" "}
              {clockTime(incident.last_seen)}
            </span>
          </button>
        </li>
      ))}
    </ul>
  );
}
