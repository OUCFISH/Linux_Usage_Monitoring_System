import { apiClient } from "./api";

export async function fetchUsers(params?: {
  page?: number;
  page_size?: number;
  search?: string;
  sort_by?: string;
  alert_only?: boolean;
}) {
  const response = await apiClient.get("/users", { params });
  return response.data;
}

