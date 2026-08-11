import { Box, CircleOff, Cuboid, LayoutGrid, Radio, Sparkles } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import type { Device, DeviceAction } from "../types/devices";
import { DeviceControlPanel, DeviceIcon, stateLabel } from "./DeviceControls";

type RoomLayout = { key: string; name: string; accent: string; points: Array<{ left: string; top: string }> };

// This layout descriptor is deliberately separate from device data so the same scene model can later render a 3D view.
const defaultLayouts: RoomLayout[] = [
  { key: "living", name: "Living Room", accent: "bg-amber-100/80 dark:bg-amber-950/30", points: [{ left: "23%", top: "36%" }, { left: "68%", top: "66%" }, { left: "77%", top: "24%" }] },
  { key: "bedroom", name: "Bedroom", accent: "bg-violet-100/75 dark:bg-violet-950/30", points: [{ left: "24%", top: "28%" }, { left: "70%", top: "48%" }, { left: "45%", top: "76%" }] },
  { key: "kitchen", name: "Kitchen", accent: "bg-sky-100/80 dark:bg-sky-950/30", points: [{ left: "28%", top: "67%" }, { left: "70%", top: "29%" }, { left: "72%", top: "73%" }] },
  { key: "bathroom", name: "Bathroom", accent: "bg-emerald-100/75 dark:bg-emerald-950/30", points: [{ left: "30%", top: "40%" }, { left: "72%", top: "67%" }, { left: "69%", top: "24%" }] },
];

function layoutFor(roomName: string, index: number): RoomLayout {
  const found = defaultLayouts.find((layout) => layout.name.toLowerCase() === roomName.toLowerCase());
  return found ?? { ...defaultLayouts[index % defaultLayouts.length], key: `${roomName}-${index}`, name: roomName };
}

function seededPosition(device: Device): { left: string; top: string } | null {
  const position = device.state?.state_data.floor_plan;
  if (!position || typeof position !== "object" || Array.isArray(position)) return null;
  const { x, y } = position as Record<string, unknown>;
  return typeof x === "number" && typeof y === "number" && x >= 0 && x <= 100 && y >= 0 && y <= 100
    ? { left: `${x}%`, top: `${y}%` }
    : null;
}

