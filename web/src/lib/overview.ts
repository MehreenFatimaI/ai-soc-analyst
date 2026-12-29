import demoOverview from "@/data/demo-overview.json";

export type Severity = "low" | "medium" | "high" | "critical";

export interface Alert {
  rule_id: string;
  title: string;
  severity: Severity;
  technique: string;
  tactic: string;
  log_source: string;
  src_ip: string | null;
  users: string[];
  lines: string;
  reason: string;
  first_seen: string | null;
}

export interface Incident {
  id: string;
  severity: Severity;
  src_ips: string[];
  users: string[];
  tactics: string[];
  first_seen: string | null;
  last_seen: string | null;
  alerts: Alert[];
}

export interface TimelineBar {
  start: string;
  normal: number;
  suspicious: number;
}

export interface Overview {
  file_name: string;
  lines_read: number;
  lines_unreadable: number;
  log_sources: Record<string, number>;
  rules_triggered: number;
  rules_total: number;
  alert_count: number;
  period: { start: string; end: string } | null;
  timeline: TimelineBar[];
  tactics: { tactic: string; alerts: number }[];
  incidents: Incident[];
}

export function getOverview(): Overview {
  return demoOverview as Overview;
}

export function clockTime(timestamp: string | null): string {
  return timestamp ? timestamp.slice(11, 16) : "Unknown";
}

export function incidentSource(incident: Incident): string {
  return incident.src_ips.join(", ") || `user ${incident.users.join(", ") || "unknown"}`;
}
