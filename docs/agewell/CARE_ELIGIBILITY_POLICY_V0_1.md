# AgeWell Care-Task Eligibility and Consent Contract v0.1

**Status:** reference policy and test contract; not production authorization  
**Date:** 17 December 2026  
**Related implementation proposal:** [Mycelix care-matching PR #7008](https://github.com/Luminous-Dynamics/mycelix/pull/7008)  
**Production integration follow-up:** [Mycelix issue #7010](https://github.com/Luminous-Dynamics/mycelix/issues/7010)

## 1. Purpose

Caregiver recommendation, provider eligibility, resident consent and permission to access protected data are different decisions. AgeWell must not compress them into one score, trust metric or boolean.

This contract describes a small, deterministic reference policy for one task-specific credential requirement and one purpose-bound consent snapshot. The Python implementation is intended to make decision semantics executable and adversarially testable before Holochain integration. It is not a production policy engine, identity verifier, signature verifier, revocation client, consent service, clinical instrument or authorization enforcement point.

## 2. Four outcomes

| Outcome | Meaning | Can a task proceed? |
|---|---|---|
| allow | Required credential evidence passed the declared checks and separate purpose-bound consent is valid. | Only after all other production checks also pass. |
| deny | A required condition is known to be false: missing required credential, wrong holder/issuer/type/scope/jurisdiction, unverified or invalid proof, expiry, suspension, revocation, or invalid/revoked/mismatched consent. | No. |
| indeterminate | Required evidence cannot be established: identity/revocation/consent source unavailable, missing revocation record, stale/future-dated revocation check, unavailable issuer proof or invalid clock. | No. Resolve or obtain human/policy review; never silently fall back to allow. |
| not_required | The declared task policy requires no credential of this type. | This is not authorization. Consent and all other applicable controls remain required. |

The distinction between deny and indeterminate is operationally important. A known revoked credential and an unreachable revocation service are not the same fact, even though both block the task until resolved.

## 3. Credential evaluation order

The reference evaluator checks, in order:

1. A task-specific requirement exists; otherwise return not_required.
2. The evaluation clock is timezone-aware and evidence exists.
3. Credential ID, holder, type and issuer match the requested subject and policy.
4. Issuer-proof status is valid. Self-attestation, invalid proof and unavailable verification are distinct.
5. A non-empty evidence digest is present; issue time is valid and not in the future; expiry is absent or strictly later than evaluation time.
6. Required task scope and jurisdiction match exactly.
7. Revocation is explicitly active. Revoked and suspended deny; no_record, unavailable, or unknown status are indeterminate.
8. The revocation check has a timezone-aware timestamp, is not future-dated, and is no older than the policy's configured maximum age.

The default 300-second maximum revocation age in the reference model is a test-fixture parameter, not a universal standard. Production policy must set a freshness requirement based on revocation publication/propagation properties, risk, service type and system availability. High-risk actions should query the authoritative source at the point of action rather than trust a cached match suggestion.

## 4. Consent remains separate

After credential evaluation, the example authorization combiner checks purpose-bound consent independently:

- consent must exist and be available;
- status must be granted, not revoked;
- subject and purpose must match exactly;
- any expiry must be timezone-aware and in the future.

A provider's valid credential does not grant access to a resident's health record. A resident's valid consent does not make an unqualified provider eligible for a task that requires a credential. Neither result alone is sufficient for production authorization.

## 5. Mycelix integration boundary

Source inspection found two relevant existing domains:

- Commons CareCredential v1 has holder, credential type, free-text issuer, issue/optional-expiry times, verified boolean and metadata. Preserve its wire shape. A boolean must not be mistaken for task scope, jurisdiction, competence, safeguarding status or a verified issuer signature.
- Identity revocation already has issuer-bound revoke/suspend/reinstate operations. Its lookup is keyed by string credential ID. The Commons credential record must be mapped to that identifier through a canonical, issuer-bound, versioned link before the result is authoritative for care tasks.

A missing revocation link currently cannot prove that a credential is active. no_record must be represented as indeterminate until the expected mapping and source coverage are established. A failed zome call must propagate as unavailable/indeterminate, not become active by default.

Do not add another revocation ledger. Define a versioned credential assertion or adapter with issuer identity, holder, credential type, task scope, jurisdiction, evidence reference/digest, verification authority, issue/expiry times, canonical revocation ID, revocation status/check time and policy version. Define reissuance and duplicate-ID semantics. Keep eligibility separate from recommendation ranking and from consent.

## 6. What the reference model deliberately does not decide

It does not decide whether local law requires a professional credential for a specific service, whether a person is clinically suitable, whether safeguarding checks are adequate, whether a provider has practical competence, whether a care plan permits the activity, whether a worker is employed/insured, whether an emergency exception applies, or whether a resident's chosen assistance is appropriate. Those require separate authoritative, context-specific policies and accountable human roles.

Do not apply clinical credential requirements to ordinary companionship or household assistance by default. Do not infer that someone is eligible merely because a required credential type was not configured. Task taxonomy and the policy itself require review by qualified local partners.

## 7. Run the reference tests

From the repository root:

~~~sh
python3 -m unittest scripts.agewell.test_eligibility_reference -v
~~~

The reference uses only the Python standard library and synthetic identifiers. Its tests include issuer/holder/type/scope/jurisdiction mismatches, unverified/invalid/unavailable proof, expiry boundaries, stale/future/missing revocation checks, missing revocation record, revocation/suspension, no-credential-required tasks, and independent consent revocation/purpose/subject/expiry failures.

Passing these tests verifies only this Python reference contract. It does not validate production Holochain code, cryptographic verification, revocation integration, clinical safety, legal compliance, or system authorization.
