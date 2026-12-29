"use client";

import { useState } from "react";
import { LogUpload } from "@/components/analyze/log-upload";
import { type SaveState, SaveStatus } from "@/components/analyze/save-status";
import { AiReport } from "@/components/assistant/ai-report";
import { ReportHeader } from "@/components/overview/report-header";
import { analyseLog } from "@/lib/analyse";
import { saveAnalysis } from "@/lib/history";
import type { Overview } from "@/lib/overview";

interface Result {
  key: string;
  file: File;
  overview: Overview;
  analysisId?: string;
}

/** Checks a new log without leaving the dashboard, then asks every AI model about it. */
export function DashboardAnalyzer() {
  const [result, setResult] = useState<Result>();
  const [saveState, setSaveState] = useState<SaveState>();
  const [error, setError] = useState<string>();
  const [isBusy, setIsBusy] = useState(false);

  async function save(file: File, overview: Overview): Promise<string | undefined> {
    setSaveState({ status: "saving" });
    try {
      const id = await saveAnalysis(file, overview);
      setSaveState(id ? { status: "saved", id } : undefined);
      return id;
    } catch (reason) {
      setSaveState({ status: "failed", message: (reason as Error).message });
    }
  }

  async function start(file: File) {
    setError(undefined);
    setResult(undefined);
    setSaveState(undefined);
    setIsBusy(true);
    try {
      const overview = await analyseLog(file);
      const analysisId = await save(file, overview);
      setResult({ key: crypto.randomUUID(), file, overview, analysisId });
    } catch (reason) {
      setError((reason as Error).message);
    } finally {
      setIsBusy(false);
    }
  }

  return (
    <div className="mx-auto max-w-7xl">
      {result ? (
        <>
          <div className="mb-8 flex justify-end">
            <button
              type="button"
              onClick={() => setResult(undefined)}
              className="inline-flex h-11 cursor-pointer items-center rounded-full bg-navy px-6 font-semibold text-white hover:bg-ocean"
            >
              Analyze another log
            </button>
          </div>
          <ReportHeader
            overview={result.overview}
            title={result.overview.file_name}
            description="Checked just now. Saved reports also open on your dashboard."
          />
          <div className="mt-8">
            {saveState && (
              <SaveStatus state={saveState} onRetry={() => void save(result.file, result.overview)} />
            )}
            <AiReport key={result.key} overview={result.overview} analysisId={result.analysisId} isNew />
          </div>
        </>
      ) : (
        <div className="mx-auto max-w-3xl">
          <h1 className="text-3xl font-bold">Analyze a log</h1>
          <p className="mt-1 mb-8 text-slate">
            Upload an Nginx or Apache access log, or a Linux auth.log. The rules check it first, then each AI model gives
            its opinion on the alerts. Passwords and keys are masked before that.
          </p>
          <LogUpload isBusy={isBusy} onFile={(file) => void start(file)} />
          <p role="alert" className="font-medium text-danger not-empty:mt-4">
            {error}
          </p>
        </div>
      )}
    </div>
  );
}
