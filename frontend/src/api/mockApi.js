/**
 * Mock implementation of the API contract (Weeks 1-3).
 *
 * Behaves like the real backend: same shapes, same pagination, same
 * error objects, plus a little artificial latency so loading states
 * are visible during development. Swapped out via CONFIG.USE_MOCK.
 */
import { ApiError } from "./client.js";
import { FILES, HEALTH, STATS_BASE } from "./mockData.js";
import { CONFIG } from "../config.js";

const wait = (ms = 350) => new Promise((r) => setTimeout(r, ms));

/** Contract list item: subset of the File object returned by GET /files. */
function toListItem(f) {
  return {
    id: f.id,
    name: f.name,
    dept: f.dept,
    course_code: f.course_code,
    file_size: f.file_size,
    content_type: f.content_type,
    access_count: f.access_count,
    fetch_date: f.fetch_date,
    is_pinned: f.is_pinned,
  };
}

/* ---------------- Student-facing endpoints ---------------- */

/** GET /files?dept=&course=&q=&limit=&offset= (year is a frontend-only grouping - see below) */
export async function listFiles({ dept, course, year, q, limit = 20, offset = 0 } = {}) {
  await wait();
  let rows = FILES;
  if (dept) rows = rows.filter((f) => f.dept === dept);
  if (course) {
    rows = rows.filter((f) => f.course_code === course);
  } else if (year) {
    // The contract has no `year` field, so mimic it by filtering to
    // whichever course codes CONFIG.YEARS says belong to that year.
    const codes = new Set(
      (CONFIG.YEARS.find((y) => y.code === year)?.courses ?? []).map((c) => c.code)
    );
    rows = rows.filter((f) => codes.has(f.course_code));
  }
  if (q) {
    const s = q.toLowerCase();
    rows = rows.filter((f) => f.name.toLowerCase().includes(s));
  }
  // Newest first feels right for students; backend may sort differently.
  rows = [...rows].sort((a, b) => b.fetch_date.localeCompare(a.fetch_date));
  return { files: rows.slice(offset, offset + limit).map(toListItem) };
}

/** GET /files/{id} */
export async function getFile(id) {
  await wait();
  const f = FILES.find((x) => x.id === Number(id));
  if (!f) throw new ApiError("File not found", 404);
  // Contract detail response (section 1, row 2) - note: no local_path/ttl.
  const { local_path, ttl_expiry, ...detail } = f;
  return detail;
}

/**
 * GET /files/{id}/download returns a stream, not JSON, so in mock mode
 * there is nothing to stream. The UI checks for null and explains.
 */
export function fileDownloadUrl() {
  return null;
}

/* ---------------- Admin endpoints (X-Admin-Key) ---------------- */

/** GET /admin/stats */
export async function getStats() {
  await wait();
  const top_files = [...FILES]
    .sort((a, b) => b.access_count - a.access_count)
    .slice(0, 5)
    .map((f) => ({ id: f.id, name: f.name, access_count: f.access_count }));
  const cache_used_bytes = FILES.reduce((sum, f) => sum + f.file_size, 0);
  return {
    bandwidth_saved_bytes: STATS_BASE.bandwidth_saved_bytes,
    cache_used_bytes,
    cache_limit_bytes: STATS_BASE.cache_limit_bytes,
    total_files: FILES.length,
    top_files,
  };
}

/** GET /health */
export async function getHealth() {
  await wait(200);
  return { ...HEALTH };
}

/** DELETE /admin/files/{id} */
export async function evictFile(id) {
  await wait();
  const i = FILES.findIndex((f) => f.id === Number(id));
  if (i === -1) throw new ApiError("File not found", 404);
  FILES.splice(i, 1);
  return { deleted: true };
}

/** POST /admin/fetch  { url, dept, course_code } */
export async function adminFetch({ url, dept, course_code }) {
  await wait(900); // a real fetch+hash takes a moment
  if (!url || !dept || !course_code) {
    throw new ApiError("url, dept and course_code are all required", 422);
  }
  const existing = FILES.find((f) => f.original_url === url);
  if (existing) {
    return {
      file_id: existing.id,
      sha256_hash: existing.sha256_hash,
      file_size: existing.file_size,
      status: "already_exists",
    };
  }
  const id = Math.max(0, ...FILES.map((f) => f.id)) + 1;
  const name = decodeURIComponent(url.split("/").pop() || `resource-${id}`);
  const file = {
    id,
    name,
    original_url: url,
    local_path: `/var/ripple/cache/${id}`,
    dept,
    course_code,
    file_size: Math.round((1 + Math.random() * 30) * 1024 * 1024),
    content_type: "application/octet-stream",
    sha256_hash: Array.from({ length: 64 }, () =>
      "0123456789abcdef"[Math.floor(Math.random() * 16)]
    ).join(""),
    fetch_date: new Date().toISOString(),
    last_accessed: new Date().toISOString(),
    access_count: 0,
    ttl_expiry: new Date(Date.now() + 45 * 86400000).toISOString(),
    is_pinned: false,
  };
  FILES.unshift(file);
  return {
    file_id: id,
    sha256_hash: file.sha256_hash,
    file_size: file.file_size,
    status: "cached",
  };
}

/* ---------------- Offline Submissions & AI Assistant (Mock) ---------------- */
const MOCK_SUBMISSIONS = [];

export async function uploadSubmission(formData) {
  await wait();
  const student = formData.get("student_identifier") || "20876543";
  const course = formData.get("course_code") || "CS 352";
  const file = formData.get("file");
  const fileName = file ? file.name : "assignment_submission.pdf";

  const sub = {
    id: MOCK_SUBMISSIONS.length + 1,
    student_identifier: student,
    course_code: course,
    file_name: fileName,
    local_path: `/var/ripple/submissions/${fileName}`,
    sha256_hash: Array.from({ length: 64 }, () => "0123456789abcdef"[Math.floor(Math.random() * 16)]).join(""),
    submitted_at: new Date().toISOString(),
    synced: false,
    synced_at: null,
  };
  MOCK_SUBMISSIONS.unshift(sub);
  return sub;
}

export async function getSubmissions({ student_identifier, course_code } = {}) {
  await wait();
  let list = MOCK_SUBMISSIONS;
  if (student_identifier) list = list.filter((s) => s.student_identifier === student_identifier);
  if (course_code) list = list.filter((s) => s.course_code === course_code);
  const synced_count = list.filter((s) => s.synced).length;
  return {
    submissions: list,
    total: list.length,
    synced_count,
    queued_count: list.length - synced_count,
  };
}

export async function syncSubmissions() {
  await wait();
  let count = 0;
  const now = new Date().toISOString();
  MOCK_SUBMISSIONS.forEach((s) => {
    if (!s.synced) {
      s.synced = true;
      s.synced_at = now;
      count++;
    }
  });
  return { synced_count: count, remaining_queued: 0 };
}

export async function queryAI({ prompt, course_code, mode }) {
  await wait(600);
  return {
    answer: `[RIPPLE AI Assistant (${mode || 'qa'})]: Based on cached course materials for ${course_code || 'CS 352'}, key takeaways for "${prompt}" focus on decentralized cached file delivery, SHA-256 integrity verification, and pre-fetching efficiency.`,
    sources: [`${course_code || 'CS 352'}_Lecture_Notes.pdf`],
    generated_at: new Date().toISOString(),
  };
}

