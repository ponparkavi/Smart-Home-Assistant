import { useEffect, useState, type FormEvent } from "react";
import { BedDouble, ChefHat, House, Lamp, Pencil, Plus, Sofa, Trash2, X } from "lucide-react";

import { createRoom, deleteRoom, listRooms, updateRoom } from "../services/home";
import type { Room } from "../types/home";

const roomIcons = ["House", "Sofa", "Bed", "Kitchen", "Lamp"] as const;
const iconMap = { House, Sofa, Bed: BedDouble, Kitchen: ChefHat, Lamp };

export function RoomsPage() {
  const [rooms, setRooms] = useState<Room[]>([]); const [loading, setLoading] = useState(true); const [error, setError] = useState<string | null>(null);
  const [editing, setEditing] = useState<Room | null | "new">(null); const [name, setName] = useState(""); const [icon, setIcon] = useState("House"); const [saving, setSaving] = useState(false);
  const load = async () => { setLoading(true); try { setRooms(await listRooms()); } catch { setError("Could not load rooms."); } finally { setLoading(false); } };
  useEffect(() => { void load(); }, []);
  const edit = (room: Room | "new") => { setEditing(room); setName(room === "new" ? "" : room.name); setIcon(room === "new" ? "House" : room.icon || "House"); setError(null); };
  const submit = async (event: FormEvent) => {
    event.preventDefault();
    if (!name.trim()) return;
    setSaving(true);
    try {
      if (editing === "new") {
        const created = await createRoom(name.trim(), icon);
        setRooms((current) => [...current, created].sort((a, b) => a.name.localeCompare(b.name)));
      } else if (editing) {
        const updated = await updateRoom(editing.id, name.trim(), icon);
        setRooms((current) => current.map((room) => room.id === updated.id ? updated : room));
      }
      setEditing(null);
    } catch { setError("Could not save this room."); }
    finally { setSaving(false); }
  };
  const remove = async (room: Room) => { if (!window.confirm(`Delete ${room.name}?`)) return; try { await deleteRoom(room.id); setRooms((current) => current.filter((item) => item.id !== room.id)); } catch { setError("Rooms containing devices cannot be deleted."); } };
  return <section className="space-y-7"><div className="flex flex-wrap items-end justify-between gap-4"><div><p className="text-sm font-semibold uppercase tracking-[0.16em] text-blue-600">Home layout</p><h1 className="mt-2 text-3xl font-semibold tracking-tight">Rooms</h1><p className="mt-2 text-slate-600">Organize the spaces in your home.</p></div><button type="button" onClick={() => edit("new")} className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white hover:bg-blue-700"><Plus size={17} /> Add room</button></div>{error && <p role="alert" className="rounded-xl bg-rose-50 px-4 py-3 text-sm text-rose-700">{error}</p>}{loading ? <p className="py-10 text-slate-600">Loading rooms…</p> : <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">{rooms.map((room) => <RoomCard key={room.id} room={room} onEdit={() => edit(room)} onDelete={() => void remove(room)} />)}</div>}{!loading && rooms.length === 0 && <p className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center text-slate-600">Create your first room to begin organizing devices.</p>}{editing && <RoomForm name={name} icon={icon} saving={saving} onName={setName} onIcon={setIcon} onCancel={() => setEditing(null)} onSubmit={submit} />}</section>;
}

function RoomCard({ room, onEdit, onDelete }: { room: Room; onEdit: () => void; onDelete: () => void }) { const Icon = iconMap[room.icon as keyof typeof iconMap] || House; return <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"><div className="flex items-start justify-between"><span className="flex h-11 w-11 items-center justify-center rounded-xl bg-blue-50 text-blue-600"><Icon size={22} /></span><div className="flex gap-1"><button aria-label={`Edit ${room.name}`} onClick={onEdit} className="rounded-lg p-2 text-slate-500 hover:bg-slate-100"><Pencil size={16} /></button><button aria-label={`Delete ${room.name}`} onClick={onDelete} className="rounded-lg p-2 text-slate-500 hover:bg-rose-50 hover:text-rose-700"><Trash2 size={16} /></button></div></div><h2 className="mt-5 font-semibold">{room.name}</h2><p className="mt-1 text-sm text-slate-500">{room.device_count} {room.device_count === 1 ? "device" : "devices"}</p></article>; }
function RoomForm({ name, icon, saving, onName, onIcon, onCancel, onSubmit }: { name: string; icon: string; saving: boolean; onName: (value: string) => void; onIcon: (value: string) => void; onCancel: () => void; onSubmit: (event: FormEvent) => void }) { return <div className="fixed inset-0 z-20 flex items-center justify-center bg-slate-950/30 p-4"><form onSubmit={onSubmit} className="w-full max-w-md rounded-2xl bg-white p-6 shadow-xl"><div className="flex items-center justify-between"><h2 className="text-lg font-semibold">Room details</h2><button type="button" aria-label="Close" onClick={onCancel} className="rounded-lg p-1 text-slate-500 hover:bg-slate-100"><X size={20} /></button></div><label className="mt-5 block text-sm font-medium">Name<input autoFocus value={name} onChange={(event) => onName(event.target.value)} maxLength={120} className="mt-2 w-full rounded-lg border border-slate-300 px-3 py-2 outline-none focus:border-blue-500" placeholder="e.g. Office" /></label><p className="mt-5 text-sm font-medium">Icon</p><div className="mt-2 flex gap-2">{roomIcons.map((candidate) => { const Icon = iconMap[candidate]; return <button type="button" key={candidate} aria-label={candidate} onClick={() => onIcon(candidate)} className={`rounded-lg p-2 ${icon === candidate ? "bg-blue-600 text-white" : "bg-slate-100 text-slate-600"}`}><Icon size={19} /></button>; })}</div><div className="mt-6 flex justify-end gap-3"><button type="button" onClick={onCancel} className="rounded-lg px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-100">Cancel</button><button disabled={saving || !name.trim()} className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white disabled:opacity-50">{saving ? "Saving…" : "Save room"}</button></div></form></div>; }
