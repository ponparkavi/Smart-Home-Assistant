import type { Device, DeviceAction } from "../types/devices";
import { api } from "./api";

export async function listDevices(): Promise<Device[]> {
  return (await api.get<Device[]>("/devices")).data;
}

export async function controlDevice(id: string, action: DeviceAction, value?: number): Promise<Device> {
  return (await api.post<Device>(`/devices/${id}/control`, { action, value })).data;
}
