// ============================================================
// AI-Powered Criminal Network Analysis System — Neo4j Cypher Queries
// ============================================================

// 1. Constraints & Indexes
CREATE CONSTRAINT unique_person_id IF NOT EXISTS FOR (p:Person) REQUIRE p.id IS UNIQUE;
CREATE CONSTRAINT unique_phone_id IF NOT EXISTS FOR (ph:Phone) REQUIRE ph.id IS UNIQUE;
CREATE CONSTRAINT unique_vehicle_id IF NOT EXISTS FOR (v:Vehicle) REQUIRE v.id IS UNIQUE;
CREATE CONSTRAINT unique_location_id IF NOT EXISTS FOR (l:Location) REQUIRE l.id IS UNIQUE;
CREATE CONSTRAINT unique_case_id IF NOT EXISTS FOR (c:Case) REQUIRE c.id IS UNIQUE;
CREATE CONSTRAINT unique_account_id IF NOT EXISTS FOR (a:Account) REQUIRE a.id IS UNIQUE;
CREATE CONSTRAINT unique_org_id IF NOT EXISTS FOR (o:Organization) REQUIRE o.id IS UNIQUE;

// 2. Find High Betweenness Bridge Nodes Connecting Communities
MATCH (a:Person)-[r]-(b:Person)
WHERE a.community_id <> b.community_id
RETURN a.id AS BridgeNode1, a.community_id AS Comm1, b.id AS BridgeNode2, b.community_id AS Comm2, type(r) AS Relationship;

// 3. Trace Shortest Path Between Suspected Hub Nodes
MATCH (start:Person {id: 'P014'}), (end:Person {id: 'P001'}),
      p = shortestPath((start)-[*]-(end))
RETURN p;

// 4. Retrieve Flagship Demo Case (CASE-2026-001) Subgraph
MATCH (c:Case {id: 'CASE-2026-001'})<-[r]-(n)
RETURN c, r, n;

// 5. Expand Second-Degree Neighbors for Selected Entity
MATCH (p:Person {id: 'P014'})-[r1]-(n1)-[r2]-(n2)
RETURN p, r1, n1, r2, n2 LIMIT 50;
