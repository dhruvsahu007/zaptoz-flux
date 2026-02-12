"""Compliance Agent — checks regulatory and policy adherence."""

import json
from typing import Dict

from agents.base import BaseAgent


class ComplianceAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            "ComplianceAgent",
            "compliance",
            data_sources=["IAM:policy_rules", "AuditTrail:prior_violations"],
        )

    def build_prompt(self, event_context: Dict) -> tuple[str, str]:
        system_prompt = """You are an enterprise compliance and regulatory agent. Assess compliance risks from combined enterprise events.

Return a JSON object with exactly these fields:
- risk_score: float 0-10 (10 = severe regulatory violation)
- explanation: string (detailed compliance analysis covering SOX, PCI-DSS, consumer protection)
- recommended_action: string (specific compliance mitigation steps)
- confidence_score: float 0-1 (confidence in your analysis)

Consider: regulatory requirements, data protection obligations, reporting deadlines, and legal exposure.
Respond ONLY with valid JSON, no other text."""

        user_prompt = f"""Assess compliance and regulatory risk for these enterprise events:

Events:
{json.dumps(event_context.get('events', []), indent=2, default=str)}

Previous agent findings:
{json.dumps(event_context.get('previous_results', []), indent=2, default=str)}

Governance violations detected:
{json.dumps(event_context.get('governance_violations', []), indent=2, default=str)}"""

        return system_prompt, user_prompt


compliance_agent = ComplianceAgent()
