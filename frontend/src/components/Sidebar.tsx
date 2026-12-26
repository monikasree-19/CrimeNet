import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  UserCheck,
  FolderKanban,
  AlertOctagon,
  Network,
  FileUp,
  Bot,
  FileText,
  ShieldCheck,
  Radar,
  Clock
} from 'lucide-react';

const NAV_ITEMS = [
  { name: 'Dashboard', path: '/', icon: LayoutDashboard },
  { name: 'Person Investigation', path: '/person/P014', icon: UserCheck },
  { name: 'Case Management', path: '/cases', icon: FolderKanban },
  { name: 'Alerts & Anomalies', path: '/alerts', icon: AlertOctagon },
  { name: 'Network Analytics', path: '/analytics', icon: Network },
  { name: 'Data Ingestion & NLP', path: '/ingestion', icon: FileUp },
  { name: 'AI Investigation Assistant', path: '/assistant', icon: Bot },
  { name: 'Timeline Explorer', path: '/timeline', icon: Clock },
  { name: 'Analytical Reports', path: '/reports', icon: FileText },
  { name: 'Audit Logs', path: '/audit', icon: ShieldCheck },
];

export const Sidebar: React.FC = () => {
  return (
    <aside className="w-64 flex-shrink-0 border-r border-slate-800 bg-[#080c18] flex flex-col h-screen sticky top-0">
      {/* Brand Header */}
      <div className="h-16 flex items-center gap-3 px-5 border-b border-slate-800/80 bg-slate-950/40">
        <div className="w-9 h-9 rounded-lg bg-gradient-to-tr from-cyan-600 to-blue-600 flex items-center justify-center shadow-lg shadow-cyan-500/20 ring-1 ring-white/20">
          <Radar className="w-5 h-5 text-white" />
        </div>
        <div>
          <div className="text-sm font-bold tracking-tight text-white flex items-center gap-1.5">
            <span>CNA PLATFORM</span>
            <span className="text-[9px] px-1.5 py-0.2 rounded bg-cyan-950 text-cyan-400 font-mono border border-cyan-800/50">v1.0</span>
          </div>
          <div className="text-[10px] text-slate-400 font-medium tracking-wide">Network Intelligence</div>
        </div>
      </div>

      {/* Navigation Links */}
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        <div className="px-3 pb-2 text-[10px] font-mono text-slate-400 uppercase tracking-wider">
          Analytical Modules
        </div>
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              end={item.path === '/'}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-lg text-xs font-medium transition-all ${
                  isActive
                    ? 'bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 shadow-sm font-semibold'
                    : 'text-slate-400 hover:text-slate-200 hover:bg-slate-850 hover:bg-slate-800/60'
                }`
              }
            >
              <Icon className="w-4 h-4 flex-shrink-0" />
              <span className="truncate">{item.name}</span>
            </NavLink>
          );
        })}
      </nav>

      {/* Footer system status */}
      <div className="p-3 border-t border-slate-800/80 bg-slate-950/40">
        <div className="p-2.5 rounded-lg border border-slate-800 bg-slate-900/60 text-[11px] space-y-1.5">
          <div className="flex items-center justify-between text-slate-400">
            <span className="font-mono text-[10px]">GRAPH ENGINE</span>
            <span className="flex items-center gap-1 text-emerald-400 font-medium">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-ping"></span>
              ACTIVE
            </span>
          </div>
          <div className="flex items-center justify-between text-slate-400">
            <span className="font-mono text-[10px]">GROUNDED RAG</span>
            <span className="text-cyan-400 font-mono text-[10px]">SYNTHETIC READY</span>
          </div>
        </div>
      </div>
    </aside>
  );
};