export function FloorPlan({ devices, roomNames = [], busyId, onCommand }: { devices: Device[]; roomNames?: string[]; busyId: string | null; onCommand: (device: Device, action: DeviceAction, value?: number) => Promise<void> }) {
  const rooms = useMemo(() => [...new Set([...roomNames, ...devices.map((device) => device.room_name)])], [devices, roomNames]);
  const [selectedId, setSelectedId] = useState<string | null>(null);
  const [view, setView] = useState<"2d" | "3d">("2d");
  const selected = devices.find((device) => device.id === selectedId) ?? devices[0] ?? null;
  useEffect(() => { if (selected && !devices.some((device) => device.id === selected.id)) setSelectedId(null); }, [devices, selected]);

  return <div className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_320px]">
    <div className="floor-plan rounded-3xl border border-slate-200 bg-white p-3 shadow-sm dark:border-slate-700 dark:bg-slate-900 sm:p-5">
      <div className="mb-4 flex flex-wrap items-center justify-between gap-3 px-1"><div><p className="text-sm font-semibold text-slate-900 dark:text-white">Interactive floor plan</p><p className="mt-1 text-xs text-slate-500 dark:text-slate-400">Select a device point to inspect or control it.</p></div><div className="flex flex-wrap items-center gap-3"><div className="flex rounded-lg border border-slate-200 bg-slate-50 p-1 dark:border-slate-700 dark:bg-slate-800" aria-label="Floor plan view"><button type="button" onClick={() => setView("2d")} aria-pressed={view === "2d"} className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-semibold ${view === "2d" ? "bg-white text-blue-700 shadow-sm dark:bg-slate-700 dark:text-blue-200" : "text-slate-500 dark:text-slate-400"}`}><LayoutGrid size={14} /> 2D</button><button type="button" onClick={() => setView("3d")} aria-pressed={view === "3d"} className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-semibold ${view === "3d" ? "bg-white text-blue-700 shadow-sm dark:bg-slate-700 dark:text-blue-200" : "text-slate-500 dark:text-slate-400"}`}><Cuboid size={14} /> 3D</button></div><div className="flex items-center gap-3 text-xs font-medium text-slate-500 dark:text-slate-400"><span className="flex items-center gap-1.5"><i className="h-2.5 w-2.5 rounded-full bg-emerald-500" /> Active</span><span className="flex items-center gap-1.5"><i className="h-2.5 w-2.5 rounded-full bg-slate-400" /> Inactive</span><span className="flex items-center gap-1.5"><i className="h-2.5 w-2.5 rounded-full bg-rose-500" /> Offline</span></div></div></div>
      {rooms.length === 0 ? <div className="flex min-h-80 flex-col items-center justify-center text-center text-slate-500 dark:text-slate-400"><CircleOff size={28} /><p className="mt-3">No rooms are available. Start the backend to load the sample home.</p></div> : <div className={`floor-plan-scene grid overflow-hidden rounded-2xl border-4 border-slate-800 bg-slate-800 shadow-inner dark:border-slate-600 sm:grid-cols-2 ${view === "3d" ? "floor-plan-scene-3d" : ""}`}>{rooms.map((room, roomIndex) => { const layout = layoutFor(room, roomIndex); const roomDevices = devices.filter((device) => device.room_name === room); return <section key={room} className={`relative min-h-56 overflow-hidden border-2 border-slate-800 ${layout.accent} dark:border-slate-600 sm:min-h-72`} aria-label={room}><div className="absolute left-4 top-4 rounded-lg bg-white/80 px-2.5 py-1 text-xs font-bold tracking-wide text-slate-700 shadow-sm dark:bg-slate-900/80 dark:text-slate-200">{room}</div><div className="absolute bottom-0 left-1/2 h-1 w-16 -translate-x-1/2 rounded-t bg-white/90 dark:bg-slate-900/90" aria-hidden="true" />{roomDevices.length === 0 && <p className="absolute inset-x-0 top-1/2 text-center text-xs text-slate-500 dark:text-slate-400">No devices reported</p>}{roomDevices.map((device, deviceIndex) => { const point = seededPosition(device) ?? layout.points[deviceIndex % layout.points.length]; const label = stateLabel(device); const active = label === "Active"; return <button key={device.id} type="button" aria-pressed={selected?.id === device.id} aria-label={`Open ${device.name}: ${label}`} onClick={() => setSelectedId(device.id)} style={point} className="floor-device absolute -translate-x-1/2 -translate-y-1/2 text-left"><span className={`relative flex h-11 w-11 items-center justify-center rounded-full border-2 bg-white shadow-md transition ${selected?.id === device.id ? "scale-110 border-blue-600 ring-4 ring-blue-500/20" : "border-white hover:scale-105"} ${!device.online ? "text-rose-600" : active ? "text-blue-600" : "text-slate-500"}`}><DeviceIcon device={device} size={19} />{active && <i className="absolute -right-0.5 -top-0.5 h-3 w-3 rounded-full border-2 border-white bg-emerald-500" />}{!device.online && <i className="absolute -right-0.5 -top-0.5 h-3 w-3 rounded-full border-2 border-white bg-rose-500" />}</span><span className="pointer-events-none absolute left-1/2 top-12 hidden w-max max-w-28 -translate-x-1/2 rounded bg-slate-900 px-2 py-1 text-center text-[10px] font-semibold text-white shadow-lg md:block">{device.name}</span></button>; })}</section>; })}</div>}
      <div className="mt-4 flex items-center gap-2 text-xs text-slate-500 dark:text-slate-400"><Box size={14} /> 2D home scene · structured for a future 3D renderer <Sparkles size={14} className="ml-auto" /></div>
    </div>
    <div className="xl:sticky xl:top-5 xl:self-start">{selected ? <DeviceControlPanel device={selected} busy={busyId === selected.id} onCommand={onCommand} /> : <div className="rounded-2xl border border-dashed border-slate-300 p-8 text-center text-sm text-slate-500 dark:border-slate-700 dark:text-slate-400"><Radio className="mx-auto" size={22} />Select a device to see its controls.</div>}</div>
  </div>;
}
