import { useState } from "react";
import { api, ApiError } from "../api";
import { Loading } from "../components/States.jsx";

function FormattedMarkdown({ text }) {
  if (!text) return null;

  const lines = text.split("\n");
  const elements = [];

  lines.forEach((line, idx) => {
    const trimmed = line.trim();
    if (!trimmed) {
      elements.push(<div key={idx} style={{ height: "6px" }} />);
      return;
    }

    if (trimmed.startsWith("### ")) {
      elements.push(
        <h3 key={idx} style={{ fontSize: "17px", fontWeight: "700", margin: "14px 0 8px", color: "var(--ink)", fontFamily: "var(--font-display)" }}>
          {parseInline(trimmed.replace(/^###\s+/, ""))}
        </h3>
      );
      return;
    }
    if (trimmed.startsWith("## ") || (trimmed.startsWith("**") && trimmed.endsWith("**"))) {
      const headingText = trimmed.replace(/^##\s+/, "").replace(/^\*\*/, "").replace(/\*\*$/, "");
      elements.push(
        <h4 key={idx} style={{ fontSize: "15px", fontWeight: "700", margin: "12px 0 6px", color: "var(--ink)", fontFamily: "var(--font-display)" }}>
          {parseInline(headingText)}
        </h4>
      );
      return;
    }

    if (trimmed.startsWith("> ")) {
      elements.push(
        <blockquote key={idx} style={{ background: "rgba(14, 124, 134, 0.06)", borderLeft: "3.5px solid var(--ripple)", margin: "10px 0", padding: "10px 14px", borderRadius: "0 8px 8px 0", fontSize: "14px", color: "var(--ink)", lineHeight: "1.5" }}>
          {parseInline(trimmed.replace(/^>\s+/, ""))}
        </blockquote>
      );
      return;
    }

    if (/^\d+\.\s+/.test(trimmed)) {
      const match = trimmed.match(/^(\d+\.)\s+(.*)/);
      elements.push(
        <div key={idx} style={{ display: "flex", gap: "8px", margin: "5px 0", fontSize: "14.5px" }}>
          <span style={{ fontWeight: "700", color: "var(--ripple)", minWidth: "20px" }}>{match ? match[1] : "•"}</span>
          <div>{parseInline(match ? match[2] : trimmed)}</div>
        </div>
      );
      return;
    }
    if (trimmed.startsWith("- ") || trimmed.startsWith("* ")) {
      elements.push(
        <div key={idx} style={{ display: "flex", gap: "8px", margin: "4px 0", fontSize: "14.5px" }}>
          <span style={{ color: "var(--ripple)", fontWeight: "bold" }}>•</span>
          <div>{parseInline(trimmed.replace(/^[-*]\s+/, ""))}</div>
        </div>
      );
      return;
    }

    elements.push(
      <p key={idx} style={{ margin: "5px 0", fontSize: "14.5px", lineHeight: "1.6", color: "var(--ink)" }}>
        {parseInline(trimmed)}
      </p>
    );
  });

  return <div>{elements}</div>;
}

function parseInline(text) {
  const parts = text.split(/(\*\*.*?\*\*|`.*?`|\*.*?\*)/g);
  return parts.map((part, i) => {
    if (part.startsWith("**") && part.endsWith("**")) {
      return <strong key={i} style={{ fontWeight: "700", color: "var(--ink)" }}>{part.slice(2, -2)}</strong>;
    }
    if (part.startsWith("`") && part.endsWith("`")) {
      return (
        <code key={i} style={{ background: "rgba(14, 124, 134, 0.08)", padding: "2px 6px", borderRadius: "4px", fontSize: "13px", fontFamily: "var(--font-mono)", color: "var(--ripple-deep)", border: "1px solid rgba(14, 124, 134, 0.15)" }}>
          {part.slice(1, -1)}
        </code>
      );
    }
    if (part.startsWith("*") && part.endsWith("*") && !part.startsWith("**")) {
      return <em key={i} style={{ fontStyle: "italic", color: "var(--ink-soft)" }}>{part.slice(1, -1)}</em>;
    }
    return part;
  });
}

export default function AIAssistant() {
  const [prompt, setPrompt] = useState("");
  const [courseCode, setCourseCode] = useState("CSM 376");
  const [mode, setMode] = useState("qa");
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  const [error, setError] = useState(null);

  const handleQuery = async (e) => {
    e.preventDefault();
    if (!prompt.trim()) return;

    setLoading(true);
    setError(null);
    try {
      const data = await api.queryAI({
        prompt: prompt.trim(),
        course_code: courseCode.trim(),
        mode,
      });
      setResponse(data);
    } catch (err) {
      if (err instanceof ApiError && err.code === 502) {
        setError("AI service is currently unavailable – please try again later.");
      } else {
        setError(err instanceof ApiError ? err.message : "AI query failed");
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="page container" style={{ maxWidth: "860px" }}>
      <div className="hero" style={{ paddingBottom: "16px" }}>
        <h1>AI Study Assistant</h1>
        <p>
          Ask questions, generate course summaries, and create revision practice questions grounded directly in local cached course documents.
        </p>
      </div>

      {/* Mode Selection Tabs */}
      <div style={{ display: "flex", gap: "8px", margin: "16px 0 20px", flexWrap: "wrap" }}>
        <button
          type="button"
          onClick={() => setMode("qa")}
          className={`btn ${mode === "qa" ? "btn-primary" : "btn-quiet"}`}
          style={{ borderRadius: "999px", padding: "8px 18px", fontSize: "13.5px" }}
        >
          💬 Ask Question
        </button>
        <button
          type="button"
          onClick={() => setMode("summary")}
          className={`btn ${mode === "summary" ? "btn-primary" : "btn-quiet"}`}
          style={{ borderRadius: "999px", padding: "8px 18px", fontSize: "13.5px" }}
        >
          📝 Summarize Material
        </button>
        <button
          type="button"
          onClick={() => setMode("practice")}
          className={`btn ${mode === "practice" ? "btn-primary" : "btn-quiet"}`}
          style={{ borderRadius: "999px", padding: "8px 18px", fontSize: "13.5px" }}
        >
          🎯 Generate Practice Questions
        </button>
      </div>

      {/* Query Form Panel */}
      <div className="panel" style={{ marginBottom: "24px" }}>
        <form onSubmit={handleQuery} style={{ display: "grid", gap: "16px" }}>
          <div style={{ display: "grid", gap: "14px", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))" }}>
            <div className="field">
              <label>Course Code</label>
              <input
                type="text"
                value={courseCode}
                onChange={(e) => setCourseCode(e.target.value)}
                placeholder="e.g. CSM 376, CSM352"
              />
            </div>
          </div>

          <div className="field">
            <label>
              {mode === "qa"
                ? "Your Study Question"
                : mode === "summary"
                ? "Topic or Document to Summarize"
                : "Revision Topic"}
            </label>
            <textarea
              rows={3}
              value={prompt}
              onChange={(e) => setPrompt(e.target.value)}
              placeholder={
                mode === "qa"
                  ? "e.g. Explain Python indentation rules or Unit of Work pattern..."
                  : mode === "summary"
                  ? "e.g. Summarize Chapter 6 on Unit of Work and Repository..."
                  : "e.g. Generate 3 multiple choice questions on domain modeling..."
              }
              style={{
                width: "100%",
                padding: "10px 14px",
                borderRadius: "var(--radius-sm)",
                border: "1px solid var(--line)",
                font: "inherit",
                color: "var(--ink)",
                background: "#fff",
                resize: "vertical",
              }}
            />
          </div>

          <div>
            <button
              type="submit"
              disabled={loading || !prompt.trim()}
              className="btn btn-primary"
            >
              {loading ? "Analyzing Document Material..." : "Ask AI Assistant"}
            </button>
          </div>
        </form>
      </div>

      {/* Response State */}
      {loading && <Loading label="Consulting RIPPLE Grounded AI Assistant..." />}

      {error && (
        <div
          style={{
            padding: "14px 18px",
            backgroundColor: "var(--alert-bg)",
            color: "var(--alert)",
            borderRadius: "var(--radius)",
            border: "1px solid rgba(179, 64, 47, 0.2)",
            marginBottom: "20px",
            fontSize: "14px",
            fontWeight: "600",
          }}
        >
          {error}
        </div>
      )}

      {response && !loading && (
        <div className="panel" style={{ background: "#ffffff", padding: "22px" }}>
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              marginBottom: "16px",
              paddingBottom: "12px",
              borderBottom: "1px solid var(--line)",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
              <span style={{ fontSize: "18px" }}>🤖</span>
              <h2 style={{ fontSize: "16px", fontWeight: "700", color: "var(--ink)", fontFamily: "var(--font-display)" }}>
                AI Assistant Response
              </h2>
            </div>
            <span style={{ fontSize: "12px", color: "var(--ink-soft)", fontVariantNumeric: "tabular-nums" }}>
              {new Date(response.generated_at).toLocaleTimeString()}
            </span>
          </div>

          <FormattedMarkdown text={response.answer} />

          {response.sources && response.sources.length > 0 && (
            <div
              style={{
                marginTop: "20px",
                padding: "12px 16px",
                background: "var(--paper)",
                borderRadius: "var(--radius-sm)",
                border: "1px solid var(--line)",
              }}
            >
              <span
                style={{
                  fontSize: "11.5px",
                  fontWeight: "700",
                  letterSpacing: "0.05em",
                  textTransform: "uppercase",
                  color: "var(--ink-soft)",
                  display: "block",
                  marginBottom: "8px",
                }}
              >
                Source Documents Referenced:
              </span>
              <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
                {response.sources.map((src, i) => (
                  <span
                    key={i}
                    className="badge course"
                    style={{
                      background: "#fff",
                      border: "1px solid var(--line)",
                      color: "var(--ripple-deep)",
                      padding: "4px 10px",
                      fontSize: "12px",
                      fontWeight: "600",
                    }}
                  >
                    📄 {src}
                  </span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
