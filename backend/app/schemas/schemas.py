from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict, Any
from datetime import datetime


# --- Auth Schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    role: str
    full_name: str


class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None


class LoginRequest(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    username: str
    full_name: str
    role: str
    is_active: bool
    last_login: Optional[datetime] = None


# --- Dashboard Stats Schemas ---
class DashboardStats(BaseModel):
    active_cases: int
    total_persons: int
    network_connections: int
    communities_count: int
    active_alerts: int
    anomalies_count: int
    demo_environment: bool = True
    notice: str = "DEMO ENVIRONMENT — SYNTHETIC DATA"


# --- Graph Schemas ---
class GraphNodeSchema(BaseModel):
    id: str
    label: str # Person, Phone, Vehicle, Location, Organization, Account, Case
    name: Optional[str] = None
    type: Optional[str] = None
    community_id: Optional[str] = None
    network_importance: Optional[float] = 0.0
    properties: Dict[str, Any] = Field(default_factory=dict)


class GraphEdgeSchema(BaseModel):
    id: Optional[str] = None
    source: str
    target: str
    type: str # CALLED, TRANSFERRED, VISITED, USED, MET, ASSOCIATED_WITH, etc.
    confidence: float = 0.95
    source_record_id: Optional[str] = None
    source_file: Optional[str] = None
    properties: Dict[str, Any] = Field(default_factory=dict)


class GraphData(BaseModel):
    nodes: List[GraphNodeSchema]
    edges: List[GraphEdgeSchema]


# --- Person Schemas ---
class PersonSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    first_name: str
    last_name: str
    full_name: str
    alias: Optional[str] = None
    occupation: Optional[str] = None
    community_id: Optional[str] = None
    network_importance: float
    review_status: str


class PersonDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    first_name: str
    last_name: str
    full_name: str
    alias: Optional[str] = None
    date_of_birth: Optional[str] = None
    national_id: Optional[str] = None
    occupation: Optional[str] = None
    address: Optional[str] = None
    community_id: Optional[str] = None
    network_importance: float
    degree_centrality: float
    betweenness_centrality: float
    pagerank: float
    activity_score: float
    review_status: str
    notes: Optional[str] = None
    connections_count: int = 0
    cases_count: int = 0
    vehicles_count: int = 0
    locations_count: int = 0
    alerts_count: int = 0


class TimelineEventSchema(BaseModel):
    id: str
    timestamp: datetime
    formatted_date: str
    title: str
    event_type: str
    description: str
    related_entity_id: Optional[str] = None
    related_entity_type: Optional[str] = None
    location_name: Optional[str] = None
    source_file: Optional[str] = None
    source_record_id: Optional[str] = None
    confidence: float = 0.95


class RelationshipDetailSchema(BaseModel):
    edge_id: str
    source_id: str
    target_id: str
    relationship_type: str
    target_name: str
    target_type: str
    direction: str
    confidence: float
    source_file: str
    source_record_id: Optional[str] = None
    timestamp: Optional[datetime] = None


# --- Case Schemas ---
class CaseSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    status: str
    priority: str
    lead_investigator: str
    created_date: datetime
    entities_count: int = 0
    alerts_count: int = 0


class CaseDetail(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    title: str
    description: Optional[str] = None
    status: str
    priority: str
    lead_investigator: str
    created_date: datetime
    associated_entities: List[Dict[str, Any]] = Field(default_factory=list)
    alerts: List[Dict[str, Any]] = Field(default_factory=list)
    timeline: List[TimelineEventSchema] = Field(default_factory=list)
    subgraph: Optional[GraphData] = None


# --- Alert Schemas ---
class AlertSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    entity_type: str
    entity_id: str
    entity_name: Optional[str] = None
    case_id: Optional[str] = None
    alert_type: str
    severity: str
    confidence: float
    status: str
    explanation: str
    source_evidence_id: Optional[str] = None
    created_at: datetime


class AlertUpdateStatusRequest(BaseModel):
    status: str


# --- AI Assistant Schemas ---
class AIQueryRequest(BaseModel):
    question: str
    entity_id: Optional[str] = None
    case_id: Optional[str] = None


class AIQueryResponse(BaseModel):
    answer: str
    grounded_entities: List[str]
    evidence_citations: List[str]
    disclaimer: str = (
        "ANALYTICAL DECISION SUPPORT ONLY — All conclusions are synthetic indicators "
        "and require thorough investigator review. Do not interpret as automated guilt."
    )


# --- Reports Schemas ---
class ReportGenerateRequest(BaseModel):
    entity_id: Optional[str] = None
    case_id: Optional[str] = None
    title: Optional[str] = None
    include_ai_summary: bool = True


class ReportResponse(BaseModel):
    id: str
    title: str
    generated_by: str
    generated_at: datetime
    content: Dict[str, Any]


# --- Search Schemas ---
class SearchResultItem(BaseModel):
    id: str
    type: str
    title: str
    subtitle: Optional[str] = None
    badge: Optional[str] = None
    url: str


class GlobalSearchResponse(BaseModel):
    query: str
    results: List[SearchResultItem]
    total_matches: int


# --- Audit Schemas ---
class AuditLogSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    timestamp: datetime
    username: str
    role: str
    action: str
    resource: Optional[str] = None
    status: str
    ip_address: str
    details: Optional[str] = None


# --- Ingestion & NLP Schemas ---
class NEREntitySchema(BaseModel):
    text: str
    label: str
    start_char: int
    end_char: int
    confidence: float
    resolved_id: Optional[str] = None
    resolved_name: Optional[str] = None
    resolution_status: str
    source_document: Optional[str] = None
    normalized_text: Optional[str] = None
    similarity_score: Optional[float] = None
    candidate_matches: Optional[List[Dict[str, Any]]] = None
    requires_review: bool = False
    review_warning: Optional[str] = None


class ExtractedRelationSchema(BaseModel):
    relationship: str
    source_text: str
    source_label: str
    source_id: Optional[str] = None
    target_text: str
    target_label: str
    target_id: Optional[str] = None
    sentence_snippet: str
    confidence: float
    source_document: Optional[str] = None


class IngestionPreviewResponse(BaseModel):
    filename: str
    file_type: str
    status: str
    raw_text_snippet: str
    extracted_entities: List[NEREntitySchema]
    extracted_relationships: List[ExtractedRelationSchema]
    steps: List[Dict[str, str]]
    possible_matches_count: int = 0
    exact_matches_count: int = 0
    new_entities_count: int = 0
    decision_support_note: str = (
        "DECISION SUPPORT — Extracted entities flagged as 'Possible Entity Match' "
        "require human investigator review. Automated silent merging is disabled."
    )
