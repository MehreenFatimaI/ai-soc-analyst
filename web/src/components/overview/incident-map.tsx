import { Globe, type LucideIcon, Server, ShieldAlert, User } from "lucide-react";
import type { Alert, Incident, Severity } from "@/lib/overview";
import { incidentSource } from "@/lib/overview";

interface MapNode {
  id: string;
  label: string;
  detail?: string;
  icon: LucideIcon;
  severity?: Severity;
}

interface MapLink {
  from: string;
  to: string;
  severity: Severity;
}

const WIDTH = 640;
const ROW_HEIGHT = 74;
const COLUMN_X = [90, 320, 550];
const NODE_RADIUS = 19;

const NODE_COLOR: Record<Severity, string> = {
  critical: "text-critical",
  high: "text-high",
  medium: "text-cyan",
  low: "text-muted",
};

function alertTargets(alert: Alert): MapNode[] {
  if (alert.users.length) {
    return alert.users.map((user) => ({ id: `user:${user}`, label: user, detail: "Account", icon: User }));
  }
  const label = alert.log_source === "web" ? "Web server" : "Login service";
  return [{ id: `service:${label}`, label, icon: Server }];
}

function buildMap(incident: Incident): { columns: MapNode[][]; links: MapLink[] } {
  const sources = incident.src_ips.map((ip) => ({ id: ip, label: ip, detail: "Source IP", icon: Globe }));
  const alerts = incident.alerts.map((alert, index) => ({
    id: `alert:${index}`,
    label: alert.title,
    detail: `${alert.rule_id} · ${alert.technique}`,
    icon: ShieldAlert,
    severity: alert.severity,
  }));
  const targets = new Map(incident.alerts.flatMap(alertTargets).map((target) => [target.id, target]));
  const links = incident.alerts.flatMap((alert, index) => {
    const id = `alert:${index}`;
    const toTargets = alertTargets(alert).map((target) => ({ from: id, to: target.id, severity: alert.severity }));
    return alert.src_ip ? [{ from: alert.src_ip, to: id, severity: alert.severity }, ...toTargets] : toTargets;
  });
  return { columns: [sources, alerts, [...targets.values()]], links };
}

export function IncidentMap({ incident }: { incident: Incident }) {
  const { columns, links } = buildMap(incident);
  const height = Math.max(4, ...columns.map((column) => column.length)) * ROW_HEIGHT;
  const nodes = columns.flatMap((column, columnIndex) =>
    column.map((node, row) => ({
      ...node,
      x: COLUMN_X[columnIndex],
      y: (height * (row + 0.5)) / column.length - 10,
    })),
  );
  const positions = new Map(nodes.map((node) => [node.id, node]));

  return (
    <div className="overflow-x-auto">
      <svg
        viewBox={`0 0 ${WIDTH} ${height}`}
        className="mx-auto max-h-96 w-full min-w-120"
        role="img"
        aria-label={`Links between ${incidentSource(incident)}, ${incident.alerts.length} alerts and their targets`}
      >
        {links.map(({ from, to, severity }) => {
          const start = positions.get(from);
          const end = positions.get(to);
          if (!start || !end) return null;
          const middle = (start.x + end.x) / 2;
          return (
            <path
              key={`${from}-${to}`}
              d={`M${start.x} ${start.y}C${middle} ${start.y} ${middle} ${end.y} ${end.x} ${end.y}`}
              className={NODE_COLOR[severity]}
              fill="none"
              stroke="currentColor"
              strokeOpacity={0.6}
              strokeWidth={1.5}
            />
          );
        })}
        {nodes.map(({ id, label, detail, icon: Icon, severity, x, y }) => (
          <g key={id} className={severity ? NODE_COLOR[severity] : "text-cyan"}>
            <circle cx={x} cy={y} r={NODE_RADIUS} className="fill-canvas" stroke="currentColor" strokeWidth={1.5} />
            <circle cx={x} cy={y} r={NODE_RADIUS} fill="currentColor" fillOpacity={0.18} />
            <Icon x={x - 8} y={y - 8} width={16} height={16} aria-hidden />
            <text x={x} y={y + 32} textAnchor="middle" className="fill-ink text-[11px] font-medium">
              {label}
            </text>
            <text x={x} y={y + 44} textAnchor="middle" className="fill-muted text-[10px]">
              {detail}
            </text>
          </g>
        ))}
      </svg>
    </div>
  );
}
