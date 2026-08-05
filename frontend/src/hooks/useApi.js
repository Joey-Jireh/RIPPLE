import { useCallback, useEffect, useState } from "react";

/**
 * Tiny data-fetching hook used by every page.
 *
 *   const { data, loading, error, reload } = useApi(
 *     () => api.listFiles({ dept }),
 *     [dept]
 *   );
 *
 * Re-runs when anything in `deps` changes; `reload()` re-runs manually
 * (used by Retry buttons and after admin actions).
 */
export function useApi(fn, deps = []) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [tick, setTick] = useState(0);

  const reload = useCallback(() => setTick((t) => t + 1), []);

  useEffect(() => {
    let alive = true;
    setLoading(true);
    setError(null);
    fn()
      .then((result) => {
        if (alive) {
          setData(result);
          setLoading(false);
        }
      })
      .catch((err) => {
        if (alive) {
          setError(err);
          setLoading(false);
        }
      });
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick]);

  return { data, loading, error, reload };
}
