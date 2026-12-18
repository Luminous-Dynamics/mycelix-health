# AHR v0.1 — References and source notes

Source snapshot: 18 December 2026. Product documentation is time-sensitive and must be rechecked when benchmark protocols are executed.

## Research design and causal inference

1. Königorski, S. et al. (2026). **Digital N-of-1 trials and their application in experimental physiology.** *Experimental Physiology*, 111(8), 3525–3545. https://doi.org/10.1113/EP092753  
   Relevance: randomized/counterbalanced sequence design, carryover and washout, time trends, autocorrelation, missingness/non-adherence, and hierarchical aggregation.

2. **Causal Inference for N-of-1 Trials** (2026). PubMed record: https://pubmed.ncbi.nlm.nih.gov/43161049/  
   Relevance: formal causal estimands and identification assumptions for individual treatment effects. Read the full paper and check current publication status before adopting its estimator.

3. Digital intervention and causal-adaptation review (2025). **Designing digital health interventions with causal inference and multi-armed bandits: a review.** Search record: https://pubmed.ncbi.nlm.nih.gov/?term=Designing+digital+health+interventions+with+causal+inference+and+multi-armed+bandits  
   Relevance: design/analysis boundaries between randomized micro-randomized trials and adaptive bandit policies; highlights generalizability and observation/reactivity issues.

## Cognitive measurement

4. Pahari, P. et al. (2025). **A novel mobile application to examine impaired vigilance through digital means.** *Scientific Reports*, 15, 39115. https://doi.org/10.1038/s41598-025-23155-z  
   Relevance: 41-participant comparison of a 3-minute mobile PVT with a standard 10-minute PVT. Correlations were high, but systematic and proportional reaction-time differences remained; the mobile instrument should not be treated as interchangeable without its own qualification.

5. Basner, M. et al. (2021). **Response speed measurements on the psychomotor vigilance task: how precise is precise enough?** *Sleep*, 44(7), zsab085. https://doi.org/10.1093/sleep/zsab085  
   Relevance: device-system latency bias/variability and their effects on PVT metrics. The measurement-error limits must be selected for the specific instrument and intended smallest effect, not adopted blindly as universal constants.

## Caffeine: active comparator context only

6. (2025). **A systematic review and meta-analysis of the acute effect of caffeine on attention.** PubMed PMID 40335666. https://pubmed.ncbi.nlm.nih.gov/40335666/  
   Relevance: 31 trials / 1,455 participants; small average effects on accuracy and reaction time, with different dose-response shapes for speed and accuracy. Supports measuring both, not only faster response time.

7. Gardiner, C. L. et al. (2025). **Dose and timing effects of caffeine on subsequent sleep: a randomized clinical crossover trial.** *Sleep*. https://doi.org/10.1093/sleep/zsae230  
   Relevance: 23 adult men; effects depended on dose and timing. These sample-specific findings do not define an individually safe dose.

## Bayesian inference qualification

8. Säilynoja, T. et al. (2026). **Posterior SBC: simulation-based calibration checking conditional on data.** *Statistics and Computing*, 36, 78. https://doi.org/10.1007/s11222-026-10825-9  
   Relevance: complements prior SBC by testing computational calibration conditional on an observed dataset. AHR's historical PCDP partition-functional convergence issue remains a blocker until independently qualified.

## Current consumer platform feature documentation

9. WHOOP (15 December 2026). **Behavior Insights: How your habits relate to Recovery.** https://www.whoop.com/us/en/thelocker/a-new-way-to-see-insights-on-which-behaviors-affect-your-recovery/  
    Relevance: the product compares logged behaviors with Recovery and explicitly describes the output as associations, not causes.

9. Oura. **Readiness Score / Readiness Contributors**, documentation updated December 2026. https://support.ouraring.com/hc/en-us/articles/360025589793-Readiness-Score and https://ouraringhelp.zendesk.com/hc/en-us/articles/360057791533-Readiness-Contributors  
   Relevance: published readiness contributor families and personal-baseline comparison. Feature scope may change.

10. WHOOP. **WHOOP 101 / Recovery**, developer and support documentation. https://developer.whoop.com/docs/whoop-101/ and https://support.whoop.com/s/article/WHOOP-Recovery  
    Relevance: published Recovery uses sleep and physiological inputs including HRV, resting heart rate, respiratory rate and other signals. The score is a vendor construct, not a direct cognitive ground truth.

11. WHOOP (15 December 2026). **Behavior Insights: How your habits relate to Recovery.** https://www.whoop.com/us/en/thelocker/a-new-way-to-see-insights-on-which-behaviors-affect-your-recovery/  
    Relevance: vendor docs explicitly describe observational habit/recovery associations, not causal effects. AHR's randomized designs should not confuse association with intervention effect.

12. Apple. **Understand your readiness score on Apple Watch**, support documentation. https://support.apple.com/en-us/128112  
    Relevance: Apple describes a general-wellness readiness feature based on activity, vitals and sleep and cautions against using it as a substitute for medical judgment.

13. Garmin. **Training Readiness**, device owner documentation. https://www8.garmin.com/manuals/webhelp/GUID-25E3235D-44D2-4384-A591-DD1D71BEBCB1/EN-AU/GUID-C21BE0C8-A08E-4DA1-B6C6-2E0E2DDDB372.html  
    Relevance: Garmin documents sleep score, recovery time, HRV status, acute load, sleep history and stress history as contributors on supported devices.

## Evidence-use rules

- References support research design and feature descriptions; they do not establish AHR efficacy.
- The consumer product comparison is a public-feature map, not a vendor accuracy ranking.
- Do not infer one wearable score is equivalent to another or to direct PVT performance.
- Check publication status, corrections, retractions, software versions and official feature pages before preregistering a head-to-head study.
