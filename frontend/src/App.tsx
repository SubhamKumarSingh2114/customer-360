import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AuthProvider, useAuth } from "./hooks/useAuth";
import DashboardLayout from "./layouts/DashboardLayout";
import LoginPage from "./pages/LoginPage";
import OverviewPage from "./pages/OverviewPage";
import CustomerDirectoryPage from "./pages/CustomerDirectoryPage";
import CustomerProfilePage from "./pages/CustomerProfilePage";
import DataIngestionPage from "./pages/DataIngestionPage";
import IdentityMatchingPage from "./pages/IdentityMatchingPage";
import GoldenRecordsPage from "./pages/GoldenRecordsPage";
import TransactionsPage from "./pages/TransactionsPage";
import DataQualityPage from "./pages/DataQualityPage";
import AuditHistoryPage from "./pages/AuditHistoryPage";
import SettingsPage from "./pages/SettingsPage";

const queryClient = new QueryClient();

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { token } = useAuth();
  if (!token) return <Navigate to="/login" replace />;
  return <>{children}</>;
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route
              path="/"
              element={
                <ProtectedRoute>
                  <DashboardLayout />
                </ProtectedRoute>
              }
            >
              <Route index element={<OverviewPage />} />
              <Route path="customers" element={<CustomerDirectoryPage />} />
              <Route path="customers/:id" element={<CustomerProfilePage />} />
              <Route path="ingestion" element={<DataIngestionPage />} />
              <Route path="matching" element={<IdentityMatchingPage />} />
              <Route path="golden-records" element={<GoldenRecordsPage />} />
              <Route path="transactions" element={<TransactionsPage />} />
              <Route path="data-quality" element={<DataQualityPage />} />
              <Route path="audit-history" element={<AuditHistoryPage />} />
              <Route path="settings" element={<SettingsPage />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </QueryClientProvider>
  );
}
