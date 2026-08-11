import { House, Laptop, Menu, Moon, Sparkles, Sun } from "lucide-react";
import { NavLink, Outlet } from "react-router-dom";

import { useTheme, type ThemePreference } from "../contexts/ThemeContext";

const navigation = [
  { label: "Dashboard", to: "/dashboard" }, { label: "Devices", to: "/devices" }, { label: "Rooms", to: "/rooms" }, { label: "Assistant", to: "/assistant" }, { label: "Automations", to: "/automations" }, { label: "Activity", to: "/activity" }, { label: "Settings", to: "/settings" },
];

const themes: Array<{ value: ThemePreference; label: string; icon: typeof Sun }> = [{ value: "light", label: "Light", icon: Sun }, { value: "dark", label: "Dark", icon: Moon }, { value: "system", label: "System", icon: Laptop }];

function ThemeSwitch() {
  const { preference, setPreference } = useTheme();
  return <div className="flex rounded-xl border border-slate-200 bg-slate-50 p-1 dark:border-slate-700 dark:bg-slate-800" aria-label="Color theme">{themes.map(({ value, label, icon: Icon }) => <button key={value} type="button" title={`${label} theme`} aria-label={`${label} theme`} aria-pressed={preference === value} onClick={() => setPreference(value)} className={`flex h-7 w-7 items-center justify-center rounded-lg transition ${preference === value ? "bg-white text-blue-600 shadow-sm dark:bg-slate-700 dark:text-blue-300" : "text-slate-500 hover:text-slate-900 dark:text-slate-400 dark:hover:text-white"}`}><Icon size={14} /></button>)}</div>;
}

export function AppShell() {
  return <div className="min-h-screen bg-slate-50 text-slate-900 transition-colors dark:bg-slate-950 dark:text-slate-100"><header className="border-b border-slate-200 bg-white/95 dark:border-slate-800 dark:bg-slate-950/95"><div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6"><div className="flex items-center gap-3"><span className="flex h-9 w-9 items-center justify-center rounded-xl bg-blue-600 text-white shadow-sm"><House size={19} /></span><span className="font-semibold tracking-tight">Smart Home</span></div><div className="flex items-center gap-3"><ThemeSwitch /><Menu size={20} className="text-slate-500 sm:hidden" aria-label="Navigation menu" /><nav className="hidden items-center gap-1 lg:flex" aria-label="Primary navigation">{navigation.map((item) => <NavLink key={item.to} to={item.to} className={({ isActive }) => `rounded-lg px-2.5 py-2 text-sm font-medium transition-colors ${isActive ? "bg-blue-50 text-blue-700 dark:bg-blue-950/60 dark:text-blue-300" : "text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-300 dark:hover:bg-slate-800 dark:hover:text-white"}`}>{item.label}</NavLink>)}</nav></div></div></header><main className="mx-auto max-w-7xl px-4 py-8 sm:px-6"><Outlet /></main><footer className="mx-auto flex max-w-7xl items-center gap-2 px-4 py-8 text-sm text-slate-500 dark:text-slate-400 sm:px-6"><Sparkles size={15} /> AI Smart Home Assistant</footer></div>;
}
