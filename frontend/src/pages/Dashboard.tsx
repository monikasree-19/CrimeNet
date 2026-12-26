import React, { useEffect, useState } from 'react';
import { useOutletContext } from 'react-router-dom';
import {
  FolderKanban,
  Users,
  Share2,
  Network,
  AlertTriangle,
  Flame,
  Activity,
  TrendingUp,
  PieChart as PieIcon,
  BarChart3
} from 'lucide-react';
import {
  AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer,
  PieChart, Pie, Cell, BarChart, Bar, CartesianGrid
} from 'recharts';
import { dashboardApi, networkApi } from '../services/api';
import { DashboardData, GraphData, GraphNode } from '../types';
import { CytoscapeGraph } from '../graph/CytoscapeGraph';

export const Dashboard: React.FC = () => {
  const { setSelectedEntityId, setSelectedEdge } = useOutletContext<{
    setSelectedEntityId: (id: string) => void;
    setSelectedEdge: (edge: any) => void;
  }>();
  const [data, setData] = useState<DashboardData | null>(null);
  const [graphData, setGraphData] = useState<GraphData>({ nodes: [], edges: [] });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      dashboardApi.getDashboard(),
      networkApi.getFullGraph(160)
    ]).then(([dashRes, graphRes]) => {
      setData(dashRes);
      setGraphData(graphRes);
    }).catch(err => {
      console.error("Dashboard fetch error:", err);
    }).finally(() => {
      setLoading(false);
    });
  }, []);

  const handleNodeClick = (node: GraphNode) => {
    if (setSelectedEntityId) {
      setSelectedEntityId(node.id);
    }
  };

  const metrics = data?.metrics || {
    active_cases: 0,
    total_persons: 0,
    network_connections: 0,
    communities_count: 0,
    active_alerts: 0,
    anomalies_count: 0,
    notice: "DEMO ENVIRONMENT — SYNTHETIC DATA"
  };

  const statCards = [
    { title: 'Active Cases', value: metrics.active_cases, icon: FolderKanban, color: 'text-rose-400', bg: 'bg-rose-500/10', border: 'border-rose-500/20' },
    { title: 'Monitored Persons', value: metrics.total_persons, icon: Users, color: 'text-blue-400', bg: 'bg-blue-500/10', border: 'border-blue-500/20' },
    { title: 'Network Connections', value: metrics.network_connections, icon: Share2, color: 'text-cyan-400', bg: 'bg-cyan-500/10', border: 'border-cyan-500/20' },
    { title: 'Detected Communities', value: metrics.communities_count, icon: Network, color: 'text-emerald-400', bg: 'bg-emerald-500/10', border: 'border-emerald-500/20' },
    { title: 'Active Alerts', value: metrics.active_alerts, icon: AlertTriangle, color: 'text-amber-400', bg: 'bg-amber-500/10', border: 'border-amber-500/20' },
    { title: 'Potential Anomalies', value: metrics.anomalies_count, icon: Flame, color: 'text-purple-400', bg: 'bg-purple-500/10', border: 'border-purple-500/20' },
  ];

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
        <div>
          <h1 className="text-xl font-bold tracking-tight text-white flex items-center gap-2">
            <span>Intelligence Operations Dashboard</span>
            <span className="text-[10px] px-2 py-0.5 rounded-full bg-cyan-950 text-cyan-400 border border-cyan-800 font-mono">
              REAL-TIME ANALYTICS
            </span>
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Knowledge graph topology, entity interactions, and algorithmic anomaly indicators.
          </p>
        </div>
      </div>

      {/* Dynamic Top Stat Cards */}
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        {statCards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.title}
              className={`p-4 rounded-xl border ${card.border} ${card.bg} backdrop-blur-md flex flex-col justify-between transition-all hover:scale-[1.02] shadow-lg`}
            >
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-medium text-slate-400 uppercase tracking-wider font-mono">
                  {card.title}
                </span>
                <Icon className={`w-4 h-4 ${card.color}`} />
              </div>
              <div className="mt-3">
                <div className={`text-2xl font-bold tracking-tight ${card.color}`}>
                  {loading ? '...' : card.value}
                </div>
                <div className="text-[10px] text-slate-400 font-mono mt-0.5">
                  Dynamic SQL record count
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Main Knowledge Graph Section */}
      <div className="space-y-2">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-xs font-semibold text-slate-200 font-mono">
            <Activity className="w-4 h-4 text-cyan-400" />
            <span>INTERACTIVE KNOWLEDGE GRAPH WORKSPACE</span>
          </div>
          <span className="text-[11px] text-slate-400 font-mono">
            {graphData.nodes.length} Nodes • {graphData.edges.length} Edges Rendered
          </span>
        </div>

        {/* Cytoscape Knowledge Graph */}
        <CytoscapeGraph
          data={graphData}
          onNodeClick={handleNodeClick}
          onEdgeClick={(edge) => setSelectedEdge && setSelectedEdge(edge)}
          height="540px"
        />
      </div>

      {/* Analytics Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Network Activity Trend Area Chart */}
        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md shadow-lg space-y-3">
          <div className="flex items-center justify-between text-xs">
            <div className="font-semibold text-slate-200 flex items-center gap-1.5">
              <TrendingUp className="w-4 h-4 text-cyan-400" />
              <span>Network Interaction Frequency</span>
            </div>
            <span className="text-[10px] font-mono text-slate-400">30-Day Activity</span>
          </div>
          <div className="h-56 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={data?.charts.activity_trend || []}>
                <defs>
                  <linearGradient id="callsGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.4}/>
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                  </linearGradient>
                  <linearGradient id="txGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#06b6d4" stopOpacity={0.4}/>
                    <stop offset="95%" stopColor="#06b6d4" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="date" stroke="#64748b" fontSize={10} tickLine={false} />
                <YAxis stroke="#64748b" fontSize={10} tickLine={false} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '11px' }}
                />
                <Area type="monotone" dataKey="calls" stroke="#3b82f6" fillOpacity={1} fill="url(#callsGrad)" name="Call Records" />
                <Area type="monotone" dataKey="transactions" stroke="#06b6d4" fillOpacity={1} fill="url(#txGrad)" name="Transactions" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Alert Severity Pie Chart */}
        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md shadow-lg space-y-3">
          <div className="flex items-center justify-between text-xs">
            <div className="font-semibold text-slate-200 flex items-center gap-1.5">
              <PieIcon className="w-4 h-4 text-amber-400" />
              <span>Active Alert Severities</span>
            </div>
            <span className="text-[10px] font-mono text-slate-400">Total: {metrics.active_alerts}</span>
          </div>
          <div className="h-56 w-full flex items-center justify-center">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={data?.charts.alert_distribution || []}
                  cx="50%"
                  cy="50%"
                  innerRadius={45}
                  outerRadius={75}
                  paddingAngle={5}
                  dataKey="value"
                >
                  {(data?.charts.alert_distribution || []).map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Pie>
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderColor: '#334155', borderRadius: '8px', fontSize: '11px' }}
                />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="flex justify-center gap-4 text-[11px]">
            <span className="flex items-center gap-1 text-rose-400"><span className="w-2 h-2 rounded-full bg-rose-500"></span> High</span>
            <span className="flex items-center gap-1 text-amber-400"><span className="w-2 h-2 rounded-full bg-amber-500"></span> Medium</span>
            <span className="flex items-center gap-1 text-emerald-400"><span className="w-2 h-2 rounded-full bg-emerald-500"></span> Low</span>
          </div>
        </div>

        {/* Top Network Importance Ranking */}
        <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md shadow-lg space-y-3">
          <div className="flex items-center justify-between text-xs">
            <div className="font-semibold text-slate-200 flex items-center gap-1.5">
              <BarChart3 className="w-4 h-4 text-purple-400" />
              <span>Top Network Importance</span>
            </div>
            <span className="text-[10px] font-mono text-slate-400">Composite Score</span>
          </div>
          <div className="space-y-2.5">
            {(data?.charts.importance_ranking || []).map((item, idx) => (
              <div
                key={item.id}
                onClick={() => setSelectedEntityId(item.id)}
                className="p-2 rounded-lg bg-slate-950/60 border border-slate-800/80 hover:border-cyan-500/40 cursor-pointer flex items-center justify-between transition-colors"
              >
                <div className="flex items-center gap-2">
                  <span className="w-5 h-5 rounded-full bg-slate-800 text-[10px] font-mono flex items-center justify-center text-slate-400">
                    #{idx + 1}
                  </span>
                  <div>
                    <div className="text-xs font-semibold text-slate-200">{item.name}</div>
                    <div className="text-[10px] text-slate-400 font-mono">{item.id} • {item.community}</div>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-xs font-mono font-bold text-cyan-400">{item.importance.toFixed(2)}</div>
                  <div className="text-[9px] text-slate-500 font-mono">Btw: {item.betweenness.toFixed(2)}</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
