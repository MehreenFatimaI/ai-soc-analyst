"use client";

import { useCallback } from "react";
import { AiReport } from "@/components/assistant/ai-report";
import { ReportHeader } from "@/components/overview/report-header";
import { getAnalysis } from "@/lib/history";
import { useRemote } from "@/lib/use-remote";
import { formatDate } from "./history-list";
import { LoadError } from "./member-page";
import { SavedFileView } from "./saved-file-view";

function SavedOverview({ id, title }: { id: string; title: string }) {
  const load = useCallback(() => getAnalysis(id), [id]);
  const { data: analysis, error, reload } = useRemote(load);

  if (error) return <LoadError message={error} onRetry={reload} />;
  if (!analysis) return <p role="status">Loading this file</p>;
  return (
    <div className="mx-auto max-w-7xl">
      <ReportHeader
        overview={analysis.result}
        title={title}
        description={`${analysis.file_name}, checked ${formatDate(analysis.created_at)}`}
      />
      <div className="mt-12">
        <AiReport overview={analysis.result} analysisId={id} />
      </div>
    </div>
  );
}

export function MemberDashboard() {
  return (
    <SavedFileView
      title="Your dashboard"
      emptyText="No files yet. Check your first log to see its incidents and alerts here."
    >
      {(id, isLatest) => <SavedOverview id={id} title={isLatest ? "Latest report" : "Earlier report"} />}
    </SavedFileView>
  );
}
