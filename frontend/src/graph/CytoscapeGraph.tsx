import React, { useEffect, useRef, useState, useMemo } from 'react';
import cytoscape, { Core, EventObject } from 'cytoscape';
// @ts-ignore
import coseBilkent from 'cytoscape-cose-bilkent';
import { GraphData, GraphNode, GraphEdge } from '../types';
import { ENTITY_COLORS, ENTITY_SHAPES, RELATIONSHIP_COLORS } from '../utils/colors';
import { entityApi, networkApi } from '../services/api';
import {
  ZoomIn,
  ZoomOut,
  Maximize2,
  RefreshCw,
  Search,
  Share2,
  Route,
  PlusCircle,
  MinusCircle,
  Filter,
  Calendar,
  Layers,
  Sparkles,
  ChevronDown
} from 'lucide-react';

try {
  cytoscape.use(coseBilkent);
} catch (e) {
  // extension already registered
}

interface CytoscapeGraphProps {
  data: GraphData;
  onNodeClick?: (node: GraphNode) => void;
  onEdgeClick?: (edge: GraphEdge) => void;
  height?: string;
  selectedNodeId?: string;
}

export const CytoscapeGraph: React.FC<CytoscapeGraphProps> = ({
  data,
  onNodeClick,
  onEdgeClick,
  height = '580px',
  selectedNodeId
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<Core | null>(null);

  // Dynamic merged graph data (for Expand / Collapse neighbors)
  const [graphElements, setGraphElements] = useState<GraphData>(data);
  const [expandedNodeIds, setExpandedNodeIds] = useState<Set<string>>(new Set());
  const [isExpanding, setIsExpanding] = useState(false);

  // Layout & Control States
  const [activeLayout, setActiveLayout] = useState<'cose' | 'concentric' | 'circle' | 'breadthfirst'>('cose');
  const [filterEntityType, setFilterEntityType] = useState<string>('ALL');
  const [filterRelType, setFilterRelType] = useState<string>('ALL');
  const [filterCommunity, setFilterCommunity] = useState<string>('ALL');
  const [filterMinDate, setFilterMinDate] = useState<string>('');
  const [searchTerm, setSearchTerm] = useState<string>('');
  const [activeSelectedNode, setActiveSelectedNode] = useState<GraphNode | null>(null);

  // Shortest Path Tool States
  const [showPathTool, setShowPathTool] = useState(false);
  const [pathSource, setPathSource] = useState('P001');
  const [pathTarget, setPathTarget] = useState('P025');
  const [pathResultCount, setPathResultCount] = useState<number | null>(null);
  const [isTracingPath, setIsTracingPath] = useState(false);

  // Keep internal graphElements in sync if external data prop changes
  useEffect(() => {
    setGraphElements(data);
    setExpandedNodeIds(new Set());
  }, [data]);

  // Debounced search effect
  useEffect(() => {
    const timer = setTimeout(() => {
      if (!cyRef.current) return;
      if (!searchTerm.trim()) {
        cyRef.current.elements().removeClass('dimmed highlighted');
        return;
      }
      const cleanTerm = searchTerm.trim().toLowerCase();
      const matches = cyRef.current.nodes().filter(n => {
        const id = n.id().toLowerCase();
        const label = (n.data('label') || '').toLowerCase();
        return id.includes(cleanTerm) || label.includes(cleanTerm);
      });

      if (matches.length > 0) {
        cyRef.current.elements().addClass('dimmed');
        matches.removeClass('dimmed').addClass('highlighted');
        matches.neighborhood().removeClass('dimmed');
        cyRef.current.center(matches);
      }
    }, 200);

    return () => clearTimeout(timer);
  }, [searchTerm]);

  // Build and render Cytoscape
  useEffect(() => {
    if (!containerRef.current) return;

    // Filter nodes by Entity Type
    let filteredNodes = filterEntityType === 'ALL'
      ? graphElements.nodes
      : graphElements.nodes.filter(n => (n.label || n.type) === filterEntityType);

    // Filter nodes by Community if specified
    if (filterCommunity !== 'ALL') {
      filteredNodes = filteredNodes.filter(n => (n.community_id || n.community) === filterCommunity);
    }

    const activeNodeIds = new Set(filteredNodes.map(n => n.id));

    // Filter edges connecting active nodes, and by relationship type & date
    let filteredEdges = graphElements.edges.filter(e => activeNodeIds.has(e.source) && activeNodeIds.has(e.target));
    if (filterRelType !== 'ALL') {
      filteredEdges = filteredEdges.filter(e => e.type === filterRelType);
    }
    if (filterMinDate.trim()) {
      filteredEdges = filteredEdges.filter(e => !e.timestamp || e.timestamp >= filterMinDate);
    }

    const elements: cytoscape.ElementDefinition[] = [
      ...filteredNodes.map(n => {
        const nodeType = n.label || n.type || 'Person';
        const color = ENTITY_COLORS[nodeType] || ENTITY_COLORS.Default;
        const shape = ENTITY_SHAPES[nodeType] || 'ellipse';
        const labelText = n.name ? (n.name.length > 18 ? n.name.slice(0, 16) + '…' : n.name) : n.id;

        return {
          group: 'nodes' as const,
          data: {
            id: n.id,
            label: `${n.id}\n${labelText}`,
            type: nodeType,
            color: color,
            shape: shape,
            community: n.community_id || n.community || '',
            importance: n.network_importance || 0.1,
            raw: n
          }
        };
      }),
      ...filteredEdges.map((e, idx) => {
        const relType = e.type || 'ASSOCIATED_WITH';
        const edgeColor = RELATIONSHIP_COLORS[relType] || RELATIONSHIP_COLORS.Default;

        return {
          group: 'edges' as const,
          data: {
            id: e.id || `edge_${e.source}_${e.target}_${idx}`,
            source: e.source,
            target: e.target,
            label: relType,
            color: edgeColor,
            raw: e
          }
        };
      })
    ];

    if (cyRef.current) {
      cyRef.current.destroy();
    }

    const cy = cytoscape({
      container: containerRef.current,
      elements: elements,
      boxSelectionEnabled: false,
      autounselectify: false,
      minZoom: 0.2,
      maxZoom: 3.5,
      style: [
        {
          selector: 'node',
          style: {
            'shape': 'data(shape)' as any,
            'background-color': 'data(color)',
            'label': 'data(label)',
            'color': '#f8fafc',
            'font-size': '10px',
            'font-family': 'JetBrains Mono, Inter, monospace',
            'text-valign': 'bottom',
            'text-margin-y': 6,
            'text-wrap': 'wrap',
            'text-max-width': '90px',
            'text-background-color': '#090d16',
            'text-background-opacity': 0.85,
            'text-background-padding': '3px',
            'text-background-shape': 'roundrectangle',
            'width': 'mapData(importance, 0, 1, 32, 62)',
            'height': 'mapData(importance, 0, 1, 32, 62)',
            'border-width': 2,
            'border-color': '#ffffff',
            'border-opacity': 0.6,
            'transition-property': 'background-color, border-color, border-width, opacity',
            'transition-duration': 0.2
          }
        },
        {
          selector: 'node:selected',
          style: {
            'border-width': 4,
            'border-color': '#38bdf8',
            'border-opacity': 1
          }
        },
        {
          selector: 'edge',
          style: {
            'width': 2,
            'line-color': 'data(color)',
            'target-arrow-color': 'data(color)',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'arrow-scale': 1.15,
            'label': 'data(label)',
            'font-size': '9px',
            'color': '#cbd5e1',
            'text-background-color': '#090d16',
            'text-background-opacity': 0.85,
            'text-background-padding': '2px',
            'text-rotation': 'autorotate',
            'opacity': 0.8
          }
        },
        {
          selector: 'edge:selected',
          style: {
            'width': 4,
            'line-color': '#38bdf8',
            'target-arrow-color': '#38bdf8',
            'opacity': 1
          }
        },
        {
          selector: '.dimmed',
          style: {
            'opacity': 0.12
          }
        },
        {
          selector: '.highlighted',
          style: {
            'border-color': '#f59e0b',
            'border-width': 4,
            'border-opacity': 1,
            'opacity': 1
          }
        },
        {
          selector: '.path-highlight',
          style: {
            'line-color': '#10b981',
            'target-arrow-color': '#10b981',
            'width': 4.5,
            'opacity': 1,
            'z-index': 999
          }
        }
      ],
      layout: {
        name: activeLayout === 'cose' ? 'cose' : activeLayout,
        animate: true,
        animationDuration: 400,
        // @ts-ignore
        nodeRepulsion: 7000,
        idealEdgeLength: 125,
        edgeElasticity: 0.45,
        padding: 40
      }
    });

    cyRef.current = cy;

    // Node click handler
    cy.on('tap', 'node', (evt: EventObject) => {
      const node = evt.target;
      const rawData = node.data('raw');
      setActiveSelectedNode(rawData);

      // Highlight 1-hop connections
      cy.elements().removeClass('dimmed highlighted path-highlight');
      const neighborhood = node.neighborhood().add(node);
      cy.elements().difference(neighborhood).addClass('dimmed');
      node.addClass('highlighted');

      if (onNodeClick) {
        onNodeClick(rawData);
      }
    });

    // Edge click handler
    cy.on('tap', 'edge', (evt: EventObject) => {
      const edge = evt.target;
      const rawData = edge.data('raw');

      // Highlight edge and endpoints
      cy.elements().removeClass('dimmed highlighted path-highlight');
      const connected = edge.connectedNodes().add(edge);
      cy.elements().difference(connected).addClass('dimmed');
      edge.addClass('path-highlight');

      if (onEdgeClick) {
        onEdgeClick(rawData);
      }
    });

    // Canvas background click resets highlight
    cy.on('tap', (evt: EventObject) => {
      if (evt.target === cy) {
        cy.elements().removeClass('dimmed highlighted path-highlight');
        setActiveSelectedNode(null);
      }
    });

    // Initial pre-selection if provided
    const targetId = selectedNodeId || (activeSelectedNode ? activeSelectedNode.id : undefined);
    if (targetId) {
      const targetNode = cy.$id(targetId);
      if (targetNode.length > 0) {
        targetNode.select();
        const neighborhood = targetNode.neighborhood().add(targetNode);
        cy.elements().difference(neighborhood).addClass('dimmed');
        targetNode.addClass('highlighted');
        cy.center(targetNode);
      }
    }

    return () => {
      cy.destroy();
      cyRef.current = null;
    };
  }, [graphElements, activeLayout, filterEntityType, filterRelType, filterCommunity, filterMinDate]);

  // Toolbar Actions
  const handleZoomIn = () => cyRef.current?.zoom(cyRef.current.zoom() * 1.25);
  const handleZoomOut = () => cyRef.current?.zoom(cyRef.current.zoom() * 0.8);
  const handleFit = () => cyRef.current?.fit(undefined, 35);

  const handleReset = () => {
    setGraphElements(data);
    setExpandedNodeIds(new Set());
    setFilterEntityType('ALL');
    setFilterRelType('ALL');
    setFilterCommunity('ALL');
    setFilterMinDate('');
    setSearchTerm('');
    setActiveSelectedNode(null);
    setShowPathTool(false);
    setPathResultCount(null);
    if (cyRef.current) {
      cyRef.current.elements().removeClass('dimmed highlighted path-highlight');
      cyRef.current.fit(undefined, 35);
    }
  };

  // Expand Network (Lazy-loads 1st-level neighbors of selected node)
  const handleExpandNetwork = async () => {
    if (!activeSelectedNode) return;
    const targetNodeId = activeSelectedNode.id;
    setIsExpanding(true);

    try {
      const res = await entityApi.getEntity(targetNodeId);
      if (res.subgraph?.nodes && res.subgraph?.edges) {
        setGraphElements(prev => {
          const existingNodeIds = new Set(prev.nodes.map(n => n.id));
          const newNodes = res.subgraph.nodes.filter((n: any) => !existingNodeIds.has(n.id));

          const existingEdgeKeys = new Set(prev.edges.map(e => `${e.source}_${e.target}_${e.type}`));
          const newEdges = res.subgraph.edges.filter((e: any) => !existingEdgeKeys.has(`${e.source}_${e.target}_${e.type}`));

          return {
            nodes: [...prev.nodes, ...newNodes],
            edges: [...prev.edges, ...newEdges]
          };
        });
        setExpandedNodeIds(prev => new Set([...prev, targetNodeId]));
      }
    } catch (err) {
      console.error('Failed to expand network neighbors:', err);
    } finally {
      setIsExpanding(false);
    }
  };

  // Collapse Neighbors (Reverts to base graph elements)
  const handleCollapseNeighbors = () => {
    setGraphElements(data);
    setExpandedNodeIds(new Set());
    if (cyRef.current) {
      cyRef.current.elements().removeClass('dimmed highlighted path-highlight');
      cyRef.current.fit(undefined, 35);
    }
  };

  // Highlight Community
  const handleCommunityChange = (comm: string) => {
    setFilterCommunity(comm);
    if (!cyRef.current) return;
    cyRef.current.elements().removeClass('dimmed highlighted path-highlight');
    if (comm !== 'ALL') {
      cyRef.current.elements().addClass('dimmed');
      const commNodes = cyRef.current.nodes().filter(n => n.data('community') === comm);
      commNodes.removeClass('dimmed').addClass('highlighted');
      commNodes.connectedEdges().filter(e => {
        return commNodes.contains(e.source()) && commNodes.contains(e.target());
      }).removeClass('dimmed');
      cyRef.current.center(commNodes);
    }
  };

  // Trace Shortest Path
  const handleTraceShortestPath = async () => {
    if (!pathSource || !pathTarget || !cyRef.current) return;
    setIsTracingPath(true);
    setPathResultCount(null);

    try {
      const src = pathSource.trim().toUpperCase();
      const tgt = pathTarget.trim().toUpperCase();
      const res = await networkApi.getShortestPath(src, tgt);

      if (res.path && res.path.length > 0 && cyRef.current) {
        const cy = cyRef.current;
        cy.elements().removeClass('dimmed highlighted path-highlight');
        cy.elements().addClass('dimmed');

        const pathNodes = cy.nodes().filter(n => res.path.includes(n.id()));
        pathNodes.removeClass('dimmed').addClass('highlighted');

        for (let i = 0; i < res.path.length - 1; i++) {
          const u = res.path[i];
          const v = res.path[i + 1];
          const pathEdges = cy.edges().filter(e =>
            (e.data('source') === u && e.data('target') === v) ||
            (e.data('source') === v && e.data('target') === u)
          );
          pathEdges.removeClass('dimmed').addClass('path-highlight');
        }

        setPathResultCount(res.path.length);
        cy.center(pathNodes);
      } else {
        setPathResultCount(0);
      }
    } catch (err) {
      console.error('Shortest path error:', err);
      setPathResultCount(0);
    } finally {
      setIsTracingPath(false);
    }
  };

  return (
    <div className="relative w-full rounded-2xl border border-slate-800 bg-[#070b14] overflow-hidden shadow-2xl font-sans">
      {/* Top Primary Toolbar */}
      <div className="absolute top-3 left-3 right-3 z-20 flex flex-wrap items-center justify-between gap-2 pointer-events-none">
        <div className="flex flex-wrap items-center gap-2 bg-slate-900/90 backdrop-blur-md px-3 py-2 rounded-xl border border-slate-700/60 shadow-xl text-xs pointer-events-auto">
          {/* Debounced Node Search */}
          <div className="relative">
            <Search className="w-3.5 h-3.5 absolute left-2.5 top-2 text-slate-400" />
            <input
              type="text"
              placeholder="Search node ID or name..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="bg-slate-950 border border-slate-700 text-slate-200 text-xs pl-8 pr-2.5 py-1 rounded-lg focus:outline-none focus:border-cyan-500 w-44 font-sans"
            />
          </div>

          {/* Entity Type Filter */}
          <select
            value={filterEntityType}
            onChange={(e) => setFilterEntityType(e.target.value)}
            className="bg-slate-950 border border-slate-700 text-slate-200 text-xs px-2.5 py-1 rounded-lg focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Entity Types</option>
            <option value="Person">Persons</option>
            <option value="Phone">Phones</option>
            <option value="Vehicle">Vehicles</option>
            <option value="Location">Locations</option>
            <option value="Organization">Organizations</option>
            <option value="Account">Bank Accounts</option>
            <option value="Case">Cases</option>
            <option value="Event">Events</option>
          </select>

          {/* Relationship Type Filter */}
          <select
            value={filterRelType}
            onChange={(e) => setFilterRelType(e.target.value)}
            className="bg-slate-950 border border-slate-700 text-slate-200 text-xs px-2.5 py-1 rounded-lg focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Relationships</option>
            <option value="CALLED">CALLED</option>
            <option value="TRANSFERRED">TRANSFERRED</option>
            <option value="VISITED">VISITED</option>
            <option value="USED">USED</option>
            <option value="MET">MET</option>
            <option value="ASSOCIATED_WITH">ASSOCIATED_WITH</option>
            <option value="WORKED_FOR">WORKED_FOR</option>
            <option value="OWNED">OWNED</option>
            <option value="LOCATED_AT">LOCATED_AT</option>
            <option value="MENTIONED_IN">MENTIONED_IN</option>
            <option value="PART_OF_CASE">PART_OF_CASE</option>
          </select>

          {/* Community Filter */}
          <select
            value={filterCommunity}
            onChange={(e) => handleCommunityChange(e.target.value)}
            className="bg-slate-950 border border-slate-700 text-slate-200 text-xs px-2.5 py-1 rounded-lg focus:outline-none focus:border-cyan-500"
          >
            <option value="ALL">All Communities</option>
            <option value="Community_A">Community A (Port Logistics)</option>
            <option value="Community_B">Community B (Finance / Offshore)</option>
            <option value="Community_C">Community C (Haulage / Transport)</option>
            <option value="Community_D">Community D (Comms Relay)</option>
          </select>

          {/* Layout Selector */}
          <select
            value={activeLayout}
            onChange={(e) => setActiveLayout(e.target.value as any)}
            className="bg-slate-950 border border-slate-700 text-slate-200 text-xs px-2.5 py-1 rounded-lg focus:outline-none focus:border-cyan-500"
          >
            <option value="cose">CoSE Force-Directed</option>
            <option value="concentric">Concentric Centrality</option>
            <option value="circle">Circular Ring</option>
            <option value="breadthfirst">Hierarchical Tree</option>
          </select>

          {/* Shortest Path Toggle */}
          <button
            onClick={() => setShowPathTool(!showPathTool)}
            className={`px-2.5 py-1 rounded-lg text-xs font-medium flex items-center gap-1.5 transition-colors ${
              showPathTool
                ? 'bg-emerald-600 text-white shadow-md shadow-emerald-600/30'
                : 'bg-slate-800 hover:bg-slate-700 text-slate-300'
            }`}
          >
            <Route className="w-3.5 h-3.5" />
            <span>Shortest Path</span>
          </button>

          {/* Reset Graph */}
          <button
            onClick={handleReset}
            className="p-1.5 hover:bg-slate-800 rounded-lg text-slate-400 hover:text-slate-200 transition-colors"
            title="Reset Filters & Viewport"
          >
            <RefreshCw className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>

      {/* Expandable Shortest Path Panel */}
      {showPathTool && (
        <div className="absolute top-16 left-3 z-20 flex flex-wrap items-center gap-2 bg-slate-900/95 backdrop-blur-xl p-3 rounded-xl border border-emerald-500/40 shadow-2xl text-xs">
          <div className="flex items-center gap-1.5 font-mono">
            <span className="text-slate-400">Src:</span>
            <input
              type="text"
              value={pathSource}
              onChange={(e) => setPathSource(e.target.value)}
              placeholder="P001"
              className="bg-slate-950 border border-slate-700 text-slate-200 uppercase px-2 py-1 rounded w-20 text-xs font-mono focus:border-emerald-500 focus:outline-none"
            />
          </div>

          <div className="flex items-center gap-1.5 font-mono">
            <span className="text-slate-400">Tgt:</span>
            <input
              type="text"
              value={pathTarget}
              onChange={(e) => setPathTarget(e.target.value)}
              placeholder="P025"
              className="bg-slate-950 border border-slate-700 text-slate-200 uppercase px-2 py-1 rounded w-20 text-xs font-mono focus:border-emerald-500 focus:outline-none"
            />
          </div>

          <button
            onClick={handleTraceShortestPath}
            disabled={isTracingPath}
            className="px-3 py-1 bg-emerald-600 hover:bg-emerald-500 text-white font-medium rounded-lg text-xs shadow-md transition-colors"
          >
            {isTracingPath ? 'Tracing...' : 'Trace Path'}
          </button>

          {pathResultCount !== null && (
            <span className="text-[11px] font-mono text-emerald-400 ml-1">
              {pathResultCount > 0 ? `Found: ${pathResultCount} hops` : 'No path exists'}
            </span>
          )}
        </div>
      )}

      {/* Selected Node Floating Action Bar (Expand / Collapse) */}
      {activeSelectedNode && (
        <div className="absolute top-16 right-3 z-20 flex items-center gap-2 bg-slate-900/95 backdrop-blur-xl px-3.5 py-2 rounded-xl border border-cyan-500/40 shadow-2xl text-xs">
          <div className="flex items-center gap-2">
            <span className="w-2 h-2 rounded-full bg-cyan-400 animate-ping" />
            <span className="text-slate-300 font-mono font-medium">
              Selected: <strong className="text-cyan-400">{activeSelectedNode.id}</strong> ({activeSelectedNode.name || activeSelectedNode.label})
            </span>
          </div>

          <div className="h-4 w-px bg-slate-700 mx-1" />

          {/* Expand Button */}
          <button
            onClick={handleExpandNetwork}
            disabled={isExpanding}
            className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-cyan-600/20 hover:bg-cyan-600/30 text-cyan-300 border border-cyan-500/40 transition-colors font-mono"
            title="Fetch and inject 1st-level neighbors of this entity"
          >
            <PlusCircle className="w-3.5 h-3.5 text-cyan-400" />
            <span>{isExpanding ? 'Expanding...' : 'Expand Network'}</span>
          </button>

          {/* Collapse Button */}
          {expandedNodeIds.size > 0 && (
            <button
              onClick={handleCollapseNeighbors}
              className="flex items-center gap-1 px-2.5 py-1 rounded-lg bg-rose-500/20 hover:bg-rose-500/30 text-rose-300 border border-rose-500/40 transition-colors font-mono"
              title="Collapse expanded network to original view"
            >
              <MinusCircle className="w-3.5 h-3.5 text-rose-400" />
              <span>Collapse</span>
            </button>
          )}

          {/* Set as Path Source */}
          <button
            onClick={() => {
              setPathSource(activeSelectedNode.id);
              setShowPathTool(true);
            }}
            className="p-1 hover:bg-slate-800 rounded text-slate-400 hover:text-emerald-400"
            title="Set as Shortest Path Source"
          >
            <Route className="w-3.5 h-3.5" />
          </button>
        </div>
      )}

      {/* Floating Zoom & Fit Controls */}
      <div className="absolute bottom-4 right-4 z-20 flex flex-col gap-1 bg-slate-900/90 backdrop-blur-md p-1.5 rounded-xl border border-slate-700/60 shadow-xl">
        <button onClick={handleZoomIn} className="p-2 hover:bg-slate-800 text-slate-300 hover:text-cyan-400 rounded-lg" title="Zoom In">
          <ZoomIn className="w-4 h-4" />
        </button>
        <button onClick={handleZoomOut} className="p-2 hover:bg-slate-800 text-slate-300 hover:text-cyan-400 rounded-lg" title="Zoom Out">
          <ZoomOut className="w-4 h-4" />
        </button>
        <button onClick={handleFit} className="p-2 hover:bg-slate-800 text-slate-300 hover:text-cyan-400 rounded-lg" title="Fit to Viewport">
          <Maximize2 className="w-4 h-4" />
        </button>
      </div>

      {/* Graph Legend (All 8 Entity Types) */}
      <div className="absolute bottom-4 left-4 z-20 hidden md:flex items-center gap-2.5 bg-slate-900/90 backdrop-blur-md px-3 py-1.5 rounded-xl border border-slate-800/90 text-[10px] text-slate-400 font-mono shadow-xl">
        <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-full bg-blue-500 inline-block" /> Person</span>
        <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-sm bg-amber-500 inline-block" /> Phone</span>
        <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 bg-purple-500 inline-block" style={{ clipPath: 'polygon(50% 0%, 100% 25%, 100% 75%, 50% 100%, 0% 75%, 0% 25%)' }} /> Vehicle</span>
        <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 bg-emerald-500 inline-block rotate-45" /> Location</span>
        <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 bg-indigo-500 inline-block rounded-xs" /> Org</span>
        <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-sm bg-cyan-500 inline-block" /> Account</span>
        <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 rounded-sm bg-rose-500 inline-block" /> Case</span>
        <span className="flex items-center gap-1"><span className="w-2.5 h-2.5 bg-pink-500 inline-block" style={{ clipPath: 'polygon(50% 0%, 61% 35%, 98% 35%, 68% 57%, 79% 91%, 50% 70%, 21% 91%, 32% 57%, 2% 35%, 39% 35%)' }} /> Event</span>
      </div>

      {/* Cytoscape Canvas */}
      <div ref={containerRef} style={{ width: '100%', height }} />
    </div>
  );
};

