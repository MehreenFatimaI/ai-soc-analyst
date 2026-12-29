"use client";

import { LoaderCircle } from "lucide-react";
import { useId, useMemo, useState } from "react";
import { ActivityCard, RuleResult } from "@/components/analyze/log-result";
import { SeverityBadge } from "@/components/ui/severity-badge";
import {
  type AiModel,
  type Finding,
  MAX_REVIEWED_ALERTS,
  type NumberedAlert,
  numberAlerts,
  VERDICTS,
} from "@/lib/assistant";
import type { Alert, Overview } from "@/lib/overview";
import { AlertBot } from "./alert-bot";
import { FindingsTable } from "./findings-table";
import { StepList } from "./step-list";
import { type ReviewState, useReviews } from "./use-reviews";

const COMPARE = "compare";
const RULES = "rules";
const BUTTON =
  "inline-flex h-11 cursor-pointer items-center rounded-full bg-navy px-6 font-semibold text-white hover:bg-ocean";

function findingOf(state: ReviewState, alertId: string): Finding | undefined {
  return state.status === "done" ? state.review.findings.find(({ alert_id }) => alert_id === alertId) : undefined;
}

function Opinion({ state, alertId }: { state: ReviewState; alertId: string }) {
  const finding = findingOf(state, alertId);
  if (finding) {
    return (
      <>
        <SeverityBadge severity={finding.severity} />
        <span className="mt-1 block text-slate">{VERDICTS[finding.verdict]}</span>
      </>
    );
  }
  if (state.status === "loading") return <LoaderCircle className="size-5 animate-spin" aria-label="Checking" />;
  return <span className="text-slate">{state.status === "failed" ? "Failed" : "Not checked"}</span>;
}

function ModelNote({ label, finding }: { label: string; finding: Finding }) {
  return (
    <div className="rounded-2xl border border-rule bg-white p-4 sm:p-5">
      <h4 className="font-semibold">{label} says</h4>
      <p className="mt-1.5 wrap-anywhere">{finding.reason}</p>
      {finding.steps.length > 0 && <StepList steps={finding.steps} />}
    </div>
  );
}

function Agreement({ alerts, states }: { alerts: NumberedAlert[]; states: ReviewState[] }) {
  const done = states.filter(({ status }) => status === "done");
  if (done.length < 2) return null;
  const reviewed = alerts.slice(0, MAX_REVIEWED_ALERTS);
  const agreed = reviewed.filter(({ id }) => {
    const opinions = done.map((state) => findingOf(state, id)).map((item) => `${item?.verdict} ${item?.severity}`);
    return new Set(opinions).size === 1;
  });
  return (
    <p className="mb-5">
      The AI models agree on <strong>{agreed.length}</strong> of {reviewed.length} problems.
    </p>
  );
}

function CheckStatus({ model, state, onCheck }: { model: AiModel; state: ReviewState; onCheck: () => void }) {
  if (state.status === "done") {
    return (
      <div className="mb-6">
        <p className="text-lg wrap-anywhere">{state.review.summary}</p>
        {!state.isSaved && (
          <p className="mt-1 text-slate">This AI review is not saved and disappears when you leave the page.</p>
        )}
      </div>
    );
  }
  return (
    <div role="status" className="mb-6 flex flex-wrap items-center gap-4">
      {state.status === "loading" ? (
        <p className="flex items-center gap-2">
          <LoaderCircle className="size-5 animate-spin" aria-hidden />
          {model.label} is checking the alerts
        </p>
      ) : (
        <>
          <p className={state.status === "failed" ? "font-medium text-danger" : "text-slate"}>
            {state.status === "failed" ? state.message : `${model.label} has not checked this log yet.`}
          </p>
          <button type="button" onClick={onCheck} className={BUTTON}>
            {state.status === "failed" ? "Try again" : `Check with ${model.label}`}
          </button>
        </>
      )}
    </div>
  );
}

interface AiReportProps {
  overview: Overview;
  analysisId?: string;
  isNew?: boolean;
}

