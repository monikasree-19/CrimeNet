import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  AlertOctagon,
  ShieldAlert,
  Filter,
  CheckCircle2,
  Clock,
  Eye,
  Sparkles,
  Cpu,
  PhoneCall,
  DollarSign,
  Camera,
  Share2,
  ExternalLink,
  X,
  Search,
  RefreshCw,
  SlidersHorizontal,
  AlertTriangle,
  FileText,
  Check,
  Activity
} from 'lucide-react';
import { alertsApi, casesApi } from '../services/api';
import { AlertItem, AlertDetail, AnomalyDetectionResponse } from '../types';
import { getSeverityBadgeColor } from '../utils/colors';

const CANONICAL_CATEGORIES = [
  'ALL',
  'Unusual communication activity',
  'Rapid transaction sequence',
  'Repeated co-location',
  'Sudden activity increase',
  'Cross-community connection',
  'Unusual transaction volume'
];

export const Alerts: React.FC = () => {
  const navigate = useNavigate();

  // Alert State
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [casesList, setCasesList] = useState<any[]>([]);

  // Filter States
  const [searchQuery, setSearchQuery] = useState('');
  const [severityFilter, setSeverityFilter] = useState('ALL');
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [categoryFilter, setCategoryFilter] = useState('ALL');
  const [caseFilter, setCaseFilter] = useState('ALL');
  const [dateFrom, setDateFrom] = useState('');
  const [dateTo, setDateTo] = useState('');

  // Selected Alert for Detailed Intelligence & Evidence Modal
  const [selectedAlertId, setSelectedAlertId] = useState<string | null>(null);
  const [alertDetail, setAlertDetail] = useState<AlertDetail | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [updatingStatus, setUpdatingStatus] = useState(false);

  // Isolation Forest ML Scan State
  const [mlScanRunning, setMlScanRunning] = useState(false);
  const [mlScanResults, setMlScanResults] = useState<AnomalyDetectionResponse | null>(null);
  const [showMlModal, setShowMlModal] = useState(false);

  // Load Initial Data
  const fetchAlerts = () => {
    setLoading(true);
    const params: any = {};
    if (severityFilter !== 'ALL') params.severity = severityFilter;
    if (statusFilter !== 'ALL') params.status = statusFilter;
    if (categoryFilter !== 'ALL') params.category = categoryFilter;
    if (caseFilter !== 'ALL') params.case_id = caseFilter;
    if (searchQuery.trim()) params.search = searchQuery.trim();
    if (dateFrom) params.date_from = dateFrom;
    if (dateTo) params.date_to = dateTo;

    alertsApi.listAlerts(params)
      .then(res => setAlerts(res || []))
      .catch(err => console.error('Failed to load alerts:', err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchAlerts();
  }, [severityFilter, statusFilter, categoryFilter, caseFilter, dateFrom, dateTo]);

  // Load Cases for filter dropdown
  useEffect(() => {
    casesApi.listCases()
      .then(res => setCasesList(res || []))
      .catch(e => console.error('Error fetching cases:', e));
  }, []);

  // Handle Search Input submit / Enter key
  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    fetchAlerts();
  };

  // Open Alert Detail & Fetch Real Linked Evidence
  const handleOpenAlert = async (alertId: string) => {
    setSelectedAlertId(alertId);
    setDetailLoading(true);
    try {
      const data = await alertsApi.getAlert(alertId);
      setAlertDetail(data);
    } catch (err) {
      console.error('Failed to load alert details:', err);
    } finally {
      setDetailLoading(false);
    }
  };

  const handleCloseDetail = () => {
    setSelectedAlertId(null);
    setAlertDetail(null);
  };

  // Update Status
  const handleUpdateStatus = async (alertId: string, newStatus: 'NEW' | 'UNDER REVIEW' | 'RESOLVED') => {
    setUpdatingStatus(true);
    try {
      await alertsApi.updateStatus(alertId, newStatus);
      setAlerts(prev => prev.map(a => a.id === alertId ? { ...a, status: newStatus } : a));
      if (alertDetail && alertDetail.id === alertId) {
        setAlertDetail({ ...alertDetail, status: newStatus });
      }
    } catch (e) {
      console.error('Failed to update status:', e);
    } finally {
      setUpdatingStatus(false);
    }
  };

  // Run Isolation Forest ML Scan
  const handleRunMlScan = async () => {
    setMlScanRunning(true);
    try {
      const results = await alertsApi.runDetection();
      setMlScanResults(results);
      setShowMlModal(true);
      fetchAlerts();
    } catch (err) {
      console.error('ML Anomaly detection failed:', err);
    } finally {
      setMlScanRunning(false);
    }
  };

  // Reset Filters
  const handleResetFilters = () => {
    setSearchQuery('');
    setSeverityFilter('ALL');
    setStatusFilter('ALL');
    setCategoryFilter('ALL');
    setCaseFilter('ALL');
    setDateFrom('');
    setDateTo('');
    alertsApi.listAlerts({})
      .then(res => setAlerts(res || []))
      .catch(e => console.error(e));
  };

  // Calculate Metrics
  const highSeverityCount = alerts.filter(a => a.severity === 'HIGH').length;
  const newAlertsCount = alerts.filter(a => a.status === 'NEW').length;
  const underReviewCount = alerts.filter(a => a.status === 'UNDER REVIEW').length;
  const resolvedCount = alerts.filter(a => a.status === 'RESOLVED').length;

  return (
    <div className="space-y-6">
      {/* 1. Decision-Support Notice Banner */}
      <div className="p-3.5 rounded-xl border border-amber-500/30 bg-amber-950/20 backdrop-blur-md flex items-start gap-3 text-xs text-amber-200/90 shadow-sm">
        <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0 mt-0.5" />
        <div className="leading-relaxed">
          <span className="font-semibold uppercase tracking-wider text-amber-300">
            Investigative Decision Support — Potential Anomaly Indicators:
          </span>{' '}
          Flags generated by this platform reflect statistical outliers and algorithmic deviation models (multivariate Isolation Forest) over synthetic data.
          They are designated exclusively as <strong className="text-amber-200">"Potential Anomaly"</strong> indicators and must never be interpreted as determinations of guilt, criminal liability, or definitive conclusions.
        </div>
      </div>

      {/* 2. Page Header & Actions */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <h1 className="text-xl font-bold text-slate-100 flex items-center gap-2.5">
            <ShieldAlert className="w-6 h-6 text-cyan-400" />
            <span>Alerts & Behavioral Anomalies</span>
            <span className="text-xs px-2.5 py-0.5 rounded-full bg-slate-800 text-cyan-400 font-mono border border-slate-700">
              {alerts.length} Flagged Records
            </span>
          </h1>
          <p className="text-xs text-slate-400 mt-1">
            Multivariate anomaly detection across communication volumes, financial flows, co-locations, and structural bridge ties.
          </p>
        </div>

        {/* Action Controls */}
        <div className="flex items-center gap-2.5 flex-wrap">
          <button
            onClick={handleRunMlScan}
            disabled={mlScanRunning}
            className="flex items-center gap-2 px-3.5 py-2 rounded-lg bg-gradient-to-r from-cyan-600 to-blue-600 hover:from-cyan-500 hover:to-blue-500 text-white text-xs font-medium shadow-lg shadow-cyan-950/40 transition-all border border-cyan-400/30 disabled:opacity-50"
          >
            <Cpu className={`w-4 h-4 ${mlScanRunning ? 'animate-spin' : ''}`} />
            <span>{mlScanRunning ? 'Running Isolation Forest...' : 'Run ML Anomaly Scan'}</span>
          </button>

          <button
            onClick={handleResetFilters}
            className="flex items-center gap-1.5 px-3 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-mono border border-slate-700 transition-colors"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Reset Filters</span>
          </button>
        </div>
      </div>

      {/* 3. Metric KPI Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3.5">
        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md">
          <div className="text-[11px] font-mono text-slate-400 uppercase tracking-wider flex items-center justify-between">
            <span>High Severity</span>
            <AlertOctagon className="w-4 h-4 text-red-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-red-400 mt-1.5">{highSeverityCount}</div>
          <div className="text-[10px] text-slate-500 mt-1">Requiring priority review</div>
        </div>

        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md">
          <div className="text-[11px] font-mono text-slate-400 uppercase tracking-wider flex items-center justify-between">
            <span>New (Unreviewed)</span>
            <Clock className="w-4 h-4 text-amber-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-amber-400 mt-1.5">{newAlertsCount}</div>
          <div className="text-[10px] text-slate-500 mt-1">Awaiting investigator triage</div>
        </div>

        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md">
          <div className="text-[11px] font-mono text-slate-400 uppercase tracking-wider flex items-center justify-between">
            <span>Under Review</span>
            <Activity className="w-4 h-4 text-blue-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-blue-400 mt-1.5">{underReviewCount}</div>
          <div className="text-[10px] text-slate-500 mt-1">Active case correlation</div>
        </div>

        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md">
          <div className="text-[11px] font-mono text-slate-400 uppercase tracking-wider flex items-center justify-between">
            <span>Resolved</span>
            <CheckCircle2 className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="text-2xl font-bold font-mono text-emerald-400 mt-1.5">{resolvedCount}</div>
          <div className="text-[10px] text-slate-500 mt-1">Concluded or verified</div>
        </div>
      </div>

      {/* 4. Comprehensive Filter Bar */}
      <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-3 shadow-lg">
        <div className="flex items-center justify-between gap-2 border-b border-slate-800/80 pb-2.5">
          <div className="flex items-center gap-2 text-xs font-mono text-slate-300">
            <SlidersHorizontal className="w-3.5 h-3.5 text-cyan-400" />
            <span>Multi-Dimension Anomaly Filters</span>
          </div>
          <span className="text-[11px] font-mono text-slate-400">
            Showing {alerts.length} matching alerts
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-2.5">
          {/* Text Search */}
          <form onSubmit={handleSearchSubmit} className="relative">
            <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 top-2.5" />
            <input
              type="text"
              placeholder="Search Entity / ID..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="w-full pl-8 pr-2.5 py-1.5 rounded-lg bg-slate-950 border border-slate-700 text-xs text-slate-200 placeholder-slate-500 focus:outline-none focus:border-cyan-500 font-sans"
            />
          </form>

          {/* Severity Filter */}
          <select
            value={severityFilter}
            onChange={(e) => setSeverityFilter(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg bg-slate-950 border border-slate-700 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 font-sans"
          >
            <option value="ALL">All Severities</option>
            <option value="HIGH">High Severity</option>
            <option value="MEDIUM">Medium Severity</option>
            <option value="LOW">Low Severity</option>
          </select>

          {/* Anomaly Category */}
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg bg-slate-950 border border-slate-700 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 font-sans"
          >
            <option value="ALL">All 6 Categories</option>
            {CANONICAL_CATEGORIES.filter(c => c !== 'ALL').map(cat => (
              <option key={cat} value={cat}>{cat}</option>
            ))}
          </select>

          {/* Status Filter */}
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg bg-slate-950 border border-slate-700 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 font-sans"
          >
            <option value="ALL">All Statuses</option>
            <option value="NEW">New</option>
            <option value="UNDER REVIEW">Under Review</option>
            <option value="RESOLVED">Resolved</option>
          </select>

          {/* Case Association Filter */}
          <select
            value={caseFilter}
            onChange={(e) => setCaseFilter(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg bg-slate-950 border border-slate-700 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 font-sans"
          >
            <option value="ALL">All Associated Cases</option>
            {casesList.map(c => (
              <option key={c.id} value={c.id}>{c.id} - {c.title.substring(0, 24)}...</option>
            ))}
          </select>

          {/* Date Filter From */}
          <div className="flex items-center gap-1">
            <input
              type="date"
              value={dateFrom}
              onChange={(e) => setDateFrom(e.target.value)}
              className="w-full px-2 py-1.5 rounded-lg bg-slate-950 border border-slate-700 text-xs text-slate-300 focus:outline-none focus:border-cyan-500 font-mono"
            />
          </div>
        </div>
      </div>

      {/* 5. Alerts Table */}
      <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md overflow-x-auto shadow-xl">
        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800 text-slate-400 font-mono uppercase text-[10px]">
            <tr>
              <th className="py-3 px-3">Alert ID</th>
              <th className="py-3 px-3">Classification</th>
              <th className="py-3 px-3">Target Entity</th>
              <th className="py-3 px-3">Anomaly Category</th>
              <th className="py-3 px-3">Confidence</th>
              <th className="py-3 px-3">Related Case</th>
              <th className="py-3 px-3">Status</th>
              <th className="py-3 px-3 text-right">Investigation</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 font-sans">
            {loading ? (
              <tr>
                <td colSpan={8} className="py-12 text-center text-slate-400 font-mono">
                  Loading algorithmic anomaly records...
                </td>
              </tr>
            ) : alerts.length === 0 ? (
              <tr>
                <td colSpan={8} className="py-12 text-center text-slate-400 font-mono">
                  No anomaly indicators matched the active filter criteria.
                </td>
              </tr>
            ) : (
              alerts.map((alt) => (
                <tr
                  key={alt.id}
                  className="hover:bg-slate-800/40 transition-colors group cursor-pointer"
                  onClick={() => handleOpenAlert(alt.id)}
                >
                  <td className="py-3.5 px-3 font-mono font-bold text-cyan-400 flex items-center gap-1.5">
                    <span>{alt.id}</span>
                  </td>

                  {/* Classification & Severity */}
                  <td className="py-3.5 px-3">
                    <div className="flex flex-col gap-1">
                      <span className={`text-[10px] font-mono px-2 py-0.5 rounded border inline-block w-max ${getSeverityBadgeColor(alt.severity)}`}>
                        {alt.severity}
                      </span>
                      <span className="text-[9px] font-mono text-slate-400 tracking-tight">
                        Potential Anomaly
                      </span>
                    </div>
                  </td>

                  {/* Target Entity */}
                  <td className="py-3.5 px-3">
                    <div
                      onClick={(e) => {
                        e.stopPropagation();
                        if (alt.entity_id.startsWith('P')) navigate(`/person/${alt.entity_id}`);
                      }}
                      className="hover:text-cyan-400 transition-colors"
                    >
                      <div className="font-medium text-slate-200">{alt.entity_name}</div>
                      <div className="text-[10px] font-mono text-slate-500">
                        {alt.entity_id} · {alt.entity_type}
                      </div>
                    </div>
                  </td>

                  {/* Category & Explanation */}
                  <td className="py-3.5 px-3 max-w-sm">
                    <div className="text-[11px] font-medium text-slate-200">
                      {alt.canonical_category || alt.alert_type}
                    </div>
                    <div className="text-[10px] text-slate-400 truncate mt-0.5 leading-snug" title={alt.explanation}>
                      {alt.explanation}
                    </div>
                  </td>

                  {/* Confidence */}
                  <td className="py-3.5 px-3 font-mono">
                    <div className="flex items-center gap-1.5">
                      <div className="w-12 h-1.5 rounded-full bg-slate-800 overflow-hidden">
                        <div
                          className="h-full bg-cyan-400 rounded-full"
                          style={{ width: `${Math.round(alt.confidence * 100)}%` }}
                        />
                      </div>
                      <span className="text-xs text-cyan-300 font-semibold">
                        {Math.round(alt.confidence * 100)}%
                      </span>
                    </div>
                  </td>

                  {/* Case */}
                  <td className="py-3.5 px-3 font-mono text-[11px]">
                    {alt.case_id ? (
                      <span
                        onClick={(e) => {
                          e.stopPropagation();
                          navigate(`/cases/${alt.case_id}`);
                        }}
                        className="text-slate-300 hover:text-cyan-400 cursor-pointer underline decoration-slate-700"
                      >
                        {alt.case_id}
                      </span>
                    ) : (
                      <span className="text-slate-600">—</span>
                    )}
                  </td>

                  {/* Status */}
                  <td className="py-3.5 px-3" onClick={(e) => e.stopPropagation()}>
                    <span className={`text-[10px] font-mono px-2 py-0.5 rounded ${
                      alt.status === 'RESOLVED'
                        ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                        : (alt.status === 'UNDER REVIEW'
                          ? 'bg-blue-500/10 text-blue-400 border border-blue-500/20'
                          : 'bg-amber-500/10 text-amber-400 border border-amber-500/20')
                    }`}>
                      {alt.status}
                    </span>
                  </td>

                  {/* Actions */}
                  <td className="py-3.5 px-3 text-right" onClick={(e) => e.stopPropagation()}>
                    <button
                      onClick={() => handleOpenAlert(alt.id)}
                      className="px-2.5 py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 text-[10px] font-mono transition-colors inline-flex items-center gap-1"
                    >
                      <Eye className="w-3 h-3 text-cyan-400" />
                      <span>Examine Evidence</span>
                    </button>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>

      {/* 6. Alert Detail & Linked Evidence Drawer / Modal */}
      {selectedAlertId && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md animate-in fade-in duration-200">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-4xl max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
            {/* Modal Header */}
            <div className="p-4 sm:p-5 border-b border-slate-800 flex items-center justify-between bg-slate-900/90">
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-lg bg-cyan-500/10 border border-cyan-500/20">
                  <ShieldAlert className="w-5 h-5 text-cyan-400" />
                </div>
                <div>
                  <div className="flex items-center gap-2">
                    <h2 className="text-base font-bold text-slate-100 font-mono">
                      {alertDetail ? alertDetail.id : selectedAlertId}
                    </h2>
                    {alertDetail && (
                      <span className={`text-[10px] font-mono px-2 py-0.5 rounded border ${getSeverityBadgeColor(alertDetail.severity)}`}>
                        {alertDetail.severity}
                      </span>
                    )}
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-amber-500/10 text-amber-400 border border-amber-500/20">
                      Potential Anomaly
                    </span>
                  </div>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Algorithmic Evidence Dossier & Real Verification Logs
                  </p>
                </div>
              </div>

              <button
                onClick={handleCloseDetail}
                className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-slate-100 transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Modal Body */}
            <div className="p-5 overflow-y-auto space-y-6 text-xs text-slate-300">
              {detailLoading || !alertDetail ? (
                <div className="py-16 text-center font-mono text-slate-400">
                  <RefreshCw className="w-6 h-6 animate-spin mx-auto mb-2 text-cyan-400" />
                  Correlating entity graph records and linked evidence logs...
                </div>
              ) : (
                <>
                  {/* Decision Support Compliance Box */}
                  <div className="p-3 rounded-lg border border-cyan-500/30 bg-cyan-950/20 flex items-center justify-between gap-3 flex-wrap">
                    <div className="flex items-center gap-2 text-cyan-200">
                      <Sparkles className="w-4 h-4 text-cyan-400 shrink-0" />
                      <span>
                        <strong>Algorithmic Classifier:</strong> {alertDetail.model_name || 'scikit-learn Isolation Forest'} · Evaluated with {Math.round(alertDetail.confidence * 100)}% Model Confidence
                      </span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-[11px] font-mono text-slate-400">Status:</span>
                      <div className="flex items-center gap-1">
                        {(['NEW', 'UNDER REVIEW', 'RESOLVED'] as const).map(st => (
                          <button
                            key={st}
                            disabled={updatingStatus}
                            onClick={() => handleUpdateStatus(alertDetail.id, st)}
                            className={`px-2 py-1 rounded text-[10px] font-mono transition-colors border ${
                              alertDetail.status === st
                                ? (st === 'RESOLVED' ? 'bg-emerald-500/20 text-emerald-300 border-emerald-500/40' :
                                   st === 'UNDER REVIEW' ? 'bg-blue-500/20 text-blue-300 border-blue-500/40' :
                                   'bg-amber-500/20 text-amber-300 border-amber-500/40')
                                : 'bg-slate-800 text-slate-400 border-slate-700 hover:bg-slate-700 hover:text-slate-200'
                            }`}
                          >
                            {st}
                          </button>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Entity Information Overview */}
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div className="p-4 rounded-xl border border-slate-800 bg-slate-950/60 space-y-2">
                      <div className="text-[10px] font-mono uppercase tracking-wider text-slate-500">
                        Target Entity Record
                      </div>
                      <div className="flex items-center justify-between">
                        <div>
                          <div className="text-sm font-bold text-slate-100">{alertDetail.entity_name}</div>
                          <div className="font-mono text-slate-400">{alertDetail.entity_id} ({alertDetail.entity_type})</div>
                        </div>
                        {alertDetail.entity_id.startsWith('P') && (
                          <button
                            onClick={() => navigate(`/person/${alertDetail.entity_id}`)}
                            className="px-2.5 py-1.5 rounded-lg bg-cyan-600/20 hover:bg-cyan-600/30 text-cyan-300 border border-cyan-500/30 text-xs font-medium flex items-center gap-1 transition-colors"
                          >
                            <span>Person Profile</span>
                            <ExternalLink className="w-3 h-3" />
                          </button>
                        )}
                      </div>
                    </div>

                    <div className="p-4 rounded-xl border border-slate-800 bg-slate-950/60 space-y-2">
                      <div className="text-[10px] font-mono uppercase tracking-wider text-slate-500">
                        Anomaly Classification & Case Link
                      </div>
                      <div className="text-sm font-semibold text-slate-200">
                        {alertDetail.canonical_category}
                      </div>
                      <div className="flex items-center gap-2 font-mono text-slate-400">
                        <span>Case: {alertDetail.case_id || 'Cross-Case Network Scan'}</span>
                        {alertDetail.case_id && (
                          <button
                            onClick={() => navigate(`/cases/${alertDetail.case_id}`)}
                            className="text-cyan-400 hover:underline inline-flex items-center gap-0.5"
                          >
                            <ExternalLink className="w-2.5 h-2.5" />
                          </button>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* Algorithmic Narrative / Explanation */}
                  <div className="p-4 rounded-xl border border-slate-800 bg-slate-950/60 space-y-1.5">
                    <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
                      <FileText className="w-3.5 h-3.5 text-cyan-400" />
                      <span>Investigative Explanation & Algorithmic Rationale</span>
                    </div>
                    <p className="text-xs text-slate-200 leading-relaxed font-sans">
                      {alertDetail.explanation}
                    </p>
                  </div>

                  {/* Related Graph Entities */}
                  {alertDetail.related_entities && alertDetail.related_entities.length > 0 && (
                    <div className="space-y-2">
                      <div className="text-[10px] font-mono uppercase tracking-wider text-slate-400 flex items-center gap-1.5">
                        <Share2 className="w-3.5 h-3.5 text-cyan-400" />
                        <span>Connected Graph Entities ({alertDetail.related_entities.length})</span>
                      </div>
                      <div className="flex flex-wrap gap-1.5">
                        {alertDetail.related_entities.map((node: any, idx: number) => {
                          const nodeId = typeof node === 'string' ? node : node.id;
                          const nodeLabel = typeof node === 'string' ? node : `${node.name || node.id} (${node.type})`;
                          return (
                            <span
                              key={idx}
                              onClick={() => {
                                if (nodeId.startsWith('P') && nodeId.length <= 4) navigate(`/person/${nodeId}`);
                                else if (nodeId.startsWith('CASE-')) navigate(`/cases/${nodeId}`);
                                else navigate('/graph');
                              }}
                              className="px-2 py-1 rounded bg-slate-800/80 hover:bg-slate-700 text-slate-300 font-mono text-[10px] border border-slate-700/80 cursor-pointer transition-colors"
                            >
                              {nodeLabel}
                            </span>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {/* Real Linked Evidence Logs */}
                  <div className="space-y-3">
                    <div className="flex items-center justify-between">
                      <div className="text-[11px] font-mono uppercase tracking-wider text-slate-300 flex items-center gap-2">
                        <FileText className="w-4 h-4 text-emerald-400" />
                        <span>Verifiable Linked Evidence Records ({alertDetail.linked_evidence?.length || 0})</span>
                      </div>
                      <span className="text-[10px] font-mono text-slate-500">
                        Direct Database Provenance & Timestamps
                      </span>
                    </div>

                    {(!alertDetail.linked_evidence || alertDetail.linked_evidence.length === 0) ? (
                      <div className="p-4 rounded-xl border border-dashed border-slate-800 text-center text-slate-500 font-mono text-xs">
                        No direct transaction or surveillance event logs matched this exact entity identifier.
                      </div>
                    ) : (
                      <div className="space-y-2.5">
                        {alertDetail.linked_evidence.map((ev, idx) => (
                          <div
                            key={idx}
                            className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/80 hover:border-slate-700 transition-colors space-y-2"
                          >
                            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-1.5 border-b border-slate-800/70 pb-2">
                              <div className="flex items-center gap-2">
                                {ev.evidence_type.includes('CDR') || ev.evidence_type.includes('Call') ? (
                                  <PhoneCall className="w-4 h-4 text-blue-400" />
                                ) : ev.evidence_type.includes('SWIFT') || ev.evidence_type.includes('Transfer') ? (
                                  <DollarSign className="w-4 h-4 text-emerald-400" />
                                ) : ev.evidence_type.includes('ANPR') || ev.evidence_type.includes('Camera') ? (
                                  <Camera className="w-4 h-4 text-amber-400" />
                                ) : (
                                  <FileText className="w-4 h-4 text-purple-400" />
                                )}
                                <span className="font-semibold text-slate-200">{ev.evidence_type}</span>
                                <span className="font-mono text-cyan-400 font-bold">[{ev.evidence_id}]</span>
                              </div>

                              <div className="flex items-center gap-2 text-[10px] font-mono text-slate-400">
                                <span>{ev.timestamp}</span>
                                <span className="text-slate-600">•</span>
                                <span className="text-slate-500">File: {ev.source_file}</span>
                              </div>
                            </div>

                            <div className="text-xs text-slate-300 font-sans">
                              {ev.summary}
                            </div>

                            {/* Key Evidence Metadata Attributes */}
                            {ev.details && Object.keys(ev.details).length > 0 && (
                              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-1 font-mono text-[10px]">
                                {Object.entries(ev.details).map(([key, value]) => (
                                  <div key={key} className="bg-slate-900/80 p-1.5 rounded border border-slate-800/80">
                                    <div className="text-slate-500 uppercase">{key}</div>
                                    <div className="text-slate-200 truncate font-semibold">{String(value)}</div>
                                  </div>
                                ))}
                              </div>
                            )}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </>
              )}
            </div>

            {/* Modal Footer */}
            <div className="p-4 border-t border-slate-800 bg-slate-900/90 flex items-center justify-between">
              <button
                onClick={() => {
                  if (alertDetail?.entity_id) {
                    navigate(`/graph?highlight=${alertDetail.entity_id}`);
                  } else {
                    navigate('/graph');
                  }
                }}
                className="px-3.5 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-mono border border-slate-700 flex items-center gap-1.5 transition-colors"
              >
                <Share2 className="w-3.5 h-3.5 text-cyan-400" />
                <span>Locate in Knowledge Graph</span>
              </button>

              <button
                onClick={handleCloseDetail}
                className="px-4 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}

      {/* 7. Isolation Forest ML Scan Results Modal */}
      {showMlModal && mlScanResults && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-950/80 backdrop-blur-md animate-in fade-in duration-200">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl w-full max-w-3xl max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
            {/* Modal Header */}
            <div className="p-5 border-b border-slate-800 flex items-center justify-between bg-slate-900/90">
              <div className="flex items-center gap-3">
                <div className="p-2 rounded-lg bg-gradient-to-br from-cyan-500/20 to-blue-500/20 border border-cyan-500/30">
                  <Cpu className="w-5 h-5 text-cyan-400" />
                </div>
                <div>
                  <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
                    <span>Isolation Forest Anomaly Scan Results</span>
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-cyan-500/10 text-cyan-300 border border-cyan-500/20">
                      scikit-learn
                    </span>
                  </h2>
                  <p className="text-xs text-slate-400 mt-0.5">
                    Evaluated {mlScanResults.total_entities_evaluated} entities across {mlScanResults.features_evaluated.length} behavioral dimensions
                  </p>
                </div>
              </div>

              <button
                onClick={() => setShowMlModal(false)}
                className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-slate-100 transition-colors"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Modal Body */}
            <div className="p-5 overflow-y-auto space-y-4 text-xs text-slate-300">
              {/* Evaluated Features Pills */}
              <div className="p-3 rounded-xl border border-slate-800 bg-slate-950/60 space-y-2">
                <div className="text-[10px] font-mono uppercase tracking-wider text-slate-500">
                  Multivariate Feature Space Analyzed (7 dimensions)
                </div>
                <div className="flex flex-wrap gap-1.5">
                  {mlScanResults.features_evaluated.map((f, i) => (
                    <span key={i} className="px-2 py-1 rounded bg-slate-800/80 text-cyan-300 font-mono text-[10px] border border-slate-700">
                      {f}
                    </span>
                  ))}
                </div>
              </div>

              {/* Notice */}
              <div className="p-3 rounded-lg border border-amber-500/30 bg-amber-950/20 text-amber-200 text-xs">
                {mlScanResults.decision_support_notice}
              </div>

              {/* Detected Entities List */}
              <div className="space-y-2.5">
                <div className="text-[11px] font-mono uppercase tracking-wider text-slate-300">
                  Potential Anomalies Detected ({mlScanResults.potential_anomalies_detected})
                </div>

                <div className="space-y-2">
                  {mlScanResults.anomalies.map((anom, idx) => (
                    <div
                      key={idx}
                      className="p-3.5 rounded-xl border border-slate-800 bg-slate-950/60 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                    >
                      <div className="space-y-1">
                        <div className="flex items-center gap-2">
                          <span className="font-mono font-bold text-cyan-400">{anom.entity_id}</span>
                          <span className="font-semibold text-slate-100">{anom.entity_name}</span>
                          <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-amber-300 border border-slate-700">
                            {anom.anomaly_category}
                          </span>
                        </div>
                        <p className="text-[11px] text-slate-400">{anom.explanation}</p>
                      </div>

                      <div className="flex items-center gap-3 shrink-0">
                        <div className="text-right font-mono">
                          <div className="text-[10px] text-slate-500">Anomaly Score</div>
                          <div className="text-xs font-bold text-red-400">{anom.anomaly_score.toFixed(4)}</div>
                        </div>

                        <button
                          onClick={() => {
                            setShowMlModal(false);
                            navigate(`/person/${anom.entity_id}`);
                          }}
                          className="px-2.5 py-1.5 rounded-lg bg-cyan-600/20 hover:bg-cyan-600/30 text-cyan-300 border border-cyan-500/30 text-xs font-medium transition-colors"
                        >
                          View Profile
                        </button>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Modal Footer */}
            <div className="p-4 border-t border-slate-800 bg-slate-900/90 flex justify-end">
              <button
                onClick={() => setShowMlModal(false)}
                className="px-4 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 text-xs font-medium transition-colors"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
