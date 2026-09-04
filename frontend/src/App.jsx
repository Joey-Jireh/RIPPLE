import { BrowserRouter, Route, Routes } from "react-router-dom";
import StudentLayout from "./components/StudentLayout.jsx";
import Browse from "./pages/Browse.jsx";
import FileDetail from "./pages/FileDetail.jsx";
import Submissions from "./pages/Submissions.jsx";
import AIAssistant from "./pages/AIAssistant.jsx";
import AdminLayout from "./pages/admin/AdminLayout.jsx";
import Overview from "./pages/admin/Overview.jsx";
import FilesAdmin from "./pages/admin/FilesAdmin.jsx";
import Health from "./pages/admin/Health.jsx";
import { EmptyState } from "./components/States.jsx";

/**
 * Route map:
 *
 *   /                 Student: browse + search cached files
 *   /files/:id        Student: file detail + download
 *   /ai-assistant     Student: AI study assistant
 *   /submissions      Student: offline assignment submissions
 *   /admin            Admin:   overview stats
 *   /admin/files      Admin:   manage cache (fetch / evict)
 *   /admin/health     Admin:   node health
 */
export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<StudentLayout />}>
          <Route index element={<Browse />} />
          <Route path="files/:id" element={<FileDetail />} />
          <Route path="ai-assistant" element={<AIAssistant />} />
          <Route path="submissions" element={<Submissions />} />
          <Route
            path="*"
            element={
              <EmptyState title="Page not found">
                That page does not exist. Head back to the file browser.
              </EmptyState>
            }
          />
        </Route>
        <Route path="/admin" element={<AdminLayout />}>
          <Route index element={<Overview />} />
          <Route path="files" element={<FilesAdmin />} />
          <Route path="health" element={<Health />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}
