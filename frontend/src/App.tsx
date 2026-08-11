import { Navigate, Route, Routes } from "react-router-dom";

import { AppShell } from "./layouts/AppShell";
import { DashboardPage } from "./pages/DashboardPage";
import { DevicesPage } from "./pages/DevicesPage";
import { RoomsPage } from "./pages/RoomsPage";
import { ActivityPage } from "./pages/ActivityPage";
import { AutomationsPage } from "./pages/AutomationsPage";
import { AssistantPage } from "./pages/AssistantPage";
import { SettingsPage } from "./pages/SettingsPage";

export function App() {
  return (
    <Routes>
      <Route path="/login" element={<Navigate to="/dashboard" replace />} />
      <Route element={<AppShell />}>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/dashboard" element={<DashboardPage />} />
        <Route path="/devices" element={<DevicesPage />} />
        <Route path="/rooms" element={<RoomsPage />} />
        <Route path="/assistant" element={<AssistantPage />} />
        <Route path="/automations" element={<AutomationsPage />} />
        <Route path="/activity" element={<ActivityPage />} />
        <Route path="/settings" element={<SettingsPage />} />
      </Route>
    </Routes>
  );
}
