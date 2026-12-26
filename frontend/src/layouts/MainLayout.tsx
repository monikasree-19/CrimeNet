import React, { useState } from 'react';
import { Outlet } from 'react-router-dom';
import { Sidebar } from '../components/Sidebar';
import { Navbar } from '../components/Navbar';
import { RandomDemoBar } from '../components/RandomDemoBar';
import { DetailDrawer } from '../components/DetailDrawer';
import { EdgeDetailDrawer } from '../components/EdgeDetailDrawer';
import { GraphEdge } from '../types';

export const MainLayout: React.FC = () => {
  const [selectedEntityId, setSelectedEntityId] = useState<string | null>(null);
  const [selectedEdge, setSelectedEdge] = useState<GraphEdge | null>(null);
  const [selectedEvidenceId, setSelectedEvidenceId] = useState<string | null>(null);

  return (
    <div className="flex h-screen overflow-hidden bg-[#0a0f1d] text-slate-100">
      {/* Sidebar */}
      <Sidebar />

      {/* Main Content Area */}
      <div className="flex flex-col flex-1 min-w-0 overflow-hidden">
        <Navbar />

        <main className="flex-1 overflow-y-auto p-4 sm:p-6 space-y-5">
          {/* Top Quick Action Bar */}
          <RandomDemoBar />

          {/* Page Routing Outlet */}
          <Outlet context={{ setSelectedEntityId, setSelectedEdge, setSelectedEvidenceId }} />
        </main>
      </div>

      {/* Global Slide-Over Entity Detail Drawer */}
      <DetailDrawer
        entityId={selectedEntityId}
        onClose={() => setSelectedEntityId(null)}
      />

      {/* Global Slide-Over Edge Provenance Drawer */}
      <EdgeDetailDrawer
        edge={selectedEdge}
        evidenceId={selectedEvidenceId}
        onClose={() => {
          setSelectedEdge(null);
          setSelectedEvidenceId(null);
        }}
      />
    </div>
  );
};
