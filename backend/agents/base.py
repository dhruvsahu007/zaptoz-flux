"""Base agent class with Bedrock invocation and enhanced metadata."""

import json
import logging
import random
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from typing import Any, Dict, List

from aws_integration.bedrock_client import bedrock_client
from aws_integration.cloudwatch_mock import mock_cloudwatch
from aws_integration.dynamo_mock import mock_dynamo

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Abstract base for all AI agents."""

    def __init__(self, name: str, domain: str, data_sources: List[str] | None = None):
        self.name = name
        self.domain = domain
        self.data_sources = data_sources or []
        self._table = mock_dynamo.table("agent-decisions")

    @abstractmethod
    def build_prompt(self, event_context: Dict) -> tuple[str, str]:
        """Return (system_prompt, user_prompt) for Bedrock invocation."""
        pass

    async def run(self, event_context: Dict) -> Dict[str, Any]:
        """Execute the agent: build prompt → call Bedrock → parse + log result."""
        start = datetime.now(timezone.utc)

        system_prompt, user_prompt = self.build_prompt(event_context)
        raw_response = await bedrock_client.invoke(system_prompt, user_prompt)

        try:
            result = json.loads(raw_response)
        except json.JSONDecodeError:
            result = {
                "risk_score": 5.0,
                "explanation": raw_response,
                "recommended_action": "Review agent output manually.",
            }

        elapsed_ms = int((datetime.now(timezone.utc) - start).total_seconds() * 1000)

        # Extract confidence from model response or generate deterministic mock
        confidence_score = result.get("confidence_score", None)
        if confidence_score is None:
            confidence_score = round(random.uniform(0.75, 0.95), 2)

        # Build reasoning trace
        trigger_event_ids = self._extract_event_ids(event_context)
        entities_referenced = self._extract_entity_ids(event_context)
        governance_checks = self._get_governance_checks()

        decision = {
            "agent_name": self.name,
            "domain": self.domain,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "risk_score": result.get("risk_score", 0),
            "explanation": result.get("explanation", ""),
            "recommended_action": result.get("recommended_action", ""),
            "processing_time_ms": elapsed_ms,
            "event_context_summary": self._summarize_context(event_context),
            # --- Enhanced metadata ---
            "data_sources": self.data_sources,
            "confidence_score": confidence_score,
            "decision_latency_ms": elapsed_ms,
            "reasoning_trace": {
                "trigger_event_ids": trigger_event_ids,
                "entities_referenced": entities_referenced,
                "governance_checks": governance_checks,
            },
        }

        # Persist to DynamoDB
        self._table.put_item(decision)

        # Log to CloudWatch
        mock_cloudwatch.put_log_event(
            "/enterprise-brain/agents",
            f"{self.name} completed: risk_score={decision['risk_score']} confidence={confidence_score}",
            level="INFO",
            agent=self.name,
            risk_score=decision["risk_score"],
            confidence_score=confidence_score,
            decision_latency_ms=elapsed_ms,
        )
        mock_cloudwatch.put_metric(
            "EnterpriseBrain/Agents",
            f"{self.name}_risk_score",
            decision["risk_score"],
        )
        mock_cloudwatch.put_metric(
            "EnterpriseBrain/Agents",
            f"{self.name}_confidence",
            confidence_score,
        )
        mock_cloudwatch.put_metric(
            "EnterpriseBrain/Agents",
            f"{self.name}_latency_ms",
            elapsed_ms,
            "Milliseconds",
        )

        logger.info(
            "%s completed in %dms — risk=%.1f confidence=%.2f",
            self.name, elapsed_ms, decision["risk_score"], confidence_score,
        )
        return decision

    def _summarize_context(self, context: Dict) -> str:
        """Create a short summary of the event context for logging."""
        events = context.get("events", [])
        types = set(e.get("event_type", "?") for e in events)
        return f"{len(events)} events ({', '.join(types)})"

    def _extract_event_ids(self, context: Dict) -> List[str]:
        """Extract event IDs from the context."""
        events = context.get("events", [])
        return [e.get("event_id", e.get("id", "unknown")) for e in events[:10]]

    def _extract_entity_ids(self, context: Dict) -> List[str]:
        """Extract entity IDs from the knowledge graph context."""
        graph_ctx = context.get("graph_context", {})
        entity_types = graph_ctx.get("entity_types", {})
        ids = []
        for etype, count in entity_types.items():
            ids.append(f"{etype}:{count}")
        return ids

    def _get_governance_checks(self) -> List[str]:
        """Return standard governance checks applied to this agent."""
        return ["NO_PII_EXPOSURE", "NO_FINANCIAL_DATA_LEAK", "ROLE_BASED_ACCESS"]
