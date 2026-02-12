"""Inventory Agent — analyzes supply chain events."""

import json
from typing import Dict

from agents.base import BaseAgent


class InventoryAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            "InventoryAgent",
            "supply_chain",
            data_sources=["S3:inventory_events", "DynamoDB:state_history"],
        )

    def build_prompt(self, event_context: Dict) -> tuple[str, str]:
        system_prompt = """You are an enterprise inventory intelligence agent. Analyze supply chain events and assess risk.

Return a JSON object with exactly these fields:
- risk_score: float 0-10 (10 = catastrophic)
- explanation: string (detailed analysis of inventory situation)
- recommended_action: string (specific actionable steps)
- confidence_score: float 0-1 (confidence in your analysis)

Consider: stock levels, supplier delays, demand rates, backorder counts, and cross-store impact.
Respond ONLY with valid JSON, no other text."""

        user_prompt = f"""Analyze these inventory events and assess supply chain risk:

{json.dumps(event_context.get('events', []), indent=2, default=str)}

Knowledge graph context:
{json.dumps(event_context.get('graph_context', {}), indent=2, default=str)}"""

        return system_prompt, user_prompt


inventory_agent = InventoryAgent()
