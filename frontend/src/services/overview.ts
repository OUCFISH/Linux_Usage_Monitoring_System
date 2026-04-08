import { apiClient } from "./api";

export async function fetchOverviewRealtime() {
  const response = await apiClient.get("/overview/realtime");
  return response.data;
}

export async function fetchOverviewHistory(range = "1h") {
  const response = await apiClient.get("/overview/history", {
    params: { range },
  });
  return response.data;
}

