import type { ActivityEntry, Room } from "../types/home";
import { api } from "./api";

export const listRooms = async () => (await api.get<Room[]>("/rooms")).data;
export const createRoom = async (name: string, icon?: string) => (await api.post<Room>("/rooms", { name, icon: icon || null })).data;
export const updateRoom = async (id: string, name: string, icon?: string) => (await api.patch<Room>(`/rooms/${id}`, { name, icon: icon || null })).data;
export const deleteRoom = async (id: string) => { await api.delete(`/rooms/${id}`); };
export const listActivity = async () => (await api.get<ActivityEntry[]>("/activity")).data;
