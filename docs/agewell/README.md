# Luminous AgeWell — Capability-Preserving Care Infrastructure

**Status:** Research and architecture proposal; not an implemented product  
**Version:** 0.1.0  
**Date:** 2026-12-17

## Executive recommendation

Build AgeWell as a cross-project integration programme, not as another electronic health record, identity system or robot-first product.

Its objective is to help older people preserve capabilities they value: moving safely, preparing food, communicating, learning, maintaining relationships, making decisions, participating in community life and receiving appropriate support.

The primary optimization target is **resident-defined functional ability under safety, consent, affordability and equity constraints**. Device utilization, alert volume, time-on-platform, conversation count and biomarker scores are secondary measures, not proxies for success.

This proposal does not make AgeWell a medical device, clinical decision-support system, care provider or autonomous caregiver. Any future medical-purpose function, clinical deployment or physical assistance requires its own intended-purpose, regulatory, clinical, human-factors and safety assessment.

## New semantic foundation: WHO ICF and the capacity–performance gap

AgeWell should align its functional model with the WHO **International Classification of Functioning, Disability and Health (ICF)** rather than create a competing ontology. WHO describes ICF as the international classification for functioning and disability, including environmental factors, and states it is openly permitted for use across WHO Member States under WHO governance ([WHO ICF](https://www.who.int/standards/classifications/international-classification-of-functioning-disability-and-health)).

The critical ICF distinction is:

- **Capacity:** what a person can do under standardized conditions.
- **Performance:** what the person actually does in their current environment.
- **Environmental factors:** barriers and facilitators that influence performance.

WHO's ICF guidance describes performance as functioning in the person's current real-world environment and capacity as ability assessed in a standardized environment. Environmental factors are coded from the person's perspective; an element may be a facilitator for one person and a barrier for another ([ICF manual, performance/capacity](https://iris.who.int/bitstream/handle/10665/42407/9241545429-eng.pdf), [environmental factors](https://iris.who.int/bitstream/handle/10665/42407/9241545429-eng.pdf)).

This gives AgeWell a better research target: **measure and reduce avoidable capacity–performance gaps**, without assuming every gap is environmental or that the person is at fault. Preserve the measures separately; do not collapse them into a proprietary capability score.

For activity/participation codes, keep performance and capacity qualifiers separate. For environmental-factor codes, capture barrier/facilitator direction and qualifier. Pin WHO ICF release 2026-01 for this schema version. The WHO ICF browser lists 2026-01 as the latest release as of 17 December 2026; future annual updates require explicit version migration and fixture revalidation. A code alone is not an assessment instrument. See the [WHO ICF release browser](https://icd.who.int/browse/releases/icf/en).

## Assistive technology is a service system, not a device catalogue

WHO defines assistive technology as assistive products **and their related systems and services**. Its estimates indicate that more than 2.5 billion people need one or more assistive products and that need will exceed 3.5 billion by 2050; the WHO data portal reports that two in three people aged 60+ need at least one assistive product. Access gaps are especially severe in lower-income settings ([WHO fact sheet](https://www.who.int/news-room/fact-sheets/detail/assistive-technology), [WHO data portal](https://www.who.int/data/gho/data/themes/assistivetech)).

Therefore, AgeWell should measure the full service lifecycle:

1. Identify a resident-defined functional goal and relevant need.
2. Assess options with the resident and qualified personnel.
3. Select, procure, loan or adapt a product.
4. Fit, configure and train the resident/caregiver.
5. Maintain, repair and provide continuity during servicing.
6. Reassess fit, use, abandonment, outcomes and adverse events.
7. Reuse, refurbish or dispose of the product responsibly.

WHO's assistive-technology agenda emphasizes people, policy, products, provision and personnel. AgeWell should reflect all five; a high-performing device that cannot be fitted, afforded, repaired or supported is not a successful intervention.

Architecture implications:
- Mycelix Commons should coordinate eligible service offers, inventory/loans, transport and repair using existing care, mutual-aid and resource domains.
- Mycelix Health remains the authority for protected clinical assessment and related consent.
- Symtropy can provide device engineering and qualification evidence, but not certify products by itself.
- Sol-Atlas can map access to fitting, repair and support services without exposing residents' locations.
- Symthaea may explain options and prepare questions; it must not independently prescribe a product or override professional fitting.

The proposed device/service passport should record product identity/configuration, intended use, qualification status, fit-record reference, responsible provider, maintenance status, repair history, software/firmware version where relevant, recall/out-of-service state and end-of-life status. For example, in the WHO ICF classification, e1602 is the category for products and technology of urban land development; its published description includes kerb cuts, ramps, pathways, signposting and street lighting. The CCG schema pins the 2026-01 release, and implementation must resolve the code against that exact release before production use; the JSON schema currently checks structural format, not full WHO code membership. It must not imply regulatory approval or clinical suitability.

## Evidence and opportunity

Stats SA's 26 February 2026 Healthy Ageing report records 6.6 million people aged 60+ in 2025 (10.5% of the population), up from 3.6 million in 2002. The report also highlights gender, health-service access, household and economic disparities; AgeWell must be designed for those differences, not only affluent retirement settings ([Stats SA report](https://www.statssa.gov.za/?p=19307)).

The WHO ICOPE second-edition handbook (2025) provides a practical four-step pathway: basic assessment, in-depth assessment, personalized care planning, and implementation/monitoring. Its domains include cognition, mobility, vitality, vision, hearing, psychological capacity, urinary incontinence, caregiver support and social support. AgeWell should map to this framework rather than invent a proprietary age score.

Recent evidence supports an intervention-first, cautious approach:

- A 2026 systematic review of home-hazard assessment/modification pooled 10 RCTs (3,191 participants) and reported lower fall incidence (OR 0.69) and medically attended falls (OR 0.59). A modest increase in recorded fall-related injuries was also observed (OR 1.19), reinforcing the need to define reporting and ascertainment consistently ([review](https://pubmed.ncbi.nlm.nih.gov/41874897/)).
- A 2026 scoping review of embodied robots in rehabilitation for older adults included 11 studies and concluded that evidence was too heterogeneous and preliminary for comparative-effectiveness claims; device-specific safety reporting was often insufficient ([review](https://pubmed.ncbi.nlm.nih.gov/42643471/)).

- A 2026 systematic review of 30 smart-home studies found potential benefits for safety, independence and quality of life, but substantial heterogeneity and persistent barriers involving privacy, cost, reliability and digital literacy.
- A December 2026 meta-analysis of 19 socially assistive robot RCTs (2,121 participants) found improvements in cognition and selected psychological outcomes, but no consistent benefit across intrinsic-capacity domains; participants receiving robot interventions recorded fewer daily steps. This warns against assistance that inadvertently displaces resident activity.
- A 2026 review of 34 care-robot RCTs (2,476 participants) found low/very-low certainty for most outcomes and prediction intervals that included no effect in new settings. Robots should be adjuncts to human care, not substitutes.
- A widely cited analysis estimated small meaningful changes around 0.5 SPPB points and 0.05 m/s gait speed. These are reference estimates, not universal thresholds.

The opportunity is to connect proven human-led interventions to better coordination, appropriate environmental adaptation and robust outcome measurement—not to claim that an AI companion or sensor network itself extends lifespan.

## Public-repository foundations and boundaries

This proposal is grounded in public repositories and does not depend on or modify the private monorepo.

| System | Existing public foundation observed | AgeWell role | Boundary to respect |
|---|---|---|---|
| [Mycelix Health](https://github.com/Luminous-Dynamics/mycelix-health) | Patient, provider, records, consent, FHIR bridge/mapping and health-crypto/ZK work are documented. The FHIR bridge README lists Patient, Observation, Condition, MedicationRequest, AllergyIntolerance, Immunization, Procedure, DiagnosticReport and CarePlan mappings. | Clinical record references, healthcare interoperability, consent integration, provider credential references and clinical governance boundaries. | Repository documents disagree about active zomes and maturity. CONTRACT.md describes 17 active zomes; README and SCOPE_AUDIT describe broader inventories. Audit pinned source and executable conformance before relying on a capability. CONTRACT.md explicitly says CDS checks are best-effort, not authoritative. |
| [Mycelix](https://github.com/Luminous-Dynamics/mycelix) | Commons DNA declares care-related domains; public code includes care matching and care-timebank concepts. | Community care requests/offers and mutual-aid coordination, subject to verified credentials and resident authorization. | The inspected care-matching coordinator contains a placeholder trust score of 0.5. It must never be used as verified provider competence, authority or safety. |
| [Symthaea](https://github.com/Luminous-Dynamics/symthaea) | README documents a healthcare ZK range-proof primitive, selective disclosure research and an explicit research-correction process. | Bounded interaction, summaries, uncertainty-aware planning, evidence retrieval and optional privacy-preserving attestations. | A ZK proof establishes a statement about supplied data under a circuit; it does not prove sensor accuracy, clinical interpretation or patient safety. README disclaims HIPAA/eIDAS certification. |
| [Sol-Atlas Leptos](https://github.com/Luminous-Dynamics/sol-atlas-leptos) | Public Cargo metadata describes a Leptos WebGL globe; sol-atlas-core supplies shared geo types/math and uses H3. | Proposed AgeSpace layers for service accessibility, community assets and environmental context. | The inspected package is described around energy infrastructure, vaults and maglev corridors. Indoor mapping, wheelchair routing and age-friendly accessibility are new work, not existing demonstrated capabilities. |
| [Symtropy](https://github.com/Luminous-Dynamics/symtropy) | Public architecture documents N-dimensional rigid-body physics, collision detection, constraints and replay. Open work includes an exoskeleton demo and pHRI variable-admittance/passivity and tactile-coupling qualification threads ([#5702](https://github.com/Luminous-Dynamics/symtropy/issues/5702), [#4754](https://github.com/Luminous-Dynamics/symtropy/issues/4754), [#4728](https://github.com/Luminous-Dynamics/symtropy/issues/4728)). | Reuse the existing PHRI programme as the physical-assistance research boundary; add older-adult assistive tasks as benchmark scenarios rather than creating a parallel robotics stack. | These issues are research/qualification work, not personal-care robot certification or clinical validation. The architecture's determinism notes do not guarantee cross-platform bitwise equality. Simulation is not physical safety evidence. |

### Integration decision

Keep the Capability and Care Graph (CCG) as an AgeWell domain model. Do not duplicate patient identity, clinical records, consent, provider credentials or community-care service registries that already have owners elsewhere.

Use versioned adapters:
- CCG to Mycelix Health/FHIR for clinically governed assessments, observations and care-plan references.
- CCG to Mycelix Commons for care-service coordination, only after verified credentials and explicit authorization.
- CCG to Sol-Atlas for privacy-filtered environmental and accessibility facts.
- CCG to Symthaea for proposals and summaries; Symthaea does not gain authority to execute.
- CCG to Symtropy for simulation/test outputs and, only after separate qualification, device capability declarations.

## Paradigm shifts

### 1. From age scores to capability trajectories
Do not reduce a person to a single biological-age, frailty or model-generated risk score. Preserve domain-level measurements, goals, context, uncertainty and change over time. A person can have stable intrinsic capacity but lose independence because their environment becomes inaccessible.

### 2. From monitoring to capability restoration
For each problem, first ask whether an environmental, social or workflow change removes the barrier. Repositioning storage, improving lighting, adapting a bathroom, arranging transport or improving hearing access may be safer and cheaper than adding a robot or sensor.

### 3. From task automation to agency-preserving assistance
Prefer the least intrusive support that helps the resident perform the activity they value. Do not optimize for tasks completed by machines. Measure choice, effort, participation and independence.

### 4. From prediction to decision-quality evidence
An anomaly is not a diagnosis; inactivity is not proof of a fall; a low model score is not proof of incapacity. Record the observation, source, uncertainty and appropriate next step. Abstain and ask for human observation when information is inadequate.

### 5. From centralized surveillance to data minimization
Camera-free and local-first should be the default where the use case permits. Collect the minimum necessary signal, retain it only for a defined purpose and period, and expose derived observations rather than raw streams wherever possible.

### 6. From an AI caregiver to an accountable care network
Resident, family, community worker and clinician have different roles. Permission to view information is not permission to decide, edit a plan, prescribe, transfer a person or control a device. Authority must be scoped, current, attributable and revocable.

### 7. From one-size-fits-all to evidence-based pathways
Start from WHO ICOPE and locally appropriate validated measures. Personalization changes how a care plan is implemented; it must not silently change clinical thresholds, invent diagnoses or replace professional judgment.

### 9. From maximal automation to minimum-sufficient, preference-concordant support

For a resident-defined goal, propose the least intrusive support that the person prefers and that is compatible with the authorized care plan and safety constraints. Candidate supports may include environmental modification, task adaptation, human/community assistance, assistive technology or professional assessment. This is not a rigid ladder: urgent clinical pathways and resident preferences may change the order, and the system must never delay required care to try a cheaper option first.

The assistant may compare options and explain trade-offs, but the resident and authorized care team retain decision authority. Refusal, pause, correction and withdrawal are first-class outcomes, not non-compliance.

Measure whether support preserves the person's chosen activity, not simply whether the task was completed by somebody or something else. This guards against the risk that automation can reduce movement or participation even while making services appear more efficient.

### 8. From isolated devices to interoperable systems
Use FHIR and established clinical terminology where appropriate; retain a Luminous domain model behind stable adapters. Design for graceful offline operation without allowing stale authority or clinical information to authorize high-risk actions.

## Proposed architecture

1. **Resident and care network:** goals, preferences, self-report, clinician/caregiver observations and support relationships.
2. **Capability and Care Graph:** temporal functional assessments, activities, environmental constraints, interventions, outcomes and adverse events.
3. **Mycelix Health:** clinical records, provider identity/credentials, consent and FHIR exchange.
4. **Mycelix Commons:** community service requests/offers and coordination, subject to verified credentials and explicit authority.
5. **Symthaea:** bounded assistant and evidence-grounded planning. Every generated action is a proposal, not authority.
6. **Sol-Atlas AgeSpace:** environmental and community accessibility layers with uncertainty and provenance.
7. **Symtropy:** simulation/test tooling for assistive mechanisms; no unsupervised physical interaction in the initial programme.
8. **Independent assurance:** policy enforcement, audit, risk controls, incident review and outcome verification outside the generative model.

## Non-negotiable invariants

- No diagnosis, prescribing, medication change or clinical triage solely by generative model.
- No automated capacity determination, guardianship decision or override of a resident's valid choice.
- No physical actuation without a device-specific safety case, verified authority and independent interlock.
- No raw PHI or identifiable sensor stream on a public/shared ledger by default.
- No ZK attestation interpreted as proof of source-data accuracy or clinical truth.
- No silent data loss during FHIR import/export; unsupported fields/resources are reported or quarantined.
- No use of placeholder trust values for caregiver authorization.
- No inference of normality from missing, stale, failed or unobserved data.
- No success claim based only on build, unit tests, simulation, adoption or alert counts.

## Safety, privacy and South African deployment

- Obtain ethics review, appropriate consent, clinical governance and a registered/qualified delivery partner before enrolling residents in research or care pilots.
- Complete a POPIA privacy impact assessment and define responsible-party/operator roles, purposes, retention, access, breach handling and cross-border transfer requirements.
- Verify SAHPRA classification and intended purpose before deploying medical-purpose software or devices.
- Classify each physical system by intended purpose and actual use before selecting standards. ISO 13482 Edition 2 is under publication as of 17 December 2026 and covers service robots in personal/professional applications while excluding medical applications. For medical robots intended to physically interact with patients for rehabilitation, assessment, compensation or alleviation of movement functions, IEC 80601-2-78:2019+Amd1:2024 is the published baseline located in this review; Edition 2 (IEC/DIS 80601-2-78) is under development following its 2026 DIS ballot. Electric wheelchairs have a separate ISO 7176 series; ISO 7176-1:2014 was confirmed current in 2026. These references are a starting point, not a complete conformity assessment or a substitute for regulatory classification.
- Design for intermittent connectivity, power interruptions, local language, accessibility, low digital literacy, repairability and constrained budgets.
- Offline mode may support low-risk local functions and encrypted queueing. High-risk actions require fresh authority; offline operation must not bypass revocation, identity or device interlocks. Use short-lived cached permissions and fail closed for high-risk acts.
- Resident-level locations must not appear in public maps. Community outputs require aggregation and disclosure-risk review.

## Delivery sequence

### Phase 0 — evidence and baseline
- Resolve Mycelix Health README/CONTRACT/SCOPE_AUDIT discrepancies.
- Audit buildable FHIR, consent and health zome paths at a pinned commit.
- Audit Mycelix Commons care-plan and care-matching zomes; remove placeholder trust from authorization paths.
- Confirm Sol-Atlas data structures and AgeSpace extension point.
- Confirm Symtropy simulation modules and limitations at a pinned commit.
- Write threat model, data-flow map, intended-purpose boundary and pilot protocol outline.

### Phase 1 — software-only demonstrator
- Implement CCG types and synthetic fixture data.
- Implement FHIR mapping tests for a small declared subset.
- Implement permission/authority test harness with revoked, expired, delegated, emergency and offline cases.
- Add one home/neighborhood accessibility fixture.
- Add a Symthaea proposal-only interface with uncertainty and source provenance.
- Use Symtropy only for simulation records, never clinical or physical qualification claims.

### Phase 2 — co-design and usability
Co-design with older adults, caregivers, occupational therapists, community workers and clinicians. Test voice, text, tactile and multilingual interfaces, including users aged 80+, sensory limitations and low digital literacy.

### Phase 3 — supervised field feasibility
Work with a registered care provider and independent clinical/research partner. Start with capability assessment, environmental modifications and care coordination. Pre-register feasibility, safety, workload, privacy and outcome measures. Do not claim efficacy from a small feasibility pilot.

### Phase 4 — comparative effectiveness
Only after feasibility and safety gates pass, conduct a suitably powered controlled study with prespecified endpoints, independent evaluation, adverse-event review, subgroup analysis and cost-effectiveness.

## Follow-on execution workstreams

The proposal is intentionally distributed across existing public repositories:

- [Mycelix Health PR #382](https://github.com/Luminous-Dynamics/mycelix-health/pull/382) — architecture, CCG, schema, synthetic fixture and benchmark proposal.
- [Mycelix Health issue #383](https://github.com/Luminous-Dynamics/mycelix-health/issues/383) — typed CCG/FHIR conformance work after schema review.
- [Mycelix issue #6986](https://github.com/Luminous-Dynamics/mycelix/issues/6986) — make the care-matching trust factor explicitly advisory or credential-backed; never treat the placeholder 0.5 as verification.
- [Mycelix issue #6996](https://github.com/Luminous-Dynamics/mycelix/issues/6996) — coordinate the assistive-technology lifecycle (needs, fitting, loans, training, repair, reassessment and reuse).
- [Symthaea issue #14501](https://github.com/Luminous-Dynamics/symthaea/issues/14501) — bounded, proposal-only CCG reasoning with uncertainty, provenance and hard-negative tests.
- [Sol-Atlas issue #1018](https://github.com/Luminous-Dynamics/sol-atlas-leptos/issues/1018) — privacy-preserving AgeSpace accessibility layers and route-data quality.
- [Symtropy AgeWell pHRI issue #8168](https://github.com/Luminous-Dynamics/symtropy/issues/8168) — adapt existing exoskeleton/pHRI qualification to older-adult assistive task scenarios.
These are tracking artifacts, not completed implementation. Each workstream must pin source and report tests, evidence class, open hazards and validation status separately.

## Industry comparison

This is a comparison of public product descriptions, not an independent product test.

| Example | Publicly described strength | AgeWell differentiation to test |
|---|---|---|
| [ElliQ](https://elliq.com/) | Direct-to-consumer/partner companion product: conversation, reminders, medication and pain tracking, gentle exercise suggestions, creative activities, video calls and family/care-team connection. | Do not compete on companionship alone. Test whether resident-defined goals, ICF capacity/performance context, opt-in engagement and longitudinal functional outcomes add value beyond a companion experience. [Vendor product description](https://elliq.com/). |
| [Nobi](https://www.nobi.life/) | Senior-living room system combining lighting, configurable pre-event alerts, fall detection, nurse-call features and resident/night insights; its 2026 documentation describes privacy options and monitoring configuration. | Complement room-level sensing with goal-linked environmental changes, whole-home/community accessibility, data minimization and independently measured functional outcomes. [Vendor fall-management overview](https://www.nobi.life/fall-management), [2026 product documentation](https://docs.nobi.cloud/en-us/discover-insights/fall-prevention-and-preventive-care-features/). |
| [SafelyYou](https://www.safely-you.com/) | Fall detection and post-event video review; 2026 integrations put alerts and resident data into PalCare (13 Oct 2026) and synchronize resident/level-of-care data from ECP (13 Nov 2026). | Do not claim superior fall detection. Test differentiated value in camera-minimized options, ICF capability trajectories, resident authority, preventive environmental interventions and cross-vendor interoperability. [PalCare integration](https://www.safely-you.com/news/palcare-integration-pr/), [ECP integration](https://www.safely-you.com/news/safelyyou-integrates-with-ecp-to-keep-resident-data-current-behind-ai-fall-detection/). |
| [Birdie](https://www.birdie.care/) | Home-care operations platform. SmartPlans (launched 9 June 2026) records/transcribes initial assessments and drafts care-plan answers for human review; Birdie also describes analytics, visit history and later AI workflow extensions. | Keep human review, but connect documentation to structured capability trajectories, environmental barriers, care outcomes and transparent authority. Reduce admin burden without creating a competing care-management platform. [SmartPlans launch](https://www.birdie.care/blog/smartplans-announcement), [2026 product review](https://www.birdie.care/blog/birdies-year-in-review-2026). |

These products occupy different categories—consumer companion, room-level safety system, fall-detection workflow and home-care operations. There is no honest single leaderboard. Compare each against its strongest relevant task, then test integrated AgeWell against usual care and active comparators. Vendor-reported scale or product descriptions are not independent efficacy evidence. Direct comparison requires common protocols, equivalent datasets, independent evaluation and transparent geography/pricing assumptions.

## External references

- [WHO ICOPE handbook, second edition (2025)](https://www.who.int/publications/i/item/integrated-care-for-older-people-%28-icope%29-guidance-for-person-centred-assessment-and-pathways-in-primary-care)
- [WHO Age-Friendly Cities and Communities](https://www.who.int/initiatives/age-friendly-world)
- [WHO International Classification of Functioning, Disability and Health (ICF)](https://www.who.int/standards/classifications/international-classification-of-functioning-disability-and-health)
- [WHO ICF browser — releases, including 2026-01](https://icd.who.int/browse/releases/icf/en)
- [WHO ICF e1602 — products and technology of urban land development](https://icfeducation.org/wp-content/uploads/2023/09/ICF_English-Red-Book.pdf)
- [WHO ICF manual — performance, capacity and environmental factors](https://iris.who.int/bitstream/handle/10665/42407/9241545429-eng.pdf)
- [HL7 FHIR R4](https://hl7.org/fhir/R4/)
- [interRAI status and outcome scales](https://interrai.org/applications/status-and-outcome-scales/)
- [Meaningful change in physical performance measures](https://pubmed.ncbi.nlm.nih.gov/16696738/)
- [2026 smart-home systematic review](https://pubmed.ncbi.nlm.nih.gov/42340095/)
- [2026 home-hazard assessment/modification meta-analysis](https://pubmed.ncbi.nlm.nih.gov/41874897/)
- [2026 scoping review of rehabilitation-oriented robots for older adults](https://pubmed.ncbi.nlm.nih.gov/42643471/)
- [2026 operationalization of a geriatric ICF brief core set](https://link.springer.com/article/10.1186/s12877-026-08810-y)
- [2026 socially assistive robot meta-analysis](https://pubmed.ncbi.nlm.nih.gov/42987450/)
- [2026 care-robot RCT review](https://www.jmir.org/2026/1/e95232/)
- [ISO 13482 second-edition status](https://www.iso.org/standard/83498.html)
- [IEC 80601-2-78:2019+Amd1:2024 medical-robot baseline](https://webstore.iec.ch/en/publication/93014)
- [IEC/DIS 80601-2-78 Edition 2 status](https://www.iso.org/standard/90453.html)
- [ISO 7176-1 wheelchair static-stability testing](https://www.iso.org/standard/56817.html)
- [Stats SA: Healthy ageing in South Africa, 2002–2024](https://www.statssa.gov.za/?p=19307)

## Developer quickstart (schema-level validation only)

From the repository root:

```bash
python -m pip install -r scripts/agewell/requirements.txt
python scripts/agewell/validate_ccg.py
python -m unittest scripts.agewell.test_validate_ccg -v
```

The validator checks JSON shape, provenance/status invariants, and selected ICF schema semantics against synthetic fixtures. It does not verify WHO code membership beyond the schema's structural checks, validate an assessment instrument, establish source authenticity, verify consent in Mycelix, prove FHIR interoperability, or make any clinical decision. Pin the WHO ICF 2026-01 release and consult the live WHO browser before adding or changing codes.

## Claims discipline

This is a proposed architecture and work programme. It does not claim that AgeWell, CCG, AgeSpace, clinical workflows, medical-device software, robots or longevity interventions are implemented, clinically validated, secure by certification, or ready for deployment. Each capability must be established by pinned source, reproducible tests, independent review and, where applicable, clinical/regulatory evidence.


## v0.2 extension: care-task eligibility and evidence quality

AgeWell now has a non-production Python reference contract for task-specific credential eligibility and resident consent:

- [Care eligibility and consent contract v0.1](CARE_ELIGIBILITY_POLICY_V0_1.md)
- [LACB benchmark specification v0.2](LACB_BENCHMARKS_V0_2.md)
- [Mycelix care-matching ranking PR #7008](https://github.com/Luminous-Dynamics/mycelix/pull/7008)
- [Mycelix credential/revocation integration issue #7010](https://github.com/Luminous-Dynamics/mycelix/issues/7010)

Run the reference-policy adversarial tests from the repository root:

~~~sh
python3 -m unittest scripts.agewell.test_eligibility_reference -v
~~~

The reference distinguishes allow, deny, indeterminate and not_required. Its current local test suite has 43 named unit tests and exercises 15,360 deterministic credential-state combinations; it is still only a Python reference model, not the production Holochain or consent boundary. A missing revocation record, stale revocation check or unavailable verification source is not treated as evidence of an active credential. A task that does not require a credential remains subject to consent and all other applicable controls. This package is a test contract only; authoritative identity, revocation, consent, role and task-policy enforcement still require production integration and review.

### Evidence update, 17 December 2026

The older-adult-only socially assistive robot synthesis includes 19 RCTs and 2,121 participants. It reports selected cognitive and psychological benefits but not consistent effects across intrinsic-capacity domains; robot groups also recorded fewer steps. A separate cross-population care-robot review includes older-adult and pediatric trials and reports low/very-low certainty for most outcomes. LACB v0.2 therefore adds an assistance-displacement track and keeps population-specific conclusions separate.

WHO's 2026 African assistive-technology workshop organized its recommendations around the GATE five pillars and highlighted financing, provision, workforce, user empowerment and data-system needs. LACB v0.2 extends the benchmark from product performance to the whole access system.
