import logging
import networkx as nx
from typing import Dict, Any, List, Tuple
from app.database.neo4j_client import get_graph_client

logger = logging.getLogger(__name__)


class GraphAnalytics:
    def __init__(self):
        self.client = get_graph_client()

    def get_simple_undirected_graph(self) -> nx.Graph:
        """Create a simple undirected graph for centrality & community algorithms."""
        G = nx.Graph()
        for nid, attrs in self.client.nx_graph.nodes(data=True):
            G.add_node(nid, **attrs)

        for u, v, data in self.client.nx_graph.edges(data=True):
            if G.has_edge(u, v):
                # accumulate weight
                G[u][v]["weight"] = G[u][v].get("weight", 1.0) + 1.0
            else:
                G.add_edge(u, v, weight=1.0)
        return G

    def compute_centralities(self) -> Dict[str, Dict[str, Any]]:
        G = self.get_simple_undirected_graph()
        if len(G) == 0:
            return {}

        degree_dict = nx.degree_centrality(G)
        try:
            betweenness_dict = nx.betweenness_centrality(G, normalized=True)
        except Exception:
            betweenness_dict = {n: 0.0 for n in G.nodes}

        try:
            pagerank_dict = nx.pagerank(G, max_iter=200)
        except Exception:
            pagerank_dict = {n: 1.0 / max(len(G), 1) for n in G.nodes}

        # Activity calculation based on outgoing and incoming interactions
        activity_dict = {}
        for nid in G.nodes:
            out_deg = self.client.nx_graph.out_degree(nid) if nid in self.client.nx_graph else 0
            in_deg = self.client.nx_graph.in_degree(nid) if nid in self.client.nx_graph else 0
            activity_dict[nid] = float(out_deg + in_deg)

        # Relative-max scaling terms so all 4 dimensions operate on an aligned [0, 1] basis
        max_deg = max(degree_dict.values()) if degree_dict else 1.0
        max_btw = max(betweenness_dict.values()) if betweenness_dict else 1.0
        max_pr = max(pagerank_dict.values()) if pagerank_dict else 1.0
        max_act = max(activity_dict.values()) if activity_dict else 1.0

        if max_deg <= 0: max_deg = 1.0
        if max_btw <= 0: max_btw = 1.0
        if max_pr <= 0: max_pr = 1.0
        if max_act <= 0: max_act = 1.0

        results = {}
        for nid in G.nodes:
            deg = degree_dict.get(nid, 0.0)
            btw = betweenness_dict.get(nid, 0.0)
            pr = pagerank_dict.get(nid, 0.0)
            act_raw = activity_dict.get(nid, 0.0)

            # Apply square-root scaling to adjust for power-law / heavy-tailed graph distributions
            import math
            norm_deg = min(1.0, math.sqrt(deg / max_deg)) if max_deg > 0 else 0.0
            norm_btw = min(1.0, math.sqrt(btw / max_btw)) if max_btw > 0 else 0.0
            norm_pr = min(1.0, math.sqrt(pr / max_pr)) if max_pr > 0 else 0.0
            norm_act = min(1.0, math.sqrt(act_raw / max_act)) if max_act > 0 else 0.0

            # Composite Network Importance Score:
            # 0.30 * Degree + 0.35 * Betweenness + 0.20 * PageRank + 0.15 * Activity
            # Never label this a criminal score — strictly "Network Importance"
            network_importance = (
                0.30 * norm_deg +
                0.35 * norm_btw +
                0.20 * norm_pr +
                0.15 * norm_act
            )
            # Bound score between 0.05 and 0.98
            network_importance = round(min(0.98, max(0.05, network_importance)), 4)

            node_data = self.client.nx_graph.nodes.get(nid, {})
            results[nid] = {
                "entity_id": nid,
                "name": node_data.get("name", nid),
                "label": node_data.get("label", "Entity"),
                "degree_centrality": round(deg, 4),
                "betweenness_centrality": round(btw, 4),
                "pagerank": round(pr, 4),
                "activity_score": round(norm_act, 4),
                "raw_activity": int(act_raw),
                "normalized_degree": round(norm_deg, 4),
                "normalized_betweenness": round(norm_btw, 4),
                "normalized_pagerank": round(norm_pr, 4),
                "normalized_activity": round(norm_act, 4),
                "network_importance": network_importance
            }

        return results

    def detect_communities(self) -> List[Dict[str, Any]]:
        G = self.get_simple_undirected_graph()
        if len(G) == 0:
            return []

        try:
            # Use Louvain community detection
            import networkx.algorithms.community as nx_comm
            communities_sets = nx_comm.louvain_communities(G, seed=42)
        except Exception:
            try:
                import networkx.algorithms.community as nx_comm
                communities_sets = nx_comm.greedy_modularity_communities(G)
            except Exception:
                communities_sets = [set(G.nodes)]

        centralities = self.compute_centralities()

        # Sort community sets by size descending so prominent operational clusters appear first
        communities_sets = sorted(communities_sets, key=lambda s: len(s), reverse=True)

        # Identify bridge nodes: nodes with connections leading outside their community
        node_to_comm = {}
        for idx, cset in enumerate(communities_sets):
            comm_id = f"Community_{chr(65 + idx)}" if idx < 26 else f"Community_{idx + 1}"
            for n in cset:
                node_to_comm[n] = comm_id

        bridge_nodes_set = set()
        for u, v in G.edges():
            cu = node_to_comm.get(u)
            cv = node_to_comm.get(v)
            if cu and cv and cu != cv:
                bridge_nodes_set.add(u)
                bridge_nodes_set.add(v)

        # Predefined cluster sector tags for intelligence operational context
        cluster_sectors = {
            0: "Port Operations & Freight Logistics",
            1: "Offshore Financial Services & Accounts",
            2: "Tactical Transit & Fleet Logistics",
            3: "Encrypted Comms & Signals Intercepts",
            4: "Counter-Surveillance & Safehouses",
            5: "Corporate Shell Holdings",
            6: "Regional Distribution Network",
            7: "Front Operations & Smuggling Routes",
        }

        result_communities = []
        for idx, cset in enumerate(communities_sets):
            comm_id = f"Community_{chr(65 + idx)}" if idx < 26 else f"Community_{idx + 1}"
            members_list = sorted(list(cset))
            
            # Sort members by Network Importance
            sorted_members = sorted(
                members_list,
                key=lambda m: centralities.get(m, {}).get("network_importance", 0.0),
                reverse=True
            )
            hub_node = sorted_members[0] if sorted_members else None
            important_nodes = sorted_members[:5]

            comm_bridges = [n for n in members_list if n in bridge_nodes_set]

            # Calculate total internal connections
            sub = G.subgraph(cset)
            internal_edge_count = sub.number_of_edges()

            # Detailed member metadata for instant table rendering in UI
            member_details = []
            for m in sorted_members:
                node_data = self.client.nx_graph.nodes.get(m, {})
                m_cents = centralities.get(m, {})
                member_details.append({
                    "id": m,
                    "name": node_data.get("name", m),
                    "label": node_data.get("label", "Entity"),
                    "network_importance": m_cents.get("network_importance", 0.05),
                    "degree_centrality": m_cents.get("degree_centrality", 0.0),
                    "betweenness_centrality": m_cents.get("betweenness_centrality", 0.0),
                    "pagerank": m_cents.get("pagerank", 0.0),
                    "activity_score": m_cents.get("activity_score", 0.0),
                    "is_hub": m == hub_node,
                    "is_bridge": m in bridge_nodes_set
                })

            cluster_title = cluster_sectors.get(idx, f"Synthetic Intelligence Cluster {chr(65 + (idx % 26))}")

            result_communities.append({
                "community_id": comm_id,
                "name": f"{comm_id}: {cluster_title}",
                "entity_count": len(members_list),
                "internal_connections": internal_edge_count,
                "connections_count": internal_edge_count,  # backward compatibility
                "members": members_list,
                "member_details": member_details,
                "hub_node": hub_node,
                "important_nodes": important_nodes,
                "bridge_nodes": comm_bridges
            })

        return result_communities


_analytics_instance = None


def get_graph_analytics() -> GraphAnalytics:
    global _analytics_instance
    if _analytics_instance is None:
        _analytics_instance = GraphAnalytics()
    return _analytics_instance
