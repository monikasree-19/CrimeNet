import React, { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { FileText, Download, Printer, Shield, Sparkles, CheckCircle2, FileJson } from 'lucide-react';
import { reportsApi } from '../services/api';

export const Reports: React.FC = () => {
  const [searchParams] = useSearchParams();
  const initialEntity = searchParams.get('entity') || 'P014';
  const initialCase = searchParams.get('case') || 'CASE-2026-001';

  const [entityId, setEntityId] = useState(initialEntity);
  const [caseId, setCaseId] = useState(initialCase);
  const [loading, setLoading] = useState(false);
  const [report, setReport] = useState<any>(null);

  const handleGenerate = async () => {
    setLoading(true);
    try {
      const res = await reportsApi.generateReport({
        entity_id: entityId.trim().toUpperCase(),
        case_id: caseId.trim().toUpperCase()
      });
      setReport(res);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadPdf = async () => {
    try {
      const res = await reportsApi.exportPdf({
        entity_id: entityId.trim().toUpperCase(),
        case_id: caseId.trim().toUpperCase()
      });
      const url = window.URL.createObjectURL(new Blob([res]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${report?.report_id || 'REPORT'}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (e) {
      console.error(e);
      window.print();
    }
  };

  const handleExportJson = () => {
    if (!report) return;
    const blob = new Blob([JSON.stringify(report, null, 2)], { type: 'application/json' });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `${report.report_id}.json`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  };

  return (
    <div className="space-y-6 max-w-5xl mx-auto">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <FileText className="w-5 h-5 text-cyan-400" />
            <span>Formal Network Intelligence Reports</span>
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Structured analytical dossiers compiling topology, communication frequencies, and grounded evidence.
          </p>
        </div>

        {/* Action Controls */}
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <div className="flex items-center gap-1.5 bg-slate-900 border border-slate-700 px-2.5 py-1.5 rounded-lg">
            <span className="text-slate-400 font-mono">Entity:</span>
            <input
              type="text"
              value={entityId}
              onChange={(e) => setEntityId(e.target.value)}
              placeholder="P014"
              className="bg-transparent border-none text-slate-200 font-mono w-16 uppercase focus:outline-none"
            />
          </div>

          <div className="flex items-center gap-1.5 bg-slate-900 border border-slate-700 px-2.5 py-1.5 rounded-lg">
            <span className="text-slate-400 font-mono">Case:</span>
            <input
              type="text"
              value={caseId}
              onChange={(e) => setCaseId(e.target.value)}
              placeholder="CASE-2026-001"
              className="bg-transparent border-none text-slate-200 font-mono w-28 uppercase focus:outline-none"
            />
          </div>

          <button
            onClick={handleGenerate}
            disabled={loading}
            className="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white font-medium shadow-md transition-colors"
          >
            {loading ? 'Compiling...' : 'Generate Report'}
          </button>
        </div>
      </div>

      {/* Generated Report View */}
      {report ? (
        <div className="p-8 rounded-2xl border border-slate-800 bg-slate-900/80 backdrop-blur-xl shadow-2xl space-y-6 text-xs text-slate-300">
          {/* Top Bar with Export Buttons */}
          <div className="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-slate-800">
            <div>
              <span className="text-[10px] font-mono text-cyan-400 px-2 py-0.5 rounded bg-cyan-950 border border-cyan-800 uppercase">
                {report.classification}
              </span>
              <div className="font-mono text-slate-400 text-[11px] mt-1">
                Dossier Identifier: <strong className="text-slate-200">{report.report_id}</strong> • Generated: {report.generated_at}
              </div>
            </div>

            <div className="flex items-center gap-2">
              <button
                onClick={handleDownloadPdf}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition-colors"
              >
                <Download className="w-3.5 h-3.5" />
                <span>Export PDF</span>
              </button>
              <button
                onClick={handleExportJson}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 transition-colors"
              >
                <FileJson className="w-3.5 h-3.5" />
                <span>Export JSON</span>
              </button>
            </div>
          </div>

          {/* Title */}
          <div>
            <h2 className="text-lg font-bold text-slate-100">{report.title}</h2>
            <p className="text-slate-400 text-xs mt-0.5">Associated with {report.associated_case?.title} ({report.associated_case?.id})</p>
          </div>

          {/* Target Profile Summary Grid */}
          <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 grid grid-cols-2 sm:grid-cols-4 gap-4">
            <div>
              <span className="text-slate-500 font-mono text-[10px]">TARGET IDENTIFIER</span>
              <div className="text-slate-200 font-mono font-bold mt-0.5">{report.target_entity?.id}</div>
            </div>
            <div>
              <span className="text-slate-500 font-mono text-[10px]">FULL LEGAL NAME</span>
              <div className="text-slate-200 font-medium mt-0.5">{report.target_entity?.name}</div>
            </div>
            <div>
              <span className="text-slate-500 font-mono text-[10px]">COMMUNITY CLUSTER</span>
              <div className="text-cyan-400 font-mono font-semibold mt-0.5">{report.target_entity?.community}</div>
            </div>
            <div>
              <span className="text-slate-500 font-mono text-[10px]">NETWORK IMPORTANCE</span>
              <div className="text-cyan-400 font-mono font-bold mt-0.5">{report.target_entity?.network_importance}</div>
            </div>
          </div>

          {/* AI Grounded Synthesis */}
          <div className="p-5 rounded-xl bg-slate-950/40 border border-slate-800/80 space-y-2">
            <h3 className="font-semibold text-slate-200 font-mono uppercase tracking-wider text-[11px] text-cyan-400">
              Investigative Synthesis & Network Findings
            </h3>
            <div className="prose prose-invert max-w-none text-xs leading-relaxed whitespace-pre-line text-slate-300">
              {report.ai_synthesis}
            </div>
          </div>

          {/* Evidence Citations */}
          <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800 space-y-2">
            <h3 className="font-semibold text-slate-200 font-mono uppercase tracking-wider text-[11px]">
              Corroborating Evidence Dossier Citations
            </h3>
            <div className="flex flex-wrap gap-2">
              {report.evidence_citations?.map((c: string) => (
                <span key={c} className="px-2 py-1 rounded bg-slate-800 font-mono text-cyan-300 border border-slate-700">
                  {c}
                </span>
              ))}
            </div>
          </div>

          {/* Ethical Guardrail Disclaimer */}
          <div className="p-3 rounded-lg bg-slate-950 border border-slate-800/80 text-[11px] text-slate-400 text-center font-mono">
            {report.notice}
          </div>
        </div>
      ) : (
        <div className="p-16 rounded-2xl border border-slate-800 bg-slate-900/40 text-center space-y-3">
          <FileText className="w-10 h-10 text-slate-600 mx-auto" />
          <h3 className="text-sm font-semibold text-slate-300">No Report Generated Yet</h3>
          <p className="text-xs text-slate-500 max-w-md mx-auto">
            Select a target entity identifier and case docket above, then click <strong>Generate Report</strong> to compile a complete intelligence brief.
          </p>
        </div>
      )}
    </div>
  );
};
