import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { MainLayout } from './layouts/MainLayout';
import { Login } from './pages/Login';
import { Dashboard } from './pages/Dashboard';
import { PersonInvestigation } from './pages/PersonInvestigation';
import { Cases } from './pages/Cases';
import { CaseDetail } from './pages/CaseDetail';
import { Alerts } from './pages/Alerts';
import { Analytics } from './pages/Analytics';
import { DataIngestion } from './pages/DataIngestion';
import { Assistant } from './pages/Assistant';
import { Reports } from './pages/Reports';
import { AuditLogs } from './pages/AuditLogs';
import { Timeline } from './pages/Timeline';

// Protected route wrapper
const ProtectedRoute: React.FC<{ children: React.ReactElement }> = ({ children }) => {
  const token = localStorage.getItem('cna_token');
  if (!token) {
    return <Navigate to="/login" replace />;
  }
  return children;
};

export const App: React.FC = () => {
  return (
    <Router>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <MainLayout />
            </ProtectedRoute>
          }
        >
          <Route index element={<Dashboard />} />
          <Route path="person/:id" element={<PersonInvestigation />} />
          <Route path="cases" element={<Cases />} />
          <Route path="cases/:id" element={<CaseDetail />} />
          <Route path="alerts" element={<Alerts />} />
          <Route path="analytics" element={<Analytics />} />
          <Route path="ingestion" element={<DataIngestion />} />
          <Route path="assistant" element={<Assistant />} />
          <Route path="reports" element={<Reports />} />
          <Route path="timeline" element={<Timeline />} />
          <Route path="audit" element={<AuditLogs />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Router>
  );
};

export default App;
