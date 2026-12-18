# AHR — Adaptive Human Readiness / Capability Research

**Status:** research programme and non-production evidence infrastructure proposal, v0.1 (18 December 2026).

AHR investigates how to improve alertness, vigilance, focus and sustained cognitive performance while preserving sleep, recovery, autonomy and health. It is not a stimulant formulation, medical device, diagnostic service, EHR, wearable manufacturer or clinical decision authority.

## Programme thesis

Replace “maximize stimulation” with:

> Improve a person's task-relevant capability, quantify uncertainty and burden, measure delayed consequences, preserve agency, and abstain when the evidence is insufficient.

AHR is a research/evidence layer that should integrate with—not duplicate—Mycelix Health's clinical record, FHIR and consent boundary. Capability/context semantics proposed in AgeWell's Capability and Care Graph (CCG) are a potential integration surface; the current AgeWell work is a separate draft programme and is not assumed to be merged or production-qualified.

## Non-negotiable design rules

1. No scalar person-value, productivity, wellness or readiness score used to rank people or determine rights.
2. Preserve separate endpoints: vigilance, accuracy, executive function, sleep, next-day function, adverse effects, burden and perceived agency.
3. Distinguish observed, self-reported, device-derived, clinician-assessed, inferred and proposed evidence.
4. Missing, stale, invalid or unqualified harm measurements are not evidence of safety.
5. No outcome trade-off may compensate for a hard harm guardrail.
6. No intervention is automatically executed. AHR can only qualify an evidence package for independent human review.
7. No employer-facing individual performance surveillance or compulsory monitoring.
8. Data minimization, local-first collection where practical, explicit consent, purpose limitation, revocation and auditable deletion.
9. No human efficacy or safety claims from synthetic benchmarks.
10. Drug or supplement development is out of scope for this initial engineering phase. Any future pharmacological research requires qualified collaborators, ethics review and applicable regulatory authorization. Cocaine is not an experimental comparator.

## Architecture boundaries

- **Mycelix Health:** clinical records, clinical consent, patient-controlled sharing and FHIR boundary.
- **AgeWell / CCG:** capability, activity, environment, goals and support context (proposal; don't duplicate its domain model).
- **Mycelix Commons:** community and assistive-service coordination where appropriate.
- **AHR:** measurement protocol, randomized research design, analysis receipts, temporal outcome evaluation, model criticism and non-compensatory evidence qualification.
- **Symthaea:** may later propose hypotheses or summarize evidence; it must not create consent, clinical authority or intervention execution authority.

## First deliverables

- Dependency-free Rust evidence qualification primitives in `crates/ahr-core`.
- Measurement qualification and PVT instrument protocol.
- N-of-1 / randomized crossover experiment protocol.
- Matched comparator benchmark protocol.
- Explicit research gates and limitations.

See the [adaptive and anytime-valid inference note](ADAPTIVE_AND_ANYTIME_INFERENCE_NOTE_V0_1.md), the [research and validation plan](RESEARCH_AND_VALIDATION_PLAN_V0_1.md), [measurement qualification plan](MEASUREMENT_QUALIFICATION_V0_1.md), [experiment protocol](EXPERIMENT_AND_COMPARATOR_PROTOCOL_V0_1.md), [industry benchmark protocol](INDUSTRY_BENCHMARK_PROTOCOL_V0_1.md), and [benchmark gate register](BENCHMARK_GATES_V0_1.csv).
