import { Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "./components/layout/app-layout";
import { SalonDetailPage } from "./pages/salon-detail-page";
import { SalonListPage } from "./pages/salon-list-page";

const App = () => {
  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route index element={<SalonListPage />} />
        <Route path="salons/:salonId" element={<SalonDetailPage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Route>
    </Routes>
  );
};

export default App;
