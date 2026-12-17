"""Non-production reference policy for AgeWell care-task eligibility.

This is a deterministic contract model for tests and design review. It is not
an issuer verifier, revocation client, identity provider, consent service,
clinical decision-support system, or authorization enforcement point.
Production adapters must obtain these facts from authoritative services.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class DecisionStatus(str, Enum):
    ALLOW = "allow"
    DENY = "deny"
    INDETERMINATE = "indeterminate"
    NOT_REQUIRED = "not_required"


class ProofStatus(str, Enum):
    VALID = "valid"
    UNVERIFIED = "unverified"
    INVALID = "invalid"
    UNAVAILABLE = "unavailable"


class RevocationStatus(str, Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    REVOKED = "revoked"
    NO_RECORD = "no_record"
    UNAVAILABLE = "unavailable"


class ConsentStatus(str, Enum):
    GRANTED = "granted"
    REVOKED = "revoked"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class CredentialRequirement:
    credential_type: str
    required_scope: str
    jurisdiction: str
    expected_issuer_id: str
    max_revocation_age_seconds: int = 300


@dataclass(frozen=True)
class CredentialEvidence:
    credential_id: str
    holder_id: str
    credential_type: str
    issuer_id: str
    proof_status: ProofStatus
    issued_at: datetime
    expires_at: Optional[datetime]
    scopes: frozenset[str]
    jurisdiction: str
    evidence_digest: str
    revocation_status: RevocationStatus
    revocation_checked_at: Optional[datetime]


@dataclass(frozen=True)
class CredentialDecision:
    status: DecisionStatus
    reason_code: str


@dataclass(frozen=True)
class ConsentSnapshot:
    status: ConsentStatus
    subject_id: str
    purpose: str
    valid_until: Optional[datetime]


@dataclass(frozen=True)
class AuthorizationDecision:
    status: DecisionStatus
    reason_code: str


def _aware(value: Optional[datetime]) -> bool:
    return (
        isinstance(value, datetime)
        and value.tzinfo is not None
        and value.utcoffset() is not None
    )


def evaluate_credential_requirement(
    *,
    requirement: Optional[CredentialRequirement],
    evidence: Optional[CredentialEvidence],
    holder_id: str,
    now: datetime,
) -> CredentialDecision:
    """Evaluate one required credential; never equate missing data with valid.

    A missing requirement means this task has no credential requirement. This
    does not waive resident consent, role authorization, safeguarding rules,
    other task constraints, or professional obligations.
    """
    if requirement is None:
        return CredentialDecision(DecisionStatus.NOT_REQUIRED, "credential_not_required")

    if (
        not isinstance(requirement.credential_type, str)
        or not requirement.credential_type.strip()
        or not isinstance(requirement.required_scope, str)
        or not requirement.required_scope.strip()
        or not isinstance(requirement.jurisdiction, str)
        or not requirement.jurisdiction.strip()
        or not isinstance(requirement.expected_issuer_id, str)
        or not requirement.expected_issuer_id.strip()
        or type(requirement.max_revocation_age_seconds) is not int
        or requirement.max_revocation_age_seconds < 0
    ):
        return CredentialDecision(DecisionStatus.INDETERMINATE, "credential_policy_invalid")
    if not _aware(now):
        return CredentialDecision(DecisionStatus.INDETERMINATE, "evaluation_clock_invalid")
    if evidence is None:
        return CredentialDecision(DecisionStatus.DENY, "credential_missing")
    if not isinstance(evidence.credential_id, str) or not evidence.credential_id.strip():
        return CredentialDecision(DecisionStatus.DENY, "credential_id_missing")
    if not isinstance(evidence.holder_id, str) or not evidence.holder_id or evidence.holder_id != holder_id:
        return CredentialDecision(DecisionStatus.DENY, "holder_mismatch")
    if not isinstance(evidence.credential_type, str) or evidence.credential_type != requirement.credential_type:
        return CredentialDecision(DecisionStatus.DENY, "credential_type_mismatch")
    if not isinstance(evidence.issuer_id, str) or evidence.issuer_id != requirement.expected_issuer_id:
        return CredentialDecision(DecisionStatus.DENY, "issuer_mismatch")

    if evidence.proof_status is ProofStatus.UNVERIFIED:
        return CredentialDecision(DecisionStatus.DENY, "credential_unverified")
    if evidence.proof_status is ProofStatus.INVALID:
        return CredentialDecision(DecisionStatus.DENY, "issuer_proof_invalid")
    if evidence.proof_status is ProofStatus.UNAVAILABLE:
        return CredentialDecision(DecisionStatus.INDETERMINATE, "issuer_proof_unavailable")
    if evidence.proof_status is not ProofStatus.VALID:
        return CredentialDecision(DecisionStatus.INDETERMINATE, "issuer_proof_unknown")
    if not isinstance(evidence.evidence_digest, str) or not evidence.evidence_digest.strip():
        return CredentialDecision(DecisionStatus.DENY, "evidence_digest_missing")

    if not _aware(evidence.issued_at):
        return CredentialDecision(DecisionStatus.DENY, "issuance_time_invalid")
    if evidence.issued_at > now:
        return CredentialDecision(DecisionStatus.DENY, "credential_not_yet_valid")
    if evidence.expires_at is not None:
        if not _aware(evidence.expires_at):
            return CredentialDecision(DecisionStatus.DENY, "expiry_time_invalid")
        if evidence.expires_at <= evidence.issued_at:
            return CredentialDecision(DecisionStatus.DENY, "credential_time_interval_invalid")
        if evidence.expires_at <= now:
            return CredentialDecision(DecisionStatus.DENY, "credential_expired")

    if not isinstance(evidence.scopes, (set, frozenset)) or any(
        not isinstance(scope, str) or not scope.strip() for scope in evidence.scopes
    ):
        return CredentialDecision(DecisionStatus.DENY, "credential_scope_data_invalid")
    if requirement.required_scope not in evidence.scopes:
        return CredentialDecision(DecisionStatus.DENY, "scope_mismatch")
    if not isinstance(evidence.jurisdiction, str) or evidence.jurisdiction != requirement.jurisdiction:
        return CredentialDecision(DecisionStatus.DENY, "jurisdiction_mismatch")

    if evidence.revocation_status is RevocationStatus.REVOKED:
        return CredentialDecision(DecisionStatus.DENY, "credential_revoked")
    if evidence.revocation_status is RevocationStatus.SUSPENDED:
        return CredentialDecision(DecisionStatus.DENY, "credential_suspended")
    if evidence.revocation_status is RevocationStatus.UNAVAILABLE:
        return CredentialDecision(DecisionStatus.INDETERMINATE, "revocation_source_unavailable")
    if evidence.revocation_status is RevocationStatus.NO_RECORD:
        return CredentialDecision(DecisionStatus.INDETERMINATE, "revocation_record_not_found")
    if evidence.revocation_status is not RevocationStatus.ACTIVE:
        return CredentialDecision(DecisionStatus.INDETERMINATE, "revocation_status_unknown")

    checked_at = evidence.revocation_checked_at
    if not _aware(checked_at):
        return CredentialDecision(DecisionStatus.INDETERMINATE, "revocation_check_time_missing")
    age_seconds = (now - checked_at).total_seconds()
    if age_seconds < 0:
        return CredentialDecision(DecisionStatus.INDETERMINATE, "revocation_check_from_future")
    if age_seconds > requirement.max_revocation_age_seconds:
        return CredentialDecision(DecisionStatus.INDETERMINATE, "revocation_check_stale")

    return CredentialDecision(DecisionStatus.ALLOW, "required_credential_current_and_in_scope")


def authorize_task(
    *,
    credential_decision: CredentialDecision,
    consent: Optional[ConsentSnapshot],
    subject_id: str,
    purpose: str,
    now: datetime,
) -> AuthorizationDecision:
    """Combine credential eligibility with separate, purpose-bound consent.

    This still omits other production authorization checks (role, care-plan
    scope, safeguarding, emergency policy, data minimization and service state).
    """
    if credential_decision.status is DecisionStatus.DENY:
        return AuthorizationDecision(DecisionStatus.DENY, "credential_" + credential_decision.reason_code)
    if credential_decision.status is DecisionStatus.INDETERMINATE:
        return AuthorizationDecision(DecisionStatus.INDETERMINATE, "credential_" + credential_decision.reason_code)
    if credential_decision.status not in (DecisionStatus.ALLOW, DecisionStatus.NOT_REQUIRED):
        return AuthorizationDecision(DecisionStatus.INDETERMINATE, "credential_decision_unknown")

    if not _aware(now):
        return AuthorizationDecision(DecisionStatus.INDETERMINATE, "evaluation_clock_invalid")
    if consent is None:
        return AuthorizationDecision(DecisionStatus.DENY, "consent_missing")
    if consent.status is ConsentStatus.REVOKED:
        return AuthorizationDecision(DecisionStatus.DENY, "consent_revoked")
    if consent.status is ConsentStatus.UNAVAILABLE:
        return AuthorizationDecision(DecisionStatus.INDETERMINATE, "consent_source_unavailable")
    if consent.status is not ConsentStatus.GRANTED:
        return AuthorizationDecision(DecisionStatus.INDETERMINATE, "consent_status_unknown")
    if consent.subject_id != subject_id:
        return AuthorizationDecision(DecisionStatus.DENY, "consent_subject_mismatch")
    if consent.purpose != purpose:
        return AuthorizationDecision(DecisionStatus.DENY, "consent_purpose_mismatch")
    if consent.valid_until is not None:
        if not _aware(consent.valid_until):
            return AuthorizationDecision(DecisionStatus.DENY, "consent_expiry_invalid")
        if consent.valid_until <= now:
            return AuthorizationDecision(DecisionStatus.DENY, "consent_expired")

    return AuthorizationDecision(DecisionStatus.ALLOW, "credential_and_consent_checks_satisfied")
