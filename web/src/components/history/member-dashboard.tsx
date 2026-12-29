"use client";

import { useCallback, useState } from "react";
import { OverviewDashboard } from "@/components/overview/overview-dashboard";
import { ButtonLink } from "@/components/site/button-link";
import { ANALYZE_PATH } from "@/components/site/links";
import { type AnalysisSummary, getAnalysis, listAnalyses } from "@/lib/history";
import { useRemote } from "@/lib/use-remote";
import { formatDate } from "./history-list";
import { LoadError } from "./member-page";

function SavedOverview({ id }: { id: string }) {
  const load = useCallback(() => getAnalysis(id), [id]);
  const { data: analysis, error, reload } = useRemote(load);

  if (error) return <LoadError message={error} onRetry={reload} />;
  if (!analysis) return <p role="status">Loading this file</p>;
  return (
    <OverviewDashboard
      overview={analysis.result}
      title="Your dashboard"
      description={`${analysis.file_name}, checked ${formatDate(analysis.created_at)}`}
    />
  );
}

interface FilePickerProps {
  analyses: AnalysisSummary[];
  selectedId: string;
  onSelect: (id: string) => void;
}

function FilePicker({ analyses, selectedId, onSelect }: FilePickerProps) {
  return (
    <div className="mx-auto mb-10 flex max-w-7xl flex-wrap items-end justify-between gap-4">
      <label className="min-w-0">
        <span className="mb-1 block font-semibold">Log file</span>
        <select
          value={selectedId}
          onChange={(event) => onSelect(event.target.value)}
          className="h-11 w-full rounded-lg border border-rule bg-white px-3"
        >
          {analyses.map(({ id, file_name, created_at }) => (
            <option key={id} value={id}>
              {file_name}, {formatDate(created_at)}
            </option>
          ))}
        </select>
      </label>
      <ButtonLink href={ANALYZE_PATH}>Analyze a log</ButtonLink>
    </div>
  );
}

export function MemberDashboard() {
  const { data: analyses, error, reload } = useRemote(listAnalyses);
  const [chosenId, setChosenId] = useState<string>();

  if (error) return <LoadError message={error} onRetry={reload} />;
  if (!analyses) return <p role="status">Loading your dashboard</p>;
  if (!analyses.length) {
    return (
      <div className="max-w-xl py-10">
        <h1 className="text-3xl font-bold">Your dashboard</h1>
        <p className="mt-3 mb-6 text-slate">No files yet. Check your first log to see its incidents and alerts here.</p>
        <ButtonLink href={ANALYZE_PATH}>Analyze a log</ButtonLink>
      </div>
    );
  }

  const selectedId = chosenId ?? analyses[0].id;
  return (
    <>
      <FilePicker analyses={analyses} selectedId={selectedId} onSelect={setChosenId} />
      <SavedOverview key={selectedId} id={selectedId} />
    </>
  );
}
