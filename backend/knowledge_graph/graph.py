"""In-memory knowledge graph for entity relationships."""

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set

logger = logging.getLogger(__name__)


class Entity:
    """A node in the knowledge graph."""

    def __init__(self, entity_type: str, entity_id: str, properties: Dict[str, Any] = None):
        self.entity_type = entity_type
        self.entity_id = entity_id
        self.properties = properties or {}
        self.created_at = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> Dict:
        return {
            "type": self.entity_type,
            "id": self.entity_id,
            "properties": self.properties,
            "created_at": self.created_at,
        }


class Relationship:
    """An edge in the knowledge graph."""

    def __init__(self, source_id: str, target_id: str, rel_type: str, properties: Dict = None):
        self.source_id = source_id
        self.target_id = target_id
        self.rel_type = rel_type
        self.properties = properties or {}
        self.created_at = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> Dict:
        return {
            "source": self.source_id,
            "target": self.target_id,
            "type": self.rel_type,
            "properties": self.properties,
        }


class KnowledgeGraph:
    """In-memory entity-relationship graph."""

    def __init__(self):
        self._entities: Dict[str, Entity] = {}
        self._relationships: List[Relationship] = []
        self._adjacency: Dict[str, Set[str]] = {}

    def add_entity(self, entity_type: str, entity_id: str, properties: Dict = None) -> Entity:
        if entity_id not in self._entities:
            entity = Entity(entity_type, entity_id, properties)
            self._entities[entity_id] = entity
            self._adjacency[entity_id] = set()
            logger.debug("KG entity added: %s (%s)", entity_id, entity_type)
        else:
            # Update properties
            self._entities[entity_id].properties.update(properties or {})
        return self._entities[entity_id]

    def add_relationship(self, source_id: str, target_id: str, rel_type: str, properties: Dict = None):
        rel = Relationship(source_id, target_id, rel_type, properties)
        self._relationships.append(rel)
        if source_id in self._adjacency:
            self._adjacency[source_id].add(target_id)
        if target_id in self._adjacency:
            self._adjacency[target_id].add(source_id)
        logger.debug("KG relationship: %s -[%s]-> %s", source_id, rel_type, target_id)

    def get_entity(self, entity_id: str) -> Optional[Entity]:
        return self._entities.get(entity_id)

    def get_related(self, entity_id: str) -> List[Entity]:
        if entity_id not in self._adjacency:
            return []
        return [self._entities[eid] for eid in self._adjacency[entity_id] if eid in self._entities]

    def ingest_event(self, event: Dict):
        """Automatically extract and link entities from a structured event."""
        event_id = event.get("event_id", "unknown")
        event_type = event.get("event_type", "UNKNOWN")

        # Create a RiskEvent entity
        risk_entity = self.add_entity("RiskEvent", event_id, {
            "type": event_type,
            "severity": event.get("severity", "UNKNOWN"),
            "timestamp": event.get("timestamp"),
        })

        # Extract and link domain entities
        if "product" in event:
            p = event["product"]
            prod = self.add_entity("Product", p["id"], {"name": p["name"], "category": p.get("category")})
            self.add_relationship(event_id, p["id"], "AFFECTS_PRODUCT")

        if "store" in event:
            s = event["store"]
            store = self.add_entity("Store", s["id"], {"name": s["name"], "region": s.get("region")})
            self.add_relationship(event_id, s["id"], "AFFECTS_STORE")

        if "customer" in event:
            c = event["customer"]
            cust = self.add_entity("Customer", c["id"], {"name": c["name"], "segment": c.get("segment")})
            self.add_relationship(event_id, c["id"], "AFFECTS_CUSTOMER")

        if "account" in event:
            a = event["account"]
            acct = self.add_entity("Transaction", a["id"], {"type": a["type"], "holder": a["holder"]})
            self.add_relationship(event_id, a["id"], "INVOLVES_ACCOUNT")

        # Cross-link store ↔ product if both present
        if "product" in event and "store" in event:
            self.add_relationship(event["store"]["id"], event["product"]["id"], "STOCKS")

    def get_summary(self) -> Dict:
        type_counts: Dict[str, int] = {}
        for e in self._entities.values():
            type_counts[e.entity_type] = type_counts.get(e.entity_type, 0) + 1
        return {
            "total_entities": len(self._entities),
            "total_relationships": len(self._relationships),
            "entity_types": type_counts,
        }

    def to_dict(self) -> Dict:
        return {
            "entities": [e.to_dict() for e in self._entities.values()],
            "relationships": [r.to_dict() for r in self._relationships],
            "summary": self.get_summary(),
        }


# Singleton
knowledge_graph = KnowledgeGraph()
