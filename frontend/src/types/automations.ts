import type { DeviceAction } from "./devices";

export type Automation = { id: string; name: string; enabled: boolean; device_id: string; device_name: string; action: DeviceAction; value: number | null };
