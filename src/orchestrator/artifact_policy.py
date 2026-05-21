"""Workflow artifact retention policy validation."""

from dataclasses import dataclass
from typing import Dict, List, Set


class ArtifactRetentionPolicyError(ValueError):
    pass


@dataclass(frozen=True)
class ArtifactRetentionPolicy:
    artifact_name: str
    retention_days: int
    cleanup_schedule: str


@dataclass(frozen=True)
class ArtifactPolicyDecision:
    accepted: bool
    reason: str


class ArtifactRetentionPolicyValidator:
    def __init__(self, max_retention_days: int = 90):
        self.max_retention_days = max_retention_days
        self._audit_records: List[Dict[str, str]] = []

    def validate_all(
        self,
        policies: List[ArtifactRetentionPolicy],
    ) -> ArtifactPolicyDecision:
        seen_artifacts: Set[str] = set()
        for policy in policies:
            if policy.artifact_name in seen_artifacts:
                return self._reject(
                    policy.artifact_name,
                    "duplicate artifact retention policy",
                )
            seen_artifacts.add(policy.artifact_name)

            if policy.retention_days < 1:
                return self._reject(
                    policy.artifact_name,
                    "retention_days must be positive",
                )
            if policy.retention_days > self.max_retention_days:
                return self._reject(
                    policy.artifact_name,
                    "retention_days exceeds maximum policy",
                )
            if not policy.cleanup_schedule:
                return self._reject(
                    policy.artifact_name,
                    "cleanup_schedule is required",
                )

        decision = ArtifactPolicyDecision(
            accepted=True,
            reason="artifact retention policies accepted",
        )
        self._audit_records.append(
            {"decision": "accepted", "reason": decision.reason}
        )
        return decision

    def audit_records(self) -> List[Dict[str, str]]:
        return list(self._audit_records)

    def _reject(
        self,
        artifact_name: str,
        reason: str,
    ) -> ArtifactPolicyDecision:
        decision = ArtifactPolicyDecision(accepted=False, reason=reason)
        self._audit_records.append(
            {
                "decision": "rejected",
                "artifact_name": artifact_name,
                "reason": reason,
            }
        )
        return decision
