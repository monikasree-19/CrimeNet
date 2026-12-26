import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, useOutletContext } from 'react-router-dom';
import {
  ShieldAlert,
  Share2,
  FolderKanban,
  MapPin,
  Car,
  Phone,
  CreditCard,
  Flame,
  Activity,
  Calendar,
  FileCheck,
  Radar as RadarIcon,
  Layers,
  ArrowRight
} from 'lucide-react';
import {
  RadarChart, PolarGrid, PolarAngleAxis, PolarRadiusAxis, Radar as RechartsRadar,
  ResponsiveContainer, BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid
} from 'recharts';
import { personApi } from '../services/api';
import { PersonDetail, TimelineEvent, GraphData } from '../types';
import { CytoscapeGraph } from '../graph/CytoscapeGraph';

export const PersonInvestigation: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const personId = id || 'P014';
  const navigate = useNavigate();
  const { setSelectedEntityId, setSelectedEdge } = useOutletContext<{
    setSelectedEntityId: (id: string) => void;
    setSelectedEdge: (edge: any) => void;
  }>();

  const [activeTab, setActiveTab] = useState<'overview' | 'network' | 'timeline' | 'relationships' | 'evidence' | 'analytics'>('overview');
  const [person, setPerson] = useState<PersonDetail | null>(null);
  const [network, setNetwork] = useState<GraphData>({ nodes: [], edges: [] });
  const [timeline, setTimeline] = useState<TimelineEvent[]>([]);
  const [relationships, setRelationships] = useState<any[]>([]);
  const [evidence, setEvidence] = useState<any[]>([]);
  const [analytics, setAnalytics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    Promise.all([
      personApi.getPerson(personId),
      personApi.getNetwork(personId, 1),
      personApi.getTimeline(personId),
      personApi.getRelationships(personId),
      personApi.getEvidence(personId),
      personApi.getAnalytics(personId),
    ]).then(([pRes, netRes, timeRes, relRes, evRes, anRes]) => {
      setPerson(pRes);
      setNetwork(netRes);
      setTimeline(timeRes);
      setRelationships(relRes);
      setEvidence(evRes);
      setAnalytics(anRes);
    }).catch(err => {
      console.error("Person load error:", err);
    }).finally(() => {
      setLoading(false);
    });
  }, [personId]);

  if (loading && !person) {
    return (
      <div className="flex flex-col items-center justify-center py-28 text-slate-400 space-y-4">
        <div className="w-8 h-8 border-2 border-cyan-500 border-t-transparent rounded-full animate-spin"></div>
        <span className="font-mono text-xs">Accessing intelligence dossier for {personId}...</span>
      </div>
    );
  }

  const counts = person?.counts || {
    connections: 0,
    cases: 0,
    vehicles: 0,
    locations: 0,
    communications: 0,
    transactions: 0,
    alerts: 0
  };

  const statCards = [
    { label: 'Importance', value: person?.network_importance.toFixed(2) || '0.00', icon: Activity, color: 'text-cyan-400', border: 'border-cyan-500/20' },
    { label: 'Connections', value: counts.connections, icon: Share2, color: 'text-blue-400', border: 'border-blue-500/20' },
    { label: 'Cases', value: counts.cases, icon: FolderKanban, color: 'text-rose-400', border: 'border-rose-500/20' },
    { label: 'Locations', value: counts.locations, icon: MapPin, color: 'text-emerald-400', border: 'border-emerald-500/20' },
    { label: 'Vehicles', value: counts.vehicles, icon: Car, color: 'text-purple-400', border: 'border-purple-500/20' },
    { label: 'Calls', value: counts.communications, icon: Phone, color: 'text-amber-400', border: 'border-amber-500/20' },
    { label: 'Transactions', value: counts.transactions, icon: CreditCard, color: 'text-cyan-400', border: 'border-cyan-500/20' },
    { label: 'Alerts', value: counts.alerts, icon: Flame, color: 'text-rose-400', border: 'border-rose-500/20' },
  ];

  return (
    <div className="space-y-6">
      {/* Subject Header */}
      <div className="p-5 rounded-2xl border border-slate-800 bg-slate-900/80 backdrop-blur-xl shadow-xl flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-start gap-4">
          <div className="w-14 h-14 rounded-2xl bg-gradient-to-tr from-blue-600 to-cyan-600 flex items-center justify-center text-white text-xl font-bold font-mono shadow-lg shadow-blue-500/20 ring-1 ring-white/20 flex-shrink-0">
            {personId}
          </div>
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <h1 className="text-xl font-bold text-slate-100">{person?.full_name}</h1>
              {person?.alias && (
                <span className="text-xs px-2 py-0.5 rounded bg-slate-800 text-slate-300 font-mono border border-slate-700">
                  AKA: {person.alias}
                </span>
              )}
              <span className="text-xs px-2 py-0.5 rounded bg-cyan-950 text-cyan-400 font-mono border border-cyan-800">
                {person?.community_id}
              </span>
            </div>

            <div className="flex flex-wrap items-center gap-4 text-xs text-slate-400 mt-1.5 font-mono">
              <span>Occupation: <strong className="text-slate-200">{person?.occupation || 'Undisclosed'}</strong></span>
              <span>National ID: <strong className="text-slate-200">{person?.national_id || 'N/A'}</strong></span>
              <span>DOB: <strong className="text-slate-200">{person?.date_of_birth || 'N/A'}</strong></span>
            </div>
          </div>
        </div>

        {/* Ethical Review Status Badge */}
        <div className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-amber-500/10 border border-amber-500/30 text-amber-300 text-xs self-start md:self-auto">
          <ShieldAlert className="w-4 h-4 text-amber-400 flex-shrink-0" />
          <div>
            <div className="font-semibold">{person?.review_status}</div>
            <div className="text-[10px] text-amber-400/80">Analytical decision-support indicator</div>
          </div>
        </div>
      </div>

      {/* Top 8 Stat Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-8 gap-2.5">
        {statCards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              className={`p-3 rounded-xl border ${card.border} bg-slate-900/50 backdrop-blur-md flex flex-col justify-between transition-all hover:bg-slate-800/40`}
            >
              <div className="flex items-center justify-between text-[11px] font-mono text-slate-400">
                <span>{card.label}</span>
                <Icon className={`w-3.5 h-3.5 ${card.color}`} />
              </div>
              <div className={`text-lg font-bold font-mono tracking-tight mt-1.5 ${card.color}`}>
                {card.value}
              </div>
            </div>
          );
        })}
      </div>

      {/* Navigation Tabs */}
      <div className="border-b border-slate-800 flex items-center gap-1 overflow-x-auto text-xs">
        {[
          { key: 'overview', label: 'Profile Overview', icon: FileCheck },
          { key: 'network', label: 'Observed Network', icon: Share2 },
          { key: 'timeline', label: `Activity Timeline (${timeline.length})`, icon: Calendar },
          { key: 'relationships', label: `Relationships (${relationships.length})`, icon: Layers },
          { key: 'evidence', label: `Source Evidence (${evidence.length})`, icon: FileCheck },
          { key: 'analytics', label: 'Graph Analytics', icon: RadarIcon },
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeTab === tab.key;
          return (
            <button
              key={tab.key}
              onClick={() => setActiveTab(tab.key as any)}
              className={`flex items-center gap-2 px-4 py-3 border-b-2 font-medium transition-all whitespace-nowrap ${
                isActive
                  ? 'border-cyan-500 text-cyan-400 bg-cyan-500/5 font-semibold'
                  : 'border-transparent text-slate-400 hover:text-slate-200 hover:bg-slate-800/30'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{tab.label}</span>
            </button>
          );
        })}
      </div>

      {/* Tab Content */}
      <div className="pt-2">
        {/* TAB 1: OVERVIEW */}
        {activeTab === 'overview' && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <div className="lg:col-span-2 space-y-4">
              <div className="p-5 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-4 text-xs">
                <h3 className="font-semibold text-slate-200 font-mono text-sm uppercase tracking-wider">
                  Investigative Dossier Summary
                </h3>
                <p className="text-slate-300 leading-relaxed">
                  {person?.notes || `Synthetic intelligence target profile for identifier ${personId}. Monitored across multiple communication channels, banking networks, and sensor facilities.`}
                </p>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-2">
                  <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800">
                    <span className="text-[11px] font-mono text-slate-400">Registered Residential Address</span>
                    <div className="text-slate-200 font-medium mt-1">{person?.address}</div>
                  </div>
                  <div className="p-3 rounded-lg bg-slate-950/60 border border-slate-800">
                    <span className="text-[11px] font-mono text-slate-400">Algorithmic Importance Rating</span>
                    <div className="text-cyan-400 font-mono font-bold text-sm mt-1">
                      {person?.network_importance.toFixed(2)} (High Network Connectivity)
                    </div>
                  </div>
                </div>
              </div>

              {/* Subgraph Preview */}
              <div className="space-y-2">
                <div className="flex items-center justify-between text-xs text-slate-300 font-mono">
                  <span>FIRST-DEGREE SUBNETWORK PREVIEW</span>
                  <span className="text-cyan-400 cursor-pointer" onClick={() => setActiveTab('network')}>
                    Expand Full Network View →
                  </span>
                </div>
                <CytoscapeGraph
                  data={network}
                  selectedNodeId={personId}
                  onNodeClick={(node) => setSelectedEntityId && setSelectedEntityId(node.id)}
                  onEdgeClick={(edge) => setSelectedEdge && setSelectedEdge(edge)}
                  height="360px"
                />
              </div>
            </div>

            {/* Quick Actions & Anomaly Flags */}
            <div className="space-y-4">
              <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-3 text-xs">
                <h3 className="font-semibold text-slate-200 font-mono uppercase tracking-wider flex items-center gap-2">
                  <Flame className="w-4 h-4 text-rose-400" />
                  <span>Detected Anomaly Indicators</span>
                </h3>
                {counts.alerts > 0 ? (
                  <div className="space-y-2">
                    <div className="p-2.5 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-300">
                      <div className="font-semibold">Unusual Communication Activity</div>
                      <div className="text-[11px] text-rose-300/80 mt-1">
                        High burst volume exceeding baseline models. Flagged for review.
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="text-slate-400 py-4 text-center">
                    No active critical anomaly thresholds currently breached.
                  </div>
                )}
              </div>

              <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-3 text-xs">
                <h3 className="font-semibold text-slate-200 font-mono uppercase tracking-wider">
                  Investigative Actions
                </h3>
                <button
                  onClick={() => navigate(`/assistant?entity=${personId}`)}
                  className="w-full py-2.5 px-3 rounded-lg bg-cyan-600/20 hover:bg-cyan-600/30 text-cyan-300 border border-cyan-500/30 font-medium flex items-center justify-center gap-2 transition-colors"
                >
                  <span>Query AI Assistant Regarding {personId}</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
                <button
                  onClick={() => navigate(`/reports?entity=${personId}`)}
                  className="w-full py-2.5 px-3 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-200 border border-slate-700 font-medium flex items-center justify-center gap-2 transition-colors"
                >
                  <span>Generate Formal Analytical Dossier</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          </div>
        )}

        {/* TAB 2: NETWORK */}
        {activeTab === 'network' && (
          <div className="space-y-3">
            <div className="flex items-center justify-between text-xs text-slate-400 font-mono">
              <span>Centered on: {person?.full_name} ({personId}) • Direct & Indirect Connections</span>
              <span>Click any node to open polymorphic dossier</span>
            </div>
            <CytoscapeGraph
              data={network}
              selectedNodeId={personId}
              onNodeClick={(node) => setSelectedEntityId && setSelectedEntityId(node.id)}
              onEdgeClick={(edge) => setSelectedEdge && setSelectedEdge(edge)}
              height="600px"
            />
          </div>
        )}

        {/* TAB 3: TIMELINE */}
        {activeTab === 'timeline' && (
          <div className="space-y-4">
            <div className="text-xs font-mono text-slate-400">
              Chronological Activity Record for {person?.full_name} ({timeline.length} verified events)
            </div>
            <div className="relative border-l border-slate-800 ml-4 space-y-6">
              {timeline.map((evt) => (
                <div key={evt.id} className="relative pl-6">
                  {/* Timeline Dot */}
                  <div className="absolute -left-2 top-1.5 w-4 h-4 rounded-full bg-cyan-500 border-4 border-slate-950 ring-2 ring-cyan-500/30" />
                  <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-2">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-semibold text-slate-100">{evt.title}</span>
                        <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-cyan-400 border border-slate-700">
                          {evt.event_type}
                        </span>
                      </div>
                      <span className="text-[11px] font-mono text-slate-400">{evt.formatted_date}</span>
                    </div>

                    <p className="text-xs text-slate-300">{evt.description}</p>

                    <div className="flex flex-wrap items-center gap-4 text-[11px] font-mono text-slate-400 pt-1 border-t border-slate-800/60">
                      <span>Source: <strong className="text-slate-300">{evt.source_file}</strong></span>
                      <span>Record ID: <strong className="text-cyan-400">{evt.source_record_id}</strong></span>
                      <span>Confidence: <strong className="text-emerald-400">{Math.round(evt.confidence * 100)}%</strong></span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* TAB 4: RELATIONSHIPS */}
        {activeTab === 'relationships' && (
          <div className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="border-b border-slate-800 text-slate-400 font-mono uppercase text-[10px]">
                <tr>
                  <th className="py-2.5 px-3">Relationship</th>
                  <th className="py-2.5 px-3">Direction</th>
                  <th className="py-2.5 px-3">Target Entity</th>
                  <th className="py-2.5 px-3">Type</th>
                  <th className="py-2.5 px-3">Confidence</th>
                  <th className="py-2.5 px-3">Evidence Source</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-sans">
                {relationships.map((rel, idx) => (
                  <tr key={idx} className="hover:bg-slate-800/40 transition-colors">
                    <td className="py-2.5 px-3 font-mono font-medium text-cyan-400">{rel.relationship_type}</td>
                    <td className="py-2.5 px-3 font-mono text-slate-400">{rel.direction}</td>
                    <td
                      onClick={() => {
                        if (rel.connected_entity_id.startsWith('P')) navigate(`/person/${rel.connected_entity_id}`);
                      }}
                      className="py-2.5 px-3 font-mono text-slate-200 hover:text-cyan-400 cursor-pointer underline decoration-slate-700"
                    >
                      {rel.connected_entity_id}
                    </td>
                    <td className="py-2.5 px-3 text-slate-300">{rel.connected_entity_type}</td>
                    <td className="py-2.5 px-3 font-mono text-emerald-400">{Math.round(rel.confidence * 100)}%</td>
                    <td className="py-2.5 px-3 font-mono text-slate-400 text-[11px]">{rel.source_file}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* TAB 5: EVIDENCE */}
        {activeTab === 'evidence' && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {evidence.map((item, idx) => (
              <div key={idx} className="p-4 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-2 text-xs">
                <div className="flex items-center justify-between">
                  <span className="font-mono text-cyan-400 font-semibold">{item.evidence_id}</span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                    {item.confidence} Confidence
                  </span>
                </div>
                <div className="font-medium text-slate-200">{item.type}</div>
                <div className="text-slate-300 text-[11px] leading-relaxed">{item.summary}</div>
                <div className="flex items-center justify-between text-[10px] font-mono text-slate-400 pt-2 border-t border-slate-800/60">
                  <span>File: {item.source_file}</span>
                  <span>{item.date}</span>
                </div>
              </div>
            ))}
          </div>
        )}

        {/* TAB 6: ANALYTICS */}
        {activeTab === 'analytics' && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Radar Chart */}
            <div className="p-5 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-3">
              <div className="flex items-center justify-between text-xs font-mono text-slate-300">
                <span>CENTRALITY & TOPOLOGICAL RADAR</span>
                <span className="text-cyan-400">Normalized Scale (0-100)</span>
              </div>
              <div className="h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <RadarChart data={analytics?.radar_breakdown || []}>
                    <PolarGrid stroke="#1e293b" />
                    <PolarAngleAxis dataKey="subject" stroke="#94a3b8" fontSize={11} />
                    <PolarRadiusAxis stroke="#475569" fontSize={9} />
                    <RechartsRadar name="Entity Centrality" dataKey="value" stroke="#06b6d4" fill="#06b6d4" fillOpacity={0.4} />
                  </RadarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {/* Metrics Breakdown */}
            <div className="p-5 rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-md space-y-4 text-xs">
              <h3 className="font-semibold text-slate-200 font-mono uppercase tracking-wider">
                Network Importance Formulation
              </h3>
              <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 font-mono text-cyan-400 text-center text-xs">
                {analytics?.formula || "0.30 × Degree + 0.35 × Betweenness + 0.20 × PageRank + 0.15 × Activity"}
              </div>

              <div className="space-y-2 divide-y divide-slate-800/60">
                <div className="pt-2 flex justify-between">
                  <span className="text-slate-400">Degree Centrality:</span>
                  <span className="font-mono text-slate-200">{analytics?.scores?.degree_centrality}</span>
                </div>
                <div className="pt-2 flex justify-between">
                  <span className="text-slate-400">Betweenness Centrality:</span>
                  <span className="font-mono text-slate-200">{analytics?.scores?.betweenness_centrality}</span>
                </div>
                <div className="pt-2 flex justify-between">
                  <span className="text-slate-400">PageRank Score:</span>
                  <span className="font-mono text-slate-200">{analytics?.scores?.pagerank}</span>
                </div>
                <div className="pt-2 flex justify-between">
                  <span className="text-slate-400">Activity Frequency Score:</span>
                  <span className="font-mono text-slate-200">{analytics?.scores?.activity_score}</span>
                </div>
                <div className="pt-2 flex justify-between">
                  <span className="text-cyan-400 font-semibold">Composite Network Importance:</span>
                  <span className="font-mono text-cyan-400 font-bold text-sm">
                    {analytics?.composite_network_importance}
                  </span>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
