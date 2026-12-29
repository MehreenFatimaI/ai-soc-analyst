"use client";

import { FileUp, LoaderCircle } from "lucide-react";
import { useState } from "react";
import { MAX_LOG_MEGABYTES } from "@/lib/overview";

interface LogUploadProps {
  isBusy: boolean;
  onFile: (file: File) => void;
}

export function LogUpload({ isBusy, onFile }: LogUploadProps) {
  const [isOver, setIsOver] = useState(false);
  const Icon = isBusy ? LoaderCircle : FileUp;

  function choose(file: File | undefined) {
    if (file && !isBusy) onFile(file);
  }

  return (
    <label
      onDragOver={(event) => {
        event.preventDefault();
        setIsOver(true);
      }}
      onDragLeave={() => setIsOver(false)}
      onDrop={(event) => {
        event.preventDefault();
        setIsOver(false);
        choose(event.dataTransfer.files[0]);
      }}
      className={`grid cursor-pointer place-items-center rounded-2xl border-2 border-dashed px-6 py-12 text-center transition-colors focus-within:border-ocean hover:border-ocean ${isOver ? "border-ocean bg-sky" : "border-rule bg-mist"}`}
    >
      <span className="grid size-16 place-items-center rounded-full bg-navy text-cyan">
        <Icon className={`size-7 ${isBusy ? "animate-spin" : ""}`} aria-hidden />
      </span>
      <span role="status" className="mt-5 text-xl font-semibold">
        {isBusy ? "Checking your log" : "Drop your log file here"}
      </span>
      <span className="mt-1 text-slate">.log or .txt, up to {MAX_LOG_MEGABYTES} MB</span>
      <span className="mt-6 rounded-full bg-navy px-6 py-2.5 text-base font-semibold text-white">Choose a file</span>
      <input
        type="file"
        accept=".log,.txt"
        aria-label="Log file"
        disabled={isBusy}
        className="sr-only"
        onChange={(event) => {
          choose(event.target.files?.[0]);
          event.target.value = "";
        }}
      />
    </label>
  );
}
