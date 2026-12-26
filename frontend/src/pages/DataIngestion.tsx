import React, { useState } from 'react';
import { useOutletContext } from 'react-router-dom';
import {
  FileUp,
  CheckCircle2,
  AlertTriangle,
  Layers,
  Sparkles,
  FileText,
  ArrowRight,
  Database,
  Check,
  UserCheck,
  UserX,
  HelpCircle,
  Phone,
  Car,
  MapPin,
  Building2,
  CreditCard,
  Briefcase,
  Calendar,
  Zap,
  Filter,
  ExternalLink,
  Table,
  Code,
  FileCode,
  ShieldCheck,
  GitCommit
} from 'lucide-react';
import { ingestionApi } from '../services/api';

const ENTITY_TYPE_COLORS: Record<string, { bg: string; text: string; border: string }> = {
  PERSON: { bg: 'bg-indigo-500/10', text: 'text-indigo-400', border: 'border-indigo-500/30' },
  LOCATION: { bg: 'bg-cyan-500/10', text: 'text-cyan-400', border: 'border-cyan-500/30' },
  PHONE: { bg: 'bg-sky-500/10', text: 'text-sky-400', border: 'border-sky-500/30' },
  VEHICLE: { bg: 'bg-amber-500/10', text: 'text-amber-400', border: 'border-amber-500/30' },
  ORGANIZATION: { bg: 'bg-emerald-500/10', text: 'text-emerald-400', border: 'border-emerald-500/30' },
  ACCOUNT: { bg: 'bg-teal-500/10', text: 'text-teal-400', border: 'border-teal-500/30' },
  CASE: { bg: 'bg-rose-500/10', text: 'text-rose-400', border: 'border-rose-500/30' },
  EVENT: { bg: 'bg-purple-500/10', text: 'text-purple-400', border: 'border-purple-500/30' },
  DATE: { bg: 'bg-slate-500/10', text: 'text-slate-400', border: 'border-slate-500/30' },
};

const SAMPLE_TXT = `INVESTIGATIVE FIELD INTELLIGENCE REPORT - OPERATION SAGAR DHWANI
Date: 14 Aug 2026
Case Reference: CASE-2026-001
Incident Reference: EVT-40001

Subject Rajesh Sharma (P001) was observed entering JNPT Container Terminal Port Yard (L001) operating vehicle Toyota Fortuner 4x4 (MH-01-AB-1001). At 14:35 IST, subject placed outbound phone call via +91-98200-01001 to interlocutor Ananya Iyer (P002) at Navi Mumbai Cold Storage Logistics (L003). 

Subsequent financial transaction ledger records swift wire remittance of Rs 4,25,000.00 from account IN-HDFC-01001 to beneficiary account IN-ICICI-01005 associated with Bharat Ocean Maritime Ltd (ORG001).

Investigative note: Field surveillance team also observed suspect Rajesh Sharma near JNPT Slipway conferring with Ananya Iyer. Requires investigator review prior to entity link commitment.`;

const SAMPLE_CSV = `record_id,timestamp,caller_id,caller_name,receiver_id,receiver_name,caller_phone,receiver_phone,duration_seconds,cell_tower
CDR-80001,2026-08-14 14:35:00,P001,Rajesh Sharma,P002,Ananya Iyer,+91-98200-01001,+91-98200-01002,340,TWR-MUM-4001
CDR-80002,2026-08-14 15:10:00,P002,Ananya Iyer,P007,Ravi Nair,+91-98200-01002,+91-98200-01007,180,TWR-MUM-4003
CDR-80003,2026-08-14 16:45:00,P001,Rajesh Sharma,P014,Hassan Qureshi,+91-98200-01001,+91-98200-01014,520,TWR-MUM-4002`;

const SAMPLE_JSON = `[
  {
    "record_id": "TX-90001",
    "timestamp": "2026-08-14 15:30:00",
    "sender_id": "P001",
    "sender_name": "Rajesh Sharma",
    "receiver_id": "P002",
    "receiver_name": "Ananya Iyer",
    "amount": 425000.00,
    "currency": "INR",
    "sender_account": "IN-HDFC-01001",
    "receiver_account": "IN-ICICI-01005",
    "narrative": "Rajesh Sharma transferred Rs 4,25,000.00 to Ananya Iyer via Bharat Ocean Maritime"
  },
  {
    "record_id": "TX-90002",
    "timestamp": "2026-08-14 17:15:00",
    "sender_id": "P002",
    "sender_name": "Ananya Iyer",
    "receiver_id": "P007",
    "receiver_name": "Ravi Nair",
    "amount": 185000.00,
    "currency": "INR",
    "sender_account": "IN-ICICI-01005",
    "receiver_account": "IN-SBI-01012",
    "narrative": "Ananya Iyer transferred Rs 1,85,000.00 to Ravi Nair for port clearance logistics"
  }
]`;

