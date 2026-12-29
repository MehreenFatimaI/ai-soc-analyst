import { Check } from "lucide-react";
import { SeverityBadge } from "@/components/ui/severity-badge";
import { type Incident, incidentSource } from "@/lib/overview";

const LOG_LINES = [
  { number: 32, text: "10:10:07 sshd: Failed password for ali from 198.51.100.23" },
  { number: 33, text: "10:10:08 sshd: Failed password for ali from 198.51.100.23" },
  { number: 34, text: "10:10:12 sshd: Accepted password for ali from 198.51.100.23" },
  { number: 35, text: "10:11:30 sudo: ali : USER=root ; COMMAND=/bin/bash" },
  { number: 36, text: "10:12:02 sudo: ali : USER=root ; COMMAND=useradd support" },
  { number: 37, text: "10:12:10 sudo: ali : USER=root ; COMMAND=usermod -aG sudo support" },
  { number: 38, text: "11:00:00 sshd: Accepted publickey for deploy from 10.0.0.4", isNormal: true },
];

const LINK_ROWS = [12, 37, 62, 87];

function delay(seconds: number) {
  return { animationDelay: `${seconds}s` };
}

function RawLog() {
  return (
    <div className="min-w-0 p-4 sm:p-6">
      <p className="mb-4 font-medium text-muted">attack_scenario.log</p>
      <ol className="space-y-1.5 font-mono text-xs">
        {LOG_LINES.map(({ number, text, isNormal }, index) => (
          <li key={number} className="animate-rise" style={delay(0.3 + index * 0.12)}>
            <span
              className={`flex gap-3 rounded-md px-2 py-1.5 ${isNormal ? "text-muted" : "animate-flag bg-critical/15"}`}
              style={delay(1.4 + index * 0.08)}
            >
              <span className="text-muted">{number}</span>
              <span className="truncate">{text}</span>
            </span>
          </li>
        ))}
      </ol>
    </div>
  );
}

function Links() {
  return (
    <svg
      viewBox="0 0 100 100"
      preserveAspectRatio="none"
      className="hidden h-full w-full lg:block"
      fill="none"
      aria-hidden
    >
      {LINK_ROWS.map((row, index) => (
        <path
          key={row}
          d={`M0 ${row}C50 ${row} 50 50 100 50`}
          pathLength={1}
          strokeDasharray={1}
          vectorEffect="non-scaling-stroke"
          className="animate-trace stroke-cyan/70"
          strokeWidth={1.5}
          style={delay(2 + index * 0.12)}
        />
      ))}
    </svg>
  );
}

function IncidentCard({ incident }: { incident: Incident }) {
  return (
    <div className="m-4 animate-rise rounded-2xl border border-line bg-panel p-4 sm:m-6 sm:p-5" style={delay(2.7)}>
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="font-mono text-cyan">{incident.id}</p>
          <p className="mt-1 text-lg font-semibold">One attack from {incidentSource(incident)}</p>
        </div>
        <SeverityBadge severity={incident.severity} />
      </div>
      <ul className="mt-4 space-y-2.5">
        {incident.alerts.map((alert) => (
          <li key={alert.rule_id} className="flex justify-between gap-4">
            <span>{alert.title}</span>
            <span className="shrink-0 font-mono text-xs leading-5 text-muted">
              {alert.lines.includes("-") ? "lines" : "line"} {alert.lines}
            </span>
          </li>
        ))}
      </ul>
      <p className="mt-5 flex items-center gap-2 border-t border-line pt-4 text-muted">
        <Check className="size-4 shrink-0 text-teal" aria-hidden />
        Block this address? Waiting for your approval.
      </p>
    </div>
  );
}

export function HeroPreview({ incident }: { incident: Incident }) {
  return (
    <div
      data-surface="dark"
      className="grid grid-cols-1 items-center overflow-hidden rounded-3xl bg-canvas text-ink shadow-2xl shadow-navy/30 lg:grid-cols-[1.15fr_5rem_1fr]"
    >
      <RawLog />
      <Links />
      <IncidentCard incident={incident} />
    </div>
  );
}
