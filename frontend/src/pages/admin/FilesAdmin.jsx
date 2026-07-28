import { useState } from "react";
import { api } from "../../api/index.js";
import { useApi } from "../../hooks/useApi.js";
import { CONFIG } from "../../config.js";
import Badge from "../../components/Badge.jsx";
import { EmptyState, ErrorState, Loading } from "../../components/States.jsx";
import { fileKind, formatBytes, formatDateShort } from "../../utils/format.js";

/**
 * Admin file management (Week 4 deliverable).
 *   - Table of cached files (GET /files)
 *   - Evict from cache      (DELETE /admin/files/{id})
 *   - Manual fetch          (POST /admin/fetch)
 */
export default function FilesAdmin() {
  const { data, loading, error, reload } = useApi(() => api.listFiles({ limit: 100 }), []);
  const [busyId, setBusyId] = useState(null);
  const [message, setMessage] = useState(null); // { tone: "ok"|"bad", text }

  async function handleEvict(file) {
    const sure = window.confirm(
      `Evict "${file.name}" from the cache?\n\nStudents will trigger a fresh internet fetch the next time it is requested.`
    );
    if (!sure) return;
    setBusyId(file.id);
    setMessage(null);
    try {
      await api.evictFile(file.id);
      setMessage({ tone: "ok", text: `Evicted "${file.name}".` });
      reload();
    } catch (err) {
      setMessage({ tone: "bad", text: err.message });
    } finally {
      setBusyId(null);
    }
  }

  const files = data?.files ?? [];

  return (
    <>
      <h1 className="admin-page-title">Files</h1>

      <FetchForm
        onDone={(result) => {
          setMessage(result);
          reload();
        }}
      />

      {message && <p className={`notice ${message.tone}`}>{message.text}</p>}

      {loading && <Loading label="Loading cached files…" />}
      {!loading && error && <ErrorState error={error} onRetry={reload} />}
      {!loading && !error && files.length === 0 && (
        <EmptyState title="Cache is empty">
          Fetch a URL above, or wait for the crawler's next run.
        </EmptyState>
      )}

      {!loading && !error && files.length > 0 && (
        <div className="panel table-wrap">
          <table className="data-table">
            <thead>
              <tr>
                <th>File</th>
                <th>Course</th>
                <th>Type</th>
                <th className="num">Size</th>
                <th className="num">Downloads</th>
                <th>Cached</th>
                <th aria-label="Actions" />
              </tr>
            </thead>
            <tbody>
              {files.map((f) => (
                <tr key={f.id}>
                  <td>
                    {f.name} {f.is_pinned && <Badge variant="pinned">Pinned</Badge>}
                  </td>
                  <td>{f.course_code}</td>
                  <td>{fileKind(f.content_type)}</td>
                  <td className="num">{formatBytes(f.file_size)}</td>
                  <td className="num">{f.access_count.toLocaleString()}</td>
                  <td>{formatDateShort(f.fetch_date)}</td>
                  <td>
                    <button
                      className="btn btn-danger btn-sm"
                      disabled={busyId === f.id}
                      onClick={() => handleEvict(f)}
                    >
                      {busyId === f.id ? "Evicting…" : "Evict"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}

/** POST /admin/fetch form: cache an external URL right now. */
function FetchForm({ onDone }) {
  const [url, setUrl] = useState("");
  const [year, setYear] = useState(CONFIG.YEARS[0]?.code ?? "");
  const [courseCode, setCourseCode] = useState("");
  const [busy, setBusy] = useState(false);

  const courses = CONFIG.YEARS.find((y) => y.code === year)?.courses ?? [];

  async function submit() {
    if (!url || !courseCode) {
      onDone({ tone: "bad", text: "URL and course are both required." });
      return;
    }
    setBusy(true);
    try {
      const res = await api.adminFetch({ url, dept: CONFIG.DEPT, course_code: courseCode });
      onDone({
        tone: "ok",
        text:
          res.status === "already_exists"
            ? `Already cached as file #${res.file_id} (${formatBytes(res.file_size)}).`
            : `Cached as file #${res.file_id} · ${formatBytes(res.file_size)} · SHA-256 verified.`,
      });
      setUrl("");
    } catch (err) {
      onDone({ tone: "bad", text: err.message });
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="panel">
      <h2>Cache a URL now</h2>
      <div className="form-grid">
        <div className="field">
          <label htmlFor="fetch-url">Resource URL</label>
          <input
            id="fetch-url"
            type="url"
            value={url}
            placeholder="https://drive.google.com/…"
            onChange={(e) => setUrl(e.target.value)}
          />
        </div>
        <div className="field">
          <label htmlFor="fetch-year">Year</label>
          <select
            id="fetch-year"
            value={year}
            onChange={(e) => {
              setYear(e.target.value);
              setCourseCode("");
            }}
          >
            {CONFIG.YEARS.map((y) => (
              <option key={y.code} value={y.code}>
                {y.name}
              </option>
            ))}
          </select>
        </div>
        <div className="field">
          <label htmlFor="fetch-course">Course</label>
          <select
            id="fetch-course"
            value={courseCode}
            onChange={(e) => setCourseCode(e.target.value)}
          >
            <option value="">Select…</option>
            {courses.map((c) => (
              <option key={c.code} value={c.code}>
                {c.code}
              </option>
            ))}
          </select>
        </div>
        <button className="btn btn-primary" onClick={submit} disabled={busy}>
          {busy ? "Fetching…" : "Fetch & cache"}
        </button>
      </div>
    </div>
  );
}
