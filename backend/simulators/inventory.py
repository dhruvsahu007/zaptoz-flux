"""Inventory event simulator — generates synthetic stock/supply chain events."""

import random
import uuid
from datetime import datetime, timezone
from typing import Dict, List


PRODUCTS = [
    {"id": "SKU-001", "name": "Premium Laptop Pro 16", "category": "Electronics"},
    {"id": "SKU-002", "name": "Wireless Earbuds Elite", "category": "Electronics"},
    {"id": "SKU-003", "name": "Organic Coffee Blend 1kg", "category": "Grocery"},
    {"id": "SKU-004", "name": "Running Shoes UltraX", "category": "Apparel"},
    {"id": "SKU-005", "name": "Smart Home Hub v3", "category": "Electronics"},
]

STORES = [
    {"id": "STORE-NYC-01", "name": "Manhattan Flagship", "region": "Northeast"},
    {"id": "STORE-CHI-01", "name": "Chicago Downtown", "region": "Midwest"},
    {"id": "STORE-LAX-01", "name": "LA Century City", "region": "West"},
    {"id": "STORE-MIA-01", "name": "Miami Beach Plaza", "region": "Southeast"},
    {"id": "STORE-DAL-01", "name": "Dallas Galleria", "region": "South"},
]

SUPPLIERS = [
    {"id": "SUP-001", "name": "TechSource Global", "country": "China"},
    {"id": "SUP-002", "name": "GreenHarvest Co.", "country": "Colombia"},
    {"id": "SUP-003", "name": "SportFab Industries", "country": "Vietnam"},
]


def generate_inventory_event(crisis_mode: bool = False) -> Dict:
    """Generate a synthetic inventory event."""
    product = random.choice(PRODUCTS)
    store = random.choice(STORES)
    supplier = random.choice(SUPPLIERS)

    if crisis_mode:
        stock_level = random.randint(0, 15)
        reorder_threshold = 50
        supplier_delay_days = random.randint(10, 30)
        severity = "CRITICAL" if stock_level < 5 else "HIGH"
    else:
        stock_level = random.randint(20, 500)
        reorder_threshold = 50
        supplier_delay_days = random.randint(0, 5)
        severity = "LOW" if stock_level > reorder_threshold else "MEDIUM"

    return {
        "event_id": str(uuid.uuid4()),
        "event_type": "INVENTORY",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "severity": severity,
        "product": product,
        "store": store,
        "supplier": supplier,
        "data": {
            "stock_level": stock_level,
            "reorder_threshold": reorder_threshold,
            "supplier_delay_days": supplier_delay_days,
            "daily_demand_rate": random.randint(5, 30),
            "days_of_stock_remaining": round(stock_level / max(random.randint(5, 30), 1), 1),
            "backorder_count": random.randint(0, 200) if crisis_mode else 0,
        },
        "metadata": {
            "source": "inventory-management-system",
            "version": "1.0",
        },
    }


def generate_inventory_crisis() -> List[Dict]:
    """Generate a batch of crisis-level inventory events."""
    return [generate_inventory_event(crisis_mode=True) for _ in range(3)]
