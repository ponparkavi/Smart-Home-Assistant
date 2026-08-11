import { api } from "./api";

export type AuthUser = { id: string; email: string; display_name: string | null };
type AuthResponse = { access_token: string; token_type: "bearer"; user: AuthUser };

export function setAccessToken(token: string | null) {
  if (token) api.defaults.headers.common.Authorization = `Bearer ${token}`;
  else delete api.defaults.headers.common.Authorization;
}

export async function login(email: string, password: string): Promise<AuthResponse> {
  return (await api.post<AuthResponse>("/auth/login", { email, password })).data;
}

export async function register(email: string, password: string, display_name: string): Promise<AuthResponse> {
  return (await api.post<AuthResponse>("/auth/register", { email, password, display_name })).data;
}
