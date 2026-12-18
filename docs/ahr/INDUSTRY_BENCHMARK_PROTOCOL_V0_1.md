# AHR Industry Benchmark Protocol v0.1

## 1. Positioning

AHR is not initially a wearable or a general readiness-score competitor. It is an independent cognitive measurement, experimental design and evidence-qualification layer that may interoperate with existing consumer platforms after privacy/permission and measurement qualification.

## 2. Public feature landscape (18 December 2026)

| Platform | Publicly described emphasis | What AHR should independently test |
|---|---|---|
| Oura | Readiness contributors grouped around recovery, sleep and body balance, compared with personal baselines | Incremental prediction of direct cognitive outcomes beyond wearable signals |
| WHOOP | Recovery based on HRV, RHR, respiratory rate, sleep, skin temperature and related signals. Its 15 Dec 2026 Behavior Insights compares journaled habits with Recovery after at least five "yes" and five "no" observations within 90 days; WHOOP describes these as associations, not causes. | Test whether randomized intervention contrasts add evidence beyond observational habit/recovery associations, using direct cognition and delayed sleep outcomes |
| Apple Watch | Readiness score incorporates activity, daytime/overnight vitals and sleep; Apple states it is a general wellness feature, not a substitute for medical judgment | Calibration and incremental predictive value for task-specific cognitive outcomes |
| Garmin | Training Readiness / Body Battery and physical training metrics | Whether physical readiness captures cognitive task performance or requires separate constructs |

Vendor features and scores change over time; this table is a feature-positioning summary from public documentation, not a product accuracy ranking.

## 3. Same-cohort comparison

A fair comparison requires:
- Same participants, time windows and target tasks.
- Device/model/firmware/app versions and valid permissions recorded.
- Independent cognitive reference outcomes (qualified PVT-10 and prespecified executive-function tests).
- Vendor scores frozen before held-out evaluation.
- Separate prospective calibration and temporal holdout.
- Missing-data and wear-time analysis.
- Subgroup results and uncertainty intervals.
- Consent, access, privacy, burden and cost included.

Do not compare proprietary score values directly across vendors; scales, input features and intended purposes differ. Do not imply vendor scores are ground truth.

## 4. Prediction competition

Primary question: does each score predict independently measured task-specific outcomes at a prespecified horizon? Report calibration intercept/slope, Brier/log score where appropriate, discrimination, calibration across device/context subgroups, incremental value over simple baselines, missingness and uncertainty. A complex AHR model must beat a locked simple baseline on held-out participants/time, not merely in-sample fit.

## 5. Intervention competition

Separate the prediction study from a randomized intervention study. Compare AHR's locked policy with usual routine and a transparent generic policy. Use the same intervention options, eligibility, user choices, measurement windows and harm outcomes. Report intervention burden, user override/refusal, sleep, next-day function and adverse outcomes. Do not infer causal benefit from an observational habit/recovery association.

## 6. Superiority claim requirements

A “better than SOTA” claim requires a preregistered head-to-head or independently reproduced public benchmark, same-target population and task, equivalent hardware/measurement conditions, locked evaluation, confidence intervals, independent replication and complete harms/burden/privacy reporting. Otherwise label the result as a design hypothesis or feature difference.
