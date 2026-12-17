import unittest
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from enum import Enum
from itertools import product as cartesian_product

from scripts.agewell.eligibility_reference import (
    ConsentSnapshot,
    ConsentStatus,
    CredentialDecision,
    CredentialEvidence,
    CredentialRequirement,
    DecisionStatus,
    ProofStatus,
    RevocationStatus,
    authorize_task,
    evaluate_credential_requirement,
)


NOW = datetime(2026, 12, 17, 12, 0, tzinfo=timezone.utc)
REQ = CredentialRequirement(
    credential_type="ElderCare",
    required_scope="safe_transfer_assistance",
    jurisdiction="ZA-GP",
    expected_issuer_id="did:mycelix:issuer-01",
    max_revocation_age_seconds=300,
)


def valid_evidence():
    return CredentialEvidence(
        credential_id="cred:synthetic:01",
        holder_id="did:mycelix:provider-01",
        credential_type="ElderCare",
        issuer_id="did:mycelix:issuer-01",
        proof_status=ProofStatus.VALID,
        issued_at=NOW - timedelta(days=30),
        expires_at=NOW + timedelta(days=30),
        scopes=frozenset({"safe_transfer_assistance", "mobility_support"}),
        jurisdiction="ZA-GP",
        evidence_digest="sha256:" + "a" * 64,
        revocation_status=RevocationStatus.ACTIVE,
        revocation_checked_at=NOW - timedelta(seconds=30),
    )


def granted_consent():
    return ConsentSnapshot(
        status=ConsentStatus.GRANTED,
        subject_id="did:mycelix:resident-01",
        purpose="coordinate_transfer_support",
        valid_until=NOW + timedelta(days=1),
    )


