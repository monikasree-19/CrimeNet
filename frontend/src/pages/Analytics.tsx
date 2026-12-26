import React, { useEffect, useState } from 'react';
import { useNavigate, useOutletContext } from 'react-router-dom';
import {
  Network,
  Users,
  Compass,
  ArrowRight,
  Target,
  Shield,
  Layers,
  Search,
  Award,
  RefreshCw,
  ExternalLink,
  CheckCircle2,
  AlertTriangle
} from 'lucide-react';
import { networkApi } from '../services/api';
import { CommunityItem, GraphData, CentralityRankItem } from '../types';
import { CytoscapeGraph } from '../graph/CytoscapeGraph';

export const Analytics: React.FC = () => {
  const navigate = useNavigate();
  const outletContext = useOutletContext<{
    setSelectedEntityId?: (id: string) => void;
    setSelectedEdge?: (edge: any) => void;
  }>();
  const setSelectedEntityId = outletContext?.setSelectedEntityId;
  const setSelectedEdge = outletContext?.setSelectedEdge;

  const [communities, setCommunities] = useState<CommunityItem[]>([]);
  const [rankedCentralities, setRankedCentralities] = useState<CentralityRankItem[]>([]);
  const [graphData, setGraphData] = useState<GraphData>({ nodes: [], edges: [] });
  const [selectedCommunityId, setSelectedCommunityId] = useState<string | null>(null);
  const [isCommunityGraphLoading, setIsCommunityGraphLoading] = useState(false);

  // Shortest path tool state
  const [pathSource, setPathSource] = useState('P014');
  const [pathTarget, setPathTarget] = useState('P001');
  const [pathResult, setPathResult] = useState<any>(null);
  const [pathLoading, setPathLoading] = useState(false);

  // Community member filter within panel
  const [memberFilter, setMemberFilter] = useState<'ALL' | 'IMPORTANT' | 'BRIDGES'>('ALL');
  const [memberSearch, setMemberSearch] = useState('');

  // Table filter & search state
  const [tableTypeFilter, setTableTypeFilter] = useState('ALL');
  const [tableSearch, setTableSearch] = useState('');
  const [tableSortBy, setTableSortBy] = useState<'network_importance' | 'degree_centrality' | 'betweenness_centrality' | 'pagerank' | 'activity_score'>('network_importance');
  const [tablePageSize, setTablePageSize] = useState(25);

  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      const [commRes, rankedRes, gRes] = await Promise.all([
        networkApi.getCommunities(),
        networkApi.getCentrality({ ranked: true }),
        networkApi.getFullGraph(160)
      ]);
      setCommunities(commRes);
      setRankedCentralities(rankedRes);
      setGraphData(gRes);
    } catch (err) {
      console.error('Failed to load initial analytics data:', err);
    }
  };

  // Switch community view
  const handleSelectCommunity = async (commId: string) => {
    if (selectedCommunityId === commId) {
      // Toggle off to full graph
      handleResetToGlobalGraph();
      return;
    }

    setSelectedCommunityId(commId);
    setIsCommunityGraphLoading(true);
    try {
      const commGraph = await networkApi.getCommunityGraph(commId);
      setGraphData({
        nodes: commGraph.nodes || [],
        edges: commGraph.edges || []
      });
    } catch (err) {
      console.error(`Failed to load graph for community ${commId}:`, err);
    } finally {
      setIsCommunityGraphLoading(false);
    }
  };

  const handleResetToGlobalGraph = async () => {
    setSelectedCommunityId(null);
    setIsCommunityGraphLoading(true);
    try {
      const fullGraph = await networkApi.getFullGraph(160);
      setGraphData(fullGraph);
    } catch (err) {
      console.error('Failed to reset to global graph:', err);
    } finally {
      setIsCommunityGraphLoading(false);
    }
  };

  const handleComputePath = async () => {
    if (!pathSource || !pathTarget) return;
    setPathLoading(true);
    try {
      const res = await networkApi.getShortestPath(pathSource.trim().toUpperCase(), pathTarget.trim().toUpperCase());
      setPathResult(res);
    } catch (e) {
      console.error(e);
    } finally {
      setPathLoading(false);
    }
  };

  // Selected community object
  const selectedCommunity = communities.find((c) => c.community_id === selectedCommunityId);

  // Filtered members in community detail panel
  const displayMembers = (selectedCommunity?.member_details || []).filter((m) => {
    const matchesSearch =
      m.id.toLowerCase().includes(memberSearch.toLowerCase()) ||
      m.name.toLowerCase().includes(memberSearch.toLowerCase()) ||
      m.label.toLowerCase().includes(memberSearch.toLowerCase());

    if (!matchesSearch) return false;
    if (memberFilter === 'IMPORTANT') return m.is_hub || (selectedCommunity?.important_nodes || []).includes(m.id);
    if (memberFilter === 'BRIDGES') return m.is_bridge;
    return true;
  });

  // Filtered and sorted entities for the Ranked Network Importance Table
  const filteredRankedEntities = rankedCentralities
    .filter((item) => {
      const matchesType =
        tableTypeFilter === 'ALL' || item.label.toUpperCase() === tableTypeFilter.toUpperCase();
      const matchesSearch =
        item.entity_id.toLowerCase().includes(tableSearch.toLowerCase()) ||
        item.name.toLowerCase().includes(tableSearch.toLowerCase()) ||
        item.label.toLowerCase().includes(tableSearch.toLowerCase());
      return matchesType && matchesSearch;
    })
    .sort((a, b) => (b[tableSortBy] ?? 0) - (a[tableSortBy] ?? 0));

  const getTypeBadgeClass = (label: string) => {
    switch (label?.toLowerCase()) {
      case 'person':
        return 'bg-blue-900/40 text-blue-300 border-blue-700/50';
      case 'case':
        return 'bg-rose-900/40 text-rose-300 border-rose-700/50';
      case 'organization':
        return 'bg-purple-900/40 text-purple-300 border-purple-700/50';
      case 'vehicle':
        return 'bg-amber-900/40 text-amber-300 border-amber-700/50';
      case 'location':
        return 'bg-emerald-900/40 text-emerald-300 border-emerald-700/50';
      case 'phone':
        return 'bg-teal-900/40 text-teal-300 border-teal-700/50';
      case 'account':
        return 'bg-cyan-900/40 text-cyan-300 border-cyan-700/50';
      default:
        return 'bg-slate-800 text-slate-300 border-slate-700';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-2 border-b border-slate-800/80">
        <div>
          <h1 className="text-xl font-bold text-slate-100 flex items-center gap-2">
            <Network className="w-5 h-5 text-cyan-400" />
            <span>Graph & Algorithmic Network Analytics</span>
          </h1>
          <p className="text-xs text-slate-400 mt-0.5">
            Louvain modularity community partitioning, structural centrality analysis, and composite Network Importance rankings.
          </p>
        </div>

        {/* Ethical Decision-Support Notice */}
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-cyan-950/40 border border-cyan-500/30 text-[11px] font-mono text-cyan-300">
          <Shield className="w-4 h-4 text-cyan-400 shrink-0" />
          <span>Metric Guardrail: Network Importance reflects structural centrality & activity, not guilt.</span>
        </div>
      </div>

      {/* Shortest Path Interactive Trace Tool */}
      <div className="p-4 rounded-xl border border-cyan-500/30 bg-slate-900/80 backdrop-blur-md shadow-xl space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2 text-xs font-mono text-cyan-400 font-semibold">
            <Target className="w-4 h-4 text-cyan-400" />
            <span>SHORTEST PATH TOPOLOGICAL TRACE</span>
          </div>
          <span className="text-[11px] font-mono text-slate-500">Dijkstra unweighted pathfinding across graph relations</span>
        </div>

        <div className="flex flex-wrap items-center gap-3 text-xs">
          <div className="flex items-center gap-2">
            <span className="text-slate-400 font-mono">Source:</span>
            <input
              type="text"
              value={pathSource}
              onChange={(e) => setPathSource(e.target.value)}
              placeholder="P014"
              className="px-2.5 py-1.5 rounded bg-slate-950 border border-slate-700 text-slate-200 font-mono w-28 uppercase focus:border-cyan-500 focus:outline-none"
            />
          </div>

          <div className="flex items-center gap-2">
            <span className="text-slate-400 font-mono">Target:</span>
            <input
              type="text"
              value={pathTarget}
              onChange={(e) => setPathTarget(e.target.value)}
              placeholder="P001"
              className="px-2.5 py-1.5 rounded bg-slate-950 border border-slate-700 text-slate-200 font-mono w-28 uppercase focus:border-cyan-500 focus:outline-none"
            />
          </div>

          <button
            onClick={handleComputePath}
            disabled={pathLoading}
            className="px-4 py-1.5 rounded bg-cyan-600 hover:bg-cyan-500 text-white font-medium text-xs font-mono shadow transition-colors flex items-center gap-1.5"
          >
            {pathLoading ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Compass className="w-3.5 h-3.5" />}
            <span>{pathLoading ? 'Tracing Path...' : 'Trace Shortest Path'}</span>
          </button>
        </div>

        {/* Path Result */}
        {pathResult && (
          <div className="p-3 rounded-lg bg-slate-950 border border-slate-800 text-xs font-mono space-y-1.5">
            {pathResult.path_exists ? (
              <div className="flex flex-wrap items-center gap-2 text-slate-200">
                <span className="text-emerald-400 font-semibold flex items-center gap-1">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  Path Discovered ({pathResult.length} hops):
                </span>
                {pathResult.path.map((node: string, idx: number) => (
                  <span key={node} className="flex items-center gap-1.5">
                    <button
                      onClick={() => {
                        if (setSelectedEntityId) setSelectedEntityId(node);
                        else if (node.startsWith('P')) navigate(`/person/${node}`);
                      }}
                      className="px-2 py-0.5 rounded bg-slate-800 text-cyan-400 border border-slate-700 cursor-pointer hover:bg-slate-700 font-bold"
                      title="Inspect Entity"
                    >
                      {node}
                    </button>
                    {idx < pathResult.path.length - 1 && <ArrowRight className="w-3.5 h-3.5 text-slate-500" />}
                  </span>
                ))}
              </div>
            ) : (
              <div className="flex items-center gap-1.5 text-rose-400">
                <AlertTriangle className="w-3.5 h-3.5" />
                <span>{pathResult.message}</span>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Louvain Modularity Communities Selector */}
      <div className="space-y-3">
        <div className="flex items-center justify-between text-xs font-mono text-slate-300">
          <span className="flex items-center gap-1.5">
            <Users className="w-4 h-4 text-emerald-400" />
            <span className="font-bold">DETECTED MODULAR COMMUNITIES ({communities.length})</span>
          </span>
          <span className="text-slate-500 text-[11px]">
            Louvain Partitioning • Click any community to isolate its subgraph & member network
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3.5">
          {communities.slice(0, 8).map((comm) => {
            const isSelected = selectedCommunityId === comm.community_id;
            return (
              <div
                key={comm.community_id}
                onClick={() => handleSelectCommunity(comm.community_id)}
                className={`p-3.5 rounded-xl border transition-all cursor-pointer shadow-lg space-y-2.5 relative group ${
                  isSelected
                    ? 'border-cyan-400 bg-cyan-950/40 ring-2 ring-cyan-500/40 shadow-cyan-900/20'
                    : 'border-slate-800 bg-slate-900/70 hover:border-slate-700 hover:bg-slate-900'
                }`}
              >
                {/* Community ID & Size Badge */}
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-1.5">
                    <span className="w-2.5 h-2.5 rounded-full bg-cyan-400 animate-pulse" />
                    <span className="text-xs font-bold text-slate-100 font-mono">{comm.community_id}</span>
                  </div>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-cyan-300 border border-slate-700 font-semibold">
                    {comm.entity_count} Nodes
                  </span>
                </div>

                {/* Community Sector Name */}
                <div className="text-[11px] font-medium text-slate-300 line-clamp-1">
                  {comm.name.split(': ')[1] || comm.name}
                </div>

                {/* Metrics row */}
                <div className="grid grid-cols-3 gap-1 pt-2 border-t border-slate-800/80 text-[10px] font-mono">
                  <div>
                    <span className="text-slate-500 block">Edges:</span>
                    <span className="text-slate-200 font-semibold">{comm.internal_connections || comm.connections_count}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Hub:</span>
                    <span className="text-cyan-400 font-semibold truncate block">{comm.hub_node || 'N/A'}</span>
                  </div>
                  <div>
                    <span className="text-slate-500 block">Bridges:</span>
                    <span className="text-amber-400 font-semibold">{comm.bridge_nodes.length}</span>
                  </div>
                </div>

                {/* Active Indicator Banner */}
                {isSelected && (
                  <div className="text-[10px] font-mono text-cyan-300 bg-cyan-900/50 py-1 px-2 rounded text-center border border-cyan-700/50 font-semibold">
                    ACTIVE SUBGRAPH FILTER
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Interactive Graph View & Community Members Panel */}
      <div className="space-y-2">
        {/* Subgraph Header / Mode Bar */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 p-2.5 rounded-lg bg-slate-900 border border-slate-800 text-xs font-mono">
          <div className="flex items-center gap-2">
            <Layers className="w-4 h-4 text-cyan-400" />
            {selectedCommunityId ? (
              <span className="text-slate-200">
                Viewing Isolated Subgraph:{' '}
                <strong className="text-cyan-400">{selectedCommunity?.name || selectedCommunityId}</strong>{' '}
                <span className="text-slate-400">({graphData.nodes.length} nodes, {graphData.edges.length} edges)</span>
              </span>
            ) : (
              <span className="text-slate-200">
                Viewing <strong className="text-emerald-400">Global Network Topology</strong>{' '}
                <span className="text-slate-400">({graphData.nodes.length} nodes rendered)</span>
              </span>
            )}
          </div>

          {selectedCommunityId && (
            <button
              onClick={handleResetToGlobalGraph}
              className="px-3 py-1 rounded bg-slate-800 hover:bg-slate-700 text-cyan-300 border border-slate-700 text-[11px] font-mono flex items-center gap-1.5 transition-colors"
            >
              <RefreshCw className="w-3 h-3" />
              <span>Reset to Global Network</span>
            </button>
          )}
        </div>

        {/* 2-Column Layout: Cytoscape Graph on Left, Distinct Members on Right */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* Cytoscape Canvas */}
          <div className="lg:col-span-2 relative rounded-xl border border-slate-800 bg-slate-950 overflow-hidden shadow-xl">
            {isCommunityGraphLoading && (
              <div className="absolute inset-0 z-20 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center gap-2 text-xs font-mono text-cyan-400">
                <RefreshCw className="w-4 h-4 animate-spin" />
                <span>Rendering Community Graph Topology...</span>
              </div>
            )}
            <CytoscapeGraph
              data={graphData}
              height="530px"
              onNodeClick={(node) => {
                if (setSelectedEntityId) setSelectedEntityId(node.id);
              }}
              onEdgeClick={(edge) => {
                if (setSelectedEdge) setSelectedEdge(edge);
              }}
            />
          </div>

          {/* Distinct Members Panel */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/80 backdrop-blur-md shadow-xl flex flex-col h-[530px] overflow-hidden">
            {/* Panel Header */}
            <div className="p-3.5 border-b border-slate-800 space-y-2">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-1.5 text-xs font-bold text-slate-100 font-mono">
                  <Users className="w-4 h-4 text-cyan-400" />
                  <span>
                    {selectedCommunity ? `${selectedCommunity.community_id} MEMBERS` : 'COMMUNITY MEMBERS'}
                  </span>
                </div>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                  {displayMembers.length} Entities
                </span>
              </div>

              {/* Member Search input */}
              <div className="relative">
                <Search className="w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5" />
                <input
                  type="text"
                  value={memberSearch}
                  onChange={(e) => setMemberSearch(e.target.value)}
                  placeholder="Filter members by ID, name..."
                  className="w-full pl-8 pr-2 py-1.5 rounded bg-slate-950 border border-slate-800 text-xs font-mono text-slate-200 focus:outline-none focus:border-cyan-500"
                />
              </div>

              {/* Sub-filters */}
              <div className="flex items-center gap-1 text-[10px] font-mono">
                <button
                  onClick={() => setMemberFilter('ALL')}
                  className={`px-2 py-1 rounded transition-colors ${
                    memberFilter === 'ALL'
                      ? 'bg-cyan-600 text-white font-bold'
                      : 'bg-slate-800 text-slate-400 hover:text-slate-200'
                  }`}
                >
                  All ({selectedCommunity?.member_details?.length || 0})
                </button>
                <button
                  onClick={() => setMemberFilter('IMPORTANT')}
                  className={`px-2 py-1 rounded transition-colors ${
                    memberFilter === 'IMPORTANT'
                      ? 'bg-cyan-600 text-white font-bold'
                      : 'bg-slate-800 text-slate-400 hover:text-slate-200'
                  }`}
                >
                  Hubs / Key
                </button>
                <button
                  onClick={() => setMemberFilter('BRIDGES')}
                  className={`px-2 py-1 rounded transition-colors ${
                    memberFilter === 'BRIDGES'
                      ? 'bg-amber-600 text-white font-bold'
                      : 'bg-slate-800 text-slate-400 hover:text-slate-200'
                  }`}
                >
                  Bridges ({selectedCommunity?.bridge_nodes.length || 0})
                </button>
              </div>
            </div>

            {/* Member List Scroll Area */}
            <div className="flex-1 overflow-y-auto p-2 space-y-1.5 divide-y divide-slate-800/60">
              {displayMembers.length > 0 ? (
                displayMembers.map((m) => (
                  <div
                    key={m.id}
                    onClick={() => {
                      if (setSelectedEntityId) setSelectedEntityId(m.id);
                    }}
                    className="pt-2 pb-1.5 px-2 rounded-lg hover:bg-slate-800/60 cursor-pointer transition-colors space-y-1.5 group"
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs font-bold text-cyan-400 group-hover:text-cyan-300">
                          {m.id}
                        </span>
                        <span className={`text-[9px] font-mono px-1.5 py-0.2 rounded border ${getTypeBadgeClass(m.label)}`}>
                          {m.label}
                        </span>
                        {m.is_hub && (
                          <span className="text-[9px] font-mono px-1.5 py-0.2 rounded bg-cyan-950 text-cyan-300 border border-cyan-600 font-bold">
                            HUB
                          </span>
                        )}
                        {m.is_bridge && (
                          <span className="text-[9px] font-mono px-1.5 py-0.2 rounded bg-amber-950 text-amber-300 border border-amber-600">
                            BRIDGE
                          </span>
                        )}
                      </div>

                      <div className="text-xs font-mono font-bold text-slate-200">
                        {(m.network_importance ?? 0).toFixed(2)}
                      </div>
                    </div>

                    <div className="flex items-center justify-between text-[11px] text-slate-400">
                      <span className="truncate max-w-[170px] text-slate-300 font-medium">{m.name}</span>
                      <span className="font-mono text-[10px] text-slate-500">
                        Deg: {m.degree_centrality?.toFixed(3)}
                      </span>
                    </div>

                    {/* Network Importance Progress Bar */}
                    <div className="w-full bg-slate-950 rounded-full h-1 overflow-hidden">
                      <div
                        className="bg-gradient-to-r from-cyan-500 to-emerald-400 h-1 rounded-full"
                        style={{ width: `${Math.min(100, Math.round((m.network_importance ?? 0) * 100))}%` }}
                      />
                    </div>
                  </div>
                ))
              ) : (
                <div className="p-6 text-center text-xs font-mono text-slate-500 space-y-1">
                  <p>No community members matched your filter.</p>
                  <p className="text-[10px]">Select a community card above to explore its member network.</p>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Full Ranked Network Importance Table */}
      <div className="p-4 sm:p-5 rounded-xl border border-slate-800 bg-slate-900/80 backdrop-blur-md shadow-xl space-y-4">
        {/* Table Header & Controls */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-3 pb-3 border-b border-slate-800">
          <div>
            <h2 className="text-sm font-bold text-slate-100 font-mono flex items-center gap-2">
              <Award className="w-4 h-4 text-cyan-400" />
              <span>RANKED NETWORK IMPORTANCE TABLE</span>
            </h2>
            <p className="text-[11px] text-slate-400 font-mono mt-0.5">
              Structural Ranking: 0.30 × Degree + 0.35 × Betweenness + 0.20 × PageRank + 0.15 × Activity
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-2.5">
            {/* Search Input */}
            <div className="relative">
              <Search className="w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5" />
              <input
                type="text"
                value={tableSearch}
                onChange={(e) => setTableSearch(e.target.value)}
                placeholder="Search ID, Name, Type..."
                className="pl-8 pr-2.5 py-1.5 rounded bg-slate-950 border border-slate-700 text-xs font-mono text-slate-200 w-44 focus:outline-none focus:border-cyan-500"
              />
            </div>

            {/* Entity Type Filter */}
            <select
              value={tableTypeFilter}
              onChange={(e) => setTableTypeFilter(e.target.value)}
              className="px-2.5 py-1.5 rounded bg-slate-950 border border-slate-700 text-xs font-mono text-slate-200 focus:outline-none focus:border-cyan-500"
            >
              <option value="ALL">All Entity Types</option>
              <option value="PERSON">Persons Only</option>
              <option value="CASE">Cases Only</option>
              <option value="ORGANIZATION">Organizations</option>
              <option value="VEHICLE">Vehicles</option>
              <option value="LOCATION">Locations</option>
              <option value="ACCOUNT">Accounts</option>
              <option value="PHONE">Phones</option>
            </select>

            {/* Sort Metric Selector */}
            <select
              value={tableSortBy}
              onChange={(e) => setTableSortBy(e.target.value as any)}
              className="px-2.5 py-1.5 rounded bg-slate-950 border border-slate-700 text-xs font-mono text-slate-200 focus:outline-none focus:border-cyan-500"
            >
              <option value="network_importance">Sort: Network Importance</option>
              <option value="degree_centrality">Sort: Degree Centrality</option>
              <option value="betweenness_centrality">Sort: Betweenness</option>
              <option value="pagerank">Sort: PageRank</option>
              <option value="activity_score">Sort: Activity Score</option>
            </select>
          </div>
        </div>

        {/* The Table */}
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs font-mono divide-y divide-slate-800">
            <thead>
              <tr className="text-slate-400 bg-slate-950/60">
                <th className="py-2.5 px-3">Rank</th>
                <th className="py-2.5 px-3">Entity ID</th>
                <th className="py-2.5 px-3">Name / Docket</th>
                <th className="py-2.5 px-3">Type</th>
                <th className="py-2.5 px-3">Degree</th>
                <th className="py-2.5 px-3">Betweenness</th>
                <th className="py-2.5 px-3">PageRank</th>
                <th className="py-2.5 px-3">Activity</th>
                <th className="py-2.5 px-3 w-44">Network Importance</th>
                <th className="py-2.5 px-3 text-right">Actions</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-800/60">
              {filteredRankedEntities.slice(0, tablePageSize).map((item, idx) => (
                <tr
                  key={item.entity_id}
                  className="hover:bg-slate-800/40 transition-colors group cursor-pointer"
                  onClick={() => {
                    if (setSelectedEntityId) setSelectedEntityId(item.entity_id);
                  }}
                >
                  {/* Rank */}
                  <td className="py-2.5 px-3">
                    <span
                      className={`inline-flex items-center justify-center w-5 h-5 rounded-full text-[10px] font-bold ${
                        idx === 0
                          ? 'bg-amber-500/20 text-amber-300 border border-amber-500/50'
                          : idx === 1
                          ? 'bg-slate-400/20 text-slate-300 border border-slate-400/50'
                          : idx === 2
                          ? 'bg-amber-700/20 text-amber-400 border border-amber-700/50'
                          : 'bg-slate-800 text-slate-400'
                      }`}
                    >
                      #{idx + 1}
                    </span>
                  </td>

                  {/* ID */}
                  <td className="py-2.5 px-3 font-bold text-cyan-400 group-hover:text-cyan-300">
                    {item.entity_id}
                  </td>

                  {/* Name */}
                  <td className="py-2.5 px-3 font-semibold text-slate-200">
                    {item.name}
                  </td>

                  {/* Type */}
                  <td className="py-2.5 px-3">
                    <span className={`px-2 py-0.5 rounded text-[10px] border ${getTypeBadgeClass(item.label)}`}>
                      {item.label}
                    </span>
                  </td>

                  {/* Degree Centrality */}
                  <td className="py-2.5 px-3 text-slate-300">
                    {item.degree_centrality?.toFixed(4)}
                  </td>

                  {/* Betweenness Centrality */}
                  <td className="py-2.5 px-3 text-slate-300">
                    {item.betweenness_centrality?.toFixed(4)}
                  </td>

                  {/* PageRank */}
                  <td className="py-2.5 px-3 text-slate-300">
                    {item.pagerank?.toFixed(4)}
                  </td>

                  {/* Activity Score */}
                  <td className="py-2.5 px-3 text-slate-300">
                    {item.activity_score?.toFixed(2)}
                  </td>

                  {/* Network Importance Bar & Value */}
                  <td className="py-2.5 px-3">
                    <div className="flex items-center gap-2">
                      <div className="w-24 bg-slate-950 rounded-full h-2 overflow-hidden border border-slate-800">
                        <div
                          className="bg-gradient-to-r from-cyan-500 via-teal-400 to-emerald-400 h-2 rounded-full"
                          style={{
                            width: `${Math.min(100, Math.round((item.network_importance ?? 0) * 100))}%`
                          }}
                        />
                      </div>
                      <span className="font-bold text-cyan-400">
                        {(item.network_importance ?? 0).toFixed(2)}
                      </span>
                    </div>
                  </td>

                  {/* Action */}
                  <td className="py-2.5 px-3 text-right">
                    <button
                      onClick={(e) => {
                        e.stopPropagation();
                        if (setSelectedEntityId) {
                          setSelectedEntityId(item.entity_id);
                        } else if (item.entity_id.startsWith('P')) {
                          navigate(`/person/${item.entity_id}`);
                        }
                      }}
                      className="px-2.5 py-1 rounded bg-slate-800 hover:bg-slate-700 text-cyan-400 hover:text-cyan-300 border border-slate-700 text-[10px] inline-flex items-center gap-1"
                    >
                      <span>Inspect</span>
                      <ExternalLink className="w-3 h-3" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Table Footer */}
        <div className="flex items-center justify-between text-xs font-mono text-slate-400 pt-2 border-t border-slate-800">
          <span>
            Showing top {Math.min(tablePageSize, filteredRankedEntities.length)} of {filteredRankedEntities.length} matching entities
          </span>
          {tablePageSize < filteredRankedEntities.length && (
            <button
              onClick={() => setTablePageSize((prev) => prev + 25)}
              className="px-3 py-1 rounded bg-slate-800 hover:bg-slate-700 text-cyan-300 border border-slate-700"
            >
              Load More Entities (+25)
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
