"""Finance event simulator — generates synthetic financial events."""

import random
import uuid
from datetime import datetime, timezone
from typing import Dict, List


ACCOUNTS = [
    {"id": "ACC-10001", "type": "Corporate", "holder": "Apex Industries"},
    {"id": "ACC-10002", "type": "Merchant", "holder": "QuickMart LLC"},
    {"id": "ACC-10003", "type": "Corporate", "holder": "Zenith Corp"},
    {"id": "ACC-10004", "type": "Consumer", "holder": "John D. ****"},
    {"id": "ACC-10005", "type": "Merchant", "holder": "FreshBite Foods"},
]

TRANSACTION_TYPES = ["WIRE_TRANSFER", "ACH", "CARD_PAYMENT", "REFUND", "ADJUSTMENT"]


def generate_finance_event(crisis_mode: bool = False) -> Dict:
    """Generate a synthetic finance event."""
    account = random.choice(ACCOUNTS)
    tx_type = random.choice(TRANSACTION_TYPES)

    if crisis_mode:
        amount = round(random.uniform(50000, 500000), 2)
        anomaly_score = round(random.uniform(0.75, 0.99), 2)
        revenue_change_pct = round(random.uniform(-25, -5), 1)
        is_flagged = True
    else:
        amount = round(random.uniform(100, 10000), 2)
        anomaly_score = round(random.uniform(0.01, 0.3), 2)
        revenue_change_pct = round(random.uniform(-3, 8), 1)
        is_flagged = False

    return {
        "event_id": str(uuid.uuid4()),
        "event_type": "FINANCE",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "severity": "CRITICAL" if crisis_mode else ("MEDIUM" if anomaly_score > 0.5 else "LOW"),
        "account": account,
        "data": {
            "transaction_type": tx_type,
            "amount": amount,
            "currency": "USD",
            "anomaly_score": anomaly_score,
            "revenue_change_pct": revenue_change_pct,
            "quarterly_revenue_impact": round(amount * abs(revenue_change_pct) / 100 * 90, 2),
            "is_flagged": is_flagged,
            "risk_indicators": random.sample(
                ["velocity_spike", "geo_anomaly", "amount_outlier", "new_beneficiary", "off_hours"],
                k=random.randint(2, 4) if crisis_mode else random.randint(0, 1),
            ),
        },
        "metadata": {
            "source": "financial-monitoring-system",
            "version": "1.0",
        },
    }


def generate_finance_crisis() -> List[Dict]:
    """Generate a batch of crisis-level finance events."""
    return [generate_finance_event(crisis_mode=True) for _ in range(3)]
