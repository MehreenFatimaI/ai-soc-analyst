"use client";

import { Search } from "lucide-react";
import { Suspense, useState } from "react";
import { Panel } from "@/components/ui/panel";
import { SeverityBadge } from "@/components/ui/severity-badge";
import { type Incident, incidentSource, type Overview, type Severity } from "@/lib/overview";
import { ActivityChart } from "./activity-chart";
import { AlertTimeline } from "./alert-timeline";
import { AttackStages } from "./attack-stages";
import { IncidentMap } from "./incident-map";
import { IncidentTable } from "./incident-table";
import { KeyFigures } from "./key-figures";
import { LogCoverage } from "./log-coverage";

type SeverityFilter = Severity | "all";

const FIELD = "h-10 rounded-lg border border-line bg-panel text-ink";

function matchesSearch(incident: Incident, search: string): boolean {
  const alertText = incident.alerts.map((alert) => `${alert.rule_id} ${alert.title} ${alert.technique}`);
  const text = [incident.id, incidentSource(incident), ...incident.users, ...alertText].join(" ").toLowerCase();
  return text.includes(search.trim().toLowerCase());
}

export function OverviewDashboard({ overview }: { overview: Overview }) {
  const [severity, setSeverity] = useState<SeverityFilter>("all");
  const [search, setSearch] = useState("");
  const [selectedId, setSelectedId] = useState<string>();

  const visible = overview.incidents.filter(
    (incident) => (severity === "all" || incident.severity === severity) && matchesSearch(incident, search),
  );
  const selected = visible.find((incident) => incident.id === selectedId) ?? visible.at(0);

  return (
    <div className="mx-auto max-w-450">
      <header className="mb-6 flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold text-balance">Security overview</h1>
          <p className="mt-1 text-muted">
            Synthetic demo data from <span className="font-mono">{overview.file_name}</span>
            {overview.period && `, ${overview.period.start.slice(0, 10)}`}
          </p>
        </div>
        <div className="flex w-full flex-wrap gap-3 sm:w-auto">
          <label>
            <span className="sr-only">Severity</span>
            <select
              value={severity}
              onChange={(event) => setSeverity(event.target.value as SeverityFilter)}
              className={`${FIELD} px-3`}
            >
              <option value="all">All severities</option>
              <option value="critical">Critical</option>
              <option value="high">High</option>
              <option value="medium">Medium</option>
              <option value="low">Low</option>
            </select>
          </label>
          <label className="relative min-w-0 flex-1 sm:w-64">
            <span className="sr-only">Search incidents</span>
            <Search className="absolute top-3 left-3 size-4 text-muted" aria-hidden />
            <input
              type="search"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              placeholder="Search IP, user or rule"
              className={`${FIELD} w-full pr-3 pl-9 placeholder:text-muted`}
            />
          </label>
        </div>
      </header>

      <div className="grid grid-cols-1 items-start gap-4 lg:grid-cols-2 xl:grid-cols-[17rem_minmax(0,1fr)_20rem]">
        <div className="min-w-0 space-y-4 lg:col-span-2 xl:col-span-1 xl:col-start-2 xl:row-start-1">
          <Panel
            title="Incident map"
            description={selected ? `${selected.id}: which source, alerts and targets are linked` : undefined}
            aside={selected && <SeverityBadge severity={selected.severity} />}
            className="bg-linear-to-b from-teal/20 to-panel"
          >
            {selected ? <IncidentMap incident={selected} /> : <p className="text-muted">No incident to show.</p>}
          </Panel>
          <KeyFigures overview={overview} />
          <Panel title="Priority work queue" description="Most severe first. Select an incident to see its evidence.">
            <IncidentTable incidents={visible} selectedId={selected?.id} onSelect={setSelectedId} />
          </Panel>
        </div>

        <div className="min-w-0 space-y-4 xl:col-start-1 xl:row-start-1">
          <LogCoverage overview={overview} />
          <Panel title="Alerts by attack stage" description="MITRE ATT&CK tactics seen in this log">
            <AttackStages tactics={overview.tactics} />
          </Panel>
        </div>

        <div className="min-w-0 space-y-4 xl:col-start-3 xl:row-start-1">
          <Panel title="Incident timeline" description={selected?.id}>
            {selected ? <AlertTimeline incident={selected} /> : <p className="text-muted">No incident to show.</p>}
          </Panel>
          <Panel title="Log activity" description="Lines over time">
            <Suspense fallback={<div className="h-52" />}>
              <ActivityChart timeline={overview.timeline} />
            </Suspense>
          </Panel>
        </div>
      </div>
    </div>
  );
}
