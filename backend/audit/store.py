"""Audit trail store and query interface."""

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from aws_integration.dynamo_mock import mock_dynamo

logger = logging.getLogger(__name__)


class AuditStore:
    """Stores and queries audit trail entries."""

    def __init__(self):
        self._table = mock_dynamo.table("audit-logs")

    def log_event(self, event_type: str, source: str, data: Dict[str, Any], severity: str = "INFO"):
        """Log an audit event."""
        entry = {
            "event_type": event_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "source": source,
            "severity": severity,
            "data": data,
        }
        self._table.put_item(entry)
        logger.debug("Audit log: [%s] %s from %s", severity, event_type, source)
        return entry

    def log_agent_decision(self, agent_name: str, decision: Dict):
        """Log an agent's decision to the audit trail."""
        return self.log_event(
            event_type="AGENT_DECISION",
            source=agent_name,
            data={
                "risk_score": decision.get("risk_score"),
                "explanation_preview": decision.get("explanation", "")[:200],
                "recommended_action_preview": decision.get("recommended_action", "")[:200],
                "processing_time_ms": decision.get("processing_time_ms"),
            },
            severity="INFO",
        )

    def log_governance_block(self, policy: str, description: str, agent_name: str = "system"):
        """Log a governance policy violation."""
        return self.log_event(
            event_type="GOVERNANCE_BLOCK",
            source=agent_name,
            data={"policy": policy, "description": description},
            severity="WARNING",
        )

    def log_crisis_simulation(self, simulation_id: str, summary: Dict):
        """Log a crisis simulation run."""
        return self.log_event(
            event_type="CRISIS_SIMULATION",
            source="orchestrator",
            data={"simulation_id": simulation_id, "summary_preview": str(summary)[:500]},
            severity="INFO",
        )

    def get_logs(
        self,
        event_type: Optional[str] = None,
        limit: int = 100,
    ) -> List[Dict]:
        """Query audit logs with optional filtering."""
        if event_type:
            return self._table.scan(limit=limit, filter_key="event_type", filter_value=event_type)
        return self._table.scan(limit=limit)

    def get_stats(self) -> Dict:
        """Get audit log statistics."""
        all_logs = self._table.scan(limit=10000)
        type_counts: Dict[str, int] = {}
        severity_counts: Dict[str, int] = {}
        for entry in all_logs:
            et = entry.get("event_type", "UNKNOWN")
            sv = entry.get("severity", "UNKNOWN")
            type_counts[et] = type_counts.get(et, 0) + 1
            severity_counts[sv] = severity_counts.get(sv, 0) + 1

        return {
            "total_entries": len(all_logs),
            "by_type": type_counts,
            "by_severity": severity_counts,
        }


audit_store = AuditStore()
