"""Enterprise Brain — AI Control Tower Backend."""

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query
from fastapi.middleware.cors import CORSMiddleware

from config import settings
from websocket_manager.manager import ws_manager
from orchestrator.pipeline import run_crisis_simulation
from governance.policy_engine import governance_engine
from governance.iam_simulator import evaluate_policy, list_policies
from audit.routes import router as audit_router
from audit.store import audit_store
from knowledge_graph.graph import knowledge_graph
from simulators.inventory import generate_inventory_event
from simulators.finance import generate_finance_event
from simulators.crm import generate_crm_event
from aws_integration.cloudwatch_mock import mock_cloudwatch

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# Background event generation task
_bg_task = None


async def background_event_generator():
    """Continuously generate and broadcast synthetic events."""
    while True:
        try:
            await asyncio.sleep(3)  # Every 3 seconds
            if ws_manager.active_count == 0:
                continue

            # Randomly pick an event type
            import random
            gen = random.choice([generate_inventory_event, generate_finance_event, generate_crm_event])
            event = gen(crisis_mode=False)

            # Ingest into knowledge graph
            knowledge_graph.ingest_event(event)

            # Log
            audit_store.log_event("LIVE_EVENT", "simulator", {
                "event_type": event["event_type"],
                "severity": event["severity"],
            })

            # Broadcast
            await ws_manager.broadcast({
                "type": "LIVE_EVENT",
                "event": event,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })
        except Exception as e:
            logger.error("Background event error: %s", e)
            await asyncio.sleep(5)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """App startup / shutdown."""
    global _bg_task
    logger.info("Starting %s", settings.app_name)
    _bg_task = asyncio.create_task(background_event_generator())

    audit_store.log_event("APP_STARTED", "system", {"app": settings.app_name})
    yield

    if _bg_task:
        _bg_task.cancel()
    logger.info("Shutting down %s", settings.app_name)


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include audit router
app.include_router(audit_router)


# ─── REST Endpoints ──────────────────────────────────────────────────────────


@app.get("/")
async def root():
    return {
        "name": settings.app_name,
        "status": "operational",
        "version": "1.0.0",
        "endpoints": {
            "simulate_crisis": "/simulate-crisis",
            "agents_run": "/agents/run",
            "governance_test": "/governance/test",
            "audit_logs": "/audit/logs",
            "websocket": "/ws",
        },
    }


@app.post("/simulate-crisis")
async def simulate_crisis():
    """Trigger a full enterprise crisis simulation."""
    logger.info("Crisis simulation requested")
    result = await run_crisis_simulation(ws_broadcast=ws_manager.broadcast)
    return result


@app.post("/agents/run")
async def run_agents(
    agent_name: str = Query("all", description="Agent name or 'all'"),
):
    """Run one or all agents with current context."""
    from agents.inventory_agent import inventory_agent
    from agents.fraud_agent import fraud_agent
    from agents.finance_agent import finance_impact_agent
    from agents.compliance_agent import compliance_agent

    agents_map = {
        "InventoryAgent": inventory_agent,
        "FraudAgent": fraud_agent,
        "FinanceImpactAgent": finance_impact_agent,
        "ComplianceAgent": compliance_agent,
    }

    # Generate some test events
    events = [
        generate_inventory_event(),
        generate_finance_event(),
        generate_crm_event(),
    ]
    context = {"events": events, "graph_context": knowledge_graph.get_summary()}

    if agent_name == "all":
        results = {}
        for name, agent in agents_map.items():
            results[name] = await agent.run(context)
        return {"agents": results}
    elif agent_name in agents_map:
        result = await agents_map[agent_name].run(context)
        return {"agent": agent_name, "result": result}
    else:
        return {"error": f"Unknown agent: {agent_name}. Available: {list(agents_map.keys())}"}


@app.get("/governance/test")
async def test_governance():
    """Run governance self-test."""
    results = governance_engine.run_test()
    violations = governance_engine.get_violations()
    return {
        "test_results": results,
        "recent_violations": violations[-10:],
        "policies": list_policies(),
    }


@app.post("/governance/evaluate")
async def evaluate_iam(
    role: str = Query(..., description="User role"),
    action: str = Query(..., description="Action to evaluate"),
):
    """Evaluate IAM policy for a role/action."""
    result = evaluate_policy(role, action)
    return result


@app.get("/knowledge-graph")
async def get_knowledge_graph():
    """Get the current knowledge graph state."""
    return knowledge_graph.to_dict()


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "websocket_clients": ws_manager.active_count,
        "knowledge_graph": knowledge_graph.get_summary(),
        "audit_stats": audit_store.get_stats(),
    }


# ─── WebSocket ───────────────────────────────────────────────────────────────


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for live event streaming."""
    await ws_manager.connect(websocket)
    try:
        # Send initial state
        await ws_manager.send_personal(websocket, {
            "type": "CONNECTED",
            "message": "Connected to Enterprise Brain",
            "knowledge_graph": knowledge_graph.get_summary(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

        while True:
            # Keep connection alive, listen for client messages
            data = await websocket.receive_text()
            msg = json.loads(data)

            if msg.get("type") == "PING":
                await ws_manager.send_personal(websocket, {"type": "PONG"})
            elif msg.get("type") == "REQUEST_STATE":
                await ws_manager.send_personal(websocket, {
                    "type": "STATE_UPDATE",
                    "knowledge_graph": knowledge_graph.get_summary(),
                    "audit_stats": audit_store.get_stats(),
                    "governance_violations": governance_engine.get_violations()[-5:],
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                })

    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception as e:
        logger.error("WebSocket error: %s", e)
        ws_manager.disconnect(websocket)