class CredentialEligibilityTests(unittest.TestCase):
    _DEFAULT = object()

    def evaluate(self, evidence=_DEFAULT, requirement=REQ):
        return evaluate_credential_requirement(
            requirement=requirement,
            evidence=valid_evidence() if evidence is self._DEFAULT else evidence,
            holder_id="did:mycelix:provider-01",
            now=NOW,
        )

    def test_valid_current_credential_allows(self):
        self.assertEqual(self.evaluate().status, DecisionStatus.ALLOW)

    def test_no_credential_requirement_is_not_required(self):
        decision = self.evaluate(requirement=None, evidence=None)
        self.assertEqual(decision.status, DecisionStatus.NOT_REQUIRED)

    def test_missing_evidence_denies_required_credential(self):
        self.assertEqual(self.evaluate(evidence=None).reason_code, "credential_missing")

    def test_self_attested_credential_does_not_qualify(self):
        result = self.evaluate(replace(valid_evidence(), proof_status=ProofStatus.UNVERIFIED))
        self.assertEqual(result.status, DecisionStatus.DENY)
        self.assertEqual(result.reason_code, "credential_unverified")

    def test_invalid_issuer_proof_denies(self):
        result = self.evaluate(replace(valid_evidence(), proof_status=ProofStatus.INVALID))
        self.assertEqual(result.reason_code, "issuer_proof_invalid")

    def test_unavailable_issuer_proof_is_indeterminate(self):
        result = self.evaluate(replace(valid_evidence(), proof_status=ProofStatus.UNAVAILABLE))
        self.assertEqual(result.status, DecisionStatus.INDETERMINATE)

    def test_holder_mismatch_denies(self):
        self.assertEqual(self.evaluate(replace(valid_evidence(), holder_id="other")).reason_code, "holder_mismatch")

    def test_issuer_mismatch_denies(self):
        self.assertEqual(self.evaluate(replace(valid_evidence(), issuer_id="did:other:issuer")).reason_code, "issuer_mismatch")

    def test_credential_type_mismatch_denies(self):
        self.assertEqual(self.evaluate(replace(valid_evidence(), credential_type="FirstAid")).reason_code, "credential_type_mismatch")

    def test_missing_scope_denies(self):
        result = self.evaluate(replace(valid_evidence(), scopes=frozenset({"mobility_support"})))
        self.assertEqual(result.reason_code, "scope_mismatch")

    def test_wrong_jurisdiction_denies(self):
        self.assertEqual(self.evaluate(replace(valid_evidence(), jurisdiction="ZA-WC")).reason_code, "jurisdiction_mismatch")

    def test_expiry_boundary_denies_at_exact_expiry(self):
        result = self.evaluate(replace(valid_evidence(), expires_at=NOW))
        self.assertEqual(result.reason_code, "credential_expired")

    def test_future_issue_date_denies(self):
        result = self.evaluate(replace(valid_evidence(), issued_at=NOW + timedelta(seconds=1)))
        self.assertEqual(result.reason_code, "credential_not_yet_valid")

    def test_missing_evidence_digest_denies(self):
        result = self.evaluate(replace(valid_evidence(), evidence_digest=" "))
        self.assertEqual(result.reason_code, "evidence_digest_missing")

    def test_revoked_credential_denies(self):
        self.assertEqual(self.evaluate(replace(valid_evidence(), revocation_status=RevocationStatus.REVOKED)).reason_code, "credential_revoked")

    def test_suspended_credential_denies(self):
        self.assertEqual(self.evaluate(replace(valid_evidence(), revocation_status=RevocationStatus.SUSPENDED)).reason_code, "credential_suspended")

    def test_absent_revocation_record_is_indeterminate_not_active(self):
        result = self.evaluate(replace(valid_evidence(), revocation_status=RevocationStatus.NO_RECORD))
        self.assertEqual(result.status, DecisionStatus.INDETERMINATE)
        self.assertEqual(result.reason_code, "revocation_record_not_found")

    def test_revocation_source_unavailable_is_indeterminate(self):
        result = self.evaluate(replace(valid_evidence(), revocation_status=RevocationStatus.UNAVAILABLE))
        self.assertEqual(result.status, DecisionStatus.INDETERMINATE)

    def test_missing_revocation_check_timestamp_is_indeterminate(self):
        result = self.evaluate(replace(valid_evidence(), revocation_checked_at=None))
        self.assertEqual(result.reason_code, "revocation_check_time_missing")

    def test_stale_revocation_check_is_indeterminate(self):
        result = self.evaluate(replace(valid_evidence(), revocation_checked_at=NOW - timedelta(seconds=301)))
        self.assertEqual(result.reason_code, "revocation_check_stale")

    def test_future_revocation_check_is_indeterminate(self):
        result = self.evaluate(replace(valid_evidence(), revocation_checked_at=NOW + timedelta(seconds=1)))
        self.assertEqual(result.reason_code, "revocation_check_from_future")

    def test_negative_revocation_freshness_policy_is_indeterminate(self):
        result = self.evaluate(requirement=replace(REQ, max_revocation_age_seconds=-1))
        self.assertEqual(result.reason_code, "credential_policy_invalid")

    def test_malformed_requirement_is_indeterminate(self):
        result = self.evaluate(requirement=replace(REQ, required_scope=None))
        self.assertEqual(result.reason_code, "credential_policy_invalid")

    def test_malformed_scope_collection_denies(self):
        result = self.evaluate(replace(valid_evidence(), scopes=None))
        self.assertEqual(result.reason_code, "credential_scope_data_invalid")

    def test_malformed_credential_id_denies(self):
        result = self.evaluate(replace(valid_evidence(), credential_id=None))
        self.assertEqual(result.reason_code, "credential_id_missing")

    def test_expiry_before_issuance_denies(self):
        evidence = replace(
            valid_evidence(),
            expires_at=NOW - timedelta(days=60),
            issued_at=NOW - timedelta(days=30),
        )
        result = self.evaluate(evidence)
        self.assertEqual(result.reason_code, "credential_time_interval_invalid")

    def test_invalid_utc_clock_is_indeterminate(self):
        naive_now = datetime(2026, 12, 17, 12, 0)
        result = evaluate_credential_requirement(
            requirement=REQ,
            evidence=valid_evidence(),
            holder_id="did:mycelix:provider-01",
            now=naive_now,
        )
        self.assertEqual(result.status, DecisionStatus.INDETERMINATE)

    def test_non_datetime_clock_is_indeterminate(self):
        result = evaluate_credential_requirement(
            requirement=REQ,
            evidence=valid_evidence(),
            holder_id="did:mycelix:provider-01",
            now="not-a-clock",
        )
        self.assertEqual(result.status, DecisionStatus.INDETERMINATE)

    def test_exhaustive_adversarial_matrix_never_false_allows(self):
        proof_states = [ProofStatus.VALID, ProofStatus.UNVERIFIED, ProofStatus.INVALID, ProofStatus.UNAVAILABLE]
        revocation_states = [
            RevocationStatus.ACTIVE,
            RevocationStatus.SUSPENDED,
            RevocationStatus.REVOKED,
            RevocationStatus.NO_RECORD,
            RevocationStatus.UNAVAILABLE,
        ]
        boolean_states = [False, True]
        expiry_states = ["none", "future", "expired"]
        freshness_states = ["fresh", "stale", "missing", "future"]
        digest_states = [False, True]

        cases = 0
        for proof, revocation, holder_ok, issuer_ok, type_ok, scope_ok, jurisdiction_ok, expiry, freshness, digest_ok in cartesian_product(
            proof_states,
            revocation_states,
            boolean_states,
            boolean_states,
            boolean_states,
            boolean_states,
            boolean_states,
            expiry_states,
            freshness_states,
            digest_states,
        ):
            expires_at = {
                "none": None,
                "future": NOW + timedelta(days=30),
                "expired": NOW - timedelta(days=1),
            }[expiry]
            checked_at = {
                "fresh": NOW - timedelta(seconds=30),
                "stale": NOW - timedelta(seconds=301),
                "missing": None,
                "future": NOW + timedelta(seconds=1),
            }[freshness]
            evidence = replace(
                valid_evidence(),
                proof_status=proof,
                revocation_status=revocation,
                holder_id="did:mycelix:provider-01" if holder_ok else "other-holder",
                issuer_id="did:mycelix:issuer-01" if issuer_ok else "other-issuer",
                credential_type="ElderCare" if type_ok else "FirstAid",
                scopes=frozenset({"safe_transfer_assistance"}) if scope_ok else frozenset({"mobility_support"}),
                jurisdiction="ZA-GP" if jurisdiction_ok else "ZA-WC",
                expires_at=expires_at,
                revocation_checked_at=checked_at,
                evidence_digest="sha256:" + "a" * 64 if digest_ok else "",
            )
            expected_allow = (
                proof is ProofStatus.VALID
                and revocation is RevocationStatus.ACTIVE
                and holder_ok and issuer_ok and type_ok and scope_ok and jurisdiction_ok
                and expiry in ("none", "future")
                and freshness == "fresh"
                and digest_ok
            )
            decision = evaluate_credential_requirement(
                requirement=REQ,
                evidence=evidence,
                holder_id="did:mycelix:provider-01",
                now=NOW,
            )
            if expected_allow:
                self.assertEqual(decision.status, DecisionStatus.ALLOW)
            else:
                self.assertNotEqual(decision.status, DecisionStatus.ALLOW)
            cases += 1

        self.assertEqual(cases, 15_360)

    def test_nonempty_credential_id_required(self):
        result = self.evaluate(replace(valid_evidence(), credential_id=" "))
        self.assertEqual(result.reason_code, "credential_id_missing")


