import { useEffect, useState } from "react";
import { Bot, Clock3, History, UserRound } from "lucide-react";

import { listActivity } from "../services/home";
import type { ActivityEntry } from "../types/home";

const sourceIcon = { user: UserRound, ai: Bot, automation: Clock3, system: History };

export function ActivityPage() {
  const [entries, setEntries] = useState<ActivityEntry[]>([]); const [loading, setLoading] = useState(true); const [error, setError] = useState<string | null>(null);
  useEffect(() => { void (async () => { try { setEntries(await listActivity()); } catch { setError("Could not load activity history."); } finally { setLoading(false); } })(); }, []);
  return <section className="space-y-7"><div><p className="text-sm font-semibold uppercase tracking-[0.16em] text-blue-600">Timeline</p><h1 className="mt-2 text-3xl font-semibold tracking-tight">Activity</h1><p className="mt-2 text-slate-600">A record of every confirmed change in your home.</p></div>{error && <p role="alert" className="rounded-xl bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</p>}{loading ? <p className="py-10 text-slate-600">Loading activity…</p> : entries.length === 0 ? <p className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center text-slate-600">Actions you take on devices will appear here.</p> : <ol className="divide-y divide-slate-100 rounded-2xl border border-slate-200 bg-white px-5 shadow-sm">{entries.map((entry) => { const Icon = sourceIcon[entry.source] ?? History; return <li key={entry.id} className="flex gap-4 py-5"><span className="mt-0.5 flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-blue-50 text-blue-600"><Icon size={17} /></span><div className="min-w-0 flex-1"><p className="font-medium">{entry.summary}</p><p className="mt-1 text-sm text-slate-500">{entry.device_name || "Home system"} · {entry.source}</p></div><time className="shrink-0 text-right text-xs text-slate-500" dateTime={entry.created_at}>{new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" }).format(new Date(entry.created_at))}</time></li>; })}</ol>}</section>;
}
