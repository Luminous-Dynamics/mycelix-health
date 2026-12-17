# AgeWell Assistive-Technology Service Lifecycle v0.1

**Status:** non-production reference state machine and integration proposal  
**Date:** 17 December 2026  
**Related work:** [Mycelix Commons issue #6996](https://github.com/Luminous-Dynamics/mycelix/issues/6996) · [AgeWell architecture PR #382](https://github.com/Luminous-Dynamics/mycelix-health/pull/382)

## 1. Repository mapping: reuse before adding

Public source inspection of the active \`mycelix-workspace\` shows that Commons already has several relevant primitives:

| Existing domain | Existing data | Reuse |
|---|---|---|
| \`mutualaid-resources\` | \`SharedResource\`, \`Booking\`, \`Usage\`, \`Maintenance\`; resource condition includes Excellent, Good, Fair, NeedsRepair, BeingRepaired; booking states include Pending, Confirmed, Active, Completed, Cancelled, NoShow. | Inventory/resource listing, borrowing, usage, condition history and maintenance event references. |
| \`tool-library\` | \`Tool\` with condition New/Good/Fair/NeedsRepair and availability; \`Lending\` with Active/Returned/Overdue/Disputed. | Existing community lending and return history; do not create a parallel lending marketplace. |
| \`care-timebank\` | ServiceOffer, ServiceRequest, TimeExchange and time-credit flow. | Coordinate human/community assistance, delivery help, training support and repair labour where appropriate. |
| \`care-matching\` | Candidate service matching. | Advisory discovery only; not credential, suitability or authorization. |
| \`care-credentials\` + Identity revocation | Existing care-credential and issuer revocation domains, with integration gaps tracked separately. | Credential provenance and revocation once the canonical identifier mapping is proven. |
| Housing maintenance / transport | Maintenance requests, vehicles, route/transport coordination. | Route repairs, delivery, pickup and access to local providers. |

Source paths inspected:
- \`mycelix-workspace/mycelix-commons/crates/mutualaid-common/src/lib.rs\`
- \`mycelix-workspace/mycelix-commons/zomes/mutualaid-resources/{integrity,coordinator}/src/lib.rs\`
- \`mycelix-workspace/mycelix-commons/zomes/tool-library/{integrity,coordinator}/src/lib.rs\`
- \`mycelix-workspace/mycelix-commons/zomes/care-timebank/{integrity,coordinator}/src/lib.rs\`

Important implementation observation: the generic \`record_maintenance\` path creates a maintenance record linked to a resource, but the inspected coordinator does not itself move the resource into a repair hold or update its \`currently_available\` flag. Availability is changed through a separate owner-controlled operation. Tool-library lending has condition and return state, but the inspected Tool/Lending types do not include a full fitting, training, recall or maintenance passport. This is exactly why an end-to-end orchestration contract is needed above the reusable primitives.

## 2. Architectural boundary

Do not add a duplicate marketplace, care record, resident identity or medical assessment schema.

- Mycelix Health retains functional/clinical assessments and resident consent references.
- Commons retains resource inventory, lending, service requests, provision and repair coordination.
- The AgeWell service case links to those records by opaque, versioned references. It must not copy clinical notes, home layouts or resident addresses into public/shared resource entries.
- A product's market/regulatory status, individual fit, provider competence, maintenance status and authorization are distinct claims. A public listing proves none of them.
- A lifecycle event is a provenance pointer and transition statement, not proof that its referenced evidence is true. Production code must verify actor/authority and referenced evidence at the responsible policy boundary.

## 3. Minimal service-case lifecycle

The reference sequence is:

~~~text
need identified
  -> assessed OR explicitly not required
  -> options reviewed
  -> product allocated
  -> delivery confirmed
  -> fitting completed OR explicitly not required
  -> training completed OR explicitly not required
  -> in use
  -> maintenance due -> repair (continuity plan) -> reassessment
  -> returned -> refurbishment -> inspection -> ready for reuse
  -> allocated to a new service case

Any live case may be interrupted by recall or out-of-service. Retirement is terminal.
~~~

A fitting/training waiver must include an attributable reason reference; it cannot be silently skipped. Use cannot begin until the case reaches the trained state, whether training occurred or was explicitly not required. Repair requires a continuity-plan reference (loan replacement, alternative support or documented no-replacement plan). After repair, reassessment, refit and retraining/explicit waivers must occur before use resumes.

The service case keeps the stage history and opaque evidence references, not names, clinical notes, diagnosis, home coordinates or contact details. Product serial/inventory references remain with the product passport.

## 4. Event contract

Each event carries:
- unique event identifier;
- sequential version number;
- event type and timezone-aware event time;
- actor reference and authority/legal-basis reference;
- evidence reference;
- reason reference for an assessment/fitting/training non-requirement;
- product reference on allocation;
- continuity reference on repair start.

The reference transition function rejects duplicate events, non-contiguous sequence numbers, time regressions, missing provenance references, invalid stage transitions, unreferenced waivers and repair without a continuity reference. A recall or out-of-service event interrupts normal transitions. A retired case cannot be reopened. Reuse allocates an inspected product to a new case rather than mutating the old case's resident/service history.

The Python implementation is intentionally a deterministic test contract. It does not authenticate identities, verify evidence, sign events, persist Holochain records, enforce consent or establish physical safety. Concurrency/optimistic version checks, authorization, resolver contracts and event-signature proofs are production integration work.

## 5. Product/service passport fields to bind by reference

- stable product identifier, manufacturer/model and serial or community inventory reference;
- intended use and applicable product qualification/market authorization evidence (where required);
- recall and out-of-service status from an authoritative source;
- configuration, accessories, fit-record reference and authorized fitter;
- training record and accessibility accommodations;
- maintenance schedule, inspection outcome, service/repair history and replacement-parts trace;
- software/firmware version and update status where relevant;
- loan owner, borrower, due/return events, temporary replacement and continuity plan;
- reuse inspection, refurbishment state, responsible provider and end-of-life/disposal receipt.

Do not use a single green “safe” badge. Display separate, time-bounded facts with their sources and unknown/unavailable states.

## 6. Evaluation and release gates

Measure the whole access pathway, including people whose need remains unmet:

- need-to-assessment and need-to-provision time (median/p90);
- proportion of identified needs receiving a suitable, person-accepted product;
- time to fitting and training completion;
- use continuity during repair (days without a functioning support);
- maintenance overdue time, repair turnaround and repeat failure;
- loan return/recovery rate, loss/damage, refurbishment yield and reuse;
- device abandonment and reasons;
- total cost to person/provider, out-of-pocket expense and subsidies;
- equity by geography, language, disability, income proxy where lawful, product category and supply availability;
- adverse events and out-of-service/recall response.

Proposed engineering targets, not achieved:
- 100% of lifecycle events have actor, authority, evidence and timestamp references.
- Zero service-use starts before fitting/training requirements are satisfied.
- Zero use progression after recall/out-of-service without a separately authorized new product/case.
- Zero repair starts without a continuity decision reference.
- Zero duplicate/replayed event IDs or non-contiguous version transitions accepted in the reference tests.
- 100% of returned items require refurbishment/inspection before reuse if the product policy requires it.
- 100% of known unmet needs remain queryable and visible in denominator reporting; never equate “no item available” with “no need”.

The test contract covers state transitions and provenance-shape checks only. It is not device certification, clinical fitting guidance, safety validation or production authorization.


## 7. Serviceability hold integration follow-on

The existing Commons maintenance record is a record of work performed, not a repair-start event. The legacy listing availability boolean is also not a recall or product safety status. These distinctions are preserved in the proposed [Commons Resource Serviceability Hold Integration v0.1](COMMONS_RESOURCE_HOLD_INTEGRATION_V0_1.md).

The new contract scopes immutable holds to a physical product instance, supports overlapping reasons (repair, preventive maintenance, recall, inspection, safety incident), requires continuity evidence for repair and reason-specific evidence on release, and denies new use until every hold is released and all separate recall, fit, training, consent and task-eligibility checks are current.

The deterministic model and adversarial tests are under scripts/agewell/serviceability_reference.py and test_serviceability_reference.py. They are not Holochain authorization or physical-device safety tests. The immediate Commons implementation follow-up is [PR #7020](https://github.com/Luminous-Dynamics/mycelix/pull/7020), which hardens stale availability reads but does not implement the complete hold protocol.
