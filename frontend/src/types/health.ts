export type HealthStatus = {
  status: "ok";
  service: string;
  device_provider: "simulator" | "mqtt" | "matter";
};
