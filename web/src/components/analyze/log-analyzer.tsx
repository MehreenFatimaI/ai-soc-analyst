"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { Eyebrow } from "@/components/site/eyebrow";
import { DEMO_PATH } from "@/components/site/links";
import { saveAnalysis } from "@/lib/history";
import { MAX_LOG_MEGABYTES, type Overview } from "@/lib/overview";
import { LogResult } from "./log-result";
import { LogUpload } from "./log-upload";
import { LoginNotice } from "./login-notice";
import { type SaveState, SaveStatus } from "./save-status";

async function analyse(file: File): Promise<Overview> {
  if (file.size > MAX_LOG_MEGABYTES * 1024 * 1024) {
    throw new Error(`This file is larger than ${MAX_LOG_MEGABYTES} MB. Upload a smaller part of the log.`);
  }
  const response = await fetch("/api/analyses", { method: "POST", body: file }).catch(() => null);
  const result = await response?.json().catch(() => null);
  if (!response?.ok || !result) {
    throw new Error(result?.message ?? "The log could not be sent. Check your connection and try again.");
  }
  return { ...result, file_name: file.name };
}

interface ResultProps {
  overview: Overview;
  saveState?: SaveState;
  onRetrySave: () => void;
}

function Result({ overview, saveState, onRetrySave }: ResultProps) {
  const titleRef = useRef<HTMLHeadingElement>(null);

  useEffect(() => {
    titleRef.current?.focus({ preventScroll: true });
    titleRef.current?.scrollIntoView();
  }, []);

  return (
    <section aria-labelledby="result-title" className="site-container pt-16">
      <Eyebrow>Your result</Eyebrow>
      <h2
        id="result-title"
        ref={titleRef}
        tabIndex={-1}
        className="scroll-mt-32 text-3xl font-bold wrap-anywhere outline-none! md:text-4xl"
      >
        {overview.file_name}
      </h2>
      <p className="mt-3 mb-8 text-slate">
        {overview.lines_read.toLocaleString("en")} lines read, {overview.lines_unreadable.toLocaleString("en")}{" "}
        unreadable. Alerts found: {overview.alert_count.toLocaleString("en")}.
      </p>
      {saveState && <SaveStatus state={saveState} onRetry={onRetrySave} />}
      <LogResult overview={overview} />
      <LoginNotice />
    </section>
  );
}

export function LogAnalyzer() {
  const [overview, setOverview] = useState<Overview>();
  const [file, setFile] = useState<File>();
  const [saveState, setSaveState] = useState<SaveState>();
  const [error, setError] = useState<string>();
  const [isBusy, setIsBusy] = useState(false);

  async function save(log: File, result: Overview) {
    setSaveState({ status: "saving" });
    try {
      const id = await saveAnalysis(log, result);
      setSaveState(id ? { status: "saved", id } : undefined);
    } catch (reason) {
      setSaveState({ status: "failed", message: (reason as Error).message });
    }
  }

  async function start(log: File) {
    setError(undefined);
    setOverview(undefined);
    setSaveState(undefined);
    setFile(log);
    setIsBusy(true);
    try {
      const result = await analyse(log);
      setOverview(result);
      await save(log, result);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "The log could not be analysed. Try again.");
    } finally {
      setIsBusy(false);
    }
  }

  return (
    <div className="pb-20 text-lg md:pb-28">
      <div className="relative mx-auto -mt-20 max-w-3xl px-4">
        <div className="rounded-3xl bg-white p-4 shadow-2xl shadow-navy/20 sm:p-6">
          <LogUpload isBusy={isBusy} onFile={start} />
          <p role="alert" className="text-center font-medium text-danger not-empty:mt-4">
            {error}
          </p>
          <p className="mt-4 text-center text-slate">
            No log at hand?{" "}
            <Link href={DEMO_PATH} className="font-semibold text-ocean underline">
              Open the live demo
            </Link>
          </p>
        </div>
      </div>
      {overview && file && (
        <Result overview={overview} saveState={saveState} onRetrySave={() => void save(file, overview)} />
      )}
    </div>
  );
}
