"""IAM policy simulation — role and action evaluation."""

import logging
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)


# Simulated IAM policies
IAM_POLICIES = {
    "EnterpriseBrainReadOnly": {
        "Version": "2024-01-01",
        "Statement": [
            {
                "Effect": "Allow",
                "Action": ["brain:ViewDashboard", "brain:ViewReport", "brain:ListEvents"],
                "Resource": "*",
            },
            {
                "Effect": "Deny",
                "Action": ["brain:SimulateCrisis", "brain:ModifyAgent", "brain:DeleteAudit"],
                "Resource": "*",
            },
        ],
    },
    "EnterpriseBrainOperator": {
        "Version": "2024-01-01",
        "Statement": [
            {
                "Effect": "Allow",
                "Action": [
                    "brain:ViewDashboard", "brain:ViewReport", "brain:ListEvents",
                    "brain:SimulateCrisis", "brain:RunAgent",
                ],
                "Resource": "*",
            },
            {
                "Effect": "Deny",
                "Action": ["brain:ModifyAgent", "brain:DeleteAudit"],
                "Resource": "*",
            },
        ],
    },
    "EnterpriseBrainAdmin": {
        "Version": "2024-01-01",
        "Statement": [
            {
                "Effect": "Allow",
                "Action": ["brain:*"],
                "Resource": "*",
            },
        ],
    },
}


def evaluate_policy(principal_role: str, action: str) -> Dict:
    """Evaluate whether a principal can perform an action, IAM-style."""
    policy_name = _role_to_policy(principal_role)
    if not policy_name or policy_name not in IAM_POLICIES:
        return {
            "decision": "DENY",
            "reason": f"No policy found for role: {principal_role}",
            "policy": None,
        }

    policy = IAM_POLICIES[policy_name]

    # Check explicit deny first (deny overrides allow)
    for statement in policy["Statement"]:
        if statement["Effect"] == "Deny":
            if _action_matches(action, statement["Action"]):
                return {
                    "decision": "DENY",
                    "reason": f"Explicitly denied by policy {policy_name}",
                    "policy": policy_name,
                }

    # Check for allow
    for statement in policy["Statement"]:
        if statement["Effect"] == "Allow":
            if _action_matches(action, statement["Action"]):
                return {
                    "decision": "ALLOW",
                    "reason": f"Allowed by policy {policy_name}",
                    "policy": policy_name,
                }

    return {
        "decision": "DENY",
        "reason": "Implicit deny — no matching allow statement",
        "policy": policy_name,
    }


def _role_to_policy(role: str) -> Optional[str]:
    mapping = {
        "viewer": "EnterpriseBrainReadOnly",
        "analyst": "EnterpriseBrainReadOnly",
        "operator": "EnterpriseBrainOperator",
        "manager": "EnterpriseBrainOperator",
        "admin": "EnterpriseBrainAdmin",
        "executive": "EnterpriseBrainOperator",
    }
    return mapping.get(role.lower())


def _action_matches(action: str, patterns: List[str]) -> bool:
    """Check if action matches any of the patterns (supports * wildcard)."""
    for pattern in patterns:
        if pattern == action:
            return True
        if pattern.endswith("*"):
            prefix = pattern[:-1]
            if action.startswith(prefix):
                return True
    return False


def list_policies() -> Dict:
    return IAM_POLICIES
