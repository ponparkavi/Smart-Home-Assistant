import type { DeviceAction } from "../types/devices";
import type { Automation } from "../types/automations";
import { api } from "./api";

export const listAutomations = async () => (await api.get<Automation[]>("/automations")).data;
export const createAutomation = async (payload: { name: string; device_id: string; action: DeviceAction; value?: number }) => (await api.post<Automation>("/automations", payload)).data;
export const updateAutomation = async (id: string, payload: { name?: string; enabled?: boolean }) => (await api.patch<Automation>(`/automations/${id}`, payload)).data;
export const runAutomation = async (id: string) => (await api.post<Automation>(`/automations/${id}/run`)).data;
export const deleteAutomation = async (id: string) => { await api.delete(`/automations/${id}`); };
