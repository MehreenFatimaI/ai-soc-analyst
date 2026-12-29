"use client";

import { Suspense, useState } from "react";
import { ActivityChart } from "@/components/overview/activity-chart";
import { AlertTable } from "@/components/overview/alert-table";
import { IncidentMap } from "@/components/overview/incident-map";
import { DataTable } from "@/components/ui/data-table";
import { SeverityBadge } from "@/components/ui/severity-badge";
import { type Alert, type Incident, incidentSource, mostSevereAlert, type Overview } from "@/lib/overview";

interface BlockProps {
  title: string;
  description: string;
  children: React.ReactNode;
}

function Block({ title, description, children }: BlockProps) {
  return (
    <section>
      <h3 className="text-2xl font-semibold">{title}</h3>
      <p className="mt-1 mb-5 text-slate">{description}</p>
      {children}
    </section>
  );
}

function Card({ children }: { children: React.ReactNode }) {
  return <div className="rounded-3xl border border-rule bg-white p-4 shadow-xl shadow-navy/5 sm:p-7">{children}</div>;
}

interface IncidentsProps {
  incidents: Incident[];
  selected: Incident;
  onSelect: (incident: Incident) => void;
}

function Incidents({ incidents, selected, onSelect }: IncidentsProps) {
  return (
    <DataTable headings={["Incident", "Source", "Attack stages", "Severity", "Alerts"]}>
      {incidents.map((incident) => (
        <tr
          key={incident.id}
          onClick={() => onSelect(incident)}
          className={`cursor-pointer transition-colors ${incident === selected ? "bg-sky" : "hover:bg-mist"}`}
        >
          <td>
            <button
              type="button"
              aria-pressed={incident === selected}
              className="cursor-pointer font-mono whitespace-nowrap text-ocean underline underline-offset-4"
            >
              {incident.id}
            </button>
          </td>
          <td className="font-mono">{incidentSource(incident)}</td>
          <td>{incident.tactics.join(", ")}</td>
          <td>
            <SeverityBadge severity={incident.severity} />
          </td>
          <td>{incident.alerts.length}</td>
        </tr>
      ))}
    </DataTable>
  );
}

function summarise(incident: Incident): string {
  const count = incident.alerts.length;
  const stages = incident.tactics.length;
  const totals = `${count} ${count === 1 ? "alert" : "alerts"} in ${stages} attack ${stages === 1 ? "stage" : "stages"}`;
  return `${incidentSource(incident)}: ${totals}. Start with “${mostSevereAlert(incident).title}”. Select any row for its answer.`;
}

export function ActivityCard({ overview }: { overview: Overview }) {
  return (
    <Block title="Log activity" description="Lines over time, whole file">
      <Card>
        <Suspense fallback={<div className="h-72" />}>
          <ActivityChart timeline={overview.timeline} className="h-72" />
        </Suspense>
      </Card>
    </Block>
  );
}

interface RuleResultProps {
  overview: Overview;
  renderDetails?: (alert: Alert) => React.ReactNode;
}

/** What the detection rules found: incidents, their alerts and the incident map. */
export function RuleResult({ overview, renderDetails }: RuleResultProps) {
  const [selected, setSelected] = useState(overview.incidents.at(0));

  return (
    <div className="space-y-14">
      {selected ? (
        <>
          <Block title="Incidents" description="Most severe first. Select one to see its alerts and map.">
            <Card>
              <Incidents incidents={overview.incidents} selected={selected} onSelect={setSelected} />
            </Card>
          </Block>
          <Block title={`Alerts in ${selected.id}`} description={summarise(selected)}>
            <Card>
              <AlertTable key={selected.id} incident={selected} renderDetails={renderDetails} />
            </Card>
          </Block>
          <Block
            title="Incident map"
            description={`How ${incidentSource(selected)} is linked to its alerts and targets`}
          >
            <Card>
              <IncidentMap incident={selected} />
            </Card>
          </Block>
        </>
      ) : (
        <p className="rounded-3xl bg-mist p-6">
          No attacks found by the {overview.rules_total} rules. This does not prove that the server is safe.
        </p>
      )}
    </div>
  );
}

export function LogResult({ overview }: { overview: Overview }) {
  return (
    <div className="light-data space-y-14">
      <ActivityCard overview={overview} />
      <RuleResult overview={overview} />
    </div>
  );
}
