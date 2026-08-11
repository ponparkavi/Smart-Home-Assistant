export type DeviceState = {
  power: boolean | null;
  brightness: number | null;
  fan_speed: number | null;
  target_temperature: number | null;
  mode: string | null;
  temperature: number | null;
  humidity: number | null;
  energy_usage: number | null;
  state_data: Record<string, unknown>;
};

export type Device = {
  id: string;
  room_id: string;
  room_name: string;
  name: string;
  type: string;
  status: "on" | "off" | "unknown";
  online: boolean;
  capabilities: Record<string, unknown>;
  state: DeviceState | null;
};

export type DeviceAction = "turn_on" | "turn_off" | "set_brightness" | "set_fan_speed" | "set_ac_temperature";
