export type Room = { id: string; name: string; icon: string | null; device_count: number };

export type ActivityEntry = {
  id: string;
  device_id: string | null;
  device_name: string | null;
  source: "user" | "ai" | "automation" | "system";
  action: string;
  summary: string;
  details: Record<string, unknown>;
  created_at: string;
};
