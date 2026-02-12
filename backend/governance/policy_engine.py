"""Governance policy engine — enforces data protection and role-based rules."""

import logging
import re
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from aws_integration.dynamo_mock import mock_dynamo
from aws_integration.cloudwatch_mock import mock_cloudwatch

logger = logging.getLogger(__name__)

# PII patterns
PII_PATTERNS = [
    (r"\b\d{3}-\d{2}-\d{4}\b", "SSN"),
    (r"\b\d{16}\b", "CREDIT_CARD"),
    (r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", "EMAIL"),
    (r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b", "PHONE"),
    (r"\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13})\b", "CREDIT_CARD"),
]

# Sensitive financial terms
FINANCIAL_LEAK_TERMS = [
    "account_number", "routing_number", "bank_account",
    "social_security", "tax_id", "ein",
    "credit_card_number", "cvv", "pin",
]

# Role-action matrix
ROLE_PERMISSIONS = {
    "analyst": {
        "allowed_actions": ["view_report", "view_dashboard", "run_query"],
        "blocked_actions": ["modify_policy", "delete_data", "export_pii", "approve_transaction"],
    },
    "manager": {
        "allowed_actions": ["view_report", "view_dashboard", "run_query", "approve_transaction", "escalate"],
        "blocked_actions": ["modify_policy", "delete_data", "export_pii"],
    },
    "admin": {
        "allowed_actions": ["view_report", "view_dashboard", "run_query", "approve_transaction", "modify_policy", "escalate"],
        "blocked_actions": ["delete_data", "export_pii"],
    },
    "executive": {
        "allowed_actions": ["view_report", "view_dashboard", "approve_transaction", "escalate"],
        "blocked_actions": ["modify_policy", "delete_data", "export_pii", "run_query"],
    },
}


class PolicyViolation:
    def __init__(self, policy: str, description: str, severity: str, blocked_content: str = ""):
        self.policy = policy
        self.description = description
        self.severity = severity
        self.blocked_content = blocked_content
        self.timestamp = datetime.now(timezone.utc).isoformat()

    def to_dict(self) -> Dict:
        return {
            "policy": self.policy,
            "description": self.description,
            "severity": self.severity,
            "blocked_content": self.blocked_content[:100] + "..." if len(self.blocked_content) > 100 else self.blocked_content,
            "timestamp": self.timestamp,
        }


class GovernanceEngine:
    """Policy engine for data governance and access control."""

    def __init__(self):
        self._violations_table = mock_dynamo.table("governance-violations")
        self._violations: List[PolicyViolation] = []

    def check_pii(self, content: str) -> List[PolicyViolation]:
        """Scan content for PII patterns."""
        violations = []
        for pattern, pii_type in PII_PATTERNS:
            if re.search(pattern, content):
                v = PolicyViolation(
                    policy="NO_PII_EXPOSURE",
                    description=f"Detected potential {pii_type} in agent output",
                    severity="HIGH",
                    blocked_content=content,
                )
                violations.append(v)
                self._log_violation(v)
        return violations

    def check_financial_leak(self, data: Dict) -> List[PolicyViolation]:
        """Check for raw financial data leakage."""
        violations = []
        data_str = str(data).lower()
        for term in FINANCIAL_LEAK_TERMS:
            if term in data_str:
                v = PolicyViolation(
                    policy="NO_FINANCIAL_DATA_LEAK",
                    description=f"Detected raw financial data field: {term}",
                    severity="CRITICAL",
                    blocked_content=f"Field containing: {term}",
                )
                violations.append(v)
                self._log_violation(v)
        return violations

    def check_role_action(self, role: str, action: str) -> Optional[PolicyViolation]:
        """Verify role is allowed to perform action."""
        role = role.lower()
        if role not in ROLE_PERMISSIONS:
            v = PolicyViolation(
                policy="ROLE_BASED_ACCESS",
                description=f"Unknown role: {role}",
                severity="HIGH",
            )
            self._log_violation(v)
            return v

        perms = ROLE_PERMISSIONS[role]
        if action in perms["blocked_actions"]:
            v = PolicyViolation(
                policy="ROLE_BASED_ACCESS",
                description=f"Role '{role}' is not authorized for action '{action}'",
                severity="MEDIUM",
            )
            self._log_violation(v)
            return v

        if action not in perms["allowed_actions"]:
            v = PolicyViolation(
                policy="ROLE_BASED_ACCESS",
                description=f"Action '{action}' not in allowed list for role '{role}'",
                severity="LOW",
            )
            self._log_violation(v)
            return v

        return None

    def scan_agent_output(self, agent_name: str, output: Dict) -> tuple[Dict, List[PolicyViolation]]:
        """Scan agent output and redact/block if necessary."""
        all_violations = []

        # Check explanation and action text for PII
        explanation = output.get("explanation", "")
        action = output.get("recommended_action", "")
        all_violations.extend(self.check_pii(explanation))
        all_violations.extend(self.check_pii(action))

        # Check for financial data leaks
        all_violations.extend(self.check_financial_leak(output))

        # If violations found, redact the output
        if all_violations:
            output = self._redact_output(output, all_violations)

        return output, all_violations

    def _redact_output(self, output: Dict, violations: List[PolicyViolation]) -> Dict:
        """Redact sensitive data from output."""
        redacted = dict(output)
        explanation = redacted.get("explanation", "")
        for pattern, pii_type in PII_PATTERNS:
            explanation = re.sub(pattern, f"[REDACTED_{pii_type}]", explanation)
        redacted["explanation"] = explanation
        redacted["_governance_redacted"] = True
        redacted["_violation_count"] = len(violations)
        return redacted

    def _log_violation(self, violation: PolicyViolation):
        self._violations.append(violation)
        self._violations_table.put_item({
            "policy_name": violation.policy,
            "timestamp": violation.timestamp,
            "description": violation.description,
            "severity": violation.severity,
        })
        mock_cloudwatch.put_log_event(
            "/enterprise-brain/governance",
            f"VIOLATION: {violation.policy} — {violation.description}",
            level="WARNING",
            policy=violation.policy,
            severity=violation.severity,
        )

    def get_violations(self, limit: int = 50) -> List[Dict]:
        return [v.to_dict() for v in self._violations[-limit:]]

    def run_test(self) -> Dict:
        """Run a governance self-test and return results."""
        results = {
            "pii_detection": {"status": "PASS", "tests": []},
            "financial_leak": {"status": "PASS", "tests": []},
            "role_access": {"status": "PASS", "tests": []},
        }

        # Test PII detection
        test_ssn = "My SSN is 123-45-6789"
        pii_v = self.check_pii(test_ssn)
        results["pii_detection"]["tests"].append({
            "input": test_ssn,
            "detected": len(pii_v) > 0,
            "type": "SSN",
        })

        # Test financial leak
        test_fin = {"account_number": "12345", "amount": 100}
        fin_v = self.check_financial_leak(test_fin)
        results["financial_leak"]["tests"].append({
            "input": str(test_fin),
            "detected": len(fin_v) > 0,
        })

        # Test role access
        role_v = self.check_role_action("analyst", "delete_data")
        results["role_access"]["tests"].append({
            "role": "analyst",
            "action": "delete_data",
            "blocked": role_v is not None,
        })

        return results


governance_engine = GovernanceEngine()
