from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, Any, List, Optional

from app.database.connection import get_db
from app.database.neo4j_client import get_graph_client
from app.graph.analytics import get_graph_analytics
from app.models.entities import Person
from app.models.intelligence import AuditLog
from app.models.user import User
from app.auth.security import get_current_user

router = APIRouter(prefix="/network", tags=["Graph & Network Analytics"])


@router.get("/full", response_model=Dict[str, Any])
def get_full_graph(limit: int = Query(180, ge=20, le=400)):
    graph_client = get_graph_client()
    return graph_client.get_full_graph(limit_nodes=limit)


@router.get("/communities", response_model=List[Dict[str, Any]])
def get_communities():
    analytics = get_graph_analytics()
    return analytics.detect_communities()


@router.get("/communities/{community_id}/graph", response_model=Dict[str, Any])
@router.get("/community/{community_id}/graph", response_model=Dict[str, Any])
def get_community_graph(community_id: str):
    analytics = get_graph_analytics()
    graph_client = get_graph_client()
    communities = analytics.detect_communities()
    matched = None
    for comm in communities:
        if comm.get("community_id", "").lower() == community_id.lower():
            matched = comm
            break
    if not matched:
        raise HTTPException(status_code=404, detail=f"Community {community_id} not found")

    subgraph = graph_client.get_community_subgraph(matched.get("members", []))
    return {
        "community_id": matched["community_id"],
        "name": matched["name"],
        "entity_count": len(subgraph["nodes"]),
        "internal_connections": len(subgraph["edges"]),
        "nodes": subgraph["nodes"],
        "edges": subgraph["edges"],
        "hub_node": matched.get("hub_node"),
        "important_nodes": matched.get("important_nodes", []),
        "bridge_nodes": matched.get("bridge_nodes", []),
    }


@router.get("/centrality")
def get_centralities(
    entity_type: Optional[str] = Query(None, description="Filter by entity type/label, e.g. Person"),
    ranked: bool = Query(False, description="Return as sorted array with rank numbers"),
    limit: Optional[int] = Query(None, description="Limit result count")
):
    analytics = get_graph_analytics()
    centralities = analytics.compute_centralities()

    sorted_items = sorted(
        centralities.values(),
        key=lambda x: x.get("network_importance", 0.0),
        reverse=True
    )
    for idx, item in enumerate(sorted_items):
        item["rank"] = idx + 1

    if entity_type and entity_type.lower() != "all":
        sorted_items = [x for x in sorted_items if x.get("label", "").lower() == entity_type.lower()]
        for s_idx, item in enumerate(sorted_items):
            item["type_rank"] = s_idx + 1

    if limit:
        sorted_items = sorted_items[:limit]

    if ranked:
        return sorted_items

    return centralities


@router.get("/shortest-path", response_model=Dict[str, Any])
def get_shortest_path(source: str = Query(...), target: str = Query(...)):
    graph_client = get_graph_client()
    path = graph_client.shortest_path(source, target)
    if not path:
        return {
            "source": source,
            "target": target,
            "path_exists": False,
            "path": [],
            "message": f"No observed path found connecting {source} and {target}"
        }

    return {
        "source": source,
        "target": target,
        "path_exists": True,
        "path": path,
        "length": len(path) - 1,
        "nodes": path
    }


@router.get("/{entity_id}", response_model=Dict[str, Any])
def get_entity_subnetwork(
    entity_id: str,
    depth: int = Query(1, ge=1, le=3),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    graph_client = get_graph_client()
    data = graph_client.get_neighbors(entity_id, depth=depth)

    # Log to audit
    role_str = current_user.role.value if hasattr(current_user.role, 'value') else str(current_user.role)
    audit = AuditLog(
        username=current_user.username,
        role=role_str,
        action="Graph Query",
        resource=f"Graph:{entity_id}",
        status="SUCCESS",
        details=f"Subnetwork query depth={depth}, found {len(data.get('nodes', []))} nodes"
    )
    db.add(audit)
    db.commit()

    return data


@router.post("/subgraph", response_model=Dict[str, Any])
def post_entity_subnetwork(
    payload: Dict[str, Any],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    entity_id = payload.get("entity_id", "P001")
    depth = int(payload.get("depth", 1))
    return get_entity_subnetwork(entity_id=entity_id, depth=depth, current_user=current_user, db=db)


@router.get("/{entity_id}/communities", response_model=Dict[str, Any])
def get_entity_community(entity_id: str):
    analytics = get_graph_analytics()
    communities = analytics.detect_communities()
    for comm in communities:
        if entity_id in comm.get("members", []):
            return {
                "entity_id": entity_id,
                "community": comm
            }
    return {
        "entity_id": entity_id,
        "community": {
            "community_id": "UNASSIGNED",
            "name": "Community Unassigned",
            "members": [entity_id],
            "entity_count": 1,
            "internal_connections": 0,
            "connections_count": 0,
            "hub_node": entity_id,
            "important_nodes": [entity_id],
            "bridge_nodes": []
        }
    }


@router.get("/{entity_id}/centrality", response_model=Dict[str, Any])
def get_entity_centrality(entity_id: str):
    analytics = get_graph_analytics()
    centralities = analytics.compute_centralities()
    sorted_keys = sorted(
        centralities.keys(),
        key=lambda k: centralities[k].get("network_importance", 0.0),
        reverse=True
    )

    if entity_id in centralities:
        rank = sorted_keys.index(entity_id) + 1
        metrics = dict(centralities[entity_id])
        metrics["rank"] = rank
        metrics["total_entities"] = len(sorted_keys)
        return {
            "entity_id": entity_id,
            "name": metrics.get("name", entity_id),
            "label": metrics.get("label", "Entity"),
            "rank": rank,
            "total_entities": len(sorted_keys),
            "metrics": metrics
        }
    return {
        "entity_id": entity_id,
        "name": entity_id,
        "label": "Entity",
        "rank": None,
        "total_entities": len(sorted_keys),
        "metrics": {
            "degree_centrality": 0.0,
            "betweenness_centrality": 0.0,
            "pagerank": 0.0,
            "activity_score": 0.0,
            "network_importance": 0.0
        }
    }

