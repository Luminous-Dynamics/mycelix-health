# AHR Adaptive and Anytime-Valid Inference Research Note v0.1

**Date:** 18 December 2026  
**Status:** research direction; not implemented in ahr-core and not yet qualified for participant-facing use.

## 1. Why this matters

AHR's future value is not simply a model that predicts a person's response. It is a system that can learn from sequential evidence while respecting the scientific validity of the experiment and the participant's control over whether to continue.

Two relevant methods deserve separate treatment:

- **Formal causal estimands for N-of-1 trials.** Piccininni, Stensrud, Shahn and Königorski (published in *Statistics in Medicine*, December 2026; DOI 10.1002/sim.70858) define a U-CATE target for an individual and discuss assumptions under which it is identifiable. Their work distinguishes simple settings from more complex cases involving carryover, time trends, time-varying common causes and outcome-outcome effects; a time-varying g-formula is discussed for more complex causal models.
- **Anytime-valid inference.** Malenica, Guo, Gan and Königorski (PMLR 225, 2023) develop confidence sequences for N-of-1 trials, allowing valid interim inference under their design and assumptions. The motivation includes participant feedback/engagement and the possibility of stopping early when evidence is sufficiently strong.

These methods are complementary, not interchangeable. A causal estimand identifies what is being estimated; an anytime-valid procedure governs how evidence can be monitored over time.

## 2. Paradigm shift: participant-controlled sequential science

AHR should eventually support a participant-owned research process:

1. The participant chooses a meaningful task or capability goal.
2. The protocol defines a causal estimand and all outcomes before randomization.
3. The design randomizes only among informative schedules.
4. The participant can view interim results only when the analysis method supports valid sequential interpretation.
5. The participant can pause or withdraw at any time without penalty.
6. The system stops collecting measurements when the expected value of more information no longer justifies burden, subject to safety monitoring.
7. A completed result is still independently reviewed; interim confidence is not automatic action authority.

The user-facing experience should distinguish:
- “Not enough information yet”
- “Evidence is compatible with benefit”
- “Evidence is compatible with no meaningful benefit”
- “Harm boundary crossed”
- “Model/design assumptions not qualified”

Do not display an interim probability or recommendation if the statistical procedure is not valid for the actual randomization, stopping and adaptation process.

## 3. The U-CATE / individual estimand question

The December 2026 N-of-1 causal paper frames an individual-specific target by conditioning on the person's characteristics at baseline. This is not the same as claiming that an immutable “responder type” exists.

AHR should require every study to declare:
- The individual-level target population and conditioning information.
- Whether the target is a period-specific, average, always-treated-versus-never-treated or other contrast.
- Treatment-history assumptions.
- Whether carryover exists and how it is represented.
- Whether time trends or time-varying confounders are present.
- Which outcomes may affect later outcomes.
- Whether adherence and non-adherence change the estimand.
- What population, if any, the estimate generalizes to beyond the participant.

A simple within-person mean difference is not universally valid. It requires the design and data-generating assumptions that make it unbiased for the stated target. When treatment history, carryover, time trends or time-varying common causes matter, the analysis must reflect those assumptions (for example, an appropriately specified time-varying g-formula).

## 4. Anytime-valid inference is not optional stopping by intuition

Repeatedly checking an ordinary fixed-sample p-value and stopping when it crosses 0.05 invalidates its nominal type-I error in general.

A confidence sequence or other anytime-valid method can support continuous monitoring, but only when its assumptions and allocation/randomization scheme fit the actual trial. AHR must not:
- Reuse a fixed-sample interval at every time point and call it anytime-valid.
- Change treatment allocation in response to outcomes and continue using an analysis derived for a fixed allocation.
- Treat a confidence sequence as a posterior probability.
- Stop early for apparent benefit while ignoring delayed harm windows.
- Allow model tuning on the evaluation stream without a prespecified adaptive design.

## 5. Research comparisons

The next methods benchmark should compare, under matched synthetic and then prospectively collected settings:

1. Fixed-horizon randomized N-of-1 analysis.
2. Valid randomization-based sequential inference.
3. Confidence-sequence / anytime-valid approaches.
4. Time-varying g-formula under explicitly simulated time-varying confounding.
5. Distributed-lag / carryover models.
6. Micro-randomized trial estimators for repeated decision points.
7. Adaptive policy learning with a separate confirmatory evaluation.

Scenarios must vary:
- No carryover versus long/uncertain carryover.
- Stationary versus drifting baseline.
- Time-varying common causes.
- Serially correlated outcomes.
- Non-adherence and outcome-dependent missingness.
- Repeated testing/practice effects.
- Delayed sleep and next-day outcomes.
- User-driven stopping and intervention burden.

Report type-I error, power, interval coverage, estimation bias, decision regret, sample burden, false-safe risk and subgroup/participant-level uncertainty. Preserve a fixed test suite and publish negative results.

## 6. Proposed gates for a later release

- Sequential type-I error is controlled under every preregistered randomization/stopping scenario.
- Confidence-sequence coverage is tested by simulation and exact reference cases where available.
- Treatment allocation and estimand remain aligned after every adaptation.
- Missing delayed harm outcomes cannot be silently treated as safe.
- Stop/continue rules and user overrides are versioned and auditable.
- Interim feedback does not overstate causal certainty or imply treatment approval.
- Adaptive policies are evaluated against a locked baseline in a separate confirmatory design.

These are future qualification requirements. No anytime-valid inference implementation is currently included in `ahr-core`.

## 7. References

- Piccininni, M., Stensrud, M. J., Shahn, Z., & Königorski, S. (2026). **Causal Inference for N-of-1 Trials.** *Statistics in Medicine*, 45(28–30), e70858. https://doi.org/10.1002/sim.70858
- Malenica, I., Guo, Y., Gan, K., & Königorski, S. (2023). **Anytime-valid inference in N-of-1 trials.** Proceedings of Machine Learning Research, 225, 307–322. https://proceedings.mlr.press/v225/malenica23a.html
- Königorski, S. et al. (2026). **Digital N-of-1 trials and their application in experimental physiology.** *Experimental Physiology*, 111(8), 3525–3545. https://doi.org/10.1113/EP092753
