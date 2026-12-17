"""Deterministic reference model for product-instance serviceability holds.

This is a policy/state-machine test contract. It does not authenticate identities,
verify evidence references, contact recall registries, persist Holochain actions,
or provide a globally consistent lock.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, replace
from datetime import datetime
import hashlib
import json
from typing import Iterable


GENESIS_HASH = "GENESIS"
HOLD_REASONS = {
    "repair_started",
    "preventive_maintenance",
    "recall",
    "inspection",
    "safety_incident",
    "other",
}
FIT_STATES = {"current", "not_required", "missing", "stale", "unknown"}
TRAINING_STATES = {"current", "not_required", "missing", "stale", "unknown"}
RECALL_STATES = {"clear", "recalled", "unknown", "unavailable"}
FRESHNESS_STATES = {"fresh", "stale", "unknown"}


class TransitionError(ValueError):
    """Raised when an event violates the versioned hold contract."""


@dataclass(frozen=True)
class HoldEvent:
    event_id: str
    sequence: int
    occurred_at: str
    actor_ref: str
    authority_ref: str
    evidence_ref: str
    product_ref: str
    operation: str
    hold_id: str
    reason: str
    previous_event_hash: str
    continuity_ref: str | None = None
    inspection_evidence_ref: str | None = None
    repair_completion_ref: str | None = None
    recall_clearance_ref: str | None = None


@dataclass(frozen=True)
class ServiceabilityLedger:
    owner_ref: str
    product_ref: str
    events: tuple[HoldEvent, ...] = ()


@dataclass(frozen=True)
class UseDecision:
    decision: str
    reasons: tuple[str, ...]


def _nonblank(value: str | None, field: str) -> None:
    if not isinstance(value, str) or not value.strip():
        raise TransitionError(f"{field} is required")


def _parse_time(value: str) -> datetime:
    if not isinstance(value, str):
        raise TransitionError("occurred_at must be an ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise TransitionError("occurred_at must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise TransitionError("occurred_at must include a timezone")
    return parsed


def event_hash(event: HoldEvent) -> str:
    canonical = json.dumps(asdict(event), sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def active_holds(ledger: ServiceabilityLedger) -> dict[str, str]:
    """Replay and validate all events; return active hold ID -> reason."""
    _nonblank(ledger.owner_ref, "owner_ref")
    _nonblank(ledger.product_ref, "product_ref")
    holds: dict[str, str] = {}
    seen_event_ids: set[str] = set()
    seen_hold_ids: set[str] = set()
    previous_hash = GENESIS_HASH
    previous_time: datetime | None = None

    for expected_sequence, event in enumerate(ledger.events, start=1):
        if type(event.sequence) is not int or event.sequence != expected_sequence:
            raise TransitionError("event sequence must be contiguous")
        _nonblank(event.event_id, "event_id")
        if event.event_id in seen_event_ids:
            raise TransitionError("duplicate event_id")
        seen_event_ids.add(event.event_id)

        _nonblank(event.actor_ref, "actor_ref")
        _nonblank(event.authority_ref, "authority_ref")
        _nonblank(event.evidence_ref, "evidence_ref")
        _nonblank(event.hold_id, "hold_id")
        if event.actor_ref != ledger.owner_ref:
            raise TransitionError("only the product owner may change a hold in v0.1")
        if event.product_ref != ledger.product_ref:
            raise TransitionError("event product_ref does not match ledger")
        if event.previous_event_hash != previous_hash:
            raise TransitionError("previous_event_hash does not match event chain")

        occurred_at = _parse_time(event.occurred_at)
        if previous_time is not None and occurred_at < previous_time:
            raise TransitionError("event timestamps must not regress")
        previous_time = occurred_at

        if event.operation == "place":
            if event.reason not in HOLD_REASONS:
                raise TransitionError("unknown hold reason")
            if event.hold_id in seen_hold_ids:
                raise TransitionError("hold_id cannot be reused")
            if event.reason == "repair_started":
                _nonblank(event.continuity_ref, "continuity_ref")
            if event.inspection_evidence_ref or event.repair_completion_ref or event.recall_clearance_ref:
                raise TransitionError("release evidence is not valid on a place event")
            seen_hold_ids.add(event.hold_id)
            holds[event.hold_id] = event.reason
        elif event.operation == "release":
            reason = holds.get(event.hold_id)
            if reason is None:
                raise TransitionError("release must reference an active hold")
            if event.reason != reason:
                raise TransitionError("release reason must match the active hold")
            _nonblank(event.inspection_evidence_ref, "inspection_evidence_ref")
            if reason == "repair_started":
                _nonblank(event.repair_completion_ref, "repair_completion_ref")
            if reason == "recall":
                _nonblank(event.recall_clearance_ref, "recall_clearance_ref")
            del holds[event.hold_id]
        else:
            raise TransitionError("operation must be place or release")

        previous_hash = event_hash(event)

    return holds


def append_event(ledger: ServiceabilityLedger, event: HoldEvent) -> ServiceabilityLedger:
    """Return a new ledger after validating the complete event chain."""
    # Replay existing history first; never append to malformed state.
    active_holds(ledger)
    expected_sequence = len(ledger.events) + 1
    if event.sequence != expected_sequence:
        raise TransitionError("new event sequence must be contiguous")
    expected_hash = event_hash(ledger.events[-1]) if ledger.events else GENESIS_HASH
    if event.previous_event_hash != expected_hash:
        raise TransitionError("new event must reference the latest event hash")

    candidate = replace(ledger, events=ledger.events + (event,))
    active_holds(candidate)
    return candidate


def build_event(
    ledger: ServiceabilityLedger,
    *,
    event_id: str,
    occurred_at: str,
    operation: str,
    hold_id: str,
    reason: str,
    evidence_ref: str = "evidence:synthetic",
    authority_ref: str = "authority:owner",
    continuity_ref: str | None = None,
    inspection_evidence_ref: str | None = None,
    repair_completion_ref: str | None = None,
    recall_clearance_ref: str | None = None,
) -> HoldEvent:
    """Convenience factory for tests and examples; never creates identity proof."""
    previous_hash = event_hash(ledger.events[-1]) if ledger.events else GENESIS_HASH
    return HoldEvent(
        event_id=event_id,
        sequence=len(ledger.events) + 1,
        occurred_at=occurred_at,
        actor_ref=ledger.owner_ref,
        authority_ref=authority_ref,
        evidence_ref=evidence_ref,
        product_ref=ledger.product_ref,
        operation=operation,
        hold_id=hold_id,
        reason=reason,
        previous_event_hash=previous_hash,
        continuity_ref=continuity_ref,
        inspection_evidence_ref=inspection_evidence_ref,
        repair_completion_ref=repair_completion_ref,
        recall_clearance_ref=recall_clearance_ref,
    )


def evaluate_use(
    ledger: ServiceabilityLedger,
    *,
    listing_available: bool | None,
    recall_state: str,
    fit_state: str,
    training_state: str,
    consent: bool | None,
    task_eligible: bool | None,
    status_freshness: str,
) -> UseDecision:
    """Evaluate whether a product instance may enter a new use session.

    This is a conservative reference policy. Physical-device interlocks and
    clinical/professional decisions remain outside this pure state model.
    """
    holds = active_holds(ledger)
    deny: list[str] = []
    indeterminate: list[str] = []

    if holds:
        deny.append("active_serviceability_hold")
    if listing_available is False:
        deny.append("resource_not_listed_as_available")
    elif listing_available is not True:
        indeterminate.append("listing_availability_unknown")

    if recall_state == "recalled":
        deny.append("product_recalled")
    elif recall_state != "clear":
        indeterminate.append("recall_status_not_confirmed")

    if fit_state == "missing":
        deny.append("required_fit_evidence_missing")
    elif fit_state not in {"current", "not_required"}:
        indeterminate.append("fit_status_not_current")

    if training_state == "missing":
        deny.append("required_training_evidence_missing")
    elif training_state not in {"current", "not_required"}:
        indeterminate.append("training_status_not_current")

    if consent is False:
        deny.append("consent_not_granted")
    elif consent is not True:
        indeterminate.append("consent_unknown")

    if task_eligible is False:
        deny.append("task_eligibility_denied")
    elif task_eligible is not True:
        indeterminate.append("task_eligibility_unknown")

    if status_freshness != "fresh":
        indeterminate.append("serviceability_status_not_fresh")

    if recall_state not in RECALL_STATES:
        indeterminate.append("unrecognized_recall_state")
    if fit_state not in FIT_STATES:
        indeterminate.append("unrecognized_fit_state")
    if training_state not in TRAINING_STATES:
        indeterminate.append("unrecognized_training_state")
    if status_freshness not in FRESHNESS_STATES:
        indeterminate.append("unrecognized_status_freshness")

    if deny:
        return UseDecision("deny", tuple(sorted(set(deny + indeterminate))))
    if indeterminate:
        return UseDecision("indeterminate", tuple(sorted(set(indeterminate))))
    return UseDecision("allow", ("all_required_conditions_satisfied",))
