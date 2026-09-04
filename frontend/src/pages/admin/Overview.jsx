import { useEffect, useState } from "react";
import { api } from "../../api/index.js";
import StatCard from "../../components/StatCard.jsx";
import { ErrorState, Loading } from "../../components/States.jsx";
import { formatBytes } from "../../utils/format.js";

/**
 * Admin overview (Section 3.3 Strategy Document):
 * Live, real-time updating bandwidth savings counter and offline submission metrics.
 */
export default function Overview() {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchStats = async () => {
    try {
      const data = await api.getStats();
      setStats(data);
      setError(null);
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchStats();
    // Live real-time polling every 3 seconds for demo bandwidth counter
    const interval = setInterval(fetchStats, 3000);
    return () => clearInterval(interval);
  }, []);

  if (loading && !stats) return <Loading label="Loading node statistics…" />;
  if (error && !stats) return <ErrorState error={error} onRetry={fetchStats} />;

  const cacheRatio =
    stats.cache_limit_bytes > 0 ? stats.cache_used_bytes / stats.cache_limit_bytes : 0;

  return (
    <>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "1.5rem" }}>
        <h1 className="admin-page-title" style={{ margin: 0 }}>Overview</h1>
        <span
          style={{
            fontSize: "0.75rem",
            backgroundColor: "#ecfdf5",
            color: "#047857",
            padding: "0.25rem 0.75rem",
            borderRadius: "9999px",
            border: "1px solid #a7f3d0",
            fontWeight: "600",
            display: "flex",
            alignItems: "center",
            gap: "0.4rem",
          }}
        >
          <span style={{ width: "8px", height: "8px", borderRadius: "50%", backgroundColor: "#10b981", display: "inline-block" }}></span>
          Live Counter Active (3s refresh)
        </span>
      </div>

      {/* Prominent Live Bandwidth Hero Banner */}
      <div
        style={{
          background: "linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%)",
          color: "#ffffff",
          borderRadius: "12px",
          padding: "2rem",
          marginBottom: "2rem",
          boxShadow: "0 10px 15px -3px rgba(59, 130, 246, 0.3)",
        }}
      >
        <span style={{ textTransform: "uppercase", fontSize: "0.75rem", tracking: "0.05em", opacity: 0.9, fontWeight: "700" }}>
          Headline Impact Metric
        </span>
        <h2 style={{ fontSize: "2.5rem", fontWeight: "800", margin: "0.5rem 0" }}>
          {formatBytes(stats.bandwidth_saved_bytes)}
        </h2>
        <p style={{ margin: 0, opacity: 0.9, fontSize: "0.95rem" }}>
          Total external bandwidth saved across the campus network by local RIPPLE node caching.
        </p>
      </div>

      <div className="stat-grid">
        <StatCard
          label="Cache used"
          value={formatBytes(stats.cache_used_bytes)}
          hint={`of ${formatBytes(stats.cache_limit_bytes)} (${Math.round(cacheRatio * 100)}%)`}
          meter={cacheRatio}
        />
        <StatCard label="Files cached" value={stats.total_files.toLocaleString()} hint="Currently on this node" />
        <StatCard
          label="Offline Submissions"
          value={(stats.total_submissions || 0).toLocaleString()}
          hint={`${stats.synced_submissions || 0} synced · ${stats.queued_submissions || 0} queued`}
        />
      </div>

      <div className="panel-grid two" style={{ marginTop: "2rem" }}>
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
          <div className="panel">
            <h2>Offline Assignment Queue</h2>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem", marginTop: "1rem" }}>
              <div style={{ padding: "1rem", background: "#f0fdf4", borderRadius: "8px", border: "1px solid #bbf7d0" }}>
                <span style={{ fontSize: "0.875rem", color: "#166534", fontWeight: "600", display: "block" }}>Synced to Cloud</span>
                <span style={{ fontSize: "1.5rem", fontWeight: "700", color: "#15803d" }}>{stats.synced_submissions || 0}</span>
              </div>
              <div style={{ padding: "1rem", background: "#fffbeb", borderRadius: "8px", border: "1px solid #fef3c7" }}>
                <span style={{ fontSize: "0.875rem", color: "#92400e", fontWeight: "600", display: "block" }}>Queued Locally</span>
                <span style={{ fontSize: "1.5rem", fontWeight: "700", color: "#b45309" }}>{stats.queued_submissions || 0}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </>
  );
}

