"""Crisis orchestration pipeline — runs agents sequentially and aggregates results."""

import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from agents.inventory_agent import inventory_agent
from agents.fraud_agent import fraud_agent
from agents.finance_agent import finance_impact_agent
from agents.compliance_agent import compliance_agent
from simulators.inventory import generate_inventory_crisis
from simulators.finance import generate_finance_crisis
from simulators.crm import generate_crm_crisis
from knowledge_graph.graph import knowledge_graph
from governance.policy_engine import governance_engine
from audit.store import audit_store
from aws_integration.bedrock_client import bedrock_client
from aws_integration.s3_mock import mock_s3
from aws_integration.cloudwatch_mock import mock_cloudwatch

logger = logging.getLogger(__name__)


def _detect_cross_domain_correlation(events: List[Dict], agent_results: List[Dict]) -> Dict:
    """Detect if events span 2+ domains and build impact chain."""
    domains_present = set()
    for e in events:
        etype = e.get("event_type", "").upper()
        if etype == "INVENTORY":
            domains_present.add("inventory")
        elif etype == "FINANCE":
            domains_present.add("finance")
        elif etype == "CRM":
            domains_present.add("crm")

    detected = len(domains_present) >= 2

    impact_chain = []
    if "inventory" in domains_present:
        impact_chain.append("Inventory collapse")
    if "finance" in domains_present:
        impact_chain.append("Revenue decline")
    if "crm" in domains_present:
        impact_chain.append("Customer sentiment drop")

    return {
        "detected": detected,
        "domains": sorted(list(domains_present)),
        "domain_count": len(domains_present),
        "impact_chain": impact_chain,
    }


