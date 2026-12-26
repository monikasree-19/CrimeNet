import React, { useEffect, useState } from 'react';
import { ShieldCheck, Search, Filter, Clock, CheckCircle, AlertCircle, ShieldAlert, Lock, RefreshCw } from 'lucide-react';
import { auditApi } from '../services/api';

const QUICK_ACTIONS = [
  { label: 'All Actions', value: '' },
  { label: 'Login / Logout', value: 'Log' },
  { label: 'Case Opened', value: 'Case Opened' },
  { label: 'Person Viewed', value: 'Person Viewed' },
  { label: 'Graph Query', value: 'Graph Query' },
  { label: 'AI Query', value: 'AI Query' },
  { label: 'Report Generated', value: 'Report' },
  { label: 'Alert Status', value: 'Alert Status' },
  { label: 'Data Upload', value: 'Data Upload' },
  { label: 'Access Denied', value: 'Access Denied' },
];

export const AuditLogs: React.FC = () => {
  const [logs, setLogs] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [actionFilter, setActionFilter] = useState('');
  const [roleFilter, setRoleFilter] = useState('ALL');

  const fetchLogs = () => {
    setLoading(true);
    const params: any = { limit: 100 };
    if (actionFilter.trim()) params.action = actionFilter;
    if (roleFilter !== 'ALL') params.role = roleFilter;

    auditApi.listLogs(params)
      .then(res => setLogs(res))
      .catch(err => console.error(err))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    fetchLogs();
  }, [actionFilter, roleFilter]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <ShieldCheck className="w-5 h-5 text-emerald-400" />
            <span>System Security & Analytical Audit Logs</span>
            <span className="text-xs px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 font-mono border border-slate-700">
              {logs.length} Logged Events
            </span>
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Immutable tracking of operator access, graph queries, AI assistant prompts, reports, and RBAC authorization events.
          </p>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-2 text-xs">
          <button
            onClick={fetchLogs}
            className="p-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 border border-slate-700 transition-colors"
            title="Refresh logs"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? 'animate-spin' : ''}`} />
          </button>

          <input
            type="text"
            placeholder="Search action or resource..."
            value={actionFilter}
            onChange={(e) => setActionFilter(e.target.value)}
            className="px-3 py-1.5 rounded-lg bg-slate-900 border border-slate-700 text-slate-200 focus:outline-none focus:border-cyan-500 w-48 font-sans"
          />

          <select
            value={roleFilter}
            onChange={(e) => setRoleFilter(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg bg-slate-900 border border-slate-700 text-slate-200 focus:outline-none focus:border-cyan-500 font-sans"
          >
            <option value="ALL">All Roles</option>
            <option value="ADMIN">Admin</option>
            <option value="INVESTIGATOR">Investigator</option>
            <option value="ANALYST">Analyst</option>
            <option value="VIEWER">Viewer</option>
          </select>
        </div>
      </div>

      {/* Quick Action Filter Pills */}
      <div className="flex flex-wrap gap-1.5">
        {QUICK_ACTIONS.map((qa) => {
          const active = actionFilter === qa.value;
          return (
            <button
              key={qa.label}
              onClick={() => setActionFilter(qa.value)}
              className={`px-2.5 py-1 rounded-lg text-[11px] font-mono transition-all ${
                active
                  ? 'bg-cyan-500/20 text-cyan-300 border border-cyan-500/40 font-semibold shadow-sm'
                  : 'bg-slate-900/80 text-slate-400 hover:text-slate-200 border border-slate-800 hover:border-slate-700'
              }`}
            >
              {qa.label}
            </button>
          );
        })}
      </div>

      {/* Audit Table */}
      <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md overflow-x-auto shadow-xl">
        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800 text-slate-400 font-mono uppercase text-[10px]">
            <tr>
              <th className="py-3 px-3">Timestamp (UTC)</th>
              <th className="py-3 px-3">Operator</th>
              <th className="py-3 px-3">Role</th>
              <th className="py-3 px-3">Action</th>
              <th className="py-3 px-3">Resource Target</th>
              <th className="py-3 px-3">Status</th>
              <th className="py-3 px-3">Details</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 font-sans">
            {logs.map((log) => {
              const isSuccess = log.status === 'SUCCESS';
              const isDenied = log.status === 'DENIED';

              return (
                <tr key={log.id} className="hover:bg-slate-800/40 transition-colors">
                  <td className="py-2.5 px-3 font-mono text-slate-400 text-[11px] whitespace-nowrap">
                    {log.timestamp}
                  </td>
                  <td className="py-2.5 px-3 font-mono font-medium text-slate-200">
                    {log.username}
                  </td>
                  <td className="py-2.5 px-3">
                    <span className={`text-[10px] font-mono px-2 py-0.5 rounded border ${
                      log.role === 'ADMIN'
                        ? 'bg-purple-950/60 text-purple-300 border-purple-800/50'
                        : log.role === 'INVESTIGATOR'
                        ? 'bg-cyan-950/60 text-cyan-300 border-cyan-800/50'
                        : log.role === 'ANALYST'
                        ? 'bg-blue-950/60 text-blue-300 border-blue-800/50'
                        : 'bg-slate-800 text-slate-300 border-slate-700'
                    }`}>
                      {log.role}
                    </span>
                  </td>
                  <td className="py-2.5 px-3 font-medium text-slate-100">
                    <span className={isDenied ? 'text-rose-400 font-semibold' : ''}>
                      {log.action}
                    </span>
                  </td>
                  <td className="py-2.5 px-3 font-mono text-slate-300">
                    {log.resource || 'SYSTEM'}
                  </td>
                  <td className="py-2.5 px-3">
                    {isSuccess ? (
                      <span className="flex items-center gap-1 text-[10px] font-mono text-emerald-400">
                        <CheckCircle className="w-3 h-3 text-emerald-400" />
                        SUCCESS
                      </span>
                    ) : isDenied ? (
                      <span className="flex items-center gap-1 text-[10px] font-mono text-rose-400 font-semibold">
                        <Lock className="w-3 h-3 text-rose-400" />
                        DENIED
                      </span>
                    ) : (
                      <span className="flex items-center gap-1 text-[10px] font-mono text-amber-400">
                        <AlertCircle className="w-3 h-3 text-amber-400" />
                        {log.status}
                      </span>
                    )}
                  </td>
                  <td className="py-2.5 px-3 text-slate-400 text-[11px] max-w-xs truncate">
                    {log.details}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};
