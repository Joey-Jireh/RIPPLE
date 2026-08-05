/**
 * Shared formatters (Week 1 deliverable).
 * Contract ground rules: sizes are bytes (int), dates are ISO 8601.
 * These are the ONLY places those raw values get turned into text.
 */

/** 223346688 -> "213.0 MB" */
export function formatBytes(bytes) {
  if (bytes === 0) return "0 B";
  if (!bytes && bytes !== 0) return "—";
  const units = ["B", "KB", "MB", "GB", "TB"];
  const i = Math.min(units.length - 1, Math.floor(Math.log(bytes) / Math.log(1024)));
  const value = bytes / 1024 ** i;
  return `${value >= 100 || i === 0 ? Math.round(value) : value.toFixed(1)} ${units[i]}`;
}

/** "2026-07-13T18:45:00Z" -> "13 Jul 2026, 18:45" */
export function formatDate(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

/** "2026-07-13T18:45:00Z" -> "13 Jul" (compact, for cards) */
export function formatDateShort(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return iso;
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short" });
}

/** 463218 -> "5d 8h 40m" */
export function formatUptime(seconds) {
  if (!seconds && seconds !== 0) return "—";
  const d = Math.floor(seconds / 86400);
  const h = Math.floor((seconds % 86400) / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  return [d && `${d}d`, `${h}h`, `${m}m`].filter(Boolean).join(" ");
}

/** MIME type -> short label shown on cards and badges. */
export function fileKind(contentType = "") {
  if (contentType.includes("pdf")) return "PDF";
  if (contentType.startsWith("video/")) return "Video";
  if (contentType.includes("presentation")) return "Slides";
  if (contentType.includes("wordprocessing")) return "Doc";
  if (contentType.includes("spreadsheet")) return "Sheet";
  if (contentType.includes("zip") || contentType.includes("compressed")) return "Zip";
  if (contentType.startsWith("audio/")) return "Audio";
  if (contentType.startsWith("image/")) return "Image";
  return "File";
}

/** 412 -> "412 downloads", 1 -> "1 download" */
export function formatDownloads(count) {
  const n = count ?? 0;
  return `${n.toLocaleString()} download${n === 1 ? "" : "s"}`;
}

/** "3fb0c1..." -> "3fb0c1…9d42" for tight spaces */
export function shortHash(hash) {
  if (!hash) return "—";
  return hash.length > 16 ? `${hash.slice(0, 10)}…${hash.slice(-6)}` : hash;
}
