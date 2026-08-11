import { api } from "./api";

export type AssistantReply = { message: string; kind: "action" | "info" | "clarification"; device_id: string | null };
export const sendAssistantMessage = async (message: string) => (await api.post<AssistantReply>("/assistant/messages", { message })).data;
