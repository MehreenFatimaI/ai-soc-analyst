"use client";

import { ChevronDown } from "lucide-react";
import { Fragment, useId, useState } from "react";
import { DataTable } from "@/components/ui/data-table";
import { SeverityBadge } from "@/components/ui/severity-badge";
import { type Alert, clockTime, getRuleGuide, type Incident, mostSevereAlert } from "@/lib/overview";

const HEADINGS = ["Rule", "Finds", "Time", "Log lines", "Severity", "MITRE ATT&CK"];

function AlertAnswer({ alert }: { alert: Alert }) {
  const guide = getRuleGuide(alert.rule_id);

  return (
    <div className="sticky left-0 grid w-[100cqw] gap-x-10 gap-y-6 bg-mist p-4 text-base @2xl:p-6 @3xl:grid-cols-2">
      <div className="min-w-0">
        <h4 className="font-semibold">What happened</h4>
        <p className="mt-1.5 wrap-anywhere">{alert.reason}.</p>
        {guide && <p className="mt-1.5 text-slate">{guide.meaning}</p>}
        <h4 className="mt-5 font-semibold">Proof from the log</h4>
        <ol className="mt-2 divide-y divide-rule rounded-xl border border-rule bg-white">
          {alert.evidence.map(({ line, text }) => (
            <li key={line} className="flex gap-3 px-3 py-2 font-mono text-xs leading-5">
              <span className="w-8 shrink-0 text-right text-ocean">{line}</span>
              <span className="min-w-0 wrap-anywhere">{text}</span>
            </li>
          ))}
        </ol>
      </div>
      {guide && (
        <div>
          <h4 className="font-semibold">What to do</h4>
          <ol className="mt-2 space-y-3">
            {guide.steps.map((step, index) => (
              <li key={step} className="flex gap-3">
                <span className="grid size-6 shrink-0 place-items-center rounded-full bg-navy text-sm font-semibold text-white">
                  {index + 1}
                </span>
                {step}
              </li>
            ))}
          </ol>
          <p className="mt-5 border-t border-rule pt-4 text-slate">
            Still not sure? Soon you can log in and ask the AI analyst about this alert.
          </p>
        </div>
      )}
    </div>
  );
}

export function AlertTable({ incident }: { incident: Incident }) {
  const [open, setOpen] = useState<Alert | undefined>(() => mostSevereAlert(incident));
  const id = useId();

  return (
    <DataTable headings={HEADINGS}>
      {incident.alerts.map((alert, index) => {
        const isOpen = alert === open;
        const answerId = `${id}-${index}`;
        return (
          <Fragment key={answerId}>
            <tr
              onClick={() => setOpen(isOpen ? undefined : alert)}
              className={`cursor-pointer transition-colors ${isOpen ? "bg-sky" : "hover:bg-mist"}`}
            >
              <td>
                <button
                  type="button"
                  aria-expanded={isOpen}
                  aria-controls={answerId}
                  aria-label={`${alert.rule_id}, ${alert.title}`}
                  className="flex cursor-pointer items-center gap-2 font-mono text-ocean"
                >
                  <ChevronDown className={`size-4 transition-transform ${isOpen ? "rotate-180" : ""}`} aria-hidden />
                  {alert.rule_id}
                </button>
              </td>
              <td>{alert.title}</td>
              <td className="font-mono">{clockTime(alert.first_seen)}</td>
              <td className="font-mono whitespace-nowrap">{alert.lines}</td>
              <td>
                <SeverityBadge severity={alert.severity} />
              </td>
              <td className="font-mono">{alert.technique}</td>
            </tr>
            <tr id={answerId} hidden={!isOpen}>
              <td colSpan={HEADINGS.length} className="p-0!">
                <AlertAnswer alert={alert} />
              </td>
            </tr>
          </Fragment>
        );
      })}
    </DataTable>
  );
}
