import { AxiosError } from "axios";

import { api } from "./api";
import type { HealthStatus } from "../types/health";

export async function fetchHealth(): Promise<HealthStatus> {
  try {
    const response = await api.get<HealthStatus>("/health");
    return response.data;
  } catch (error) {
    if (error instanceof AxiosError && error.code === "ECONNABORTED") {
      throw new Error("The API did not respond. Confirm the backend is running on port 8000.");
    }
    throw new Error("Unable to reach the API. Confirm the backend is running on port 8000.");
  }
}
