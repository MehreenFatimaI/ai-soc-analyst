"use client";

import { ArrowLeft, Download } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { use, useCallback, useState } from "react";
import { LogResult } from "@/components/analyze/log-result";
import { downloadLog, getAnalysis, type SavedAnalysis as Analysis } from "@/lib/history";
import { useRemote } from "@/lib/use-remote";
import { DeleteButton } from "./delete-button";
import { formatDate } from "./history-list";
import { LoadError } from "./member-page";

function Header({ analysis }: { analysis: Analysis }) {
  const router = useRouter();
  const [error, setError] = useState<string>();

  async function download() {
    setError(undefined);
    try {
      await downloadLog(analysis);
    } catch (reason) {
      setError((reason as Error).message);
    }
  }

  return (
    <header className="mt-5 mb-10 flex flex-wrap items-end justify-between gap-5">
      <div className="min-w-0">
        <h1 className="text-3xl font-bold wrap-anywhere">{analysis.file_name}</h1>
        <p className="mt-1 text-slate">
          Checked {formatDate(analysis.created_at)}. {analysis.lines_read.toLocaleString("en")} lines read, alerts
          found: {analysis.alert_count.toLocaleString("en")}.
        </p>
      </div>
      <div className="flex flex-wrap items-center gap-2">
        <button
          type="button"
          onClick={() => void download()}
          className="inline-flex h-11 cursor-pointer items-center gap-2 rounded-full bg-navy px-5 font-semibold text-white hover:bg-ocean"
        >
          <Download className="size-4" aria-hidden />
          Download log
        </button>
        <DeleteButton analysis={analysis} onDeleted={() => router.push("/history")} />
      </div>
      <p role="alert" className="w-full font-medium text-danger empty:hidden">
        {error}
      </p>
    </header>
  );
}

export function SavedAnalysis({ params }: { params: Promise<{ id: string }> }) {
  const { id } = use(params);
  const load = useCallback(() => getAnalysis(id), [id]);
  const { data: analysis, error, reload } = useRemote(load);

  return (
    <div className="mx-auto max-w-7xl">
      <Link href="/history" className="inline-flex items-center gap-2 rounded-md font-semibold text-ocean">
        <ArrowLeft className="size-4" aria-hidden />
        History
      </Link>
      {error && <LoadError message={error} onRetry={reload} />}
      {!analysis && !error && (
        <p role="status" className="mt-8">
          Loading this file
        </p>
      )}
      {analysis && (
        <>
          <Header analysis={analysis} />
          <h2 className="sr-only">Result</h2>
          <LogResult overview={analysis.result} />
        </>
      )}
    </div>
  );
}