async def run_crisis_simulation(ws_broadcast=None) -> Dict[str, Any]:
    """
    Full crisis simulation pipeline:
    1. Generate crisis events across all domains
    2. Ingest into knowledge graph
    3. Run agents sequentially
    4. Apply governance checks
    5. Detect cross-domain correlations
    6. Generate executive summary
    """
    simulation_id = str(uuid.uuid4())[:8]
    start_time = datetime.now(timezone.utc)

    logger.info("=== CRISIS SIMULATION %s STARTED ===", simulation_id)

    # --- Phase 1: Generate crisis events ---
    if ws_broadcast:
        await ws_broadcast({
            "type": "SIMULATION_PHASE",
            "phase": "event_generation",
            "message": "Generating crisis events across domains...",
            "simulation_id": simulation_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

    inventory_events = generate_inventory_crisis()
    finance_events = generate_finance_crisis()
    crm_events = generate_crm_crisis()
    all_events = inventory_events + finance_events + crm_events

    # Ingest into knowledge graph
    for event in all_events:
        knowledge_graph.ingest_event(event)

    # Store events in S3
    mock_s3.put_object(
        "enterprise-brain-events",
        f"crisis/{simulation_id}/events.json",
        all_events,
    )

    # Audit log
    audit_store.log_event(
        "CRISIS_EVENTS_GENERATED",
        "orchestrator",
        {"simulation_id": simulation_id, "event_count": len(all_events)},
    )

    if ws_broadcast:
        await ws_broadcast({
            "type": "EVENTS_GENERATED",
            "simulation_id": simulation_id,
            "events": all_events,
            "knowledge_graph": knowledge_graph.get_summary(),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

    # --- Phase 2: Run agents sequentially ---
    agent_results = []
    agents = [
        ("InventoryAgent", inventory_agent),
        ("FraudAgent", fraud_agent),
        ("FinanceImpactAgent", finance_impact_agent),
        ("ComplianceAgent", compliance_agent),
    ]

    governance_violations = []
    governance_summary = {
        "sensitive_fields_masked": 0,
        "violations_detected": 0,
        "policies_triggered": [],
    }

    for agent_name, agent in agents:
        if ws_broadcast:
            await ws_broadcast({
                "type": "AGENT_STARTED",
                "agent": agent_name,
                "simulation_id": simulation_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })

        # Build context with previous results
        context = {
            "events": all_events,
            "graph_context": knowledge_graph.get_summary(),
            "previous_results": agent_results,
            "governance_violations": [v.to_dict() if hasattr(v, 'to_dict') else v for v in governance_violations],
        }

        result = await agent.run(context)

        # --- Governance with streaming events ---
        if ws_broadcast:
            await ws_broadcast({
                "type": "GOVERNANCE_EVENT",
                "event": "policy_evaluation_started",
                "agent": agent_name,
                "simulation_id": simulation_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })

        # Apply governance checks
        checked_result, violations = governance_engine.scan_agent_output(agent_name, result)

        if violations:
            governance_violations.extend(violations)
            governance_summary["violations_detected"] += len(violations)
            for v in violations:
                audit_store.log_governance_block(v.policy, v.description, agent_name)
                policy_name = v.policy
                if policy_name not in governance_summary["policies_triggered"]:
                    governance_summary["policies_triggered"].append(policy_name)

                # Stream specific governance events
                if ws_broadcast:
                    if v.policy == "NO_PII_EXPOSURE":
                        governance_summary["sensitive_fields_masked"] += 1
                        await ws_broadcast({
                            "type": "GOVERNANCE_EVENT",
                            "event": "pii_masked",
                            "agent": agent_name,
                            "detail": v.description,
                            "simulation_id": simulation_id,
                            "timestamp": datetime.now(timezone.utc).isoformat(),
                        })
                    elif v.policy == "ROLE_BASED_ACCESS":
                        await ws_broadcast({
                            "type": "GOVERNANCE_EVENT",
                            "event": "role_access_blocked",
                            "agent": agent_name,
                            "detail": v.description,
                            "simulation_id": simulation_id,
                            "timestamp": datetime.now(timezone.utc).isoformat(),
                        })

        # Check if output was redacted (counts as masked field)
        if checked_result.get("_governance_redacted"):
            governance_summary["sensitive_fields_masked"] += checked_result.get("_violation_count", 0)

        agent_results.append(checked_result)

        # Audit log
        audit_store.log_agent_decision(agent_name, checked_result)

        if ws_broadcast:
            await ws_broadcast({
                "type": "AGENT_COMPLETED",
                "agent": agent_name,
                "result": checked_result,
                "violations": [v.to_dict() for v in violations] if violations else [],
                "simulation_id": simulation_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })

    # --- Phase 3: Calculate aggregated metrics ---
    risk_scores = [r.get("risk_score", 0) for r in agent_results]
    avg_risk = sum(risk_scores) / len(risk_scores) if risk_scores else 0
    max_risk = max(risk_scores) if risk_scores else 0

    projected_loss = _calculate_projected_loss(all_events, agent_results)

    # --- Phase 3.5: Cross-domain correlation ---
    cross_domain_correlation = _detect_cross_domain_correlation(all_events, agent_results)

    if cross_domain_correlation["detected"]:
        logger.info(
            "Cross-domain correlation detected: %s (domains: %s)",
            cross_domain_correlation["impact_chain"],
            cross_domain_correlation["domains"],
        )
        if ws_broadcast:
            await ws_broadcast({
                "type": "CROSS_DOMAIN_CORRELATION",
                "correlation": cross_domain_correlation,
                "simulation_id": simulation_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })

    # --- Phase 4: Generate executive summary ---
    if ws_broadcast:
        await ws_broadcast({
            "type": "SIMULATION_PHASE",
            "phase": "executive_summary",
            "message": "Generating executive summary...",
            "simulation_id": simulation_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

    executive_summary = await _generate_executive_summary(
        all_events, agent_results, governance_violations, projected_loss
    )

    # --- Final output ---
    elapsed_ms = int((datetime.now(timezone.utc) - start_time).total_seconds() * 1000)

    # Compute total decision latency from agents
    total_agent_latency_ms = sum(r.get("decision_latency_ms", 0) for r in agent_results)

    # Compute weighted average confidence from agents
    confidences = [r.get("confidence_score", 0) for r in agent_results]
    avg_confidence = sum(confidences) / len(confidences) if confidences else 0

    result = {
        "simulation_id": simulation_id,
        "timestamp": start_time.isoformat(),
        "duration_ms": elapsed_ms,
        "events": {
            "inventory": inventory_events,
            "finance": finance_events,
            "crm": crm_events,
            "total_count": len(all_events),
        },
        "agent_results": agent_results,
        "aggregated_metrics": {
            "average_risk_score": round(avg_risk, 2),
            "max_risk_score": round(max_risk, 2),
            "risk_scores": {r["agent_name"]: r["risk_score"] for r in agent_results},
            "average_confidence": round(avg_confidence, 2),
            "total_agent_latency_ms": total_agent_latency_ms,
        },
        "projected_loss": projected_loss,
        "cross_domain_correlation": cross_domain_correlation,
        "governance": {
            "violations": [v.to_dict() if hasattr(v, 'to_dict') else v for v in governance_violations],
            "total_violations": len(governance_violations),
            "summary": governance_summary,
        },
        "knowledge_graph": knowledge_graph.get_summary(),
        "executive_summary": executive_summary,
    }

    # Store report in S3
    mock_s3.put_object(
        "enterprise-brain-reports",
        f"crisis/{simulation_id}/report.json",
        result,
    )

    # Audit log
    audit_store.log_crisis_simulation(simulation_id, executive_summary)

    # CloudWatch metrics
    mock_cloudwatch.put_metric("EnterpriseBrain/Crisis", "simulation_duration_ms", elapsed_ms, "Milliseconds")
    mock_cloudwatch.put_metric("EnterpriseBrain/Crisis", "average_risk_score", avg_risk)
    mock_cloudwatch.put_metric("EnterpriseBrain/Crisis", "projected_loss", projected_loss["total_usd"])
    mock_cloudwatch.put_metric("EnterpriseBrain/Crisis", "average_confidence", avg_confidence)
    mock_cloudwatch.put_metric("EnterpriseBrain/Crisis", "total_agent_latency_ms", total_agent_latency_ms, "Milliseconds")

    if ws_broadcast:
        await ws_broadcast({
            "type": "SIMULATION_COMPLETE",
            "simulation_id": simulation_id,
            "result": result,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        })

    logger.info("=== CRISIS SIMULATION %s COMPLETED in %dms ===", simulation_id, elapsed_ms)
    return result


def _calculate_projected_loss(events: List[Dict], agent_results: List[Dict]) -> Dict:
    """Calculate projected financial loss from events and agent findings."""
    # Base calculations from events
    inventory_loss = 0
    for e in events:
        if e.get("event_type") == "INVENTORY":
            data = e.get("data", {})
            daily_demand = data.get("daily_demand_rate", 10)
            delay = data.get("supplier_delay_days", 0)
            backorders = data.get("backorder_count", 0)
            inventory_loss += (daily_demand * delay * 45) + (backorders * 120)

    fraud_exposure = 0
    revenue_impact = 0
    for e in events:
        if e.get("event_type") == "FINANCE":
            data = e.get("data", {})
            if data.get("is_flagged"):
                fraud_exposure += data.get("amount", 0)
            revenue_impact += data.get("quarterly_revenue_impact", 0)

    churn_cost = 0
    for e in events:
        if e.get("event_type") == "CRM":
            data = e.get("data", {})
            customer = e.get("customer", {})
            churn_prob = data.get("churn_probability", 0)
            ltv = customer.get("lifetime_value", 10000)
            churn_cost += churn_prob * ltv

    total = inventory_loss + fraud_exposure + abs(revenue_impact) + churn_cost

    return {
        "inventory_disruption_usd": round(inventory_loss, 2),
        "fraud_exposure_usd": round(fraud_exposure, 2),
        "revenue_impact_usd": round(abs(revenue_impact), 2),
        "customer_churn_cost_usd": round(churn_cost, 2),
        "total_usd": round(total, 2),
        "confidence": 0.72,
    }


async def _generate_executive_summary(
    events: List[Dict],
    agent_results: List[Dict],
    violations: list,
    projected_loss: Dict,
) -> Dict:
    """Generate executive summary using Bedrock."""
    system_prompt = """You are an enterprise crisis executive briefing generator. Create a structured executive summary.

Return a JSON object with exactly these fields:
- root_cause: string (concise root cause analysis)
- financial_impact: string (dollar amounts and business impact)
- compliance_risk: string (regulatory and compliance implications)
- recommended_action: string (prioritized action items)
- confidence_score: float 0-1 (confidence in the analysis)

Be specific, cite numbers, and prioritize actionable intelligence.
Respond ONLY with valid JSON, no other text."""

    user_prompt = f"""Generate an executive crisis summary from these findings:

Agent Results Summary:
{json.dumps([{
    'agent': r.get('agent_name'),
    'risk_score': r.get('risk_score'),
    'explanation': r.get('explanation', '')[:300],
    'action': r.get('recommended_action', '')[:200],
} for r in agent_results], indent=2)}

Projected Financial Loss:
{json.dumps(projected_loss, indent=2)}

Governance Violations: {len(violations)}

Event Count: {len(events)} across inventory, finance, and CRM domains"""

    raw = await bedrock_client.invoke(system_prompt, user_prompt)
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {
            "root_cause": "Multi-domain enterprise disruption originating from supply chain failure, cascading into financial anomalies and customer sentiment degradation.",
            "financial_impact": f"Projected total loss of ${projected_loss['total_usd']:,.2f}. Inventory disruption accounts for ${projected_loss['inventory_disruption_usd']:,.2f}, fraud exposure ${projected_loss['fraud_exposure_usd']:,.2f}, revenue impact ${projected_loss['revenue_impact_usd']:,.2f}, and customer churn risk ${projected_loss['customer_churn_cost_usd']:,.2f}.",
            "compliance_risk": f"{'High' if len(violations) > 2 else 'Moderate'} compliance risk. {len(violations)} governance violations detected. SOX reporting implications and potential PCI-DSS exposure require immediate attention.",
            "recommended_action": "1. Activate emergency supplier network immediately. 2. Freeze flagged financial accounts. 3. Deploy customer retention team. 4. Convene enterprise risk committee within 4 hours. 5. Prepare regulatory notifications.",
            "confidence_score": 0.78,
        }
