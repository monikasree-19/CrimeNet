import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { FolderKanban, Shield, AlertTriangle, Users, Clock, Search, ArrowRight, Star } from 'lucide-react';
import { casesApi } from '../services/api';
import { CaseSummary } from '../types';

export const Cases: React.FC = () => {
  const navigate = useNavigate();
  const [cases, setCases] = useState<CaseSummary[]>([]);
  const [filteredCases, setFilteredCases] = useState<CaseSummary[]>([]);
  const [statusFilter, setStatusFilter] = useState('ALL');
  const [searchQuery, setSearchQuery] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    casesApi.listCases()
      .then(data => {
        setCases(data);
        setFilteredCases(data);
      })
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    let res = cases;
    if (statusFilter !== 'ALL') {
      res = res.filter(c => c.status === statusFilter);
    }
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      res = res.filter(c => c.id.toLowerCase().includes(q) || c.title.toLowerCase().includes(q) || c.lead_investigator.toLowerCase().includes(q));
    }
    setFilteredCases(res);
  }, [statusFilter, searchQuery, cases]);

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <FolderKanban className="w-5 h-5 text-rose-400" />
            <span>Active Case Dockets & Inquiries</span>
            <span className="text-xs px-2 py-0.5 rounded-full bg-slate-800 text-slate-300 font-mono border border-slate-700">
              {cases.length} Total Cases
            </span>
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Operational investigative files cross-referencing multi-node synthetic intelligence dossiers.
          </p>
        </div>

        {/* Filters */}
        <div className="flex flex-wrap items-center gap-2">
          <div className="relative">
            <Search className="w-3.5 h-3.5 absolute left-2.5 top-2.5 text-slate-400" />
            <input
              type="text"
              placeholder="Filter by title or lead..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-8 pr-3 py-1.5 rounded-lg bg-slate-900 border border-slate-700 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 w-48 font-sans"
            />
          </div>

          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-2.5 py-1.5 rounded-lg bg-slate-900 border border-slate-700 text-xs text-slate-200 focus:outline-none focus:border-cyan-500 font-sans"
          >
            <option value="ALL">All Case Statuses</option>
            <option value="OPEN">Open (Active)</option>
            <option value="UNDER INVESTIGATION">Under Review</option>
            <option value="CLOSED">Closed</option>
          </select>
        </div>
      </div>

      {/* Flagship Demo Case Callout */}
      <div
        onClick={() => navigate('/cases/CASE-2026-001')}
        className="p-5 rounded-2xl border border-rose-500/30 bg-gradient-to-r from-rose-950/40 via-slate-900/80 to-slate-900/80 backdrop-blur-xl shadow-xl hover:border-rose-500/60 cursor-pointer transition-all flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 group"
      >
        <div className="space-y-1.5">
          <div className="flex items-center gap-2">
            <span className="flex items-center gap-1 text-[11px] font-mono font-bold px-2 py-0.5 rounded bg-rose-500/20 text-rose-300 border border-rose-500/40">
              <Star className="w-3 h-3 fill-rose-400 text-rose-400" />
              PRIMARY DEMONSTRATION CASE
            </span>
            <span className="text-xs font-mono text-slate-400">CASE-2026-001</span>
          </div>
          <h2 className="text-base font-bold text-slate-100 group-hover:text-rose-300 transition-colors">
            Operation Harbor Echo (Maritime Freight Contraband Tracking)
          </h2>
          <p className="text-xs text-slate-300 max-w-2xl">
            Multi-modal investigation integrating 12 persons, 4 registered transport vehicles, 5 surveilled facilities, and cross-community bridge topologies.
          </p>
        </div>

        <button className="flex items-center gap-2 px-4 py-2 rounded-lg bg-rose-600 hover:bg-rose-500 text-white text-xs font-semibold shadow-lg shadow-rose-600/20 transition-all flex-shrink-0">
          <span>Open Flagship Docket</span>
          <ArrowRight className="w-4 h-4" />
        </button>
      </div>

      {/* Cases Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredCases.map((c) => {
          const isOpen = c.status === 'OPEN';
          const isHigh = c.priority === 'HIGH';

          return (
            <div
              key={c.id}
              onClick={() => navigate(`/cases/${c.id}`)}
              className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md shadow-lg hover:border-cyan-500/40 hover:bg-slate-850 cursor-pointer transition-all flex flex-col justify-between space-y-3 group"
            >
              <div>
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-xs font-semibold text-cyan-400">{c.id}</span>
                  <div className="flex items-center gap-1.5">
                    {isHigh && (
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-rose-500/10 text-rose-400 border border-rose-500/20">
                        HIGH PRIORITY
                      </span>
                    )}
                    <span className={`text-[10px] font-mono px-2 py-0.5 rounded ${
                      isOpen
                        ? 'bg-emerald-500/10 text-emerald-400 border border-emerald-500/20'
                        : 'bg-slate-800 text-slate-400 border border-slate-700'
                    }`}>
                      {c.status}
                    </span>
                  </div>
                </div>

                <h3 className="text-xs font-bold text-slate-200 mt-2 line-clamp-1 group-hover:text-cyan-300 transition-colors">
                  {c.title}
                </h3>
                <div className="text-[11px] text-slate-400 mt-1">Lead: {c.lead_investigator}</div>
              </div>

              <div className="flex items-center justify-between pt-2 border-t border-slate-800/80 text-[11px] text-slate-400 font-mono">
                <span className="flex items-center gap-1">
                  <Users className="w-3.5 h-3.5 text-blue-400" />
                  {c.entities_count} Entities
                </span>
                <span className="flex items-center gap-1">
                  <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />
                  {c.alerts_count} Alerts
                </span>
                <span className="text-slate-500">{c.created_date}</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
