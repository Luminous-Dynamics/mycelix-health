# Capability and Care Graph (CCG) — Schema Proposal v0.1

**Status:** Domain-model proposal; no production schema or clinical validation implied.  
**Date:** 2026-12-17  
**Owner boundary:** AgeWell domain; clinical records and consent remain owned by Mycelix Health.

## 1. Purpose

CCG represents the relationship between a person's goals, functional capabilities, activities, environment, available support, interventions and outcomes over time.

It is not a diagnostic ontology, automated capacity assessment, universal frailty score or replacement for a clinical record. It must preserve the difference between observation, self-report, clinician assessment, inference and proposal.

## 2. Core modeling rules

1. **Person-first:** record the person's own goals, preferences, language and chosen supports.
2. **No scalar person-value score:** do not aggregate capabilities into a single number used to rank, exclude or determine rights.
3. **Temporal:** every assessment and observation has event time, record time and validity/expiry semantics.
4. **Provenance:** every meaningful assertion has an attributable source, method and instrument/version where relevant.
5. **Epistemic typing:** observed, self-reported, clinician-assessed, caregiver-reported, device-derived, inferred and proposed are distinct states.
6. **Uncertainty and missingness:** missing, stale, contradictory, out-of-range and failed measurements are not normal.
7. **Separation of domains:** sensitive clinical details remain in the clinical record system; CCG stores minimum necessary data and permission-controlled references.
8. **No implicit authority:** a caregiver relationship does not itself authorize access or action.

## 3. Conceptual entities

### PersonRef
A stable reference to the identity owner in Mycelix Health / Mycelix Identity. CCG must not create a competing identity root.

Fields: person_ref, identity_namespace, created_at, status. Do not duplicate unnecessary demographics or store identity proof material in public map layers.

### Goal
A resident-defined capability or participation goal.

