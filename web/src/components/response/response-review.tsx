"use client";

import { Check, Download, X } from "lucide-react";
import { useCallback, useState } from "react";
import { formatDate } from "@/components/history/history-list";
import { LoadError } from "@/components/history/member-page";
import { SavedFileView } from "@/components/history/saved-file-view";
import { SeverityBadge } from "@/components/ui/severity-badge";
import { saveFile } from "@/lib/download";
import { getAnalysis } from "@/lib/history";
import type { ResponseAction, ResponsePlan, RuleFormat } from "@/lib/overview";
import {
  buildRules,
  type Decision,
  deleteDecision,
  describeAction,
  loadDecisions,
  RULE_FORMATS,
  type SavedDecision,
  saveDecision,
} from "@/lib/response";
import { useRemote } from "@/lib/use-remote";

const BUTTON =
  "inline-flex h-11 cursor-pointer items-center justify-center gap-2 rounded-full px-5 font-semibold disabled:cursor-default disabled:opacity-60";

interface ActionCardProps {
  action: ResponseAction;
  format: RuleFormat;
  saved?: SavedDecision;
  onDecide: (decision: Decision) => Promise<void>;
  onUndo: () => Promise<void>;
}

function ActionCard({ action, format, saved, onDecide, onUndo }: ActionCardProps) {
  const [isBusy, setIsBusy] = useState(false);
  const [error, setError] = useState<string>();
  const name = describeAction(action);

  async function run(change: () => Promise<void>) {
    setIsBusy(true);
    setError(undefined);
    try {
      await change();
    } catch (reason) {
      setError((reason as Error).message);
    } finally {
      setIsBusy(false);
    }
  }

  return (
    <li className="rounded-2xl border border-rule p-5 sm:p-6">
      <div className="flex flex-wrap items-center gap-3">
        <h3 className="text-xl font-semibold wrap-anywhere">{name}</h3>
        <SeverityBadge severity={action.severity} />
      </div>
      <p className="mt-1 wrap-anywhere text-slate">
        {action.incident_id}, {action.reason}
      </p>
      <pre className="mt-4 rounded-xl bg-navy px-4 py-3 font-mono text-sm wrap-anywhere whitespace-pre-wrap text-white">
        {action.rules[format]}
      </pre>
      <div className="mt-4 flex flex-wrap items-center gap-3">
        <p role="status" className="font-semibold empty:hidden">
          {saved && `${saved.decision === "approved" ? "Approved" : "Rejected"} on ${formatDate(saved.decided_at)}`}
        </p>
        {saved ? (
          <button
            type="button"
            disabled={isBusy}
            aria-label={`Undo the decision: ${name}`}
            onClick={() => void run(onUndo)}
            className="h-11 cursor-pointer rounded-md px-2 font-semibold text-ocean underline"
          >
            Undo
          </button>
        ) : (
          <>
            <button
              type="button"
              disabled={isBusy}
              aria-label={`Approve: ${name}`}
              onClick={() => void run(() => onDecide("approved"))}
              className={`${BUTTON} bg-navy text-white hover:bg-ocean`}
            >
              <Check className="size-4" aria-hidden />
              Approve
            </button>
            <button
              type="button"
              disabled={isBusy}
              aria-label={`Reject: ${name}`}
              onClick={() => void run(() => onDecide("rejected"))}
              className={`${BUTTON} border border-rule hover:bg-mist`}
            >
              <X className="size-4" aria-hidden />
              Reject
            </button>
          </>
        )}
      </div>
      <p role="alert" className="mt-3 font-medium text-danger empty:hidden">
        {error}
      </p>
    </li>
  );
}

interface ActionListProps {
  analysisId: string;
  plan: ResponsePlan;
  initialDecisions: SavedDecision[];
}