/** The rule results of a log next to what each AI model thinks of them. */
export function AiReport({ overview, analysisId, isNew = false }: AiReportProps) {
  const alerts = useMemo(() => numberAlerts(overview), [overview]);
  const { models, error, reload, check, stateOf } = useReviews({ analysisId, alerts, isNew });
  const [tab, setTab] = useState(COMPARE);
  const id = useId();

  if (!alerts.length || !models?.length) {
    return (
      <div className="space-y-14">
        <ActivityCard overview={overview} />
        {alerts.length > 0 && (
          <div role="status" className="flex flex-wrap items-center gap-4 rounded-2xl bg-mist px-5 py-4">
            <p>
              {error ?? (models ? "No AI model is set up yet. The rule results below are complete." : "Loading AI models")}
            </p>
            {error && (
              <button type="button" onClick={() => void reload()} className="cursor-pointer font-semibold text-ocean underline">
                Try again
              </button>
            )}
          </div>
        )}
        <RuleResult overview={overview} />
      </div>
    );
  }

  const tabs = [
    { name: COMPARE, label: "Compare" },
    { name: RULES, label: "Rules" },
    ...models.map(({ name, label }) => ({ name, label })),
  ];
  const model = models.find(({ name }) => name === tab);
  const unchecked = models.filter(({ name }) => ["idle", "failed"].includes(stateOf(name).status));
  const renderBot = (alert: Alert, initialModel?: string) => (
    <AlertBot alert={alert} models={models} initialModel={initialModel} />
  );

  function moveTab(event: React.KeyboardEvent, index: number) {
    const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
    if (!step) return;
    const next = tabs[(index + step + tabs.length) % tabs.length].name;
    setTab(next);
    document.getElementById(`${id}-${next}`)?.focus();
  }

  return (
    <div className="space-y-14">
      <ActivityCard overview={overview} />
      <section>
        <h2 className="text-2xl font-semibold">Problems found</h2>
        <p className="mt-1 mb-5 text-slate">Select a problem to see what it means, how to fix it and to ask an AI model.</p>
        <div role="tablist" aria-label="Who checked the log" className="flex gap-1 overflow-x-auto border-b border-rule">
          {tabs.map(({ name, label }, index) => (
            <button
              key={name}
              id={`${id}-${name}`}
              type="button"
              role="tab"
              aria-selected={name === tab}
              aria-controls={`${id}-panel`}
              tabIndex={name === tab ? 0 : -1}
              onClick={() => setTab(name)}
              onKeyDown={(event) => moveTab(event, index)}
              className="-outline-offset-2! cursor-pointer border-b-3 border-transparent px-4 py-3 font-semibold whitespace-nowrap text-slate hover:text-navy aria-selected:border-ocean aria-selected:text-navy"
            >
              {label}
            </button>
          ))}
        </div>
        <div id={`${id}-panel`} role="tabpanel" aria-labelledby={`${id}-${tab}`} className="pt-7">
          {tab === COMPARE && (
            <>
              <Agreement alerts={alerts} states={models.map(({ name }) => stateOf(name))} />
              {unchecked.length > 0 && (
                <button
                  type="button"
                  onClick={() => unchecked.forEach(({ name }) => void check(name))}
                  className={`${BUTTON} mb-6`}
                >
                  Check with {unchecked.map(({ label }) => label).join(", ")}
                </button>
              )}
              <FindingsTable
                alerts={alerts}
                columns={models.map(({ name, label }) => ({
                  heading: label,
                  render: (alertId) => <Opinion state={stateOf(name)} alertId={alertId} />,
                }))}
                renderDetails={({ alert }) => renderBot(alert)}
              />
            </>
          )}
          {tab === RULES && <RuleResult overview={overview} renderDetails={(alert) => renderBot(alert)} />}
          {model && (
            <div key={model.name}>
              <CheckStatus model={model} state={stateOf(model.name)} onCheck={() => void check(model.name)} />
              <FindingsTable
                alerts={alerts}
                columns={[
                  {
                    heading: model.label,
                    render: (alertId) => <Opinion state={stateOf(model.name)} alertId={alertId} />,
                  },
                ]}
                renderDetails={({ id: alertId, alert }) => {
                  const finding = findingOf(stateOf(model.name), alertId);
                  return (
                    <>
                      {finding && <ModelNote label={model.label} finding={finding} />}
                      {renderBot(alert, model.name)}
                    </>
                  );
                }}
              />
            </div>
          )}
          {tab !== RULES && alerts.length > MAX_REVIEWED_ALERTS && (
            <p className="mt-4 text-slate">The AI models check the {MAX_REVIEWED_ALERTS} most severe problems.</p>
          )}
        </div>
      </section>
    </div>
  );
}
