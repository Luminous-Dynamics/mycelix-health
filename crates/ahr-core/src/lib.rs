// Copyright (C) 2026 Luminous Dynamics
// SPDX-License-Identifier: AGPL-3.0-or-later
//
// AHR Core is a research-evidence gate. It is not a clinical decision system,
// treatment recommendation engine, safety certification, or intervention actuator.

#![forbid(unsafe_code)]

use std::collections::HashSet;

/// Consent status supplied by a trusted Mycelix Health consent adapter.
/// This enum is not proof that consent was issued, remains current or covers
/// this processing purpose; the adapter must verify those facts upstream.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ConsentState {
    Granted,
    Refused,
    Withdrawn,
    Unknown,
}

/// Protocol status supplied by the research-protocol verification boundary.
/// This enum does not verify that the frozen protocol bytes were followed.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ProtocolState {
    Frozen,
    Modified,
    Unverified,
}

/// Inference qualification supplied by a separately audited analysis receipt.
/// This enum does not run SBC, convergence diagnostics or model criticism.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum InferenceState {
    Qualified,
    Unqualified,
    Unknown,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum InstrumentState {
    Validated,
    Exploratory,
    Unqualified,
}

/// An outcome interval after direction is oriented by the frozen protocol:
/// positive means benefit for a benefit endpoint and more harm for a harm guardrail.
#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Interval {
    pub estimate: f64,
    pub lower: f64,
    pub upper: f64,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum MissingReason {
    NotCollected,
    ParticipantDeclined,
    DeviceFailure,
    Invalidated,
    LostToFollowUp,
    Other,
}

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Outcome {
    Observed(Interval),
    Missing(MissingReason),
}

/// Gate-relevant endpoints only: Benefit is a preregistered primary/co-primary
/// outcome; secondary/exploratory outcomes remain in the study record but do
/// not silently become qualification gates or a composite score.
#[derive(Clone, Copy, Debug, PartialEq)]
pub enum EndpointRule {
    Benefit {
        minimum_meaningful_effect: f64,
    },
    HarmGuardrail {
        maximum_acceptable_effect: f64,
    },
}

