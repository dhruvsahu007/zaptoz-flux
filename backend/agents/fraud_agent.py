"""Fraud Agent — analyzes transaction anomalies."""

import json
from typing import Dict

from agents.base import BaseAgent


class FraudAgent(BaseAgent):
    def __init__(self):
        super().__init__(
            "FraudAgent",
            "fraud_detection",
            data_sources=["S3:finance_events", "DynamoDB:transaction_log"],
        )

    def build_prompt(self, event_context: Dict) -> tuple[str, str]:
        system_prompt = """You are an enterprise fraud detection agent. Analyze financial transaction events for fraud indicators.

Return a JSON object with exactly these fields:
- risk_score: float 0-10 (10 = confirmed fraud)
- explanation: string (detailed fraud analysis)
- recommended_action: string (specific countermeasures)
- confidence_score: float 0-1 (confidence in your analysis)

Consider: anomaly scores, transaction velocity, geographic anomalies, amount outliers, and pattern matching.
Respond ONLY with valid JSON, no other text."""

        user_prompt = f"""Analyze these financial events for fraud indicators:

{json.dumps(event_context.get('events', []), indent=2, default=str)}

Previous agent findings:
{json.dumps(event_context.get('previous_results', []), indent=2, default=str)}"""

        return system_prompt, user_prompt


fraud_agent = FraudAgent()