function ActionList({ analysisId, plan, initialDecisions }: ActionListProps) {
  const [decisions, setDecisions] = useState(initialDecisions);
  const [format, setFormat] = useState<RuleFormat>("iptables");
  const decisionOn = (key: string) => decisions.find(({ action }) => action === key);
  const approved = plan.actions.filter(({ key }) => decisionOn(key)?.decision === "approved");
  const waiting = plan.actions.filter(({ key }) => !decisionOn(key)).length;

  if (!plan.actions.length) {
    return <p className="mt-8 rounded-2xl bg-mist p-6">No address or account needs to be blocked for this file.</p>;
  }
  return (
    <>
      <div className="mt-8 mb-6 flex flex-wrap items-end justify-between gap-5">
        <p className="text-lg">
          <strong>{waiting}</strong> waiting, <strong>{approved.length}</strong> approved,{" "}
          <strong>{plan.actions.length - waiting - approved.length}</strong> rejected
        </p>
        <div className="flex flex-wrap items-end gap-4">
          <label>
            <span className="mb-1 block font-semibold">Rule format</span>
            <select
              value={format}
              onChange={(event) => setFormat(event.target.value as RuleFormat)}
              className="h-11 rounded-lg border border-rule bg-white px-3"
            >
              {Object.entries(RULE_FORMATS).map(([name, { label }]) => (
                <option key={name} value={name}>
                  {label}
                </option>
              ))}
            </select>
          </label>
          <button
            type="button"
            disabled={!approved.length}
            onClick={() => saveFile(new Blob([buildRules(approved, format)]), RULE_FORMATS[format].fileName)}
            className={`${BUTTON} bg-navy text-white enabled:hover:bg-ocean`}
          >
            <Download className="size-4" aria-hidden />
            Download approved rules
          </button>
        </div>
      </div>
      <ul className="space-y-5">
        {plan.actions.map((action) => (
          <ActionCard
            key={action.key}
            action={action}
            format={format}
            saved={decisionOn(action.key)}
            onDecide={async (decision) => {
              const saved = await saveDecision(analysisId, action.key, decision);
              setDecisions((current) => [...current, saved]);
            }}
            onUndo={async () => {
              await deleteDecision(analysisId, action.key);
              setDecisions((current) => current.filter((item) => item.action !== action.key));
            }}
          />
        ))}
      </ul>
    </>
  );
}

function FileResponse({ id }: { id: string }) {
  const load = useCallback(() => Promise.all([getAnalysis(id), loadDecisions(id)]), [id]);
  const { data, error, reload } = useRemote(load);

  if (error) return <LoadError message={error} onRetry={reload} />;
  if (!data) return <p role="status">Loading this file</p>;
  const [{ file_name, created_at, result }, decisions] = data;
  return (
    <div className="mx-auto max-w-7xl">
      <h1 className="text-3xl font-bold">Response review</h1>
      <p className="mt-1 wrap-anywhere text-slate">
        {file_name}, checked {formatDate(created_at)}
      </p>
      <p className="mt-4 max-w-3xl">
        Approve or reject each suggested action. TraceWard AI never runs a rule: download the approved ones, check them
        and apply them yourself. Make sure that no address is your own.
      </p>
      {result.response ? (
        <>
          <ActionList analysisId={id} plan={result.response} initialDecisions={decisions} />
          {result.response.notes.length > 0 && (
            <section className="mt-10">
              <h2 className="text-2xl font-semibold">Check by hand</h2>
              <ul className="mt-3 list-disc space-y-2 pl-5">
                {result.response.notes.map((note) => (
                  <li key={note} className="wrap-anywhere">
                    {note}
                  </li>
                ))}
              </ul>
            </section>
          )}
        </>
      ) : (
        <p className="mt-8 rounded-2xl bg-mist p-6">
          This file was checked before response review existed. Analyze it again to get suggested actions.
        </p>
      )}
    </div>
  );
}

export function ResponseReview() {
  return (
    <SavedFileView
      title="Response review"
      emptyText="No files yet. Check your first log to get suggested actions to approve or reject."
    >
      {(id) => <FileResponse id={id} />}
    </SavedFileView>
  );
}
