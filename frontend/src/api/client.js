import { CONFIG } from "../config.js";

/**
 * Error type used across the whole app.
 * Mirrors the contract's error body: { error: str, code: int }
 */
export class ApiError extends Error {
  constructor(message, code = 0) {
    super(message);
    this.name = "ApiError";
    this.code = code;
  }
}

/** Human-friendly fallbacks for the contract's four status codes. */
const STATUS_MESSAGES = {
  404: "That file or resource could not be found.",
  422: "The request was not valid. Check the details and try again.",
  500: "The RIPPLE node hit a problem. Try again in a moment.",
};

/** Drop empty params so we never send ?dept=&q= */
function buildQuery(params) {
  if (!params) return "";
  const clean = Object.entries(params).filter(
    ([, v]) => v !== undefined && v !== null && v !== ""
  );
  if (clean.length === 0) return "";
  return "?" + new URLSearchParams(clean).toString();
}

/**
 * Single fetch wrapper used by every real API call.
 *
 * @param {string} path   Contract path, e.g. "/files/3"
 * @param {object} opts   { method, body, params, admin }
 *                        admin: true attaches the X-Admin-Key header.
 */
export async function request(path, { method = "GET", body, params, admin = false } = {}) {
  const headers = { Accept: "application/json" };
  if (body) headers["Content-Type"] = "application/json";
  if (admin) headers["X-Admin-Key"] = CONFIG.ADMIN_KEY;

  let res;
  try {
    res = await fetch(`${CONFIG.API_BASE_URL}${path}${buildQuery(params)}`, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    // Network-level failure: node unreachable, WiFi dropped, CORS, etc.
    throw new ApiError(
      "Could not reach the RIPPLE node. Check that you are on the campus network.",
      0
    );
  }

  if (!res.ok) {
    let message = STATUS_MESSAGES[res.status] || `Unexpected error (HTTP ${res.status}).`;
    let code = res.status;
    try {
      const data = await res.json();
      if (data) {
        if (data.detail) message = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
        else if (data.error) message = data.error;
        if (data.code) code = data.code;
      }
    } catch {
      /* body was not JSON - keep the fallback message */
    }
    throw new ApiError(message, code);
  }

  return res.json();
}
