"use client";

import { Download, Printer } from "lucide-react";
import { useCallback } from "react";
import { LoadError } from "@/components/history/member-page";
import { SavedFileView } from "@/components/history/saved-file-view";
import { loadReviews } from "@/lib/assistant";
import { saveFile } from "@/lib/download";
import { getAnalysis } from "@/lib/history";
import { buildCsv } from "@/lib/report";
import { loadDecisions } from "@/lib/response";
import { useRemote } from "@/lib/use-remote";
import { type ReportData, ReportDocument } from "./report-document";

const BUTTON = "inline-flex h-11 cursor-pointer items-center gap-2 rounded-full px-5 font-semibold";

async function loadReport(id: string): Promise<ReportData> {
  const [analysis, reviews, decisions] = await Promise.all([
    getAnalysis(id),
    loadReviews(id).catch(() => undefined),
    loadDecisions(id).catch(() => undefined),
  ]);
  return { analysis, reviews, decisions };
}

/** The browser suggests the page title as the name of the PDF. */
function printReport(fileName: string) {
  const pageTitle = document.title;
  document.title = `Incident report ${fileName}`;
  window.print();
  document.title = pageTitle;
}

function FileReport({ id }: { id: string }) {
  const load = useCallback(() => loadReport(id), [id]);
  const { data, error, reload } = useRemote(load);

  if (error) return <LoadError message={error} onRetry={reload} />;
  if (!data) return <p role="status">Loading this report</p>;
  const { file_name, result } = data.analysis;
  return (
    <>
      <div className="mx-auto mb-6 flex max-w-4xl flex-wrap gap-3 print:hidden">
        <button
          type="button"
          onClick={() => printReport(file_name)}
          className={`${BUTTON} bg-navy text-white hover:bg-ocean`}
        >
          <Printer className="size-4" aria-hidden />
          Print or save as PDF
        </button>
        {result.alert_count > 0 && (
          <button
            type="button"
            // The first character tells Excel that the file is UTF-8.
            onClick={() => saveFile(new Blob(["\uFEFF", buildCsv(result)], { type: "text/csv" }), `${file_name}-alerts.csv`)}
            className={`${BUTTON} border border-rule hover:bg-mist`}
          >
            <Download className="size-4" aria-hidden />
            Download alerts as CSV
          </button>
        )}
      </div>
      <ReportDocument {...data} />
    </>
  );
}

export function Reports() {
  return (
    <SavedFileView title="Reports" emptyText="No files yet. Check your first log to get a report you can share.">
      {(id) => <FileReport id={id} />}
    </SavedFileView>
  );
}
