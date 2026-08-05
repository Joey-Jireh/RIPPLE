/**
 * The one import the rest of the app uses:
 *
 *   import { api } from "../api";
 *   const { files } = await api.listFiles({ dept: "CS" });
 *
 * Which implementation answers is decided by CONFIG.USE_MOCK, so at the
 * Week 4 integration checkpoint no component code changes at all.
 */
import { CONFIG } from "../config.js";
import * as mock from "./mockApi.js";
import * as real from "./realApi.js";

export const api = CONFIG.USE_MOCK ? mock : real;
export { ApiError } from "./client.js";
