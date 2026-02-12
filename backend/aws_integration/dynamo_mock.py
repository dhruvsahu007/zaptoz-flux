"""Mock DynamoDB — in-memory table storage."""

import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class MockDynamoTable:
    """Single DynamoDB table simulation."""

    def __init__(self, table_name: str, partition_key: str = "pk", sort_key: str = "sk"):
        self.table_name = table_name
        self.partition_key = partition_key
        self.sort_key = sort_key
        self._items: List[Dict[str, Any]] = []

    def put_item(self, item: Dict[str, Any]) -> Dict:
        if self.partition_key not in item:
            item[self.partition_key] = str(uuid.uuid4())
        if self.sort_key not in item:
            item[self.sort_key] = datetime.now(timezone.utc).isoformat()
        item["_timestamp"] = datetime.now(timezone.utc).isoformat()
        self._items.append(item)
        return {"ResponseMetadata": {"HTTPStatusCode": 200}}

    def query(self, partition_value: str, limit: int = 50) -> List[Dict]:
        results = [i for i in self._items if i.get(self.partition_key) == partition_value]
        return results[-limit:]

    def scan(self, limit: int = 100, filter_key: Optional[str] = None, filter_value: Optional[str] = None) -> List[Dict]:
        if filter_key and filter_value:
            results = [i for i in self._items if i.get(filter_key) == filter_value]
        else:
            results = list(self._items)
        return results[-limit:]

    @property
    def item_count(self) -> int:
        return len(self._items)


class MockDynamoDB:
    """DynamoDB service simulation."""

    def __init__(self):
        self._tables: Dict[str, MockDynamoTable] = {}
        # Pre-create tables
        self.create_table("audit-logs", "event_type", "timestamp")
        self.create_table("agent-decisions", "agent_name", "timestamp")
        self.create_table("governance-violations", "policy_name", "timestamp")

    def create_table(self, name: str, pk: str = "pk", sk: str = "sk") -> MockDynamoTable:
        if name not in self._tables:
            self._tables[name] = MockDynamoTable(name, pk, sk)
            logger.info("DynamoDB table created: %s", name)
        return self._tables[name]

    def table(self, name: str) -> MockDynamoTable:
        if name not in self._tables:
            return self.create_table(name)
        return self._tables[name]


mock_dynamo = MockDynamoDB()
