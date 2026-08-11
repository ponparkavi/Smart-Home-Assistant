import { useCallback, useEffect, useState } from "react";

import { controlDevice, listDevices } from "../services/devices";
import type { Device, DeviceAction } from "../types/devices";

export function useLiveDevices() {
  const [devices, setDevices] = useState<Device[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);

  const applyUpdate = useCallback((device: Device) => setDevices((current) => {
    const exists = current.some((item) => item.id === device.id);
    return exists ? current.map((item) => item.id === device.id ? device : item) : [...current, device];
  }), []);

  const refresh = useCallback(async () => {
    setIsLoading(true); setError(null);
    try { setDevices(await listDevices()); }
    catch { setError("Could not load your devices. Check that the backend is running."); }
    finally { setIsLoading(false); }
  }, []);

  useEffect(() => { void refresh(); }, [refresh]);

  useEffect(() => {
    const token = localStorage.getItem("smart_home_token");
    const scheme = window.location.protocol === "https:" ? "wss" : "ws";
    const query = token ? `?token=${encodeURIComponent(token)}` : "";
    const socket = new WebSocket(`${scheme}://${window.location.host}/ws${query}`);
    socket.onmessage = (event) => {
      try {
        const payload = JSON.parse(event.data) as { event?: string; device?: Device };
        if (payload.event === "device_state_changed" && payload.device) applyUpdate(payload.device);
      } catch { /* Ignore malformed events without breaking live controls. */ }
    };
    return () => socket.close();
  }, [applyUpdate]);

  const command = useCallback(async (device: Device, action: DeviceAction, value?: number) => {
    setBusyId(device.id); setError(null);
    try { applyUpdate(await controlDevice(device.id, action, value)); }
    catch (caught) { setError(caught instanceof Error ? caught.message : "The device did not accept that command."); }
    finally { setBusyId(null); }
  }, [applyUpdate]);

  return { devices, isLoading, error, busyId, refresh, command, applyUpdate };
}
