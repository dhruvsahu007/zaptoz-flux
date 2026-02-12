"""Audit log REST routes."""

from fastapi import APIRouter, Query
from typing import Optional

from audit.store import audit_store

router = APIRouter(prefix="/audit", tags=["audit"])


@router.get("/logs")
async def get_audit_logs(
    event_type: Optional[str] = Query(None, description="Filter by event type"),
    limit: int = Query(100, ge=1, le=1000),
):
    """Retrieve audit trail logs."""
    logs = audit_store.get_logs(event_type=event_type, limit=limit)
    stats = audit_store.get_stats()
    return {
        "logs": logs,
        "stats": stats,
        "count": len(logs),
    }


@router.get("/stats")
async def get_audit_stats():
    """Get audit log statistics."""
    return audit_store.get_stats()