export const DataIngestion: React.FC = () => {
  const { setSelectedEdge, setSelectedEvidenceId } = useOutletContext<{
    setSelectedEdge?: (edge: any) => void;
    setSelectedEvidenceId?: (id: string) => void;
  }>();

  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [isDragging, setIsDragging] = useState(false);
  const [committing, setCommitting] = useState(false);
  const [commitSuccess, setCommitSuccess] = useState<string | null>(null);
  const [uploadError, setUploadError] = useState<string | null>(null);
  const [selectedTypeFilter, setSelectedTypeFilter] = useState<string>('ALL');

  const handleFileUpload = async (uploadFile: File) => {
    setLoading(true);
    setCommitSuccess(null);
    setUploadError(null);
    try {
      const res = await ingestionApi.uploadFile(uploadFile);
      setResult(res);
    } catch (e: any) {
      console.error(e);
      const detail = e?.response?.data?.detail || e?.message || 'Failed to process document';
      if (e?.response?.status === 403) {
        setUploadError(`Access Denied (403): ${detail}. Upload requires ADMIN or INVESTIGATOR privileges.`);
      } else {
        setUploadError(`Document Ingestion Error: ${detail}`);
      }
    } finally {
      setLoading(false);
    }
  };

  const handleDragOver = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    if (!isDragging) setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    // Only set false if leaving the current target container
    if (e.currentTarget.contains(e.relatedTarget as Node)) return;
    setIsDragging(false);
  };

  const handleDrop = (e: React.DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const droppedFile = e.dataTransfer.files[0];
      setFile(droppedFile);
      handleFileUpload(droppedFile);
    }
  };

  const handleLoadSampleTxt = () => {
    const blob = new Blob([SAMPLE_TXT], { type: 'text/plain' });
    const sample = new File([blob], 'SURVEILLANCE_INTERCEPT_AUG_2026.txt', { type: 'text/plain' });
    setFile(sample);
    handleFileUpload(sample);
  };

  const handleLoadSampleCsv = () => {
    const blob = new Blob([SAMPLE_CSV], { type: 'text/csv' });
    const sample = new File([blob], 'CDR_BATCH_INTERCEPT_AUG_2026.csv', { type: 'text/csv' });
    setFile(sample);
    handleFileUpload(sample);
  };

  const handleLoadSampleJson = () => {
    const blob = new Blob([SAMPLE_JSON], { type: 'application/json' });
    const sample = new File([blob], 'FINANCIAL_WIRES_AUG_2026.json', { type: 'application/json' });
    setFile(sample);
    handleFileUpload(sample);
  };

  const handleConfirmMatch = (entityIndex: number, candidateId: string, candidateName: string) => {
    if (!result) return;
    const updated = { ...result };
    const ent = updated.extracted_entities[entityIndex];
    ent.resolved_id = candidateId;
    ent.resolved_name = candidateName;
    ent.resolution_status = 'CONFIRMED MATCH';
    ent.requires_review = false;
    ent.review_warning = undefined;
    updated.possible_matches_count = Math.max(0, (updated.possible_matches_count || 1) - 1);
    updated.exact_matches_count = (updated.exact_matches_count || 0) + 1;
    setResult(updated);
  };

  const handleRejectMatch = (entityIndex: number) => {
    if (!result) return;
    const updated = { ...result };
    const ent = updated.extracted_entities[entityIndex];
    ent.resolved_id = null;
    ent.resolution_status = 'NEW ENTITY';
    ent.requires_review = false;
    ent.review_warning = undefined;
    updated.possible_matches_count = Math.max(0, (updated.possible_matches_count || 1) - 1);
    updated.new_entities_count = (updated.new_entities_count || 0) + 1;
    setResult(updated);
  };

  const handleCommitToGraph = async () => {
    if (!result) return;
    setCommitting(true);
    try {
      const res = await ingestionApi.commitData({
        filename: result.filename,
        entities: result.extracted_entities || [],
        relationships: result.extracted_relationships || []
      });
      setCommitSuccess(res.message);
    } catch (e) {
      console.error(e);
    } finally {
      setCommitting(false);
    }
  };

  const handleInspectRelationProvenance = (rel: any) => {
    if (setSelectedEdge) {
      setSelectedEdge({
        id: rel.source_id ? `${rel.source_id}_${rel.relationship}_${rel.target_id || ''}` : undefined,
        source: rel.source_id || rel.source_text,
        target: rel.target_id || rel.target_text,
        type: rel.relationship,
        source_file: rel.source_document || result?.filename,
        source_record_id: rel.source_document,
        confidence: rel.confidence
      });
    } else if (setSelectedEvidenceId) {
      setSelectedEvidenceId(rel.source_document);
    }
  };

  const filteredEntities = result?.extracted_entities?.filter((e: any) => {
    if (selectedTypeFilter === 'ALL') return true;
    return e.label === selectedTypeFilter;
  }) || [];

  const possibleMatches = result?.extracted_entities?.map((e: any, idx: number) => ({ ...e, originalIndex: idx }))
    .filter((e: any) => e.resolution_status === 'POSSIBLE ENTITY MATCH' || e.requires_review) || [];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <FileUp className="w-5 h-5 text-cyan-400" />
            <span>Multimodal Data Ingestion &amp; NLP Pipeline</span>
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Ingest CSV, JSON, TXT, and PDF records with spaCy NER across 9 categories, fuzzy entity resolution, and full evidence traceability.
          </p>
        </div>

        {/* Supported Format Pills */}
        <div className="flex items-center gap-1.5 font-mono text-[10px]">
          <span className="px-2 py-1 rounded bg-blue-500/10 border border-blue-500/30 text-blue-300 font-bold">CSV</span>
          <span className="px-2 py-1 rounded bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 font-bold">JSON</span>
          <span className="px-2 py-1 rounded bg-amber-500/10 border border-amber-500/30 text-amber-300 font-bold">TXT</span>
          <span className="px-2 py-1 rounded bg-rose-500/10 border border-rose-500/30 text-rose-300 font-bold">PDF</span>
        </div>
      </div>

      {/* Decision Support Compliance Notice */}
      <div className="p-3 rounded-xl border border-amber-500/30 bg-amber-950/20 text-xs text-amber-200 flex items-start gap-2.5">
        <AlertTriangle className="w-4 h-4 text-amber-400 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold">Decision-Support Disambiguation Protocol:</span>{' '}
          Low-confidence entity mentions (similarity between 65% and 92%) are strictly designated as{' '}
          <strong>"Possible Entity Match"</strong> and queued for investigator verification. Automated silent merging is disabled.
        </div>
      </div>

      {/* Upload Error Banner */}
      {uploadError && (
        <div className="p-3.5 rounded-xl border border-rose-500/40 bg-rose-950/30 text-xs text-rose-200 flex items-start justify-between gap-3 animate-fade-in">
          <div className="flex items-start gap-2.5">
            <AlertTriangle className="w-4 h-4 text-rose-400 shrink-0 mt-0.5" />
            <div>
              <span className="font-semibold">Ingestion Notice:</span> {uploadError}
            </div>
          </div>
          <button
            onClick={() => setUploadError(null)}
            className="text-rose-400 hover:text-rose-200 text-xs font-mono px-1.5 py-0.5 rounded hover:bg-rose-900/40"
          >
            ✕
          </button>
        </div>
      )}

      {/* Upload Box with Full Drag & Drop Support */}
      <div
        onDragOver={handleDragOver}
        onDragEnter={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`p-8 rounded-2xl border-2 border-dashed transition-all flex flex-col items-center justify-center text-center space-y-3 ${
          isDragging
            ? 'border-cyan-400 bg-cyan-950/40 scale-[1.01] shadow-2xl shadow-cyan-500/20 ring-2 ring-cyan-500/40'
            : 'border-slate-700 hover:border-cyan-500/50 bg-slate-900/40 backdrop-blur-md'
        }`}
      >
        <div className={`w-12 h-12 rounded-xl border flex items-center justify-center transition-colors ${
          isDragging ? 'bg-cyan-500/20 border-cyan-400 text-cyan-300 scale-110' : 'bg-cyan-500/10 border-cyan-500/20 text-cyan-400'
        }`}>
          <FileUp className={`w-6 h-6 ${isDragging ? 'animate-bounce' : ''}`} />
        </div>
        <div>
          <h3 className="text-sm font-semibold text-slate-200">
            {isDragging ? 'Drop Intelligence File to Ingest' : 'Upload Intelligence Document'}
          </h3>
          <p className="text-xs text-slate-400 mt-1">
            {isDragging
              ? 'Release mouse to process file through the live 8-stage NLP extraction pipeline'
              : 'Drag & drop your file here, or browse. Supports CSV, JSON, TXT, and PDF records.'}
          </p>
        </div>

        <div className="flex flex-wrap items-center justify-center gap-2.5 pt-2">
          <label className="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-semibold cursor-pointer shadow-lg shadow-cyan-600/20 transition-all flex items-center gap-1.5">
            <FileUp className="w-3.5 h-3.5" />
            <span>Choose File (CSV, JSON, TXT, PDF)</span>
            <input
              type="file"
              accept=".csv,.json,.txt,.pdf"
              onChange={(e) => {
                if (e.target.files?.[0]) {
                  setFile(e.target.files[0]);
                  handleFileUpload(e.target.files[0]);
                }
              }}
              className="hidden"
            />
          </label>

          <button
            onClick={handleLoadSampleTxt}
            disabled={loading}
            className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-medium transition-all flex items-center gap-1.5"
          >
            <Sparkles className="w-3.5 h-3.5 text-cyan-400" />
            <span>Load Sample TXT Report</span>
          </button>

          <button
            onClick={handleLoadSampleCsv}
            disabled={loading}
            className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-medium transition-all flex items-center gap-1.5"
          >
            <Table className="w-3.5 h-3.5 text-blue-400" />
            <span>Load Sample CSV Feed</span>
          </button>

          <button
            onClick={handleLoadSampleJson}
            disabled={loading}
            className="px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-xs font-medium transition-all flex items-center gap-1.5"
          >
            <Code className="w-3.5 h-3.5 text-emerald-400" />
            <span>Load Sample JSON Intercept</span>
          </button>
        </div>
      </div>

      {/* Commit Success Banner */}
      {commitSuccess && (
        <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-emerald-300 text-xs flex items-center gap-2 shadow-lg">
          <Check className="w-4 h-4 text-emerald-400 shrink-0" />
          <span className="font-medium">{commitSuccess}</span>
        </div>
      )}

      {/* 8-Step Pipeline Visualizer with real processing metrics */}
      {result?.steps && (
        <div className="p-5 rounded-2xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-4 shadow-xl">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="text-xs font-bold text-slate-200 font-mono uppercase tracking-wider flex items-center gap-2">
                <Layers className="w-4 h-4 text-cyan-400" />
                <span>8-Stage Multimodal Ingestion Pipeline</span>
              </h3>
              <div className="flex items-center gap-3 text-[11px] font-mono text-slate-400 mt-1">
                <span>File: <strong className="text-slate-200">{result.filename}</strong></span>
                <span>•</span>
                <span className="text-cyan-300 font-bold">{result.file_type || 'Dossier'}</span>
                <span>•</span>
                <span className="text-emerald-400">{result.exact_matches_count || 0} Exact Links</span>
                <span>•</span>
                <span className="text-amber-400">{result.possible_matches_count || 0} Require Review</span>
                <span>•</span>
                <span className="text-cyan-400">{result.new_entities_count || 0} New Entities</span>
              </div>
            </div>

            <button
              onClick={handleCommitToGraph}
              disabled={committing || !!commitSuccess}
              className="px-4 py-2 rounded-lg bg-gradient-to-r from-emerald-600 to-cyan-600 hover:from-emerald-500 hover:to-cyan-500 text-white font-medium text-xs flex items-center gap-2 shadow-lg shadow-emerald-600/20 disabled:opacity-50 transition-all font-mono"
            >
              <Database className="w-3.5 h-3.5" />
              <span>{committing ? 'Syncing into Graph...' : (commitSuccess ? 'Committed to Knowledge Graph' : 'Ingest & Sync into Knowledge Graph')}</span>
            </button>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-8 gap-2">
            {result.steps.map((st: any, idx: number) => (
              <div key={idx} className="p-2.5 rounded-lg bg-slate-950 border border-slate-800 flex flex-col justify-between space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-[10px] font-mono text-slate-400">Step {idx + 1}</span>
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
                </div>
                <div className="text-xs font-bold text-slate-200">{st.step.split('. ')[1]}</div>
                <div className="text-[9px] text-slate-400 font-mono line-clamp-3">{st.detail}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Investigator Review Queue: Possible Entity Matches */}
      {possibleMatches.length > 0 && (
        <div className="p-5 rounded-2xl border border-amber-500/40 bg-slate-900/80 backdrop-blur-md space-y-3 shadow-xl">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <AlertTriangle className="w-4 h-4 text-amber-400" />
              <h3 className="text-xs font-bold text-amber-300 font-mono uppercase tracking-wider">
                Investigator Review Queue — Possible Entity Matches ({possibleMatches.length})
              </h3>
            </div>
            <span className="text-[10px] font-mono text-slate-400">
              Manual review required to prevent silent false merges
            </span>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {possibleMatches.map((item: any) => {
              const bestCandidate = item.candidate_matches?.[0];
              return (
                <div
                  key={item.originalIndex}
                  className="p-3.5 rounded-xl border border-amber-500/30 bg-slate-950/80 flex flex-col justify-between space-y-2 shadow-md"
                >
                  <div className="space-y-1">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-slate-200 text-xs">"{item.text}"</span>
                      <span className={`text-[10px] font-mono px-2 py-0.5 rounded border ${ENTITY_TYPE_COLORS[item.label]?.bg || 'bg-slate-800'} ${ENTITY_TYPE_COLORS[item.label]?.text || 'text-slate-300'} ${ENTITY_TYPE_COLORS[item.label]?.border || 'border-slate-700'}`}>
                        {item.label}
                      </span>
                    </div>

                    <p className="text-[11px] text-amber-300/90 font-mono leading-relaxed">
                      {item.review_warning}
                    </p>

                    {bestCandidate && (
                      <div className="text-[10px] font-mono text-slate-400 bg-slate-900 p-2 rounded border border-slate-800">
                        <div>Staged Candidate: <strong className="text-cyan-300">{bestCandidate.name} ({bestCandidate.id})</strong></div>
                        <div>Similarity Score: <span className="text-amber-400">{Math.round(bestCandidate.similarity * 100)}%</span></div>
                      </div>
                    )}
                  </div>

                  <div className="flex items-center justify-end gap-2 pt-1 border-t border-slate-800/80">
                    <button
                      onClick={() => handleConfirmMatch(item.originalIndex, bestCandidate?.id || 'P001', bestCandidate?.name || item.text)}
                      className="px-3 py-1.5 rounded-lg bg-emerald-600/20 hover:bg-emerald-600/30 text-emerald-300 border border-emerald-500/30 text-xs font-medium flex items-center gap-1.5 transition-colors"
                    >
                      <UserCheck className="w-3.5 h-3.5 text-emerald-400" />
                      <span>Confirm Link to {bestCandidate?.id || 'Candidate'}</span>
                    </button>

                    <button
                      onClick={() => handleRejectMatch(item.originalIndex)}
                      className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 text-xs font-medium flex items-center gap-1.5 transition-colors"
                    >
                      <UserX className="w-3.5 h-3.5 text-slate-400" />
                      <span>Keep as New Entity</span>
                    </button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Results Two-Column Grid */}
      {result && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Extracted Entities Table */}
          <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-3 shadow-lg">
            <div className="flex items-center justify-between text-xs flex-wrap gap-2">
              <span className="font-bold text-slate-200 font-mono uppercase">
                Extracted Entities ({result.extracted_entities?.length || 0})
              </span>

              {/* Filter Pills */}
              <div className="flex items-center gap-1 flex-wrap">
                {['ALL', 'PERSON', 'LOCATION', 'PHONE', 'VEHICLE', 'ORGANIZATION', 'ACCOUNT', 'CASE', 'EVENT', 'DATE'].map(type => (
                  <button
                    key={type}
                    onClick={() => setSelectedTypeFilter(type)}
                    className={`px-2 py-0.5 rounded text-[9px] font-mono transition-colors border ${
                      selectedTypeFilter === type
                        ? 'bg-cyan-500/20 text-cyan-300 border-cyan-500/40 font-bold'
                        : 'bg-slate-950 text-slate-400 border-slate-800 hover:text-slate-200'
                    }`}
                  >
                    {type}
                  </button>
                ))}
              </div>
            </div>

            <div className="divide-y divide-slate-800 max-h-96 overflow-y-auto text-xs">
              {filteredEntities.map((ent: any, idx: number) => {
                const color = ENTITY_TYPE_COLORS[ent.label] || { bg: 'bg-slate-800', text: 'text-slate-300', border: 'border-slate-700' };
                return (
                  <div key={idx} className="py-2.5 flex items-center justify-between gap-3">
                    <div className="space-y-0.5">
                      <div className="font-medium text-slate-200 flex items-center gap-2">
                        <span>{ent.text}</span>
                        {ent.resolved_name && ent.resolved_name !== ent.text && (
                          <span className="text-[10px] font-mono text-cyan-400">({ent.resolved_name})</span>
                        )}
                      </div>
                      <div className="text-[10px] font-mono text-slate-400">
                        Span: [{ent.start_char}-{ent.end_char}] • {ent.resolved_id ? `Linked ID: ${ent.resolved_id}` : 'Unlinked Node'} • Conf: {Math.round(ent.confidence * 100)}%
                      </div>
                    </div>

                    <div className="flex items-center gap-1.5 flex-shrink-0">
                      <span className={`text-[10px] font-mono px-2 py-0.5 rounded border ${color.bg} ${color.text} ${color.border}`}>
                        {ent.label}
                      </span>
                      <span className={`text-[10px] font-mono px-2 py-0.5 rounded ${
                        ent.resolution_status === 'EXACT MATCH' || ent.resolution_status === 'CONFIRMED MATCH'
                          ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                          : (ent.resolution_status === 'POSSIBLE ENTITY MATCH'
                            ? 'bg-amber-500/10 text-amber-400 border border-amber-500/20'
                            : 'bg-slate-800 text-slate-400 border border-slate-700')
                      }`}>
                        {ent.resolution_status}
                      </span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Extracted Relationships */}
          <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-3 shadow-lg">
            <div className="flex items-center justify-between text-xs">
              <span className="font-bold text-slate-200 font-mono uppercase">
                Extracted Graph Relations ({result.extracted_relationships?.length || 0})
              </span>
              <span className="text-emerald-400 font-mono text-[10px]">Linguistic Syntax &amp; Verb Triggers</span>
            </div>

            <div className="space-y-2.5 max-h-96 overflow-y-auto text-xs">
              {result.extracted_relationships?.map((rel: any, idx: number) => (
                <div key={idx} className="p-3 rounded-lg bg-slate-950/60 border border-slate-800 space-y-2">
                  <div className="flex items-center justify-between flex-wrap gap-1">
                    <div className="flex items-center gap-1.5 font-mono text-[11px]">
                      <span className="text-cyan-400 font-semibold">{rel.source_text}</span>
                      <span className="text-slate-500">({rel.source_label})</span>
                    </div>

                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-blue-500/10 text-blue-300 border border-blue-500/20 font-bold">
                      {rel.relationship}
                    </span>

                    <div className="flex items-center gap-1.5 font-mono text-[11px]">
                      <span className="text-cyan-400 font-semibold">{rel.target_text}</span>
                      <span className="text-slate-500">({rel.target_label})</span>
                    </div>
                  </div>

                  <div className="text-[10px] text-slate-400 italic font-serif">
                    "{rel.sentence_snippet}"
                  </div>

                  <div className="flex items-center justify-between text-[9px] font-mono text-slate-500 pt-1 border-t border-slate-800/60">
                    <span>Confidence: {Math.round(rel.confidence * 100)}%</span>

                    <button
                      onClick={() => handleInspectRelationProvenance(rel)}
                      className="px-2 py-0.5 rounded bg-slate-900 hover:bg-slate-800 text-cyan-300 border border-slate-800 hover:border-cyan-500/40 text-[9px] font-mono flex items-center gap-1 transition-colors"
                      title="Inspect evidence provenance for this relationship"
                    >
                      <GitCommit className="w-2.5 h-2.5 text-cyan-400" />
                      <span>Inspect Provenance</span>
                      <ExternalLink className="w-2.5 h-2.5 text-slate-500" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
