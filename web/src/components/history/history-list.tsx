"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { ButtonLink } from "@/components/site/button-link";
import { DASHBOARD_ANALYZE_PATH } from "@/components/site/links";
import { DataTable } from "@/components/ui/data-table";
import { SeverityBadge } from "@/components/ui/severity-badge";
import { type AnalysisSummary, HISTORY_LIMIT, listAnalyses } from "@/lib/history";
import { useRemote } from "@/lib/use-remote";
import { DeleteButton } from "./delete-button";
import { LoadError } from "./member-page";

export function formatDate(timestamp: string): string {
  return new Date(timestamp).toLocaleString("en-GB", { dateStyle: "medium", timeStyle: "short" });
}

function Files({ analyses, onDeleted }: { analyses: AnalysisSummary[]; onDeleted: () => void }) {
  const router = useRouter();

  return (
    <DataTable headings={["File", "Checked", "Lines", "Incidents", "Alerts", "Severity", ""]}>
      {analyses.map((analysis) => (
        <tr
          key={analysis.id}
          onClick={() => router.push(`/history/${analysis.id}`)}
          className="cursor-pointer transition-colors hover:bg-mist"
        >
          <td className="min-w-44">
            <Link
              href={`/history/${analysis.id}`}
              className="font-semibold wrap-anywhere text-ocean underline underline-offset-4"
            >
              {analysis.file_name}
            </Link>
          </td>
          <td className="whitespace-nowrap">{formatDate(analysis.created_at)}</td>
          <td>{analysis.lines_read.toLocaleString("en")}</td>
          <td>{analysis.incident_count.toLocaleString("en")}</td>
          <td>{analysis.alert_count.toLocaleString("en")}</td>
          <td>{analysis.severity ? <SeverityBadge severity={analysis.severity} /> : "No attacks found"}</td>
          <td className="cursor-default text-right" onClick={(event) => event.stopPropagation()}>
            <DeleteButton analysis={analysis} onDeleted={onDeleted} />
          </td>
        </tr>
      ))}
    </DataTable>
  );
}

export function HistoryList() {
  const { data: analyses, error, reload } = useRemote(listAnalyses);

  return (
    <div className="mx-auto max-w-7xl">
      <header className="mb-8 flex flex-wrap items-end justify-between gap-5">
        <div>
          <h1 className="text-3xl font-bold">History</h1>
          <p className="mt-1 text-slate">Open a file to see its graph, incidents and alerts again.</p>
        </div>
        <ButtonLink href={DASHBOARD_ANALYZE_PATH}>Analyze a log</ButtonLink>
      </header>
      {error && <LoadError message={error} onRetry={reload} />}
      {!analyses && !error && <p role="status">Loading your files</p>}
      {analyses?.length === 0 && (
        <p className="rounded-2xl bg-mist p-6">No files yet. The next log you check will appear here.</p>
      )}
      {!!analyses?.length && <Files analyses={analyses} onDeleted={reload} />}
      {analyses?.length === HISTORY_LIMIT && (
        <p className="mt-4 text-slate">Showing your latest {HISTORY_LIMIT} files.</p>
      )}
    </div>
  );
}
