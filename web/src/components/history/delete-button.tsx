"use client";

import { Trash2 } from "lucide-react";
import { useId, useRef, useState } from "react";
import { type AnalysisSummary, deleteAnalysis } from "@/lib/history";

interface DeleteButtonProps {
  analysis: AnalysisSummary;
  onDeleted: () => void;
}

export function DeleteButton({ analysis, onDeleted }: DeleteButtonProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);
  const titleId = useId();
  const [isBusy, setIsBusy] = useState(false);
  const [error, setError] = useState<string>();

  async function confirm() {
    setIsBusy(true);
    setError(undefined);
    try {
      await deleteAnalysis(analysis);
      dialogRef.current?.close();
      onDeleted();
    } catch (reason) {
      setError((reason as Error).message);
      setIsBusy(false);
    }
  }

  return (
    <>
      <button
        type="button"
        aria-label={`Delete ${analysis.file_name}`}
        onClick={() => dialogRef.current?.showModal()}
        className="inline-flex h-11 cursor-pointer items-center gap-2 rounded-full px-4 font-semibold text-danger hover:bg-danger/10"
      >
        <Trash2 className="size-4" aria-hidden />
        Delete
      </button>
      <dialog
        ref={dialogRef}
        aria-labelledby={titleId}
        className="m-auto w-[calc(100%-2rem)] max-w-md rounded-2xl bg-white p-7 text-left text-navy shadow-2xl backdrop:bg-navy-deep/60"
      >
        <h2 id={titleId} className="text-xl font-semibold">
          Delete this file?
        </h2>
        <p className="mt-2 wrap-anywhere text-slate">
          {analysis.file_name} and its result will be deleted. You cannot undo this.
        </p>
        <p role="alert" className="mt-3 font-medium text-danger empty:hidden">
          {error}
        </p>
        <div className="mt-6 flex justify-end gap-3">
          <button
            type="button"
            onClick={() => dialogRef.current?.close()}
            className="h-11 cursor-pointer rounded-full px-5 font-semibold hover:bg-mist"
          >
            Keep it
          </button>
          <button
            type="button"
            disabled={isBusy}
            onClick={() => void confirm()}
            className="h-11 cursor-pointer rounded-full bg-danger px-5 font-semibold text-white disabled:opacity-60"
          >
            {isBusy ? "Deleting" : "Delete file"}
          </button>
        </div>
      </dialog>
    </>
  );
}
