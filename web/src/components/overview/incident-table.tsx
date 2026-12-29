import { SeverityBadge } from "@/components/ui/severity-badge";
import { clockTime, type Incident, incidentSource } from "@/lib/overview";

interface IncidentTableProps {
  incidents: Incident[];
  selectedId?: string;
  onSelect: (id: string) => void;
}

export function IncidentTable({ incidents, selectedId, onSelect }: IncidentTableProps) {
  if (!incidents.length) {
    return <p className="py-6 text-center text-muted">No incident matches these filters.</p>;
  }
  return (
    <div className="overflow-x-auto">
      <table className="w-full min-w-130 text-left">
        <thead className="text-xs text-muted">
          <tr>
            {["Incident", "Source", "Attack stages", "Severity", "Last event"].map((heading) => (
              <th key={heading} className="px-2 pb-2 font-medium">
                {heading}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {incidents.map((incident) => (
            <tr key={incident.id} className={`border-t border-line ${incident.id === selectedId ? "bg-cyan/10" : ""}`}>
              <td className="px-2 py-3">
                <button
                  type="button"
                  aria-pressed={incident.id === selectedId}
                  onClick={() => onSelect(incident.id)}
                  className="cursor-pointer font-mono whitespace-nowrap text-cyan hover:underline"
                >
                  {incident.id}
                </button>
              </td>
              <td className="px-2 py-3 font-mono whitespace-nowrap">{incidentSource(incident)}</td>
              <td className="px-2 py-3 text-muted">{incident.tactics.join(", ")}</td>
              <td className="px-2 py-3">
                <SeverityBadge severity={incident.severity} />
              </td>
              <td className="px-2 py-3 font-mono">{clockTime(incident.last_seen)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
