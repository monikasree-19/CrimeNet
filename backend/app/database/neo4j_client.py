import os
import logging
import networkx as nx
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "neo4j_pass")

# Node labels and their unique-id property
NODE_LABELS = ["Person", "Phone", "Vehicle", "Location", "Organization", "Account", "Case", "Event"]

# Relationship types used in the graph
RELATIONSHIP_TYPES = [
    "CALLED", "TRANSFERRED", "VISITED", "USED", "MET",
    "ASSOCIATED_WITH", "WORKED_FOR", "OWNED", "LOCATED_AT",
    "MENTIONED_IN", "PART_OF_CASE",
]


class GraphClient:
    """
    Unified Graph Engine: Neo4j driver when available, in-memory NetworkX fallback.
    """

    def __init__(self):
        self.driver = None
        self.is_neo4j_connected = False
        self.nx_graph = nx.MultiDiGraph()
        self._init_connection()
        self.hydrate_from_db()

    def hydrate_from_db(self, force: bool = False):
        """Auto-populate in-memory graph from SQL database."""
        if len(self.nx_graph) > 0 and not force:
            return
        try:
            from app.database.connection import SessionLocal
            from app.models.entities import Person, Phone, Vehicle, Location, Organization, BankAccount, Case
            from app.models.activities import GeneralEvent
            from app.models.intelligence import GraphEdgeRecord

            db = SessionLocal()
            try:
                for p in db.query(Person).all():
                    self.nx_graph.add_node(p.id, label="Person", name=f"{p.first_name} {p.last_name}", type="Person", community_id=p.community_id, network_importance=p.network_importance)
                for ph in db.query(Phone).all():
                    self.nx_graph.add_node(ph.id, label="Phone", name=ph.phone_number, type="Phone")
                for v in db.query(Vehicle).all():
                    self.nx_graph.add_node(v.id, label="Vehicle", name=f"{v.make} {v.model} ({v.license_plate})", type="Vehicle")
                for l in db.query(Location).all():
                    self.nx_graph.add_node(l.id, label="Location", name=l.name, type="Location")
                for o in db.query(Organization).all():
                    self.nx_graph.add_node(o.id, label="Organization", name=o.name, type="Organization")
                for a in db.query(BankAccount).all():
                    self.nx_graph.add_node(a.id, label="Account", name=f"{a.bank_name} ({a.account_number})", type="Account")
                for c in db.query(Case).all():
                    self.nx_graph.add_node(c.id, label="Case", name=c.title, type="Case")
                for ev in db.query(GeneralEvent).all():
                    self.nx_graph.add_node(ev.id, label="Event", name=ev.title, type="Event", timestamp=str(ev.timestamp) if ev.timestamp else None)

                for edge in db.query(GraphEdgeRecord).all():
                    self.nx_graph.add_edge(
                        edge.source_id,
                        edge.target_id,
                        key=edge.id,
                        id=edge.id,
                        type=edge.relationship,
                        confidence=edge.confidence,
                        source_file=edge.source_file,
                        source_record_id=edge.source_record_id,
                        timestamp=str(edge.timestamp) if edge.timestamp else None
                    )
            finally:
                db.close()
        except Exception as e:
            logger.debug(f"Hydration from DB skipped or failed: {e}")

    # ── Connection ────────────────────────────────────────────────

    def _init_connection(self):
        try:
            from neo4j import GraphDatabase
            self.driver = GraphDatabase.driver(
                NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD)
            )
            with self.driver.session() as session:
                session.run("RETURN 1 AS test")
            self.is_neo4j_connected = True
            logger.info(f"Connected to Neo4j at {NEO4J_URI}")
        except Exception as e:
            logger.warning(f"Neo4j unavailable ({e}). Using in-memory NetworkX engine.")
            self.is_neo4j_connected = False
            self.driver = None

    # ── Constraints & Indexes ─────────────────────────────────────

    def setup_constraints(self):
        """Create uniqueness constraints and indexes in Neo4j."""
        if not self.is_neo4j_connected or not self.driver:
            logger.info("Neo4j not connected — skipping constraint setup.")
            return

        with self.driver.session() as session:
            for label in NODE_LABELS:
                try:
                    constraint_name = f"unique_{label.lower()}_id"
                    session.run(
                        f"CREATE CONSTRAINT {constraint_name} IF NOT EXISTS "
                        f"FOR (n:{label}) REQUIRE n.id IS UNIQUE"
                    )
                    logger.info(f"Constraint: {constraint_name}")
                except Exception as e:
                    logger.warning(f"Constraint {label}: {e}")

                # Composite index on id + name for faster lookups
                try:
                    idx_name = f"idx_{label.lower()}_name"
                    session.run(
                        f"CREATE INDEX {idx_name} IF NOT EXISTS "
                        f"FOR (n:{label}) ON (n.name)"
                    )
                except Exception as e:
                    logger.debug(f"Index {label}.name: {e}")

            # Relationship property indexes for common queries
            for rel_type in RELATIONSHIP_TYPES:
                try:
                    idx_name = f"idx_rel_{rel_type.lower()}_timestamp"
                    session.run(
                        f"CREATE INDEX {idx_name} IF NOT EXISTS "
                        f"FOR ()-[r:{rel_type}]-() ON (r.timestamp)"
                    )
                except Exception as e:
                    logger.debug(f"Rel index {rel_type}: {e}")

        logger.info("Neo4j constraints and indexes configured.")

    # ── Health ────────────────────────────────────────────────────

    def check_health(self) -> dict:
        """Test Neo4j connectivity."""
        if not self.is_neo4j_connected or not self.driver:
            return {"status": "disconnected", "engine": "networkx_fallback"}
        try:
            with self.driver.session() as session:
                result = session.run("RETURN 1 AS ok")
                result.single()
            return {"status": "connected", "uri": NEO4J_URI}
        except Exception as e:
            logger.error(f"Neo4j health check failed: {e}")
            return {"status": "error", "detail": str(e)}

    # ── Node ops ──────────────────────────────────────────────────

    def add_node(self, node_id: str, label: str, properties: Optional[Dict[str, Any]] = None):
        props = properties or {}
        props["label"] = label
        props["id"] = node_id
        self.nx_graph.add_node(node_id, **props)

        if self.is_neo4j_connected and self.driver:
            try:
                with self.driver.session() as session:
                    safe_label = "".join(c for c in label if c.isalnum() or c == "_")
                    session.run(
                        f"MERGE (n:{safe_label} {{id: $id}}) SET n += $props",
                        id=node_id, props=props,
                    )
            except Exception as e:
                logger.error(f"Neo4j add_node error: {e}")

    def add_edge(self, source_id: str, target_id: str, rel_type: str, properties: Optional[Dict[str, Any]] = None):
        props = properties or {}
        props["type"] = rel_type
        self.nx_graph.add_edge(source_id, target_id, key=f"{rel_type}_{props.get('id', '')}", **props)

        if self.is_neo4j_connected and self.driver:
            try:
                with self.driver.session() as session:
                    safe_rel = "".join(c for c in rel_type if c.isalnum() or c == "_")
                    edge_id = props.get("id", f"{source_id}_{rel_type}_{target_id}")
                    session.run(
                        f"MATCH (a {{id: $source_id}}), (b {{id: $target_id}}) "
                        f"MERGE (a)-[r:{safe_rel} {{id: $edge_id}}]->(b) "
                        f"SET r += $props",
                        source_id=source_id, target_id=target_id, edge_id=edge_id, props=props,
                    )
            except Exception as e:
                logger.error(f"Neo4j add_edge error: {e}")

    # ── Query ops ─────────────────────────────────────────────────

    def get_node(self, node_id: str) -> Optional[Dict[str, Any]]:
        self.hydrate_from_db()
        if node_id in self.nx_graph.nodes:
            return {"id": node_id, **self.nx_graph.nodes[node_id]}
        return None

    def get_neighbors(self, node_id: str, depth: int = 1) -> Dict[str, Any]:
        self.hydrate_from_db()
        if node_id not in self.nx_graph.nodes:
            return {"nodes": [], "edges": []}

        sub_nodes = {node_id}
        current_layer = {node_id}
        for _ in range(depth):
            next_layer = set()
            for n in current_layer:
                for succ in self.nx_graph.successors(n):
                    next_layer.add(succ)
                for pred in self.nx_graph.predecessors(n):
                    next_layer.add(pred)
            sub_nodes.update(next_layer)
            current_layer = next_layer

        nodes_data = []
        for nid in sub_nodes:
            ndata = dict(self.nx_graph.nodes[nid])
            ndata["id"] = nid
            nodes_data.append(ndata)

        edges_data = []
        for u, v, k, edata in self.nx_graph.edges(sub_nodes, data=True, keys=True):
            if u in sub_nodes and v in sub_nodes:
                edge_dict = dict(edata)
                edge_dict["source"] = u
                edge_dict["target"] = v
                edge_dict["key"] = k
                if not edge_dict.get("id"):
                    edge_dict["id"] = k
                edges_data.append(edge_dict)

        return {"nodes": nodes_data, "edges": edges_data}

    def get_full_graph(self, limit_nodes: int = 200) -> Dict[str, Any]:
        self.hydrate_from_db()
        nodes_data = []
        selected_nodes = list(self.nx_graph.nodes)[:limit_nodes]
        for nid in selected_nodes:
            ndata = dict(self.nx_graph.nodes[nid])
            ndata["id"] = nid
            nodes_data.append(ndata)

        selected_set = set(selected_nodes)
        edges_data = []
        for u, v, k, edata in self.nx_graph.edges(selected_set, data=True, keys=True):
            if u in selected_set and v in selected_set:
                edge_dict = dict(edata)
                edge_dict["source"] = u
                edge_dict["target"] = v
                edge_dict["key"] = k
                if not edge_dict.get("id"):
                    edge_dict["id"] = k
                edges_data.append(edge_dict)

        return {"nodes": nodes_data, "edges": edges_data}

    def get_community_subgraph(self, member_node_ids: List[str]) -> Dict[str, Any]:
        self.hydrate_from_db()
        cset = set(member_node_ids)
        nodes_data = []
        for nid in cset:
            if nid in self.nx_graph.nodes:
                ndata = dict(self.nx_graph.nodes[nid])
                ndata["id"] = nid
                nodes_data.append(ndata)

        edges_data = []
        for u, v, k, edata in self.nx_graph.edges(cset, data=True, keys=True):
            if u in cset and v in cset:
                edge_dict = dict(edata)
                edge_dict["source"] = u
                edge_dict["target"] = v
                edge_dict["key"] = k
                if not edge_dict.get("id"):
                    edge_dict["id"] = k
                edges_data.append(edge_dict)

        return {"nodes": nodes_data, "edges": edges_data}

    def shortest_path(self, source_id: str, target_id: str) -> Optional[List[str]]:
        self.hydrate_from_db()
        try:
            u_graph = self.nx_graph.to_undirected()
            return nx.shortest_path(u_graph, source=source_id, target=target_id)
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return None

    def close(self):
        if self.driver:
            self.driver.close()


# ── Singleton ─────────────────────────────────────────────────────
_graph_client: Optional[GraphClient] = None


def get_graph_client() -> GraphClient:
    global _graph_client
    if _graph_client is None:
        _graph_client = GraphClient()
    return _graph_client


def check_neo4j_health() -> dict:
    """Module-level health check."""
    return get_graph_client().check_health()
