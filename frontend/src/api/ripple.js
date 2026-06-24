import axios from "axios";

const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";
const ADMIN_KEY = import.meta.env.VITE_ADMIN_KEY || "";

const api = axios.create({ baseURL: BASE_URL });
const adminApi = axios.create({
  baseURL: BASE_URL,
  headers: { "X-Admin-Key": ADMIN_KEY }
});

// --- Student endpoints ---
export const getFiles = (params) => api.get("/files", { params });
export const getFile = (id) => api.get(`/files/${id}`);
export const getDownloadUrl = (id) => `${BASE_URL}/files/${id}/download`;
export const getRecommendations = (id, limit = 5) =>
  api.get(`/files/${id}/recommendations`, { params: { limit } });

// --- Admin endpoints ---
export const getStats = () => adminApi.get("/admin/stats");
export const getHeatmap = () => adminApi.get("/admin/stats/heatmap");
export const getMlAccuracy = () => adminApi.get("/admin/stats/ml");
export const getCrawlerLog = (limit = 50) =>
  adminApi.get("/admin/crawler/log", { params: { limit } });
export const manualFetch = (body) => adminApi.post("/admin/fetch", body);
export const getHealth = () => api.get("/health");
