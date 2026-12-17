# Commons Resource Serviceability Hold Integration v0.1

**Status:** design proposal and deterministic reference contract; not production code.  
**Date:** 17 December 2026  
**Related:** [AgeWell architecture PR #382](https://github.com/Luminous-Dynamics/mycelix-health/pull/382) · [Commons lifecycle issue #6996](https://github.com/Luminous-Dynamics/mycelix/issues/6996) · [stale-availability hardening PR #7020](https://github.com/Luminous-Dynamics/mycelix/pull/7020)

## 1. Why this exists

The first Commons resource hardening is in [Mycelix PR #7020](https://github.com/Luminous-Dynamics/mycelix/pull/7020). It fixes four stale-read paths: available-only search, booking creation, booking confirmation and usage start. That patch is deliberately narrow. It reads the latest currently visible resource revision, but it does not create a global lock or a full repair/recall lifecycle.

The existing SharedResource currently has a single currently_available boolean. The owner can change it through a separate owner-authorized update. The existing record_maintenance function creates a Maintenance record for work performed and links it to a resource; it is not a repair-start event and does not automatically make the resource unavailable.

Do not overload either legacy concept. A catalogue availability flag, a product-instance serviceability hold, a product recall state, individual fit, training, consent and task authority are different facts.

## 2. Data and authority model

Keep the following separate:

| Concern | Meaning | Authority / source |
|---|---|---|
| Listing availability | Whether a community resource should be discoverable/bookable in the general catalogue. | Resource owner, through existing availability update. |
| Product-instance identity | Which physical device or item is involved (manufacturer/model plus serial or opaque inventory reference). | Product passport / inventory authority. |
| Serviceability hold | A reasoned restriction against new use of a particular product instance. | Owner in v0.1; future delegated maintainer only through explicit scoped authority. |
| Recall state | Whether a named model/serial/batch has an active recall or safety notice. | Attributable manufacturer/regulator/authoritative recall source; unknown is not clear. |
| Individual fit and training | Whether the item is configured and the person has required fitting/training completed. | Appropriately qualified person or explicit documented not-required decision. |
| Consent and task eligibility | Whether this person and purpose are authorized for this action now. | Mycelix Health / credential and authorization boundary, not the listing. |

The hold is scoped to the physical product instance, not just the abstract catalogue resource. This avoids putting all devices of a model on hold when only one serial/batch is affected, while still allowing a recall to create many product-specific holds from a model/batch-level notice.

No diagnosis, name, home coordinates, home layout, personal schedule or clinical note belongs in a shared resource event. Use opaque subject/service-case references where a join is essential, with the sensitive records retained in Mycelix Health and disclosure constrained by consent.

## 3. Versioned append-only hold events

Use immutable events, not a mutable status string. Each event carries:

- event_id, sequence, and previous_event_hash;
- occurred_at as an ISO-8601 timestamp with timezone;
- product_ref and the root Commons resource reference;
- operation: place or release;
- hold_id, stable across the hold's lifecycle;
- reason: repair_started, preventive_maintenance, recall, inspection, safety_incident or other;
- actor_ref, authority_ref and evidence_ref;
- for repair_started: continuity_ref (loan item, alternative support, or explicit documented no-replacement decision);
- on release: inspection_evidence_ref;
- on repair release: repair_completion_ref;
- on recall release: recall_clearance_ref from the appropriate authoritative source.

The reference implementation requires the product owner as actor in v0.1. It does not infer authority from a text role, trust score, public listing, service match or credential that has not been verified by the appropriate issuer. A future maintainer delegation must be a typed, scoped, current and revocable authority; it is not part of this first contract.

An event's evidence_ref is a pointer, not proof. Production services must authenticate the actor and authority and verify the referenced evidence at the responsible boundary. The Python model validates shape and ordering only.

### Transition rules

1. Place a hold only once; hold IDs are never reused.
2. A repair hold requires a continuity decision before the repair begins.
3. A release must reference one existing active hold and must repeat its reason.
4. Every release requires inspection evidence.
5. A repair release additionally requires repair-completion evidence.
6. A recall release additionally requires a recall-clearance reference. An owner cannot clear a regulator/manufacturer recall merely by completing a repair.
7. Multiple active holds are independent. Releasing one never clears another.
8. Sequence numbers are contiguous, timestamps cannot regress, event IDs cannot replay, and each event links to the prior event hash.
9. A product with any active hold is denied a new use permit.
10. Release of the final hold does not itself make a product usable. Fit, training, consent, task eligibility, recall status freshness and explicit listing availability must still pass.

## 4. Holochain implications: do not assume global consensus

Holochain validation has strict determinism requirements. Its documentation says mutable metadata retrieval such as get_links or get_details is not appropriate in validation callbacks; must_get_* retrieves addressable content but does not resolve changing link/update/delete metadata. Therefore a validate callback cannot simply query the current global "latest hold list" and claim to enforce a real-time serviceability lock. [Holochain: must_get_* host functions](https://developer.holochain.org/build/must-get-host-functions/)

Each agent has their own append-only source chain. Holochain zome-function writes are atomic on that cell's chain; concurrent writes against a stale source-chain snapshot can fail with a chain-head-moved error. This gives a useful local serialization property, but not global consensus across all agents or immediate DHT visibility. [Holochain: source chain](https://developer.holochain.org/concepts/3_source_chain/) · [Holochain: zome functions and atomic commits](https://developer.holochain.org/build/zome-functions/)

### Candidate v0.2 execution protocol: owner-authoritative permit

For high-risk or person-contact devices, do not let a requester cell infer permission from its cached DHT view. Instead:

1. The requester submits a booking/use request referencing the product instance, purpose, subject/service case, and required evidence references.
2. A capability-controlled remote zome function runs on the product owner's cell. The owner explicitly grants the required function to eligible counterparties; the remote function must not be public by default.
3. That owner-cell function reads its own current serviceability event chain, active holds, recall status snapshot and owner listing state.
4. If every required condition is current and satisfied, it appends a short-lived, purpose-bound use permit on the owner's source chain. The permit references the exact product instance, service case, purpose, evidence digest, policy version, issued-at time and expiry.
5. Hold placement and new-use permit issuance must both execute on the same owner-authoritative source chain. The expected behavior is that competing source-chain writes cannot both commit from the same stale snapshot; verify with a multi-agent Holochain test on the repository's pinned 0.6 stack.
6. The consumer checks the permit at start and at every safety-critical transition. For devices with actuation, hardware/local control must have its own safe-state interlock; a remote permit is not a substitute for an emergency stop or physical safety system.
7. If the owner cell is offline/unreachable, the capability is absent, the owner returns an unknown result, the event chain is stale, or the permit expires, new high-risk use is indeterminate/denied. Do not silently fall back to stale cached data.

Holochain supports remote calls to another agent in the same DNA network; functions must be granted appropriate capabilities, and the remote cell may not have the expected coordinator function installed. A remote call is not useful merely to read shared public DHT data; the reason to call the owner is to ask it to evaluate and commit against its own authoritative source chain. [Holochain: calling zome functions, remote agents and capabilities](https://developer.holochain.org/build/calling-zome-functions/)

This is a candidate protocol, not a completed implementation. Before claiming serialization, test at least two independent agents racing an owner hold against a use permit; prove one cannot obtain a valid new permit after the hold wins. Also test owner offline, revoked capability, delayed remote response, duplicate request, retries after chain-head-moved and interrupted network delivery.

Countersigning is not the default choice. The current Holochain developer documentation labels it unstable and disabled by default from Holochain 0.4 onward. Revisit only if the exact pinned 0.6 distribution explicitly enables it and a real integration suite demonstrates suitability. [Holochain: countersigning](https://developer.holochain.org/concepts///10_countersigning/)

## 5. Use-decision function

The reference model emits allow, deny or indeterminate:

- deny: any active hold; recalled product; listing unavailable; explicit missing required fit/training evidence; explicit refusal/absence of consent; task eligibility denied.
- indeterminate: unknown/unavailable/stale recall status; stale serviceability snapshot; missing or unknown consent/eligibility; stale/unknown fit or training; owner unreachable; missing capability; unresolved evidence.
- allow: no active holds, listing currently available, recall explicitly clear, current fit/training or explicit not-required decisions, current consent, task eligibility true and fresh serviceability evidence.

A product can be serviceable but not suitable for a particular person. A person can be eligible for a service but not consent to it. A listing can be available while a serial-numbered item remains on recall hold. No one Boolean replaces those decisions.

## 6. Benchmark and adversarial release gates

Proposed engineering gates (targets, not achieved results):

- At least 10,000 deterministic adversarial hold/place/release/use-permit cases.
- Zero ALLOW results with any active hold, known recall, stale/unknown serviceability state, absent consent, false task eligibility or expired permit.
- 100% event actor, authority, evidence, sequence, timestamp and prior-event-hash provenance.
- Zero hold release without required inspection and reason-specific clearance evidence.
- Zero reuse of hold IDs or acceptance of duplicate/replayed event IDs.
- Explicit overlap tests: repair + recall, inspection + safety incident; each release must leave remaining holds effective.
- Concurrent owner-cell tests: hold vs permit, hold vs confirmation, duplicate requests, retry after chain-head-moved, partition/reconnect, owner unavailable.
- Publish p50/p95 owner-authority call latency, availability, stale-state rejection, hold-to-denial propagation time and percentage of eligible users blocked by authority outage.
- Keep repair-continuity metrics: proportion of repair events with a continuity plan, days without functioning support, loan fulfillment time and repeat failure.

No synthetic test result establishes safety, legal compliance, clinical suitability, certification or global distributed consistency.

## 7. Reference model and tests

The pure Python contract is in:

- [Serviceability reference](../../scripts/agewell/serviceability_reference.py)
- [Adversarial tests](../../scripts/agewell/test_serviceability_reference.py)

Run from repository root:

~~~sh
python3 -m unittest scripts.agewell.test_serviceability_reference -v
~~~

The reference model deliberately does not verify signatures, resolve credentials, fetch recall notices, persist to Holochain or authorize physical device actuation. It exists to freeze decision semantics and adversarial cases before the production integration is designed.
