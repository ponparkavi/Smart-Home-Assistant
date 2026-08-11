import { LogOut, ShieldCheck, UserRound } from "lucide-react";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../contexts/AuthContext";

export function SettingsPage() {
  const { user, signOut } = useAuth(); const navigate = useNavigate();
  const leave = () => { signOut(); navigate("/login", { replace: true }); };
  return <section className="max-w-2xl space-y-7"><div><p className="text-sm font-semibold uppercase tracking-[0.16em] text-blue-600">Account</p><h1 className="mt-2 text-3xl font-semibold tracking-tight">Settings</h1><p className="mt-2 text-slate-600">Manage this signed-in session.</p></div><article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><div className="flex gap-4"><span className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-50 text-blue-600"><UserRound size={21} /></span><div><h2 className="font-semibold">{user?.display_name || "Smart Home member"}</h2><p className="mt-1 text-sm text-slate-500">{user?.email}</p></div></div></article><article className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm"><div className="flex gap-4"><span className="flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-50 text-emerald-700"><ShieldCheck size={21} /></span><div><h2 className="font-semibold">Device permissions</h2><p className="mt-1 text-sm text-slate-600">Controls are limited to devices in your home. The assistant can use only the same confirmed device actions.</p></div></div></article><button type="button" onClick={leave} className="inline-flex items-center gap-2 rounded-lg border border-rose-200 bg-white px-4 py-2 text-sm font-semibold text-rose-700 hover:bg-rose-50"><LogOut size={17} /> Sign out</button></section>;
}
