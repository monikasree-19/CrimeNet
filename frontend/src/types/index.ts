export interface User {
  id: string;
  username: string;
  full_name: string;
  role: 'ADMIN' | 'INVESTIGATOR' | 'ANALYST' | 'VIEWER';
}

export interface DashboardMetrics {
  active_cases: number;
  total_persons: number;
  network_connections: number;
  communities_count: number;
  active_alerts: number;
  anomalies_count: number;
  notice: string;
}

export interface DashboardData {
  metrics: DashboardMetrics;
  charts: {
    entity_distribution: Array<{ name: string; count: number; fill: string }>;
    alert_distribution: Array<{ name: string; value: number; color: string }>;
    community_distribution: Array<{ name: string; members: number; connections: number }>;
    importance_ranking: Array<{ id: string; name: string; importance: number; community: string; degree: number; betweenness: number }>;
    activity_trend: Array<{ date: string; calls: number; transactions: number; surveillance: number }>;
  };
}

export interface GraphNode {
  id: string;
  label: string; // Person, Phone, Vehicle, Location, Organization, Account, Case
  name?: string;
  type?: string;
  community_id?: string;
  network_importance?: number;
  [key: string]: any;
}

export interface GraphEdge {
  id?: string;
  source: string;
  target: string;
  type: string;
  confidence?: number;
  source_record_id?: string;
  source_file?: string;
  [key: string]: any;
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface PersonDetail {
  id: string;
  first_name: string;
  last_name: string;
  full_name: string;
  alias?: string;
  date_of_birth?: string;
  national_id?: string;
  occupation?: string;
  address?: string;
  community_id?: string;
  network_importance: number;
  degree_centrality: number;
  betweenness_centrality: number;
  pagerank: number;
  activity_score: number;
  review_status: string;
  notes?: string;
  counts: {
    connections: number;
    cases: number;
    vehicles: number;
    locations: number;
    communications: number;
    transactions: number;
    alerts: number;
  };
}

export interface TimelineEvent {
  id: string;
  timestamp: string;
  formatted_date: string;
  title: string;
  event_type: string;
  description: string;
  related_entity_id?: string;
  related_entity_type?: string;
  location_name?: string;
  source_file?: string;
  source_record_id?: string;
  confidence: number;
}

export interface CaseSummary {
  id: string;
  title: string;
  status: string;
  priority: string;
  lead_investigator: string;
  created_date: string;
  entities_count: number;
  alerts_count: number;
}

export interface CaseDetail {
  id: string;
  title: string;
  description?: string;
  status: string;
  priority: string;
  lead_investigator: string;
  created_date: string;
  associated_entities: Array<{ id: string; type: string; name: string; role: string }>;
  alerts: Array<{ id: string; entity_id: string; alert_type: string; severity: string; confidence: number; status: string; explanation: string }>;
  timeline: TimelineEvent[];
  subgraph?: GraphData;
}

export interface AlertItem {
  id: string;
  entity_type: string;
  entity_id: string;
  entity_name: string;
  case_id?: string;
  alert_type: string;
  category?: string;
  canonical_category?: string;
  severity: 'HIGH' | 'MEDIUM' | 'LOW';
  confidence: number;
  status: 'NEW' | 'UNDER REVIEW' | 'RESOLVED';
  explanation: string;
  source_file?: string;
  source_evidence_id?: string;
  created_at: string;
  potential_anomaly_indicator?: string;
}

export interface LinkedEvidenceItem {
  evidence_id: string;
  evidence_type: string;
  timestamp: string;
  source_file: string;
  confidence: number;
  summary: string;
  details: Record<string, any>;
}

export interface RelatedEntitySummary {
  id: string;
  name: string;
  type: string;
}

export interface AlertDetail extends AlertItem {
  canonical_category: string;
  related_entities: (string | RelatedEntitySummary)[];
  linked_evidence: LinkedEvidenceItem[];
  model_name?: string;
  detection_type?: string;
  potential_anomaly_indicator: string;
}

export interface AnomalyDetectionResultItem {
  entity_id: string;
  entity_name: string;
  anomaly_score: number;
  confidence: number;
  anomaly_category: string;
  explanation: string;
  features_analyzed: Record<string, number>;
}

export interface AnomalyDetectionResponse {
  detection_timestamp: string;
  algorithm: string;
  total_entities_evaluated: number;
  potential_anomalies_detected: number;
  features_evaluated: string[];
  anomalies: AnomalyDetectionResultItem[];
  decision_support_notice: string;
}

export interface CommunityMemberDetail {
  id: string;
  name: string;
  label: string;
  network_importance: number;
  degree_centrality: number;
  betweenness_centrality: number;
  pagerank: number;
  activity_score: number;
  is_hub: boolean;
  is_bridge: boolean;
}

export interface CommunityItem {
  community_id: string;
  name: string;
  entity_count: number;
  internal_connections: number;
  connections_count: number;
  members: string[];
  member_details?: CommunityMemberDetail[];
  hub_node?: string;
  important_nodes?: string[];
  bridge_nodes: string[];
}

export interface CentralityRankItem {
  entity_id: string;
  name: string;
  label: string;
  rank: number;
  degree_centrality: number;
  betweenness_centrality: number;
  pagerank: number;
  activity_score: number;
  network_importance: number;
  normalized_degree?: number;
  normalized_betweenness?: number;
  normalized_pagerank?: number;
  normalized_activity?: number;
}

export interface SearchResultItem {
  id: string;
  type: string;
  title: string;
  subtitle?: string;
  badge?: string;
  url: string;
}
