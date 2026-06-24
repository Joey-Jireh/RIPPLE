import { useState, useEffect } from "react";
import { getStats, getHeatmap } from "../api/ripple";

export function useAdminStats(pollInterval = 5000) {
  const [stats, setStats] = useState(null);
  const [heatmap, setHeatmap] = useState(null);

  useEffect(() => {
    const fetch = () => {
      getStats().then((r) => setStats(r.data));
      getHeatmap().then((r) => setHeatmap(r.data.heatmap));
    };
    fetch();
    const id = setInterval(fetch, pollInterval);
    return () => clearInterval(id);
  }, [pollInterval]);

  return { stats, heatmap };
}
