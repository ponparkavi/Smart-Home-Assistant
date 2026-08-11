import { useCallback, useEffect, useMemo, useState } from "react";
import { Activity, Lightbulb, LoaderCircle, Plug, Snowflake, Thermometer, Wind } from "lucide-react";

import { controlDevice, listDevices } from "../services/devices";
import type { Device, DeviceAction } from "../types/devices";

const icons = { light: Lightbulb, fan: Wind, ac: Snowflake, temperature_sensor: Thermometer, smart_plug: Plug };

function deviceDetail(device: Device) {
  const state = device.state;
  if (!state) return "No state reported";
  if (device.type === "temperature_sensor") return `${state.temperature ?? "–"}°C${state.humidity !== null ? ` · ${state.humidity}% humidity` : ""}`;
  if (device.type === "smart_plug" && state.energy_usage !== null) return `${state.energy_usage.toFixed(2)} kWh today`;
  if (device.type === "ac" && state.target_temperature !== null) return `${state.target_temperature}°C target`;
  if (device.type === "fan" && state.fan_speed !== null) return `Speed ${state.fan_speed}`;
  if (device.type === "light" && state.brightness !== null && state.power) return `${state.brightness}% brightness`;
  return device.status === "on" ? "On" : "Off";
}

export function DevicesPage() {
  const [devices, setDevices] = useState<Device[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);

  const load = useCallback(async () => {
    setLoading(true); setError(null);
    try { setDevices(await listDevices()); }
    catch { setError("Could not load your devices. Check that the backend is running."); }
    finally { setLoading(false); }
  }, []);

  useEffect(() => { void load(); }, [load]);

  const applyUpdate = useCallback((device: Device) => {
    setDevices((current) => current.map((item) => item.id === device.id ? device : item));
  }, []);

  useEffect(() => {
    const token = localStorage.getItem("smart_home_token");
    const scheme = window.location.protocol === "https:" ? "wss" : "ws";
    const query = token ? `?token=${encodeURIComponent(token)}` : "";
    const socket = new WebSocket(`${scheme}://${window.location.host}/ws${query}`);
    socket.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data) as { event?: string; device?: Device };
        if (payload.event === "device_state_changed" && payload.device) applyUpdate(payload.device);
      } catch { /* Ignore malformed real-time messages. */ }
    };
    return () => socket.close();
  }, [applyUpdate]);

  const rooms = useMemo(() => [...new Set(devices.map((device) => device.room_name))], [devices]);
  const command = async (device: Device, action: DeviceAction, value?: number) => {
    setBusyId(device.id); setError(null);
    try { applyUpdate(await controlDevice(device.id, action, value)); }
    catch (caught) {
      const message = caught instanceof Error ? caught.message : "The device did not accept that command.";
      setError(message);
    } finally { setBusyId(null); }
  };

  return <section className="space-y-7">
    <div className="flex flex-wrap items-end justify-between gap-4">
      <div><p className="text-sm font-semibold uppercase tracking-[0.16em] text-blue-600">Live controls</p><h1 className="mt-2 text-3xl font-semibold tracking-tight">Devices</h1><p className="mt-2 text-slate-600">Control your connected home from one place.</p></div>
      <button type="button" onClick={() => void load()} className="rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-medium hover:bg-slate-50">Refresh</button>
    </div>
    {error && <p role="alert" className="rounded-xl bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</p>}
    {loading ? <div className="flex items-center gap-2 py-12 text-slate-600"><LoaderCircle className="animate-spin" size={20} /> Loading devices…</div> : devices.length === 0 ? <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center text-slate-600">No devices are available in this home yet.</div> : <div className="space-y-8">
      {rooms.map((room) => <div key={room}><h2 className="mb-3 text-lg font-semibold">{room}</h2><div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{devices.filter((device) => device.room_name === room).map((device) => <DeviceCard key={device.id} device={device} busy={busyId === device.id} onCommand={command} />)}</div></div>)}
    </div>}
  </section>;
}

function DeviceCard({ device, busy, onCommand }: { device: Device; busy: boolean; onCommand: (device: Device, action: DeviceAction, value?: number) => Promise<void> }) {
  const Icon = icons[device.type as keyof typeof icons] ?? Activity;
  const state = device.state;
  const canPower = device.type !== "temperature_sensor";
  return <article className={`rounded-2xl border bg-white p-5 shadow-sm ${device.online ? "border-slate-200" : "border-rose-200"}`}>
    <div className="flex items-start justify-between gap-4"><span className={`flex h-10 w-10 items-center justify-center rounded-xl ${device.status === "on" ? "bg-blue-50 text-blue-600" : "bg-slate-100 text-slate-500"}`}><Icon size={20} /></span><span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${device.online ? "bg-emerald-50 text-emerald-700" : "bg-rose-50 text-rose-700"}`}>{device.online ? "Online" : "Offline"}</span></div>
    <h3 className="mt-4 font-semibold">{device.name}</h3><p className="mt-1 text-sm text-slate-500">{deviceDetail(device)}</p>
    {canPower && <button type="button" disabled={busy || !device.online} onClick={() => void onCommand(device, device.status === "on" ? "turn_off" : "turn_on")} className={`mt-5 w-full rounded-lg px-3 py-2 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-50 ${device.status === "on" ? "bg-slate-900 text-white hover:bg-slate-700" : "bg-blue-600 text-white hover:bg-blue-700"}`}>{busy ? "Updating…" : device.status === "on" ? "Turn off" : "Turn on"}</button>}
    {device.type === "light" && state?.power && <label className="mt-4 block text-sm text-slate-600">Brightness <input aria-label={`${device.name} brightness`} className="mt-2 w-full accent-blue-600" type="range" min="1" max="100" value={state.brightness ?? 100} disabled={busy} onChange={(event) => void onCommand(device, "set_brightness", Number(event.target.value))} /></label>}
    {device.type === "fan" && state?.power && <label className="mt-4 block text-sm text-slate-600">Speed <input aria-label={`${device.name} speed`} className="mt-2 w-full accent-blue-600" type="range" min="1" max="5" value={state.fan_speed ?? 1} disabled={busy} onChange={(event) => void onCommand(device, "set_fan_speed", Number(event.target.value))} /></label>}
    {device.type === "ac" && state?.power && <label className="mt-4 block text-sm text-slate-600">Target temperature <input aria-label={`${device.name} temperature`} className="mt-2 w-full accent-blue-600" type="range" min="16" max="30" value={state.target_temperature ?? 22} disabled={busy} onChange={(event) => void onCommand(device, "set_ac_temperature", Number(event.target.value))} /></label>}
  </article>;
}
