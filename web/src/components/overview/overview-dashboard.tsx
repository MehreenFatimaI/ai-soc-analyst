"use client";

import { Search } from "lucide-react";
import { Suspense, useState } from "react";
import { SeverityBadge } from "@/components/ui/severity-badge";
import { type Incident, incidentSource, type Overview, type Severity } from "@/lib/overview";
import { ActivityChart } from "./activity-chart";
import { AlertTable } from "./alert-table";
import { IncidentList } from "./incident-list";
import { IncidentMap } from "./incident-map";

type SeverityFilter = Severity | "all";

const FIELD = "h-11 rounded-lg border border-rule bg-white";

function matchesSearch(incident: Incident, search: string): boolean {
  const alertText = incident.alerts.map((alert) => `${alert.rule_id} ${alert.title} ${alert.technique}`);
  const text = [incident.id, incidentSource(incident), ...incident.users, ...alertText].join(" ").toLowerCase();
  return text.includes(search.trim().toLowerCase());
}

function Summary({ overview }: { overview: Overview }) {
  const facts: [string, number][] = [
    ["Incidents", overview.incidents.length],
    ["Alerts", overview.alert_count],
    ["Lines read", overview.lines_read],
    ["Unreadable lines", overview.lines_unreadable],
  ];
  return (
    <dl className="flex flex-wrap gap-x-12 gap-y-5">
      {facts.map(([label, value]) => (
        <div key={label} className="flex flex-col-reverse">
          <dt className="text-slate">{label}</dt>
          <dd className="text-3xl font-semibold">{value.toLocaleString("en")}</dd>
        </div>
      ))}
    </dl>
  );
}

function IncidentDetail({ incident }: { incident: Incident }) {
  return (
    <section aria-labelledby="incident-title" className="min-w-0">
      <div className="flex flex-wrap items-center gap-3">
        <h2 id="incident-title" className="text-xl font-semibold">
          {incident.id}
        </h2>
        <SeverityBadge severity={incident.severity} />
      </div>
      <p className="mt-1 text-slate">{incident.tactics.join(", ")}</p>
      <div className="my-8">
        <IncidentMap incident={incident} />
      </div>
      <h3 className="mb-2 text-lg font-semibold">Alerts and what to do</h3>
      <AlertTable key={incident.id} incident={incident} />
    </section>
  );
}

interface OverviewDashboardProps {
  overview: Overview;
  title: string;
  description: string;
}

export function OverviewDashboard({ overview, title, description }: OverviewDashboardProps) {
  const [severity, setSeverity] = useState<SeverityFilter>("all");
  const [search, setSearch] = useState("");
  const [selectedId, setSelectedId] = useState<string>();

  const visible = overview.incidents.filter(
    (incident) => (severity === "all" || incident.severity === severity) && matchesSearch(incident, search),
  );
  const selected = visible.find((incident) => incident.id === selectedId) ?? visible.at(0);

  return (
    <div className="mx-auto max-w-7xl">
      <header className="flex flex-wrap items-end justify-between gap-x-12 gap-y-6">
        <div className="min-w-0">
          <h1 className="text-3xl font-bold">{title}</h1>
          <p className="mt-1 wrap-anywhere text-slate">{description}</p>
        </div>
        <Summary overview={overview} />
      </header>

      <section aria-labelledby="activity-title" className="mt-12">
        <h2 id="activity-title" className="mb-4 text-xl font-semibold">
          Log activity
        </h2>
        <Suspense fallback={<div className="h-64" />}>
          <ActivityChart timeline={overview.timeline} className="h-64" />
        </Suspense>
      </section>

      <div className="mt-14 grid gap-12 xl:grid-cols-[20rem_minmax(0,1fr)]">
        <section aria-labelledby="incidents-title">
          <h2 id="incidents-title" className="text-xl font-semibold">
            Incidents
          </h2>
          <div className="my-4 flex gap-2">
            <label className="relative min-w-0 flex-1">
              <span className="sr-only">Search incidents</span>
              <Search className="absolute top-3.5 left-3 size-4 text-slate" aria-hidden />
              <input
                type="search"
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="IP, user or rule"
                className={`${FIELD} w-full pr-2 pl-9 placeholder:text-slate`}
              />
            </label>
            <label>
              <span className="sr-only">Severity</span>
              <select
                value={severity}
                onChange={(event) => setSeverity(event.target.value as SeverityFilter)}
                className={`${FIELD} px-2`}
              >
                <option value="all">All</option>
                <option value="critical">Critical</option>
                <option value="high">High</option>
                <option value="medium">Medium</option>
                <option value="low">Low</option>
              </select>
            </label>
          </div>
          {overview.incidents.length ? (
            <IncidentList incidents={visible} selected={selected} onSelect={setSelectedId} />
          ) : (
            <p className="py-4 text-slate">No attacks found by the {overview.rules_total} rules.</p>
          )}
          <p className="mt-4 text-slate">A clean result does not prove that the server is safe.</p>
        </section>
        {selected && <IncidentDetail incident={selected} />}
      </div>
    </div>
  );
}
