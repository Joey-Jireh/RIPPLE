import { useState, useEffect } from "react";
import { NavLink, Link, Outlet } from "react-router-dom";
import RippleMark from "../../components/RippleMark.jsx";
import { CONFIG } from "../../config.js";

/**
 * Admin shell with Password Protection Gate (Zero-Auth Admin Security).
 * Demands CONFIG.ADMIN_KEY before granting access to confidential admin panels.
 */
export default function AdminLayout() {
  const [authenticated, setAuthenticated] = useState(false);
  const [inputKey, setInputKey] = useState("");
  const [errorMsg, setErrorMsg] = useState("");

  useEffect(() => {
    const isAuthed = sessionStorage.getItem("ripple_admin_authed") === "true";
    setAuthenticated(isAuthed);
  }, []);

  const handleLogin = (e) => {
    e.preventDefault();
    if (inputKey.trim() === CONFIG.ADMIN_KEY) {
      sessionStorage.setItem("ripple_admin_authed", "true");
      setAuthenticated(true);
      setErrorMsg("");
    } else {
      setErrorMsg("Invalid Admin Secret Key. Access denied.");
    }
  };

  const handleLock = () => {
    sessionStorage.removeItem("ripple_admin_authed");
    setAuthenticated(false);
    setInputKey("");
  };

  const tab = ({ isActive }) => `admin-tab${isActive ? " active" : ""}`;

  if (!authenticated) {
    return (
      <div
        style={{
          minHeight: "80vh",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          padding: "1rem",
        }}
      >
        <div
          style={{
            background: "#ffffff",
            borderRadius: "12px",
            padding: "2.5rem",
            maxWidth: "440px",
            width: "100%",
            boxShadow: "0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1)",
            border: "1px solid #e2e8f0",
            textAlign: "center",
          }}
        >
          <div
            style={{
              width: "56px",
              height: "56px",
              backgroundColor: "#eff6ff",
              color: "#2563eb",
              borderRadius: "50%",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              margin: "0 auto 1.25rem auto",
              fontSize: "1.5rem",
            }}
          >
            🔒
          </div>

          <h1 style={{ fontSize: "1.5rem", fontWeight: "700", marginBottom: "0.5rem", color: "#0f172a" }}>
            Admin Access Required
          </h1>
          <p style={{ fontSize: "0.875rem", color: "#64748b", marginBottom: "1.75rem" }}>
            The RIPPLE node admin panel is restricted. Please enter the node administrator secret key to proceed.
          </p>

          {errorMsg && (
            <div
              style={{
                padding: "0.75rem",
                borderRadius: "6px",
                backgroundColor: "#fef2f2",
                color: "#991b1b",
                fontSize: "0.875rem",
                marginBottom: "1.25rem",
                border: "1px solid #fecaca",
              }}
            >
              {errorMsg}
            </div>
          )}

          <form onSubmit={handleLogin} style={{ display: "grid", gap: "1rem" }}>
            <input
              type="password"
              value={inputKey}
              onChange={(e) => setInputKey(e.target.value)}
              placeholder="Enter Admin Secret Key"
              autoFocus
              style={{
                padding: "0.75rem 1rem",
                borderRadius: "8px",
                border: "1px solid #cbd5e1",
                fontSize: "0.95rem",
                width: "100%",
              }}
            />
            <button
              type="submit"
              style={{
                padding: "0.75rem 1.5rem",
                backgroundColor: "#1e3a8a",
                color: "#ffffff",
                fontWeight: "600",
                fontSize: "0.95rem",
                borderRadius: "8px",
                border: "none",
                cursor: "pointer",
                transition: "background-color 0.2s",
              }}
            >
              Unlock Admin Panel
            </button>
          </form>

          <div style={{ marginTop: "1.75rem", paddingTop: "1.25rem", borderTop: "1px solid #f1f5f9" }}>
            <Link to="/" style={{ color: "#64748b", textDecoration: "none", fontSize: "0.875rem" }}>
              ← Return to Student Portal
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="admin-shell">
      <nav className="admin-nav">
        <div className="container admin-nav-inner">
          <Link to="/" className="admin-title" style={{ color: "inherit", textDecoration: "none" }}>
            <RippleMark size={22} />
            RIPPLE <span className="sub">Admin</span>
          </Link>
          <div className="admin-tabs">
            <NavLink to="/admin" end className={tab}>
              Overview
            </NavLink>
            <NavLink to="/admin/files" className={tab}>
              Files
            </NavLink>
            <NavLink to="/admin/health" className={tab}>
              Health
            </NavLink>
          </div>
          <div className="topbar-spacer" />
          <button
            onClick={handleLock}
            style={{
              background: "rgba(255, 255, 255, 0.1)",
              border: "1px solid rgba(255, 255, 255, 0.2)",
              color: "#ffffff",
              padding: "0.35rem 0.75rem",
              borderRadius: "6px",
              fontSize: "0.75rem",
              fontWeight: "600",
              cursor: "pointer",
              marginRight: "1rem",
            }}
            title="Lock Admin Session"
          >
            🔒 Lock Admin
          </button>
          <Link to="/" className="topbar-link">
            Student view
          </Link>
        </div>
      </nav>

      <main className="container page">
        <Outlet />
      </main>
    </div>
  );
}
