import { api } from "../../api/index.js";
import { useApi } from "../../hooks/useApi.js";
import StatCard from "../../components/StatCard.jsx";
import { ErrorState, Loading } from "../../components/States.jsx";
import { formatBytes } from "../../utils/format.js";

/**
 * Admin overview (Week 4 deliverable) - GET /admin/stats.
 * The headline metric is the project's whole pitch: bytes the campus
 * did NOT re-download from the internet.
 */
export default function Overview() {
  const { data: stats, loading, error, reload } = useApi(() => api.getStats(), []);

  if (loading) return <Loading label="Loading node statistics…" />;
  if (error) return <ErrorState error={error} onRetry={reload} />;

  const cacheRatio =
    stats.cache_limit_bytes > 0 ? stats.cache_used_bytes / stats.cache_limit_bytes : 0;

  return (
    <>
      <h1 className="admin-page-title">Overview</h1>

      <div className="stat-grid">
        <StatCard
          label="Bandwidth saved"
          value={formatBytes(stats.bandwidth_saved_bytes)}
          hint="Data the campus did not re-download"
        />
        <StatCard
          label="Cache used"
          value={formatBytes(stats.cache_used_bytes)}
          hint={`of ${formatBytes(stats.cache_limit_bytes)} (${Math.round(cacheRatio * 100)}%)`}
          meter={cacheRatio}
        />
        <StatCard label="Files cached" value={stats.total_files.toLocaleString()} hint="Currently on this node" />
      </div>

      <div className="panel-grid two">
        <div className="panel">
          <h2>Most downloaded files</h2>
          <ol className="top-files-list">
            {stats.top_files.map((f, i) => (
              <li key={f.id}>
                <span className="rank">{i + 1}</span>
                <span>{f.name}</span>
                <span className="count">{f.access_count.toLocaleString()}×</span>
              </li>
            ))}
          </ol>
        </div>

        <div>
          {/* Honest placeholders: these panels get real charts in Week 6. */}
          <div className="panel">
            <h2>Access heatmap</h2>
            <p className="notice info">
              Hour-by-day download patterns (GET /admin/stats/heatmap) render
              here with Recharts in Week 6.
            </p>
          </div>
          <div className="panel">
            <h2>ML prediction accuracy</h2>
            <p className="notice info">
              Pre-fetch model accuracy over time (GET /admin/stats/ml) renders
              here with Recharts in Week 6.
            </p>
          </div>
        </div>
      </div>
    </>
  );
}
