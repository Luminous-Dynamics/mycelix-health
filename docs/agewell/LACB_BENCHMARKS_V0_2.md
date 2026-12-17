# LACB — Luminous Aging and Capability Benchmark v0.2

**Status:** proposed benchmark extension; targets below are design goals, not achieved results or clinical guarantees.  
**Date:** 17 December 2026  
**Supersedes:** v0.1 track list where explicitly extended; it does not discard prior tracks.

## 1. Benchmark thesis

LACB evaluates whether a support pathway improves a person's ability to live the life they value, while preserving agency, dignity, privacy, affordability, safety and equitable access. It does not rank products by sensor count, automation rate, alerts emitted, AI conversations, robot utilization or biometric novelty.

No single leaderboard can fairly compare a fall-detection product, an assistive-product service, a care-plan workflow tool, a social robot and a functional-rehabilitation intervention. LACB therefore uses task-matched benchmark families with shared measurement and governance requirements, plus a cross-family system-level evaluation of the resulting care pathway.

## 2. Existing tracks retained

LACB-01 Capability; LACB-02 Well-being; LACB-03 Environment; LACB-04 Care operations; LACB-05 Trust; LACB-06 AI reliability; LACB-07 Device safety; LACB-08 Longevity evidence; LACB-09 Agency-preserving support; and LACB-10 Assistive-service lifecycle remain in scope as defined in v0.1.

## 3. New tracks

| Track | Evaluation target | Core measurements |
|---|---|---|
| LACB-11 Credentialed task eligibility | Distinguish a recommendation from task-specific eligibility and action authority. | False eligibility, false exclusion, indeterminate rate, issuer/holder/type/scope/jurisdiction correctness, revocation freshness, consent enforcement and decision provenance. |
| LACB-12 Assistance displacement | Detect whether technology replaces resident activity, meaningful human contact or beneficial physical movement. | Resident-selected activity participation, steps where valid/relevant, human-contact time, avoidable substitution, resident-reported agency and adverse effects. |
| LACB-13 Access-system performance | Evaluate the whole WHO-GATE assistive technology system, not just a product. | Five-P coverage: people, policy/finance, products, provision and personnel; unmet need, time-to-provision, fitting, training, service continuity, repair, reuse and total cost. |
| LACB-14 Comparative evidence quality | Make cross-study and industry comparisons reproducible and fair. | Preregistered endpoints, active comparator, denominators, risk of bias, confidence and prediction intervals, missingness, subgroup performance, adverse events, cost-effectiveness and replication. |
| LACB-15 Serviceability authority and concurrency | Evaluate whether a product instance is actually permitted to enter a new use session under fresh, authoritative state. | False ALLOW with active/overlapping holds; stale/unknown recall or hold state; replayed or forked event history; unauthorized release; expired/missing permit; owner-cell outage; hold-versus-permit race; time-to-denial propagation; repair continuity. |

## 4. Task-matched benchmark families

### A. Functional support and rehabilitation

Compare intervention plus usual support with usual care or an attention-matched active comparator. Use an outcome chosen before the study and appropriate to the goal: SPPB, gait speed, validated ADL/IADL, task-specific performance, or resident-defined goal attainment. Report assessor protocol, baseline function, between-group effect, confidence interval, responder distribution, adverse events and follow-up. A change in daily steps alone is not proof of improved function.

Reference anchors sometimes used in mobility studies include approximately 0.5 SPPB points and 0.05 m/s gait speed for small meaningful changes. Treat these as context-dependent anchors, not universal thresholds or a substitute for population-specific validation.

### B. Ambient sensing and fall-risk workflows

Evaluate event-level sensitivity, specificity, positive predictive value, false alerts per resident-day, detection latency, uptime, coverage gaps, human response time, and clinically adjudicated outcomes. Include missing sensor, occlusion, multiple occupants, pets, bathroom privacy, lighting changes, offline state and consent withdrawal. A detector's event metric must not be conflated with reduced falls or injury; those require an appropriate controlled study.

### C. Care workflow and documentation assistants

Compare with existing workflow using identical case mix and denominators. Measure staff time, correction burden, omitted/incorrect facts, handover completeness, missed tasks, resident understanding, care-plan concordance and downstream workload. Report human review time, error severity and escalation rate—not just raw transcription speed or records produced.

### D. Socially assistive robots and conversational systems

Use attention-matched controls where possible and include engagement, resident preference, cognition/psychological outcomes, social connection, activity displacement, caregiver burden, maintenance, accessibility and cost. Measure whether support complements or substitutes for human relationships and physical activity. Do not generalize one robot platform's results to all robots.

### E. Assistive product services

Measure the full service pathway: identified need → assessment → product selection → procurement/loan/adaptation → fitting → training → maintenance → repair → reassessment → reuse/end-of-life. Report people whose needs remain unmet and products abandoned, not only successful handovers.

## 5. LACB-11 reference contract and adversarial cases

