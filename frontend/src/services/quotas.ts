import { apiClient } from "./api";

export async function fetchQuotas() {
  const response = await apiClient.get("/quotas");
  return response.data;
}

