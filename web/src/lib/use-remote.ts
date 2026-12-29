import { useCallback, useEffect, useState } from "react";

type Remote<T> = { data?: T; error?: string };

/** Loads data when the component appears. `load` must keep its identity between renders. */
export function useRemote<T>(load: () => Promise<T>): Remote<T> & { reload: () => void } {
  const [state, setState] = useState<Remote<T>>({});
  const [attempt, setAttempt] = useState(0);

  useEffect(() => {
    let isCurrent = true;
    load().then(
      (data) => isCurrent && setState({ data }),
      (reason: Error) => isCurrent && setState({ error: reason.message }),
    );
    return () => {
      isCurrent = false;
    };
  }, [load, attempt]);

  const reload = useCallback(() => {
    setState({});
    setAttempt((current) => current + 1);
  }, []);

  return { ...state, reload };
}
