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
export function listFiles({ dept, course, q, limit, offset } = {}) {
  // NB: the contract has no `year` concept, only dept + course_code,
  // so "year" (added in the frontend, v1.1) can only narrow the UI's
  // course dropdown - it is not sent to the real backend. Selecting a
  // year with no specific course will show every file in `dept` here,
  // same as it did before the year picker existed.
  return request("/files", { params: { dept, course, q, limit, offset } });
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

/* ---------------- Coming in Weeks 5-6 (stubs) ----------------
 *
 * Week 5 - AI study assistant:
 *   POST /files/{id}/ask            <- shape NOT yet in the contract.
 *   Agree the request/response with Teammates 1 & 3 before building,
 *   e.g. { question: str } -> { answer: str }.
 *
 * Week 6 - Recommendations + analytics:
 *   GET /files/{id}/recommendations?limit=5
 *   GET /admin/stats/heatmap
 *   GET /admin/stats/ml
 *   GET /admin/crawler/log?limit=50
 * ------------------------------------------------------------- */