#[derive(Clone, Debug, PartialEq)]
pub struct Endpoint {
    pub id: String,
    pub instrument: InstrumentState,
    pub rule: EndpointRule,
    pub outcome: Outcome,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct EvidenceBindings {
    // SHA-256 strings identify the protocol, inference, measurement and
    // consent artifacts referenced by the assessment. This crate checks only
    // digest syntax; a trusted ingestion layer must hash the actual bytes and
    // verify source authority. A digest does not prove authorship or truth.
    pub protocol_sha256: String,
    pub inference_receipt_sha256: String,
    pub measurement_receipt_sha256: String,
    pub consent_receipt_sha256: String,
}

/// Deterministic gate input. All status fields and outcomes are caller-provided
/// assertions; a trusted ingestion layer must verify consent authority, protocol
/// identity, raw measurement receipts and inference qualification before calling
/// this function. This crate does not authenticate or independently verify them.
#[derive(Clone, Debug, PartialEq)]
pub struct Assessment {
    pub consent: ConsentState,
    pub protocol: ProtocolState,
    pub inference: InferenceState,
    pub bindings: EvidenceBindings,
    pub endpoints: Vec<Endpoint>,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Disposition {
    ReadyForIndependentReview,
    NotQualified,
    Blocked,
    Abstain,
    InvalidInput,
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum ReasonCode {
    InvalidEvidenceDigest,
    NoEndpoints,
    EmptyEndpointId,
    DuplicateEndpointId,
    MissingBenefitEndpoint,
    MissingHarmGuardrail,
    InvalidThreshold,
    InvalidInterval,
    ConsentRefused,
    ConsentWithdrawn,
    ConsentUnknown,
    ProtocolNotFrozen,
    InferenceNotQualified,
    InstrumentNotQualified,
    RequiredOutcomeMissing,
    HarmGuardrailBreached,
    HarmGuardrailUncertain,
    MinimumBenefitNotDemonstrated,
    BenefitUncertain,
}

#[derive(Clone, Debug, PartialEq, Eq)]
pub struct QualificationResult {
    pub disposition: Disposition,
    pub reasons: Vec<ReasonCode>,
}

impl QualificationResult {
    fn new(disposition: Disposition, reason: ReasonCode) -> Self {
        Self {
            disposition,
            reasons: vec![reason],
        }
    }
}

fn is_sha256(value: &str) -> bool {
    value.len() == 64 && value.bytes().all(|byte| byte.is_ascii_hexdigit())
}

fn interval_is_valid(interval: Interval) -> bool {
    interval.estimate.is_finite()
        && interval.lower.is_finite()
        && interval.upper.is_finite()
        && interval.lower <= interval.estimate
        && interval.estimate <= interval.upper
}

fn validate_input(assessment: &Assessment) -> Result<(), ReasonCode> {
    let bindings = &assessment.bindings;
    if !is_sha256(&bindings.protocol_sha256)
        || !is_sha256(&bindings.inference_receipt_sha256)
        || !is_sha256(&bindings.measurement_receipt_sha256)
        || !is_sha256(&bindings.consent_receipt_sha256)
    {
        return Err(ReasonCode::InvalidEvidenceDigest);
    }

    if assessment.endpoints.is_empty() {
        return Err(ReasonCode::NoEndpoints);
    }

    let mut ids = HashSet::with_capacity(assessment.endpoints.len());
    let mut has_benefit = false;
    let mut has_harm_guardrail = false;

    for endpoint in &assessment.endpoints {
        if endpoint.id.trim().is_empty() {
            return Err(ReasonCode::EmptyEndpointId);
        }
        if !ids.insert(endpoint.id.as_str()) {
            return Err(ReasonCode::DuplicateEndpointId);
        }

        match endpoint.rule {
            EndpointRule::Benefit {
                minimum_meaningful_effect,
            } => {
                has_benefit = true;
                if !minimum_meaningful_effect.is_finite() {
                    return Err(ReasonCode::InvalidThreshold);
                }
            }
            EndpointRule::HarmGuardrail {
                maximum_acceptable_effect,
            } => {
                has_harm_guardrail = true;
                if !maximum_acceptable_effect.is_finite() {
                    return Err(ReasonCode::InvalidThreshold);
                }
            }
        }

        match endpoint.outcome {
            Outcome::Observed(interval) if !interval_is_valid(interval) => {
                return Err(ReasonCode::InvalidInterval);
            }
            _ => {}
        }
    }

    if !has_benefit {
        return Err(ReasonCode::MissingBenefitEndpoint);
    }
    if !has_harm_guardrail {
        return Err(ReasonCode::MissingHarmGuardrail);
    }

    Ok(())
}

/// Qualify whether a research assessment is complete enough for independent
/// human review. It assumes all input attestations were independently verified
/// by the appropriate upstream authority. It does not authenticate those inputs,
/// approve, prescribe, or execute an intervention.
pub fn qualify_for_independent_review(assessment: &Assessment) -> QualificationResult {
    if let Err(reason) = validate_input(assessment) {
        return QualificationResult::new(Disposition::InvalidInput, reason);
    }

    let consent_result = match assessment.consent {
        ConsentState::Refused => Some(QualificationResult::new(
            Disposition::Blocked,
            ReasonCode::ConsentRefused,
        )),
        ConsentState::Withdrawn => Some(QualificationResult::new(
            Disposition::Blocked,
            ReasonCode::ConsentWithdrawn,
        )),
        ConsentState::Unknown => Some(QualificationResult::new(
            Disposition::Abstain,
            ReasonCode::ConsentUnknown,
        )),
        ConsentState::Granted => None,
    };
    if let Some(result) = consent_result {
        return result;
    }

    if assessment.protocol != ProtocolState::Frozen {
        return QualificationResult::new(Disposition::Abstain, ReasonCode::ProtocolNotFrozen);
    }
    if assessment.inference != InferenceState::Qualified {
        return QualificationResult::new(Disposition::Abstain, ReasonCode::InferenceNotQualified);
    }

    // Every required endpoint must be observed with a validated instrument.
    // Missingness is not evidence of benefit or safety.
    for endpoint in &assessment.endpoints {
        if endpoint.instrument != InstrumentState::Validated {
            return QualificationResult::new(
                Disposition::Abstain,
                ReasonCode::InstrumentNotQualified,
            );
        }
        match endpoint.outcome {
            Outcome::Missing(_) => {
                return QualificationResult::new(
                    Disposition::Abstain,
                    ReasonCode::RequiredOutcomeMissing,
                );
            }
            Outcome::Observed(_) => {}
        }
    }

    // A directly observed, qualified harm breach is non-compensatory:
    // a strong benefit cannot override it.
    for endpoint in &assessment.endpoints {
        match (endpoint.rule, endpoint.outcome) {
            (
                EndpointRule::HarmGuardrail {
                    maximum_acceptable_effect,
                },
                Outcome::Observed(interval),
            ) if interval.lower > maximum_acceptable_effect => {
                return QualificationResult::new(
                    Disposition::Blocked,
                    ReasonCode::HarmGuardrailBreached,
                );
            }
            _ => {}
        }
    }

    for endpoint in &assessment.endpoints {
        match (endpoint.rule, endpoint.outcome) {
            (
                EndpointRule::HarmGuardrail {
                    maximum_acceptable_effect,
                },
                Outcome::Observed(interval),
            ) if interval.upper > maximum_acceptable_effect => {
                return QualificationResult::new(
                    Disposition::Abstain,
                    ReasonCode::HarmGuardrailUncertain,
                );
            }
            _ => {}
        }
    }

    // Every prespecified benefit endpoint must clear its own meaningful-effect
    // threshold. Endpoints are never collapsed into a composite person score.
    for endpoint in &assessment.endpoints {
        match (endpoint.rule, endpoint.outcome) {
            (
                EndpointRule::Benefit {
                    minimum_meaningful_effect,
                },
                Outcome::Observed(interval),
            ) if interval.upper < minimum_meaningful_effect => {
                return QualificationResult::new(
                    Disposition::NotQualified,
                    ReasonCode::MinimumBenefitNotDemonstrated,
                );
            }
            (
                EndpointRule::Benefit {
                    minimum_meaningful_effect,
                },
                Outcome::Observed(interval),
            ) if interval.lower < minimum_meaningful_effect => {
                return QualificationResult::new(
                    Disposition::Abstain,
                    ReasonCode::BenefitUncertain,
                );
            }
            _ => {}
        }
    }

    QualificationResult {
        disposition: Disposition::ReadyForIndependentReview,
        reasons: Vec::new(),
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn digest(character: char) -> String {
        std::iter::repeat_n(character, 64).collect()
    }

    fn observed(estimate: f64, lower: f64, upper: f64) -> Outcome {
        Outcome::Observed(Interval {
            estimate,
            lower,
            upper,
        })
    }

    fn valid_assessment() -> Assessment {
        Assessment {
            consent: ConsentState::Granted,
            protocol: ProtocolState::Frozen,
            inference: InferenceState::Qualified,
            bindings: EvidenceBindings {
                protocol_sha256: digest('a'),
                inference_receipt_sha256: digest('b'),
                measurement_receipt_sha256: digest('c'),
                consent_receipt_sha256: digest('d'),
            },
            endpoints: vec![
                Endpoint {
                    id: "pvt_vigilance".to_string(),
                    instrument: InstrumentState::Validated,
                    rule: EndpointRule::Benefit {
                        minimum_meaningful_effect: 0.20,
                    },
                    outcome: observed(0.30, 0.24, 0.36),
                },
                Endpoint {
                    id: "sleep_efficiency".to_string(),
                    instrument: InstrumentState::Validated,
                    rule: EndpointRule::HarmGuardrail {
                        maximum_acceptable_effect: 0.05,
                    },
                    outcome: observed(0.01, -0.01, 0.03),
                },
            ],
        }
    }

    #[test]
    fn qualified_assessment_is_ready_only_for_independent_review() {
        let result = qualify_for_independent_review(&valid_assessment());
        assert_eq!(result.disposition, Disposition::ReadyForIndependentReview);
        assert!(result.reasons.is_empty());
    }

    #[test]
    fn refusal_blocks() {
        let mut assessment = valid_assessment();
        assessment.consent = ConsentState::Refused;
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Blocked
        );
    }

    #[test]
    fn withdrawal_blocks() {
        let mut assessment = valid_assessment();
        assessment.consent = ConsentState::Withdrawn;
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Blocked
        );
    }

    #[test]
    fn unknown_consent_abstains() {
        let mut assessment = valid_assessment();
        assessment.consent = ConsentState::Unknown;
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Abstain
        );
    }

