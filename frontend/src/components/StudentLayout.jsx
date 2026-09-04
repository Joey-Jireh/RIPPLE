import { Link, Outlet } from "react-router-dom";
import RippleMark from "./RippleMark.jsx";
import { CONFIG } from "../config.js";

/**
 * Shell for every student-facing page (Week 2 deliverable):
 * dark top bar with the ripple mark, page content, quiet footer.
 */
export default function StudentLayout() {
  return (
    <>
      <header className="topbar">
        <div className="container topbar-inner">
          <Link to="/" className="brand" aria-label="RIPPLE home">
            <RippleMark />
            <span className="brand-name">RIPPLE</span>
            <span className="brand-tag">Campus files. Zero data.</span>
          </Link>
          <nav className="topbar-nav" style={{ display: "flex", gap: "1rem", marginLeft: "2rem" }}>
            <Link to="/" className="topbar-link">
              Browse
            </Link>
            <Link to="/ai-assistant" className="topbar-link">
              AI Assistant
            </Link>
            <Link to="/submissions" className="topbar-link">
              Submissions
            </Link>
          </nav>
          <div className="topbar-spacer" />
          <Link to="/admin" className="topbar-link">
            Admin
          </Link>
        </div>
      </header>

      <main className="container page">
        <Outlet />
      </main>

      <footer className="footer">
        RIPPLE v1.0 · Group 1, Dept. of Computer Science, KNUST
        {CONFIG.USE_MOCK && " · running on mock data"}
      </footer>
    </>
  );
}
