import { Routes, Route } from "react-router-dom";

import { AppLayout } from "./layouts/AppLayout";
import { AlertsPage } from "./pages/AlertsPage";
import { OverviewPage } from "./pages/OverviewPage";
import { ProcessesPage } from "./pages/ProcessesPage";
import { QuotasPage } from "./pages/QuotasPage";
import { UserDetailPage } from "./pages/UserDetailPage";
import { UsersPage } from "./pages/UsersPage";

export default function App() {
  return (
    <AppLayout>
      <Routes>
        <Route path="/" element={<OverviewPage />} />
        <Route path="/users" element={<UsersPage />} />
        <Route path="/users/:username" element={<UserDetailPage />} />
        <Route path="/processes" element={<ProcessesPage />} />
        <Route path="/alerts" element={<AlertsPage />} />
        <Route path="/quotas" element={<QuotasPage />} />
      </Routes>
    </AppLayout>
  );
}

