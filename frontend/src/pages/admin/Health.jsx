import { api } from "../../api/index.js";
import { useApi } from "../../hooks/useApi.js";
import Badge from "../../components/Badge.jsx";
import { ErrorState, Loading } from "../../components/States.jsx";
import { formatUptime } from "../../utils/format.js";

/** Node health page (Week 4 deliverable) - GET /health. */
export default function Health() {
  const { data: health, loading, error, reload } = useApi(() => api.getHealth(), []);

  if (loading) return <Loading label="Checking node health…" />;
  if (error) return <ErrorState error={error} onRetry={reload} />;

  const checks = [
    { label: "Storage", ok: health.storage_ok },
    { label: "Database", ok: health.db_ok },
    { label: "Scheduler (crawler & pre-fetch)", ok: health.scheduler_ok },
  ];

  return (
    <>
      <h1 className="admin-page-title">Health</h1>

      <div className="panel">
        <h2>
          Node status{" "}
          <Badge variant={health.status === "ok" ? "ok" : "bad"}>
            {health.status === "ok" ? "All systems normal" : "Degraded"}
          </Badge>
        </h2>
        <ul className="check-list">
          {checks.map((c) => (
            <li key={c.label}>
              <span className={`dot ${c.ok ? "ok" : "bad"}`} aria-hidden="true" />
              <span>{c.label}</span>
              <span style={{ marginLeft: "auto", color: "var(--ink-soft)", fontSize: 13 }}>
                {c.ok ? "OK" : "Failing"}
              </span>
            </li>
          ))}
          <li>
            <span className="dot ok" aria-hidden="true" />
            <span>Uptime</span>
            <span style={{ marginLeft: "auto", color: "var(--ink-soft)", fontSize: 13 }}>
              {formatUptime(health.uptime_seconds)}
            </span>
          </li>
        </ul>
        <button className="btn btn-quiet btn-sm" onClick={reload} style={{ marginTop: 14 }}>
          Refresh
        </button>
      </div>
    </>
  );
}
