import { useEffect, useState } from "react";
import { api, ApiError } from "../api";
import Badge from "../components/Badge.jsx";
import { EmptyState, ErrorState, Loading } from "../components/States.jsx";

export default function Submissions() {
  const [studentId, setStudentId] = useState("");
  const [courseCode, setCourseCode] = useState("");
  const [selectedFile, setSelectedFile] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  // Filter/Search state (persisted in localStorage)
  const [searchStudentId, setSearchStudentId] = useState("");

  const [submissions, setSubmissions] = useState([]);
  const [total, setTotal] = useState(0);
  const [queuedCount, setQueuedCount] = useState(0);
  const [syncedCount, setSyncedCount] = useState(0);

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [latestReceipt, setLatestReceipt] = useState(null);
  const [copiedHash, setCopiedHash] = useState(false);

  // Initialize studentId from localStorage on mount
  useEffect(() => {
    const savedId = localStorage.getItem("ripple_student_id") || "";
    if (savedId) {
      setStudentId(savedId);
      setSearchStudentId(savedId);
      loadSubmissionsForStudent(savedId);
    } else {
      loadSubmissionsForStudent("");
    }
  }, []);

  const loadSubmissionsForStudent = async (sid) => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.getSubmissions({ student_identifier: sid.trim() || undefined });
      setSubmissions(data.submissions || []);
      setTotal(data.total || 0);
      setQueuedCount(data.queued_count || 0);
      setSyncedCount(data.synced_count || 0);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Failed to load submissions");
    } finally {
      setLoading(false);
    }
  };

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    if (searchStudentId.trim()) {
      localStorage.setItem("ripple_student_id", searchStudentId.trim());
      setStudentId(searchStudentId.trim());
    } else {
      localStorage.removeItem("ripple_student_id");
    }
    loadSubmissionsForStudent(searchStudentId);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!studentId.trim() || !courseCode.trim() || !selectedFile) {
      setError("Please enter your Student ID, Course Code, and select a file.");
      return;
    }

    setSubmitting(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append("file", selectedFile);
      formData.append("student_identifier", studentId.trim());
      formData.append("course_code", courseCode.trim().toUpperCase());

      localStorage.setItem("ripple_student_id", studentId.trim());
      setSearchStudentId(studentId.trim());

      const result = await api.uploadSubmission(formData);
      setLatestReceipt(result);
      setSelectedFile(null);
      
      loadSubmissionsForStudent(studentId.trim());
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Submission failed.");
    } finally {
      setSubmitting(false);
    }
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    setCopiedHash(true);
    setTimeout(() => setCopiedHash(false), 2500);
  };

  return (
    <div className="page container" style={{ maxWidth: "880px" }}>
      <div className="hero" style={{ paddingBottom: "16px" }}>
        <h1>Offline Assignment Submissions</h1>
        <p>
          Submit coursework directly to the local RIPPLE node over Wi-Fi without an internet connection. Submissions are time-stamped locally and assigned cryptographic SHA-256 fingerprint receipts.
        </p>
      </div>

      {/* Student ID History Lookup Bar */}
      <div className="panel" style={{ marginBottom: "20px", background: "var(--paper)" }}>
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: "12px" }}>
          <div>
            <span style={{ fontWeight: "700", fontSize: "14px", color: "var(--ink)", display: "block" }}>
              🔍 Submission History Lookup
            </span>
            <span style={{ fontSize: "12.5px", color: "var(--ink-soft)" }}>
              Enter your Student ID to retrieve past submissions on any device.
            </span>
          </div>
          <form onSubmit={handleSearchSubmit} style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
            <input
              type="text"
              value={searchStudentId}
              onChange={(e) => setSearchStudentId(e.target.value)}
              placeholder="Student ID (e.g. 20876543)"
              style={{
                padding: "8px 12px",
                borderRadius: "var(--radius-sm)",
                border: "1px solid var(--line)",
                fontSize: "13.5px",
                width: "210px",
                outline: "none",
              }}
            />
            <button type="submit" className="btn btn-primary btn-sm">
              Find History
            </button>
            {searchStudentId && (
              <button
                type="button"
                className="btn btn-quiet btn-sm"
                onClick={() => {
                  setSearchStudentId("");
                  localStorage.removeItem("ripple_student_id");
                  loadSubmissionsForStudent("");
                }}
              >
                Clear
              </button>
            )}
          </form>
        </div>
      </div>

      {error && (
        <div
          style={{
            padding: "12px 16px",
            backgroundColor: "var(--alert-bg)",
            color: "var(--alert)",
            borderRadius: "var(--radius-sm)",
            border: "1px solid rgba(179, 64, 47, 0.2)",
            marginBottom: "20px",
            fontSize: "14px",
            fontWeight: "600",
          }}
        >
          {error}
        </div>
      )}

      {/* Newly Created Submission Receipt Banner */}
      {latestReceipt && (
        <div
          style={{
            background: "linear-gradient(135deg, var(--ink) 0%, var(--ripple-deep) 100%)",
            color: "#ffffff",
            borderRadius: "var(--radius)",
            padding: "20px",
            marginBottom: "24px",
            boxShadow: "0 4px 12px rgba(13, 46, 54, 0.15)",
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "10px" }}>
            <span style={{ fontSize: "11.5px", textTransform: "uppercase", letterSpacing: "0.06em", fontWeight: "700", backgroundColor: "rgba(185, 230, 225, 0.2)", color: "var(--aqua)", padding: "3px 8px", borderRadius: "999px" }}>
              📜 Official Digital Submission Receipt
            </span>
            <button
              onClick={() => setLatestReceipt(null)}
              style={{ background: "none", border: "none", color: "#ffffff", cursor: "pointer", fontSize: "1.1rem" }}
            >
              ✕
            </button>
          </div>
          <h3 style={{ fontSize: "18px", fontWeight: "700", margin: "0 0 10px 0", color: "#ffffff", fontFamily: "var(--font-display)" }}>
            Assignment Logged & Validated by Node
          </h3>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))", gap: "10px", fontSize: "13.5px", background: "rgba(0,0,0,0.2)", padding: "12px 14px", borderRadius: "8px", marginBottom: "12px" }}>
            <div><strong>Student ID:</strong> {latestReceipt.student_identifier}</div>
            <div><strong>Course Code:</strong> {latestReceipt.course_code}</div>
            <div><strong>File Name:</strong> {latestReceipt.file_name}</div>
            <div><strong>Node Timestamp:</strong> {new Date(latestReceipt.submitted_at).toLocaleString()}</div>
          </div>
          <div>
            <span style={{ fontSize: "12px", opacity: 0.9, display: "block", marginBottom: "4px" }}>
              Cryptographic SHA-256 Receipt Hash:
            </span>
            <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
              <code style={{ background: "rgba(0,0,0,0.35)", padding: "6px 10px", borderRadius: "6px", fontSize: "12px", wordBreak: "break-all", flex: 1, fontFamily: "var(--font-mono)", color: "var(--aqua)" }}>
                {latestReceipt.sha256_hash}
              </code>
              <button
                type="button"
                onClick={() => copyToClipboard(latestReceipt.sha256_hash)}
                style={{
                  padding: "6px 14px",
                  backgroundColor: "#ffffff",
                  color: "var(--ink)",
                  fontWeight: "700",
                  fontSize: "12px",
                  borderRadius: "999px",
                  border: "none",
                  cursor: "pointer",
                  whiteSpace: "nowrap",
                }}
              >
                {copiedHash ? "✓ Copied!" : "Copy Hash"}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Upload Submission Form Panel */}
      <div className="panel" style={{ marginBottom: "24px" }}>
        <h2 style={{ fontSize: "17px", fontWeight: "700", marginBottom: "14px", color: "var(--ink)", fontFamily: "var(--font-display)" }}>
          Submit Coursework File
        </h2>
        <form onSubmit={handleSubmit} style={{ display: "grid", gap: "14px" }}>
          <div className="form-grid">
            <div className="field">
              <label>Student ID / Index No.</label>
              <input
                type="text"
                value={studentId}
                onChange={(e) => setStudentId(e.target.value)}
                placeholder="e.g. 20876543"
              />
            </div>
            <div className="field">
              <label>Course Code</label>
              <input
                type="text"
                value={courseCode}
                onChange={(e) => setCourseCode(e.target.value)}
                placeholder="e.g. CSM352, CSM376"
              />
            </div>
          </div>

          <div className="field">
            <label>Assignment File (PDF, Word, PowerPoint, ZIP, max 50 MB)</label>
            <input
              type="file"
              onChange={(e) => setSelectedFile(e.target.files[0] || null)}
              style={{
                width: "100%",
                padding: "8px 12px",
                borderRadius: "var(--radius-sm)",
                border: "1px solid var(--line)",
                background: "#fff",
              }}
            />
          </div>

          <div>
            <button
              type="submit"
              disabled={submitting}
              className="btn btn-primary"
            >
              {submitting ? "Hashing & Logging..." : "Submit Coursework"}
            </button>
          </div>
        </form>
      </div>

      {/* History Section Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: "12px", flexWrap: "wrap", gap: "8px" }}>
        <div>
          <h2 style={{ fontSize: "17px", fontWeight: "700", color: "var(--ink)", fontFamily: "var(--font-display)" }}>
            Submission History {studentId ? `for ID ${studentId}` : ""}
          </h2>
          <p style={{ fontSize: "13px", color: "var(--ink-soft)", margin: "2px 0 0" }}>
            Total: {total} | Validated: {syncedCount} | Pending: {queuedCount}
          </p>
        </div>
        <div>
          <span className="badge ok" style={{ padding: "4px 10px", fontSize: "12px" }}>
            🟢 Automatic Node Sync Active
          </span>
        </div>
      </div>

      {/* History Table */}
      {loading ? (
        <Loading label="Loading submission history..." />
      ) : error ? (
        <ErrorState message={error} onRetry={() => loadSubmissionsForStudent(studentId)} />
      ) : submissions.length === 0 ? (
        <EmptyState title="No submissions found">
          {studentId
            ? `No coursework submitted yet for Student ID ${studentId}. Submit a file above.`
            : "No coursework submitted yet. Upload a file above to test offline queueing."}
        </EmptyState>
      ) : (
        <div className="panel table-wrap" style={{ padding: 0, overflow: "hidden" }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Course</th>
                <th>Student ID</th>
                <th>File Name</th>
                <th>SHA-256 Hash</th>
                <th>Submitted At</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {submissions.map((sub) => (
                <tr key={sub.id}>
                  <td style={{ fontWeight: "700", color: "var(--ink)" }}>{sub.course_code}</td>
                  <td>{sub.student_identifier}</td>
                  <td>{sub.file_name}</td>
                  <td style={{ fontFamily: "var(--font-mono)", fontSize: "12px" }}>
                    <button
                      type="button"
                      onClick={() => copyToClipboard(sub.sha256_hash)}
                      title="Click to copy full SHA-256 hash"
                      style={{ background: "none", border: "none", padding: 0, color: "var(--ripple)", cursor: "pointer", fontFamily: "inherit" }}
                    >
                      {sub.sha256_hash.substring(0, 12)}…
                    </button>
                  </td>
                  <td style={{ color: "var(--ink-soft)", fontSize: "12.5px" }}>
                    {new Date(sub.submitted_at).toLocaleString()}
                  </td>
                  <td>
                    <Badge variant={sub.synced ? "ok" : "sun"}>
                      {sub.synced ? "Node Validated" : "Queued Locally"}
                    </Badge>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
