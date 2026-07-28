/**
 * Mock dataset (Week 1 deliverable; refreshed for the year/course
 * curriculum in v1.1 - see src/config.js CONFIG.YEARS).
 *
 * Ground rule #1 of the API contract: build against the contract from
 * Week 1, not against teammates' code. Every object below uses the
 * EXACT field names and types from Section 6 (Shared Data Models):
 *   - file sizes in bytes (int)
 *   - dates as ISO 8601 strings
 *   - full File object shape on the detail endpoint
 *
 * RIPPLE only serves the Dept. of Computer Science, so every file's
 * `dept` is "CS" and every `course_code` matches one of the codes in
 * CONFIG.YEARS (spanning all four years for a realistic demo).
 */

const MB = 1024 * 1024;
const GB = 1024 * MB;

function sha(seed) {
  // Deterministic fake sha256 hex string (64 chars) for mock data.
  let out = "";
  let x = seed * 2654435761;
  while (out.length < 64) {
    x = (x * 1103515245 + 12345) % 2147483648;
    out += x.toString(16);
  }
  return out.slice(0, 64);
}

/** Full File objects (contract section 6). Mutable: /admin endpoints edit it. */
export const FILES = [
  // ---------------- 1st year ----------------
  {
    id: 1,
    name: "CSM151 Information Technology I - Lecture Slides Weeks 1-6.pdf",
    original_url: "https://drive.google.com/uc?id=csm151-l1-6",
    local_path: "/var/ripple/cache/1.pdf",
    dept: "CS",
    course_code: "CSM151",
    file_size: Math.round(5.1 * MB),
    content_type: "application/pdf",
    sha256_hash: sha(1),
    fetch_date: "2026-06-02T01:20:00Z",
    last_accessed: "2026-07-13T18:45:00Z",
    access_count: 412,
    ttl_expiry: "2026-08-30T00:00:00Z",
    is_pinned: true,
  },
  {
    id: 2,
    name: "CSM152 Information Technology II - Past Questions (Compiled).pdf",
    original_url: "https://lms.knust.edu.gh/mod/resource/csm152-pq",
    local_path: "/var/ripple/cache/2.pdf",
    dept: "CS",
    course_code: "CSM152",
    file_size: Math.round(9.8 * MB),
    content_type: "application/pdf",
    sha256_hash: sha(2),
    fetch_date: "2026-05-28T02:05:00Z",
    last_accessed: "2026-07-14T09:12:00Z",
    access_count: 863,
    ttl_expiry: "2026-08-30T00:00:00Z",
    is_pinned: true,
  },
  {
    id: 3,
    name: "CSM157 Structured Program Design - Flowcharting Tutorial (Recording).mp4",
    original_url: "https://drive.google.com/uc?id=csm157-flow-video",
    local_path: "/var/ripple/cache/3.mp4",
    dept: "CS",
    course_code: "CSM157",
    file_size: Math.round(214 * MB),
    content_type: "video/mp4",
    sha256_hash: sha(3),
    fetch_date: "2026-06-20T01:44:00Z",
    last_accessed: "2026-07-13T21:03:00Z",
    access_count: 289,
    ttl_expiry: "2026-08-15T00:00:00Z",
    is_pinned: false,
  },
  {
    id: 4,
    name: "CSM158 Programming with C++ - Pointers & Arrays Slides.pptx",
    original_url: "https://drive.google.com/uc?id=csm158-pointers",
    local_path: "/var/ripple/cache/4.pptx",
    dept: "CS",
    course_code: "CSM158",
    file_size: Math.round(6.5 * MB),
    content_type:
      "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    sha256_hash: sha(4),
    fetch_date: "2026-06-05T01:10:00Z",
    last_accessed: "2026-07-12T14:30:00Z",
    access_count: 240,
    ttl_expiry: "2026-08-30T00:00:00Z",
    is_pinned: false,
  },
  {
    id: 5,
    name: "CSM166 Discrete Mathematics II - Graph Theory Practice Set.zip",
    original_url: "https://lms.knust.edu.gh/mod/resource/csm166-graphs",
    local_path: "/var/ripple/cache/5.zip",
    dept: "CS",
    course_code: "CSM166",
    file_size: Math.round(12 * MB),
    content_type: "application/zip",
    sha256_hash: sha(5),
    fetch_date: "2026-06-11T02:30:00Z",
    last_accessed: "2026-07-11T10:02:00Z",
    access_count: 176,
    ttl_expiry: "2026-08-20T00:00:00Z",
    is_pinned: false,
  },

  // ---------------- 2nd year ----------------
  {
    id: 6,
    name: "CSM255 Open Source Operating Systems - Linux Shell Scripting Notes.pdf",
    original_url: "https://drive.google.com/uc?id=csm255-shell",
    local_path: "/var/ripple/cache/6.pdf",
    dept: "CS",
    course_code: "CSM255",
    file_size: Math.round(2.1 * MB),
    content_type: "application/pdf",
    sha256_hash: sha(6),
    fetch_date: "2026-06-09T01:55:00Z",
    last_accessed: "2026-07-14T08:20:00Z",
    access_count: 331,
    ttl_expiry: "2026-08-30T00:00:00Z",
    is_pinned: false,
  },
  {
    id: 7,
    name: "CSM281 OOP with Java - Inheritance & Polymorphism (Recording).mp4",
    original_url: "https://drive.google.com/uc?id=csm281-oop-video",
    local_path: "/var/ripple/cache/7.mp4",
    dept: "CS",
    course_code: "CSM281",
    file_size: Math.round(189 * MB),
    content_type: "video/mp4",
    sha256_hash: sha(7),
    fetch_date: "2026-06-27T02:12:00Z",
    last_accessed: "2026-07-13T19:41:00Z",
    access_count: 154,
    ttl_expiry: "2026-08-10T00:00:00Z",
    is_pinned: false,
  },
  {
    id: 8,
    name: "CSM291 System Analysis and Design I - Group Project Brief.docx",
    original_url: "https://lms.knust.edu.gh/mod/resource/csm291-brief",
    local_path: "/var/ripple/cache/8.docx",
    dept: "CS",
    course_code: "CSM291",
    file_size: Math.round(0.6 * MB),
    content_type:
      "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    sha256_hash: sha(8),
    fetch_date: "2026-05-30T01:00:00Z",
    last_accessed: "2026-07-10T16:55:00Z",
    access_count: 198,
    ttl_expiry: "2026-08-30T00:00:00Z",
    is_pinned: false,
  },
  {
    id: 9,
    name: "CSM292 System Analysis and Design II - UML Diagrams Cheat Sheet.pdf",
    original_url: "https://drive.google.com/uc?id=csm292-uml",
    local_path: "/var/ripple/cache/9.pdf",
    dept: "CS",
    course_code: "CSM292",
    file_size: Math.round(1.3 * MB),
    content_type: "application/pdf",
    sha256_hash: sha(9),
    fetch_date: "2026-06-14T01:38:00Z",
    last_accessed: "2026-07-12T11:26:00Z",
    access_count: 122,
    ttl_expiry: "2026-08-30T00:00:00Z",
    is_pinned: false,
  },
  {
    id: 10,
    name: "CSM259 Database Concepts I - ER Modelling Slides.pptx",
    original_url: "https://drive.google.com/uc?id=csm259-er",
    local_path: "/var/ripple/cache/10.pptx",
    dept: "CS",
    course_code: "CSM259",
    file_size: Math.round(9.4 * MB),
    content_type:
      "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    sha256_hash: sha(10),
    fetch_date: "2026-06-01T01:15:00Z",
    last_accessed: "2026-07-13T20:19:00Z",
    access_count: 267,
    ttl_expiry: "2026-08-30T00:00:00Z",
    is_pinned: true,
  },
  {
    id: 11,
    name: "CSM260 Database Concepts II - Normalisation Worked Examples (1NF-BCNF).pdf",
    original_url: "https://drive.google.com/uc?id=csm260-norm",
    local_path: "/var/ripple/cache/11.pdf",
    dept: "CS",
    course_code: "CSM260",
    file_size: Math.round(7.7 * MB),
    content_type: "application/pdf",
    sha256_hash: sha(11),
    fetch_date: "2026-06-18T02:22:00Z",
    last_accessed: "2026-07-14T07:48:00Z",
    access_count: 391,
    ttl_expiry: "2026-08-30T00:00:00Z",
    is_pinned: false,
  },

  // ---------------- 3rd year ----------------
  {
    id: 12,
    name: "CSM399 Web-Based Concepts and Development - React Basics Slides.pdf",
    original_url: "https://drive.google.com/uc?id=csm399-react",
    local_path: "/var/ripple/cache/12.pdf",
    dept: "CS",
    course_code: "CSM399",
    file_size: Math.round(4.4 * MB),
    content_type: "application/pdf",
    sha256_hash: sha(12),
    fetch_date: "2026-06-24T01:50:00Z",
    last_accessed: "2026-07-11T13:37:00Z",
    access_count: 298,
    ttl_expiry: "2026-08-12T00:00:00Z",
    is_pinned: false,
  },
  {
    id: 13,
    name: "CSM395 Introduction to AI - Search Algorithms Assignment Dataset.zip",
    original_url: "https://drive.google.com/uc?id=csm395-search",
    local_path: "/var/ripple/cache/13.zip",
    dept: "CS",
    course_code: "CSM395",
    file_size: Math.round(24 * MB),
    content_type: "application/zip",
    sha256_hash: sha(13),
    fetch_date: "2026-07-01T02:40:00Z",
    last_accessed: "2026-07-13T15:14:00Z",
    access_count: 87,
    ttl_expiry: "2026-08-05T00:00:00Z",
    is_pinned: false,
  },
  {
    id: 14,
    name: "CSM387 Data Structures I - Lecture Slides Weeks 1-10.pdf",
    original_url: "https://lms.knust.edu.gh/mod/resource/csm387-slides",
    local_path: "/var/ripple/cache/14.pdf",
    dept: "CS",
    course_code: "CSM387",
    file_size: Math.round(15.2 * MB),
    content_type: "application/pdf",
    sha256_hash: sha(14),
    fetch_date: "2026-06-07T01:28:00Z",
    last_accessed: "2026-07-12T18:03:00Z",
    access_count: 143,
    ttl_expiry: "2026-08-30T00:00:00Z",
    is_pinned: false,
  },
  {
    id: 15,
    name: "CSM388 Data Structures II - Trees & Graphs Lab Manual.pdf",
    original_url: "https://drive.google.com/uc?id=csm388-lab",
    local_path: "/var/ripple/cache/15.pdf",
    dept: "CS",
    course_code: "CSM388",
    file_size: Math.round(5.9 * MB),
    content_type: "application/pdf",
    sha256_hash: sha(15),
    fetch_date: "2026-06-03T01:33:00Z",
    last_accessed: "2026-07-10T09:58:00Z",
    access_count: 176,
    ttl_expiry: "2026-08-30T00:00:00Z",
    is_pinned: false,
  },

  // ---------------- 4th year ----------------
  {
    id: 16,
    name: "CSM477 Data Communications - Signal Encoding (Recording).mp4",
    original_url: "https://drive.google.com/uc?id=csm477-encoding",
    local_path: "/var/ripple/cache/16.mp4",
    dept: "CS",
    course_code: "CSM477",
    file_size: Math.round(201 * MB),
    content_type: "video/mp4",
    sha256_hash: sha(16),
    fetch_date: "2026-06-29T02:18:00Z",
    last_accessed: "2026-07-13T22:31:00Z",
    access_count: 64,
    ttl_expiry: "2026-08-14T00:00:00Z",
    is_pinned: false,
  },
  {
    id: 17,
    name: "CSM478 Computer Networks - Subnetting Worked Examples.pdf",
    original_url: "https://drive.google.com/uc?id=csm478-subnet",
    local_path: "/var/ripple/cache/17.pdf",
    dept: "CS",
    course_code: "CSM478",
    file_size: Math.round(0.9 * MB),
    content_type: "application/pdf",
    sha256_hash: sha(17),
    fetch_date: "2026-07-03T01:47:00Z",
    last_accessed: "2026-07-14T06:29:00Z",
    access_count: 205,
    ttl_expiry: "2026-08-30T00:00:00Z",
    is_pinned: false,
  },
  {
    id: 18,
    name: "CSM495 Introduction to Software Engineering - SDLC Models Slides.pdf",
    original_url: "https://drive.google.com/uc?id=csm495-sdlc",
    local_path: "/var/ripple/cache/18.pdf",
    dept: "CS",
    course_code: "CSM495",
    file_size: Math.round(1.8 * MB),
    content_type: "application/pdf",
    sha256_hash: sha(18),
    fetch_date: "2026-07-05T02:02:00Z",
    last_accessed: "2026-07-13T17:22:00Z",
    access_count: 168,
    ttl_expiry: "2026-08-30T00:00:00Z",
    is_pinned: false,
  },
];

/** GET /health mock (contract section 5). */
export const HEALTH = {
  status: "ok",
  storage_ok: true,
  db_ok: true,
  scheduler_ok: true,
  uptime_seconds: 463218, // ~5.4 days
};

/** Extra numbers for GET /admin/stats (the rest is derived from FILES). */
export const STATS_BASE = {
  bandwidth_saved_bytes: Math.round(148.6 * GB),
  cache_limit_bytes: 100 * GB,
};