Fields: goal_id, person_ref, statement (prefer the resident's own words), activity_refs, resident_selected_importance, desired_support_level, created_at, review_at, status, consent_ref.

Goals can be revised, paused or withdrawn. A goal is not a clinician-prescribed target unless separately linked to a signed care plan.

### Activity
A meaningful task or participation context, such as preparing a meal, bathing, taking public transport, gardening, communicating or attending a community event.

Fields: activity_id, activity_code, description, context, person_goal_ref, safety_requirements_ref.

### CapabilityAssessment
A time-bounded assessment using an explicitly named instrument or clearly labeled non-clinical observation.

Fields:
- assessment_id, person_ref
- domain: mobility, vitality, cognition, vision, hearing, psychological capacity, continence, caregiver support, social support, or a validated instrument-specific domain
- instrument, instrument_version, item_code, raw_result, unit, interpretation
- assessor_role, assessor_ref, method
- event_time, recorded_time, valid_until
- conditions (assistive device used, illness/recovery context, time of day)
- uncertainty, missingness_reason
- source_evidence_ref, consent_ref

Do not calculate a proprietary global AgeWell score. Keep raw item-level results and validated instrument scoring distinct. Respect administration, scoring and licensing requirements.

### Observation
A single attributable event or measurement.

Fields: observation_id, person_ref or privacy-filtered environment_ref, concept, value, unit, event_time, recorded_time, source_type, source_ref, method, confidence_or_uncertainty, quality_flags, consent_ref, provenance_ref.

A device observation is not a diagnosis. An inactivity signal is not a fall diagnosis; a gait estimate is not a clinical mobility assessment.

### Environment
A versioned description of a home, facility or community context.

Fields: environment_id, environment_type, geometry_ref, accessibility_attributes, hazard_attributes, source, surveyed_at, valid_until, confidence, privacy_class.

Retain the source and date of each feature. Furniture changes, construction work and temporary obstacles invalidate affected route assumptions. Resident-level environment identifiers must not leak into public geospatial outputs.

### EnvironmentalConstraint
A specific barrier or enabling condition tied to an activity.

Fields: constraint_id, environment_ref, activity_ref, constraint_type, severity_assessment, evidence_refs, proposed_modification, status.

Examples: reach range, doorway width, stair barrier, lighting, gradient, crossing quality, transport gap or availability of a rest point. Do not infer disability or incapacity solely from a map.

### AssistiveResource
A human support, environmental adaptation, assistive product or device available to support an activity.

Fields: resource_id, resource_type, capability_declaration_ref, provider_credential_ref, availability, maintenance_state, qualification_state, consent_ref.

A device is unavailable for safety-critical use unless its qualification and maintenance state are current.

For physical products, consider a linked **device/service passport** rather than embedding all manufacturing/service details in a clinical assertion. Candidate fields include product identifier and configuration, intended use, regulatory/qualification state and evidence reference, fit/configuration reference, responsible provider, maintenance due date, repair history, software/firmware version, recall/out-of-service state, loan status and end-of-life disposition. It is provenance, not certification; clinical fit and user suitability remain the responsibility of qualified people and the applicable regulatory pathway.

### CarePlanRef
A reference to an authorized care plan held in Mycelix Health or an authorized provider system. CCG may maintain goal relationships, but must not become a second clinical care-plan authority.

Fields: care_plan_ref, owner_system, version, effective_period, status, authorization_ref.

### Intervention
A proposed, authorized, delivered, declined, stopped or completed action.

Fields: intervention_id, target_goal_ref, rationale, evidence_refs, proposed_by, authorization_ref, delivery_actor, started_at, ended_at, status, deviation_reason, adverse_event_refs.

Record refusal, deferral, interruption and non-delivery without treating them as resident non-compliance.

### Outcome
A measured change in a pre-specified capability, activity or care-process endpoint.

Fields: outcome_id, target_goal_ref, measure, baseline_ref, followup_ref, instrument, difference, uncertainty, time_window, interpretation, assessor, source_refs.

Interpret outcomes with regard to measurement error, regression to the mean, concurrent interventions, illness and missing observations.

### Incident
An unexpected event, near miss, injury, privacy event, unsafe recommendation, device failure or care-process failure.

Fields: incident_id, incident_type, severity, event_time, report_time, description, affected_refs, immediate_response, review_owner, root_cause_status, corrective_actions, closure_evidence.

## 4. Epistemic status

| Status | Meaning | Example |
|---|---|---|
| self_reported | Direct resident report | “I feel less steady this week.” |
| caregiver_reported | Authorized caregiver report | New difficulty rising from chair. |
| clinician_assessed | Qualified professional assessment | SPPB item score. |
| device_observed | Instrument output | IMU-derived gait feature. |
| environment_surveyed | Directly surveyed environmental fact | Doorway measured at a stated width. |
| inferred | Model-derived interpretation | Possible change in activity pattern. |
| proposed | Recommendation awaiting authority | Suggest occupational-therapy review. |
| verified_outcome | Independently checked outcome | Repeat assessment under protocol. |
| retracted | Assertion superseded or invalidated | Sensor calibration later found faulty. |

Inferred and proposed assertions must never be silently promoted to clinician-assessed or verified-outcome.

## 5. ICOPE alignment

Represent the WHO ICOPE pathway without collapsing it:
- Intrinsic capacity: cognition, mobility, vitality, vision, hearing and psychological capacity.
- Additional pathways/support needs: urinary incontinence, support for carers and social support.
- Workflow: basic assessment → in-depth assessment → personalized care plan → implementation/monitoring.

ICOPE screening is not diagnosis. Follow-up and referral are governed by the relevant professional pathway.

## 6. WHO ICF alignment: preserve capacity, performance and environment separately

Use the WHO International Classification of Functioning, Disability and Health (ICF) as the semantic classification for functioning and environmental factors. ICF is not a care plan, screening instrument or diagnosis; operational assessment still requires a specified protocol, assessor, context and suitable instrument.

For activity/participation domains, keep distinct:
- `performance_qualifier`: what the person actually does in their current environment, including assistive products/personal assistance used in daily life.
- `capacity_qualifier`: what the person can do in a standardized assessment environment.

For environmental-factor domains, record whether the factor is a barrier or facilitator and its qualifier. The ICF qualifier scheme includes 0–4, 8 (not specified) and 9 (not applicable). For environmental factors, barrier severity is 0–4 and facilitator strength is represented separately as a positive facilitator qualifier; AgeWell stores direction and magnitude in distinct fields. In this JSON contract, direction=not_specified requires qualifier 8, direction=not_applicable requires qualifier 9, and barrier/facilitator use 0–4. Pin the WHO ICF 2026-01 release for this schema version and the locally operationalized assessment procedure. WHO's ICF browser lists 2026-01 as the latest release as of 17 December 2026. A future ICF update requires an explicit schema/profile version change and fixture revalidation.

The JSON assertion schema represents this through optional `icf_mapping`:
- `system`, `release`, `code`, `component`
- separate `performance_qualifier` and `capacity_qualifier`
- `environmental_effect.direction` and `environmental_effect.qualifier`
- optional privacy-controlled `environment_ref`

An ICF activity/participation mapping must include at least one of performance or capacity in the schema. For a study intended to estimate the capacity–performance gap, collect both at the same time window and document context. An environmental-factor mapping must include its barrier/facilitator effect.

**Do not infer causality from a capacity–performance difference.** The gap may reflect environmental barriers, assistive devices, social support, motivation/preferences, health fluctuation, measurement differences or other contextual factors. Investigate with the resident and qualified team; do not automatically prescribe a modification.

Example interpretation: a person may show no limitation in a standardized capacity assessment (qualifier 0) but a moderate performance limitation in their neighborhood (qualifier 2). This is a reason to investigate the route and person's goals, not a diagnosis or proof that the route caused the limitation.

References: [WHO ICF browser — releases](https://icd.who.int/browse/releases/icf/en), [WHO ICF](https://www.who.int/standards/classifications/international-classification-of-functioning-disability-and-health), [WHO ICF manual — performance and capacity](https://iris.who.int/bitstream/handle/10665/42407/9241545429-eng.pdf), [WHO ICF manual — environmental factors](https://iris.who.int/bitstream/handle/10665/42407/9241545429-eng.pdf).

## 7. FHIR R4 mapping candidates

| CCG concept | Candidate FHIR R4 resource | Notes |
|---|---|---|
| PersonRef | Patient / RelatedPerson | Identity ownership and linkage must be explicit. |
| Observation | Observation | Preserve code, effective time, performer, value and interpretation. |
| CapabilityAssessment | Observation / QuestionnaireResponse | Instrument-specific profile and scoring semantics required. |
| Goal | Goal | Maintain resident authorship and goal status. |
| CarePlanRef | CarePlan | Link to authoritative plan; do not create competing clinical plan state. |
| Intervention | Procedure / ServiceRequest / CarePlan activity | Exact mapping depends on intended action and profile. |
| AssistiveResource | Device | Include status, identifier and safety/maintenance metadata. |
| Environment | Location | FHIR Location alone is not a complete indoor navigation model. |
| Consent | Consent | Mycelix Health remains authority; ensure legal basis and policy evaluation. |
| Provenance | Provenance | Link who/what created or transformed each assertion. |
| Audit | AuditEvent | Access/action audit with privacy-minimizing fields. |

These are mapping candidates, not a claim of full FHIR conformance. The Mycelix Health FHIR bridge README lists CarePlan and Observation support; actual behavior must be proven with versioned profiles and executable round-trip tests.

## 8. Illustrative assertion envelope

This conceptual example uses synthetic data and is not a production schema:

    assertion_id: fixture:obs:0001
    subject_ref: fixture:person:0007
    concept: mobility.gait_speed
    value: 0.72
    unit: m/s
    epistemic_status: clinician_assessed
    instrument: 4m_gait_speed
    instrument_version: protocol-pinned
    event_time: 2026-12-01T09:00:00Z
    recorded_time: 2026-12-01T09:03:00Z
    valid_until: 2026-12-31T23:59:59Z
    assessor_role: qualified_assessor
    source_ref: fixture:assessment:0002
    quality_flags: []
    consent_ref: fixture:consent:0003

Use synthetic identifiers and synthetic data in development fixtures. Never commit identifiable resident records, images, sensor streams or real clinical data.

## 9. Privacy, authority and temporal rules

- The record owner controls permissions subject to applicable law, lawful care responsibilities and valid emergency processes.
- A family relationship does not imply a general data-access or decision-making right.
- Capacity is decision-specific and time-specific; it is not inferred or adjudicated by Symthaea.
- Record who consented, scope, purpose, recipient, duration and how permission can change.
- Revocation governs future access/actions; it cannot recall data already lawfully accessed or copied.
- Offline grants must be short-lived and narrowly scoped. High-risk actions fail closed when authority freshness cannot be checked.
- Break-glass access requires justification, minimum necessary scope, time limitation and retrospective review.
- No person-level coordinates or identifiable activity traces in public/shared neighborhood maps.
- Retention/deletion and research secondary-use rules follow purpose, consent/legal basis and applicable regulation.

## 10. Versioning and compatibility

- Version CCG independently from application and FHIR profile versions.
- Breaking changes require explicit migration and fixture updates.
- Unknown fields/resources must be preserved opaquely or quarantined, never silently discarded.
- Every fixture records schema version, source commit, generator version and deterministic digest.
- Never mix synthetic and real-world data in an evaluation run without explicit dataset lineage.
