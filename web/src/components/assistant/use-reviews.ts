import { useCallback, useEffect, useRef, useState } from "react";
import {
  type AiModel,
  listModels,
  loadReviews,
  type NumberedAlert,
  type Review,
  reviewAlerts,
  saveReview,
} from "@/lib/assistant";

export type ReviewState =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "done"; review: Review; isSaved: boolean }
  | { status: "failed"; message: string };

const IDLE: ReviewState = { status: "idle" };

interface Options {
  analysisId?: string;
  alerts: NumberedAlert[];
  isNew: boolean;
}

/** The AI models and their reviews of one log. A new log is reviewed by every model at once. */
export function useReviews({ analysisId, alerts, isNew }: Options) {
  const [models, setModels] = useState<AiModel[]>();
  const [error, setError] = useState<string>();
  const [states, setStates] = useState<Record<string, ReviewState>>({});
  const isLoaded = useRef(false);

  const check = useCallback(
    async (model: string) => {
      const update = (state: ReviewState) => setStates((current) => ({ ...current, [model]: state }));
      update({ status: "loading" });
      try {
        const review = await reviewAlerts(model, alerts);
        const isSaved = analysisId
          ? await saveReview(analysisId, model, review).then(
              () => true,
              () => false,
            )
          : false;
        update({ status: "done", review, isSaved });
      } catch (reason) {
        update({ status: "failed", message: (reason as Error).message });
      }
    },
    [alerts, analysisId],
  );

  const load = useCallback(async () => {
    setError(undefined);
    try {
      const [found, saved] = await Promise.all([
        listModels(),
        // Without the saved reviews the user can still ask the models again.
        analysisId && !isNew ? loadReviews(analysisId).catch(() => ({})) : {},
      ]);
      const reviews = Object.entries<Review>(saved);
      setStates(Object.fromEntries(reviews.map(([model, review]) => [model, { status: "done", review, isSaved: true }])));
      setModels(found);
      if (isNew && alerts.length) for (const { name } of found) void check(name);
    } catch (reason) {
      setError((reason as Error).message);
    }
  }, [alerts, analysisId, check, isNew]);

  useEffect(() => {
    // Effects can run again for the same page, but each AI review must be paid for only once.
    if (isLoaded.current) return;
    isLoaded.current = true;
    void Promise.resolve().then(load);
  }, [load]);

  return { models, error, reload: load, check, stateOf: (model: string) => states[model] ?? IDLE };
}
