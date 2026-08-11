import { AlertCircle, CheckCircle2, MapPin, Power, Radio } from "lucide-react";
import { useEffect, useState } from "react";

import { FloorPlan } from "../components/FloorPlan";
import { useHealthCheck } from "../hooks/useHealthCheck";
import { useLiveDevices } from "../hooks/useLiveDevices";
import { listRooms } from "../services/home";

export function DashboardPage() {
  const { data, error: healthError, isLoading: healthLoading, retry } = useHealthCheck();
  const { devices, isLoading, error, busyId, refresh, command } = useLiveDevices();
  const [roomCount, setRoomCount] = useState(0);
  const [roomNames, setRoomNames] = useState<string[]>([]);

  useEffect(() => { void listRooms().then((rooms) => { setRoomCount(rooms.length); setRoomNames(rooms.map((room) => room.name)); }).catch(() => undefined); }, []);
  const active = devices.filter((device) => device.online && (device.status === "on" || device.type === "temperature_sensor")).length;
  const online = devices.filter((device) => device.online).length;

  return <section className="space-y-7">
    <div className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-sm font-semibold uppercase tracking-[0.16em] text-blue-600 dark:text-blue-400">Home overview</p><h1 className="mt-2 text-3xl font-semibold tracking-tight text-slate-900 dark:text-white sm:text-4xl">Your home, at a glance</h1><p className="mt-2 max-w-2xl text-slate-600 dark:text-slate-300">Live location and controls for every connected device.</p></div><button type="button" onClick={() => void refresh()} className="rounded-xl border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-700 shadow-sm transition hover:bg-slate-50 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-200 dark:hover:bg-slate-800">Refresh home</button></div>
    <div className="grid gap-4 sm:grid-cols-3"><Metric icon={Power} label="Active devices" value={`${active}`} detail={`of ${devices.length} in your home`} color="blue" /><Metric icon={MapPin} label="Rooms" value={`${roomCount}`} detail="organized spaces" color="violet" /><Metric icon={Radio} label="Online" value={`${online}`} detail={`${devices.length - online} offline`} color="emerald" /></div>
    {error && <p role="alert" className="rounded-xl bg-rose-50 px-4 py-3 text-sm text-rose-700 dark:bg-rose-950/50 dark:text-rose-200">{error}</p>}
    {isLoading ? <div className="rounded-3xl border border-slate-200 bg-white p-12 text-center text-slate-500 shadow-sm dark:border-slate-700 dark:bg-slate-900 dark:text-slate-400">Loading your interactive home…</div> : <FloorPlan devices={devices} roomNames={roomNames} busyId={busyId} onCommand={command} />}
    <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-700 dark:bg-slate-900"><h2 className="font-semibold text-slate-900 dark:text-white">Connection status</h2><div className="mt-3 text-sm" aria-live="polite">{healthLoading && <p className="text-slate-600 dark:text-slate-300">Checking the API…</p>}{data && <p className="flex items-center gap-2 text-emerald-700 dark:text-emerald-300"><CheckCircle2 size={17} /> Connected to {data.service} using the {data.device_provider} provider.</p>}{healthError && <div className="flex flex-wrap items-center gap-3 text-rose-700 dark:text-rose-300"><span className="flex items-center gap-2"><AlertCircle size={17} /> {healthError}</span><button type="button" onClick={retry} className="font-semibold underline">Retry</button></div>}</div></div>
  </section>;
}

function Metric({ icon: Icon, label, value, detail, color }: { icon: typeof Power; label: string; value: string; detail: string; color: "blue" | "violet" | "emerald" }) {
  const colors = { blue: "bg-blue-50 text-blue-600 dark:bg-blue-950/50 dark:text-blue-300", violet: "bg-violet-50 text-violet-600 dark:bg-violet-950/50 dark:text-violet-300", emerald: "bg-emerald-50 text-emerald-600 dark:bg-emerald-950/50 dark:text-emerald-300" };
  return <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-700 dark:bg-slate-900"><div className="flex items-center gap-3"><span className={`flex h-10 w-10 items-center justify-center rounded-xl ${colors[color]}`}><Icon size={19} /></span><span className="text-sm font-medium text-slate-600 dark:text-slate-300">{label}</span></div><p className="mt-4 text-3xl font-semibold text-slate-900 dark:text-white">{value}</p><p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{detail}</p></div>;
}
