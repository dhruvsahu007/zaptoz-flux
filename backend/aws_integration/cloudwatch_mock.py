"""CloudWatch-like logging abstraction."""

import logging
from datetime import datetime, timezone
from typing import Any, Dict, List

logger = logging.getLogger(__name__)


class MockCloudWatch:
    """In-memory CloudWatch Logs + Metrics simulation."""

    def __init__(self):
        self._log_groups: Dict[str, List[Dict]] = {}
        self._metrics: Dict[str, List[Dict]] = {}
        self._ensure_group("/enterprise-brain/agents")
        self._ensure_group("/enterprise-brain/governance")
        self._ensure_group("/enterprise-brain/events")

    def _ensure_group(self, group: str):
        if group not in self._log_groups:
            self._log_groups[group] = []

    def put_log_event(self, group: str, message: str, level: str = "INFO", **extra):
        self._ensure_group(group)
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "level": level,
            "message": message,
            **extra,
        }
        self._log_groups[group].append(entry)
        logger.debug("[CW %s] %s: %s", group, level, message)

    def put_metric(self, namespace: str, metric_name: str, value: float, unit: str = "None"):
        key = f"{namespace}/{metric_name}"
        if key not in self._metrics:
            self._metrics[key] = []
        self._metrics[key].append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "value": value,
            "unit": unit,
        })

    def get_logs(self, group: str, limit: int = 50) -> List[Dict]:
        return self._log_groups.get(group, [])[-limit:]

    def get_metric(self, namespace: str, metric_name: str, limit: int = 20) -> List[Dict]:
        key = f"{namespace}/{metric_name}"
        return self._metrics.get(key, [])[-limit:]


mock_cloudwatch = MockCloudWatch()
