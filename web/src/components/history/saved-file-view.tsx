"use client";

import { Fragment, useEffect, useState } from "react";
import { ButtonLink } from "@/components/site/button-link";
import { DASHBOARD_ANALYZE_PATH } from "@/components/site/links";
import { type AnalysisSummary, listAnalyses } from "@/lib/history";
import { useRemote } from "@/lib/use-remote";
import { formatDate } from "./history-list";
import { LoadError } from "./member-page";

interface FilePickerProps {
  analyses: AnalysisSummary[];
  selectedId: string;
  onSelect: (id: string) => void;
}

function FilePicker({ analyses, selectedId, onSelect }: FilePickerProps) {
  return (
    <div className="mx-auto mb-10 flex max-w-7xl flex-wrap items-end justify-between gap-4 print:hidden">
      <label className="min-w-0">
        <span className="mb-1 block font-semibold">Log file</span>
        <select
          value={selectedId}
          onChange={(event) => onSelect(event.target.value)}
          className="h-11 w-full rounded-lg border border-rule bg-white px-3"
        >
          {analyses.map(({ id, file_name, created_at }, index) => (
            <option key={id} value={id}>
              {index === 0 && "Latest: "}
              {file_name}, {formatDate(created_at)}
            </option>
          ))}
        </select>
      </label>
      <ButtonLink href={DASHBOARD_ANALYZE_PATH}>Analyze a log</ButtonLink>
    </div>
  );
}

interface SavedFileViewProps {
  title: string;
  emptyText: string;
  /** Shows one saved file. The latest file is selected first. */
  children: (id: string, isLatest: boolean) => React.ReactNode;
}

export function SavedFileView({ title, emptyText, children }: SavedFileViewProps) {
  const { data: analyses, error, reload } = useRemote(listAnalyses);
  const [chosenId, setChosenId] = useState<string>();

  // Next.js keeps this page's state after leaving it, so forget the choice to show the latest file next time.
  useEffect(() => () => setChosenId(undefined), []);

  if (error) return <LoadError message={error} onRetry={reload} />;
  if (!analyses) return <p role="status">Loading your files</p>;
  if (!analyses.length) {
    return (
      <div className="max-w-xl py-10">
        <h1 className="text-3xl font-bold">{title}</h1>
        <p className="mt-3 mb-6 text-slate">{emptyText}</p>
        <ButtonLink href={DASHBOARD_ANALYZE_PATH}>Analyze a log</ButtonLink>
      </div>
    );
  }

  const latestId = analyses[0].id;
  const selectedId = chosenId ?? latestId;
  return (
    <>
      <FilePicker analyses={analyses} selectedId={selectedId} onSelect={setChosenId} />
      <Fragment key={selectedId}>{children(selectedId, selectedId === latestId)}</Fragment>
    </>
  );
}
