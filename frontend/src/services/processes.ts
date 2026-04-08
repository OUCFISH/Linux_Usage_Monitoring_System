import { apiClient } from "./api";

export async function fetchProcesses(params?: {
  username?: string;
  keyword?: string;
  sort_by?: string;
  min_runtime_seconds?: number;
}) {
  const response = await apiClient.get("/processes", { params });
  return response.data;
}

