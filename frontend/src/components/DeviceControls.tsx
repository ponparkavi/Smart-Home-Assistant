import { Activity, Lightbulb, LoaderCircle, Plug, Power, Snowflake, Thermometer, Wind } from "lucide-react";

import type { Device, DeviceAction } from "../types/devices";

const icons = { light: Lightbulb, fan: Wind, ac: Snowflake, temperature_sensor: Thermometer, smart_plug: Plug };

export function DeviceIcon({ device, size = 18 }: { device: Device; size?: number }) {
  const Icon = icons[device.type as keyof typeof icons] ?? Activity;
  return <Icon size={size} aria-hidden="true" />;
}

export function deviceSummary(device: Device) {
  const state = device.state;
  if (!state) return "No state reported";
  if (device.type === "temperature_sensor") return `${state.temperature ?? "–"}°C · ${state.humidity ?? "–"}% humidity`;
  if (device.type === "smart_plug") return state.energy_usage !== null ? `${state.energy_usage.toFixed(2)} kWh today` : "Power outlet";
  if (device.type === "ac") return state.target_temperature !== null ? `${state.target_temperature}°C target` : "Climate control";
  if (device.type === "fan") return state.fan_speed !== null ? `Speed ${state.fan_speed}` : "Fan control";
  if (device.type === "light" && state.power) return `${state.brightness ?? 100}% brightness`;
  return device.status === "on" ? "On" : "Off";
}

export function stateLabel(device: Device) {
  if (!device.online) return "Offline";
  return device.status === "on" || device.type === "temperature_sensor" ? "Active" : "Inactive";
}

export function DeviceControlPanel({ device, busy, onCommand }: { device: Device; busy: boolean; onCommand: (device: Device, action: DeviceAction, value?: number) => Promise<void> }) {
  const state = device.state;
  const canPower = device.type !== "temperature_sensor";
  const label = stateLabel(device);
  const slider = (text: string, action: DeviceAction, min: number, max: number, value: number, unit: string) => <label className="mt-5 block text-sm font-medium text-slate-600 dark:text-slate-300">{text}<span className="float-right tabular-nums text-slate-500 dark:text-slate-400">{value}{unit}</span><input aria-label={`${device.name} ${text}`} className="mt-2 w-full accent-blue-600" type="range" min={min} max={max} value={value} disabled={busy || !device.online} onChange={(event) => void onCommand(device, action, Number(event.target.value))} /></label>;
  return <aside className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm dark:border-slate-700 dark:bg-slate-900">
    <div className="flex items-start gap-3"><span className={`flex h-11 w-11 items-center justify-center rounded-xl ${label === "Active" ? "bg-blue-50 text-blue-600 dark:bg-blue-950/60 dark:text-blue-300" : "bg-slate-100 text-slate-500 dark:bg-slate-800 dark:text-slate-300"}`}><DeviceIcon device={device} size={21} /></span><div className="min-w-0 flex-1"><div className="flex items-center justify-between gap-2"><h2 className="truncate font-semibold text-slate-900 dark:text-white">{device.name}</h2><span className={`rounded-full px-2 py-1 text-xs font-semibold ${label === "Active" ? "bg-emerald-50 text-emerald-700 dark:bg-emerald-950/60 dark:text-emerald-300" : label === "Offline" ? "bg-rose-50 text-rose-700 dark:bg-rose-950/60 dark:text-rose-300" : "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-300"}`}>{label}</span></div><p className="mt-1 text-sm text-slate-500 dark:text-slate-400">{deviceSummary(device)}</p></div></div>
    {canPower && <button type="button" disabled={busy || !device.online} onClick={() => void onCommand(device, device.status === "on" ? "turn_off" : "turn_on")} className={`mt-5 inline-flex w-full items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold transition disabled:cursor-not-allowed disabled:opacity-50 ${device.status === "on" ? "bg-slate-900 text-white hover:bg-slate-700 dark:bg-slate-100 dark:text-slate-900 dark:hover:bg-white" : "bg-blue-600 text-white hover:bg-blue-700"}`}>{busy ? <LoaderCircle className="animate-spin" size={16} /> : <Power size={16} />} {busy ? "Updating…" : device.status === "on" ? "Turn off" : "Turn on"}</button>}
    {device.type === "light" && state?.power && slider("Brightness", "set_brightness", 0, 100, state.brightness ?? 100, "%")}
    {device.type === "fan" && state?.power && slider("Fan speed", "set_fan_speed", 1, 3, state.fan_speed ?? 1, "")}
    {device.type === "ac" && state?.power && slider("Temperature", "set_ac_temperature", 16, 30, state.target_temperature ?? 22, "°C")}
    {!device.online && <p className="mt-4 text-sm text-rose-600 dark:text-rose-300">This device is offline and cannot be controlled.</p>}
  </aside>;
}
