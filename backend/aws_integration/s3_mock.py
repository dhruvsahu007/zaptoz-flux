"""Mock S3 ingestion layer — in-memory storage mimicking S3."""

import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class MockS3:
    """In-memory S3 simulation for data ingestion."""

    def __init__(self):
        self._buckets: Dict[str, Dict[str, Any]] = {}
        self._ensure_bucket("enterprise-brain-events")
        self._ensure_bucket("enterprise-brain-reports")

    def _ensure_bucket(self, name: str):
        if name not in self._buckets:
            self._buckets[name] = {}
            logger.info("S3 bucket created: %s", name)

    def put_object(self, bucket: str, key: str, body: Any) -> Dict:
        self._ensure_bucket(bucket)
        self._buckets[bucket][key] = {
            "body": body if isinstance(body, str) else json.dumps(body),
            "last_modified": datetime.now(timezone.utc).isoformat(),
            "size": len(json.dumps(body)) if not isinstance(body, str) else len(body),
        }
        logger.debug("S3 PUT s3://%s/%s", bucket, key)
        return {"ETag": f'"{hash(key) & 0xFFFFFFFF:08x}"', "key": key}

    def get_object(self, bucket: str, key: str) -> Optional[Dict]:
        if bucket in self._buckets and key in self._buckets[bucket]:
            return self._buckets[bucket][key]
        return None

    def list_objects(self, bucket: str, prefix: str = "") -> List[str]:
        if bucket not in self._buckets:
            return []
        return [k for k in self._buckets[bucket] if k.startswith(prefix)]


mock_s3 = MockS3()
