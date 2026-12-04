
import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const api = axios.create({
  baseURL: API_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export const getJobs = async () => {
  const response = await api.get("/api/v1/telemetry/jobs");
  return response.data;
};

export const getSummary = async () => {
  const response = await api.get("/api/v1/telemetry/summary");
  return response.data;
};

export default api;
