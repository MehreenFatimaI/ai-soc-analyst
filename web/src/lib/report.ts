import type { Overview } from "./overview";

const CSV_HEADINGS = [
  "Incident",
  "Alert",
  "Rule",
  "Severity",
  "Technique",
  "Tactic",
  "Source IP",
  "Accounts",
  "First seen",
  "Log lines",
  "Reason",
];

/** Text from a log can start like a formula, which a spreadsheet would run. A leading quote stops that. */
function csvCell(value: string | null): string {
  const text = value ?? "";
  const safe = /^[=+\-@\t\r]/.test(text) ? `'${text}` : text;
  return `"${safe.replaceAll('"', '""')}"`;
}

/** One row per alert, for a spreadsheet. */
export function buildCsv({ incidents }: Overview): string {
  const rows = incidents.flatMap(({ id, alerts }) =>
    alerts.map((alert) => [
      id,
      alert.title,
      alert.rule_id,
      alert.severity,
      alert.technique,
      alert.tactic,
      alert.src_ip,
      alert.users.join(", "),
      alert.first_seen,
      alert.lines,
      alert.reason,
    ]),
  );
  return [CSV_HEADINGS, ...rows].map((row) => row.map(csvCell).join(",")).join("\r\n");
}
