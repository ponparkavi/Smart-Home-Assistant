import { useCallback, useEffect, useState } from "react";

import { fetchHealth } from "../services/health";
import type { HealthStatus } from "../types/health";

type HealthCheckState = {
  data: HealthStatus | null;
  error: string | null;
  isLoading: boolean;
};

export function useHealthCheck() {
  const [state, setState] = useState<HealthCheckState>({ data: null, error: null, isLoading: true });

  const load = useCallback(async () => {
    setState({ data: null, error: null, isLoading: true });
    try {
      const data = await fetchHealth();
      setState({ data, error: null, isLoading: false });
    } catch (error) {
      setState({
        data: null,
        error: error instanceof Error ? error.message : "Unable to reach the API.",
        isLoading: false,
      });
    }
  }, []);

  useEffect(() => {
    void load();
  }, [load]);

  return { ...state, retry: load };
}