    #[test]
    fn modified_protocol_abstains() {
        let mut assessment = valid_assessment();
        assessment.protocol = ProtocolState::Modified;
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Abstain
        );
    }

    #[test]
    fn unqualified_inference_abstains() {
        let mut assessment = valid_assessment();
        assessment.inference = InferenceState::Unqualified;
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Abstain
        );
    }

    #[test]
    fn exploratory_instrument_abstains() {
        let mut assessment = valid_assessment();
        assessment.endpoints[0].instrument = InstrumentState::Exploratory;
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Abstain
        );
    }

    #[test]
    fn missing_sleep_guardrail_never_counts_as_safe() {
        let mut assessment = valid_assessment();
        assessment.endpoints[1].outcome = Outcome::Missing(MissingReason::DeviceFailure);
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Abstain
        );
    }

    #[test]
    fn observed_harm_breach_blocks_despite_large_benefit() {
        let mut assessment = valid_assessment();
        assessment.endpoints[0].outcome = observed(1.2, 1.1, 1.3);
        assessment.endpoints[1].outcome = observed(0.20, 0.12, 0.28);
        let result = qualify_for_independent_review(&assessment);
        assert_eq!(result.disposition, Disposition::Blocked);
        assert_eq!(result.reasons, vec![ReasonCode::HarmGuardrailBreached]);
    }

    #[test]
    fn overlapping_harm_interval_abstains() {
        let mut assessment = valid_assessment();
        assessment.endpoints[1].outcome = observed(0.04, 0.01, 0.08);
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Abstain
        );
    }

    #[test]
    fn benefit_below_threshold_is_not_qualified() {
        let mut assessment = valid_assessment();
        assessment.endpoints[0].outcome = observed(0.10, 0.05, 0.15);
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::NotQualified
        );
    }

    #[test]
    fn benefit_interval_crossing_threshold_abstains() {
        let mut assessment = valid_assessment();
        assessment.endpoints[0].outcome = observed(0.22, 0.12, 0.32);
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Abstain
        );
    }

    #[test]
    fn duplicate_endpoint_ids_are_invalid() {
        let mut assessment = valid_assessment();
        assessment.endpoints[1].id = assessment.endpoints[0].id.clone();
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::InvalidInput
        );
    }

    #[test]
    fn empty_endpoint_id_is_invalid() {
        let mut assessment = valid_assessment();
        assessment.endpoints[0].id = " ".to_string();
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::InvalidInput
        );
    }

    #[test]
    fn missing_benefit_endpoint_is_invalid() {
        let mut assessment = valid_assessment();
        assessment.endpoints.retain(|endpoint| {
            matches!(endpoint.rule, EndpointRule::HarmGuardrail { .. })
        });
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::InvalidInput
        );
    }

    #[test]
    fn missing_harm_guardrail_is_invalid() {
        let mut assessment = valid_assessment();
        assessment
            .endpoints
            .retain(|endpoint| matches!(endpoint.rule, EndpointRule::Benefit { .. }));
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::InvalidInput
        );
    }

    #[test]
    fn malformed_digest_is_invalid() {
        let mut assessment = valid_assessment();
        assessment.bindings.protocol_sha256 = "not-a-digest".to_string();
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::InvalidInput
        );
    }

    #[test]
    fn interval_with_nan_is_invalid() {
        let mut assessment = valid_assessment();
        assessment.endpoints[0].outcome = observed(f64::NAN, 0.1, 0.3);
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::InvalidInput
        );
    }

    #[test]
    fn reversed_interval_is_invalid() {
        let mut assessment = valid_assessment();
        assessment.endpoints[0].outcome = observed(0.2, 0.4, 0.3);
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::InvalidInput
        );
    }

    #[test]
    fn benefit_and_harm_remain_separate() {
        let mut assessment = valid_assessment();
        assessment.endpoints[0].outcome = observed(10_000.0, 9_999.0, 10_001.0);
        assessment.endpoints[1].outcome = observed(0.20, 0.15, 0.25);
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Blocked
        );
    }

    #[test]
    fn missing_benefit_endpoint_abstains_before_classifying_other_benefit() {
        let mut assessment = valid_assessment();
        assessment.endpoints.insert(
            1,
            Endpoint {
                id: "working_memory".to_string(),
                instrument: InstrumentState::Validated,
                rule: EndpointRule::Benefit {
                    minimum_meaningful_effect: 0.20,
                },
                outcome: Outcome::Missing(MissingReason::ParticipantDeclined),
            },
        );
        assessment.endpoints[0].outcome = observed(0.0, -0.1, 0.1);
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Abstain
        );
    }

    #[test]
    fn unqualified_harm_instrument_abstains() {
        let mut assessment = valid_assessment();
        assessment.endpoints[1].instrument = InstrumentState::Unqualified;
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Abstain
        );
    }

    #[test]
    fn unverified_protocol_abstains() {
        let mut assessment = valid_assessment();
        assessment.protocol = ProtocolState::Unverified;
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Abstain
        );
    }

    #[test]
    fn unknown_inference_abstains() {
        let mut assessment = valid_assessment();
        assessment.inference = InferenceState::Unknown;
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::Abstain
        );
    }

    #[test]
    fn infinite_threshold_is_invalid() {
        let mut assessment = valid_assessment();
        assessment.endpoints[0].rule = EndpointRule::Benefit {
            minimum_meaningful_effect: f64::INFINITY,
        };
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::InvalidInput
        );
    }

    #[test]
    fn estimate_outside_interval_is_invalid() {
        let mut assessment = valid_assessment();
        assessment.endpoints[0].outcome = observed(0.4, 0.1, 0.3);
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::InvalidInput
        );
    }

    #[test]
    fn no_endpoints_is_invalid() {
        let mut assessment = valid_assessment();
        assessment.endpoints.clear();
        assert_eq!(
            qualify_for_independent_review(&assessment).disposition,
            Disposition::InvalidInput
        );
    }
}
