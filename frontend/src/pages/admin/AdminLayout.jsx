import { NavLink, Link, Outlet } from "react-router-dom";
import RippleMark from "../../components/RippleMark.jsx";

/**
 * Admin shell (Week 4 deliverable). Tab navigation across the three
 * pages that exist now; Analytics tabs (heatmap, ML accuracy, crawler
 * log) join in Week 6.
 */
export default function AdminLayout() {
  const tab = ({ isActive }) => `admin-tab${isActive ? " active" : ""}`;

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
