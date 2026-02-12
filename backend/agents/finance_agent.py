"""Finance Impact Agent — assesses financial exposure."""

import json
from typing import Dict

from agents.base import BaseAgent


class FinanceImpactAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            "FinanceImpactAgent",
            "financial_impact",
            data_sources=["DynamoDB:aggregated_metrics", "CRM:sentiment_feed"],
        )

    def build_prompt(self, event_context: Dict) -> tuple[str, str]:
        system_prompt = """You are an enterprise financial impact assessment agent. Calculate projected financial losses from combined events.

Return a JSON object with exactly these fields:
- risk_score: float 0-10 (10 = existential financial threat)
- explanation: string (detailed financial impact analysis with dollar amounts)
- recommended_action: string (specific financial mitigation steps)
- confidence_score: float 0-1 (confidence in your analysis)

Consider: revenue impact, fraud exposure, operational costs, margin compression, and recovery timeline.
Respond ONLY with valid JSON, no other text."""

        user_prompt = f"""Assess the cumulative financial impact of these enterprise events:

Events:
{json.dumps(event_context.get('events', []), indent=2, default=str)}

Previous agent findings:
{json.dumps(event_context.get('previous_results', []), indent=2, default=str)}"""

        return system_prompt, user_prompt


finance_impact_agent = FinanceImpactAgent()
