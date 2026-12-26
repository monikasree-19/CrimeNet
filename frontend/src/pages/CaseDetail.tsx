import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, useOutletContext } from 'react-router-dom';
import { FolderKanban, ShieldAlert, Users, Calendar, ArrowLeft, Bot, FileText, Share2 } from 'lucide-react';
import { casesApi } from '../services/api';
import { CaseDetail as CaseDetailType } from '../types';
import { CytoscapeGraph } from '../graph/CytoscapeGraph';

export const CaseDetail: React.FC = () => {
  const { setSelectedEntityId, setSelectedEdge } = useOutletContext<{
    setSelectedEntityId?: (id: string) => void;
    setSelectedEdge?: (edge: any) => void;
  }>();
  const { id } = useParams<{ id: string }>();
  const caseId = id || 'CASE-2026-001';
  const navigate = useNavigate();

  const [caseData, setCaseData] = useState<CaseDetailType | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    casesApi.getCase(caseId)
      .then(res => setCaseData(res))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  }, [caseId]);

  if (loading && !caseData) {
    return (
      <div className="flex flex-col items-center justify-center py-28 text-slate-400 space-y-4">
        <div className="w-8 h-8 border-2 border-rose-500 border-t-transparent rounded-full animate-spin"></div>
        <span className="font-mono text-xs">Loading case dossier {caseId}...</span>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Back button */}
      <button
        onClick={() => navigate('/cases')}
        className="flex items-center gap-2 text-xs font-mono text-slate-400 hover:text-slate-200 transition-colors"
      >
        <ArrowLeft className="w-4 h-4" />
        <span>Return to All Cases</span>
      </button>

      {/* Case Header */}
      <div className="p-6 rounded-2xl border border-rose-500/30 bg-slate-900/80 backdrop-blur-xl shadow-xl space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-12 h-12 rounded-xl bg-rose-600/20 border border-rose-500/30 flex items-center justify-center text-rose-400">
              <FolderKanban className="w-6 h-6" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-mono text-xs text-rose-400 font-bold">{caseData?.id}</span>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-rose-500/10 text-rose-400 border border-rose-500/20">
                  {caseData?.priority} PRIORITY
                </span>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                  {caseData?.status}
                </span>
              </div>
              <h1 className="text-lg font-bold text-slate-100 mt-1">{caseData?.title}</h1>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <button
              onClick={() => navigate(`/assistant?case=${caseId}`)}
              className="px-3.5 py-2 rounded-lg bg-cyan-600/20 hover:bg-cyan-600/30 text-cyan-300 border border-cyan-500/30 text-xs font-medium flex items-center gap-1.5 transition-colors"
            >
              <Bot className="w-4 h-4" />
              <span>Query AI on Case</span>
            </button>
            <button
              onClick={() => navigate(`/reports?case=${caseId}`)}
              className="px-3.5 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-medium flex items-center gap-1.5 transition-colors"
            >
              <FileText className="w-4 h-4" />
              <span>Generate Case Report</span>
            </button>
          </div>
        </div>

        <p className="text-xs text-slate-300 max-w-3xl leading-relaxed">
          {caseData?.description}
        </p>

        <div className="flex flex-wrap items-center gap-6 pt-3 border-t border-slate-800/80 text-xs text-slate-400 font-mono">
          <span>Lead Investigator: <strong className="text-slate-200">{caseData?.lead_investigator}</strong></span>
          <span>Dossier Opened: <strong className="text-slate-200">{caseData?.created_date}</strong></span>
          <span>Associated Entities: <strong className="text-cyan-400">{caseData?.associated_entities.length}</strong></span>
          <span>Active Alerts: <strong className="text-amber-400">{caseData?.alerts.length}</strong></span>
        </div>
      </div>

      {/* Case Subgraph */}
      {caseData?.subgraph && (
        <div className="space-y-2">
          <div className="flex items-center justify-between text-xs font-mono text-slate-300">
            <span className="flex items-center gap-1.5">
              <Share2 className="w-4 h-4 text-rose-400" />
              <span>CASE OPERATIONAL KNOWLEDGE SUBGRAPH</span>
            </span>
            <span className="text-slate-500">Entities connected to {caseId}</span>
          </div>
          <CytoscapeGraph
            data={caseData.subgraph}
            height="400px"
            onNodeClick={(node) => setSelectedEntityId && setSelectedEntityId(node.id)}
            onEdgeClick={(edge) => setSelectedEdge && setSelectedEdge(edge)}
          />
        </div>
      )}

      {/* Entities & Alerts Two Column Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Associated Entities List */}
        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-3">
          <h3 className="text-xs font-bold text-slate-200 font-mono uppercase tracking-wider flex items-center gap-2">
            <Users className="w-4 h-4 text-blue-400" />
            <span>Associated Subjects & Assets ({caseData?.associated_entities.length})</span>
          </h3>

          <div className="divide-y divide-slate-800 max-h-96 overflow-y-auto">
            {caseData?.associated_entities.map((ent) => (
              <div
                key={ent.id}
                onClick={() => {
                  if (ent.type === 'Person') navigate(`/person/${ent.id}`);
                }}
                className="py-2.5 flex items-center justify-between hover:bg-slate-800/40 px-2 rounded-lg cursor-pointer transition-colors"
              >
                <div>
                  <div className="text-xs font-semibold text-slate-200 hover:text-cyan-400">
                    {ent.name}
                  </div>
                  <div className="text-[10px] text-slate-400 font-mono">
                    {ent.id} • Role: {ent.role}
                  </div>
                </div>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                  {ent.type}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Case Alerts & Anomaly Indicators */}
        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-3">
          <h3 className="text-xs font-bold text-slate-200 font-mono uppercase tracking-wider flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-amber-400" />
            <span>Operational Alerts on Case ({caseData?.alerts.length})</span>
          </h3>

          <div className="space-y-2.5 max-h-96 overflow-y-auto">
            {caseData?.alerts.map((alt) => (
              <div key={alt.id} className="p-3 rounded-lg bg-slate-950/60 border border-slate-800 space-y-1.5">
                <div className="flex items-center justify-between text-xs">
                  <span className="font-semibold text-slate-200">{alt.alert_type}</span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-rose-500/10 text-rose-400 border border-rose-500/20">
                    {alt.severity}
                  </span>
                </div>
                <p className="text-[11px] text-slate-400">{alt.explanation}</p>
                <div className="flex items-center justify-between text-[10px] font-mono text-slate-500 pt-1 border-t border-slate-800/60">
                  <span>Target: {alt.entity_id}</span>
                  <span>Confidence: {Math.round(alt.confidence * 100)}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
