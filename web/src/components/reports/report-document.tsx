import { StepList } from "@/components/assistant/step-list";
import { formatDate } from "@/components/history/history-list";
import { BrandMark, Wordmark } from "@/components/shell/brand";
import { SeverityBadge } from "@/components/ui/severity-badge";
import { modelLabel, type Review } from "@/lib/assistant";
import type { SavedAnalysis } from "@/lib/history";
import { type Alert, getRuleGuide, type Incident, type ResponsePlan } from "@/lib/overview";
import { describeAction, type SavedDecision } from "@/lib/response";

const HEADING = "text-2xl font-semibold break-after-avoid";

function logTime(timestamp: string | null): string {
  return timestamp ? timestamp.slice(0, 19).replace("T", " ") : "Unknown";
}

function count(amount: number, noun: string): string {
  return `${amount.toLocaleString("en")} ${noun}${amount === 1 ? "" : "s"}`;
}

function Facts({ facts }: { facts: [string, string][] }) {
  return (
    <dl className="grid gap-x-8 gap-y-3 sm:grid-cols-2 print:grid-cols-2">
      {facts.map(([label, value]) => (
        <div key={label}>
          <dt className="text-sm text-slate">{label}</dt>
          <dd className="font-medium wrap-anywhere">{value}</dd>
        </div>
      ))}
    </dl>
  );
}

function AlertDetails({ alert }: { alert: Alert }) {
  const guide = getRuleGuide(alert.rule_id);
  return (
    <li className="border-t border-rule pt-5">
      <div className="flex flex-wrap items-center gap-3 break-after-avoid">
        <h4 className="text-lg font-semibold">{alert.title}</h4>
        <SeverityBadge severity={alert.severity} />
      </div>
      <p className="text-sm text-slate">
        Rule {alert.rule_id}, {alert.tactic} ({alert.technique}), log lines {alert.lines}
      </p>
      <p className="mt-2 wrap-anywhere">{alert.reason}</p>
      <ul className="mt-3 space-y-1 rounded-lg border border-rule p-3 font-mono text-xs break-inside-avoid">
        {alert.evidence.map(({ line, text }) => (
          <li key={line} className="wrap-anywhere">
            {line}: {text}
          </li>
        ))}
      </ul>
      {guide && (
        <div className="mt-4 break-inside-avoid">
          <h5 className="font-semibold">What to do</h5>
          <StepList steps={guide.steps} />
        </div>
      )}
    </li>
  );
}

function IncidentDetails({ incident }: { incident: Incident }) {
  return (
    <section className="space-y-5">
      <div className="flex flex-wrap items-center gap-3 break-after-avoid">
        <h3 className="text-xl font-semibold">{incident.id}</h3>
        <SeverityBadge severity={incident.severity} />
      </div>
      <Facts
        facts={[
          ["Source addresses", incident.src_ips.join(", ") || "None"],
          ["Accounts", incident.users.join(", ") || "None"],
          ["Attack stages", incident.tactics.join(", ")],
          ["Seen", `${logTime(incident.first_seen)} to ${logTime(incident.last_seen)}`],
        ]}
      />
      <ul className="space-y-6">
        {incident.alerts.map((alert) => (
          <AlertDetails key={`${alert.rule_id} ${alert.lines}`} alert={alert} />
        ))}
      </ul>
    </section>
  );
}

function ResponseTable({ plan, decisions }: { plan: ResponsePlan; decisions?: SavedDecision[] }) {
  function statusOf(key: string): string {
    if (!decisions) return "Could not be loaded";
    const saved = decisions.find(({ action }) => action === key);
    if (!saved) return "Waiting for a decision";
    return `${saved.decision === "approved" ? "Approved" : "Rejected"} on ${formatDate(saved.decided_at)}`;
  }

  return (
    <table className="mt-4 w-full text-left [&_td]:py-2 [&_td]:pr-4 [&_th]:py-2 [&_th]:pr-4">
      <thead className="border-b-2 border-navy">
        <tr>
          <th>Action</th>
          <th>Incident</th>
          <th>Decision</th>
        </tr>
      </thead>
      <tbody className="divide-y divide-rule border-b border-rule">
        {plan.actions.map((action) => (
          <tr key={action.key} className="break-inside-avoid">
            <td className="wrap-anywhere">{describeAction(action)}</td>
            <td>{action.incident_id}</td>
            <td>{statusOf(action.key)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

export interface ReportData {
  analysis: SavedAnalysis;
  /** Missing when they could not be loaded. */
  reviews?: Record<string, Review>;
  decisions?: SavedDecision[];
}

export function ReportDocument({ analysis, reviews, decisions }: ReportData) {
  const { result } = analysis;
  const opinions = Object.entries(reviews ?? {});

  return (
    <article className="mx-auto max-w-4xl space-y-10 border border-rule p-6 sm:p-10 print:max-w-none print:border-0 print:p-0 print:text-sm print:[print-color-adjust:exact]">
      <header className="space-y-6">
        <div className="flex items-center gap-3 border-b-2 border-navy pb-4">
          <BrandMark surface="light" />
          <Wordmark surface="light" />
        </div>
        <h1 className="text-3xl font-bold">Incident report</h1>
        <Facts
          facts={[
            ["Log file", analysis.file_name],
            ["Checked", formatDate(analysis.created_at)],
            ["Time covered", result.period ? `${logTime(result.period.start)} to ${logTime(result.period.end)}` : "Unknown"],
            ["Lines", `${result.lines_read.toLocaleString("en")} read, ${result.lines_unreadable.toLocaleString("en")} unreadable`],
          ]}
        />
      </header>
      <section>
        <h2 className={HEADING}>Summary</h2>
        <p className="mt-3">
          {result.incidents.length
            ? `The rules found ${count(result.incidents.length, "incident")} with ${count(result.alert_count, "alert")}. The highest severity is ${result.incidents[0].severity}.`
            : "The rules found no attacks in this file."}
        </p>
        {!reviews && <p className="mt-2 text-slate">The AI reviews could not be loaded, so they are not in this report.</p>}
      </section>
      {opinions.length > 0 && (
        <section>
          <h2 className={HEADING}>What the AI models say</h2>
          <p className="mt-1 text-slate">AI can be wrong. The rule results below are the evidence.</p>
          <dl className="mt-3 space-y-3">
            {opinions.map(([model, { summary }]) => (
              <div key={model}>
                <dt className="font-semibold">{modelLabel(model)}</dt>
                <dd className="wrap-anywhere">{summary}</dd>
              </div>
            ))}
          </dl>
        </section>
      )}
      {!!result.response?.actions.length && (
        <section>
          <h2 className={HEADING}>Response</h2>
          <p className="mt-1 text-slate">Approved actions are applied by a person, not by TraceWard AI.</p>
          <ResponseTable plan={result.response} decisions={decisions} />
        </section>
      )}
      {result.incidents.length > 0 && (
        <section className="space-y-10">
          <h2 className={HEADING}>Incidents</h2>
          {result.incidents.map((incident) => (
            <IncidentDetails key={incident.id} incident={incident} />
          ))}
        </section>
      )}
    </article>
  );
}
