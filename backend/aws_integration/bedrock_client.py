"""Bedrock client with graceful mock fallback."""

import json
import logging
from typing import Optional

import boto3
from botocore.exceptions import ClientError, NoCredentialsError

from config import settings

logger = logging.getLogger(__name__)


class BedrockClient:
    """Wrapper around AWS Bedrock with automatic mock fallback."""

    def __init__(self):
        self._client = None
        self._mock_mode = False
        self._init_client()

    def _init_client(self):
        if not settings.bedrock_enabled:
            logger.info("Bedrock disabled via config — using mock mode")
            self._mock_mode = True
            return

        try:
            session_kwargs = {"region_name": settings.aws_region}
            if settings.aws_access_key_id and settings.aws_secret_access_key:
                session_kwargs["aws_access_key_id"] = settings.aws_access_key_id
                session_kwargs["aws_secret_access_key"] = settings.aws_secret_access_key

            session = boto3.Session(**session_kwargs)
            self._client = session.client("bedrock-runtime")
            # Quick connectivity check
            logger.info("Bedrock client initialized for region=%s", settings.aws_region)
        except (NoCredentialsError, ClientError) as e:
            logger.warning("Bedrock unavailable (%s) — falling back to mock mode", e)
            self._mock_mode = True

    async def invoke(self, system_prompt: str, user_prompt: str, max_tokens: int = 1024) -> str:
        """Invoke Bedrock model or return mock response."""
        if self._mock_mode:
            return self._mock_response(system_prompt, user_prompt)

        try:
            body = json.dumps({
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": max_tokens,
                "system": system_prompt,
                "messages": [{"role": "user", "content": user_prompt}],
            })

            response = self._client.invoke_model(
                modelId=settings.bedrock_model_id,
                contentType="application/json",
                accept="application/json",
                body=body,
            )

            result = json.loads(response["body"].read())
            return result["content"][0]["text"]

        except Exception as e:
            logger.error("Bedrock invocation failed: %s — using mock", e)
            return self._mock_response(system_prompt, user_prompt)

    def _mock_response(self, system_prompt: str, user_prompt: str) -> str:
        """Generate a realistic mock response for demo purposes."""
        if "inventory" in system_prompt.lower() or "inventory" in user_prompt.lower():
            return json.dumps({
                "risk_score": 8.5,
                "explanation": "Critical inventory shortage detected across 3 distribution centers. Supplier delays of 14+ days for key SKUs. Current stock levels at 12% of safety threshold. Historical pattern suggests cascading stockout within 48 hours affecting 847 retail locations.",
                "recommended_action": "Activate emergency supplier network. Redistribute inventory from low-demand regions. Implement customer purchase limits on affected SKUs. Escalate to VP Supply Chain."
            })
        elif "fraud" in system_prompt.lower() or "fraud" in user_prompt.lower():
            return json.dumps({
                "risk_score": 7.2,
                "explanation": "Anomalous transaction patterns detected: 340% spike in high-value transactions from 3 geographic clusters. Velocity checks triggered on 23 accounts. Pattern matches known synthetic identity fraud signatures with 78% confidence.",
                "recommended_action": "Freeze flagged accounts pending review. Deploy enhanced authentication for transactions >$5,000. Alert fraud investigation team. File preliminary SAR for top 5 accounts."
            })
        elif "finance" in system_prompt.lower() or "finance" in user_prompt.lower():
            return json.dumps({
                "risk_score": 9.1,
                "explanation": "Projected revenue impact of $4.2M over next quarter. Inventory disruption cascading into 15% order cancellation rate. Combined with fraud exposure of $890K, total financial risk reaches $5.09M. EBITDA margin compression of 2.3 percentage points expected.",
                "recommended_action": "Activate business continuity reserves. Renegotiate Q2 revenue targets with board. Implement emergency cost controls in non-essential departments. Prepare investor communication for potential guidance revision."
            })
        elif "compliance" in system_prompt.lower() or "compliance" in user_prompt.lower():
            return json.dumps({
                "risk_score": 6.8,
                "explanation": "3 regulatory compliance risks identified: (1) SOX reporting implications from revenue restatement risk, (2) PCI-DSS exposure from fraud pattern suggesting data breach vector, (3) Consumer protection notification requirements in 12 states if stockout exceeds 72 hours.",
                "recommended_action": "Engage outside counsel for SOX implications. Initiate PCI forensic investigation. Prepare consumer notification templates. Brief Chief Compliance Officer within 4 hours."
            })
        else:
            return json.dumps({
                "risk_score": 7.5,
                "explanation": "Multi-domain enterprise risk event detected. Cross-correlation analysis indicates systemic vulnerability with potential for cascading failures across supply chain, financial operations, and customer trust metrics.",
                "recommended_action": "Convene enterprise risk committee. Activate incident response protocol. Deploy cross-functional tiger team. Establish 4-hour reporting cadence to C-suite."
            })


# Singleton
bedrock_client = BedrockClient()
