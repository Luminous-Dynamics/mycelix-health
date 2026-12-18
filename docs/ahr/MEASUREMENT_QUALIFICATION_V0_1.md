# AHR Measurement Qualification v0.1

## 1. Purpose

Measurement is a scientific instrument, not a decorative feature of a readiness app. AHR must know which construct an instrument measures, how its output is generated, and how its error varies across devices and contexts.

## 2. Instrument families

| Instrument | Role | Status until qualified |
|---|---|---|
| PVT-10 | Primary research reference for sustained vigilance | Candidate reference; physical timing validation required |
| 3-minute/mobile PVT | Low-burden repeated observation | Separate exploratory instrument; not interchangeable with PVT-10 |
| DSST / executive-function tasks | Secondary domain-specific outcomes | Instrument-specific validation and practice-effect analysis required |
| Sleep measures | Delayed harm/recovery outcomes | Device-derived and subjective measures remain distinct; polysomnography only where appropriate/available |
| Subjective energy, focus, fatigue, agency | Participant-reported outcomes | Valuable independent constructs; never substitutes for objective measures |

## 3. PVT protocol

For PVT-10, freeze:
- Stimulus distribution and interval generation.
- Stimulus and response semantics.
- Lapse and false-start definitions.
- Test duration and feedback behavior.
- Device/browser/OS/build identifiers.
- Input hardware and response modality.
- Event-time source and clock semantics.
- Session context and interruption flags.

Report mean/median RT, reciprocal RT or other preregistered primary metric, lapses, false starts and omissions separately. Do not optimize reaction time alone; speed can improve while accuracy worsens.

## 4. Physical timing qualification

Use external measurement, such as a photodiode for actual display onset and an input-event actuator or equivalent for measured response path. Record:
- Display-onset bias and variability.
- Input registration latency and variability.
- End-to-end timing distribution and drift.
- Refresh-rate, load, frame-drop and browser effects.
- Repeated-run stability and device-specific distributions.

Report calibration uncertainty. Select allowable error based on the smallest effect the study aims to resolve and sensitivity analysis; no universal timing threshold is asserted in this document.

## 5. Mobile instrument separation

Pahari et al. (Scientific Reports, 7 November 2025; DOI 10.1038/s41598-025-23155-z) compared a 3-minute mobile PVT with a standard 10-minute PVT in 41 participants. Correlations were high (mean RT r=0.96; median RT r=0.94), yet mobile RTs were systematically longer (mean 424.1 ms vs 350.2 ms; median 415.2 ms vs 334.4 ms) and systematic/proportional errors remained. Authors describe the mobile test as an expansion for follow-up, not a replacement for the standard PVT.

Therefore:
- Store mobile-PVT results under a different instrument ID/version.
- Do not pool uncalibrated raw RTs with PVT-10.
- Estimate device-specific bias and proportional error.
- Test agreement (e.g. Bland–Altman), not correlation alone.
- Re-qualify after major browser/OS/device changes.

## 6. Reliability and meaningful change

Estimate test-retest reliability, within-person variability and minimum detectable change for every instrument in its intended context. An ICC of 0.75 may be used as an initial engineering target for some repeated measures, but it is not a universal scientific threshold. Set the minimum meaningful effect with domain experts and participant input before confirmatory analysis.

## 7. Missingness and reactivity

Every scheduled assessment should result in an explicit event: observed, participant declined, device failure, interruption, invalidated or not collected. Missing observations are not normal performance and never evidence of safety. Track practice effects, fatigue, demand characteristics and assessment burden.

## 8. Gate

An instrument is “validated for study X under device profile Y” only after an independently reviewable calibration report, frozen protocol, reliability/measurement-error study and prespecified acceptance criteria pass. The status is scoped to that instrument/device/task/population—not a blanket validation.
