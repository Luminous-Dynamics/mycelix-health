# AHR SHARP Reproduction and Model-Comparison Protocol v0.1

**Date:** 18 December 2026  
**Status:** Research protocol; AHR has not reproduced SHARP yet.

## Purpose

AHR must not infer model superiority by treating cross-validation folds or repeated-CV scores as independent observations. The 2026 SHARP work is relevant because it redesigns repeated cross-validation using split-half structure to estimate fold/repetition dependence rather than assuming independence.

This protocol is deliberately separate from AHR's paired untouched-holdout bootstrap. The latter estimates descriptive paired uncertainty on a locked independent evaluation cohort. SHARP is an inferential procedure designed around a redesigned cross-validation experiment. They answer related but non-identical questions.

## Primary source and implementation

- Zeng et al. (2026), *Spurious model comparisons are widespread in biomedical artificial intelligence* (bioRxiv preprint; check publication status, revisions and corrections before each release): https://www.biorxiv.org/content/10.64898/2026.05.17.724301v2
- Official reference implementation: https://github.com/TianCZeng/sharp-cv

AHR must pin an exact source commit and package/environment digest before claiming reproduction. Do not silently reimplement from an abstract or use a moving default branch. Record the paper version, repository commit, dependency lock, dataset-generation code and all deviations.

## Estimands and design distinctions

Every benchmark must declare whether it estimates:

1. Expected predictive performance difference for a target population under a specified training procedure;
2. Performance difference conditional on one fixed training/evaluation split;
3. Prospective temporal generalization;
4. New-participant generalization;
5. New-site/device generalization.

These are not interchangeable. A test designed for repeated cross-validation must not be relabelled as a test for a single untouched holdout, and a participant bootstrap must not be used when the true independent unit is a site, household, episode or randomized cluster.

## Reproduction sequence

### R0 — Source integrity

- Pin exact SHARP paper version and source commit.
- Archive source files and dependency lock; compute SHA-256 digests.
- Record runtime, compiler/interpreter, BLAS and hardware.
- Confirm the implementation matches the paper's split-half, repetition, variance, correlation, test-statistic and interval definitions.
- Record all defaults and deviations.

### R1 — Reference examples

- Reproduce numerical examples and simulations reported by the source implementation where inputs are available.
- Compare against published tables/figures within declared Monte Carlo tolerance.
- Use deterministic seeds and report Monte Carlo standard errors.
- Any mismatch blocks a reproduction claim until explained.

### R2 — Null calibration

Vary independent observations, shared training data, overlapping folds, repeated-CV count, fold count, sample size, model complexity, paired/unpaired errors, heteroscedasticity, heavy tails, class imbalance, clustered participants/sites, longitudinal repeated measures, hyperparameter-selection leakage, feature-selection leakage, and multiple-candidate winner selection.

Report empirical Type-I error with binomial confidence intervals at prespecified alpha levels 0.01, 0.025, 0.05 and 0.10. Do not declare calibration from a point estimate alone.

### R3 — Power and interval quality

Vary effect size, sample size, outcome noise, model correlation and practical-equivalence margins. Report power, Type-I error, interval coverage, interval width, bias, probability of selecting the truly better model, false-winner rate for practically equivalent models, sensitivity to repetition count, runtime and memory.

### R4 — Matched comparator suite

Compare on identical simulated datasets and declared estimands:

- Naive paired t-test on fold scores (negative-control comparator; expected to fail under dependence);
- Corrected resampled t-test;
- Nadeau–Bengio corrected resampled test;
- Dietterich 5x2cv test;
- Bayesian correlated t-test, with prior sensitivity;
- SHARP;
- Paired untouched-holdout bootstrap (descriptive interval, not an inferential p-value);
- Participant/site/cluster bootstrap when that is the actual independent unit.

Do not force every method onto every design. Mark unsupported combinations as not applicable and explain why.

### R5 — AHR-specific stress tests

After generic reproduction passes, add participant-level repeated measures with person-specific baselines; rare responder and heterogeneous treatment-effect scenarios; time-varying treatment effects and carryover; device-specific PVT measurement error; missingness depending on fatigue, burden or perceived benefit; multiple cognitive and harm outcomes with non-compensatory decisions; model selection only on discovery data; and an untouched external participant/site cohort.

Keep model-comparison inference separate from causal intervention-effect inference. SHARP does not identify an intervention effect merely because it compares predictive models correctly.

## Proposed release gates

| Gate | Proposed acceptance | Evidence |
|---|---|---|
| SHARP-01 | Exact paper and implementation version pinned | Commit, source and environment digests |
| SHARP-02 | Published reference examples reproduced | Machine-readable comparison receipt |
| SHARP-03 | Null calibration assessed with Monte Carlo uncertainty | Type-I error tables and intervals |
| SHARP-04 | Power and interval coverage assessed across prespecified scenarios | Frozen simulation matrix |
| SHARP-05 | Comparator methods use matched estimands and data | Protocol-to-code mapping |
| SHARP-06 | Dependence, clustering and repeated measures challenged | Adversarial fixtures |
| SHARP-07 | Selection/tuning leakage has negative controls | Leakage challenge report |
| SHARP-08 | AHR holdout comparator remains labelled descriptive | API/schema test |
| SHARP-09 | No superiority claim without external validation and replication | Independent report |

Initial engineering targets, not universal statistical guarantees:

- At alpha 0.05, empirical Type-I error point estimate within 0.04–0.06, with uncertainty reported and adequate Monte Carlo replication.
- 95% interval coverage evaluated against 93%–97% as an initial screening band, with confidence intervals.
- No false-positive inflation as repetitions increase under the null.
- Power and interval width reported together; no method promoted on calibration alone.
- Every unsupported or assumption-violating scenario explicitly disclosed.

Simulation count must make Monte Carlo standard error small enough to distinguish acceptable calibration from meaningful inflation. At alpha 0.05, 10,000 replicates yield an approximate Monte Carlo standard error of 0.0022 under the null.

## Interpretation rules

- SHARP's reported performance is a published claim to reproduce, not an AHR result.
- AHR will report favorable and unfavorable results.
- A method calibrated but with negligible power is not an adequate solution.
- A method with high power but inflated false-positive rate is not acceptable.
- AHR's descriptive paired bootstrap is not a substitute for SHARP's inferential target.
- No vendor or AHR model is a winner until a preregistered, same-target, independent evaluation supports that claim.

## Next implementation step

Create a dependency-isolated benchmark adapter that invokes the pinned official SHARP implementation and emits normalized receipts. Keep the AHR Rust core dependency-free. Any Python/NumPy/scikit-learn environment used for reproduction belongs in a separate benchmark environment with a lockfile and must not become a runtime dependency of ahr-core.
