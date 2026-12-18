# AHR Research and Validation Plan v0.1

**Date:** 18 December 2026  
**Status:** proposed research programme; no human efficacy established.

## 1. Research question

Can a person achieve a meaningful, task-relevant improvement in alertness, vigilance or cognitive performance through an intervention strategy that is prospectively tested, individually evaluated and shown not to compromise pre-specified sleep, recovery, safety, autonomy or burden guardrails?

This is not the question “can we create a stronger stimulant?” Nor is it “can we predict a readiness score?” The intended contribution is a transparent research system that measures outcomes, estimates individual response under controlled designs, accounts for delayed effects and reports uncertainty honestly.

## 2. Paradigm shifts

### 2.1 Capability vectors, not a universal readiness scalar

Represent vigilance, accuracy, working memory, executive function, subjective energy, sleep, next-day function, adverse effects, burden and agency as separate endpoints. Do not collapse these into a single score. A speed improvement can coexist with worse accuracy or sleep.

### 2.2 Measurement only when it is useful

Assessment has costs: time, interruption, practice effects, fatigue, privacy exposure and dropout risk. Use expected value of sample information as a research design concept, but validate it prospectively. Do not repeatedly test a participant merely because the app can.

### 2.3 Randomized individual experiments before adaptive automation

Start with pre-specified, randomized and counterbalanced N-of-1 crossover experiments when scientifically appropriate. Establish intervention effect and carryover before using micro-randomized trials or contextual bandits. Adaptive systems must not change their own evaluation target during a confirmatory experiment.

### 2.4 Full temporal outcomes

Measure immediate, delayed, next-night and next-day outcomes. A benefit that fades quickly or shifts cost into sleep/recovery is not automatically a net improvement.

### 2.5 Evidence qualification separate from intervention authority

AHR can return “ready for independent review”; it cannot authorize a treatment, clinical action, device activation or drug use. Consent, clinician judgment, professional credentials and regulatory pathways remain separate authorities.

## 3. Work packages

| WP | Scope | Exit evidence |
|---|---|---|
| WP1 Measurement | PVT-10 reference and separate short/mobile instrument; device/input/display timing; repeatability and practice effects | Physical timing report, instrument version, test-retest reliability, Bland–Altman and missingness report |
| WP2 Protocol | Pre-registration, outcome orientation, randomization, counterbalancing, washout/carryover assumptions, stop rules | Frozen protocol and machine-readable protocol digest |
| WP3 Estimation | Treatment, period, time trend, carryover and autocorrelation; N-of-1 plus hierarchical aggregation | Simulation-based calibration, exact small-case checks, prospective predictive validation |
| WP4 Model criticism | Posterior SBC, Posterior SBC, predictive checks, prior sensitivity, posterior convergence and misspecification | Qualified sampler and held-out predictive diagnostics; unqualified models abstain |
| WP5 Decision | Separate benefit/harm endpoints; no compensation across guardrails; information/burden trade-off | Non-compensatory gate tests and decision receipts |
| WP6 External validation | Matched wearables and generic-rule comparators; independent replication | Preregistered head-to-head and replication reports |

## 4. Proposed instrument strategy

The 10-minute PVT is the primary vigilance reference for research where participant burden and protocol permit. A short mobile test is a separate instrument and must not be treated as interchangeable with PVT-10. Pahari et al. (2025) found high correlation between a 3-minute mobile PVT and a standard 10-minute PVT in 41 participants (mean RT r=0.96; median RT r=0.94), but also systematic/proportional differences and longer mobile RTs. High correlation does not establish interchangeability.

Instrument qualification must characterize:
- Display onset and input event timing with external hardware.
- Mean bias, variability, drift and device/browser/OS dependence.
- Response modality (keyboard versus touchscreen), hand/finger, environment and display-refresh rate.
- Lapses, false starts, omissions and speed–accuracy trade-offs.
- Test-retest reliability, practice effects and minimum detectable change.
- Missingness, accessibility and user-reported burden.

Do not adopt a universal millisecond threshold without demonstrating that it is appropriate for the instrument, task and smallest effect the study intends to detect.

## 5. Research methods

The 2026 review by Königorski et al. discusses digital N-of-1 designs, randomization/counterbalancing, carryover, repeated measurements, missingness, adherence and hierarchical aggregation. Use its design cautions:
- Design to avoid carryover when a scientifically justified washout is feasible; otherwise model lagged/carryover effects and acknowledge that individual carryover can be weakly identified.
- Randomize among informative balanced sequences rather than uniformly selecting from all possible sequences, many of which do not identify a treatment contrast.
- Preserve time ordering when observations are missing; do not silently drop missing periods in time-series analyses.
- Report participant-level uncertainty. Borrowing information from others must not erase rare responders or replace missing person-level harm observations with population averages.

## 6. Qualification gates

The current finite PCDP posterior work has not passed full-parameter partition-functional convergence. No person or participant should be assigned to a responder subgroup from that research code until exact small-case checks, prior SBC, data-conditional Posterior SBC, posterior predictive checks, rank-normalized convergence for label-invariant functionals and independent reproduction pass.

The Rust `ahr-core` gate is a small decision contract only. Its tests do not validate a clinical model or intervention.

## 7. Safety and governance

Initial intervention candidates should be non-pharmacological and low risk, such as carefully timed environmental/light changes, voluntary movement breaks and workload/interruptions management. Even these require individualized context, user consent and appropriate review. AHR does not advise sleep restriction or fatigue suppression.

Caffeine can be considered only as a later, properly reviewed active comparator. A 2025 meta-analysis of 31 trials (1,455 participants) reported small acute attention effects on accuracy (g=0.27) and reaction time (g=0.28), with accuracy showing a non-linear dose relationship. A separate randomized crossover trial in 23 men found sleep effects with 400 mg consumed within 12 hours of bedtime, while 100 mg did not significantly affect sleep in that sample. These studies do not establish an individually safe dose or justify self-experimentation. Cocaine is explicitly excluded.

No recruitment or human testing starts until an appropriate research ethics committee reviews the protocol and applicable South African and other regulatory requirements are determined. No regulatory classification is asserted here.

## 8. Definition of “better than SOTA”

Do not claim superiority from synthetic data, in-sample fit, an opaque score or a feature checklist. A defensible claim requires:
1. Locked model and protocol versions.
2. Same target population, device conditions and evaluation windows.
3. A fair baseline and active comparator.
4. Independent outcome measurement.
5. Prespecified primary endpoint and minimum meaningful effect.
6. Confidence/prediction intervals, missing-data and subgroup analyses.
7. Sleep, harms, burden, autonomy, accessibility and cost outcomes.
8. Prospective validation and independent replication.

## 9. Current status

This PR introduces a new Rust reference gate, protocols and benchmark definitions. It does not import the previous conversational AHR Python prototypes as production code. The prior synthetic results remain historical research artefacts and are not treated as validated clinical evidence. No human dataset, real user data, physical PVT calibration, human efficacy trial or industry head-to-head is included.
