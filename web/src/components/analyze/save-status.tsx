import { CircleCheck } from "lucide-react";
import Link from "next/link";

export type SaveState = { status: "saving" } | { status: "saved"; id: string } | { status: "failed"; message: string };

export function SaveStatus({ state, onRetry }: { state: SaveState; onRetry: () => void }) {
  return (
    <div role="status" className="mb-10 flex flex-wrap items-center gap-x-3 gap-y-1 rounded-2xl bg-mist px-5 py-4">
      {state.status === "saving" && "Saving to your history"}
      {state.status === "saved" && (
        <>
          <CircleCheck className="size-5 text-ocean" aria-hidden />
          Saved to your history.
          <Link href={`/history/${state.id}`} className="font-semibold text-ocean underline">
            Open saved result
          </Link>
        </>
      )}
      {state.status === "failed" && (
        <>
          <span className="font-medium text-danger">{state.message} The result below is still complete.</span>
          <button type="button" onClick={onRetry} className="cursor-pointer font-semibold text-ocean underline">
            Try saving again
          </button>
        </>
      )}
    </div>
  );
}