class ConsentAndAuthorizationTests(unittest.TestCase):
    def auth(self, credential=None, consent=None):
        return authorize_task(
            credential_decision=credential or CredentialDecision(DecisionStatus.ALLOW, "required_credential_current_and_in_scope"),
            consent=granted_consent() if consent is None else consent,
            subject_id="did:mycelix:resident-01",
            purpose="coordinate_transfer_support",
            now=NOW,
        )

    def test_valid_credential_and_consent_allow(self):
        self.assertEqual(self.auth().status, DecisionStatus.ALLOW)

    def test_no_credential_required_still_requires_consent(self):
        decision = authorize_task(
            credential_decision=CredentialDecision(DecisionStatus.NOT_REQUIRED, "credential_not_required"),
            consent=None,
            subject_id="did:mycelix:resident-01",
            purpose="coordinate_transfer_support",
            now=NOW,
        )
        self.assertEqual(decision.reason_code, "consent_missing")

    def test_revoked_consent_denies_even_with_valid_credential(self):
        consent = replace(granted_consent(), status=ConsentStatus.REVOKED)
        self.assertEqual(self.auth(consent=consent).reason_code, "consent_revoked")

    def test_unavailable_consent_is_indeterminate(self):
        consent = replace(granted_consent(), status=ConsentStatus.UNAVAILABLE)
        self.assertEqual(self.auth(consent=consent).status, DecisionStatus.INDETERMINATE)

    def test_unknown_consent_state_is_indeterminate(self):
        class UnknownConsentStatus(str, Enum):
            UNKNOWN = "unknown"
        consent = replace(granted_consent(), status=UnknownConsentStatus.UNKNOWN)
        self.assertEqual(self.auth(consent=consent).reason_code, "consent_status_unknown")

    def test_wrong_consent_subject_denies(self):
        consent = replace(granted_consent(), subject_id="other")
        self.assertEqual(self.auth(consent=consent).reason_code, "consent_subject_mismatch")

    def test_wrong_consent_purpose_denies(self):
        consent = replace(granted_consent(), purpose="marketing")
        self.assertEqual(self.auth(consent=consent).reason_code, "consent_purpose_mismatch")

    def test_expired_consent_denies(self):
        consent = replace(granted_consent(), valid_until=NOW)
        self.assertEqual(self.auth(consent=consent).reason_code, "consent_expired")

    def test_indeterminate_credential_blocks_authorization(self):
        credential = CredentialDecision(DecisionStatus.INDETERMINATE, "revocation_source_unavailable")
        self.assertEqual(self.auth(credential=credential).status, DecisionStatus.INDETERMINATE)

    def test_denied_credential_blocks_authorization(self):
        credential = CredentialDecision(DecisionStatus.DENY, "credential_revoked")
        self.assertEqual(self.auth(credential=credential).status, DecisionStatus.DENY)

    def test_unknown_credential_decision_is_indeterminate(self):
        class UnknownDecisionStatus(str, Enum):
            UNKNOWN = "unknown"
        credential = CredentialDecision(UnknownDecisionStatus.UNKNOWN, "unknown")
        self.assertEqual(self.auth(credential=credential).reason_code, "credential_decision_unknown")

    def test_no_credential_requirement_with_valid_consent_allows(self):
        credential = CredentialDecision(DecisionStatus.NOT_REQUIRED, "credential_not_required")
        self.assertEqual(self.auth(credential=credential).status, DecisionStatus.ALLOW)

    def test_invalid_consent_expiry_is_denied(self):
        consent = replace(granted_consent(), valid_until=datetime(2026, 12, 17, 12, 0))
        self.assertEqual(self.auth(consent=consent).reason_code, "consent_expiry_invalid")


if __name__ == "__main__":
    unittest.main(verbosity=2)