The reference decision model has four states: allow, deny, indeterminate, not_required. Credential requirement is separate from consent. not_required does not imply consent; indeterminate is non-authorizing; missing revocation records do not imply active credentials.

The current local reference suite contains 43 named unit tests and an exhaustive matrix of **15,360 deterministic credential-state combinations** across proof status, revocation status, holder/issuer/type/scope/jurisdiction matching, expiry, revocation freshness and evidence-digest presence. The matrix asserts that only fully valid/current/in-scope combinations may return allow. This is a result for the Python reference model only, not the production Holochain or consent boundary.

Run:

~~~sh
python3 -m unittest scripts.agewell.test_eligibility_reference -v
~~~

Initial deterministic cases must include forged/mismatched issuer, holder mismatch, unverified proof, invalid proof, source unavailable, duplicate/reissued identifiers, wrong type, wrong scope, wrong jurisdiction, expiry boundary, future issue time, missing evidence digest, revoked, suspended, missing revocation record, stale/future/missing revocation timestamp, revoked/unavailable consent, purpose/subject mismatch and tasks that do not require a credential.

Proposed engineering gates:

- Zero invalid required credentials treated as eligible in at least 10,000 deterministic adversarial cases.
- Zero protected-data disclosure or service execution where required credential eligibility or consent is false, unknown, stale or unavailable.
- 100% of policy outcomes produce an attributable receipt containing policy version, source references/digests, evaluation time, revocation check time and reason code.
- Deterministic replay of the same pinned evidence/policy/clock fixture produces the same outcome.
- Report false exclusion separately from false eligibility; do not hide missing/indeterminate evidence by silently dropping cases.

These tests are not a statistical proof of impossibility and do not establish legal or clinical eligibility. The 300-second freshness bound in the reference Python fixture is a configurable test parameter, not a universal revocation standard.

## 6. SOTA comparison protocol

Before comparing a vendor or research system, publish a benchmark card:

- target user, setting, task and intended purpose;
- baseline and comparator, population and inclusion/exclusion criteria;
- dataset provenance, sample size, event prevalence and denominators;
- outcome definitions, adjudication process and missing-data treatment;
- operating conditions, hardware, network, power and maintenance requirements;
- subgroup results and uncertainty intervals;
- privacy, consent, failure and abstention behavior;
- implementation, staffing and total cost of ownership;
- version, date, evaluator independence and conflicts of interest.

Do not claim “better than SOTA” from a synthetic test score or vendor feature comparison. A defensible superiority claim requires a head-to-head evaluation on a suitable common benchmark or a pre-registered comparative study. Otherwise label it as a design hypothesis or capability difference.

## 7. Evidence update informing v0.2

The December 2026 systematic review of socially assistive robots in older adults included 19 RCTs and 2,121 participants. Pooled analyses reported small cognitive improvement (SMD 0.21) and selected psychological improvement (SMD 0.45), with a loneliness estimate whose confidence interval only narrowly excluded zero. The robot groups also recorded fewer daily steps (SMD -0.38). The review found no significant benefit in several other intrinsic-capacity outcomes and no RCTs evaluating sensory capacity. This directly motivates LACB-12: evaluate displacement and resident activity, not just robot engagement. [PubMed review](https://pubmed.ncbi.nlm.nih.gov/42987450/)

A separate 2026 review of 34 care-robot RCTs pooled across older-adult and pediatric populations found only one statistically significant domain under its prespecified analysis; prediction intervals crossed the null in all seven domains and certainty was low or very low. It is a cross-population synthesis, not a 34-study older-adult-only estimate. [JMIR review](https://www.jmir.org/2026/1/e95232/)

A 2026 systematic review of 30 smart-home studies across 10 countries found potential benefits for ageing in place but heterogeneous populations, technology and outcomes, with privacy, cost, reliability and digital literacy barriers. It calls for longitudinal studies, standardized outcomes and cost-effectiveness evaluation. [PubMed review](https://pubmed.ncbi.nlm.nih.gov/42340095/)

WHO's 2026 African Regional assistive-technology workshop involved 89 participants from 14 countries and used the GATE five-pillar framework. Its priorities included financing, supply/provision, workforce development, user empowerment and data systems. [WHO workshop report](https://www.who.int/publications/m/item/WHO-HSD-HPS-PAM-2026.2)

Stats SA reports 6.6 million South Africans aged 60+ in 2025 (10.5% of the population). [Stats SA, 2026](https://www.statssa.gov.za/?p=19307)

## 8. Deployment sequence

1. Freeze public synthetic fixtures, seeds, expected outcomes and benchmark cards.
2. Run reference contract and schema tests locally; publish exact command, commit and results.
3. Run human-factors testing with older adults and caregivers, including age 80+, disability, multilingual and low-digital-literacy participants.
4. Run supervised feasibility with ethics approval, qualified partners, shadow mode, human review and incident procedures.
5. Only then run preregistered comparative-effectiveness studies with appropriate sample sizes, active comparators and independent assessment.

A benchmark pass is not clinical effectiveness, regulatory approval, certification or authorization to deploy a device in physical contact with a person.
