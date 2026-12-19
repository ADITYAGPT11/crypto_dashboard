import { lazy, Suspense } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import "./App.scss";
import "./styles/tokens.css";
import TopNav from "./components/TopNav";
import DashboardPage from "./components/DashboardPage";

// The chart library is large; load it only when the Chart page opens.
const ChartPage = lazy(() => import("./components/ChartPage"));
const OrderFlowPage = lazy(() => import("./components/OrderFlowPage"));
const OptimizePage = lazy(() => import("./components/OptimizePage"));
const LabPage = lazy(() => import("./components/LabPage"));

function App() {
  return (
    <div className="app">
      <TopNav />
      <Suspense fallback={null}>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/chart" element={<ChartPage />} />
          <Route path="/chart/:symbol" element={<ChartPage />} />
          <Route path="/orderflow" element={<OrderFlowPage />} />
          <Route path="/orderflow/:symbol" element={<OrderFlowPage />} />
          <Route path="/optimize" element={<OptimizePage />} />
          <Route path="/optimize/:id" element={<OptimizePage />} />
          <Route path="/lab" element={<LabPage />} />
          <Route path="/lab/:id" element={<LabPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Suspense>
    </div>
  );
}

export default App;
