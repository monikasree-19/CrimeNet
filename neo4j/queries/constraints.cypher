// ═══════════════════════════════════════════════════════════════
// Criminal Network Analysis System — Neo4j Schema Setup
// Run once against the Neo4j database to create constraints/indexes.
// These are also applied programmatically via GraphClient.setup_constraints()
// ═══════════════════════════════════════════════════════════════

// ── Uniqueness Constraints ──────────────────────────────────────
CREATE CONSTRAINT unique_person_id IF NOT EXISTS FOR (n:Person) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT unique_phone_id IF NOT EXISTS FOR (n:Phone) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT unique_vehicle_id IF NOT EXISTS FOR (n:Vehicle) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT unique_location_id IF NOT EXISTS FOR (n:Location) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT unique_organization_id IF NOT EXISTS FOR (n:Organization) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT unique_account_id IF NOT EXISTS FOR (n:Account) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT unique_case_id IF NOT EXISTS FOR (n:Case) REQUIRE n.id IS UNIQUE;
CREATE CONSTRAINT unique_event_id IF NOT EXISTS FOR (n:Event) REQUIRE n.id IS UNIQUE;

// ── Node Property Indexes ───────────────────────────────────────
CREATE INDEX idx_person_name IF NOT EXISTS FOR (n:Person) ON (n.name);
CREATE INDEX idx_phone_name IF NOT EXISTS FOR (n:Phone) ON (n.name);
CREATE INDEX idx_vehicle_name IF NOT EXISTS FOR (n:Vehicle) ON (n.name);
CREATE INDEX idx_location_name IF NOT EXISTS FOR (n:Location) ON (n.name);
CREATE INDEX idx_organization_name IF NOT EXISTS FOR (n:Organization) ON (n.name);
CREATE INDEX idx_account_name IF NOT EXISTS FOR (n:Account) ON (n.name);
CREATE INDEX idx_case_name IF NOT EXISTS FOR (n:Case) ON (n.name);
CREATE INDEX idx_event_name IF NOT EXISTS FOR (n:Event) ON (n.name);

// ── Relationship Property Indexes ───────────────────────────────
CREATE INDEX idx_rel_called_timestamp IF NOT EXISTS FOR ()-[r:CALLED]-() ON (r.timestamp);
CREATE INDEX idx_rel_transferred_timestamp IF NOT EXISTS FOR ()-[r:TRANSFERRED]-() ON (r.timestamp);
CREATE INDEX idx_rel_visited_timestamp IF NOT EXISTS FOR ()-[r:VISITED]-() ON (r.timestamp);
CREATE INDEX idx_rel_used_timestamp IF NOT EXISTS FOR ()-[r:USED]-() ON (r.timestamp);
CREATE INDEX idx_rel_met_timestamp IF NOT EXISTS FOR ()-[r:MET]-() ON (r.timestamp);
CREATE INDEX idx_rel_associated_with_timestamp IF NOT EXISTS FOR ()-[r:ASSOCIATED_WITH]-() ON (r.timestamp);
CREATE INDEX idx_rel_worked_for_timestamp IF NOT EXISTS FOR ()-[r:WORKED_FOR]-() ON (r.timestamp);
CREATE INDEX idx_rel_owned_timestamp IF NOT EXISTS FOR ()-[r:OWNED]-() ON (r.timestamp);
CREATE INDEX idx_rel_located_at_timestamp IF NOT EXISTS FOR ()-[r:LOCATED_AT]-() ON (r.timestamp);
CREATE INDEX idx_rel_mentioned_in_timestamp IF NOT EXISTS FOR ()-[r:MENTIONED_IN]-() ON (r.timestamp);
CREATE INDEX idx_rel_part_of_case_timestamp IF NOT EXISTS FOR ()-[r:PART_OF_CASE]-() ON (r.timestamp);
