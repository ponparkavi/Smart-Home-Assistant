import { createContext, useContext, useMemo, useState, type ReactNode } from "react";

import { setAccessToken, type AuthUser } from "../services/auth";

type AuthContextValue = {
  user: AuthUser | null;
  token: string | null;
  signIn: (token: string, user: AuthUser) => void;
  signOut: () => void;
};

const AuthContext = createContext<AuthContextValue | null>(null);
const storedToken = localStorage.getItem("smart_home_token");
if (storedToken) setAccessToken(storedToken);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(storedToken);
  const [user, setUser] = useState<AuthUser | null>(() => {
    const raw = localStorage.getItem("smart_home_user");
    return raw ? (JSON.parse(raw) as AuthUser) : null;
  });
  const value = useMemo<AuthContextValue>(() => ({
    token, user,
    signIn: (nextToken, nextUser) => { setAccessToken(nextToken); localStorage.setItem("smart_home_token", nextToken); localStorage.setItem("smart_home_user", JSON.stringify(nextUser)); setToken(nextToken); setUser(nextUser); },
    signOut: () => { setAccessToken(null); localStorage.removeItem("smart_home_token"); localStorage.removeItem("smart_home_user"); setToken(null); setUser(null); },
  }), [token, user]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const value = useContext(AuthContext);
  if (!value) throw new Error("useAuth must be used inside AuthProvider.");
  return value;
}
