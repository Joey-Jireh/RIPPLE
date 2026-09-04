/**
 * Real implementation of the API contract - used when CONFIG.USE_MOCK
 * is false (Week 4 integration checkpoint onwards).
 *
 * Every function maps 1:1 to a contract endpoint. Field names are the
 * backend's field names - no renaming in this layer.
 */
import { CONFIG } from "../config.js";
import { request } from "./client.js";

/* ---------------- Student-facing (no auth) ---------------- */

/** GET /files?dept=&course=&q=&limit=&offset= */
export async function listFiles({ dept, course, year, q, limit, offset } = {}) {
  const data = await request("/files", { params: { dept, course, q, limit, offset } });
  if (year && !course && data?.files) {
    const yearCourses = new Set(
      (CONFIG.YEARS.find((y) => y.code === year)?.courses ?? []).map((c) => c.code)
    );
    data.files = data.files.filter((f) => yearCourses.has(f.course_code));
  }
  return data;
}

/** GET /files/{id} */
export function getFile(id) {
  return request(`/files/${id}`);
}

/**
 * GET /files/{id}/download streams the file itself, so we never fetch()
 * it - we hand the browser a plain URL (anchor tag / window.location).
 * The backend sets Content-Disposition and counts the access.
 */
export function fileDownloadUrl(id) {
  return `${CONFIG.API_BASE_URL}/files/${id}/download`;
}

/* ---------------- Admin (X-Admin-Key header) ---------------- */

/** GET /admin/stats */
export function getStats() {
  return request("/admin/stats", { admin: true });
}

/** GET /health */
export function getHealth() {
  return request("/health");
}

/** DELETE /admin/files/{id} */
export function evictFile(id) {
  return request(`/admin/files/${id}`, { method: "DELETE", admin: true });
}

/** POST /admin/fetch  { url, dept, course_code } */
export function adminFetch(body) {
  return request("/admin/fetch", { method: "POST", body, admin: true });
}

/* ---------------- Offline Submissions & AI Assistant ---------------- */

export async function uploadSubmission(formData) {
  const res = await fetch(`${CONFIG.API_BASE_URL}/submissions`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    let message = "Submission upload failed.";
    try {
      const data = await res.json();
      if (data && data.detail) message = data.detail;
    } catch {}
    throw new ApiError(message, res.status);
  }
  return res.json();
}

export function getSubmissions({ student_identifier, course_code } = {}) {
  return request("/submissions", { params: { student_identifier, course_code } });
}

export function syncSubmissions() {
  return request("/submissions/sync", { method: "POST" });
}

export function queryAI(body) {
  return request("/ai/query", { method: "POST", body });
}

