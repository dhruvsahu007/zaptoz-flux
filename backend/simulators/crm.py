"""CRM event simulator — generates synthetic customer sentiment events."""

import random
import uuid
from datetime import datetime, timezone
from typing import Dict, List


CUSTOMERS = [
    {"id": "CUST-5001", "name": "Sarah M.", "segment": "Premium", "lifetime_value": 45200},
    {"id": "CUST-5002", "name": "Michael R.", "segment": "Standard", "lifetime_value": 12800},
    {"id": "CUST-5003", "name": "Emily K.", "segment": "Premium", "lifetime_value": 67500},
    {"id": "CUST-5004", "name": "David L.", "segment": "Enterprise", "lifetime_value": 234000},
    {"id": "CUST-5005", "name": "Jessica T.", "segment": "Standard", "lifetime_value": 8900},
]

CHANNELS = ["email", "phone", "social_media", "live_chat", "in_store"]
TOPICS = ["product_quality", "delivery_delay", "billing_issue", "service_complaint", "product_unavailable"]

NEGATIVE_SENTIMENTS = [
    "Extremely frustrated with repeated delivery failures. Considering switching to competitor.",
    "Product quality has declined significantly. Filed formal complaint.",
    "Billing discrepancy of $2,340. No resolution after 3 support calls.",
    "Store shelves empty for 2 weeks. Losing confidence in the brand.",
    "Social media post went viral criticizing company response time. 15K retweets.",
]


def generate_crm_event(crisis_mode: bool = False) -> Dict:
    """Generate a synthetic CRM/sentiment event."""
    customer = random.choice(CUSTOMERS)
    channel = random.choice(CHANNELS)

    if crisis_mode:
        sentiment_score = round(random.uniform(-1.0, -0.5), 2)
        topic = random.choice(["product_unavailable", "delivery_delay", "service_complaint"])
        verbatim = random.choice(NEGATIVE_SENTIMENTS)
        escalation = True
        nps_delta = random.randint(-40, -15)
    else:
        sentiment_score = round(random.uniform(-0.3, 0.8), 2)
        topic = random.choice(TOPICS)
        verbatim = "General inquiry — standard interaction."
        escalation = False
        nps_delta = random.randint(-5, 10)

    return {
        "event_id": str(uuid.uuid4()),
        "event_type": "CRM",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "severity": "CRITICAL" if crisis_mode else ("MEDIUM" if sentiment_score < 0 else "LOW"),
        "customer": customer,
        "data": {
            "channel": channel,
            "topic": topic,
            "sentiment_score": sentiment_score,
            "verbatim_snippet": verbatim,
            "escalation_required": escalation,
            "nps_impact": nps_delta,
            "churn_probability": round(abs(sentiment_score) * 0.6 + 0.1, 2) if sentiment_score < 0 else 0.05,
            "open_tickets": random.randint(3, 15) if crisis_mode else random.randint(0, 2),
        },
        "metadata": {
            "source": "crm-platform",
            "version": "1.0",
        },
    }


def generate_crm_crisis() -> List[Dict]:
    """Generate a batch of crisis-level CRM events."""
    return [generate_crm_event(crisis_mode=True) for _ in range(3)]
